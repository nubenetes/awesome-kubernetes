import datetime
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from src.cloud_landing_zone_blueprints import CLOUD_LANDING_ZONE_BLUEPRINTS
from src.explore_generator import build_explore_index_payload, render_explore_md
from src.nubenetes_mcp import handle_mcp_request
from src.temporal_utils import (
    classify_license,
    fresh_window_label,
    fresh_window_years,
    infer_published_year,
    is_archived_entry,
    is_fresh_resource,
    sync_quicknav_blueprint_count,
)

ROOT = Path(__file__).resolve().parent.parent
EXPLORE_JS = ROOT / "docs" / "static" / "v2_explore.js"
EXPLORE_MD = ROOT / "v2-docs" / "explore.md"
EXPLORE_JSON = ROOT / "v2-docs" / "api" / "explore-index.json"


class TestTemporalAndGovernance(unittest.TestCase):
    def test_rolling_fresh_window_and_year_inference(self):
        self.assertEqual(fresh_window_years(2027), (2025, 2027))
        self.assertEqual(fresh_window_label(2027), "Fresh (2025–2027)")

        # Explicit year wins
        self.assertEqual(infer_published_year("https://example.com/2020/05/post", {"year": "2024"}, max_year=2027), 2024)
        # Fallback to gh_created when year is N/A
        self.assertEqual(infer_published_year("https://github.com/org/repo", {"year": "N/A", "gh_created": "2021-03-14"}, max_year=2027), 2021)
        # Fallback to explicit dated URL path segment
        self.assertEqual(infer_published_year("https://kubernetes.io/blog/2026/12/16/release/", {"year": "N/A"}, max_year=2027), 2026)
        self.assertEqual(infer_published_year("https://example.com/2023-08-22-deep-dive", {}, max_year=2027), 2023)
        self.assertEqual(infer_published_year("https://example.com/no-date", {}, max_year=2027), 0)

        # Fresh checks effective year = max(published_year, gh_pushed year)
        self.assertTrue(is_fresh_resource({"year": "2019", "gh_pushed": "2026-11-05"}, current_year=2027))
        self.assertTrue(is_fresh_resource({"year": "2025"}, current_year=2027))
        self.assertFalse(is_fresh_resource({"year": "2023", "gh_pushed": "2024-01-01"}, current_year=2027))

    def test_license_classifier_and_archive_detection(self):
        self.assertEqual(classify_license("Apache-2.0"), ("Apache-2.0", "permissive"))
        self.assertEqual(classify_license("MIT"), ("MIT", "permissive"))
        self.assertEqual(classify_license("BSL-1.1"), ("BSL-1.1", "restrictive"))
        self.assertEqual(classify_license("SSPL-1.0"), ("SSPL-1.0", "restrictive"))
        self.assertEqual(classify_license("AGPL-3.0"), ("AGPL-3.0", "restrictive"))
        self.assertEqual(classify_license("GPL-3.0"), ("GPL-3.0", "copyleft"))
        self.assertEqual(classify_license("NOASSERTION"), ("", ""))
        self.assertEqual(classify_license(None), ("", ""))

        self.assertTrue(is_archived_entry({"gh_archived": True}))
        self.assertTrue(is_archived_entry({"cncf_status": "archived"}))
        self.assertTrue(is_archived_entry({"tags": ["[ARCHIVED]"]}))
        self.assertFalse(is_archived_entry({"tags": ["[DE FACTO STANDARD]"]}))

    def test_sync_quicknav_blueprint_count_smart_writes(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "main.html")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write('<a href="/blueprints/">Architecture Blueprints (99)</a><a href="/blueprints/">All 99 Blueprints Gallery</a>')
            self.assertTrue(sync_quicknav_blueprint_count(p, 133))
            self.assertFalse(sync_quicknav_blueprint_count(p, 133))
            txt = Path(p).read_text(encoding="utf-8")
            self.assertIn("Architecture Blueprints (133)", txt)
            self.assertIn("All 133 Blueprints Gallery", txt)

    def test_modularized_blueprints_facade_integrity(self):
        self.assertGreaterEqual(len(CLOUD_LANDING_ZONE_BLUEPRINTS), 50)
        for key in ("kubernetes.md", "azure.md", "ai-agents-mcp.md", "databases.md", "terraform.md"):
            self.assertIn(key, CLOUD_LANDING_ZONE_BLUEPRINTS)
            self.assertIn("## ", CLOUD_LANDING_ZONE_BLUEPRINTS[key])

    def test_enrichment_momentum_penalizes_archived_repo(self):
        from src.enrichment import compute_momentum_score

        now = datetime.datetime(2027, 1, 1, 12, 0)
        base = {
            "gh_stars": 10000,
            "gh_stars_per_month": 50,
            "gh_pushed": "2026-12-01",
            "cncf_status": "",
            "gh_archived": False,
        }
        arch = dict(base, gh_archived=True)
        self.assertGreater(compute_momentum_score(base, now), compute_momentum_score(arch, now))


