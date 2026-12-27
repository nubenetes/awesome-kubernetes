"""Deterministic renderer and inventory sync for the Open-Source Agentic AI Stack hub.

Reads ``data/agentic_ai_stack.yaml`` (single source of truth) and generates:
- V2 overview block (info callout, Mermaid diagram, 4-tab comparison matrix, Weekend Challenge, Alumni drawer)
- V1 source-of-truth Markdown (``docs/agentic-ai-stack.md``)
- Inventory SQL + YAML synchronization via ``src.inventory_manager``
"""

from __future__ import annotations

import os
import time
from datetime import datetime
from typing import Any, Dict, List

import yaml

from src.config import MADRID_TZ
from src.gemini_utils import normalize_url
from src.inventory_manager import load_inventory, save_inventory

REGISTRY_PATH = "data/agentic_ai_stack.yaml"
V1_PAGE_PATH = "docs/agentic-ai-stack.md"

MERMAID_DIAGRAM = """```mermaid
flowchart LR
    OP["Operator / ChatOps<br/>CLI, Slack, Web"] --> H["1. Agent Harness<br/>Loop, Rules, Sandbox"]
    H --> S["2. Agent Skills<br/>SKILL.md Workflows"]
    H --> M["3. Agent Memory<br/>Code Graphs & Docs"]
    H --> T["4. Tools & Gateways<br/>Compression, Routing, MCP"]
    T --> K["Kubernetes Cluster<br/>& Git Repositories"]
```"""

RBAC_YAML_SNIPPET = """```yaml
# Minimal Read-Only Kubernetes RBAC for an Investigation Agent (Placeholders Only)
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: agentic-triage-readonly
rules:
  - apiGroups: ["", "apps", "batch", "networking.k8s.io"]
    resources: ["pods", "pods/log", "events", "services", "deployments", "replicasets", "statefulsets", "jobs", "ingresses"]
    verbs: ["get", "list", "watch"]
# Never grant secrets, exec, port-forward, or mutating verbs (create/patch/delete).
```"""


def load_agentic_stack_registry(path: str = REGISTRY_PATH) -> Dict[str, Any]:
    """Load the declarative agentic-ai-stack YAML registry."""
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict) or "pillars" not in data:
        raise ValueError(f"Invalid agentic-ai-stack registry at {path}: missing 'pillars'")
    return data


