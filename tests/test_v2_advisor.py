import json
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADVISOR_INDEX = ROOT / "v2-docs" / "api" / "advisor-index.json"
BLUEPRINTS_JSON = ROOT / "v2-docs" / "api" / "blueprints.json"
API_INDEX = ROOT / "v2-docs" / "api" / "index.json"
INDEX_MD = ROOT / "v2-docs" / "index.md"
MAIN_HTML = ROOT / "docs" / "overrides" / "main.html"
FILTER_JS = ROOT / "docs" / "static" / "v2_filter.js"
ADVISOR_JS = ROOT / "docs" / "static" / "v2_advisor.js"
ELITE_CSS = ROOT / "docs" / "static" / "v2_elite.css"
FINOPS_GUARD_MJS = ROOT / "workers" / "advisor-proxy" / "src" / "finops_guard.mjs"


class TestV2Advisor(unittest.TestCase):
    def test_advisor_index_schema_counts_and_size(self):
        self.assertTrue(ADVISOR_INDEX.is_file(), "v2-docs/api/advisor-index.json must exist")
        raw_bytes = ADVISOR_INDEX.read_bytes()
        self.assertLess(len(raw_bytes), 500_000, f"advisor-index.json too large: {len(raw_bytes)} bytes")

        data = json.loads(raw_bytes.decode("utf-8"))
        self.assertEqual(data.get("okf_version"), "0.3")
        fg = data.get("finops_guard") or {}
        self.assertEqual(fg.get("max_monthly_eur"), 3.0)
        self.assertEqual(fg.get("currency"), "EUR")
        self.assertEqual(fg.get("allowed_model"), "gemini-flash-lite-latest")
        self.assertFalse(fg.get("grounding_enabled"))
        self.assertEqual(fg.get("thinking_budget"), 0)

        syns = data.get("multilingual_synonyms") or {}
        for term in ("vmware", "salir de vmware", "observabilidad", "seguridad", "costes", "mcp", "rag"):
            self.assertIn(term, syns)

        cats = data.get("categories") or []
        self.assertGreaterEqual(len(cats), 160)
        with open(API_INDEX, "r", encoding="utf-8") as fh:
            api_idx = json.load(fh)
        self.assertEqual(api_idx["endpoints"].get("api_advisor_index"), "https://nubenetes.com/api/advisor-index.json")
        self.assertEqual(len(cats), len(api_idx["categories"]))

        # At least some categories should include companion video tracks
        cats_with_videos = [c for c in cats if c.get("videos")]
        self.assertGreaterEqual(len(cats_with_videos), 10)

        with open(BLUEPRINTS_JSON, "r", encoding="utf-8") as fh:
            bp_data = json.load(fh)
        self.assertEqual(len(data.get("blueprints") or []), len(bp_data.get("blueprints") or []))

    def test_ux_invariants_quicknav_single_row_and_wave4_to_6_preserved(self):
        main_txt = MAIN_HTML.read_text(encoding="utf-8")
        # Meta tags present
        self.assertIn('name="nb-advisor-endpoint"', main_txt)
        self.assertIn('name="nb-advisor-max-eur"', main_txt)
        self.assertIn("_nb_adv.max_monthly_eur or '3.00'", main_txt)
        v2_yml = (ROOT / "v2-mkdocs.yml").read_text(encoding="utf-8")
        self.assertIn('max_monthly_eur: "3.00"', v2_yml)

        # Discreet public UI labels (avoid inviting rate-limit probing in drawer chrome)
        adv_txt = ADVISOR_JS.read_text(encoding="utf-8")
        self.assertIn("✨ Grounded Edge AI", adv_txt)
        self.assertNotIn("Cap Reached", adv_txt)
        self.assertNotIn("Hard FinOps safeguard:", adv_txt)
        self.assertNotIn("/mo Guard", adv_txt)
        self.assertNotIn("Optional Edge Worker Endpoint Override", adv_txt)
        self.assertNotIn('safeStorageGet("nb_advisor_endpoint")', adv_txt)

        # Studio workbench, resize handle, rich Markdown, Copy Answer & session persistence invariants
        for marker in (
            "nb-advisor-expand-btn",
            "nb-advisor-resize-handle",
            "nb_advisor_session_v1",
            "copyAnswer",
            "toggleExpanded",
            "isCoarseOrMobileViewport",
            "syncMobileVisualViewport",
        ):
            self.assertIn(marker, adv_txt)
        self.assertNotIn('setAttribute("autofocus"', adv_txt)
        css_txt = ELITE_CSS.read_text(encoding="utf-8")
        for css_marker in (
            ".nb-advisor-dialog.is-expanded",
            ".nb-advisor-dialog [hidden]",
            "100dvh",
            "min-block-size: 0",
            "@container advisor-msg",
            ".nb-advisor-resize-handle",
            "-webkit-user-select: none",
            ".nb-advisor-table-wrap",
            ".nb-advisor-codeblock",
        ):
            self.assertIn(css_marker, css_txt)

        # #nb-guide-advisor-btn lives inside #nb-pop-guide
        guide_m = re.search(r'<div class="nb-quicknav__menu" id="nb-pop-guide" popover>(.*?)</div>', main_txt, re.DOTALL)
        self.assertIsNotNone(guide_m)
        self.assertIn('id="nb-guide-advisor-btn"', guide_m.group(1))

        # .nb-quicknav__inner contains ZERO direct buttons/links outside .nb-quicknav__group spans
        from html.parser import HTMLParser

        class QuickNavParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.depth = 0
                self.in_inner = False
                self.inner_depth = 0
                self.direct_controls = []

            def handle_starttag(self, tag, attrs):
                attr_d = dict(attrs)
                cls = attr_d.get("class", "")
                if tag == "div" and "nb-quicknav__inner" in cls.split():
                    self.in_inner = True
                    self.inner_depth = self.depth
                elif self.in_inner and self.depth == self.inner_depth + 1 and tag in ("button", "a"):
                    self.direct_controls.append((tag, attr_d))
                self.depth += 1

            def handle_endtag(self, tag):
                self.depth -= 1
                if self.in_inner and self.depth == self.inner_depth:
                    self.in_inner = False

        qn_parser = QuickNavParser()
        qn_parser.feed(main_txt)
        self.assertEqual(qn_parser.direct_controls, [], f"Direct controls found in .nb-quicknav__inner: {qn_parser.direct_controls}")
        self.assertNotIn('id="nb-advisor-open"', main_txt)

        # Wave 4, 5, 6 homepage elements preserved alongside advisor trigger
        idx_txt = INDEX_MD.read_text(encoding="utf-8")
        for token in (
            "nb-hero-omnisearch",
            "nb-hero-search-trigger",
            "nb-hero-advisor-trigger",
            "nb-hero-omnisearch__ai-pitch",
            "data-advisor-q=",
            "nb-start-tracks-wrap",
            "nb-role-paths",
            "nb-dm-controls",
        ):
            self.assertIn(token, idx_txt, f"Missing {token} in v2-docs/index.md")

        # CSS keeps .nb-advisor-dialog closed-safe (no unconditional display: flex)
        css_txt = ELITE_CSS.read_text(encoding="utf-8")
        base_dlg = re.search(r"\.nb-advisor-dialog\s*\{([^}]*)\}", css_txt)
        self.assertIsNotNone(base_dlg)
        self.assertNotIn("display: flex", base_dlg.group(1))
        self.assertIn(".nb-advisor-dialog[open]", css_txt)
        self.assertIn(".nb-header-advisor-btn", css_txt)
        self.assertIn(".nb-quicknav__menu-item-btn", css_txt)
        self.assertIn(".v2-intel-chip--advisor", css_txt)
        self.assertIn(".nb-hero-omnisearch__ai-pitch", css_txt)

        # JS mounts #nb-advisor-open in .md-header__inner, hub chip in .v2-cat-intel__stats, and rescue button in .nb-search-rescue
        filter_txt = FILTER_JS.read_text(encoding="utf-8")
        self.assertIn('document.querySelector(".md-header__inner")', filter_txt)
        self.assertIn('document.querySelector(".v2-cat-intel__stats")', filter_txt)
        self.assertIn("data-nb-hub-advisor", filter_txt)
        self.assertIn("data-nb-rescue-advisor", filter_txt)

        # Deploy script syntax check
        deploy_sh = ROOT / "workers" / "advisor-proxy" / "deploy_case_b.sh"
        self.assertTrue(deploy_sh.is_file())
        sh_chk = subprocess.run(["bash", "-n", str(deploy_sh)], capture_output=True, text=True, check=False)
        self.assertEqual(sh_chk.returncode, 0, sh_chk.stderr)

        # Worker index uses Gemini 3/4 thinkingLevel and omits deprecated temperature parameter
        worker_idx = (ROOT / "workers" / "advisor-proxy" / "src" / "index.mjs").read_text(encoding="utf-8")
        self.assertIn("thinkingLevel", worker_idx)
        self.assertNotIn("temperature:", worker_idx)

    def test_finops_guard_hard_3_eur_atomic_ledger_torture(self):
        script = f"""
import assert from "node:assert/strict";
import {{ pathToFileURL }} from "node:url";

const mod = await import({json.dumps(FINOPS_GUARD_MJS.as_uri())});
const {{
  ABSOLUTE_MAX_MONTHLY_MICROS,
  FinOpsLedgerEngine,
  parseCapMicros,
  resolveCaps,
  estimateWorstCaseMicros,
  computeActualUsageMicros,
}} = mod;

// 1. Hard immutable ceiling clamps > €3.00 and invalid inputs fail closed to 0
assert.equal(ABSOLUTE_MAX_MONTHLY_MICROS, 3_000_000);
assert.equal(resolveCaps({{ MAX_MONTHLY_EUR: "50.00" }}).monthlyCapMicros, 3_000_000);
assert.equal(resolveCaps({{ MAX_MONTHLY_EUR: "3.01" }}).monthlyCapMicros, 3_000_000);
assert.equal(resolveCaps({{ MAX_MONTHLY_EUR: "abc" }}).monthlyCapMicros, 0);
assert.equal(resolveCaps({{ MAX_MONTHLY_EUR: "-1.00" }}).monthlyCapMicros, 0);
assert.equal(parseCapMicros("2.50", 3_000_000, 3_000_000), 2_500_000);

// 2. Dynamic Lite/Flash/Helium allowed; expensive Pro/Frontier/unknown models strictly fail with MODEL_FORBIDDEN
assert.ok(estimateWorstCaseMicros(2000, "gemini-3.5-flash-lite") > 0);
assert.ok(estimateWorstCaseMicros(2000, "gemini-flash-lite-latest") > 0);
assert.ok(estimateWorstCaseMicros(2000, "gemini-2.5-flash-lite") > 0);
assert.ok(estimateWorstCaseMicros(2000, "gemini-helium") > 0);
assert.ok(estimateWorstCaseMicros(2000, "gemini-flash-latest") > 0);
// Modern Gen-3.5+ Lite output rate is conservatively 2500 micros/1k (€2.50/1M) vs legacy Gen-2.5 1000 micros/1k
assert.ok(
  computeActualUsageMicros({{ promptTokenCount: 1000, candidatesTokenCount: 1000, totalTokenCount: 2000 }}, "gemini-3.5-flash-lite", 9999) === 2850,
  "gemini-3.5-flash-lite must bill 350/2500 micros per 1k"
);
assert.throws(() => estimateWorstCaseMicros(2000, "gemini-4-carbon"), (e) => e.code === "MODEL_FORBIDDEN");
assert.throws(() => estimateWorstCaseMicros(2000, "gemini-4-neon"), (e) => e.code === "MODEL_FORBIDDEN");
assert.throws(() => estimateWorstCaseMicros(2000, "gemini-3.1-pro-preview"), (e) => e.code === "MODEL_FORBIDDEN");
assert.throws(() => estimateWorstCaseMicros(2000, "gemini-2.5-pro"), (e) => e.code === "MODEL_FORBIDDEN");
assert.throws(() => estimateWorstCaseMicros(2000, "unknown-model-xyz"), (e) => e.code === "MODEL_FORBIDDEN");

// 3. Thinking tokens & unaccounted totalTokenCount delta billed at output rate
const baseCost = computeActualUsageMicros(
  {{ promptTokenCount: 2000, candidatesTokenCount: 500, totalTokenCount: 2500 }},
  "gemini-2.5-flash-lite",
  5000
);
const thinkingCost = computeActualUsageMicros(
  {{ promptTokenCount: 2000, candidatesTokenCount: 500, thoughtsTokenCount: 1000, totalTokenCount: 3500 }},
  "gemini-2.5-flash-lite",
  5000
);
const deltaCost = computeActualUsageMicros(
  {{ promptTokenCount: 2000, candidatesTokenCount: 500, totalTokenCount: 3500 }},
  "gemini-2.5-flash-lite",
  5000
);
assert.ok(thinkingCost > baseCost, "thoughtsTokenCount must increase cost");
assert.equal(thinkingCost, deltaCost, "unaccounted totalTokenCount delta must match output rate");

// Missing usageMetadata settles fail-closed at worstCaseMicros
assert.equal(computeActualUsageMicros(null, "gemini-2.5-flash-lite", 4321), 4321);

// 4. Daily sub-cap (€0.15/day) stops single-day drain before exhausting €3.00/month
let now = Date.UTC(2027, 0, 1, 12, 0, 0);
const dailyEngine = new FinOpsLedgerEngine(null, now);
let dailyBlocked = false;
for (let i = 0; i < 400; i += 1) {{
  const r = dailyEngine.checkAndReserve({{
    nowMs: now + i * 100,
    ipHash: "ip_" + i,
    promptUtf8Bytes: 12000,
    modelName: "gemini-2.5-flash-lite",
    env: {{ MAX_MONTHLY_EUR: "3.00", MAX_DAILY_EUR: "0.15" }},
  }});
  if (!r.allowed) {{
    assert.equal(r.reason, "daily_cap_reached");
    dailyBlocked = true;
    break;
  }}
  dailyEngine.settle({{
    reservationId: r.reservationId,
    nowMs: now + i * 100,
    usageMetadata: {{ promptTokenCount: 4000, candidatesTokenCount: 800, totalTokenCount: 4800 }},
  }});
}}
assert.ok(dailyBlocked, "Daily cap must trip before draining month");
assert.ok(dailyEngine.state.spentDayMicros <= 150_000, "spentDayMicros must never exceed €0.15");

// 5. Expired/crashed in-flight reservation (>90s) commits 100% of worstCaseMicros
const crashEngine = new FinOpsLedgerEngine(null, now);
const cr = crashEngine.checkAndReserve({{
  nowMs: now,
  ipHash: "crash_ip",
  promptUtf8Bytes: 6000,
  modelName: "gemini-2.5-flash-lite",
  env: {{ MAX_MONTHLY_EUR: "3.00", MAX_DAILY_EUR: "0.15" }},
}});
assert.ok(cr.allowed);
assert.equal(crashEngine.state.spentMonthMicros, 0);
crashEngine.sweepExpiredReservations(now + 91_000);
assert.equal(crashEngine.state.spentMonthMicros, cr.worstCaseMicros);

// 6. Per-IP sliding window rate limits (6/min)
const ipEngine = new FinOpsLedgerEngine(null, now);
for (let i = 0; i < 6; i += 1) {{
  const ok = ipEngine.checkAndReserve({{ nowMs: now + i * 1000, ipHash: "same_ip", promptUtf8Bytes: 1000 }});
  assert.ok(ok.allowed);
  ipEngine.settle({{ reservationId: ok.reservationId, nowMs: now + i * 1000, usageMetadata: {{ promptTokenCount: 200, candidatesTokenCount: 100, totalTokenCount: 300 }} }});
}}
const blockedIp = ipEngine.checkAndReserve({{ nowMs: now + 7000, ipHash: "same_ip", promptUtf8Bytes: 1000 }});
assert.equal(blockedIp.allowed, false);
assert.equal(blockedIp.reason, "ip_rate_limited_minute");

// 7. 1200-request multi-day burst torture test with MAX_MONTHLY_EUR="999.00" (clamped to €3.00!)
const torture = new FinOpsLedgerEngine(null, Date.UTC(2027, 0, 1, 0, 0, 0));
let paidAccepted = 0;
let monthlyBlocks = 0;
for (let req = 0; req < 1200; req += 1) {{
  const dayOffset = Math.floor(req / 45) % 28; // spreads across Jan 2027 days
  const ts = Date.UTC(2027, 0, 1 + dayOffset, 10, req % 59, 0);
  const res = torture.checkAndReserve({{
    nowMs: ts,
    ipHash: "u_" + req,
    promptUtf8Bytes: 40000, // heavy prompt (~€0.0036 worst-case + actual)
    modelName: "gemini-2.5-flash-lite",
    env: {{ MAX_MONTHLY_EUR: "999.00", MAX_DAILY_EUR: "0.50" }},
  }});
  if (res.allowed) {{
    paidAccepted += 1;
    // Simulate extreme worst-case response every call
    torture.settle({{
      reservationId: res.reservationId,
      nowMs: ts,
      usageMetadata: {{ promptTokenCount: 18000, candidatesTokenCount: 850, thoughtsTokenCount: 400, totalTokenCount: 19250 }},
    }});
  }} else if (res.reason === "monthly_cap_reached") {{
    monthlyBlocks += 1;
  }}
  assert.ok(
    torture.state.spentMonthMicros <= 3_000_000,
    `OVERSHOOT DETECTED: ${{torture.state.spentMonthMicros}} > 3000000`
  );
}}
assert.ok(paidAccepted > 0 && monthlyBlocks > 0, `Torture run must accept calls then trip monthly cap (accepted=${{paidAccepted}}, monthlyBlocks=${{monthlyBlocks}}, spent=${{torture.state.spentMonthMicros}})`);
assert.ok(torture.state.spentMonthMicros <= 3_000_000);
console.log(JSON.stringify({{ ok: true, paidAccepted, monthlyBlocks, spentMonthMicros: torture.state.spentMonthMicros }}));
"""
        proc = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"{proc.stdout}\n{proc.stderr}")
        out = json.loads(proc.stdout.strip())
        self.assertTrue(out["ok"])
        self.assertLessEqual(out["spentMonthMicros"], 3_000_000)

    def test_client_advisor_multilingual_filters_xss_and_429_fallback(self):
        script = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