class TestExploreAndMcp(unittest.TestCase):
    def test_explore_js_syntax(self):
        proc = subprocess.run(["node", "--check", str(EXPLORE_JS)], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_explore_index_generator_and_rendered_artifacts(self):
        sample_v2 = {
            "kubernetes.md": {
                "title": "Kubernetes",
                "dim": "Architectural Foundations",
                "content": {
                    "__links__": [
                        {
                            "title": "Cilium",
                            "url": "https://github.com/cilium/cilium",
                            "year": "2021",
                            "gh_pushed": "2026-12-20",
                            "discovered_at": "2026-11-01",
                            "stars": 5,
                            "gh_stars": 22000,
                            "gh_license": "Apache-2.0",
                            "cncf_status": "graduated",
                            "tags": ["[DE FACTO STANDARD]"],
                            "ai_summary": "eBPF networking, security, and observability for Kubernetes.",
                        }
                    ]
                },
            }
        }
        payload = build_explore_index_payload(sample_v2, [], dimensions_order=["Architectural Foundations"], current_year=2027)
        self.assertEqual(payload["meta"]["resource_count"], 1)
        md = render_explore_md(payload["meta"])
        self.assertIn("nb-explore-app", md)
        self.assertIn("nb-exp-dsl-pop", md)
        self.assertIn("Fresh (2025–2027)", md)

        # Verify real rendered portal artifacts exist and are compact
        if EXPLORE_JSON.is_file() and EXPLORE_MD.is_file():
            self.assertLess(EXPLORE_JSON.stat().st_size, 5 * 1024 * 1024, "explore-index.json exceeded 5 MB budget")
            real = json.loads(EXPLORE_JSON.read_text(encoding="utf-8"))
            self.assertGreater(real["meta"]["resource_count"], 10000)
            self.assertGreaterEqual(real["meta"]["blueprint_count"], 100)

    def test_mcp_json_rpc_protocol_and_tools(self):
        init_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "nubenetes-mcp")

        list_resp = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tool_names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertEqual(
            tool_names,
            ["search_resources", "search_blueprints", "get_category_hub", "audit_stack_governance", "list_categories"],
        )
        for tool in list_resp["result"]["tools"]:
            self.assertTrue((tool.get("annotations") or {}).get("readOnlyHint"))

        # Notification returns None (no JSON-RPC reply)
        self.assertIsNone(handle_mcp_request({"jsonrpc": "2.0", "method": "notifications/initialized"}))

        res_list = handle_mcp_request({"jsonrpc": "2.0", "id": 20, "method": "resources/list", "params": {}})
        self.assertEqual(len(res_list["result"]["resources"]), 3)
        pr_list = handle_mcp_request({"jsonrpc": "2.0", "id": 21, "method": "prompts/list", "params": {}})
        self.assertEqual(len(pr_list["result"]["prompts"]), 2)
        pr_get = handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 22,
            "method": "prompts/get",
            "params": {"name": "audit-bill-of-materials", "arguments": {"tools": "cilium,terraform"}},
        })
        self.assertIn("audit_stack_governance", pr_get["result"]["messages"][0]["content"]["text"])

        if EXPLORE_JSON.is_file():
            s_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "search_resources",
                    "arguments": {"query": "kubernetes", "min_year": 2025, "license_kind": "permissive", "limit": 5},
                },
            })
            self.assertFalse(s_resp["result"]["isError"])
            s_data = json.loads(s_resp["result"]["content"][0]["text"])
            self.assertGreater(s_data["total_matches"], 0)
            self.assertLessEqual(len(s_data["results"]), 5)

            bp_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "search_blueprints", "arguments": {"query": "gitops", "limit": 5}},
            })
            self.assertFalse(bp_resp["result"]["isError"])
            bp_data = json.loads(bp_resp["result"]["content"][0]["text"])
            self.assertGreater(bp_data["total_matches"], 0)

            hub_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "get_category_hub", "arguments": {"slug": "kubernetes"}},
            })
            self.assertFalse(hub_resp["result"]["isError"])
            hub_data = json.loads(hub_resp["result"]["content"][0]["text"])
            self.assertEqual(hub_data["slug"], "kubernetes")

            aud_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {"name": "audit_stack_governance", "arguments": {"tools": ["cilium", "terraform", "vault", "redis", "argocd"]}},
            })
            self.assertFalse(aud_resp["result"]["isError"])
            aud_data = json.loads(aud_resp["result"]["content"][0]["text"])
            self.assertEqual(aud_data["audited"], 5)
            by_q = {r["query"]: r for r in aud_data["results"]}
            self.assertIn("github.com/cilium/cilium", by_q["cilium"]["url"].lower())
            self.assertEqual(by_q["cilium"]["cncf_status"], "graduated")
            self.assertEqual(by_q["terraform"]["status"], "flagged")
            self.assertEqual(by_q["terraform"]["license"], "BSL-1.1")
            self.assertIn("OpenTofu", by_q["terraform"]["permissive_alternatives"])
            self.assertEqual(by_q["vault"]["status"], "flagged")
            self.assertIn("OpenBao", by_q["vault"]["permissive_alternatives"])
            self.assertEqual(by_q["redis"]["status"], "flagged")
            self.assertIn("Valkey", by_q["redis"]["permissive_alternatives"])
            self.assertEqual(by_q["argocd"]["url"], "https://github.com/argoproj/argo-cd")
            self.assertEqual(by_q["argocd"]["cncf_status"], "graduated")

            cats_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call",
                "params": {"name": "list_categories", "arguments": {"query": "kubernetes", "limit": 10}},
            })
            self.assertFalse(cats_resp["result"]["isError"])
            cats_data = json.loads(cats_resp["result"]["content"][0]["text"])
            self.assertGreater(cats_data["total_categories"], 0)

            ov_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 8,
                "method": "resources/read",
                "params": {"uri": "nubenetes://portal/overview"},
            })
            self.assertIn("explore-index", ov_resp["result"]["contents"][0]["text"])

            llms_resp = handle_mcp_request({
                "jsonrpc": "2.0",
                "id": 9,
                "method": "resources/read",
                "params": {"uri": "nubenetes://portal/llms.txt"},
            })
            self.assertIn("Nubenetes", llms_resp["result"]["contents"][0]["text"])

    def test_mcp_manifest_files_are_not_gitignored(self):
        for rel in (
            "v2-docs/api/explore-index.json",
            "v2-docs/api/mcp.json",
            "v2-docs/.well-known/mcp.json",
        ):
            chk = subprocess.run(["git", "check-ignore", "-q", rel], cwd=str(ROOT), check=False)
            self.assertNotEqual(chk.returncode, 0, f"{rel} must NOT be gitignored")
        well_known = json.loads((ROOT / "v2-docs" / ".well-known" / "mcp.json").read_text(encoding="utf-8"))
        self.assertEqual(well_known.get("url"), "https://mcp.nubenetes.com/mcp")

    def test_worker_streamable_http_mcp_server_and_fallback(self):
        script = r"""
import assert from "node:assert/strict";
import { handleMcpHttpRequest, resetMcpCachesForTest } from "./workers/advisor-proxy/src/mcp_server.mjs";

const exploreFixture = {
  okf_version: "0.3",
  meta: { current_year: 2027, fresh_min_year: 2025, fresh_max_year: 2027 },
  dimensions: ["Cloud Native", "IaC"],
  categories: [["kubernetes", "Kubernetes", 0], ["terraform", "Terraform", 1]],
  licenses: ["", "Apache-2.0", "BSL-1.1"],
  tags: ["[DE FACTO STANDARD]"],
  resources: [
    ["Cilium", "https://github.com/cilium/cilium", 0, 2025, "2026-12", "2026-11", 5, 22000, 1, 1, 1, 1, [0], "eBPF networking"],
    ["Terraform", "https://github.com/hashicorp/terraform", 1, 2023, "2026-10", "2023-08", 5, 42000, 2, 2, 0, 1, [0], "IaC tool"],
    ["Legacy Tool", "https://example.com/legacy", 0, 2019, "", "2019-01", 3, -1, 0, 0, 0, 16, [], "Old guide"],
  ],
  blueprints: [
    ["GitOps Reference", "/gitops/#ref", "/images/gitops.svg", "kubernetes", "Kubernetes", 5, "Track 5", ["Kubernetes & CNCF"], ["SRE"], "GitOps flow"],
  ],
  videos: [],
};

const indexFallbackFixture = {
  okf_version: "0.3",
  dimensions: ["Cloud Native"],
  stats: { v2_total_resources: 100 },
  categories: [
    {
      slug: "kubernetes",
      title: "Kubernetes",
      dimension: "Cloud Native",
      resource_count: 100,
      fresh_count: 12,
      top_resources: [
        { title: "Cilium", url: "https://github.com/cilium/cilium", year: "2025", pushed_at: "2026-12", stars: 5, gh_stars: 22000, gh_license: "Apache-2.0", cncf_status: "graduated", tags: ["[DE FACTO STANDARD]"], summary: "eBPF CNI" },
      ],
    },
  ],
};

const blueprintsFixture = {
  okf_version: "0.3",
  count: 1,
  blueprints: [
    { title: "GitOps Reference", deep_dive_url: "/gitops/#ref", primary_svg: "/images/gitops.svg", category_slug: "kubernetes", category_title: "Kubernetes", track_number: 5, track_title: "Track 5", clouds: ["Kubernetes & CNCF"], roles: ["SRE"], summary: "GitOps flow" },
  ],
};

function makeFetch({ exploreOk }) {
  return async (url) => {
    const u = String(url);
    if (u.endsWith("/explore-index.json")) {
      return exploreOk
        ? new Response(JSON.stringify(exploreFixture), { status: 200, headers: { "Content-Type": "application/json" } })
        : new Response("Not Found", { status: 404 });
    }
    if (u.endsWith("/index.json")) return new Response(JSON.stringify(indexFallbackFixture), { status: 200 });
    if (u.endsWith("/blueprints.json")) return new Response(JSON.stringify(blueprintsFixture), { status: 200 });
    if (u.endsWith("/categories/kubernetes.json")) {
      return new Response(JSON.stringify({ slug: "kubernetes", title: "Kubernetes", dimension: "Cloud Native", resource_count: 100, fresh_count: 12, top_tags: ["[DE FACTO STANDARD]"], resources: indexFallbackFixture.categories[0].top_resources }), { status: 200 });
    }
    if (u.endsWith("/llms.txt")) return new Response("# Nubenetes llms.txt", { status: 200 });
    return new Response("Not Found", { status: 404 });
  };
}

const fPrimary = makeFetch({ exploreOk: true });
resetMcpCachesForTest();

// OPTIONS / DELETE / GET / SSE 405 / well-known manifest
const optR = await handleMcpHttpRequest(new Request("https://mcp.example.test/mcp", { method: "OPTIONS" }), { fetchImpl: fPrimary });
assert.equal(optR.status, 204);
assert.equal(optR.headers.get("Access-Control-Allow-Origin"), "*");

const delR = await handleMcpHttpRequest(new Request("https://mcp.example.test/mcp", { method: "DELETE" }), { fetchImpl: fPrimary });
assert.equal(delR.status, 204);

const getJson = await handleMcpHttpRequest(new Request("https://mcp.example.test/mcp", { method: "GET" }), { fetchImpl: fPrimary });
assert.equal(getJson.status, 200);
assert.equal((await getJson.json()).name, "nubenetes-mcp");

const getSse = await handleMcpHttpRequest(new Request("https://mcp.example.test/mcp", { method: "GET", headers: { Accept: "text/event-stream" } }), { fetchImpl: fPrimary });
assert.equal(getSse.status, 405);

const wk = await handleMcpHttpRequest(new Request("https://mcp.example.test/.well-known/mcp.json"), { fetchImpl: fPrimary });
assert.equal(wk.status, 200);
const wkJson = await wk.json();
assert.equal(wkJson.capabilities.tools.length, 5);

const post = (body, fetchImpl = fPrimary) =>
  handleMcpHttpRequest(new Request("https://mcp.example.test/mcp", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }), { fetchImpl });

// initialize & notifications/initialized -> 202 empty body
const initR = await post({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-06-18" } });
assert.equal(initR.status, 200);
assert.equal((await initR.json()).result.protocolVersion, "2025-06-18");

const notifR = await post({ jsonrpc: "2.0", method: "notifications/initialized" });
assert.equal(notifR.status, 202);
assert.equal(await notifR.text(), "");

// Batch array
const batchR = await post([{ jsonrpc: "2.0", id: 2, method: "ping" }, { jsonrpc: "2.0", method: "notifications/cancelled" }, { jsonrpc: "2.0", id: 3, method: "tools/list" }]);
assert.equal(batchR.status, 200);
const batchData = await batchR.json();
assert.equal(batchData.length, 2);
assert.equal(batchData[1].result.tools.length, 5);

// Tools: search_resources (last_years + DSL), audit_stack_governance, list_categories, legacy alias
const sRes = await (await post({ jsonrpc: "2.0", id: 4, method: "tools/call", params: { name: "search_resources", arguments: { query: "license:restrictive", year_mode: "published", min_year: 2022, max_year: 2024 } } })).json();
const sData = JSON.parse(sRes.result.content[0].text);
assert.equal(sData.total_matches, 1);
assert.equal(sData.results[0].title, "Terraform");

const audRes = await (await post({ jsonrpc: "2.0", id: 5, method: "tools/call", params: { name: "audit_stack_governance", arguments: { tools: ["cilium", "terraform", "vault", "redis", "argocd"] } } })).json();
const audData = JSON.parse(audRes.result.content[0].text);
assert.equal(audData.results[0].status, "ok");
assert.equal(audData.results[0].cncf_status, "graduated");
assert.equal(audData.results[1].status, "flagged");
assert.ok(audData.results[1].risks.includes("restrictive_license"));
assert.ok(audData.results[1].permissive_alternatives.includes("OpenTofu"));
assert.equal(audData.results[2].status, "flagged");
assert.equal(audData.results[2].license, "BSL-1.1");
assert.ok(audData.results[2].permissive_alternatives.includes("OpenBao"));
assert.equal(audData.results[3].status, "flagged");
assert.ok(audData.results[3].permissive_alternatives.includes("Valkey"));
assert.equal(audData.results[4].status, "ok");
assert.equal(audData.results[4].url, "https://github.com/argoproj/argo-cd");
assert.equal(audData.results[4].cncf_status, "graduated");

const catRes = await (await post({ jsonrpc: "2.0", id: 6, method: "tools/call", params: { name: "list_categories", arguments: { query: "kube" } } })).json();
assert.equal(JSON.parse(catRes.result.content[0].text).total_categories, 1);

const aliasRes = await (await post({ jsonrpc: "2.0", id: 7, method: "tools/call", params: { name: "list_nubenetes_blueprints", arguments: { query: "gitops" } } })).json();
assert.equal(JSON.parse(aliasRes.result.content[0].text).total_matches, 1);

// Resources & Prompts
const rList = await (await post({ jsonrpc: "2.0", id: 8, method: "resources/list" })).json();
assert.equal(rList.result.resources.length, 3);
const rRead = await (await post({ jsonrpc: "2.0", id: 9, method: "resources/read", params: { uri: "nubenetes://portal/llms.txt" } })).json();
assert.ok(rRead.result.contents[0].text.includes("llms.txt"));

const pList = await (await post({ jsonrpc: "2.0", id: 10, method: "prompts/list" })).json();
assert.equal(pList.result.prompts.length, 2);
const pGet = await (await post({ jsonrpc: "2.0", id: 11, method: "prompts/get", params: { name: "recommend-cloud-native-stack", arguments: { use_case: "eBPF CNI", last_years: "2" } } })).json();
assert.ok(pGet.result.messages[0].content.text.includes("eBPF CNI"));

// Security & anti-DoS hardening guards
assert.equal(optR.headers.get("X-Content-Type-Options"), "nosniff");
assert.equal(optR.headers.get("X-Frame-Options"), "DENY");
assert.ok(optR.headers.get("Content-Security-Policy")?.includes("default-src 'none'"));

const badCt = await handleMcpHttpRequest(
  new Request("https://mcp.example.test/mcp", { method: "POST", headers: { "Content-Type": "text/plain" }, body: '{"jsonrpc":"2.0","id":1,"method":"ping"}' }),
  { fetchImpl: fPrimary }
);
assert.equal(badCt.status, 415);

const bigBody = JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "search_resources", arguments: { query: "a".repeat(34_000) } } });
const tooBig = await handleMcpHttpRequest(
  new Request("https://mcp.example.test/mcp", { method: "POST", headers: { "Content-Type": "application/json" }, body: bigBody }),
  { fetchImpl: fPrimary }
);
assert.equal(tooBig.status, 413);

const tooManyBatch = Array.from({ length: 11 }, (_, i) => ({ jsonrpc: "2.0", id: i + 1, method: "ping" }));
const batchErr = await post(tooManyBatch);
assert.equal(batchErr.status, 400);
assert.equal((await batchErr.json()).error.code, -32600);

const tooManyTools = Array.from({ length: 26 }, (_, i) => `tool-${i}`);
const audErr = await (await post({ jsonrpc: "2.0", id: 99, method: "tools/call", params: { name: "audit_stack_governance", arguments: { tools: tooManyTools } } })).json();
assert.equal(audErr.error.code, -32602);

// Per-IP rate limiter (120/min default; tested with maxReqPerMin=3)
const ipReq = () => handleMcpHttpRequest(
  new Request("https://mcp.example.test/mcp", { method: "POST", headers: { "Content-Type": "application/json", "CF-Connecting-IP": "203.0.113.42" }, body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "ping" }) }),
  { fetchImpl: fPrimary, maxReqPerMin: 3 }
);
assert.equal((await ipReq()).status, 200);
assert.equal((await ipReq()).status, 200);
assert.equal((await ipReq()).status, 200);
const rl4 = await ipReq();
assert.equal(rl4.status, 429);
assert.equal(rl4.headers.get("Retry-After"), "60");

// Automatic 404 fallback to index.json + blueprints.json
resetMcpCachesForTest();
const fFallback = makeFetch({ exploreOk: false });
const fbRes = await (await post({ jsonrpc: "2.0", id: 12, method: "tools/call", params: { name: "search_resources", arguments: { query: "cilium", category: "kubernetes" } } }, fFallback)).json();
const fbData = JSON.parse(fbRes.result.content[0].text);
assert.equal(fbData.source, "api-index-fallback");
assert.equal(fbData.total_matches, 1);
console.log("WORKER_MCP_OK");
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("WORKER_MCP_OK", proc.stdout)

    def test_dedicated_mcp_worker_entrypoint(self):
        script = r"""
