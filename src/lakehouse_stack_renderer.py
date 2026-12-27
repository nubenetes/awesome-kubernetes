"""Deterministic renderer and inventory sync for the Cloud Data Platforms & Open Lakehouse pillar.

Reads ``data/lakehouse_platforms_stack.yaml`` (single source of truth for ``lakehouse-data-platforms``,
``databricks``, and ``snowflake``) and generates:
- V2 dynamic 4-tab Quick-Comparison Matrix + Alumni drawer (injected into ``src/v2_optimizer.py``)
- V1 Markdown pages (``docs/<page_slug>.md``) preserving Option-A SVG blueprint embeds & callouts
- Inventory SQL + YAML sync via ``src.inventory_manager`` (preserving shared hierarchies like mlflow)
"""

from __future__ import annotations

import os
import time
from datetime import datetime
from typing import Any, Dict, List

import yaml

from src.agentic_stack_renderer import format_stars_compact
from src.config import MADRID_TZ
from src.gemini_utils import normalize_url
from src.inventory_manager import load_inventory, save_inventory

LAKEHOUSE_REGISTRY_PATH = "data/lakehouse_platforms_stack.yaml"


def load_lakehouse_stack_registry(path: str = LAKEHOUSE_REGISTRY_PATH) -> Dict[str, Any]:
    """Load the declarative Lakehouse / Databricks / Snowflake YAML registry."""
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict) or "pages" not in data:
        raise ValueError(f"Invalid lakehouse stack registry at {path}: missing 'pages'")
    return data


