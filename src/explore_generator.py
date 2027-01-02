"""Deterministic cross-portal Explorer generator for Nubenetes V2 (pure stdlib).

Generates two static, zero-runtime-cost artifacts during ``--render-only``:
1. ``v2-docs/api/explore-index.json`` — compact dictionary-encoded catalog of
   every curated V2 resource (deduplicated across categories), all Architecture
   Blueprints, and curated video tracks for sub-5ms client-side filtering and
   MCP/CLI queries.
2. ``v2-docs/explore.md`` — accessible, Modern Web Guidance compliant Global
   Resource Explorer UI (``/explore/``) with Scope Switcher, 7 Use-Case Smart
   Lenses, Query DSL helper popover, custom Year Range controls, multi-facet
   pills, 5 sort modes, and Markdown / CSV / JSON export.
"""

from __future__ import annotations

import html
import json
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlsplit, urlunsplit

from src.temporal_utils import (
    classify_license,
    current_portal_year,
    extract_added_ym,
    extract_pushed_ym,
    fresh_window_label,
    fresh_window_years,
    infer_published_year,
    is_archived_entry,
)

DEFAULT_REMOTE_MCP_URL = "https://mcp.nubenetes.com/mcp"


def resolve_remote_mcp_url(mkdocs_path: str = "v2-mkdocs.yml") -> str:
    """Resolve the configured public Streamable HTTP MCP endpoint from v2-mkdocs.yml."""
    if os.path.isfile(mkdocs_path):
        try:
            with open(mkdocs_path, "r", encoding="utf-8") as fh:
                txt = fh.read()
            m = re.search(r'^\s*mcp_endpoint:\s*"([^"]+)"', txt, re.MULTILINE)
            if m and m.group(1).startswith("https://"):
                return m.group(1).strip()
        except Exception:
            pass
    return DEFAULT_REMOTE_MCP_URL


def build_mcp_discovery_manifest(meta: Dict[str, Any], mcp_url: str = DEFAULT_REMOTE_MCP_URL) -> Dict[str, Any]:
    """Build the static ``/.well-known/mcp.json`` and ``/api/mcp.json`` discovery manifest."""
    base_origin = mcp_url.rsplit("/mcp", 1)[0] if mcp_url.endswith("/mcp") else mcp_url.rstrip("/")
    return {
        "schema_version": "1.0",
        "name": "nubenetes-mcp",
        "version": "2.0.0",
        "description": (
            "Public, zero-auth, read-only Nubenetes V2 Streamable HTTP MCP server (€0.00 runtime cost) "
            "for Cloud Native, Kubernetes, AI/MCP, Sovereign Cloud, SPDX license auditing, and original SVG Architecture Blueprints."
        ),
        "homepage": "https://nubenetes.com/mcp/",
        "documentation": "https://nubenetes.com/llms.txt",
        "transport": "streamable-http",
        "url": mcp_url,
        "auth": {"type": "none"},
        "cost": "free",
        "protocol_versions": ["2025-06-18", "2025-03-26", "2024-11-05"],
        "stats": {
            "resource_count": int(meta.get("resource_count") or 0),
            "blueprint_count": int(meta.get("blueprint_count") or 0),
            "category_count": int(meta.get("category_count") or 0),
        },
        "capabilities": {
            "tools": [
                "search_resources",
                "search_blueprints",
                "get_category_hub",
                "audit_stack_governance",
                "list_categories",
            ],
            "resources": [
                "nubenetes://portal/overview",
                "nubenetes://portal/blueprints",
                "nubenetes://portal/llms.txt",
            ],
            "prompts": [
                "recommend-cloud-native-stack",
                "audit-bill-of-materials",
            ],
        },
        "endpoints": {
            "mcp": mcp_url,
            "legacy_alias": f"{base_origin}/api/advisor/mcp",
            "explore_index": "https://nubenetes.com/api/explore-index.json",
            "api_index": "https://nubenetes.com/api/index.json",
            "blueprints": "https://nubenetes.com/api/blueprints.json",
            "llms_txt": "https://nubenetes.com/llms.txt",
        },
    }

# License kind numeric codes for compact explore-index.json rows
LIC_KIND_TO_CODE = {
    "": 0,
    "permissive": 1,
    "restrictive": 2,
    "copyleft": 3,
    "other": 4,
}
CODE_TO_LIC_KIND = {v: k for k, v in LIC_KIND_TO_CODE.items()}

# CNCF maturity numeric codes
CNCF_TO_CODE = {
    "": 0,
    "graduated": 1,
    "incubating": 2,
    "sandbox": 3,
    "archived": 4,
}
CODE_TO_CNCF = {v: k for k, v in CNCF_TO_CODE.items()}

# Resource flags bitmask
FLAG_GITHUB = 1
FLAG_VIDEO = 2
FLAG_OFFICIAL_DOCS = 4
FLAG_ARCHIVED = 8
FLAG_LEGACY = 16
FLAG_ARCHITECT_LEVEL = 32
FLAG_GUIDE = 64
FLAG_CASE_STUDY = 128
FLAG_SPANISH = 256
FLAG_SOVEREIGN_EU = 512

OFFICIAL_DOC_HOSTS = (
    "learn.microsoft.com",
    "kubernetes.io",
    "cloud.google.com",
    "docs.aws.amazon.com",
    "developer.hashicorp.com",
    "docs.redhat.com",
    "cncf.io",
    "opentelemetry.io",
    "istio.io",
    "cilium.io",
    "argo-cd.readthedocs.io",
    "fluxcd.io",
    "docs.docker.com",
    "docs.ansible.com",
    "docs.gitlab.com",
    "docs.github.com",
    "prometheus.io",
    "grafana.com",
)

_SOVEREIGN_RE = re.compile(
    r"\b(sovereign|ens alto|secnumcloud|bsi c5|eu dora|dora compliance|dora regulation|"
    r"dora resilience|eu data act|gaia-x|ovhcloud|scaleway|outscale|hetzner|ionos|"
    r"stackit|exoscale|upcloud|aruba|seeweb|cleura|elastx|nebius|arsys|gigas|stackscale)\b",
    re.IGNORECASE,
)

_CANON_TAGS = {
    "[AGENT]": "[AI-AGENTS]",
    "[AGENTS]": "[AI-AGENTS]",
    "[AGENTIC]": "[AI-AGENTS]",
    "[AGENTIC-AI]": "[AI-AGENTS]",
    "[MULTI-AGENT]": "[AI-AGENTS]",
    "[GENAI]": "[AI]",
    "[GENERATIVE-AI]": "[AI]",
    "[K8S]": "[KUBERNETES]",
    "[CONTAINERS]": "[KUBERNETES]",
    "[DE-FACTO-STANDARD]": "[DE FACTO STANDARD]",
    "[CASE-STUDY]": "[CASE STUDY]",
    "[CASE-STUDIES]": "[CASE STUDY]",
    "[CICD]": "[CI-CD]",
    "[CI/CD]": "[CI-CD]",
    "[FIN-OPS]": "[FINOPS]",
    "[COST-OPTIMIZATION]": "[FINOPS]",
    "[DEV-OPS]": "[DEVOPS]",
    "[DEV-SEC-OPS]": "[DEVSECOPS]",
    "[GIT-OPS]": "[GITOPS]",
}


def _strip_edge_ws(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).replace("==", "").strip()


def _truncate(text: str, max_len: int = 120) -> str:
    clean = _strip_edge_ws(text)
    clean = re.sub(r"[`*_]{1,3}", "", clean)
    if len(clean) <= max_len:
        return clean
    cut = clean[: max(1, max_len - 1)].rsplit(" ", 1)[0]
    return (cut or clean[: max(1, max_len - 1)]).rstrip(" ,;:—-") + "…"


def _canon_url_key(url: str) -> str:
    raw = str(url or "").strip()
    if not raw:
        return ""
    try:
        p = urlsplit(raw)
        scheme = "https" if p.scheme in ("http", "https") else p.scheme.lower()
        netloc = p.netloc.lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
        path = p.path.rstrip("/") or "/"
        return urlunsplit((scheme, netloc, path, "", ""))
    except Exception:
        return raw.lower().rstrip("/")