import assert from "node:assert/strict";
import worker from "./workers/mcp/src/index.mjs";

const rootGet = await worker.fetch(new Request("https://mcp.nubenetes.com/", { method: "GET" }));
assert.equal(rootGet.status, 200);
const rootJson = await rootGet.json();
assert.equal(rootJson.url, "https://mcp.nubenetes.com/mcp");

const healthRes = await worker.fetch(new Request("https://mcp.nubenetes.com/healthz", { method: "GET" }));
assert.equal(healthRes.status, 200);
const healthJson = await healthRes.json();
assert.equal(healthJson.status, "ok");

const rootInit = await worker.fetch(new Request("https://mcp.nubenetes.com/", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-06-18" } }),
}));
assert.equal(rootInit.status, 200);
assert.equal((await rootInit.json()).result.serverInfo.name, "nubenetes-mcp");

const mcpInit = await worker.fetch(new Request("https://mcp.nubenetes.com/mcp", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ jsonrpc: "2.0", id: 2, method: "ping" }),
}));
assert.equal(mcpInit.status, 200);
assert.equal(mcpInit.headers.get("X-Content-Type-Options"), "nosniff");

const fallbackInit = await worker.fetch(new Request("https://mcp.nubenetes.workers.dev/mcp", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ jsonrpc: "2.0", id: 3, method: "ping" }),
}));
assert.equal(fallbackInit.status, 200);