class MockNode {
  constructor(tag) {
    this.tagName = tag ? tag.toUpperCase() : "#TEXT";
    this.children = [];
    this.childNodes = [];
    this.parentNode = null;
    this.className = "";
    this.textContent = "";
    this.href = "";
    this.target = "";
    this.rel = "";
  }
  appendChild(ch) {
    ch.parentNode = this;
    this.childNodes.push(ch);
    if (ch.tagName !== "#TEXT") this.children.push(ch);
    return ch;
  }
  removeChild(ch) {
    this.childNodes = this.childNodes.filter(x => x !== ch);
    this.children = this.children.filter(x => x !== ch);
    return ch;
  }
  get firstChild() { return this.childNodes[0] || null; }
  setAttribute(k, v) { this[k] = String(v); }
  getAttribute(k) { return this[k]; }
  addEventListener() {}
  querySelectorAll(sel) {
    const out = [];
    const walk = (n) => {
      for (const c of n.children || []) {
        if (c.tagName.toLowerCase() === sel.toLowerCase()) out.push(c);
        walk(c);
      }
    };
    walk(this);
    return out;
  }
}

const mockIndex = {
  multilingual_synonyms: {
    "salir de vmware": ["vmware", "exit", "kubevirt", "proxmox", "vmware-exit-virtualization"],
    "europa": ["europe", "eu", "sovereign", "eu-sovereign-cloud"]
  },
  categories: [
    {
      slug: "vmware-exit-virtualization",
      title: "VMware Exit & Virtualization",
      long_title: "VMware Exit, KubeVirt, Proxmox & Nutanix",
      dim: "The Container Stack",
      url: "/vmware-exit-virtualization/",
      v1: "/v1/vmware-exit-virtualization/",
      api: "/api/categories/vmware-exit-virtualization.json",
      n: 12,
      fresh: 10,
      tags: ["[DE FACTO STANDARD]"],
      kw: ["vmware", "exit", "kubevirt", "proxmox", "virtualization"],
      videos: [],
      clarifiers: ["Compare KubeVirt vs Proxmox"],
      top: []
    },
    {
      slug: "eu-sovereign-cloud",
      title: "EU Sovereign Cloud",
      long_title: "European Sovereign Cloud & Private DCs",
      dim: "European Sovereign Cloud & Private DCs",
      url: "/eu-sovereign-cloud/",
      v1: "/v1/eu-sovereign-cloud/",
      api: "/api/categories/eu-sovereign-cloud.json",
      n: 15,
      fresh: 12,
      tags: ["[ENTERPRISE-STABLE]"],
      kw: ["eu", "europe", "sovereign", "dora"],
      videos: [],
      clarifiers: ["DORA regulated workloads"],
      top: []
    }
  ],
  blueprints: [
    {
      id: "bp-vm",
      t: "VMware Exit Architecture",
      badge: "KubeVirt + Proxmox",
      cat: "vmware-exit-virtualization",
      cat_t: "VMware Exit",
      url: "/vmware-exit-virtualization/",
      svg: "/images/test.svg",
      trk: 3,
      trk_t: "Virtualization",
      clouds: ["On-Prem"],
      roles: ["SRE"],
      sum: "Migrating VMs to KubeVirt."
    }
  ]
};

