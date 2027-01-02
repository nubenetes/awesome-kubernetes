"""Read-only Nubenetes MCP stdio server and CLI (pure Python standard library).

Reads local ``v2-docs/api/*.json`` when present in the workspace, otherwise
fetches live static JSON from ``https://nubenetes.com/api/`` with in-memory
caching (€0.00 runtime cost, zero credentials required).

Usage:
  # CLI queries
  python3 -m src.nubenetes_mcp search --query "cilium ebpf" --min-year 2025 --license permissive
  python3 -m src.nubenetes_mcp blueprints --query "gitops" --cloud "Kubernetes & CNCF"
  python3 -m src.nubenetes_mcp hub kubernetes
  python3 -m src.nubenetes_mcp audit terraform redis vault

  # MCP JSON-RPC 2.0 stdio server (Antigravity, Claude Code, Cursor, VS Code)
  python3 -m src.nubenetes_mcp --mcp
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_API_BASE = "https://nubenetes.com/api"
LOCAL_API_DIR = os.path.join("v2-docs", "api")
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL = "2025-03-26"
SERVER_NAME = "nubenetes-mcp"
SERVER_VERSION = "2.0.0"

MAX_QUERY_LEN = 400
MAX_DSL_TOKENS = 16
MAX_AUDIT_TOOLS = 25
MAX_TOOL_NAME_LEN = 120

_RESTRICTIVE_LIC_RE = re.compile(
    r"\b(bsl|busl|sspl|agpl|elastic|elv2|fsl|commons clause|polyform|source[- ]available|proprietary|commercial|custom)\b",
    re.I,
)
_COPYLEFT_LIC_RE = re.compile(r"\b(gpl|lgpl|mpl|epl|eupl|cddl|cpl)\b", re.I)
_PERMISSIVE_LIC_RE = re.compile(r"\b(mit|apache|bsd|isc|unlicense|cc0|zlib|0bsd|mpl-2\.0)\b", re.I)

CODE_TO_LIC_KIND = ("", "permissive", "restrictive", "copyleft", "other")
CODE_TO_CNCF = ("", "graduated", "incubating", "sandbox", "archived")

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

_CACHE: Dict[str, Any] = {}


def _classify_license_fallback(raw_lic: Any) -> Tuple[str, str]:
    s = str(raw_lic or "").strip()
    if not s or re.match(r"^(n/a|none|noassertion|null|unknown|other)$", s, re.I):
        return "", ""
    if _RESTRICTIVE_LIC_RE.search(s):
        return s, "restrictive"
    if _COPYLEFT_LIC_RE.search(s) and not re.search(r"mpl-2\.0", s, re.I):
        return s, "copyleft"
    if _PERMISSIVE_LIC_RE.search(s):
        return s, "permissive"
    return s, "other"


def _load_json_asset(filename: str, api_base: str = DEFAULT_API_BASE) -> Dict[str, Any]:
    cache_key = f"{api_base}|{filename}"
    if cache_key in _CACHE:
        return _CACHE[cache_key]

    local_path = os.path.join(LOCAL_API_DIR, filename)
    if os.path.isfile(local_path):
        with open(local_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        _CACHE[cache_key] = data
        return data

    url = f"{api_base.rstrip('/')}/{filename}"
    req = urllib.request.Request(url, headers={"User-Agent": "nubenetes-mcp/2.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    _CACHE[cache_key] = data
    return data


def _load_text_asset(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "nubenetes-mcp/2.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def _synthesize_fallback_items(api_base: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Synthesize unpacked catalog from /api/index.json + /api/blueprints.json when explore-index.json is unavailable."""
    idx_data = _load_json_asset("index.json", api_base=api_base)
    try:
        bp_data = _load_json_asset("blueprints.json", api_base=api_base)
    except Exception:
        bp_data = {"blueprints": []}
    cur_year = datetime.datetime.now(datetime.timezone.utc).year
    bp_counts: Dict[str, int] = {}
    for bp in bp_data.get("blueprints") or []:
        cs = str(bp.get("category_slug") or "")
        if cs:
            bp_counts[cs] = bp_counts.get(cs, 0) + 1

    seen_urls = set()
    items: List[Dict[str, Any]] = []
    categories: List[Dict[str, Any]] = []
    for cat in idx_data.get("categories") or []:
        slug = str(cat.get("slug") or "")
        title = str(cat.get("title") or slug)
        dim = str(cat.get("dimension") or "")
        categories.append({
            "slug": slug,
            "title": title,
            "dimension": dim,
            "url": str(cat.get("url") or f"https://nubenetes.com/{slug}/"),
            "resource_count": int(cat.get("resource_count") or 0),
            "fresh_count": int(cat.get("fresh_count", cat.get("fresh_2025_2026_count") or 0)),
            "blueprint_count": bp_counts.get(slug, 0),
        })
        for tr in cat.get("top_resources") or []:
            u = str(tr.get("url") or "").strip().lower().rstrip("/")
            if not u or u in seen_urls:
                continue
            seen_urls.add(u)
            pub_raw = str(tr.get("year") or "")
            pub_y = int(pub_raw[:4]) if len(pub_raw) >= 4 and pub_raw[:4].isdigit() else 0
            pushed_ym = str(tr.get("pushed_at") or "")[:7]
            push_y = int(pushed_ym[:4]) if len(pushed_ym) >= 4 and pushed_ym[:4].isdigit() else 0
            eff_y = max(pub_y, push_y)
            lic_raw = str(tr.get("gh_license") or "")
            if tr.get("license_kind"):
                lic, lic_kind = lic_raw, str(tr.get("license_kind") or "")
            else:
                lic, lic_kind = _classify_license_fallback(lic_raw)
            tags = [str(t) for t in (tr.get("tags") or [])]
            cncf = str(tr.get("cncf_status") or "").lower()
            summary = str(tr.get("summary") or "")
            archived = bool(tr.get("gh_archived")) or cncf == "archived" or "[ARCHIVED]" in [t.upper() for t in tags]
            legacy = "[LEGACY]" in [t.upper() for t in tags] or (eff_y > 0 and eff_y <= cur_year - 6 and cncf not in ("graduated", "incubating"))
            items.append({
                "title": str(tr.get("title") or ""),
                "url": str(tr.get("url") or ""),
                "category": slug,
                "category_title": title,
                "dimension": dim,
                "published_year": pub_y or None,
                "pushed_at": pushed_ym or None,
                "added_at": str(tr.get("added_at") or "") or None,
                "effective_year": eff_y or None,
                "impact_stars": int(tr.get("stars") or 0),
                "gh_stars": int(tr["gh_stars"]) if tr.get("gh_stars") is not None else None,
                "license": lic or None,
                "license_kind": lic_kind or None,
                "cncf_status": cncf or None,
                "archived": archived,
                "legacy": legacy,
                "is_github": "github.com/" in u,
                "is_official_docs": bool(re.search(r"(kubernetes\.io|learn\.microsoft\.com|cloud\.google\.com|docs\.aws\.amazon\.com|cncf\.io)", u)),
                "is_sovereign_eu": "[SOVEREIGN-EU]" in [t.upper() for t in tags],
                "tags": tags,
                "summary": summary,
                "_hay": f"{tr.get('title', '')} {summary} {slug} {title} {dim} {lic} {cncf} {' '.join(tags)}".lower(),
            })

    meta = {
        "source": "api-index-fallback",
        "current_year": cur_year,
        "fresh_min_year": cur_year - 2,
        "fresh_max_year": cur_year,
        "resource_count": int((idx_data.get("stats") or {}).get("v2_total_resources") or len(items)),
        "blueprint_count": len(bp_data.get("blueprints") or []),
        "category_count": len(categories),
        "dimensions": list(idx_data.get("dimensions") or []),
    }
    return meta, items, categories