const unk = await worker.fetch(new Request("https://mcp.nubenetes.com/unknown", { method: "GET" }));
assert.equal(unk.status, 404);
console.log("DEDICATED_MCP_WORKER_OK");
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("DEDICATED_MCP_WORKER_OK", proc.stdout)

    def test_explore_js_smart_lenses_year_range_dsl_and_export(self):
        script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

class MockEl {
  constructor(tag = "div", id = "", attrs = {}) {
    this.tagName = tag.toUpperCase();
    this.id = id;
    this._attrs = Object.assign({}, attrs);
    this.dataset = {};
    this.hidden = Boolean(attrs.hidden);
    this.value = attrs.value || "";
    this.textContent = "";
    this._html = "";
    this.listeners = {};
    this.children = [];
  }
  get innerHTML() { return this._html; }
  set innerHTML(v) { this._html = String(v); }
  getAttribute(k) {
    if (k === "id") return this.id;
    return Object.prototype.hasOwnProperty.call(this._attrs, k) ? this._attrs[k] : null;
  }
  setAttribute(k, v) { this._attrs[k] = String(v); }
  removeAttribute(k) { delete this._attrs[k]; }
  addEventListener(type, fn) {
    (this.listeners[type] = this.listeners[type] || []).push(fn);
  }
  click() {
    (this.listeners.click || []).forEach(fn => fn.call(this, { preventDefault() {}, target: this }));
  }
  dispatch(type) {
    (this.listeners[type] || []).forEach(fn => fn.call(this, { preventDefault() {}, target: this }));
  }
  focus() {}
}