def save_agentic_stack_registry(registry: Dict[str, Any], path: str = REGISTRY_PATH) -> None:
    """Persist the declarative agentic-ai-stack YAML registry deterministically."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    header = (
        "# Declarative Single Source of Truth for the Nubenetes Open-Source Agentic AI Stack Hub.\n"
        "# Drives both docs/agentic-ai-stack.md (V1) and the 4-tab comparison matrix in v2-docs/agentic-ai-stack.md (V2).\n"
        "# Managed monthly by .github/workflows/01.3.agentic_stack_sync.yml (bounded slots, €0.00 free-first AI gate).\n\n"
    )
    body = yaml.safe_dump(registry, sort_keys=False, allow_unicode=True, width=1000)
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + body)


def format_stars_compact(count: Any) -> str:
    """Format GitHub star count compactly (e.g. 329973 -> '330k', 2375 -> '2.4k')."""
    try:
        n = int(count or 0)
    except (TypeError, ValueError):
        return "0"
    if n >= 10000:
        return f"{round(n / 1000)}k"
    if n >= 1000:
        val = n / 1000.0
        return f"{val:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)


def _format_stars_cell(repo: Dict[str, Any]) -> str:
    stars_txt = format_stars_compact(repo.get("stars", 0))
    delta = int(repo.get("delta_30d") or 0)
    if delta >= 100:
        return f"`{stars_txt}` (+{format_stars_compact(delta)})"
    return f"`{stars_txt}`"


def _format_status_cell(repo: Dict[str, Any]) -> str:
    pushed = str(repo.get("pushed_at") or "")[:7] or "unknown"
    if repo.get("archived") or repo.get("status") == "archived":
        return f"**Archived (`{pushed}`)**"
    if repo.get("status") == "stale":
        return f"**Stale (`{pushed}`)**"
    return f"Active (`{pushed}`)"


def _collect_advisories(registry: Dict[str, Any]) -> List[str]:
    """Generate concise verification/license/archive advisory bullets from registry state."""
    all_repos: List[Dict[str, Any]] = []
    for pillar in registry.get("pillars", []):
        all_repos.extend(pillar.get("repos", []))

    agpl = [r.get("title") or r["full_name"] for r in all_repos if "AGPL" in str(r.get("license") or "").upper()]
    archived = [r for r in all_repos if r.get("archived") or r.get("status") == "archived"]
    transfers = [r for r in all_repos if "transferred from" in str(r.get("notes") or "").lower()]

    lines: List[str] = []
    if any(r.get("full_name") == "tt-a1i/archify" for r in all_repos):
        lines.append(
            "    - **Spelling fix applied:** `tt-ali/archify` returns `HTTP 404`; the canonical live repository is [**`tt-a1i/archify`**](https://github.com/tt-a1i/archify) (`Apache-2.0`)."
        )
    if transfers:
        parts = []
        for r in transfers:
            note = str(r.get("notes") or "")
            old_name = note.split("transferred from", 1)[1].strip().split()[0].rstrip(".,;")
            parts.append(f"`{old_name}` → [**`{r['full_name']}`**]({r['url']})")
        lines.append("    - **Canonical org transfers resolved:** " + " · ".join(parts) + ".")
    adv_parts = []
    for r in archived:
        pushed = str(r.get("pushed_at") or "")[:10]
        lic = r.get("license") or "MIT"
        adv_parts.append(f"[**`{r['full_name']}`**]({r['url']}) is **archived as of {pushed}** (`{lic}`, tagged `[LEGACY]`).")
    if agpl:
        agpl_names = ", ".join(f"`{name}`" for name in agpl)
        adv_parts.append(
            f"{len(agpl)} repositories ({agpl_names}) use **`AGPL-3.0`** — review strong-copyleft terms before commercial SaaS redistribution."
        )
    if adv_parts:
        lines.append("    - **Maintenance & license advisories:** " + " ".join(adv_parts))
    return lines


def render_v2_agentic_stack_overview(registry: Dict[str, Any]) -> str:
    """Render the V2 overview, Mermaid diagram, 4-tab matrix, Weekend Challenge, and Alumni drawer."""
    pillars = registry.get("pillars", [])
    policy = registry.get("policy", {})
    alumni = registry.get("alumni", []) or []
    total_active = sum(len(p.get("repos", [])) for p in pillars)
    last_verified = str(registry.get("last_verified_date") or datetime.now(MADRID_TZ).strftime("%Y-%m-%d"))
    min_slot = int(policy.get("min_active_per_pillar", 6))
    max_slot = int(policy.get("max_active_per_pillar", 8))
    max_adds = int(policy.get("max_additions_per_run", 2))

    lines: List[str] = [
        "",
        f"## The 4-Pillar Open-Source Agentic AI Stack ({total_active} Verified Repositories)",
        "",
        '!!! info "Decomposing Production Agentic AI for DevOps, Cloud and Platform Engineers"',
        f"    Every repository below was live-verified (`HTTP 200 OK`) against the GitHub REST API on **{last_verified}** and mapped into the four composable layers of modern open-source Agentic AI: **Harnesses** (execution loops & sandboxes), **Skills** (portable `SKILL.md` capabilities), **Memory** (persistent code & decision graphs), and **Tools** (gateways, context compression & external connectors). Updated monthly via bounded-slot multi-source curation (`{min_slot}–{max_slot}` active repos per pillar, max `{max_adds}` net additions/month across GitHub, Hacker News, MCP Registry, official ecosystems, and practitioner RSS).",
        "",
    ]
    lines.extend(_collect_advisories(registry))
    lines.extend(["", MERMAID_DIAGRAM, "", "### Quick-Comparison Matrix by Pillar", ""])

    for pillar in pillars:
        repos = pillar.get("repos", [])
        tab_title = pillar.get("tab_title") or pillar.get("heading")
        lines.append(f'=== "{tab_title} ({len(repos)})"')
        lines.append("")
        lines.append("    | Repository | Stars | Language | License | Status | Best-Fit DevOps / Platform Use Case |")
        lines.append("    | :--- | ---: | :--- | :--- | :--- | :--- |")
        for r in repos:
            stars_cell = _format_stars_cell(r)
            lang = r.get("language") or "N/A"
            lic = r.get("license") or "None"
            status_cell = _format_status_cell(r)
            best_fit = str(r.get("best_fit") or "").replace("|", "-").strip()
            lines.append(
                f"    | [**{r['full_name']}**]({r['url']}) | {stars_cell} | {lang} | `{lic}` | {status_cell} | {best_fit} |"
            )
        lines.append("")

    indented_rbac = "\n".join(f"    {ln}" if ln else "" for ln in RBAC_YAML_SNIPPET.splitlines())
    lines.extend(
        [
            '??? tip "Weekend Challenge Blueprint: Build a Safe Kubernetes Failure-Investigation Agent"',
            "    Compose the four pillars into a strictly **read-only** cluster troubleshooting agent (zero destructive verbs, zero Secret access):",
            "",
            "    1. **Harness ([`NanoClaw`](https://github.com/nanocoai/nanoclaw) or [`Codewhale`](https://github.com/codewhale-hq/Codewhale) / [`ECC`](https://github.com/affaan-m/ECC))** — Isolate every investigation session inside its own container with bounded loop iterations and Slack/CLI escalation gates.",
            "    2. **Skills ([`Archify`](https://github.com/tt-a1i/archify) + [`book-to-skill`](https://github.com/virgiliojr94/book-to-skill) + read-only `k8s-skills`)** — Turn internal SRE runbooks into on-demand skills, render blast-radius architecture diagrams, and enforce allow-listed `kubectl` triage commands (see [AI Agents and MCP](ai-agents-mcp.md)).",
            "    3. **Memory ([`Codebase Memory MCP`](https://github.com/DeusData/codebase-memory-mcp) + [`CodeGraph`](https://github.com/colbymchenry/codegraph) + [`GBrain`](https://github.com/garrytan/gbrain))** — Correlate failing Pods with recent Helm/Terraform/GitOps changes and cite prior postmortem decisions stored in Markdown.",
            "    4. **Tools ([`Headroom`](https://github.com/headroomlabs-ai/headroom) + [`OmniRoute`](https://github.com/cheaper-inference/OmniRoute) + read-only `kubernetes-mcp-server`)** — Compress noisy `kubectl logs` and JSON event dumps (`60–95%` fewer tokens), route LLM calls with quota-aware fallback, and verify findings against [Kubernetes Troubleshooting](kubernetes-troubleshooting.md).",
            "",
            indented_rbac,
            "",
        ]
    )

    if alumni:
        lines.append(f'??? note "Alumni and Archived References ({len(alumni)})"')
        lines.append("    Previously featured repositories rotated out of active pillar slots (archived upstream, stale, or superseded) — preserved for historical reference.")
        lines.append("")
        lines.append("    | Repository | Former Pillar | Stars | Reason | Archived On |")
        lines.append("    | :--- | :--- | ---: | :--- | :--- |")
        for a in alumni:
            reason = str(a.get("demotion_reason") or "Archived / rotated").replace("|", "-")
            demoted_on = str(a.get("demoted_on") or "")[:10]
            lines.append(
                f"    | [{a['full_name']}]({a['url']}) | {a.get('former_pillar', 'N/A')} | `{format_stars_compact(a.get('stars', 0))}` | {reason} | `{demoted_on}` |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def render_v1_agentic_stack_markdown(registry: Dict[str, Any]) -> str:
    """Deterministically render docs/agentic-ai-stack.md from the YAML registry (Mandates 17, 32, 33)."""
    pillars = registry.get("pillars", [])
    alumni = registry.get("alumni", []) or []
    total_active = sum(len(p.get("repos", [])) for p in pillars)
    last_verified = str(registry.get("last_verified_date") or datetime.now(MADRID_TZ).strftime("%Y-%m-%d"))

    toc = [
        "1. [Overview and 4-Pillar Architecture](#overview-and-4-pillar-architecture)",
        "2. [1. Agent Harnesses](#1-agent-harnesses)",
        "3. [2. Agent Skills](#2-agent-skills)",
        "4. [3. Agent Memory and Knowledge Graphs](#3-agent-memory-and-knowledge-graphs)",
        "5. [4. Agent Tools, Gateways and Context Compression](#4-agent-tools-gateways-and-context-compression)",
    ]
    next_idx = 6
    if alumni:
        toc.append(f"{next_idx}. [Alumni and Archived References](#alumni-and-archived-references)")
        next_idx += 1
    toc.append(f"{next_idx}. [Weekend Challenge: Kubernetes Failure Investigation Agent](#weekend-challenge-kubernetes-failure-investigation-agent)")

    lines: List[str] = [
        "# Open-Source Agentic AI Stack: Harnesses, Skills, Memory and Tools",
        "",
        f"Curated, live-verified collection of **{total_active} open-source GitHub repositories** organized across the four foundational layers of modern Agentic AI engineering — **Harnesses**, **Skills**, **Memory**, and **Tools** — tailored for DevOps, Cloud, and Platform Engineers building reliable production agents and automated incident-response workflows.",
        "",
        *toc,
        "",
        "## Overview and 4-Pillar Architecture",
        "",
        "Shipping reliable AI agents beyond ad-hoc prompts requires separating the foundation model from the surrounding open-source engineering layers. Decomposing an agentic stack into **Harnesses**, **Skills**, **Memory**, and **Tools** lets Platform Engineering and SRE teams swap models independently, enforce container isolation and least-privilege RBAC, curb token waste, and reuse version-controlled capabilities across coding assistants and operational workflows.",
        "",
        MERMAID_DIAGRAM,
        "",
        "| Layer | Core Question Answered | Key Trade-Off | Featured Open-Source Repositories |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for p in pillars:
        featured = ", ".join(r.get("title", r["full_name"]).replace(" (Archived)", "") for r in p.get("repos", []))
        lines.append(
            f"| **{p['tab_title']}** | {p['core_question']} | {p['key_tradeoff']} | {featured} |"
        )

    all_repos = [r for p in pillars for r in p.get("repos", [])]
    agpl = [r.get("title") or r["full_name"] for r in all_repos if "AGPL" in str(r.get("license") or "").upper()]
    archived = [r for r in all_repos if r.get("archived") or r.get("status") == "archived"]
    transfers = [r for r in all_repos if "transferred from" in str(r.get("notes") or "").lower()]

    audit_parts = [f"> **Verification Audit ({last_verified}):** Every repository URL below is live-verified (`HTTP 200 OK`) against the GitHub REST API and refreshed monthly by automated bounded-slot curation (`6–8` active repos per pillar, max `2` additions/month)."]
    if any(r.get("full_name") == "tt-a1i/archify" for r in all_repos):
        audit_parts.append("**Spelling fix:** `tt-ali/archify` returned `404`; the canonical repository is [`tt-a1i/archify`](https://github.com/tt-a1i/archify).")
    if transfers:
        tx_str = ", ".join(
            f"`{str(r['notes']).split('transferred from', 1)[1].strip().split()[0].rstrip('.,;')}` → [`{r['full_name']}`]({r['url']})"
            for r in transfers
        )
        audit_parts.append(f"**Canonical org transfers resolved:** {tx_str}.")
    for r in archived:
        audit_parts.append(f"**Maintenance advisory:** [`{r['full_name']}`]({r['url']}) is archived and unmaintained as of `{str(r.get('pushed_at') or '')[:10]}` (`{r.get('license') or 'MIT'}`).")
    if agpl:
        audit_parts.append(f"**License note:** {', '.join(f'`{n}`' for n in agpl)} use `AGPL-3.0`; review copyleft obligations before commercial SaaS redistribution.")

    lines.extend(["", " ".join(audit_parts), ""])

    for p in pillars:
        lines.append(f"## {p['heading']}")
        lines.append("")
        for r in p.get("repos", []):
            star_glyph = "" if (r.get("archived") or r.get("status") == "archived") else " 🌟"
            lines.append(f"- **(2026)** [{r['title']}]({r['url']}){star_glyph} - {r['summary']}")
        lines.append("")

    if alumni:
        lines.append("## Alumni and Archived References")
        lines.append("")
        lines.append("Previously featured repositories preserved for historical reference after being archived upstream, going stale, or being superseded.")
        lines.append("")
        for a in alumni:
            reason = a.get("demotion_reason") or "Archived / rotated"
            lines.append(f"- **(2026)** [{a['title']}]({a['url']}) - *(Former pillar: {a.get('former_pillar', 'N/A')}; {reason})* {a.get('summary', '')}".rstrip())
        lines.append("")

    lines.extend(
        [
            "## Weekend Challenge: Kubernetes Failure Investigation Agent",
            "",
            "Combine all four pillars to build a safe, **read-only Kubernetes incident-investigation agent** over a weekend without granting destructive cluster permissions:",
            "",
            "- **Harness (`NanoClaw` or `Codewhale` / `ECC`)**: Run the agent inside an isolated container with strict iteration limits, Slack/CLI trigger hooks, and human-in-the-loop approval before suggesting any mutating patch.",
            "- **Skills (`Archify` + `book-to-skill` + `k8s-skills`)**: Package internal SRE runbooks as on-demand skills with `book-to-skill`, generate blast-radius topology diagrams with `Archify`, and enforce tiered command safety (pair with read-only Kubernetes troubleshooting skills from [AI Agents and MCP](ai-agents-mcp.md)).",
            "- **Memory (`Codebase Memory MCP` + `CodeGraph` + `GBrain`)**: Index Helm charts, Terraform, and GitOps manifests locally so the agent correlates crashing Pods with recent config changes and cites past postmortems stored in Markdown.",
            "- **Tools (`Headroom` + `OmniRoute` + read-only `kubernetes-mcp-server`)**: Compress noisy `kubectl logs` and JSON event payloads via `Headroom` (60–95% token reduction), route LLM calls with fallback resilience via `OmniRoute`, and expose live cluster state exclusively through read-only RBAC and [Kubernetes Troubleshooting](kubernetes-troubleshooting.md) checks.",
            "",
            RBAC_YAML_SNIPPET,
            "",
            "Cross-referenced hubs: [AI Agents and MCP](ai-agents-mcp.md) · [AI Knowledge and Retrieval (RAG, OKF, GraphRAG)](ai-rag-okf.md) · [AI App Development and Frameworks](ai-eng-app-frameworks.md) · [Forward Deployed Engineering (FDE)](forward-deployed-engineering.md) · [Kubernetes Troubleshooting](kubernetes-troubleshooting.md).",
            "",
        ]
    )
    return "\n".join(lines)


def sync_registry_to_inventory(registry: Dict[str, Any]) -> int:
    """Sync all active and alumni repos from the registry into data/inventory.sql + data/inventory.yaml."""
    inv = load_inventory()
    now_ts = int(time.time())
    now_iso = datetime.now(MADRID_TZ).isoformat()
    touched = 0

    for pillar in registry.get("pillars", []):
        p_heading = pillar["heading"]
        for r in pillar.get("repos", []):
            key = normalize_url(r["url"])
            existing = inv.get(key)
            if r.get("preserve_inventory_hierarchy") and existing:
                existing["gh_stars"] = int(r.get("stars") or existing.get("gh_stars") or 0)
                existing["gh_pushed"] = str(r.get("pushed_at") or existing.get("gh_pushed") or "")
                existing["gh_license"] = r.get("license") or existing.get("gh_license")
                existing["stars"] = int(r.get("v2_stars") or existing.get("stars") or 4)
                existing["status"] = "online"
                existing["needs_ai_refresh"] = False
                existing["last_checked"] = now_ts
                v1_locs = list(existing.get("v1_locations") or [])
                if V1_PAGE_PATH not in v1_locs:
                    v1_locs.append(V1_PAGE_PATH)
                existing["v1_locations"] = v1_locs
                v2_locs = list(existing.get("v2_locations") or [])
                if "agentic-ai-stack.md" not in v2_locs:
                    v2_locs.append("agentic-ai-stack.md")
                existing["v2_locations"] = v2_locs
                tags = list(existing.get("tags") or [])
                for t in r.get("tags", []):
                    if t not in tags:
                        tags.append(t)
                existing["tags"] = tags
                inv[key] = existing
                touched += 1
                continue

            base = dict(existing) if existing else {}
            v1_locs = list(base.get("v1_locations") or [])
            if V1_PAGE_PATH not in v1_locs:
                v1_locs.append(V1_PAGE_PATH)
            v2_locs = list(base.get("v2_locations") or [])
            if "agentic-ai-stack.md" not in v2_locs:
                v2_locs.append("agentic-ai-stack.md")

            base.update(
                {
                    "title": r["title"],
                    "description": r.get("best_fit") or r.get("description") or r["title"],
                    "ai_summary": r.get("summary") or base.get("ai_summary") or "",
                    "year": base.get("year") or "2026",
                    "stars": int(r.get("v2_stars") or 4),
                    "language": base.get("language") or "en",
                    "resource_type": base.get("resource_type") or "Repository",
                    "complexity": r.get("complexity") or "Intermediate",
                    "is_microservice": False,
                    "status": "online",
                    "addition_method": base.get("addition_method") or "manual",
                    "last_checked": now_ts,
                    "needs_ai_refresh": False,
                    "discovered_at": base.get("discovered_at") or now_iso,
                    "last_ai_eval": now_iso,
                    "hierarchy": ["AI", "Open-Source Agentic AI Stack", p_heading],
                    "tags": list(r.get("tags") or ["[AI-AGENTS]"]),
                    "v1_locations": v1_locs,
                    "v2_locations": v2_locs,
                    "youtube_mosaic": base.get("youtube_mosaic") or {},
                    "category": base.get("category") or "agentic-ai-stack",
                    "gh_stars": int(r.get("stars") or 0),
                    "gh_pushed": str(r.get("pushed_at") or ""),
                    "gh_license": r.get("license"),
                    "reputation_status": "Archived" if r.get("archived") else "Vetted",
                    "reputation_summary": r.get("notes") or base.get("reputation_summary") or "Verified via GitHub REST API.",
                    "source_provenance": base.get("source_provenance") or "Agentic AI Stack Registry",
                }
            )
            inv[key] = base
            touched += 1

    for a in registry.get("alumni", []) or []:
        key = normalize_url(a["url"])
        if key in inv:
            inv[key]["gh_stars"] = int(a.get("stars") or inv[key].get("gh_stars") or 0)
            inv[key]["gh_pushed"] = str(a.get("pushed_at") or inv[key].get("gh_pushed") or "")
            inv[key]["reputation_status"] = "Archived"
            touched += 1

    save_inventory(inv)
    return touched