def _collect_links(node: Dict[str, Any], acc: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    for item in node.get("__links__", []) or []:
        if isinstance(item, dict):
            acc.append(item)
    for k, v in node.items():
        if k != "__links__" and isinstance(v, dict):
            _collect_links(v, acc)
    return acc


def _safe_load_video_items() -> List[Dict[str, Any]]:
    """Collect curated video track links without hard-failing in slim environments."""
    items: List[Dict[str, Any]] = []
    seen: Set[str] = set()
    try:
        from src.v2_video_portal import get_category_video_tracks

        tracks_by_slug = get_category_video_tracks() or {}
        for slug, vlist in sorted(tracks_by_slug.items()):
            for v in vlist or []:
                if not isinstance(v, dict):
                    continue
                url = str(v.get("url") or "").strip()
                title = _strip_edge_ws(str(v.get("title") or ""))
                if not url or not title:
                    continue
                key = f"{slug}:{url}"
                if key in seen:
                    continue
                seen.add(key)
                items.append({
                    "title": title,
                    "url": url,
                    "cat_slug": slug,
                    "hub_url": f"/{slug}/",
                })
    except Exception:
        return []
    return items


def build_explore_index_payload(
    v2_structure: Dict[str, Dict[str, Any]],
    blueprints_catalog: List[Dict[str, Any]],
    dimensions_order: Optional[List[str]] = None,
    redirect_merges: Optional[Dict[str, str]] = None,
    current_year: Optional[int] = None,
    video_items: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Build the compact dictionary-encoded ``explore-index.json`` payload."""
    cur_year = current_portal_year() if current_year is None else int(current_year)
    fresh_min_y, fresh_max_y = fresh_window_years(cur_year)
    merges = redirect_merges or {}

    dim_names: List[str] = []
    dim_to_idx: Dict[str, int] = {}
    ordered_dims = list(dimensions_order or [])

    def _get_dim_idx(dim: str) -> int:
        d = str(dim or "Architectural Foundations").strip()
        if d not in dim_to_idx:
            dim_to_idx[d] = len(dim_names)
            dim_names.append(d)
        return dim_to_idx[d]

    for d in ordered_dims:
        _get_dim_idx(d)

    categories_tbl: List[List[Any]] = []
    cat_to_idx: Dict[str, int] = {}

    def _get_cat_idx(slug: str, title: str, dim: str) -> int:
        if slug not in cat_to_idx:
            cat_to_idx[slug] = len(categories_tbl)
            categories_tbl.append([slug, _strip_edge_ws(title), _get_dim_idx(dim)])
        return cat_to_idx[slug]

    lic_tbl: List[str] = [""]
    lic_to_idx: Dict[str, int] = {"": 0}

    def _get_lic_idx(lic: str) -> int:
        if lic not in lic_to_idx:
            lic_to_idx[lic] = len(lic_tbl)
            lic_tbl.append(lic)
        return lic_to_idx[lic]

    tag_tbl: List[str] = []
    tag_to_idx: Dict[str, int] = {}

    def _get_tag_idx(tag: str) -> int:
        clean = _CANON_TAGS.get(tag.upper(), tag.upper()).strip()
        if not clean:
            return -1
        if clean not in tag_to_idx:
            tag_to_idx[clean] = len(tag_tbl)
            tag_tbl.append(clean)
        return tag_to_idx[clean]

    # Deduplicate resources across categories while preserving secondary category membership
    dedup: Dict[str, Dict[str, Any]] = {}
    for f_name in sorted(v2_structure.keys()):
        slug = f_name[:-3] if f_name.endswith(".md") else f_name
        if slug in merges or slug == "uncategorized":
            continue
        info = v2_structure[f_name]
        dim = str(info.get("dim") or "Architectural Foundations")
        cat_title = str(info.get("title") or slug)
        cat_idx = _get_cat_idx(slug, cat_title, dim)

        links = _collect_links(info.get("content") or {}, [])
        for l in links:
            raw_url = str(l.get("url") or "").strip()
            if not raw_url.startswith(("http://", "https://")):
                continue
            ckey = _canon_url_key(raw_url)
            if not ckey:
                continue

            pub_y = infer_published_year(raw_url, l, max_year=cur_year)
            push_y, pushed_ym = extract_pushed_ym(l)
            added_ym = extract_added_ym(l)
            stars = max(0, min(5, int(l.get("stars") or 0)))
            raw_gh = l.get("gh_stars")
            gh_stars = int(raw_gh) if raw_gh is not None and str(raw_gh).isdigit() else -1
            clean_lic, lic_kind = classify_license(l.get("gh_license"))
            cncf_raw = str(l.get("cncf_status") or "").strip().lower()
            cncf_code = CNCF_TO_CODE.get(cncf_raw, 0)
            is_arch = is_archived_entry(l)

            raw_tags = [str(t).strip().upper() for t in (l.get("tags") or []) if isinstance(t, str)]
            title = _strip_edge_ws(str(l.get("title") or raw_url))
            summary_raw = str(l.get("ai_summary") or l.get("description") or "")
            if "A curated technical resource and architectural guide covering " in summary_raw:
                desc_clean = re.sub(r"^[\s\-–—:🌟⭐]+", "", str(l.get("description") or "")).strip()
                summary_raw = desc_clean if len(desc_clean) > 10 else ""
            summary = _truncate(summary_raw, max_len=115)

            low_url = raw_url.lower()
            low_blob = f"{title} {summary} {' '.join(raw_tags)}".lower()
            flags = 0
            if "github.com/" in low_url:
                flags |= FLAG_GITHUB
            if bool(l.get("is_video")) or "youtube.com/" in low_url or "youtu.be/" in low_url:
                flags |= FLAG_VIDEO
            if any(h in low_url for h in OFFICIAL_DOC_HOSTS):
                flags |= FLAG_OFFICIAL_DOCS
            if is_arch:
                flags |= FLAG_ARCHIVED
            is_cncf_active = cncf_code in (1, 2)
            eff_y = max(pub_y, push_y)
            if "[LEGACY]" in raw_tags or (eff_y > 0 and eff_y <= cur_year - 6 and not is_cncf_active):
                flags |= FLAG_LEGACY
            comp = str(l.get("complexity") or "").strip().lower()
            if comp in ("architect", "advanced"):
                flags |= FLAG_ARCHITECT_LEVEL
            res_type = str(l.get("resource_type") or "").strip().lower()
            if "[GUIDE]" in raw_tags or any(k in res_type for k in ("guide", "tutorial", "course")):
                flags |= FLAG_GUIDE
            if "[CASE STUDY]" in raw_tags or "case study" in res_type or "whitepaper" in res_type:
                flags |= FLAG_CASE_STUDY
            lang_raw = str(l.get("language") or "").strip().lower()
            if "spanish" in lang_raw or lang_raw == "es" or "[SPANISH CONTENT]" in raw_tags:
                flags |= FLAG_SPANISH
            if "[SOVEREIGN-EU]" in raw_tags or _SOVEREIGN_RE.search(low_blob):
                flags |= FLAG_SOVEREIGN_EU

            if ckey in dedup:
                rec = dedup[ckey]
                # Keep richer metadata & track extra category index
                if stars > rec["stars"]:
                    rec["stars"] = stars
                    rec["cat_idx"] = cat_idx
                if gh_stars > rec["gh_stars"]:
                    rec["gh_stars"] = gh_stars
                if pub_y > 0 and (rec["pub_y"] == 0 or pub_y < rec["pub_y"]):
                    rec["pub_y"] = pub_y
                if pushed_ym and pushed_ym > rec["pushed_ym"]:
                    rec["pushed_ym"] = pushed_ym
                if added_ym and (not rec["added_ym"] or added_ym < rec["added_ym"]):
                    rec["added_ym"] = added_ym
                if not rec["lic"] and clean_lic:
                    rec["lic"] = clean_lic
                    rec["lic_kind"] = lic_kind
                if rec["cncf_code"] == 0 and cncf_code > 0:
                    rec["cncf_code"] = cncf_code
                rec["flags"] |= flags
                for t in raw_tags:
                    rec["tags"].add(_CANON_TAGS.get(t, t))
                if not rec["summary"] and summary:
                    rec["summary"] = summary
                continue

            dedup[ckey] = {
                "title": title,
                "url": raw_url,
                "cat_idx": cat_idx,
                "pub_y": pub_y,
                "pushed_ym": pushed_ym,
                "added_ym": added_ym,
                "stars": stars,
                "gh_stars": gh_stars,
                "lic": clean_lic,
                "lic_kind": lic_kind,
                "cncf_code": cncf_code,
                "flags": flags,
                "tags": {_CANON_TAGS.get(t, t) for t in raw_tags},
                "summary": summary,
            }

    # Rank deterministically (stars DESC, gh_stars DESC, effective year DESC, title ASC)
    sorted_recs = sorted(
        dedup.values(),
        key=lambda r: (
            -r["stars"],
            -max(r["gh_stars"], 0),
            -max(r["pub_y"], int(r["pushed_ym"][:4]) if r["pushed_ym"][:4].isdigit() else 0),
            r["title"].lower(),
            r["url"].lower(),
        ),
    )

    # Emit compact rows:
    # [title, url, catIdx, pubYear, pushedYM, addedYM, impactStars, ghStars, licIdx, licKindCode, cncfCode, flags, tagIdxs, summary]
    resource_rows: List[List[Any]] = []
    for r in sorted_recs:
        tag_idxs = []
        for t in sorted(r["tags"])[:5]:
            ti = _get_tag_idx(t)
            if ti >= 0:
                tag_idxs.append(ti)
        resource_rows.append([
            r["title"],
            r["url"],
            r["cat_idx"],
            r["pub_y"],
            r["pushed_ym"],
            r["added_ym"],
            r["stars"],
            r["gh_stars"],
            _get_lic_idx(r["lic"]),
            LIC_KIND_TO_CODE.get(r["lic_kind"], 0),
            r["cncf_code"],
            r["flags"],
            tag_idxs,
            r["summary"],
        ])

    # Compact blueprint rows: [title, deepDiveUrl, svgUrl, catSlug, catTitle, trackNum, trackTitle, clouds, roles, summary]
    bp_rows: List[List[Any]] = []
    for bp in blueprints_catalog or []:
        if not isinstance(bp, dict) or not bp.get("title"):
            continue
        bp_rows.append([
            _strip_edge_ws(str(bp.get("title") or "")),
            str(bp.get("deep_dive_url") or bp.get("home_url") or "/blueprints/"),
            str(bp.get("primary_svg") or ""),
            str(bp.get("category_slug") or ""),
            _strip_edge_ws(str(bp.get("category_title") or "")),
            int(bp.get("track_number") or 0),
            _strip_edge_ws(str(bp.get("track_title") or "")),
            list(bp.get("clouds") or [])[:4],
            list(bp.get("roles") or [])[:4],
            _truncate(str(bp.get("summary") or ""), max_len=140),
        ])

    # Compact video rows: [title, url, catSlug, hubUrl]
    raw_videos = video_items if video_items is not None else _safe_load_video_items()
    vid_rows: List[List[Any]] = [
        [v["title"], v["url"], v["cat_slug"], v["hub_url"]]
        for v in raw_videos
    ]

    return {
        "okf_version": "0.3",
        "portal": "Nubenetes V2 Global Resource Explorer",
        "meta": {
            "current_year": cur_year,
            "fresh_min_year": fresh_min_y,
            "fresh_max_year": fresh_max_y,
            "resource_count": len(resource_rows),
            "blueprint_count": len(bp_rows),
            "video_count": len(vid_rows),
            "category_count": len(categories_tbl),
        },
        "dimensions": dim_names,
        "categories": categories_tbl,
        "licenses": lic_tbl,
        "tags": tag_tbl,
        "resources": resource_rows,
        "blueprints": bp_rows,
        "videos": vid_rows,
    }


def render_explore_md(meta: Dict[str, Any], mcp_url: Optional[str] = None) -> str:
    """Render the accessible, zero-runtime-cost ``v2-docs/explore.md`` page."""
    cur_year = int(meta.get("current_year") or current_portal_year())
    fresh_lbl = fresh_window_label(cur_year)
    r_cnt = int(meta.get("resource_count") or 0)
    bp_cnt = int(meta.get("blueprint_count") or 0)
    v_cnt = int(meta.get("video_count") or 0)
    c_cnt = int(meta.get("category_count") or 0)
    fresh_min_y = int(meta.get("fresh_min_year") or cur_year - 2)
    remote_mcp = str(mcp_url or resolve_remote_mcp_url()).strip()
    esc_mcp = html.escape(remote_mcp, quote=True)

    snippet_claude = html.escape(
        f"claude mcp add --transport http nubenetes {remote_mcp}",
        quote=False,
    )
    snippet_codex = html.escape(
        f"codex mcp add nubenetes --url {remote_mcp}",
        quote=False,
    )
    snippet_claude_json = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"type": "http", "url": remote_mcp}}}, indent=2),
        quote=False,
    )
    snippet_cursor = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"url": remote_mcp}}}, indent=2),
        quote=False,
    )
    snippet_vscode = html.escape(
        json.dumps({"servers": {"nubenetes": {"type": "http", "url": remote_mcp}}}, indent=2),
        quote=False,
    )
    snippet_agy_cli = html.escape(
        f"agy mcp add nubenetes {remote_mcp}",
        quote=False,
    )
    snippet_agy_json = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"serverUrl": remote_mcp}}}, indent=2),
        quote=False,
    )
    snippet_gemini = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"httpUrl": remote_mcp}}}, indent=2),
        quote=False,
    )
    snippet_curl = html.escape(
        f'curl -sS -X POST "{remote_mcp}" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        '  -d \'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\'\n\n'
        "# Optional local Python stdlib CLI / stdio server\n"
        f'python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year {fresh_min_y} --license permissive --limit 10\n'
        "python3 -m src.nubenetes_mcp --mcp",
        quote=False,
    ).replace("\n\n", "&#10;&#10;")

    return (
        "---\n"
        "type: resource-explorer\n"
        'okf_version: "0.3"\n'
        'name: "Global Resource Explorer"\n'
        "trust: verified\n"
        f"description: \"Interactive cross-portal search, query DSL, Smart Lenses, and multi-dimensional filtering across {r_cnt:,} curated Cloud Native resources, {bp_cnt} architecture blueprints, and {v_cnt} video tracks.\"\n"
        "search:\n"
        "  boost: 3\n"
        "---\n\n"
        "# Global Resource Explorer\n\n"
        f"!!! info \"Slice All {r_cnt:,} Curated Links, {bp_cnt} Blueprints & {v_cnt} Video Tracks at €0.00\"\n"
        f"    Filter the entire Nubenetes universe in milliseconds by **any time window** (not just `{fresh_lbl}`), **GitHub push activity**, **added date**, **SPDX license risk**, **CNCF maturity**, **stars**, **domain**, or **structured query operators** — and export results straight to **Markdown (for ADRs/RFCs)**, **CSV**, or **JSON**.\n\n"
        '<div id="nb-explore-app" class="nb-explore" markdown="0">\n'
        '  <div class="nb-exp-scope-bar" role="toolbar" focusgroup="toolbar wrap" aria-label="Explorer scope">\n'
        f'    <button type="button" class="v2-seg-btn" data-exp-scope="all" aria-pressed="true">All <span class="v2-pill-count" id="nb-exp-cnt-all">{r_cnt + bp_cnt + v_cnt:,}</span></button>\n'
        f'    <button type="button" class="v2-seg-btn" data-exp-scope="resources" aria-pressed="false">Curated Links <span class="v2-pill-count" id="nb-exp-cnt-res">{r_cnt:,}</span></button>\n'
        f'    <button type="button" class="v2-seg-btn" data-exp-scope="blueprints" aria-pressed="false">Blueprints <span class="v2-pill-count" id="nb-exp-cnt-bp">{bp_cnt:,}</span></button>\n'
        f'    <button type="button" class="v2-seg-btn" data-exp-scope="videos" aria-pressed="false">Videos <span class="v2-pill-count" id="nb-exp-cnt-vid">{v_cnt:,}</span></button>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-lenses" role="toolbar" focusgroup="toolbar wrap" aria-label="Use-case Smart Lenses">\n'
        '    <span class="nb-exp-label">Smart Lenses:</span>\n'
        f'    <button type="button" class="nb-exp-lens" data-exp-lens="fresh" aria-pressed="false" title="Published or pushed in {fresh_min_y}–{cur_year}">🚀 {html.escape(fresh_lbl)}</button>\n'
        '    <button type="button" class="nb-exp-lens" data-exp-lens="enterprise" aria-pressed="false" title="De Facto / Enterprise Stable + CNCF or permissive FOSS, excluding archived & legacy">🏛️ Enterprise Ready</button>\n'
        '    <button type="button" class="nb-exp-lens" data-exp-lens="rising" aria-pressed="false" title="Emerging GitHub projects with recent code commits">⚡ Rising OSS</button>\n'
        '    <button type="button" class="nb-exp-lens" data-exp-lens="sovereign" aria-pressed="false" title="EU Sovereign Cloud, DORA, NIS2, and European cloud providers">🇪🇺 EU Sovereign &amp; DORA</button>\n'
        '    <button type="button" class="nb-exp-lens" data-exp-lens="license-risk" aria-pressed="false" title="BSL, SSPL, AGPL, ELv2, and restrictive license audit">⚖️ License Risk Audit</button>\n'
        '    <button type="button" class="nb-exp-lens" data-exp-lens="deep-dives" aria-pressed="false" title="5-star essentials, guides, case studies, and architecture blueprints">🎓 Architect Deep Dives</button>\n'
        f'    <button type="button" class="nb-exp-lens" data-exp-lens="classics" aria-pressed="false" title="Foundational references from {cur_year - 6} or earlier">📚 Timeless Classics</button>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-horizons" role="toolbar" focusgroup="toolbar wrap" aria-label="Quick time horizons">\n'
        '    <span class="nb-exp-label">Time Window:</span>\n'
        '    <button type="button" class="v2-years-preset" data-exp-horizon="all" aria-pressed="true">All Years</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="0y" aria-pressed="false">This Year ({cur_year})</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="1y" aria-pressed="false" title="{cur_year - 1}–{cur_year}">Last 1y</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="2y" aria-pressed="false" title="{cur_year - 2}–{cur_year}">Last 2y</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="3y" aria-pressed="false" title="{cur_year - 3}–{cur_year}">Last 3y</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="4y" aria-pressed="false" title="{cur_year - 4}–{cur_year}">Last 4y</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="5y" aria-pressed="false" title="{cur_year - 5}–{cur_year}">Last 5y</button>\n'
        f'    <button type="button" class="v2-years-preset" data-exp-horizon="classic" aria-pressed="false">&le; {cur_year - 6}</button>\n'
        '    <button type="button" class="v2-years-preset" data-exp-horizon="undated" aria-pressed="false">Only Undated</button>\n'
        '    <span class="nb-exp-sep" aria-hidden="true">|</span>\n'
        '    <span class="nb-exp-label">Basis:</span>\n'
        '    <button type="button" class="v2-years-mode" data-exp-ymode="eff" aria-pressed="true">Effective (Pub/Push)</button>\n'
        '    <button type="button" class="v2-years-mode" data-exp-ymode="pub" aria-pressed="false">Published Only</button>\n'
        '    <button type="button" class="v2-years-mode" data-exp-ymode="push" aria-pressed="false">Code Push Only</button>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-search-row">\n'
        '    <div class="v2-search-wrapper nb-exp-search-wrap">\n'
        '      <label for="nb-exp-search" class="visually-hidden">Search across all Nubenetes resources with optional operators</label>\n'
        f'      <input id="nb-exp-search" type="search" class="v2-search-input" placeholder="Search {r_cnt:,} links… Try: kubernetes last:3y license:permissive stars:>=5k -bsl" autocomplete="off" />\n'
        '      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>\n'
        '      <button type="button" id="nb-exp-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>\n'
        '      <button type="button" class="v2-dsl-help-btn" popovertarget="nb-exp-dsl-pop" aria-label="Open query syntax guide" title="Power query syntax (last:, year:, pub:, pushed:, stars:, license:, cncf:, -exclude)">?</button>\n'
        '    </div>\n'
        '    <div id="nb-exp-dsl-pop" class="v2-dsl-popover" popover>\n'
        '      <div class="v2-dsl-popover__head"><strong>Query Operators</strong><span>Click to append</span></div>\n'
        '      <div class="v2-dsl-popover__chips">\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:1y">last:1y</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:3y">last:3y</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="last:4y">last:4y</button>\n'
        f'        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:{fresh_min_y}..{cur_year}">year:{fresh_min_y}..{cur_year}</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:2021-2024">year:2021-2024</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="pub:2020-2022">pub:2020-2022</button>\n'
        f'        <button type="button" class="v2-dsl-chip" data-dsl-insert="year:<={cur_year - 6}">year:&lt;={cur_year - 6}</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="pushed:12m">pushed:12m</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="added:90d">added:90d</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="stars:>=10k">stars:&gt;=10k</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="impact:5">impact:5</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="license:permissive">license:permissive</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="license:restrictive">license:restrictive</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="cncf:graduated">cncf:graduated</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="archived:false">archived:false</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="type:docs">type:docs</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="lang:es">lang:es</button>\n'
        '        <button type="button" class="v2-dsl-chip" data-dsl-insert="-bsl">-bsl</button>\n'
        '      </div>\n'
        '      <p class="v2-dsl-popover__note">Supports <code>last:Ny</code>, ranges <code>2021-2024</code> / <code>2021..2024</code> / <code>2023..</code>, phrases <code>"service mesh"</code>, and exclusions <code>-legacy</code> or <code>-license:agpl</code>.</p>\n'
        '    </div>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-controls-grid">\n'
        '    <div class="nb-exp-field">\n'
        '      <label for="nb-exp-dim" class="v2-sort-label">Dimension</label>\n'
        '      <select id="nb-exp-dim" class="v2-sort-select"><option value="all">All Dimensions</option></select>\n'
        '    </div>\n'
        '    <div class="nb-exp-field">\n'
        '      <label for="nb-exp-cat" class="v2-sort-label">Category Hub</label>\n'
        f'      <select id="nb-exp-cat" class="v2-sort-select"><option value="all">All {c_cnt} Category Hubs</option></select>\n'
        '    </div>\n'
        '    <div class="nb-exp-field nb-exp-year-range">\n'
        '      <span class="v2-sort-label">Year Range</span>\n'
        '      <div class="nb-exp-year-inputs">\n'
        '        <input id="nb-exp-y1" type="number" min="2000" max="2035" placeholder="From" aria-label="Minimum year" class="nb-exp-num" />\n'
        '        <span aria-hidden="true">–</span>\n'
        '        <input id="nb-exp-y2" type="number" min="2000" max="2035" placeholder="To" aria-label="Maximum year" class="nb-exp-num" />\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="nb-exp-field">\n'
        '      <label for="nb-exp-sort" class="v2-sort-label">Sort By</label>\n'
        '      <select id="nb-exp-sort" class="v2-sort-select">\n'
        '        <option value="impact" selected>Relevance / Impact</option>\n'
        '        <option value="newest">Newest Published</option>\n'
        '        <option value="pushed">Recently Pushed (Code)</option>\n'
        '        <option value="added">Recently Added to Nubenetes</option>\n'
        '        <option value="stars">GitHub Stars</option>\n'
        '      </select>\n'
        '    </div>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-facets" role="toolbar" focusgroup="toolbar wrap" aria-label="Multi-dimensional filters">\n'
        '    <button type="button" class="v2-pill" data-exp-f="DE_FACTO" aria-pressed="false"><span class="v2-pill-label">De Facto</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="STABLE" aria-pressed="false"><span class="v2-pill-label">Enterprise Stable</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="EMERGING" aria-pressed="false"><span class="v2-pill-label">Emerging</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="CNCF" aria-pressed="false"><span class="v2-pill-label">CNCF</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="PERMISSIVE" aria-pressed="false"><span class="v2-pill-label">Permissive FOSS</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="RESTRICTIVE" aria-pressed="false"><span class="v2-pill-label">Restrictive License</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="ACTIVE_PUSH" aria-pressed="false"><span class="v2-pill-label">🟢 Active Push (12m)</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="NO_ARCHIVED" aria-pressed="false"><span class="v2-pill-label">Exclude Archived/Legacy</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="GITHUB" aria-pressed="false"><span class="v2-pill-label">GitHub</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="DOCS" aria-pressed="false"><span class="v2-pill-label">Official Docs</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="GUIDE" aria-pressed="false"><span class="v2-pill-label">Guide</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="CASE_STUDY" aria-pressed="false"><span class="v2-pill-label">Case Study</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="STARS_5" aria-pressed="false"><span class="v2-pill-label">5★ Essential</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="GH_1K" aria-pressed="false"><span class="v2-pill-label">1k+ ⭐</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="SPANISH" aria-pressed="false"><span class="v2-pill-label">Spanish</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="INCLUDE_PUSH" aria-pressed="true" title="Treat active GitHub push year as matching the Year Range filter"><span class="v2-pill-label">Match Active Push</span></button>\n'
        '    <button type="button" class="v2-pill" data-exp-f="INCLUDE_UNDATED" aria-pressed="false" title="Include resources with no known publication year inside Year Range queries"><span class="v2-pill-label">Include Undated</span></button>\n'
        '  </div>\n\n'
        '  <div class="nb-exp-status-bar">\n'
        '    <p id="nb-exp-status" class="v2-stats-summary" role="status" aria-live="polite">Loading global index…</p>\n'
        '    <div id="connect-mcp" class="nb-exp-actions">\n'
        '      <button type="button" id="nb-exp-mcp-btn" class="v2-reset-btn nb-exp-mcp-trigger" command="show-modal" commandfor="nb-mcp-dialog">🔌 Connect MCP</button>\n'
        '      <button type="button" id="nb-exp-share" class="v2-reset-btn">Share View</button>\n'
        '      <button type="button" id="nb-exp-copy-md" class="v2-reset-btn">Copy Markdown</button>\n'
        '      <button type="button" id="nb-exp-dl-csv" class="v2-reset-btn">Export CSV</button>\n'
        '      <button type="button" id="nb-exp-dl-json" class="v2-reset-btn">Export JSON</button>\n'
        '      <button type="button" id="nb-exp-reset" class="v2-reset-btn" hidden>Reset all</button>\n'
        '    </div>\n'
        '  </div>\n\n'
        '  <div id="nb-exp-results" class="nb-exp-results"></div>\n'
        '  <div class="nb-exp-more-wrap">\n'
        '    <button type="button" id="nb-exp-more" class="nb-exp-more-btn" hidden>Load more results</button>\n'
        '  </div>\n\n'
        f'  <dialog id="nb-mcp-dialog" class="nb-mcp-dialog" closedby="any" aria-labelledby="nb-mcp-dialog-title" data-mcp-url="{esc_mcp}">\n'
        '    <div class="nb-mcp-dialog__head">\n'
        '      <div>\n'
        '        <h1 id="nb-mcp-dialog-title" class="nb-mcp-dialog__title">Connect Nubenetes Public MCP Server</h1>\n'
        '        <p class="nb-mcp-dialog__sub">Zero-auth Streamable HTTP · €0.00 cost · 5 read-only tools · 3 resources · 2 prompts</p>\n'
        '      </div>\n'
        '      <button type="button" class="nb-mcp-dialog__close" command="close" commandfor="nb-mcp-dialog" aria-label="Close MCP connection dialog">&times;</button>\n'
        '    </div>\n'
        '    <div class="nb-mcp-endpoint-bar">\n'
        f'      <code id="nb-mcp-url-code" class="nb-mcp-endpoint-url">{esc_mcp}</code>\n'
        '      <span class="nb-copy-wrap">\n'
        '        <button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-url-code" aria-label="Copy MCP endpoint URL">Copy URL</button>\n'
        '        <span class="nb-copy-tip" role="status"></span>\n'
        '      </span>\n'
        '      <button type="button" id="nb-mcp-ping-btn" class="nb-mcp-ping-btn">⚡ Test Live Server</button>\n'
        '    </div>\n'
        '    <p id="nb-mcp-ping-out" class="nb-mcp-ping-out" role="status" aria-live="polite"></p>\n'
        '    <div class="nb-mcp-tabs">\n'
        '      <div class="nb-mcp-tablist" role="tablist" focusgroup="tablist nomemory" aria-label="MCP client configuration">\n'
        '        <button type="button" role="tab" id="nb-mcp-tab-claude" aria-selected="true" focusgroupstart>Claude Code &amp; Desktop</button>\n'
        '        <button type="button" role="tab" id="nb-mcp-tab-cursor" aria-selected="false">Cursor &amp; Windsurf</button>\n'
        '        <button type="button" role="tab" id="nb-mcp-tab-vscode" aria-selected="false">VS Code / Copilot</button>\n'
        '        <button type="button" role="tab" id="nb-mcp-tab-agy" aria-selected="false">Antigravity &amp; Gemini CLI</button>\n'
        '        <button type="button" role="tab" id="nb-mcp-tab-curl" aria-selected="false">cURL &amp; Local Python</button>\n'
        '      </div>\n'
        '      <div role="tabpanel" aria-labelledby="nb-mcp-tab-claude">\n'
        '        <div class="nb-mcp-panel-inner">\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">Claude Code CLI (1 command)</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-claude-cli" aria-label="Copy Claude Code command">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-claude-cli">{snippet_claude}</code></pre>\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">OpenAI Codex CLI (1 command)</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-codex-cli" aria-label="Copy OpenAI Codex command">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-codex-cli">{snippet_codex}</code></pre>\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">claude_desktop_config.json / .mcp.json</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-claude-json" aria-label="Copy Claude JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-claude-json">{snippet_claude_json}</code></pre>\n'
        '        </div>\n'
        '      </div>\n'
        '      <div role="tabpanel" aria-labelledby="nb-mcp-tab-cursor" hidden="until-found">\n'
        '        <div class="nb-mcp-panel-inner">\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">~/.cursor/mcp.json or Windsurf mcp_config.json</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-cursor" aria-label="Copy Cursor JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-cursor">{snippet_cursor}</code></pre>\n'
        '        </div>\n'
        '      </div>\n'
        '      <div role="tabpanel" aria-labelledby="nb-mcp-tab-vscode" hidden="until-found">\n'
        '        <div class="nb-mcp-panel-inner">\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">.vscode/mcp.json</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-vscode" aria-label="Copy VS Code JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-vscode">{snippet_vscode}</code></pre>\n'
        '        </div>\n'
        '      </div>\n'
        '      <div role="tabpanel" aria-labelledby="nb-mcp-tab-agy" hidden="until-found">\n'
        '        <div class="nb-mcp-panel-inner">\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">Google Antigravity CLI (1 command)</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-agy-cli" aria-label="Copy Antigravity CLI command">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-agy-cli">{snippet_agy_cli}</code></pre>\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">Antigravity ~/.gemini/config/mcp_config.json</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-agy-json" aria-label="Copy Antigravity JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-agy-json">{snippet_agy_json}</code></pre>\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">Gemini CLI ~/.gemini/settings.json</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-gemini" aria-label="Copy Gemini CLI JSON config">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-gemini">{snippet_gemini}</code></pre>\n'
        '        </div>\n'
        '      </div>\n'
        '      <div role="tabpanel" aria-labelledby="nb-mcp-tab-curl" hidden="until-found">\n'
        '        <div class="nb-mcp-panel-inner">\n'
        '          <div class="nb-mcp-snippet-row">\n'
        '            <span class="nb-mcp-snippet-label">Direct HTTP JSON-RPC 2.0 &amp; Local Python Stdio</span>\n'
        '            <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-snip-curl" aria-label="Copy cURL and Python commands">Copy</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '          </div>\n'
        f'          <pre class="nb-mcp-pre"><code id="nb-mcp-snip-curl">{snippet_curl}</code></pre>\n'
        '        </div>\n'
        '      </div>\n'
        '    </div>\n'
        '    <p class="nb-mcp-dialog__foot"><a href="/mcp/"><strong>📖 Full English Setup &amp; Prompt Guide (/mcp/) &rarr;</strong></a> · Manifest: <a href="/.well-known/mcp.json" target="_blank" rel="noopener noreferrer"><code>/.well-known/mcp.json</code></a> · 5 read-only tools.</p>\n'
        '  </dialog>\n'
        '</div>\n\n'
        '??? info "Query Nubenetes From Your IDE or AI Agent (Public Remote MCP & Local CLI)"\n'
        f'    - **Public Remote Streamable HTTP MCP (zero install, zero auth, €0.00):** `{remote_mcp}` (manifest: [`/.well-known/mcp.json`](https://nubenetes.com/.well-known/mcp.json)). Click **🔌 Connect MCP** above for ready-to-paste snippets.\n'
        '    - **Local Python stdlib MCP stdio server & CLI:**\n\n'
        '    ```bash\n'
        '    # CLI search example (any year range, license tier, CNCF maturity, or stars)\n'
        f'    python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year {fresh_min_y} --license permissive --limit 10\n\n'
        '    # Start read-only MCP stdio server for Antigravity / Claude Code / Cursor / VS Code\n'
        '    python3 -m src.nubenetes_mcp --mcp\n'
        '    ```\n'
    )


def _smart_write(path: str, content: str) -> bool:
    existing = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            existing = fh.read()
    if content == existing:
        return False
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    return True


def render_mcp_guide_md(meta: Dict[str, Any], mcp_url: Optional[str] = None) -> str:
    """Render the dedicated English ``v2-docs/mcp.md`` (``/mcp/``) setup and usage guide."""
    cur_year = int(meta.get("current_year") or current_portal_year())
    fresh_min_y = int(meta.get("fresh_min_year") or cur_year - 2)
    r_cnt = int(meta.get("resource_count") or 0)
    bp_cnt = int(meta.get("blueprint_count") or 0)
    c_cnt = int(meta.get("category_count") or 0)
    remote_mcp = str(mcp_url or resolve_remote_mcp_url()).strip()
    esc_mcp = html.escape(remote_mcp, quote=True)

    magic_prompt = html.escape(
        "Connect to Nubenetes, the curated Cloud Native, Kubernetes, and Enterprise AI architecture portal, "
        "so I can ask you about its verified tools, SPDX licenses, and SVG architecture blueprints.\n\n"
        "It is a public remote MCP server:\n"
        "- Name: nubenetes\n"
        f"- URL: {remote_mcp}\n"
        "- Type: HTTP (Streamable HTTP), read-only, no account, API key, or password\n\n"
        "If you can add MCP servers yourself (Google Antigravity, Claude Code, OpenAI Codex, Cursor, VS Code Copilot, Gemini CLI), "
        "configure it across my projects (note: Antigravity uses 'serverUrl' in mcp_config.json; Gemini CLI uses 'httpUrl' in settings.json) "
        "and tell me whether I need to restart anything. If you cannot (Claude, ChatGPT, Perplexity, Mistral Le Chat), "
        "walk me step by step through adding it in this app (full guide: https://nubenetes.com/mcp/).\n\n"
        "Whenever you answer using Nubenetes data, cite the direct resource URLs, publication or push years, SPDX licenses, "
        "permissive alternatives when flagged, and Nubenetes Architecture Blueprint links.",
        quote=False,
    ).replace("\n\n", "&#10;&#10;")

    sn_agy_cli = html.escape(f"agy mcp add nubenetes {remote_mcp}", quote=False)
    sn_agy_json = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"serverUrl": remote_mcp}}}, indent=2),
        quote=False,
    )
    sn_claude_cli = html.escape(f"claude mcp add --transport http nubenetes {remote_mcp}", quote=False)
    sn_codex_cli = html.escape(f"codex mcp add nubenetes --url {remote_mcp}", quote=False)
    sn_cursor = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"url": remote_mcp}}}, indent=2),
        quote=False,
    )
    sn_vscode = html.escape(
        json.dumps({"servers": {"nubenetes": {"type": "http", "url": remote_mcp}}}, indent=2),
        quote=False,
    )
    sn_gemini = html.escape(
        json.dumps({"mcpServers": {"nubenetes": {"httpUrl": remote_mcp}}}, indent=2),
        quote=False,
    )
    sn_curl = html.escape(
        f'curl -sS -X POST "{remote_mcp}" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        '  -d \'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\'\n\n'
        "# Optional offline local Python stdlib MCP stdio server\n"
        f'python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year {fresh_min_y} --license permissive --limit 10\n'
        "python3 -m src.nubenetes_mcp --mcp",
        quote=False,
    ).replace("\n\n", "&#10;&#10;")

    q1 = html.escape(
        "Run audit_stack_governance on terraform, vault, redis, grafana, cilium, argocd, and prometheus. "
        "Flag any BSL, SSPL, or AGPL licenses or archived repositories and list permissive FOSS alternatives.",
        quote=False,
    )
    q1_call = html.escape(
        json.dumps({"tool": "audit_stack_governance", "arguments": {"tools": ["terraform", "vault", "redis", "grafana", "cilium", "argocd", "prometheus"]}}, indent=2),
        quote=False,
    )
    q1_out = html.escape(
        json.dumps({
            "source": "explore-index",
            "audited": 7,
            "results": [
                {"query": "terraform", "status": "flagged", "risks": ["restrictive_license"], "license": "BSL-1.1", "url": "https://github.com/hashicorp/terraform", "permissive_alternatives": ["OpenTofu", "Pulumi", "Crossplane"]},
                {"query": "vault", "status": "flagged", "risks": ["restrictive_license"], "license": "BSL-1.1", "url": "https://github.com/hashicorp/vault", "permissive_alternatives": ["OpenBao", "External Secrets Operator"]},
                {"query": "redis", "status": "flagged", "risks": ["restrictive_license"], "license": "AGPL-3.0 / RSALv2 / SSPLv1", "url": "https://github.com/redis/redis", "permissive_alternatives": ["Valkey", "Dragonfly"]},
                {"query": "grafana", "status": "flagged", "risks": ["restrictive_license"], "license": "AGPL-3.0", "url": "https://github.com/grafana/grafana", "permissive_alternatives": ["Perses"]},
                {"query": "cilium", "status": "ok", "risks": [], "license": "Apache-2.0", "cncf_status": "graduated", "url": "https://github.com/cilium/cilium", "pushed_at": "2026-12"},
                {"query": "argocd", "status": "ok", "risks": [], "license": "Apache-2.0", "cncf_status": "graduated", "url": "https://github.com/argoproj/argo-cd", "pushed_at": "2026-12"},
                {"query": "prometheus", "status": "ok", "risks": [], "license": "Apache-2.0", "cncf_status": "graduated", "url": "https://github.com/prometheus/prometheus", "pushed_at": "2026-10"},
            ],
        }, indent=2),
        quote=False,
    )

    q2 = html.escape(
        "Using Nubenetes, list CNCF Graduated Kubernetes tools updated in the last 2 years under Apache-2.0 or MIT, "
        "sorted by GitHub stars, plus links to their category hubs.",
        quote=False,
    )
    q2_call = html.escape(
        json.dumps({"tool": "search_resources", "arguments": {"last_years": 2, "license_kind": "permissive", "cncf_status": "graduated", "sort_by": "stars", "limit": 4}}, indent=2),
        quote=False,
    )
    q2_out = html.escape(
        json.dumps({
            "source": "explore-index",
            "total_matches": 10,
            "returned": 4,
            "sort_by": "stars",
            "year_mode": "effective",
            "results": [
                {"title": "Kubernetes", "url": "https://github.com/kubernetes/kubernetes", "category": "kubernetes", "license": "Apache-2.0", "cncf_status": "graduated", "pushed_at": "2026-11", "gh_stars": 129107},
                {"title": "Prometheus", "url": "https://github.com/prometheus/prometheus", "category": "prometheus", "license": "Apache-2.0", "cncf_status": "graduated", "pushed_at": "2026-10", "gh_stars": 66763},
                {"title": "Istio", "url": "https://github.com/istio/istio", "category": "istio", "license": "Apache-2.0", "cncf_status": "graduated", "pushed_at": "2026-11", "gh_stars": 38478},
                {"title": "Helm", "url": "https://github.com/helm/helm", "category": "helm", "license": "Apache-2.0", "cncf_status": "graduated", "pushed_at": "2026-10", "gh_stars": 30385},
            ],
        }, indent=2),
        quote=False,
    )

    q3 = html.escape(
        "Compare Kubernetes autoscaling tools published between 2021-2023 against 2025-2027 releases in Nubenetes, "
        "and link the HPA, KEDA, and Karpenter architecture blueprints.",
        quote=False,
    )
    q3_call = html.escape(
        json.dumps([
            {"tool": "search_resources", "arguments": {"query": "autoscaling pub:2021-2023", "limit": 5}},
            {"tool": "search_resources", "arguments": {"query": "autoscaling", "last_years": 2, "year_mode": "published", "limit": 5}},
            {"tool": "search_blueprints", "arguments": {"query": "autoscaling", "limit": 3}},
        ], indent=2),
        quote=False,
    )
    q3_out = html.escape(
        json.dumps({
            "window_a": "pub:2021-2023 (year_mode=published — original publication date)",
            "window_b": "last_years=2 (2025-2027 fresh releases)",
            "note": "Use year_mode='effective' (default) to include mature repos still actively pushed in 2026.",
        }, indent=2),
        quote=False,
    )

    q4 = html.escape(
        "We are a European SRE team exiting VMware under DORA. Find sovereign-ready virtualization resources, "
        "KubeVirt and OpenShift Virtualization blueprints, and direct SVG URLs in Nubenetes.",
        quote=False,
    )
    q4_call = html.escape(
        json.dumps({"tool": "search_blueprints", "arguments": {"query": "vmware exit", "limit": 2}}, indent=2),
        quote=False,
    )
    q4_out = html.escape(
        json.dumps({
            "source": "explore-index",
            "total_matches": 3,
            "returned": 2,
            "results": [
                {
                    "title": "Architecture Comparison: KubeVirt vs. KubeSwift for Enterprise VMs, Kubernetes-on-Kubernetes and AI Agent Sandboxes",
                    "url": "https://nubenetes.com/kubernetes-on-premise/#architectural-blueprint-kubevirt-vs-kubeswift-enterprise-virtualization-and-ai-agent-microvm-comparison",
                    "svg_url": "https://nubenetes.com/images/nubenetes_kubevirt_vs_kubeswift_comparison.svg",
                    "clouds": ["EU Sovereign & On-Prem", "Kubernetes & CNCF"],
                },
                {
                    "title": "Enterprise Kubernetes Virtualization and VMware Exit Platforms: OpenShift Virtualization 5 vs. SUSE Harvester (RKE2)",
                    "category_slug": "vmware-exit-virtualization",
                    "clouds": ["EU Sovereign & On-Prem", "Kubernetes & CNCF"],
                },
            ],
        }, indent=2),
        quote=False,
    )

    q5 = html.escape(
        "List fresh enterprise AI agent, MCP security, and hybrid RAG tools from the last 1 year in Nubenetes, "
        "along with the key AI Engineering SVG blueprints to review first.",
        quote=False,
    )
    q5_call = html.escape(
        json.dumps([
            {"tool": "get_category_hub", "arguments": {"slug": "ai-agents-mcp"}},
            {"tool": "search_resources", "arguments": {"query": "mcp security", "last_years": 1, "limit": 5}},
        ], indent=2),
        quote=False,
    )

    q6 = html.escape(
        "Find Nubenetes architecture blueprints covering Kubernetes v1.38 GPU DRA partitioning, Dynamic Pods for AI agents, "
        "and eBPF observability with OpenTelemetry.",
        quote=False,
    )
    q6_call = html.escape(
        json.dumps([
            {"tool": "search_blueprints", "arguments": {"query": "1.38", "limit": 5}},
            {"tool": "search_blueprints", "arguments": {"query": "ebpf opentelemetry", "limit": 5}},
        ], indent=2),
        quote=False,
    )

    return (
        "---\n"
        "type: portal-guide\n"
        'okf_version: "0.3"\n'
        'name: "Connect Your AI to Nubenetes (Public MCP Server)"\n'
        "trust: verified\n"
        "freshness: active\n"
        f'description: "Step-by-step English guide to connect Google Antigravity, Claude, ChatGPT, Cursor, VS Code Copilot, OpenAI Codex, Perplexity, Mistral Le Chat, and Gemini CLI to Nubenetes\'s free public Streamable HTTP MCP server ({remote_mcp})."\n'
        "search:\n"
        "  boost: 3\n"
        "---\n\n"
        "# Connect Your AI to Nubenetes\n\n"
        '<div id="nb-mcp-guide-page" class="nb-mcp-guide" markdown="0">\n'
        '  <div class="nb-mcp-guide__hero">\n'
        f'    <p class="nb-mcp-guide__lead">Connect <strong>Google Antigravity, Claude, ChatGPT, Cursor, VS Code Copilot, OpenAI Codex, Perplexity, Mistral Le Chat, Gemini CLI</strong>, or any MCP-compatible assistant and ask in your own words (in English, Spanish, or any language). It is <strong>100% free (€0.00)</strong>, requires <strong>no Nubenetes account or API key</strong>, and is <strong>strictly read-only</strong> across <strong>{r_cnt:,}+ curated resources</strong>, <strong>{bp_cnt} original vector SVG Architecture Blueprints</strong>, and <strong>{c_cnt} Category Hubs</strong>.</p>\n'
        '    <div class="nb-mcp-guide__caps">\n'
        '      <span class="nb-mcp-guide__cap-pill">⏱️ Time Windows: 1–5y or Any [Y1–Y2] Range</span>\n'
        '      <span class="nb-mcp-guide__cap-pill">⚖️ SPDX License &amp; BSL/SSPL/AGPL Audit</span>\n'
        f'      <span class="nb-mcp-guide__cap-pill">📐 {bp_cnt} Vector SVG Blueprints</span>\n'
        '      <span class="nb-mcp-guide__cap-pill">🔒 €0.00 · Zero Auth · Zero Prompt Logging</span>\n'
        '    </div>\n'
        '    <div class="nb-mcp-guide__facts">\n'
        '      <div class="nb-mcp-guide__fact">\n'
        '        <span class="nb-mcp-guide__fact-label">Server Name</span>\n'
        '        <code class="nb-mcp-guide__fact-val">nubenetes</code>\n'
        '      </div>\n'
        '      <div class="nb-mcp-guide__fact">\n'
        '        <span class="nb-mcp-guide__fact-label">Server URL</span>\n'
        f'        <div class="nb-mcp-guide__inline-url"><code id="nb-mcp-page-url" class="nb-mcp-guide__fact-val">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-page-url" aria-label="Copy Nubenetes MCP server URL">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '      </div>\n'
        '      <div class="nb-mcp-guide__fact">\n'
        '        <span class="nb-mcp-guide__fact-label">Protocol</span>\n'
        '        <span class="nb-mcp-guide__fact-val">HTTP (Streamable HTTP · 2025-06-18)</span>\n'
        '      </div>\n'
        '      <div class="nb-mcp-guide__fact">\n'
        '        <span class="nb-mcp-guide__fact-label">Authentication</span>\n'
        '        <span class="nb-mcp-guide__fact-val">None (No sign-in or API key)</span>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="nb-mcp-guide__actions">\n'
        f'      <button type="button" id="nb-mcp-guide-ping-btn" class="nb-mcp-ping-btn" data-mcp-url="{esc_mcp}">⚡ Test Live MCP Server</button>\n'
        '      <a href="/.well-known/mcp.json" class="nb-home-mcp-card__manifest" target="_blank" rel="noopener noreferrer">/.well-known/mcp.json</a>\n'
        '      <a href="/explore/" class="nb-home-mcp-card__manifest">🔎 Open Local Explorer</a>\n'
        '      <p id="nb-mcp-guide-ping-out" class="nb-mcp-ping-out" role="status" aria-live="polite"></p>\n'
        '    </div>\n'
        '  </div>\n'
        '</div>\n\n'
        "## Copy, Paste, and You Are Done\n\n"
        "Paste this prompt directly into your AI assistant. Coding agents (**Google Antigravity**, **Claude Code**, **OpenAI Codex**, **Cursor**, **VS Code Copilot**, **Gemini CLI**) can configure the server themselves; chat apps (**Claude**, **ChatGPT**, **Perplexity**, **Mistral Le Chat**) will tell you the exact buttons to click. Prefer to do it manually? Follow the step-by-step UI cards below.\n\n"
        '<div class="nb-mcp-guide__card" markdown="0">\n'
        '  <div class="nb-mcp-snippet-row">\n'
        '    <span class="nb-mcp-snippet-label">Self-connecting setup prompt</span>\n'
        '    <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-magic-prompt">Copy Prompt</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '  </div>\n'
        f'  <pre class="nb-mcp-pre nb-mcp-guide__prompt"><code id="nb-mcp-magic-prompt">{magic_prompt}</code></pre>\n'
        '</div>\n\n'
        "## Connect via App and Editor UI\n\n"
        '<div class="nb-mcp-guide__grid" markdown="0">\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Claude (Claude Web and Desktop)</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li>Open <a href="https://claude.ai/customize/connectors" target="_blank" rel="noopener noreferrer">claude.ai/customize/connectors</a> (or <strong>Settings → Connectors</strong> in Claude Desktop), click <strong>+ Add</strong>, and select <strong>Add custom connector</strong>.</li>\n'
        f'      <li>Paste the server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-claude">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-claude" aria-label="Copy URL for Claude">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Click <strong>Continue</strong>, select <strong>No sign-in</strong>, and finish with <strong>Add</strong>.</li>\n'
        '      <li>In any chat, click <strong>+</strong>, open <strong>Connectors</strong>, and switch <strong>nubenetes</strong> on.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">Free Claude accounts allow one custom connector. On Team or Enterprise plans, your workspace admin enables custom connectors.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>ChatGPT (Web and Desktop)</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li>Open <a href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">chatgpt.com</a>, go to <strong>Settings → Connectors</strong> (or custom MCP server / Developer Mode plugin creation), and click <strong>+</strong> / <strong>Create</strong>.</li>\n'
        f'      <li>Name it <code>nubenetes</code>, paste the Server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-chatgpt">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-chatgpt" aria-label="Copy URL for ChatGPT">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Choose <strong>No authentication</strong>, accept the confirmation prompt, and save.</li>\n'
        '      <li>Enable <strong>nubenetes</strong> from the chat tools menu (or mention <code>@nubenetes</code>) and ask your question.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">Availability of custom MCP servers depends on your OpenAI plan and workspace policy.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Google Antigravity (App and IDE)</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li><strong>Antigravity App:</strong> open <strong>Plugins → Installed</strong>, scroll to <strong>MCP Servers</strong>, click <strong>Add MCP Server (+)</strong>, and choose <strong>+ Custom</strong>. (In <strong>Antigravity IDE</strong>: click <strong>…</strong> in the agent panel → <strong>MCP Servers → Manage MCP Servers</strong>.)</li>\n'
        f'      <li>Enter the Server URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-agy">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-agy" aria-label="Copy URL for Google Antigravity">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Click <strong>Continue</strong>, confirm name <code>nubenetes</code> (leave OAuth on <strong>Automatic</strong>, no extra headers needed), and click <strong>Add</strong>.</li>\n'
        '      <li>Inspect or restart it anytime under <strong>MCP Servers</strong> or with <code>/mcp</code> in <code>agy</code> CLI.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">If <strong>MCP Servers</strong> is hidden in the App, switch <strong>Settings → General → Interface Layout</strong> to <strong>Software Engineering</strong>.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Cursor (Settings UI)</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li>Open <strong>Cursor Settings</strong> (<code>Ctrl/Cmd + Shift + J</code>) and navigate to <strong>Tools and Integrations → MCP</strong>.</li>\n'
        f'      <li>Click <strong>Add new MCP server</strong> and register the remote URL in <code>mcp.json</code>:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-cursor">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-cursor" aria-label="Copy URL for Cursor">Copy</button><span class="nb-copy-tip" role="status"></span></span></div></li>\n'
        '      <li>Save the file and confirm <strong>nubenetes</strong> shows a green dot with <strong>5 tools</strong> enabled.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">Cursor supports both global (<code>~/.cursor/mcp.json</code>) and per-repository (<code>.cursor/mcp.json</code>) configs.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>VS Code and GitHub Copilot (Command Palette UI)</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li>Press <code>Ctrl/Cmd + Shift + P</code> to open the Command Palette and run <strong>MCP: Add Server</strong>.</li>\n'
        f'      <li>Select <strong>HTTP</strong> (Streamable HTTP) and paste the URL:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-vscode">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-vscode" aria-label="Copy URL for VS Code">Copy</button><span class="nb-copy-tip" role="status"></span></span></div>Enter Server ID <code>nubenetes</code> and choose User or Workspace scope.</li>\n'
        '      <li>Verify active tools with <strong>MCP: List Servers</strong> and query directly inside Copilot Agent mode.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">No OAuth or API key prompt appears because the Nubenetes MCP server is public and read-only.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Perplexity and Mistral Le Chat</h3>\n'
        '    <ol class="nb-mcp-guide__steps">\n'
        '      <li><strong>Perplexity:</strong> open <strong>Plugins → Add custom → Add MCP connector → Remote</strong>. <strong>Mistral Le Chat:</strong> open <strong>Settings → Connectors → Add custom MCP server</strong>.</li>\n'
        f'      <li>Enter name <code>nubenetes</code>, select <strong>Streamable HTTP</strong> / <strong>No authentication</strong>, and paste:<div class="nb-mcp-guide__inline-url"><code id="nb-mcp-ui-url-perp">{esc_mcp}</code><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-ui-url-perp" aria-label="Copy URL for Perplexity and Le Chat">Copy</button><span class="nb-copy-tip" role="status"></span></span></div></li>\n'
        '      <li>Save and toggle <strong>nubenetes</strong> on inside your chat to pull verified links and blueprints.</li>\n'
        '    </ol>\n'
        '    <p class="nb-mcp-guide__note">Works identically in any other client supporting remote Streamable HTTP MCP with zero authentication.</p>\n'
        '  </article>\n'
        '</div>\n\n'
        "## One-Line Terminal Commands and JSON Configs\n\n"
        '<div class="nb-mcp-guide__grid" markdown="0">\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Google Antigravity (agy CLI and mcp_config.json)</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label">Run once in terminal (<code>agy</code> CLI)</span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-agy-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-agy-cli">{sn_agy_cli}</code></pre>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label"><code>~/.gemini/config/mcp_config.json</code> (uses <code>serverUrl</code>)</span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-agy-json">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-agy-json">{sn_agy_json}</code></pre>\n'
        '    <p class="nb-mcp-guide__note">Antigravity expects <code>serverUrl</code> (or <code>url</code>) — it does not support Gemini CLI\'s <code>httpUrl</code> key. Repo-scoped path: <code>.agents/mcp_config.json</code>.</p>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Claude Code</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label">Run once in your terminal</span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-claude-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-claude-cli">{sn_claude_cli}</code></pre>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>OpenAI Codex CLI</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label">Run once in your terminal</span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-codex-cli">Copy Command</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-codex-cli">{sn_codex_cli}</code></pre>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Cursor and Windsurf</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label"><code>~/.cursor/mcp.json</code> or Windsurf <code>mcp_config.json</code></span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-cursor">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-cursor">{sn_cursor}</code></pre>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>VS Code and GitHub Copilot</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label"><code>.vscode/mcp.json</code></span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-vscode">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-vscode">{sn_vscode}</code></pre>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__card">\n'
        '    <h3>Gemini CLI, cURL, and Offline Python Stdio</h3>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label">Gemini CLI <code>~/.gemini/settings.json</code> (uses <code>httpUrl</code>)</span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-gemini">Copy JSON</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-gemini">{sn_gemini}</code></pre>\n'
        '    <div class="nb-mcp-snippet-row">\n'
        '      <span class="nb-mcp-snippet-label">Direct JSON-RPC or offline Python <code>stdio</code></span>\n'
        '      <span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-g-curl">Copy Snippet</button><span class="nb-copy-tip" role="status"></span></span>\n'
        '    </div>\n'
        f'    <pre class="nb-mcp-pre"><code id="nb-mcp-g-curl">{sn_curl}</code></pre>\n'
        '  </article>\n'
        '</div>\n\n'
        "## Real-World Usage Examples and Sample Outputs\n\n"
        "Copy any question into your connected AI assistant, or expand **View sample tool call & output** to see the exact structured JSON returned by `https://mcp.nubenetes.com/mcp`.\n\n"
        '<div class="nb-mcp-guide__qlist" markdown="0">\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 1 · Stack License and Abandonment Audit</span>\n'
        f'    <p id="nb-mcp-q1" class="nb-mcp-guide__qtext">{q1}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q1">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View sample tool call &amp; live JSON output</summary>\n'
        '      <span class="nb-mcp-example-label">Tool call</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q1_call}</code></pre>\n'
        '      <span class="nb-mcp-example-label">Sample response (enriched with governance overlay)</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q1_out}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 2 · Last 2 Years and Permissive CNCF</span>\n'
        f'    <p id="nb-mcp-q2" class="nb-mcp-guide__qtext">{q2}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q2">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View sample tool call &amp; live JSON output</summary>\n'
        '      <span class="nb-mcp-example-label">Tool call</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q2_call}</code></pre>\n'
        '      <span class="nb-mcp-example-label">Sample response (live catalog data)</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q2_out}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 3 · Custom Year Range (2021–2023 vs 2025–2027)</span>\n'
        f'    <p id="nb-mcp-q3" class="nb-mcp-guide__qtext">{q3}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q3">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View multi-call workflow</summary>\n'
        '      <span class="nb-mcp-example-label">Tool calls</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q3_call}</code></pre>\n'
        '      <span class="nb-mcp-example-label">Date basis tip</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q3_out}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 4 · EU Sovereign Cloud and VMware Exit</span>\n'
        f'    <p id="nb-mcp-q4" class="nb-mcp-guide__qtext">{q4}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q4">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View sample tool call &amp; live JSON output</summary>\n'
        '      <span class="nb-mcp-example-label">Tool call</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q4_call}</code></pre>\n'
        '      <span class="nb-mcp-example-label">Sample response (direct SVG URLs included)</span>\n'
        f'      <pre class="nb-mcp-pre"><code>{q4_out}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 5 · Enterprise AI Agents and Hybrid RAG</span>\n'
        f'    <p id="nb-mcp-q5" class="nb-mcp-guide__qtext">{q5}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q5">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View tool call preview</summary>\n'
        f'      <pre class="nb-mcp-pre"><code>{q5_call}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '  <article class="nb-mcp-guide__qcard">\n'
        '    <span class="nb-mcp-guide__qtag">Example 6 · Kubernetes v1.38 GPU DRA and eBPF</span>\n'
        f'    <p id="nb-mcp-q6" class="nb-mcp-guide__qtext">{q6}</p>\n'
        '    <div class="nb-mcp-snippet-row"><span></span><span class="nb-copy-wrap"><button type="button" class="nb-copy-btn" command="--copy" commandfor="nb-mcp-q6">Copy Question</button><span class="nb-copy-tip" role="status"></span></span></div>\n'
        '    <details class="nb-mcp-example-details">\n'
        '      <summary>View tool call preview</summary>\n'
        f'      <pre class="nb-mcp-pre"><code>{q6_call}</code></pre>\n'
        '    </details>\n'
        '  </article>\n'
        '</div>\n\n'
        "## Power Query DSL Cheat Sheet\n\n"
        "The exact same operator grammar works inside MCP `search_resources`, the [Global Resource Explorer (`/explore/`)](/explore/), and all 171 Category Hubs:\n\n"
        "| Operator | Example | Effect |\n"
        "| :--- | :--- | :--- |\n"
        "| `last:Ny` | `last:1y`, `last:2y`, `last:4y` | Rolling horizon back `N` years from the current portal year. |\n"
        "| `year:A-B` / `year:A..B` | `year:2021-2024` | Effective year range (max of published or GitHub push year). |\n"
        "| `pub:A-B` | `pub:2020-2022` | Strictly original publication year range. |\n"
        "| `pushed:Nm` | `pushed:12m` | GitHub repositories pushed within the last `N` months. |\n"
        "| `stars:>=N` | `stars:>=10k` | Minimum GitHub star count (`k` suffix supported). |\n"
        "| `impact:N` | `impact:5` | Minimum Nubenetes architectural impact rating (`1..5`). |\n"
        "| `license:...` | `license:permissive`, `license:restrictive` | Filter SPDX license class (`-bsl` excludes terms). |\n"
        "| `cncf:...` | `cncf:graduated`, `cncf:incubating` | Filter CNCF maturity status. |\n"
        "| `archived:false` | `archived:false` | Hide archived upstream GitHub repositories. |\n"
        "| `type:docs` / `lang:es` | `type:docs`, `lang:es` | Official vendor/project docs or Spanish-language resources. |\n\n"
        "## Tools, Resources, and Prompts Reference\n\n"
        "| Kind | Name | What It Returns |\n"
        "| :--- | :--- | :--- |\n"
        "| Tool | `search_resources` | Searches curated resources using `last_years` (`1..5`), `min_year`/`max_year`, `year_mode` (`effective`, `published`, `pushed`), `license_kind`, `cncf_status`, `min_gh_stars`, and Query DSL. |\n"
        "| Tool | `search_blueprints` | Searches original Nubenetes vector SVG Architecture Blueprints by topic, track, cloud, or role. |\n"
        "| Tool | `get_category_hub` | Loads a full category hub (metadata, top tags, and curated entries) by slug such as `kubernetes` or `ai-agents-mcp`. |\n"
        "| Tool | `audit_stack_governance` | Audits up to 25 tools at once for `BSL`/`SSPL`/`AGPL`/`ELv2` restrictive licenses (with authoritative governance overlay &amp; permissive alternatives), archived GitHub repos, and CNCF maturity. |\n"
        "| Tool | `list_categories` | Lists Nubenetes dimensions and Category Hubs with resource counts and slugs. |\n"
        "| Resource | `nubenetes://portal/overview` | High-level portal summary and counts. |\n"
        "| Resource | `nubenetes://portal/blueprints` | Structured SVG Architecture Blueprints catalog JSON. |\n"
        "| Resource | `nubenetes://portal/llms.txt` | Concise `llms.txt` portal orientation guide. |\n"
        "| Prompt | `recommend-cloud-native-stack` | Guided architecture recommendation prompt template. |\n"
        "| Prompt | `audit-bill-of-materials` | Guided SPDX license and lifecycle audit prompt template. |\n\n"
        "## Before You Rely on an Answer\n\n"
        "- **Open the cited link and SVG blueprint:** AI assistants can oversimplify details or miss trade-offs. Always check the linked upstream repository, SPDX license, and Nubenetes blueprint before making production decisions.\n"
        "- **Mind what you share in your chat:** Conversations are processed by your AI assistant provider under their own privacy terms. Never paste secrets, tokens, or internal credentials. Nubenetes's isolated zero-secret `mcp` Worker receives only the read-only search parameters and stores zero user accounts, cookies, or chat logs.\n"
        "- **Designed for interactive queries, not bulk scraping:** Fair-use protection limits clients to `120 requests/minute per IP` at `€0.00`. If you need the full dataset offline, download [`/api/explore-index.json`](/api/explore-index.json), [`/api/index.json`](/api/index.json), or [`/llms-full.txt`](/llms-full.txt).\n"
        "- **Prefer zero external AI?** Filter, inspect, and export everything 100% locally in your browser with the [**Global Resource Explorer (`/explore/`)**](/explore/).\n"
    )


def write_explore_portal(
    v2_dir: str,
    v2_structure: Dict[str, Dict[str, Any]],
    blueprints_catalog: List[Dict[str, Any]],
    dimensions_order: Optional[List[str]] = None,
    redirect_merges: Optional[Dict[str, str]] = None,
    current_year: Optional[int] = None,
) -> Tuple[str, str]:
    """Generate ``v2-docs/api/explore-index.json`` and ``v2-docs/explore.md`` deterministically."""
    payload = build_explore_index_payload(
        v2_structure,
        blueprints_catalog,
        dimensions_order=dimensions_order,
        redirect_merges=redirect_merges,
        current_year=current_year,
    )
    api_path = os.path.join(v2_dir, "api", "explore-index.json")
    md_path = os.path.join(v2_dir, "explore.md")

    mcp_url = resolve_remote_mcp_url()
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    _smart_write(api_path, serialized)
    _smart_write(md_path, render_explore_md(payload["meta"], mcp_url=mcp_url))
    mcp_md_path = os.path.join(v2_dir, "mcp.md")
    _smart_write(mcp_md_path, render_mcp_guide_md(payload["meta"], mcp_url=mcp_url))

    manifest_str = json.dumps(build_mcp_discovery_manifest(payload["meta"], mcp_url=mcp_url), indent=2, ensure_ascii=False) + "\n"
    _smart_write(os.path.join(v2_dir, ".well-known", "mcp.json"), manifest_str)
    _smart_write(os.path.join(v2_dir, "api", "mcp.json"), manifest_str)
    return api_path, md_path