const byId = {};
const scopeBtns = ["all", "resources", "blueprints", "videos"].map(s => new MockEl("button", "", { "data-exp-scope": s, "aria-pressed": s === "all" ? "true" : "false" }));
const lensBtns = ["fresh", "license-risk"].map(l => new MockEl("button", "", { "data-exp-lens": l, "aria-pressed": "false" }));
const horizonBtns = ["all", "1y", "3y", "4y"].map(h => new MockEl("button", "", { "data-exp-horizon": h, "aria-pressed": h === "all" ? "true" : "false" }));
const ymodeBtns = ["eff", "pub", "push"].map(m => new MockEl("button", "", { "data-exp-ymode": m, "aria-pressed": m === "eff" ? "true" : "false" }));
const facetBtns = ["INCLUDE_PUSH", "INCLUDE_UNDATED", "PERMISSIVE"].map(f => new MockEl("button", "", { "data-exp-f": f, "aria-pressed": f === "INCLUDE_PUSH" ? "true" : "false" }));

["nb-exp-search", "nb-exp-clear", "nb-exp-dim", "nb-exp-cat", "nb-exp-y1", "nb-exp-y2", "nb-exp-sort",
 "nb-exp-status", "nb-exp-results", "nb-exp-more", "nb-exp-reset", "nb-exp-share", "nb-exp-copy-md",
 "nb-exp-dl-csv", "nb-exp-dl-json"].forEach(id => {
  byId[id] = new MockEl(id.includes("dim") || id.includes("cat") || id.includes("sort") ? "select" : "div", id);
});
byId["nb-exp-sort"].value = "impact";
byId["nb-exp-dim"].value = "all";
byId["nb-exp-cat"].value = "all";