const mockCategories = {
  "/api/categories/vmware-exit-virtualization.json": {
    resources: [
      {
        title: "KubeVirt",
        url: "https://github.com/kubevirt/kubevirt",
        year: "2026",
        stars: 5,
        gh_stars: 6000,
        gh_license: "Apache-2.0",
        cncf_status: "incubating",
        tags: ["[DE FACTO STANDARD]"],
        summary: "Run VMs inside Kubernetes."
      },
      {
        title: "Proprietary Tool",
        url: "https://example.com/prop",
        year: "2025",
        stars: 4,
        gh_stars: 200,
        gh_license: "BSL-1.1",
        cncf_status: null,
        tags: ["[COMMERCIAL]"],
        summary: "Commercial VMware migration tool."
      }
    ]
  },
  "/api/categories/eu-sovereign-cloud.json": {
    resources: [
      {
        title: "Sovereign Cloud Stack",
        url: "https://github.com/SovereignCloudStack/docs",
        year: "2026",
        stars: 5,
        gh_stars: 900,
        gh_license: "Apache-2.0",
        cncf_status: null,
        tags: ["[ENTERPRISE-STABLE]"],
        summary: "European open sovereign cloud standard."
      }
    ]
  }
};

const windowObj = { location: { pathname: "/" } };
const documentObj = {
  createElement: (tag) => new MockNode(tag),
  createTextNode: (txt) => {
    const n = new MockNode("#TEXT");
    n.textContent = String(txt);
    return n;
  },
  querySelector: () => null,
};