def save_lakehouse_stack_registry(registry: Dict[str, Any], path: str = LAKEHOUSE_REGISTRY_PATH) -> None:
    """Persist the declarative Lakehouse YAML registry deterministically."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    header = (
        "# Declarative Single Source of Truth for the Nubenetes Cloud Data Platforms & Open Lakehouse Pillar.\n"
        "# Drives V1 docs/{lakehouse-data-platforms,databricks,snowflake}.md and V2 4-tab comparison matrices.\n"
        "# Managed monthly by .github/workflows/01.4.lakehouse_stack_sync.yml (bounded slots, €0.00 free-first AI gate).\n\n"
    )
    body = yaml.safe_dump(registry, sort_keys=False, allow_unicode=True, width=1000)
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + body)


def _format_entry_stars_cell(entry: Dict[str, Any]) -> str:
    if entry.get("kind") == "doc":
        return "`Official Docs`"
    stars_txt = format_stars_compact(entry.get("stars", 0))
    delta = int(entry.get("delta_30d") or 0)
    if delta >= 50:
        return f"`{stars_txt}` (+{format_stars_compact(delta)})"
    return f"`{stars_txt}`"


def _format_entry_status_cell(entry: Dict[str, Any]) -> str:
    if entry.get("kind") == "doc":
        code = entry.get("http_status") or 200
        return f"Verified (`HTTP {code}`)"
    pushed = str(entry.get("pushed_at") or "")[:7] or "unknown"
    if entry.get("archived") or entry.get("status") == "archived":
        return f"**Archived (`{pushed}`)**"
    if entry.get("status") == "stale":
        return f"**Stale (`{pushed}`)**"
    return f"Active (`{pushed}`)"


def render_v2_lakehouse_page_matrix(registry: Dict[str, Any], page_slug: str) -> str:
    """Render the V2 dynamic 4-tab comparison matrix and Alumni drawer for one Lakehouse pillar page."""
    pages = registry.get("pages") or {}
    page = pages.get(page_slug)
    if not page:
        return ""
    policy = registry.get("policy") or {}
    pillars = page.get("pillars") or []
    alumni = page.get("alumni") or []
    last_verified = str(registry.get("last_verified_date") or datetime.now(MADRID_TZ).strftime("%Y-%m-%d"))
    max_slot = int(policy.get("max_active_per_pillar", 8))
    max_adds = int(policy.get("max_additions_per_run", 2))

    lines: List[str] = [
        "",
        "### Quick-Comparison Matrix and Automated Living Index",
        "",
        '!!! tip "Bounded-Slot Multi-Source Living Index (Monthly Automated Refresh)"',
        f"    Every repository and official documentation reference below was live-verified on **{last_verified}** and is refreshed monthly by `01.4.lakehouse_stack_sync.yml` (up to `{max_slot}` active slots per pillar, max `{max_adds}` net additions per month across **GitHub Search**, **Hacker News**, **Official MCP Registry**, **vendor Labs repos**, and **engineering RSS**). Superseded or archived entries move automatically to the folded **Alumni** drawer rather than vanishing.",
        "",
    ]

    for pillar in pillars:
        items = pillar.get("items") or []
        tab_title = pillar.get("tab_title") or pillar.get("heading")
        lines.append(f'=== "{tab_title} ({len(items)})"')
        lines.append("")
        lines.append("    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |")
        lines.append("    | :--- | ---: | :--- | :--- | :--- | :--- |")
        for e in items:
            label = e.get("full_name") if e.get("kind") == "repo" else e.get("title")
            stars_cell = _format_entry_stars_cell(e)
            stack = e.get("language") or ("Docs" if e.get("kind") == "doc" else "Multi")
            lic = e.get("license") or ("Official" if e.get("kind") == "doc" else "N/A")
            status_cell = _format_entry_status_cell(e)
            best_fit = str(e.get("best_fit") or "").replace("|", "-").strip()
            lines.append(f"    | [**{label}**]({e['url']}) | {stars_cell} | {stack} | `{lic}` | {status_cell} | {best_fit} |")
        lines.append("")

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
                f"    | [{a.get('full_name') or a['title']}]({a['url']}) | {a.get('former_pillar', 'N/A')} | `{format_stars_compact(a.get('stars', 0))}` | {reason} | `{demoted_on}` |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def _slugify_heading(text: str) -> str:
    """Create a GitHub/MkDocs-compatible lowercase anchor slug."""
    cleaned = "".join(ch.lower() if (ch.isalnum() or ch in (" ", "-")) else "" for ch in text)
    return "-".join(cleaned.split())


def render_v1_lakehouse_page_markdown(registry: Dict[str, Any], page_slug: str) -> str:
    """Deterministically render docs/<page_slug>.md preserving SVG embeds, callouts, and exact pillars."""
    page = (registry.get("pages") or {})[page_slug]
    pillars = page.get("pillars") or []
    alumni = page.get("alumni") or []

    toc = ["1. [Overview and Reference Architecture](#overview-and-reference-architecture)"] if page_slug != "lakehouse-data-platforms" else ["1. [Overview and End-to-End Architecture](#overview-and-end-to-end-architecture)"]
    overview_h2 = "Overview and End-to-End Architecture" if page_slug == "lakehouse-data-platforms" else "Overview and Reference Architecture"
    idx = 2
    for p in pillars:
        toc.append(f"{idx}. [{p['heading']}](#{_slugify_heading(p['heading'])})")
        idx += 1
    if alumni:
        toc.append(f"{idx}. [Alumni and Archived References](#alumni-and-archived-references)")

    lines: List[str] = [
        f"# {page['title']}",
        "",
        page["lead"],
        "",
        *toc,
        "",
        f"## {overview_h2}",
        "",
        page["overview_body"],
        "",
    ]
    if page.get("mermaid"):
        lines.extend([page["mermaid"].rstrip(), ""])
    lines.extend(
        [
            '<center markdown="1">',
            "",
            f"[![{page['svg_alt']}]({page['svg_path']})]({page['svg_path']})",
            "",
            "</center>",
            "",
            page["callout"],
            "",
        ]
    )

    for p in pillars:
        lines.append(f"## {p['heading']}")
        lines.append("")
        for e in p.get("items") or []:
            star_glyph = "" if (e.get("archived") or e.get("status") == "archived" or e.get("v2_stars", 4) < 4) else " 🌟"
            lines.append(f"- **(2026)** [{e['title']}]({e['url']}){star_glyph} - {e['summary']}")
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

    return "\n".join(lines)


def sync_lakehouse_registry_to_inventory(registry: Dict[str, Any]) -> int:
    """Sync Lakehouse / Databricks / Snowflake registry metadata into data/inventory.sql + data/inventory.yaml."""
    inv = load_inventory()
    now_ts = int(time.time())
    now_iso = datetime.now(MADRID_TZ).isoformat()
    touched = 0

    for page_slug, page in (registry.get("pages") or {}).items():
        v1_rel = f"docs/{page_slug}.md"
        v2_rel = f"{page_slug}.md"
        for pillar in page.get("pillars") or []:
            p_heading = pillar["heading"]
            for e in pillar.get("items") or []:
                key = normalize_url(e["url"])
                existing = inv.get(key)
                if e.get("preserve_inventory_hierarchy") and existing:
                    if e.get("kind") == "repo":
                        existing["gh_stars"] = int(e.get("stars") or existing.get("gh_stars") or 0)
                        existing["gh_pushed"] = str(e.get("pushed_at") or existing.get("gh_pushed") or "")
                        existing["gh_license"] = e.get("license") or existing.get("gh_license")
                    existing["last_checked"] = now_ts
                    v1_locs = list(existing.get("v1_locations") or [])
                    if v1_rel not in v1_locs:
                        v1_locs.append(v1_rel)
                    existing["v1_locations"] = v1_locs
                    v2_locs = list(existing.get("v2_locations") or [])
                    if v2_rel not in v2_locs:
                        v2_locs.append(v2_rel)
                    existing["v2_locations"] = v2_locs
                    inv[key] = existing
                    touched += 1
                    continue

                base = dict(existing) if existing else {}
                v1_locs = list(base.get("v1_locations") or [])
                if v1_rel not in v1_locs:
                    v1_locs.append(v1_rel)
                v2_locs = list(base.get("v2_locations") or [])
                if v2_rel not in v2_locs:
                    v2_locs.append(v2_rel)

                base.update(
                    {
                        "title": e["title"],
                        "description": e.get("best_fit") or e["title"],
                        "ai_summary": e.get("summary") or base.get("ai_summary") or "",
                        "year": base.get("year") or "2026",
                        "stars": int(e.get("v2_stars") or base.get("stars") or 4),
                        "language": base.get("language") or "en",
                        "resource_type": "Repository" if e.get("kind") == "repo" else "Documentation",
                        "complexity": e.get("complexity") or base.get("complexity") or "Intermediate",
                        "is_microservice": False,
                        "status": "online",
                        "addition_method": base.get("addition_method") or "manual",
                        "last_checked": now_ts,
                        "needs_ai_refresh": False,
                        "discovered_at": base.get("discovered_at") or now_iso,
                        "last_ai_eval": now_iso,
                        "hierarchy": base.get("hierarchy") or ["Data & Advanced Analytics", page["title"], p_heading],
                        "tags": list(e.get("tags") or base.get("tags") or ["[LAKEHOUSE]"]),
                        "v1_locations": v1_locs,
                        "v2_locations": v2_locs,
                        "youtube_mosaic": base.get("youtube_mosaic") or {},
                        "category": base.get("category") or page_slug,
                        "reputation_status": "Archived" if e.get("archived") else "Vetted",
                        "source_provenance": base.get("source_provenance") or "Lakehouse Living Index Registry",
                    }
                )
                if e.get("kind") == "repo":
                    base["gh_stars"] = int(e.get("stars") or 0)
                    base["gh_pushed"] = str(e.get("pushed_at") or "")
                    base["gh_license"] = e.get("license")
                inv[key] = base
                touched += 1

    save_inventory(inv)
    return touched