const root = new MockEl("div", "nb-explore-app");
const mcpDialog = new MockEl("dialog", "nb-mcp-dialog", { "data-mcp-url": "https://mcp.nubenetes.com/mcp", closedby: "any" });
mcpDialog.open = false;
mcpDialog.showModal = function () { this.open = true; this.setAttribute("open", ""); };
mcpDialog.close = function () { this.open = false; };
const mcpTabs = ["nb-mcp-tab-claude", "nb-mcp-tab-cursor"].map((id, i) => new MockEl("button", id, { role: "tab", "aria-selected": i === 0 ? "true" : "false" }));
const mcpPanels = ["nb-mcp-tab-claude", "nb-mcp-tab-cursor"].map((lbl, i) => new MockEl("div", "", { role: "tabpanel", "aria-labelledby": lbl, hidden: i > 0 }));
const mcpPingBtn = new MockEl("button", "nb-mcp-ping-btn");
const mcpPingOut = new MockEl("p", "nb-mcp-ping-out");
const mcpOpenBtn = new MockEl("button", "nb-exp-mcp-btn");
const mcpCloseBtn = new MockEl("button", "", { class: "nb-mcp-dialog__close" });
mcpDialog.querySelector = sel => {
  if (sel === "#nb-mcp-ping-btn") return mcpPingBtn;
  if (sel === "#nb-mcp-ping-out") return mcpPingOut;
  if (sel === ".nb-mcp-dialog__close") return mcpCloseBtn;
  return null;
};
mcpDialog.querySelectorAll = sel => {
  if (sel === '[role="tab"]') return mcpTabs;
  if (sel === '[role="tabpanel"]') return mcpPanels;
  return [];
};
byId["nb-mcp-dialog"] = mcpDialog;
byId["nb-exp-mcp-btn"] = mcpOpenBtn;
root.querySelector = sel => sel.startsWith("#") ? (byId[sel.slice(1)] || null) : null;
root.querySelectorAll = sel => {
  if (sel === "[data-exp-scope]") return scopeBtns;
  if (sel === "[data-exp-lens]") return lensBtns;
  if (sel === "[data-exp-horizon]") return horizonBtns;
  if (sel === "[data-exp-ymode]") return ymodeBtns;
  if (sel === "[data-exp-f]") return facetBtns;
  return [];
};

let copiedText = "";
let domReadyCb = null;
const mockPayload = {
  meta: { current_year: 2027, fresh_min_year: 2025, fresh_max_year: 2027 },
  dimensions: ["Cloud Native", "IaC"],
  categories: [["kubernetes", "Kubernetes", 0], ["terraform", "Terraform", 1]],
  licenses: ["", "Apache-2.0", "BSL-1.1"],
  tags: ["[DE FACTO STANDARD]", "[CNCF GRADUATED]"],
  resources: [
    ["Cilium Fresh", "https://github.com/cilium/cilium", 0, 2025, "2026-12", "2026-11-01", 5, 22000, 1, 1, 1, 1, [0, 1], "eBPF CNI"],
    ["Terraform Mid", "https://github.com/hashicorp/terraform", 1, 2023, "", "2023-08-01", 5, 42000, 2, 2, 0, 1, [0], "IaC tool"],
    ["Classic Guide", "https://example.com/classic", 0, 2019, "", "2019-04-01", 3, -1, 0, 0, 0, 16, [], "Old classic"]
  ],
  blueprints: [
    ["K8s Reference Blueprint", "/kubernetes/#ref", "/images/ref.svg", "kubernetes", "Kubernetes", 1, "Track 1", ["Kubernetes & CNCF"], ["SRE"], "Ref SVG"]
  ],
  videos: []
};

const win = {
  location: { href: "https://nubenetes.com/explore/#connect-mcp", pathname: "/explore/", search: "", hash: "#connect-mcp" },
  history: { replaceState() {} },
  fetch: (url) => {
    if (String(url).endsWith("/mcp")) {
      return Promise.resolve({ ok: true, json: () => Promise.resolve({ result: { tools: [{ name: "search_resources" }, { name: "list_categories" }] } }) });
    }
    return Promise.resolve({ ok: true, json: () => Promise.resolve(mockPayload) });
  },
  navigator: { clipboard: { writeText: txt => { copiedText = txt; return Promise.resolve(); } } },
  URL,
  URLSearchParams,
  setTimeout: (fn) => { fn(); return 0; },
  clearTimeout: () => {},
  addEventListener: () => {},
  removeEventListener: () => {},
  document: null
};
win.document = {
  getElementById: id => id === "nb-explore-app" ? root : (byId[id] || null),
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener: (ev, fn) => { if (ev === "DOMContentLoaded") domReadyCb = fn; },
  createElement: () => new MockEl()
};
win.window = win;
const ctx = vm.createContext(Object.assign({}, win, {
  document: win.document,
  navigator: win.navigator,
  location: win.location,
  history: win.history,
  fetch: win.fetch,
  console
}));

vm.runInContext(fs.readFileSync("docs/static/v2_filter.js", "utf8"), ctx);
vm.runInContext(fs.readFileSync("docs/static/v2_explore.js", "utf8"), ctx);