def _load_catalog(api_base: str = DEFAULT_API_BASE) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Load explore-index.json with automatic fallback to index.json + blueprints.json on HTTP 404."""
    try:
        data = _load_json_asset("explore-index.json", api_base=api_base)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return _synthesize_fallback_items(api_base)
        raise
    items = _unpack_resources(data)
    meta_raw = data.get("meta") or {}
    cur_year = int(meta_raw.get("current_year") or 2027)
    fresh_min = int(meta_raw.get("fresh_min_year") or cur_year - 2)
    dims = list(data.get("dimensions") or [])
    bp_counts: Dict[str, int] = {}
    for b in data.get("blueprints") or []:
        if isinstance(b, list) and len(b) > 3:
            cs = str(b[3] or "")
            bp_counts[cs] = bp_counts.get(cs, 0) + 1
    cat_stats: Dict[str, Dict[str, int]] = {}
    for it in items:
        cs = it["category"]
        rec = cat_stats.setdefault(cs, {"total": 0, "fresh": 0})
        rec["total"] += 1
        if (it["effective_year"] or 0) >= fresh_min:
            rec["fresh"] += 1
    categories: List[Dict[str, Any]] = []
    for c in data.get("categories") or []:
        slug = str(c[0] or "")
        title = str(c[1] or slug)
        dim = dims[c[2]] if 0 <= c[2] < len(dims) else ""
        st = cat_stats.get(slug, {"total": 0, "fresh": 0})
        categories.append({
            "slug": slug,
            "title": title,
            "dimension": dim,
            "url": f"https://nubenetes.com/{slug}/",
            "resource_count": st["total"],
            "fresh_count": st["fresh"],
            "blueprint_count": bp_counts.get(slug, 0),
        })
    meta = dict(meta_raw, source="explore-index", current_year=cur_year, fresh_min_year=fresh_min, dimensions=dims)
    return meta, items, categories


def _unpack_resources(explore_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    dims = explore_data.get("dimensions") or []
    cats = explore_data.get("categories") or []
    lics = explore_data.get("licenses") or [""]
    tags = explore_data.get("tags") or []

    out: List[Dict[str, Any]] = []
    for row in explore_data.get("resources") or []:
        cat = cats[row[2]] if 0 <= row[2] < len(cats) else ["", "", 0]
        dim = dims[cat[2]] if 0 <= cat[2] < len(dims) else ""
        pub_y = int(row[3] or 0)
        pushed_ym = str(row[4] or "")
        push_y = int(pushed_ym[:4]) if len(pushed_ym) >= 4 and pushed_ym[:4].isdigit() else 0
        flags = int(row[11] or 0)
        lic = lics[row[8]] if 0 <= row[8] < len(lics) else ""
        lic_kind = CODE_TO_LIC_KIND[row[9]] if 0 <= row[9] < len(CODE_TO_LIC_KIND) else ""
        cncf = CODE_TO_CNCF[row[10]] if 0 <= row[10] < len(CODE_TO_CNCF) else ""
        item_tags = [tags[i] for i in (row[12] or []) if 0 <= i < len(tags)]
        title = str(row[0] or "")
        summary = str(row[13] or "")
        out.append({
            "title": title,
            "url": str(row[1] or ""),
            "category": str(cat[0] or ""),
            "category_title": str(cat[1] or ""),
            "dimension": dim,
            "published_year": pub_y or None,
            "pushed_at": pushed_ym or None,
            "added_at": str(row[5] or "") or None,
            "effective_year": max(pub_y, push_y) or None,
            "impact_stars": int(row[6] or 0),
            "gh_stars": int(row[7]) if int(row[7]) >= 0 else None,
            "license": lic or None,
            "license_kind": lic_kind or None,
            "cncf_status": cncf or None,
            "archived": bool(flags & FLAG_ARCHIVED),
            "legacy": bool(flags & FLAG_LEGACY),
            "is_github": bool(flags & FLAG_GITHUB),
            "is_official_docs": bool(flags & FLAG_OFFICIAL_DOCS),
            "is_sovereign_eu": bool(flags & FLAG_SOVEREIGN_EU),
            "tags": item_tags,
            "summary": summary,
            "_hay": f"{title} {summary} {cat[0]} {cat[1]} {dim} {lic} {cncf} {' '.join(item_tags)}".lower(),
        })
    return out


def _strip_private(item: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in item.items() if not k.startswith("_")}


def _parse_simple_dsl(raw_query: str) -> Tuple[List[str], List[str], List[Tuple[str, str, bool]]]:
    terms: List[str] = []
    excluded: List[str] = []
    ops: List[Tuple[str, str, bool]] = []
    clipped = str(raw_query or "")[:MAX_QUERY_LEN]
    for m in re.finditer(r'(-)?(?:([a-z]+):(?:"([^"]+)"|(\S+))|"([^"]+)"|(\S+))', clipped, re.I):
        neg = bool(m.group(1))
        ok, ov = m.group(2), m.group(3) or m.group(4)
        ph, wd = m.group(5), m.group(6)
        if ok and ov and ok.lower() in ("year", "y", "last", "pub", "published", "license", "lic", "cncf", "pushed", "stars", "impact", "archived"):
            if len(ops) < MAX_DSL_TOKENS:
                ops.append((ok.lower(), ov.lower(), neg))
        else:
            tok = (ph or wd or "").strip().lower()
            if tok:
                if neg and len(excluded) < MAX_DSL_TOKENS:
                    excluded.append(tok)
                elif not neg and len(terms) < MAX_DSL_TOKENS:
                    terms.append(tok)
    return terms, excluded, ops


def search_resources(
    query: str = "",
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    last_years: Optional[int] = None,
    year_mode: str = "effective",
    active_push_since: str = "",
    added_since: str = "",
    min_gh_stars: Optional[int] = None,
    min_impact: Optional[int] = None,
    license_kind: str = "any",
    cncf_status: str = "any",
    dimension: str = "",
    category: str = "",
    exclude_archived: bool = True,
    sort_by: str = "impact",
    limit: int = 15,
    api_base: str = DEFAULT_API_BASE,
) -> Dict[str, Any]:
    """Query curated Nubenetes V2 resources with flexible multi-dimensional filters."""
    meta, items, _ = _load_catalog(api_base=api_base)
    cat_target = str(category or "").strip().lower()
    if meta.get("source") != "explore-index" and cat_target and re.match(r"^[a-z0-9_-]+$", cat_target):
        try:
            cat_data = _load_json_asset(f"categories/{cat_target}.json", api_base=api_base)
            cur_y_tmp = int(meta.get("current_year") or 2027)
            items = []
            for tr in cat_data.get("resources") or []:
                pub_raw = str(tr.get("year") or "")
                pub_y = int(pub_raw[:4]) if len(pub_raw) >= 4 and pub_raw[:4].isdigit() else 0
                pushed_ym = str(tr.get("pushed_at") or "")[:7]
                push_y = int(pushed_ym[:4]) if len(pushed_ym) >= 4 and pushed_ym[:4].isdigit() else 0
                eff_y = max(pub_y, push_y)
                lic_raw = str(tr.get("gh_license") or "")
                lic, lic_kind = (lic_raw, str(tr.get("license_kind") or "")) if tr.get("license_kind") else _classify_license_fallback(lic_raw)
                tags = [str(t) for t in (tr.get("tags") or [])]
                cncf = str(tr.get("cncf_status") or "").lower()
                summary = str(tr.get("summary") or "")
                items.append({
                    "title": str(tr.get("title") or ""),
                    "url": str(tr.get("url") or ""),
                    "category": cat_target,
                    "category_title": str(cat_data.get("title") or cat_target),
                    "dimension": str(cat_data.get("dimension") or ""),
                    "published_year": pub_y or None,
                    "pushed_at": pushed_ym or None,
                    "added_at": str(tr.get("added_at") or "") or None,
                    "effective_year": eff_y or None,
                    "impact_stars": int(tr.get("stars") or 0),
                    "gh_stars": int(tr["gh_stars"]) if tr.get("gh_stars") is not None else None,
                    "license": lic or None,
                    "license_kind": lic_kind or None,
                    "cncf_status": cncf or None,
                    "archived": bool(tr.get("gh_archived")) or cncf == "archived",
                    "legacy": "[LEGACY]" in [t.upper() for t in tags] or (eff_y > 0 and eff_y <= cur_y_tmp - 6 and cncf not in ("graduated", "incubating")),
                    "is_github": "github.com/" in str(tr.get("url") or "").lower(),
                    "is_official_docs": False,
                    "is_sovereign_eu": "[SOVEREIGN-EU]" in [t.upper() for t in tags],
                    "tags": tags,
                    "summary": summary,
                    "_hay": f"{tr.get('title', '')} {summary} {cat_target} {lic} {cncf} {' '.join(tags)}".lower(),
                })
        except Exception:
            pass
    terms, excluded, ops = _parse_simple_dsl(query)
    cur_year = int(meta.get("current_year") or 2027)
    y_mode = str(year_mode or "effective").strip().lower()

    if last_years is not None:
        n_yrs = max(0, int(last_years))
        if min_year is None:
            min_year = cur_year - n_yrs
        if max_year is None:
            max_year = cur_year

    # Apply inline DSL shortcuts if explicit args omitted
    for ok, ov, neg in ops:
        if ok in ("year", "y", "last", "pub", "published") and not neg:
            if ok in ("pub", "published"):
                y_mode = "published"
            if ov in ("this", "current", "0y"):
                if min_year is None:
                    min_year = cur_year
                if max_year is None:
                    max_year = cur_year
            elif re.match(r"^\d{1,2}y$", ov):
                n_yrs = int(ov[:-1])
                if min_year is None:
                    min_year = cur_year - n_yrs
                if max_year is None:
                    max_year = cur_year
            elif ".." in ov:
                a, b = ov.split("..", 1)
                if a.isdigit() and min_year is None:
                    min_year = int(a)
                if b.isdigit() and max_year is None:
                    max_year = int(b)
            elif re.match(r"^\d{4}[-–]\d{4}$", ov):
                a, b = re.split(r"[-–]", ov, maxsplit=1)
                lo, hi = min(int(a), int(b)), max(int(a), int(b))
                if min_year is None:
                    min_year = lo
                if max_year is None:
                    max_year = hi
            elif ov.startswith(">=") and ov[2:].isdigit() and min_year is None:
                min_year = int(ov[2:])
            elif ov.startswith("<=") and ov[2:].isdigit() and max_year is None:
                max_year = int(ov[2:])
            elif ov.isdigit() and min_year is None and max_year is None:
                min_year = max_year = int(ov)
        elif ok in ("license", "lic") and not neg and license_kind == "any":
            license_kind = ov
        elif ok == "cncf" and not neg and cncf_status == "any":
            cncf_status = ov
        elif ok == "archived" and not neg:
            exclude_archived = ov in ("false", "0", "no")

    lic_target = str(license_kind or "any").strip().lower()
    cncf_target = str(cncf_status or "any").strip().lower()
    dim_target = str(dimension or "").strip().lower()
    capped_limit = max(1, min(100, int(limit or 15)))

    matches: List[Dict[str, Any]] = []
    for it in items:
        if exclude_archived and it["archived"]:
            continue
        if dim_target and dim_target not in it["dimension"].lower():
            continue
        if cat_target and cat_target != it["category"].lower() and cat_target not in it["category"].lower():
            continue
        if lic_target not in ("any", ""):
            if lic_target in ("permissive", "restrictive", "copyleft"):
                if it["license_kind"] != lic_target:
                    continue
            elif not it["license"] or lic_target not in it["license"].lower():
                continue
        if cncf_target not in ("any", ""):
            if cncf_target in ("true", "yes"):
                if not it["cncf_status"]:
                    continue
            elif it["cncf_status"] != cncf_target:
                continue
        if min_year is not None or max_year is not None:
            if y_mode == "published":
                ey = it["published_year"] or 0
            elif y_mode == "pushed":
                ps = it["pushed_at"] or ""
                ey = int(ps[:4]) if len(ps) >= 4 and ps[:4].isdigit() else 0
            else:
                ey = it["effective_year"] or 0
            if min_year is not None and ey < min_year:
                continue
            if max_year is not None and (not ey or ey > max_year):
                continue
        if active_push_since and (not it["pushed_at"] or it["pushed_at"] < active_push_since):
            continue
        if added_since and (not it["added_at"] or it["added_at"] < added_since):
            continue
        if min_gh_stars is not None and (it["gh_stars"] is None or it["gh_stars"] < min_gh_stars):
            continue
        if min_impact is not None and it["impact_stars"] < min_impact:
            continue
        if any(t not in it["_hay"] for t in terms):
            continue
        if any(ex in it["_hay"] for ex in excluded):
            continue
        matches.append(it)

    if sort_by == "newest":
        matches.sort(key=lambda x: (-(x["published_year"] or 0), -(x["effective_year"] or 0), -x["impact_stars"]))
    elif sort_by == "pushed":
        matches.sort(key=lambda x: (x["pushed_at"] or "", x["gh_stars"] or -1, x["impact_stars"]), reverse=True)
    elif sort_by == "added":
        matches.sort(key=lambda x: (x["added_at"] or "", x["effective_year"] or 0), reverse=True)
    elif sort_by == "stars":
        matches.sort(key=lambda x: (-(x["gh_stars"] or -1), -x["impact_stars"], -(x["effective_year"] or 0)))
    else:
        matches.sort(key=lambda x: (-x["impact_stars"], -(x["gh_stars"] or -1), -(x["effective_year"] or 0)))

    return {
        "total_matches": len(matches),
        "returned": min(len(matches), capped_limit),
        "sort_by": sort_by,
        "results": [_strip_private(m) for m in matches[:capped_limit]],
    }


def search_blueprints(
    query: str = "",
    track: Optional[int] = None,
    category: str = "",
    cloud: str = "",
    role: str = "",
    sort_by: str = "track",
    limit: int = 15,
    api_base: str = DEFAULT_API_BASE,
) -> Dict[str, Any]:
    """Filter Nubenetes Visual Architecture Blueprints."""
    data = _load_json_asset("blueprints.json", api_base=api_base)
    bps = data.get("blueprints") or []
    q_toks = [t for t in str(query or "").lower().split() if t]
    cat_low = str(category or "").strip().lower()
    cloud_low = str(cloud or "").strip().lower()
    role_low = str(role or "").strip().lower()
    sort_mode = str(sort_by or "track").strip().lower()
    capped = max(1, min(100, int(limit or 15)))

    hits: List[Dict[str, Any]] = []
    for bp in bps:
        if track is not None and int(bp.get("track_number") or 0) != int(track):
            continue
        if cat_low and cat_low != str(bp.get("category_slug") or "").lower():
            continue
        if cloud_low and not any(cloud_low in str(c).lower() for c in (bp.get("clouds") or [])):
            continue
        if role_low and not any(role_low in str(r).lower() for r in (bp.get("roles") or [])):
            continue
        blob = " ".join([
            str(bp.get("title") or ""),
            str(bp.get("summary") or ""),
            str(bp.get("track_title") or ""),
            str(bp.get("category_title") or ""),
            str(bp.get("badge") or ""),
        ]).lower()
        if q_toks and any(t not in blob for t in q_toks):
            continue
        hits.append({
            "title": bp.get("title"),
            "track_number": bp.get("track_number"),
            "track_title": bp.get("track_title"),
            "category_slug": bp.get("category_slug"),
            "clouds": bp.get("clouds"),
            "roles": bp.get("roles"),
            "url": f"https://nubenetes.com{bp.get('deep_dive_url') or '/blueprints/'}",
            "svg_url": f"https://nubenetes.com{bp.get('primary_svg') or ''}",
            "summary": bp.get("summary"),
        })

    if sort_mode == "title":
        hits.sort(key=lambda x: str(x.get("title") or "").lower())
    elif sort_mode == "recent":
        hits.reverse()

    return {"total_matches": len(hits), "returned": min(len(hits), capped), "results": hits[:capped]}


def list_categories(
    dimension: str = "",
    query: str = "",
    limit: int = 200,
    api_base: str = DEFAULT_API_BASE,
) -> Dict[str, Any]:
    """List Nubenetes V2 dimensions and category hubs with counts."""
    meta, _, categories = _load_catalog(api_base=api_base)
    dim_low = str(dimension or "").strip().lower()
    q_low = str(query or "").strip().lower()
    capped = max(1, min(300, int(limit or 200)))
    hits = [
        c for c in categories
        if (not dim_low or dim_low in str(c.get("dimension") or "").lower())
        and (not q_low or q_low in f"{c.get('slug', '')} {c.get('title', '')} {c.get('dimension', '')}".lower())
    ]
    return {
        "source": meta.get("source"),
        "total_categories": len(hits),
        "returned": min(len(hits), capped),
        "dimensions": meta.get("dimensions") or [],
        "categories": hits[:capped],
    }


def get_category_hub(slug: str, api_base: str = DEFAULT_API_BASE) -> Dict[str, Any]:
    """Return metadata, blueprints, and top resources for a single category slug."""
    clean_slug = str(slug or "").strip().strip("/")
    cat_data = _load_json_asset(f"categories/{clean_slug}.json", api_base=api_base)
    bp_res = search_blueprints(category=clean_slug, limit=25, api_base=api_base)
    return {
        "slug": clean_slug,
        "title": cat_data.get("title"),
        "dimension": cat_data.get("dimension"),
        "url": cat_data.get("url"),
        "resource_count": cat_data.get("resource_count"),
        "fresh_count": cat_data.get("fresh_count", cat_data.get("fresh_2025_2026_count")),
        "top_tags": cat_data.get("top_tags"),
        "blueprints": bp_res["results"],
        "top_resources": (cat_data.get("resources") or [])[:15],
    }


_KNOWN_GOV_PROJECTS: List[Dict[str, Any]] = [
    {"aliases": ("terraform", "hashicorp/terraform"), "title": "Terraform", "canonical_url": "https://github.com/hashicorp/terraform", "category": "terraform", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["OpenTofu", "Pulumi", "Crossplane"]},
    {"aliases": ("vault", "hashicorp/vault"), "title": "HashiCorp Vault", "canonical_url": "https://github.com/hashicorp/vault", "category": "securityascode", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["OpenBao", "External Secrets Operator"]},
    {"aliases": ("consul", "hashicorp/consul"), "title": "HashiCorp Consul", "canonical_url": "https://github.com/hashicorp/consul", "category": "servicemesh", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Cilium", "Istio", "etcd"]},
    {"aliases": ("nomad", "hashicorp/nomad"), "title": "HashiCorp Nomad", "canonical_url": "https://github.com/hashicorp/nomad", "category": "kubernetes-alternatives", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Kubernetes", "k3s"]},
    {"aliases": ("packer", "hashicorp/packer"), "title": "HashiCorp Packer", "canonical_url": "https://github.com/hashicorp/packer", "category": "iac", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["mkosi", "bootc"]},
    {"aliases": ("boundary", "hashicorp/boundary"), "title": "HashiCorp Boundary", "canonical_url": "https://github.com/hashicorp/boundary", "category": "securityascode", "license": "BSL-1.1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["NetBird", "Tailscale"]},
    {"aliases": ("redis", "redis/redis"), "title": "Redis", "canonical_url": "https://github.com/redis/redis", "category": "caching", "license": "AGPL-3.0 / RSALv2 / SSPLv1", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Valkey", "Dragonfly"]},
    {"aliases": ("mongodb", "mongo", "mongodb/mongo"), "title": "MongoDB", "canonical_url": "https://github.com/mongodb/mongo", "category": "nosql", "license": "SSPL-1.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["FerretDB", "PostgreSQL"]},
    {"aliases": ("elasticsearch", "elastic/elasticsearch"), "title": "Elasticsearch", "canonical_url": "https://github.com/elastic/elasticsearch", "category": "monitoring", "license": "ELv2 / SSPL-1.0 / AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["OpenSearch", "VictoriaLogs"]},
    {"aliases": ("kibana", "elastic/kibana"), "title": "Kibana", "canonical_url": "https://github.com/elastic/kibana", "category": "monitoring", "license": "ELv2 / SSPL-1.0 / AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["OpenSearch Dashboards", "Perses"]},
    {"aliases": ("minio", "minio/minio"), "title": "MinIO", "canonical_url": "https://github.com/minio/minio", "category": "kubernetes-storage", "license": "AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Rook-Ceph", "SeaweedFS", "Garage"]},
    {"aliases": ("grafana", "grafana/grafana"), "title": "Grafana", "canonical_url": "https://github.com/grafana/grafana", "category": "grafana", "license": "AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Perses"]},
    {"aliases": ("loki", "grafana/loki"), "title": "Grafana Loki", "canonical_url": "https://github.com/grafana/loki", "category": "grafana", "license": "AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["VictoriaLogs", "OpenSearch"]},
    {"aliases": ("tempo", "grafana/tempo"), "title": "Grafana Tempo", "canonical_url": "https://github.com/grafana/tempo", "category": "grafana", "license": "AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Jaeger", "OpenTelemetry"]},
    {"aliases": ("mimir", "grafana/mimir"), "title": "Grafana Mimir", "canonical_url": "https://github.com/grafana/mimir", "category": "grafana", "license": "AGPL-3.0", "license_kind": "restrictive", "cncf_status": None, "permissive_alternatives": ["Thanos", "VictoriaMetrics"]},
    {"aliases": ("cilium", "cilium/cilium"), "title": "Cilium", "canonical_url": "https://github.com/cilium/cilium", "category": "kubernetes-networking", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("argocd", "argo-cd", "argoproj/argo-cd"), "title": "Argo CD", "canonical_url": "https://github.com/argoproj/argo-cd", "category": "argo", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("prometheus", "prometheus/prometheus"), "title": "Prometheus", "canonical_url": "https://github.com/prometheus/prometheus", "category": "prometheus", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("kubernetes", "k8s", "kubernetes/kubernetes"), "title": "Kubernetes", "canonical_url": "https://github.com/kubernetes/kubernetes", "category": "kubernetes", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("istio", "istio/istio"), "title": "Istio", "canonical_url": "https://github.com/istio/istio", "category": "istio", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("envoy", "envoyproxy/envoy"), "title": "Envoy", "canonical_url": "https://github.com/envoyproxy/envoy", "category": "servicemesh", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("helm", "helm/helm"), "title": "Helm", "canonical_url": "https://github.com/helm/helm", "category": "helm", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("flux", "flux2", "fluxcd/flux2"), "title": "Flux", "canonical_url": "https://github.com/fluxcd/flux2", "category": "flux", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("kubevirt", "kubevirt/kubevirt"), "title": "KubeVirt", "canonical_url": "https://github.com/kubevirt/kubevirt", "category": "vmware-exit-virtualization", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("opentelemetry", "otel"), "title": "OpenTelemetry", "canonical_url": "https://github.com/open-telemetry", "category": "monitoring", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "incubating", "permissive_alternatives": []},
    {"aliases": ("opentofu", "opentofu/opentofu"), "title": "OpenTofu", "canonical_url": "https://github.com/opentofu/opentofu", "category": "iac", "license": "MPL-2.0", "license_kind": "permissive", "cncf_status": "sandbox", "permissive_alternatives": []},
    {"aliases": ("valkey", "valkey-io/valkey"), "title": "Valkey", "canonical_url": "https://github.com/valkey-io/valkey", "category": "caching", "license": "BSD-3-Clause", "license_kind": "permissive", "cncf_status": None, "permissive_alternatives": []},
    {"aliases": ("openbao", "openbao/openbao"), "title": "OpenBao", "canonical_url": "https://github.com/openbao/openbao", "category": "securityascode", "license": "MPL-2.0", "license_kind": "permissive", "cncf_status": None, "permissive_alternatives": []},
    {"aliases": ("crossplane", "crossplane/crossplane"), "title": "Crossplane", "canonical_url": "https://github.com/crossplane/crossplane", "category": "crossplane", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("kyverno", "kyverno/kyverno"), "title": "Kyverno", "canonical_url": "https://github.com/kyverno/kyverno", "category": "securityascode", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("falco", "falcosecurity/falco"), "title": "Falco", "canonical_url": "https://github.com/falcosecurity/falco", "category": "kubernetes-security", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("keda", "kedacore/keda"), "title": "KEDA", "canonical_url": "https://github.com/kedacore/keda", "category": "kubernetes-autoscaling", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("cert-manager", "cert-manager/cert-manager"), "title": "cert-manager", "canonical_url": "https://github.com/cert-manager/cert-manager", "category": "kubernetes-security", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("harbor", "goharbor/harbor"), "title": "Harbor", "canonical_url": "https://github.com/goharbor/harbor", "category": "registries", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
    {"aliases": ("backstage", "backstage/backstage"), "title": "Backstage", "canonical_url": "https://github.com/backstage/backstage", "category": "developerportals", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "incubating", "permissive_alternatives": []},
    {"aliases": ("dapr", "dapr/dapr"), "title": "Dapr", "canonical_url": "https://github.com/dapr/dapr", "category": "servicemesh", "license": "Apache-2.0", "license_kind": "permissive", "cncf_status": "graduated", "permissive_alternatives": []},
]

KNOWN_PROJECT_GOVERNANCE: Dict[str, Dict[str, Any]] = {
    alias: entry for entry in _KNOWN_GOV_PROJECTS for alias in entry["aliases"]
}


def audit_stack_governance(tools: List[str], api_base: str = DEFAULT_API_BASE) -> Dict[str, Any]:
    """Audit a list of tools for SPDX license risk, archival status, push recency, and CNCF tier."""
    _, items, _ = _load_catalog(api_base=api_base)
    gh_root_re = re.compile(r"^https?://(?:www\.)?github\.com/([^/]+)/([^/#?]+)(?:/(.*))?$", re.I)
    deep_gh_re = re.compile(r"/(?:releases|pull|issues|discussions)/", re.I)
    report: List[Dict[str, Any]] = []

    if len(tools) > MAX_AUDIT_TOOLS:
        raise ValueError(f"Maximum {MAX_AUDIT_TOOLS} tools per audit_stack_governance call")

    for raw_tool in tools:
        needle = str(raw_tool or "")[:MAX_TOOL_NAME_LEN].strip().lower()
        if not needle:
            continue

        gov = KNOWN_PROJECT_GOVERNANCE.get(needle) or KNOWN_PROJECT_GOVERNANCE.get(needle.replace("_", "-"))
        gov_prefix = str(gov["canonical_url"]).lower() if gov else ""

        scored: List[Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = []
        is_path_query = "/" in needle
        wb_re = re.compile(rf"\b{re.escape(needle)}\b", re.I) if not is_path_query else None
        prefix_re = re.compile(rf"^{re.escape(needle)}(?:\s*[:\-–—(]|$)", re.I) if not is_path_query else None
        prep_re = re.compile(rf"\b(?:for|with|on|in|using)\s+{re.escape(needle)}\b", re.I) if not is_path_query else None

        def _matches_gov_url(u: str) -> bool:
            return bool(gov_prefix and (u == gov_prefix or u.startswith(f"{gov_prefix}/") or u.startswith(f"{gov_prefix}?") or u.startswith(f"{gov_prefix}#")))

        for it in items:
            url_low = it["url"].lower().rstrip("/")
            if _matches_gov_url(url_low):
                m = gh_root_re.match(url_low)
                is_root = bool(m and not (m.group(3) or "").strip("/"))
                scored.append(((-1, -1 if is_root else 0, -it["impact_stars"], -(it["gh_stars"] or -1)), it))
                continue
            if is_path_query:
                if needle not in url_low:
                    continue
                m = gh_root_re.match(url_low)
                is_root = bool(m and not (m.group(3) or "").strip("/"))
                tier = 0 if is_root else 1
                scored.append(((tier, -1 if is_root else 0, -it["impact_stars"], -(it["gh_stars"] or -1)), it))
                continue

            clean_title = re.sub(r"[🌟⭐]", "", it["title"]).strip().lower()
            m = gh_root_re.match(url_low)
            owner = m.group(1).lower() if m else ""
            repo = m.group(2).lower().removesuffix(".git") if m else ""
            rest = (m.group(3) or "").strip("/") if m else ""
            is_root = bool(m and not rest)

            title_hit = bool(wb_re.search(clean_title))
            url_hit = bool(wb_re.search(url_low))
            repo_norm_eq = is_root and repo.replace("-", "") == needle.replace("-", "")
            if not (title_hit or url_hit or repo_norm_eq):
                continue

            if repo == needle and owner == needle:
                tier = 0
            elif repo_norm_eq:
                tier = 1
            elif clean_title == needle or bool(prefix_re.match(clean_title)):
                tier = 2
            elif title_hit and not bool(prep_re.search(clean_title)):
                tier = 3
            else:
                tier = 4

            scored.append(((tier, -1 if is_root else 0, -it["impact_stars"], -(it["gh_stars"] or -1)), it))

        if not scored and not gov:
            report.append({"query": raw_tool, "status": "not_found"})
            continue

        scored.sort(key=lambda pair: pair[0])
        best = scored[0][1] if scored else None
        matched_canonical = bool(best and _matches_gov_url(best["url"].lower().rstrip("/")))

        if gov and not matched_canonical:
            matched_title = gov["title"]
            url = gov["canonical_url"]
            category = gov["category"]
            lic = gov["license"]
            lic_kind = gov["license_kind"]
            cncf = gov["cncf_status"]
            archived = False
            legacy = False
            pushed_at = None
            gh_stars = None
        elif gov and matched_canonical:
            assert best is not None
            matched_title = best["title"]
            url = gov["canonical_url"] if deep_gh_re.search(best["url"]) else best["url"]
            category = best["category"]
            lic = best["license"] or gov["license"]
            lic_kind = best["license_kind"] or gov["license_kind"]
            cncf = best["cncf_status"] or gov["cncf_status"]
            archived = best["archived"]
            legacy = best["legacy"]
            pushed_at = best["pushed_at"]
            gh_stars = best["gh_stars"]
        else:
            assert best is not None
            matched_title = best["title"]
            url = best["url"]
            category = best["category"]
            lic = best["license"]
            lic_kind = best["license_kind"]
            cncf = best["cncf_status"]
            archived = best["archived"]
            legacy = best["legacy"]
            pushed_at = best["pushed_at"]
            gh_stars = best["gh_stars"]

        risks: List[str] = []
        if archived:
            risks.append("archived_upstream")
        if lic_kind == "restrictive":
            risks.append("restrictive_license")
        if legacy:
            risks.append("legacy_or_stale")
        entry: Dict[str, Any] = {
            "query": raw_tool,
            "status": "flagged" if risks else "ok",
            "risks": risks,
            "matched_title": matched_title,
            "url": url,
            "category": category,
            "license": lic,
            "license_kind": lic_kind,
            "cncf_status": cncf,
            "archived": archived,
            "pushed_at": pushed_at,
            "gh_stars": gh_stars,
        }
        if gov and gov.get("permissive_alternatives"):
            entry["permissive_alternatives"] = list(gov["permissive_alternatives"])
        report.append(entry)

    return {"audited": len(report), "results": report}


def _ro_annotations(title: str) -> Dict[str, Any]:
    return {
        "title": title,
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    }


MCP_TOOLS = [
    {
        "name": "search_resources",
        "description": "Search Nubenetes V2 curated Cloud Native, Kubernetes, AI/MCP, Sovereign Cloud, and DevOps resources with arbitrary year ranges, GitHub push recency, SPDX license filters, CNCF maturity, stars, and DSL operators.",
        "annotations": _ro_annotations("Search Curated Resources"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "maxLength": 400, "description": "Free text and/or DSL operators (e.g. 'cilium last:3y license:permissive -bsl', 'year:2021-2024', 'pub:2020-2022')"},
                "min_year": {"type": "integer"},
                "max_year": {"type": "integer"},
                "last_years": {"type": "integer", "description": "Shortcut rolling horizon in years (e.g. 1, 2, 3, 4)"},
                "year_mode": {"type": "string", "enum": ["effective", "published", "pushed"], "default": "effective"},
                "active_push_since": {"type": "string", "description": "YYYY-MM cutoff for GitHub push activity"},
                "added_since": {"type": "string", "description": "YYYY-MM or YYYY-MM-DD cutoff for Nubenetes discovery date"},
                "min_gh_stars": {"type": "integer"},
                "min_impact": {"type": "integer", "minimum": 1, "maximum": 5},
                "license_kind": {"type": "string", "enum": ["any", "permissive", "restrictive", "copyleft"]},
                "cncf_status": {"type": "string", "enum": ["any", "graduated", "incubating", "sandbox"]},
                "dimension": {"type": "string"},
                "category": {"type": "string"},
                "exclude_archived": {"type": "boolean", "default": True},
                "sort_by": {"type": "string", "enum": ["impact", "newest", "pushed", "added", "stars"], "default": "impact"},
                "limit": {"type": "integer", "default": 15, "maximum": 100},
            },
        },
    },
    {
        "name": "search_blueprints",
        "description": "Search Nubenetes original dark-slate vector SVG Architecture Blueprints by topic, track, category hub, cloud, or role.",
        "annotations": _ro_annotations("Search Architecture Blueprints"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "maxLength": 400},
                "track": {"type": "integer", "minimum": 1, "maximum": 8},
                "category": {"type": "string"},
                "cloud": {"type": "string"},
                "role": {"type": "string"},
                "sort_by": {"type": "string", "enum": ["track", "recent", "title"], "default": "track"},
                "limit": {"type": "integer", "default": 15, "maximum": 100},
            },
        },
    },
    {
        "name": "get_category_hub",
        "description": "Fetch full metadata, blueprints, and top ranked resources for a Nubenetes V2 category slug.",
        "annotations": _ro_annotations("Get Category Hub"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string", "description": "Category slug, e.g. 'kubernetes', 'ai-agents-mcp', 'finops'"},
            },
            "required": ["slug"],
        },
    },
    {
        "name": "audit_stack_governance",
        "description": "Audit a list of infrastructure or AI tools against Nubenetes metadata for restrictive licenses (BSL/SSPL/AGPL), archived GitHub repos, stale push dates, and CNCF maturity.",
        "annotations": _ro_annotations("Audit Stack Governance"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "tools": {"type": "array", "maxItems": 25, "items": {"type": "string", "maxLength": 120}},
            },
            "required": ["tools"],
        },
    },
    {
        "name": "list_categories",
        "description": "List Nubenetes V2 dimensions and category hubs with resource, freshness, and blueprint counts.",
        "annotations": _ro_annotations("List Category Hubs"),
        "inputSchema": {
            "type": "object",
            "properties": {
                "dimension": {"type": "string", "maxLength": 120},
                "query": {"type": "string", "maxLength": 400},
                "limit": {"type": "integer", "default": 200, "maximum": 300},
            },
        },
    },
]

MCP_RESOURCES = [
    {
        "uri": "nubenetes://portal/overview",
        "name": "Portal Overview & Stats",
        "description": "Nubenetes V2 catalog metadata, dimensions, Fresh rolling window, and public API endpoints.",
        "mimeType": "application/json",
    },
    {
        "uri": "nubenetes://portal/blueprints",
        "name": "Architecture Blueprints Catalog",
        "description": "Structured catalog of all original Nubenetes SVG Architecture Blueprints.",
        "mimeType": "application/json",
    },
    {
        "uri": "nubenetes://portal/llms.txt",
        "name": "Curated Flagship Index (llms.txt)",
        "description": "Nubenetes V2 flagship Markdown index for AI coding agents.",
        "mimeType": "text/markdown",
    },
]

MCP_PROMPTS = [
    {
        "name": "recommend-cloud-native-stack",
        "description": "Recommend a verified Cloud Native / AI architecture using Nubenetes V2 tools, licenses, and SVG blueprints.",
        "arguments": [
            {"name": "use_case", "description": "Target architecture or problem statement", "required": True},
            {"name": "last_years", "description": "Optional rolling year horizon (e.g. 1, 2, 3, 4)", "required": False},
            {"name": "license_policy", "description": "Optional license requirement (permissive, any)", "required": False},
        ],
    },
    {
        "name": "audit-bill-of-materials",
        "description": "Audit a comma-separated list of tools for BSL/SSPL/AGPL license shifts, archived GitHub repos, and CNCF maturity.",
        "arguments": [
            {"name": "tools", "description": "Comma-separated tool names, e.g. cilium,terraform,redis,argocd", "required": True},
        ],
    },
]


def handle_mcp_request(msg: Dict[str, Any], api_base: str = DEFAULT_API_BASE) -> Optional[Dict[str, Any]]:
    """Process one JSON-RPC 2.0 MCP message and return a response dict (or None for notifications)."""
    method = str(msg.get("method") or "")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if msg_id is None or method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "initialize":
        requested = str(params.get("protocolVersion") or "")
        negotiated = requested if requested in SUPPORTED_PROTOCOLS else DEFAULT_PROTOCOL
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": negotiated,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"listChanged": False},
                    "prompts": {"listChanged": False},
                },
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": MCP_TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = dict(params.get("arguments") or {})
        args["api_base"] = api_base
        try:
            if name == "search_resources":
                payload = search_resources(**args)
            elif name == "search_blueprints":
                payload = search_blueprints(**args)
            elif name == "get_category_hub":
                payload = get_category_hub(**args)
            elif name == "audit_stack_governance":
                payload = audit_stack_governance(**args)
            elif name == "list_categories":
                payload = list_categories(**args)
            elif name == "search_nubenetes_v2":
                payload = search_resources(
                    query=str(args.get("query") or ""),
                    category=str(args.get("slug") or ""),
                    limit=int(args.get("limit") or 12),
                    api_base=api_base,
                )
            elif name == "list_nubenetes_blueprints":
                payload = search_blueprints(
                    query=str(args.get("query") or ""),
                    limit=int(args.get("limit") or 10),
                    api_base=api_base,
                )
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {name}"},
                }
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"resources": MCP_RESOURCES}}
    if method == "resources/read":
        uri = str(params.get("uri") or "")
        try:
            if uri == "nubenetes://portal/overview":
                meta, _, _ = _load_catalog(api_base=api_base)
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "contents": [{
                            "uri": uri,
                            "mimeType": "application/json",
                            "text": json.dumps(meta, indent=2, ensure_ascii=False),
                        }]
                    },
                }
            if uri == "nubenetes://portal/blueprints":
                bp_data = _load_json_asset("blueprints.json", api_base=api_base)
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "contents": [{
                            "uri": uri,
                            "mimeType": "application/json",
                            "text": json.dumps(bp_data, indent=2, ensure_ascii=False),
                        }]
                    },
                }
            if uri == "nubenetes://portal/llms.txt":
                local_llms = os.path.join("v2-docs", "llms.txt")
                if os.path.isfile(local_llms):
                    with open(local_llms, "r", encoding="utf-8") as fh:
                        txt = fh.read()
                else:
                    txt = _load_text_asset("https://nubenetes.com/llms.txt")
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": txt}]},
                }
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32002, "message": f"Resource not found: {uri}"}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": str(exc)}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"prompts": MCP_PROMPTS}}
    if method == "prompts/get":
        name = str(params.get("name") or "")
        p_args = params.get("arguments") or {}
        if name == "recommend-cloud-native-stack":
            use_case = str(p_args.get("use_case") or "Kubernetes production platform").strip()
            last_y = f" within the last {p_args['last_years']} year(s)" if p_args.get("last_years") else ""
            lic = f" prioritizing {p_args['license_policy']} licenses" if p_args.get("license_policy") else ""
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "description": "Recommend a verified Nubenetes V2 Cloud Native stack",
                    "messages": [{
                        "role": "user",
                        "content": {
                            "type": "text",
                            "text": (
                                f'Use the Nubenetes MCP tools (search_resources and search_blueprints) to design '
                                f'a production-ready architecture for: "{use_case}"{last_y}{lic}. '
                                f"Cite exact URLs, GitHub stars, licenses, CNCF maturity, and matching SVG blueprint links."
                            ),
                        },
                    }],
                },
            }
        if name == "audit-bill-of-materials":
            tools_str = str(p_args.get("tools") or "cilium,terraform,redis,argocd").strip()
            quoted = ", ".join(json.dumps(t.strip()) for t in tools_str.split(",") if t.strip())
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "description": "Audit infrastructure tools for license and archival risk",
                    "messages": [{
                        "role": "user",
                        "content": {
                            "type": "text",
                            "text": (
                                f"Call audit_stack_governance with tools=[{quoted}]. Summarize any "
                                "archived_upstream, restrictive_license (BSL/SSPL/AGPL), or legacy_or_stale flags "
                                "and suggest permissive CNCF alternatives via search_resources."
                            ),
                        },
                    }],
                },
            }
        return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32602, "message": f"Unknown prompt: {name}"}}

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_mcp_stdio(api_base: str = DEFAULT_API_BASE) -> None:
    """Serve MCP JSON-RPC 2.0 requests line-by-line over stdin/stdout."""
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_mcp_request(msg, api_base=api_base)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Nubenetes V2 read-only MCP server & CLI")
    parser.add_argument("--mcp", action="store_true", help="Run as MCP JSON-RPC 2.0 stdio server")
    parser.add_argument("--api-base", default=DEFAULT_API_BASE, help="Fallback remote API base URL")
    sub = parser.add_subparsers(dest="cmd")

    p_s = sub.add_parser("search", help="Search curated resources")
    p_s.add_argument("--query", default="")
    p_s.add_argument("--min-year", type=int, default=None)
    p_s.add_argument("--max-year", type=int, default=None)
    p_s.add_argument("--last-years", type=int, default=None, help="Filter last N years (e.g. 1, 2, 3, 4)")
    p_s.add_argument("--year-mode", choices=["effective", "published", "pushed"], default="effective")
    p_s.add_argument("--pushed-since", default="")
    p_s.add_argument("--added-since", default="")
    p_s.add_argument("--min-stars", type=int, default=None)
    p_s.add_argument("--min-impact", type=int, default=None)
    p_s.add_argument("--license", default="any")
    p_s.add_argument("--cncf", default="any")
    p_s.add_argument("--dimension", default="")
    p_s.add_argument("--category", default="")
    p_s.add_argument("--include-archived", action="store_true")
    p_s.add_argument("--sort", default="impact")
    p_s.add_argument("--limit", type=int, default=15)

    p_b = sub.add_parser("blueprints", help="Search SVG architecture blueprints")
    p_b.add_argument("--query", default="")
    p_b.add_argument("--track", type=int, default=None)
    p_b.add_argument("--category", default="")
    p_b.add_argument("--cloud", default="")
    p_b.add_argument("--role", default="")
    p_b.add_argument("--sort", choices=["track", "recent", "title"], default="track")
    p_b.add_argument("--limit", type=int, default=15)

    p_h = sub.add_parser("hub", help="Get details for a category hub slug")
    p_h.add_argument("slug")

    p_c = sub.add_parser("categories", help="List dimensions and category hubs")
    p_c.add_argument("--dimension", default="")
    p_c.add_argument("--query", default="")
    p_c.add_argument("--limit", type=int, default=200)

    p_a = sub.add_parser("audit", help="Audit tools for license/archive governance risks")
    p_a.add_argument("tools", nargs="+")

    args = parser.parse_args(argv)
    if args.mcp:
        run_mcp_stdio(api_base=args.api_base)
        return 0

    if args.cmd == "search":
        res = search_resources(
            query=args.query,
            min_year=args.min_year,
            max_year=args.max_year,
            last_years=args.last_years,
            year_mode=args.year_mode,
            active_push_since=args.pushed_since,
            added_since=args.added_since,
            min_gh_stars=args.min_stars,
            min_impact=args.min_impact,
            license_kind=args.license,
            cncf_status=args.cncf,
            dimension=args.dimension,
            category=args.category,
            exclude_archived=not args.include_archived,
            sort_by=args.sort,
            limit=args.limit,
            api_base=args.api_base,
        )
    elif args.cmd == "blueprints":
        res = search_blueprints(
            query=args.query,
            track=args.track,
            category=args.category,
            cloud=args.cloud,
            role=args.role,
            sort_by=args.sort,
            limit=args.limit,
            api_base=args.api_base,
        )
    elif args.cmd == "hub":
        res = get_category_hub(args.slug, api_base=args.api_base)
    elif args.cmd == "categories":
        res = list_categories(dimension=args.dimension, query=args.query, limit=args.limit, api_base=args.api_base)
    elif args.cmd == "audit":
        res = audit_stack_governance(args.tools, api_base=args.api_base)
    else:
        parser.print_help()
        return 1

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