const fetchFn = async (url) => {
  if (mockCategories[url]) {
    return { ok: true, status: 200, json: async () => mockCategories[url] };
  }
  return { ok: false, status: 404, json: async () => ({}) };
};

const ctx = {
  window: windowObj,
  document: documentObj,
  fetch: fetchFn,
  URLSearchParams,
  Map,
  Set,
  Number,
  String,
  Array,
  Object,
  Math,
  Promise,
  RegExp,
  JSON,
  encodeURIComponent,
  parseInt,
  parseFloat,
  setTimeout,
};
vm.createContext(ctx);
const src = fs.readFileSync(""" + json.dumps(str(ADVISOR_JS)) + r""", "utf8");
vm.runInContext(src, ctx);

(async () => {
  const adv = windowObj.NubenetesAdvisor;
  assert.ok(adv, "NubenetesAdvisor global must exist");

  // 1. Default EN, Spanish detected accurately
  assert.equal(adv._detectLanguageForTest("Compare Cilium vs Istio Ambient"), "en");
  assert.equal(adv._detectLanguageForTest("¿Qué solución open source me recomiendas para salir de VMware en Europa?"), "es");

  // 2. Multilingual retrieval routes Spanish query to vmware-exit-virtualization + eu-sovereign-cloud
  const resAll = await adv._retrieveContextForTest(
    mockIndex,
    "¿Qué solución open source me recomiendas para salir de VMware en Europa?",
    { boostPage: false, prodOnly: false, fossOnly: false, cncfOnly: false, freshOnly: false },
    ""
  );
  assert.equal(resAll.lang, "es");
  assert.equal(resAll.categories[0].slug, "vmware-exit-virtualization");
  assert.ok(resAll.blueprints.length >= 1);
  assert.ok(resAll.candidates.some(c => c.title === "KubeVirt"));
  assert.ok(resAll.candidates.some(c => c.title === "Proprietary Tool"));

  // 3. Deterministic Architect Guardrail filters: Permissive FOSS & CNCF Only
  const resFoss = await adv._retrieveContextForTest(
    mockIndex,
    "salir de vmware en europa",
    { boostPage: false, prodOnly: false, fossOnly: true, cncfOnly: false, freshOnly: false },
    ""
  );
  assert.ok(!resFoss.candidates.some(c => c.title === "Proprietary Tool"), "BSL-1.1 tool must be excluded by Permissive FOSS");
  assert.ok(resFoss.candidates.some(c => c.title === "KubeVirt"));

  const resCncf = await adv._retrieveContextForTest(
    mockIndex,
    "salir de vmware en europa",
    { boostPage: false, prodOnly: false, fossOnly: false, cncfOnly: true, freshOnly: false },
    ""
  );
  assert.deepEqual(resCncf.candidates.map(c => c.title), ["KubeVirt"]);

  // 4. Zero-XSS safe Markdown renderer blocks javascript: URLs and <script> tags, and supports <ol> numbered lists
  const box = new MockNode("div");
  adv._renderSafeMarkdownForTest(box, "Safe [KubeVirt](https://kubevirt.io) and [XSS](javascript:alert(1)) <script>alert(1)</script>\n1. First step\n2. Second step");
  assert.equal(box.querySelectorAll("script").length, 0);
  const anchors = box.querySelectorAll("a");
  assert.equal(anchors.length, 1);
  assert.equal(anchors[0].href, "https://kubevirt.io");
  const ols = box.querySelectorAll("ol");
  assert.equal(ols.length, 1);
  assert.equal(ols[0].querySelectorAll("li").length, 2);

  // 4b. Safe GFM tables and fenced code blocks (closed and streaming-unclosed)
  const tblBox = new MockNode("div");
  adv._renderSafeMarkdownForTest(
    tblBox,
    "| Tool | License |\n| --- | --- |\n| [Cilium](https://cilium.io) | **Apache-2.0** <script>alert(1)</script> |\n\n```yaml\napiVersion: v1\nkind: <script>alert(1)</script>\n```\n\n```bash\nkubectl get pods"
  );
  assert.equal(tblBox.querySelectorAll("script").length, 0);
  assert.equal(tblBox.querySelectorAll("table").length, 1);
  assert.equal(tblBox.querySelectorAll("thead").length, 1);
  assert.equal(tblBox.querySelectorAll("th").length, 2);
  assert.equal(tblBox.querySelectorAll("tbody").length, 1);
  assert.equal(tblBox.querySelectorAll("td").length, 2);
  assert.equal(tblBox.querySelectorAll("a")[0].href, "https://cilium.io");
  assert.equal(tblBox.querySelectorAll("pre").length, 2);
  assert.equal(tblBox.querySelectorAll("code").length, 2);
  assert.ok(tblBox.querySelectorAll("code")[1].textContent.includes("kubectl get pods"));

  // 5. Multi-turn memory keeps Turn-1 top candidate in scope on vague follow-up question
  const resTurn2 = await adv._retrieveContextForTest(
    mockIndex,
    "Which one is best for a 3-person team?",
    { boostPage: false, prodOnly: false, fossOnly: false, cncfOnly: false, freshOnly: false },
    "",
    { prevQuery: "salir de vmware en europa", prevCandidates: resAll.candidates.slice(0, 3) }
  );
  assert.ok(resTurn2.candidates.some(c => c.title === "KubeVirt"), "Multi-turn context must retain KubeVirt");

  // 6. Dynamic FOLLOWUPS: extraction strips complete and streaming-partial trailer cleanly
  const fu = adv._extractFollowupsForTest(
    "Recomendación principal: KubeVirt.\n\nFOLLOWUPS: ¿Cómo integro Velero con KubeVirt? | ¿Qué diferencia hay frente a Proxmox VE? | ¿Cubre DORA?"
  );
  assert.equal(fu.followups.length, 3);
  assert.ok(!fu.cleanMarkdown.includes("FOLLOWUPS:"));
  assert.ok(fu.followups[0].includes("Velero"));

  const partialFu = adv._extractFollowupsForTest("Texto en streaming...\nFOLLOWU");
  assert.equal(partialFu.cleanMarkdown, "Texto en streaming...");
  assert.equal(partialFu.followups.length, 0);

  console.log(JSON.stringify({ ok: true }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
        proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"{proc.stdout}\n{proc.stderr}")
        self.assertTrue(json.loads(proc.stdout.strip())["ok"])

    def test_public_repo_gitignore_and_zero_secrets_hygiene(self):
        # advisor-index.json MUST NOT be swallowed by the global *.json gitignore rule
        ig_idx = subprocess.run(
            ["git", "check-ignore", "-q", "v2-docs/api/advisor-index.json"],
            cwd=str(ROOT),
            check=False,
        )
        self.assertNotEqual(ig_idx.returncode, 0, "v2-docs/api/advisor-index.json must NOT be gitignored")

        # Local Wrangler secrets and state MUST be gitignored
        for secret_path in (
            "workers/advisor-proxy/.dev.vars",
            "workers/advisor-proxy/.dev.vars.local",
            "workers/advisor-proxy/.wrangler/state",
        ):
            chk = subprocess.run(
                ["git", "check-ignore", "-q", secret_path],
                cwd=str(ROOT),
                check=False,
            )
            self.assertEqual(chk.returncode, 0, f"{secret_path} must be gitignored")

        # Zero hardcoded keys, personal emails, Cloudflare Account IDs, or local paths across public worker files
        secret_re = re.compile(r"AIza[0-9A-Za-z_-]{20,}|cfut_[0-9A-Za-z_-]{20,}|gh[pousr]_[0-9A-Za-z]{20,}")
        email_re = re.compile(
            r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|hotmail|outlook|yahoo|proton)\.[A-Za-z]{2,}",
            re.IGNORECASE,
        )
        cf_id_re = re.compile(r"\b[0-9a-f]{32}\b|^\s*account_id\s*=", re.MULTILINE)
        for rel in (
            "workers/advisor-proxy/deploy_case_b.sh",
            "workers/advisor-proxy/wrangler.toml",
            "workers/advisor-proxy/README.md",
            "workers/advisor-proxy/src/index.mjs",
            "workers/advisor-proxy/src/mcp_server.mjs",
            "workers/advisor-proxy/src/finops_guard.mjs",
            "workers/mcp/wrangler.toml",
            "workers/mcp/README.md",
            "workers/mcp/src/index.mjs",
        ):
            txt = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(secret_re.search(txt), f"Possible hardcoded secret in {rel}")
            self.assertIsNone(email_re.search(txt), f"Personal email address found in {rel}")
            self.assertIsNone(cf_id_re.search(txt), f"Possible hardcoded Cloudflare Account ID in {rel}")
            self.assertNotIn("/home/", txt, f"Local developer home path found in {rel}")

        # Dedicated MCP Worker must stay 100% isolated (zero Durable Objects, zero Gemini references)
        mcp_toml = (ROOT / "workers/mcp/wrangler.toml").read_text(encoding="utf-8")
        self.assertNotIn("[[durable_objects", mcp_toml)
        mcp_idx = (ROOT / "workers/mcp/src/index.mjs").read_text(encoding="utf-8")
        self.assertNotIn("GEMINI", mcp_idx)

        deploy_txt = (ROOT / "workers/advisor-proxy/deploy_case_b.sh").read_text(encoding="utf-8")
        self.assertIn("umask 077", deploy_txt)
        self.assertIn("REDACTED_EMAIL", deploy_txt)
        self.assertNotIn('cat "${WHOAMI_TMP}"', deploy_txt)


if __name__ == "__main__":
    unittest.main()