(async () => {
  assert(typeof domReadyCb === "function", "DOMContentLoaded listener missing");
  domReadyCb();
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));

  const cardTitles = () => (byId["nb-exp-results"].innerHTML.match(/nb-exp-card__title[^>]*>([^<]+)</g) || [])
    .map(s => s.replace(/^.*?>/, "").replace(/<$/, ""));

  const initial = cardTitles();
  assert.strictEqual(initial.length, 4, "Expected 4 initial items, got " + JSON.stringify(initial));

  // Smart Lens: license-risk -> BSL-1.1 item only
  lensBtns[1].click();
  const risk = cardTitles();
  assert.deepStrictEqual(risk, ["Terraform Mid"]);

  // Reset + custom year range 2022..2024 on resources scope -> Terraform Mid
  byId["nb-exp-reset"].click();
  scopeBtns[1].click();
  byId["nb-exp-y1"].value = "2022";
  byId["nb-exp-y1"].dispatch("input");
  byId["nb-exp-y2"].value = "2024";
  byId["nb-exp-y2"].dispatch("input");
  const range = cardTitles();
  assert.deepStrictEqual(range, ["Terraform Mid"]);

  // Reset + Query DSL: license:permissive year:>=2025 -> Cilium Fresh
  byId["nb-exp-reset"].click();
  scopeBtns[1].click();
  byId["nb-exp-search"].value = "license:permissive year:>=2025";
  byId["nb-exp-search"].dispatch("input");
  const dsl = cardTitles();
  assert.deepStrictEqual(dsl, ["Cilium Fresh"]);

  // Copy Markdown button exports bullet list
  byId["nb-exp-copy-md"].click();
  await new Promise(r => setImmediate(r));
  assert(copiedText.includes("- **(2025)** [Cilium Fresh](https://github.com/cilium/cilium)"), "Unexpected clipboard Markdown: " + copiedText);

  // Horizon 1y (effective) includes Cilium Fresh (pushed 2026-12), 1y (pub) excludes it!
  byId["nb-exp-reset"].click();
  scopeBtns[1].click();
  horizonBtns[1].click();
  assert.deepStrictEqual(cardTitles(), ["Cilium Fresh"]);
  ymodeBtns[1].click();
  assert.deepStrictEqual(cardTitles(), []);

  // Horizon 4y (pub) includes Terraform Mid (2023) & Cilium Fresh (2025)
  horizonBtns[3].click();
  const h4 = cardTitles().sort();
  assert.deepStrictEqual(h4, ["Cilium Fresh", "Terraform Mid"]);

  // MCP dialog auto-opened via #connect-mcp, tab switch, and live ping test
  assert.strictEqual(mcpDialog.open, true, "MCP dialog should auto-open on #connect-mcp");
  mcpTabs[1].click();
  assert.strictEqual(mcpTabs[1].getAttribute("aria-selected"), "true");
  assert.strictEqual(mcpPanels[0].getAttribute("hidden"), "until-found");
  assert.strictEqual(mcpPanels[1].hidden, false);
  mcpPingBtn.click();
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));
  assert(mcpPingOut.textContent.includes("2 tools ready"), "Unexpected ping output: " + mcpPingOut.textContent);
  console.log("EXPLORE_VM_OK");
})().catch(err => { console.error(err); process.exit(1); });
"""
        proc = subprocess.run(["node", "-e", script], cwd=str(ROOT), capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("EXPLORE_VM_OK", proc.stdout)

    def test_mcp_last_years_hyphen_range_and_pub_mode(self):
        if not EXPLORE_JSON.is_file():
            self.skipTest("explore-index.json not present")
        r1 = handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 10,
            "method": "tools/call",
            "params": {
                "name": "search_resources",
                "arguments": {"query": "kubernetes", "last_years": 3, "year_mode": "published", "limit": 5},
            },
        })
        self.assertFalse(r1["result"]["isError"])
        d1 = json.loads(r1["result"]["content"][0]["text"])
        for it in d1["results"]:
            self.assertGreaterEqual(it["published_year"], 2024)

        r2 = handle_mcp_request({
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {
                "name": "search_resources",
                "arguments": {"query": "pub:2021-2023", "limit": 5},
            },
        })
        self.assertFalse(r2["result"]["isError"])
        d2 = json.loads(r2["result"]["content"][0]["text"])
        self.assertGreater(d2["total_matches"], 0)
        for it in d2["results"]:
            self.assertTrue(2021 <= it["published_year"] <= 2023)

    def test_advisor_natural_language_year_bounds(self):
        script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const win = {
  location: { href: "https://nubenetes.com/", pathname: "/", search: "", hash: "" },
  history: { replaceState() {} },
  addEventListener() {},
  removeEventListener() {},
  document: {
    readyState: "complete",
    getElementById: () => null,
    querySelector: () => null,
    querySelectorAll: () => [],
    addEventListener() {}
  }
};
win.window = win;
const ctx = vm.createContext(Object.assign({}, win, { console }));
vm.runInContext(fs.readFileSync("docs/static/v2_advisor.js", "utf8"), ctx);
const fn = win.NubenetesAdvisor._extractQueryYearBoundsForTest;
const y = new Date().getFullYear();
const norm = v => (v ? { min: v.min, max: v.max } : null);
assert.deepStrictEqual(norm(fn("herramientas de kubernetes del último año")), { min: y - 1, max: y });
assert.deepStrictEqual(norm(fn("recomienda CNI de los últimos 3 años")), { min: y - 3, max: y });
assert.deepStrictEqual(norm(fn("last 4 years observability")), { min: y - 4, max: y });
assert.deepStrictEqual(norm(fn("enlaces entre 2021 y 2023")), { min: 2021, max: 2023 });
assert.deepStrictEqual(norm(fn("compare tools 2020-2022")), { min: 2020, max: 2022 });
assert.strictEqual(norm(fn("best kubernetes networking")), null);
console.log("ADV_NL_OK");
"""
        proc = subprocess.run(["node", "-e", script], cwd=str(ROOT), capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("ADV_NL_OK", proc.stdout)

    def test_mcp_ux_visibility_across_homepage_nav_hub_and_advisor(self):
        idx_txt = (ROOT / "v2-docs" / "index.md").read_text(encoding="utf-8")
        for token in (
            "nb-hero-mcp-strip",
            'id="nb-hero-mcp-url"',
            "https://mcp.nubenetes.com/mcp",
            'command="--copy" commandfor="nb-hero-mcp-url"',
            "nb-home-mcp-card",
            'id="nb-home-mcp-cli"',
            "[🔌 Public MCP Server](mcp.md)",
            'href="/mcp/"',
        ):
            self.assertIn(token, idx_txt, f"Missing {token!r} in v2-docs/index.md")

        # Dedicated English /mcp/ setup & usage guide checks (modeled on brechas.es/conectar/)
        mcp_md = (ROOT / "v2-docs" / "mcp.md").read_text(encoding="utf-8")
        self.assertIn("# Connect Your AI to Nubenetes", mcp_md)
        self.assertNotIn("\n\n\n", mcp_md, "Excessive blank lines found in v2-docs/mcp.md")
        for heading in [ln for ln in mcp_md.splitlines() if ln.startswith(("## ", "### "))]:
            self.assertNotIn("&", heading, f"Ampersand forbidden in heading (Mandate 32): {heading}")
            self.assertTrue(all(ord(ch) < 128 or ch in "–—·’‘" for ch in heading), f"Emoji/symbol forbidden in heading: {heading}")
        for tok in (
            "nb-mcp-magic-prompt",
            "Connect via App and Editor UI",
            "Google Antigravity (App and IDE)",
            "Cursor (Settings UI)",
            "VS Code and GitHub Copilot (Command Palette UI)",
            "Perplexity and Mistral Le Chat",
            "claude.ai/customize/connectors",
            "ChatGPT",
            "agy mcp add nubenetes https://mcp.nubenetes.com/mcp",
            "serverUrl",
            "codex mcp add nubenetes --url https://mcp.nubenetes.com/mcp",
            "claude mcp add --transport http nubenetes https://mcp.nubenetes.com/mcp",
            "nb-mcp-example-details",
            "Power Query DSL Cheat Sheet",
            "nb-mcp-q1",
            "nb-mcp-q2",
            "nb-mcp-q3",
            "nb-mcp-q4",
            "nb-mcp-q5",
            "nb-mcp-q6",
            "Before You Rely on an Answer",
            "nb-mcp-guide-ping-btn",
        ):
            self.assertIn(tok, mcp_md, f"Missing {tok!r} in v2-docs/mcp.md")

        v2_mkdocs = (ROOT / "v2-mkdocs.yml").read_text(encoding="utf-8")
        self.assertIn("mcp.md", v2_mkdocs)

        well_known = json.loads((ROOT / "v2-docs" / ".well-known" / "mcp.json").read_text(encoding="utf-8"))
        self.assertEqual(well_known.get("homepage"), "https://nubenetes.com/mcp/")

        main_html = (ROOT / "docs" / "overrides" / "main.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(main_html.count('href="/mcp/"'), 4)
        for block_id in ("nb-pop-guide", "nb-pop-aidata", "nb-pop-dev"):
            self.assertIn(block_id, main_html)
            seg = main_html.split(f'id="{block_id}"', 1)[1].split('<span class="nb-quicknav__group">', 1)[0]
            self.assertIn('href="/mcp/"', seg, f"Missing /mcp/ link in #{block_id}")

        ai_hub = (ROOT / "v2-docs" / "ai-agents-mcp.md").read_text(encoding="utf-8")
        self.assertIn("Live Public Nubenetes MCP Server", ai_hub)
        self.assertIn("https://mcp.nubenetes.com/mcp", ai_hub)
        self.assertIn("(mcp.md)", ai_hub)

        adv_js = (ROOT / "docs" / "static" / "v2_advisor.js").read_text(encoding="utf-8")
        self.assertIn("nb-advisor-mcp-link", adv_js)
        self.assertIn('"/mcp/"', adv_js)

        css_txt = (ROOT / "docs" / "static" / "v2_elite.css").read_text(encoding="utf-8")
        self.assertIn(".md-code__button", css_txt)
        self.assertIn("white-space: pre-wrap !important", css_txt)
        self.assertIn("flex: 0 0 auto", css_txt)

        # Verify v2_explore.js registers global --copy handler & /mcp/ live ping button without #nb-explore-app
        script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
let domReadyCb = null;
const docListeners = {};
const pingListeners = {};
const pingBtn = {
  dataset: {},
  getAttribute: (k) => (k === "data-mcp-url" ? "https://mcp.nubenetes.com/mcp" : null),
  addEventListener: (ev, fn) => { (pingListeners[ev] = pingListeners[ev] || []).push(fn); }
};
const pingOut = { textContent: "", className: "" };
const win = {
  location: { href: "https://nubenetes.com/mcp/", pathname: "/mcp/", search: "", hash: "" },
  CommandEvent: function CommandEvent() {},
  navigator: {},
  fetch: () => Promise.resolve({
    ok: true,
    json: () => Promise.resolve({ result: { tools: [{ name: "search_resources" }, { name: "list_categories" }] } })
  }),
  addEventListener: () => {},
  removeEventListener: () => {},
  document: {
    getElementById: (id) => id === "nb-mcp-guide-ping-btn" ? pingBtn : (id === "nb-mcp-guide-ping-out" ? pingOut : null),
    addEventListener: (ev, fn) => {
      if (ev === "DOMContentLoaded") domReadyCb = fn;
      (docListeners[ev] = docListeners[ev] || []).push(fn);
    }
  }
};
win.window = win;
const ctx = vm.createContext(Object.assign({}, win, {
  document: win.document,
  navigator: win.navigator,
  fetch: win.fetch,
  console
}));
vm.runInContext(fs.readFileSync("docs/static/v2_explore.js", "utf8"), ctx);
assert(typeof domReadyCb === "function", "DOMContentLoaded listener missing");
domReadyCb();
assert((docListeners.command || []).length >= 1, "Global command listener must be registered without #nb-explore-app");
assert((pingListeners.click || []).length === 1, "Guide ping button must bind without #nb-explore-app");
(async () => {
  pingListeners.click[0]();
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));
  assert(pingOut.textContent.includes("2 tools ready"), "Unexpected guide ping output: " + pingOut.textContent);
  console.log("GLOBAL_COPY_AND_GUIDE_PING_OK");
})().catch(e => { console.error(e); process.exit(1); });
"""
        proc = subprocess.run(["node", "-e", script], cwd=str(ROOT), capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("GLOBAL_COPY_AND_GUIDE_PING_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
