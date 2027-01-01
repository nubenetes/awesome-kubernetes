"""Multi-source bounded-slot automated updater for Cloud Data Platforms & Open Lakehouse.

Governs ``lakehouse-data-platforms``, ``databricks``, and ``snowflake`` via
``data/lakehouse_platforms_stack.yaml``, reusing core discovery/scoring/editorial primitives
from ``src.agentic_stack_updater`` with zero duplicated logic.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import quote_plus

import httpx

from src.agentic_stack_renderer import format_stars_compact
from src.agentic_stack_updater import (
    USER_AGENT,
    _call_free_github_models,
    _extract_repo_meta_dict,
    _fetch_readme_snippet,
    _gh_headers,
    _parse_feed_entries,
    _parse_iso_dt,
    canonicalize_github_repo,
    extract_github_repos_from_text,
    passes_mvq_and_anti_astroturf,
    score_candidate,
)
from src.config import MADRID_TZ
from src.lakehouse_stack_renderer import (
    LAKEHOUSE_REGISTRY_PATH,
    load_lakehouse_stack_registry,
    render_v1_lakehouse_page_markdown,
    save_lakehouse_stack_registry,
    sync_lakehouse_registry_to_inventory,
)
from src.logger import log_event

LAKEHOUSE_FILTER_KEYWORDS = (
    "databricks",
    "snowflake",
    "iceberg",
    "delta lake",
    "delta-lake",
    "deltalake",
    "hudi",
    "polaris",
    "unity catalog",
    "unitycatalog",
    "clickhouse",
    "trino",
    "starrocks",
    "doris",
    "duckdb",
    "dbt",
    "sqlmesh",
    "dagster",
    "lakehouse",
    "bigquery",
    "redshift",
    "fabric",
    "onelake",
    "spark",
    "snowpark",
    "cortex",
    "mosaic ai",
    "airflow",
    "astronomer",
    "openlineage",
)

PAGE_PILLAR_ROUTING: Dict[str, List[Tuple[str, Tuple[str, ...]]]] = {
    "databricks": [
        ("governance", ("unity catalog", "unitycatalog", "lineage", "federation", "abac")),
        ("iac", ("terraform", "opentofu", "bicep", "pulumi", "bundle", "dab", "databricks-sdk", "databricks/cli", "ci/cd", "cicd")),
        ("ai", ("mosaic ai", "mlflow", "vector search", "genie", "mcp")),
        ("platform", ("databricks", "delta lake", "delta-io", "uniform", "photon", "lakeflow")),
    ],
    "snowflake": [
        ("spcs", ("spcs", "snowpark container", "container services", "compute pool")),
        ("iac", ("terraform", "opentofu", "pulumi", "snowflake-cli", "schemachange", "dbt", "liquibase", "gitops", "ci/cd", "cicd")),
        ("ai", ("cortex", "snowflake-labs/mcp", "semantic model", "mcp")),
        ("architecture", ("snowflake", "polaris", "iceberg", "snowpark", "virtual warehouse")),
    ],
    "lakehouse-data-platforms": [
        ("formats", ("iceberg", "delta", "hudi", "polaris", "unity catalog", "unitycatalog", "catalog", "nessie", "lakekeeper")),
        ("olap", ("clickhouse", "trino", "starrocks", "doris", "spark-operator", "spark operator", "pinot", "druid")),
        ("transform", ("duckdb", "dbt", "sqlmesh", "dagster", "airflow", "polars", "datafusion", "openlineage", "astronomer")),
        ("cloud", ("bigquery", "redshift", "fabric", "onelake", "s3 tables", "lakehouse")),
    ],
}


def classify_lakehouse_target(repo_meta: Dict[str, Any]) -> Tuple[str, str]:
    """Route a candidate repository to its best-fit (page_slug, pillar_id)."""
    haystack = " ".join(
        [
            str(repo_meta.get("full_name") or ""),
            str(repo_meta.get("description") or ""),
            " ".join(repo_meta.get("topics") or []),
        ]
    ).lower()

    full_name_lower = str(repo_meta.get("full_name") or "").lower()
    if any(k in full_name_lower for k in ("airflow", "dagster", "openlineage")) and not any(k in full_name_lower for k in ("databricks", "snowflake")):
        page_slug = "lakehouse-data-platforms"
    elif "databricks" in haystack and "snowflake" not in haystack:
        page_slug = "databricks"
    elif any(k in haystack for k in ("snowflake", "snowpark", "cortex analyst", "apache/polaris")):
        page_slug = "snowflake"
    else:
        page_slug = "lakehouse-data-platforms"

    for pid, kws in PAGE_PILLAR_ROUTING[page_slug]:
        if any(kw in haystack for kw in kws):
            return page_slug, pid
    return page_slug, PAGE_PILLAR_ROUTING[page_slug][-1][0]


async def refresh_existing_lakehouse_entries(
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
) -> Dict[str, Any]:
    """Refresh live GitHub stats (repos) and HTTP health (official docs), resolving transfers and stale demotions."""
    policy = registry.get("policy") or {}
    stale_days = int(policy.get("archive_after_stale_days", 180))
    headers = _gh_headers()

    refreshed_repos = 0
    refreshed_docs = 0
    stats_changed = False
    transfers: List[Tuple[str, str]] = []
    demotions: List[Dict[str, Any]] = []
    broken_docs: List[str] = []

    for page_slug, page in (registry.get("pages") or {}).items():
        for pillar in page.get("pillars") or []:
            kept: List[Dict[str, Any]] = []
            for entry in pillar.get("items") or []:
                if entry.get("kind") == "doc":
                    try:
                        resp = await client.head(entry["url"], headers={"User-Agent": USER_AGENT}, follow_redirects=True)
                        code = resp.status_code
                        if code in (403, 405, 404, 410, 501):
                            resp = await client.get(entry["url"], headers={"User-Agent": USER_AGENT}, follow_redirects=True)
                            code = resp.status_code
                        refreshed_docs += 1
                        old_code = entry.get("http_status")
                        entry["http_status"] = code
                        if old_code is not None and old_code != code:
                            stats_changed = True
                        if code in (404, 410):
                            broken_docs.append(f"{page_slug}: {entry['url']} (HTTP {code})")
                    except Exception as e:
                        log_event(f"[WARN] Doc probe error {entry['url']}: {str(e)[:80]}")
                    kept.append(entry)
                    continue

                slug = entry["full_name"]
                try:
                    resp = await client.get(f"https://api.github.com/repos/{slug}", headers=headers)
                    if resp.status_code in (404, 410):
                        if not entry.get("pinned"):
                            demoted = dict(entry)
                            demoted["former_pillar"] = pillar["heading"]
                            demoted["demotion_reason"] = f"HTTP {resp.status_code} upstream"
                            demoted["demoted_on"] = now.strftime("%Y-%m-%d")
                            page.setdefault("alumni", []).append(demoted)
                            demotions.append(demoted)
                            stats_changed = True
                            continue
                        kept.append(entry)
                        continue
                    if resp.status_code != 200:
                        log_event(f"[WARN] Lakehouse GitHub refresh {slug}: HTTP {resp.status_code}")
                        kept.append(entry)
                        continue

                    d = resp.json()
                    refreshed_repos += 1
                    new_full = d.get("full_name") or slug
                    if new_full.lower() != slug.lower():
                        transfers.append((slug, new_full))
                        entry["notes"] = f"transferred from {slug}"
                        entry["full_name"] = new_full
                        entry["url"] = d.get("html_url") or f"https://github.com/{new_full}"
                        stats_changed = True

                    old_stars = int(entry.get("stars") or 0)
                    new_stars = int(d.get("stargazers_count") or old_stars)
                    new_pushed = str(d.get("pushed_at") or "")[:10]
                    new_lang = d.get("language") or entry.get("language")
                    new_lic = (d.get("license") or {}).get("spdx_id") or entry.get("license")
                    new_arch = bool(d.get("archived"))

                    if (
                        new_stars != old_stars
                        or new_pushed != entry.get("pushed_at")
                        or new_lic != entry.get("license")
                        or new_arch != bool(entry.get("archived"))
                    ):
                        stats_changed = True

                    entry["prev_stars"] = old_stars
                    entry["stars"] = new_stars
                    entry["delta_30d"] = max(0, new_stars - old_stars)
                    if new_pushed:
                        entry["pushed_at"] = new_pushed
                    if new_lang:
                        entry["language"] = new_lang
                    if new_lic:
                        entry["license"] = new_lic
                    entry["archived"] = new_arch

                    pushed_dt = _parse_iso_dt(d.get("pushed_at") or "")
                    is_stale = bool(pushed_dt and (now - pushed_dt).days > stale_days)
                    entry["status"] = "archived" if new_arch else ("stale" if is_stale else "active")

                    if (new_arch or is_stale) and not entry.get("pinned"):
                        demoted = dict(entry)
                        demoted["former_pillar"] = pillar["heading"]
                        demoted["demotion_reason"] = f"Archived upstream ({new_pushed})" if new_arch else f"Stale >{stale_days}d (last push {new_pushed})"
                        demoted["demoted_on"] = now.strftime("%Y-%m-%d")
                        page.setdefault("alumni", []).append(demoted)
                        demotions.append(demoted)
                        stats_changed = True
                        continue
                except Exception as e:
                    log_event(f"[WARN] Lakehouse refresh error for {slug}: {str(e)[:100]}")
                kept.append(entry)
            pillar["items"] = kept

    return {
        "refreshed_repos": refreshed_repos,
        "refreshed_docs": refreshed_docs,
        "stats_changed": stats_changed,
        "transfers": transfers,
        "demotions": demotions,
        "broken_docs": broken_docs,
    }


def _build_lakehouse_exclusion_set(registry: Dict[str, Any], now: datetime) -> Set[str]:
    excluded: Set[str] = set()
    for page in (registry.get("pages") or {}).values():
        for p in page.get("pillars") or []:
            for e in p.get("items") or []:
                if e.get("kind") == "repo" and e.get("full_name"):
                    excluded.add(e["full_name"].lower())
        for a in page.get("alumni") or []:
            if a.get("full_name"):
                excluded.add(a["full_name"].lower())
    cooldown_days = int((registry.get("policy") or {}).get("rejection_cooldown_days", 90))
    for rej in registry.get("rejected_cooldown") or []:
        dt = _parse_iso_dt(rej.get("rejected_on", ""))
        if dt and (now - dt).days < cooldown_days:
            excluded.add(str(rej.get("full_name") or "").lower())
    return excluded


async def _fetch_github_lakehouse(sources: Dict[str, Any], client: httpx.AsyncClient, now: datetime, cand_map: Dict[str, Dict[str, Any]]) -> int:
    headers = _gh_headers()
    created_90d = (now - timedelta(days=90)).strftime("%Y-%m-%d")
    pushed_120d = (now - timedelta(days=120)).strftime("%Y-%m-%d")
    queries: List[Tuple[str, str]] = []
    for scope, qlist in (sources.get("github_queries") or {}).items():
        for q in qlist:
            queries.append((scope, f"{q} pushed:>{pushed_120d} archived:false"))
    for q in sources.get("github_breakout_queries") or []:
        queries.append(("breakout", f"{q.replace('{created_90d}', created_90d)} pushed:>{pushed_120d} archived:false"))

    count = 0
    for label, q in queries:
        try:
            url = f"https://api.github.com/search/repositories?q={quote_plus(q)}&sort=stars&order=desc&per_page=10"
            resp = await client.get(url, headers=headers)
            if resp.status_code != 200:
                log_event(f"[WARN] Lakehouse GitHub search ({label}): HTTP {resp.status_code}")
                continue
            for item in resp.json().get("items", []):
                slug = canonicalize_github_repo(item.get("html_url") or "")
                if not slug:
                    continue
                entry = cand_map[slug.lower()]
                entry["slug"] = slug
                entry["source_families"].add("github")
                entry["source_signals"].append(f"GitHub:{label} ({item.get('stargazers_count', 0)} stars)")
                entry["prefetched_meta"] = item
                count += 1
        except Exception as e:
            log_event(f"[WARN] Lakehouse GitHub search error ({label}): {str(e)[:100]}")
    return count


async def _fetch_hn_lakehouse(sources: Dict[str, Any], client: httpx.AsyncClient, now: datetime, cand_map: Dict[str, Dict[str, Any]]) -> int:
    cutoff_ts = int((now - timedelta(days=60)).timestamp())
    count = 0
    for q in sources.get("hacker_news_queries") or []:
        try:
            url = (
                f"https://hn.algolia.com/api/v1/search?query={quote_plus(q)}"
                f"&tags=story&numericFilters=points>49,created_at_i>{cutoff_ts}&hitsPerPage=12"
            )
            resp = await client.get(url, headers={"User-Agent": USER_AGENT})
            if resp.status_code != 200:
                log_event(f"[WARN] Lakehouse HN query '{q}': HTTP {resp.status_code}")
                continue
            for hit in resp.json().get("hits", []):
                text = f"{hit.get('url') or ''} {hit.get('story_text') or ''}"
                pts = hit.get("points") or 0
                for slug in extract_github_repos_from_text(text):
                    entry = cand_map[slug.lower()]
                    entry["slug"] = slug
                    entry["source_families"].add("hacker_news")
                    entry["source_signals"].append(f"HN ({pts} pts): {str(hit.get('title') or '')[:60]}")
                    count += 1
        except Exception as e:
            log_event(f"[WARN] Lakehouse HN error '{q}': {str(e)[:100]}")
    return count


async def _fetch_mcp_registry_lakehouse(sources: Dict[str, Any], client: httpx.AsyncClient, cand_map: Dict[str, Dict[str, Any]]) -> int:
    reg_url = sources.get("mcp_registry_url")
    if not reg_url:
        return 0
    count = 0
    try:
        resp = await client.get(reg_url, headers={"User-Agent": USER_AGENT})
        if resp.status_code != 200:
            log_event(f"[WARN] Lakehouse MCP Registry: HTTP {resp.status_code}")
            return 0
        for row in resp.json().get("servers", []):
            srv = row.get("server") or row
            blob = f"{srv.get('name') or ''} {srv.get('description') or ''}".lower()
            if not any(kw in blob for kw in LAKEHOUSE_FILTER_KEYWORDS):
                continue
            repo_url = (srv.get("repository") or {}).get("url") or ""
            slug = canonicalize_github_repo(repo_url)
            if not slug:
                continue
            entry = cand_map[slug.lower()]
            entry["slug"] = slug
            entry["source_families"].add("mcp_registry")
            entry["source_signals"].append(f"MCP Registry: {srv.get('name', slug)}")
            count += 1
    except Exception as e:
        log_event(f"[WARN] Lakehouse MCP Registry error: {str(e)[:100]}")
    return count


async def _fetch_ecosystem_lakehouse(sources: Dict[str, Any], client: httpx.AsyncClient, cand_map: Dict[str, Dict[str, Any]]) -> int:
    headers = _gh_headers()
    count = 0
    for eco_repo in sources.get("ecosystem_repos") or []:
        try:
            resp = await client.get(f"https://api.github.com/repos/{eco_repo}/readme", headers=headers)
            if resp.status_code != 200:
                log_event(f"[WARN] Lakehouse ecosystem README {eco_repo}: HTTP {resp.status_code}")
                continue
            raw_b64 = resp.json().get("content") or ""
            txt = base64.b64decode(raw_b64).decode("utf-8", errors="ignore")
            for slug in extract_github_repos_from_text(txt):
                if slug.lower() == eco_repo.lower():
                    continue
                if eco_repo == "modelcontextprotocol/servers" and not any(k in slug.lower() for k in ("sql", "postgres", "duck", "click", "trino", "data", "snow", "brick", "iceberg")):
                    continue
                entry = cand_map[slug.lower()]
                entry["slug"] = slug
                entry["source_families"].add("ecosystem")
                entry["source_signals"].append(f"Ecosystem:{eco_repo}")
                count += 1
        except Exception as e:
            log_event(f"[WARN] Lakehouse ecosystem error {eco_repo}: {str(e)[:100]}")
    return count


async def _fetch_rss_lakehouse(sources: Dict[str, Any], client: httpx.AsyncClient, now: datetime, cand_map: Dict[str, Dict[str, Any]]) -> int:
    cutoff = now - timedelta(days=45)
    count = 0
    for feed_url in sources.get("rss_feeds") or []:
        try:
            resp = await client.get(feed_url, headers={"User-Agent": USER_AGENT}, follow_redirects=True)
            if resp.status_code != 200:
                log_event(f"[WARN] Lakehouse RSS {feed_url}: HTTP {resp.status_code}")
                continue
            entries = await asyncio.to_thread(_parse_feed_entries, resp.content)
            for item in entries:
                pub_dt = item.get("pub_dt")
                if pub_dt and pub_dt < cutoff:
                    continue
                blob = f"{item.get('link') or ''} {item.get('title') or ''} {item.get('summary') or ''}"
                if "simonwillison.net" in feed_url and not any(k in blob.lower() for k in LAKEHOUSE_FILTER_KEYWORDS):
                    continue
                for slug in extract_github_repos_from_text(blob):
                    entry = cand_map[slug.lower()]
                    entry["slug"] = slug
                    entry["source_families"].add("rss")
                    entry["source_signals"].append(f"RSS: {str(item.get('title') or '')[:60]}")
                    count += 1
        except Exception as e:
            log_event(f"[WARN] Lakehouse RSS error {feed_url}: {str(e)[:100]}")
    return count


async def discover_lakehouse_candidates(
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
    max_enrich: int = 40,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    sources = registry.get("discovery_sources") or {}
    policy = registry.get("policy") or {}
    excluded = _build_lakehouse_exclusion_set(registry, now)
    cand_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"slug": "", "source_families": set(), "source_signals": []})

    gh_n, hn_n, mcp_n, eco_n, rss_n = await asyncio.gather(
        _fetch_github_lakehouse(sources, client, now, cand_map),
        _fetch_hn_lakehouse(sources, client, now, cand_map),
        _fetch_mcp_registry_lakehouse(sources, client, cand_map),
        _fetch_ecosystem_lakehouse(sources, client, cand_map),
        _fetch_rss_lakehouse(sources, client, now, cand_map),
    )
    source_counts = {"github": gh_n, "hacker_news": hn_n, "mcp_registry": mcp_n, "ecosystem": eco_n, "rss": rss_n}

    pool = [v for k, v in cand_map.items() if k not in excluded and v["slug"]]
    pool.sort(
        key=lambda v: (len(v["source_families"]), int((v.get("prefetched_meta") or {}).get("stargazers_count") or 0)),
        reverse=True,
    )

    headers = _gh_headers()
    sem = asyncio.Semaphore(8)

    async def _enrich_one(entry: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        slug = entry["slug"]
        async with sem:
            try:
                raw_meta = entry.get("prefetched_meta")
                if not raw_meta:
                    r = await client.get(f"https://api.github.com/repos/{slug}", headers=headers)
                    if r.status_code != 200:
                        return None
                    raw_meta = r.json()
                canonical_slug = raw_meta.get("full_name") or slug
                if canonical_slug.lower() in excluded:
                    return None
                c_resp = await client.get(f"https://api.github.com/repos/{canonical_slug}/contributors?per_page=10&anon=false", headers=headers)
                contrib_count = len(c_resp.json()) if c_resp.status_code == 200 and isinstance(c_resp.json(), list) else 0
                meta = _extract_repo_meta_dict(raw_meta, contributors_count=contrib_count)
                ok, _ = passes_mvq_and_anti_astroturf(meta, policy, now)
                if not ok:
                    return None
                hay = f"{meta['full_name']} {meta['description']} {' '.join(meta['topics'])}".lower()
                if not any(kw in hay for kw in LAKEHOUSE_FILTER_KEYWORDS):
                    return None
                sc = score_candidate(meta, entry["source_families"], policy, now)
                page_slug, pillar_id = classify_lakehouse_target(meta)
                return {
                    "meta": meta,
                    "page_slug": page_slug,
                    "pillar_id": pillar_id,
                    "score": sc,
                    "source_families": sorted(entry["source_families"]),
                    "source_signals": entry["source_signals"][:5],
                }
            except Exception as e:
                log_event(f"[WARN] Lakehouse enrich error {slug}: {str(e)[:80]}")
                return None

    enriched = [e for e in await asyncio.gather(*[_enrich_one(e) for e in pool[:max_enrich]]) if e is not None]
    deduped: Dict[str, Dict[str, Any]] = {}
    for q in enriched:
        k = q["meta"]["full_name"].lower()
        if k not in deduped or q["score"]["total"] > deduped[k]["score"]["total"]:
            deduped[k] = q
    shortlist = sorted(deduped.values(), key=lambda x: x["score"]["total"], reverse=True)
    return shortlist[:9], source_counts


async def editorial_review_lakehouse(
    shortlist: List[Dict[str, Any]],
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    skip_ai: bool = False,
) -> Tuple[List[Dict[str, Any]], str]:
    """€0.00 free-first AI overlap & editorial check across all 3 Lakehouse pillar pages."""
    if not shortlist or skip_ai:
        return [], "skipped"

    policy = registry.get("policy") or {}
    max_adds = int(policy.get("max_additions_per_run", 2))
    max_per_page = int(policy.get("max_additions_per_page_per_run", 1))

    roster_lines = []
    for page_slug, page in (registry.get("pages") or {}).items():
        for p in page.get("pillars") or []:
            names = ", ".join(e.get("full_name") or e["title"] for e in p.get("items") or [])
            roster_lines.append(f"- {page_slug}/{p['id']}: {names}")

    cand_blocks = []
    for c in shortlist:
        snippet = await _fetch_readme_snippet(c["meta"]["full_name"], client)
        cand_blocks.append(
            json.dumps(
                {
                    "full_name": c["meta"]["full_name"],
                    "page_hint": c["page_slug"],
                    "pillar_hint": c["pillar_id"],
                    "stars": c["meta"]["stargazers_count"],
                    "language": c["meta"]["language"],
                    "license": c["meta"]["license_spdx"],
                    "score": c["score"],
                    "sources": c["source_families"],
                    "description": c["meta"]["description"],
                    "readme_excerpt": snippet[:800],
                },
                ensure_ascii=False,
            )
        )

    prompt = (
        "You are the Nubenetes Editorial Committee for the Cloud Data Platforms & Open Lakehouse Pillar "
        "(pages: lakehouse-data-platforms, databricks, snowflake).\n"
        f"CURRENT ROSTER:\n" + "\n".join(roster_lines) + "\n\n"
        f"CANDIDATES:\n" + "\n".join(cand_blocks) + "\n\n"
        f"RULES:\n"
        f"- Select AT MOST {max_adds} repos total and AT MOST {max_per_page} per page.\n"
        "- Say decision='ADD' ONLY if genuinely distinct and high-impact for DevOps, SRE, Kubernetes, IaC, or AI Architects.\n"
        "- Return ONLY a JSON list of objects with keys: full_name, decision ('ADD'|'SKIP'), page_slug, pillar_id, title, best_fit (<=85 chars), summary (2-3 crisp English sentences), complexity ('Beginner'|'Intermediate'|'Advanced'), tags (list of uppercase bracket tags), rationale."
    )

    decisions = await _call_free_github_models(prompt)
    provider = "GitHub Models (€0.00)"
    if decisions is None and (os.getenv("GEMINI_API_KEY_1") or os.getenv("GEMINI_FREE_PR_KEY")):
        try:
            from src.gemini_utils import call_gemini_with_retry

            raw = await call_gemini_with_retry(
                prompt,
                response_format="json",
                prefer_flash=True,
                prefer_lite=True,
                use_grounding=False,
                allow_free_tier=True,
                role="Stack-Editorial-Lite",
            )
            if isinstance(raw, list):
                decisions = raw
            elif isinstance(raw, str):
                m = re.search(r"\[.*\]", raw, re.DOTALL)
                if m:
                    decisions = json.loads(m.group(0))
            provider = "Gemini Flash-Lite (Free-First / Cost-Optimal)"
        except Exception as e:
            log_event(f"[WARN] Lakehouse Gemini fallback failed: {str(e)[:120]}")

    if not decisions:
        return [], "unavailable (fail-closed)"

    by_slug = {c["meta"]["full_name"].lower(): c for c in shortlist}
    approved: List[Dict[str, Any]] = []
    page_adds: Dict[str, int] = defaultdict(int)
    for d in decisions:
        if str(d.get("decision") or "").upper() != "ADD":
            continue
        slug = str(d.get("full_name") or "").lower()
        pslug = str(d.get("page_slug") or "")
        pid = str(d.get("pillar_id") or "")
        if slug not in by_slug or pslug not in (registry.get("pages") or {}):
            continue
        valid_pids = {p["id"] for p in registry["pages"][pslug].get("pillars") or []}
        if pid not in valid_pids:
            pid = by_slug[slug]["pillar_id"]
        if len(approved) >= max_adds or page_adds[pslug] >= max_per_page:
            continue
        meta = by_slug[slug]["meta"]
        approved.append(
            {
                "kind": "repo",
                "full_name": meta["full_name"],
                "url": meta["url"],
                "title": str(d.get("title") or meta["full_name"].split("/")[-1]),
                "stars": meta["stargazers_count"],
                "prev_stars": meta["stargazers_count"],
                "delta_30d": 0,
                "pushed_at": meta["pushed_at"][:10],
                "language": meta["language"],
                "license": meta["license_spdx"],
                "archived": False,
                "pinned": False,
                "v2_stars": 4,
                "complexity": str(d.get("complexity") or "Intermediate"),
                "status": "active",
                "tags": list(d.get("tags") or ["[EMERGING]", "[LAKEHOUSE]"])[:4],
                "best_fit": str(d.get("best_fit") or meta["description"][:80]),
                "summary": str(d.get("summary") or meta["description"]),
                "page_slug": pslug,
                "pillar_id": pid,
                "last_score": by_slug[slug]["score"]["total"],
            }
        )
        page_adds[pslug] += 1
    return approved, provider


def _apply_lakehouse_additions(
    registry: Dict[str, Any],
    approved: List[Dict[str, Any]],
    now: datetime,
) -> List[Dict[str, Any]]:
    max_slot = int((registry.get("policy") or {}).get("max_active_per_pillar", 8))
    rotated: List[Dict[str, Any]] = []
    for add in approved:
        pslug = add.pop("page_slug")
        pid = add.pop("pillar_id")
        page = (registry.get("pages") or {}).get(pslug)
        if not page:
            continue
        pillar = next((p for p in page.get("pillars") or [] if p["id"] == pid), None)
        if not pillar:
            continue
        items = pillar.setdefault("items", [])
        if len(items) >= max_slot:
            unpinned = [e for e in items if not e.get("pinned") and e.get("kind") == "repo"]
            if not unpinned:
                continue
            victim = min(unpinned, key=lambda r: (0 if r.get("archived") else 1, int(r.get("stars") or 0)))
            items.remove(victim)
            vc = dict(victim)
            vc["former_pillar"] = pillar["heading"]
            vc["demotion_reason"] = f"Superseded by {add['full_name']}"
            vc["demoted_on"] = now.strftime("%Y-%m-%d")
            page.setdefault("alumni", []).append(vc)
            rotated.append(vc)
        items.append(add)
    return rotated


def _build_lakehouse_report(summary: Dict[str, Any], mode: str, dry_run: bool) -> str:
    lines = [
        f"### Cloud Data Platforms & Open Lakehouse Sync Report ({mode}{' · DRY RUN' if dry_run else ''})",
        "",
        f"- **Refreshed GitHub repos:** `{summary['refreshed_repos']}` | **Verified official docs:** `{summary['refreshed_docs']}`",
        f"- **Stats/metadata changed:** `{summary['stats_changed']}` | **Roster changed (review hold):** `{summary['roster_changed']}`",
        f"- **AI Editorial Provider:** `{summary['ai_provider']}`",
        f"- **Discovery source hits:** " + ", ".join(f"`{k}: {v}`" for k, v in summary["source_counts"].items()),
        "",
    ]
    if summary["broken_docs"]:
        lines.append("#### Broken Official Documentation Alerts")
        for b in summary["broken_docs"]:
            lines.append(f"- `{b}`")
        lines.append("")
    if summary["transfers"]:
        lines.append("#### Org Transfers Auto-Resolved")
        for o, n in summary["transfers"]:
            lines.append(f"- `{o}` → `{n}`")
        lines.append("")
    if summary["added"]:
        lines.append("#### Approved Additions")
        for a in summary["added"]:
            lines.append(f"- **`{a['full_name']}`** ({format_stars_compact(a['stars'])} ★, `{a['license']}`) — {a['best_fit']}")
        lines.append("")
    if summary["shortlist"]:
        lines.append("#### Multi-Source Shortlist (Scored)")
        lines.append("")
        lines.append("| Repo | Target Page / Pillar | Stars | Score | Consensus | Sources |")
        lines.append("| :--- | :--- | ---: | ---: | :---: | :--- |")
        for c in summary["shortlist"]:
            m = c["meta"]
            sc = c["score"]
            cons = f"+{int(sc['consensus_bonus'])}" if sc["consensus_bonus"] > 0 else "0"
            lines.append(
                f"| [{m['full_name']}]({m['url']}) | `{c['page_slug']}/{c['pillar_id']}` | `{format_stars_compact(m['stargazers_count'])}` | **{sc['total']}** | `{cons}` | {', '.join(c['source_families'])} |"
            )
        lines.append("")
    return "\n".join(lines).strip() + "\n"


async def run_lakehouse_updater(
    mode: str = "full_curation",
    dry_run: bool = False,
    skip_ai: bool = False,
    report_file: Optional[str] = None,
    summary_json: Optional[str] = None,
) -> Dict[str, Any]:
    now = datetime.now(MADRID_TZ)
    registry = load_lakehouse_stack_registry(LAKEHOUSE_REGISTRY_PATH)

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        refresh_res = await refresh_existing_lakehouse_entries(registry, client, now)
        demoted = list(refresh_res["demotions"])
        shortlist: List[Dict[str, Any]] = []
        source_counts: Dict[str, int] = {}
        approved: List[Dict[str, Any]] = []
        ai_provider = "skipped (stats_only)"

        if mode == "full_curation":
            shortlist, source_counts = await discover_lakehouse_candidates(registry, client, now)
            approved, ai_provider = await editorial_review_lakehouse(shortlist, registry, client, skip_ai=skip_ai)
            if approved:
                approved_copy = [dict(a) for a in approved]
                demoted.extend(_apply_lakehouse_additions(registry, [dict(a) for a in approved], now))
                approved = approved_copy

    roster_changed = bool(approved or demoted)
    stats_changed = bool(refresh_res["stats_changed"])
    has_changes = roster_changed or stats_changed

    if not dry_run and has_changes:
        registry["last_verified_date"] = now.strftime("%Y-%m-%d")
        save_lakehouse_stack_registry(registry, LAKEHOUSE_REGISTRY_PATH)
        for pslug in registry.get("pages") or {}:
            with open(f"docs/{pslug}.md", "w", encoding="utf-8") as f:
                f.write(render_v1_lakehouse_page_markdown(registry, pslug))
        sync_lakehouse_registry_to_inventory(registry)

    summary = {
        "has_changes": has_changes,
        "stats_changed": stats_changed,
        "roster_changed": roster_changed,
        "refreshed_repos": refresh_res["refreshed_repos"],
        "refreshed_docs": refresh_res["refreshed_docs"],
        "transfers": refresh_res["transfers"],
        "broken_docs": refresh_res["broken_docs"],
        "added": approved,
        "demoted": demoted,
        "shortlist": shortlist,
        "source_counts": source_counts,
        "ai_provider": ai_provider,
    }
    report_md = _build_lakehouse_report(summary, mode, dry_run)
    print(report_md)
    if report_file:
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_md)
    if summary_json:
        with open(summary_json, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "has_changes": has_changes,
                    "stats_changed": stats_changed,
                    "roster_changed": roster_changed,
                    "refreshed_repos": refresh_res["refreshed_repos"],
                    "refreshed_docs": refresh_res["refreshed_docs"],
                    "added_count": len(approved),
                    "demoted_count": len(demoted),
                    "broken_docs_count": len(refresh_res["broken_docs"]),
                    "shortlist_count": len(shortlist),
                    "source_counts": source_counts,
                    "ai_provider": ai_provider,
                },
                f,
                indent=2,
            )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-source bounded-slot updater for Lakehouse / Databricks / Snowflake.")
    parser.add_argument("--mode", choices=("stats_only", "full_curation"), default="full_curation")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-ai", action="store_true")
    parser.add_argument("--report-file", default=None)
    parser.add_argument("--summary-json", default=None)
    args = parser.parse_args()
    asyncio.run(
        run_lakehouse_updater(
            mode=args.mode,
            dry_run=args.dry_run,
            skip_ai=args.skip_ai,
            report_file=args.report_file,
            summary_json=args.summary_json,
        )
    )


if __name__ == "__main__":
    main()
