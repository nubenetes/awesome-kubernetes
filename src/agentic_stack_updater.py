"""Multi-source bounded-slot automated updater for the Open-Source Agentic AI Stack hub.

Four-stage monthly pipeline:
1. Refresh live GitHub metadata (stars, Δ30d, push date, license, org transfers, archive status).
2. Discover candidate repos across 5 live-verified internet source families:
   - GitHub REST Search (4 pillar queries + recent breakout velocity query)
   - Hacker News Algolia API (github.com stories with points >= 100)
   - Official MCP Registry (registry.modelcontextprotocol.io/v0/servers)
   - Official ecosystem repos (anthropics/skills, modelcontextprotocol/servers)
   - Practitioner RSS/Atom feeds (Latent Space, Lobste.rs, Simon Willison, HF, GitHub, Cloudflare, Foundry)
3. Anti-astroturfing MVQ filters, composite scoring, +15 cross-source consensus bonus,
   +10 hysteresis margin, and €0.00 free-first AI editorial overlap check.
4. Deterministic apply & render of YAML registry, V1 Markdown, inventory SQL+YAML, and Editorial Scorecard.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import quote_plus

import httpx

from src.agentic_stack_renderer import (
    REGISTRY_PATH,
    V1_PAGE_PATH,
    format_stars_compact,
    load_agentic_stack_registry,
    render_v1_agentic_stack_markdown,
    save_agentic_stack_registry,
    sync_registry_to_inventory,
)
from src.config import GH_TOKEN, MADRID_TZ
from src.logger import log_event

GH_REPO_RE = re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)")
IGNORED_OWNERS = {"topics", "features", "marketplace", "orgs", "sponsors", "settings", "explore", "events", "pricing", "about", "blog", "login", "signup", "site", "security", "collections", "trending"}
IGNORED_REPOS = {"issues", "pulls", "discussions", "actions", "releases", "wiki", "blob", "tree", "commit"}
BLOCKED_LIST_PATTERNS = re.compile(r"\b(awesome[- ]|curated[- ]list|roadmap|cheatsheet|interview[- ]questions|100[- ]days|free[- ]courses)\b", re.IGNORECASE)
PERMISSIVE_LICENSES = {"MIT", "APACHE-2.0", "BSD-2-CLAUSE", "BSD-3-CLAUSE", "ISC", "MPL-2.0", "UNLICENSE", "0BSD"}
STRONG_COPYLEFT_LICENSES = {"AGPL-3.0", "GPL-3.0", "GPL-2.0", "LGPL-3.0", "SSPL-1.0", "BSL-1.1", "ELV2"}

PILLAR_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "harnesses": ("harness", "coding agent", "coding-agent", "agent runtime", "agent loop", "autonomous agent", "cli agent", "claude code", "codex app", "nanoclaw", "openclaw", "containerized agent", "acp"),
    "skills": ("skill.md", "agent skill", "agent-skills", "claude-skills", "codex-skills", "code review", "code-review", "diagram", "book-to-skill", "prompt skill", "design engineering"),
    "memory": ("memory", "knowledge graph", "knowledge-graph", "codegraph", "codebase-memory", "code intelligence", "code-intelligence", "tree-sitter", "ast graph", "context database", "episodic memory"),
    "tools": ("mcp", "model-context-protocol", "context compression", "token compression", "ai gateway", "ai-gateway", "router", "proxy", "web search", "browser agent", "osint", "video editor"),
}

DEVOPS_KEYWORDS = ("kubernetes", "k8s", "docker", "container", "devops", "sre", "platform", "terraform", "helm", "gitops", "ci/cd", "cicd", "observability", "opentelemetry", "finops", "security", "mcp", "cli", "proxy", "gateway", "rust", "golang", "log", "review")
PORTABILITY_KEYWORDS = ("claude code", "claude-code", "codex", "cursor", "gemini cli", "gemini-cli", "copilot", "opencode", "antigravity", "aider", "kiro", "mcp", "skill.md", "agents.md", "openai-compatible")

USER_AGENT = "nubenetes-agentic-stack-updater/1.0"


def canonicalize_github_repo(raw_url_or_slug: str) -> Optional[str]:
    """Normalize a GitHub URL or 'owner/repo' string to canonical 'owner/repo' (or None)."""
    if not raw_url_or_slug:
        return None
    txt = str(raw_url_or_slug).strip()
    m = GH_REPO_RE.search(txt)
    if m:
        owner, repo = m.group(1), m.group(2)
    elif re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", txt):
        owner, repo = txt.split("/", 1)
    else:
        return None
    repo = repo.rstrip(".,;:!?)>\"'").removesuffix(".git")
    if not owner or not repo:
        return None
    if owner.lower() in IGNORED_OWNERS or repo.lower() in IGNORED_REPOS:
        return None
    if owner.startswith(".") or repo.startswith("."):
        return None
    return f"{owner}/{repo}"


def extract_github_repos_from_text(text: str) -> Set[str]:
    """Extract all valid canonical 'owner/repo' slugs referenced in free text or HTML."""
    found: Set[str] = set()
    if not text:
        return found
    for m in GH_REPO_RE.finditer(text):
        slug = canonicalize_github_repo(m.group(0))
        if slug:
            found.add(slug)
    return found


def classify_pillar(repo_meta: Dict[str, Any]) -> str:
    """Assign the best-fit pillar ID using scored keyword matching over description, topics, and name."""
    haystack = " ".join(
        [
            str(repo_meta.get("full_name") or ""),
            str(repo_meta.get("description") or ""),
            " ".join(repo_meta.get("topics") or []),
        ]
    ).lower()
    scores: Dict[str, int] = {}
    for pid, kws in PILLAR_KEYWORDS.items():
        scores[pid] = sum(2 if kw in (repo_meta.get("description") or "").lower() else 1 for kw in kws if kw in haystack)
    best_pid = max(scores, key=lambda k: (scores[k], k == "tools"))
    return best_pid if scores[best_pid] > 0 else "tools"


def _parse_iso_dt(raw: str) -> Optional[datetime]:
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=MADRID_TZ)
        return dt.astimezone(MADRID_TZ)
    except ValueError:
        return None


def passes_mvq_and_anti_astroturf(
    repo_meta: Dict[str, Any],
    policy: Dict[str, Any],
    now: datetime,
) -> Tuple[bool, List[str]]:
    """Deterministic MVQ and anti-astroturfing filter rejecting hype wrappers, forks, and stale repos."""
    reasons: List[str] = []
    full_name = str(repo_meta.get("full_name") or "")
    desc = str(repo_meta.get("description") or "")

    if repo_meta.get("fork"):
        reasons.append("is_fork")
    if repo_meta.get("archived"):
        reasons.append("is_archived")
    if BLOCKED_LIST_PATTERNS.search(f"{full_name} {desc}"):
        reasons.append("awesome_or_list_repo")

    size_kb = int(repo_meta.get("size") or 0)
    if size_kb < int(policy.get("min_size_kb", 50)):
        reasons.append(f"size_too_small ({size_kb}KB)")

    contributors = int(repo_meta.get("contributors_count") or 0)
    if contributors < int(policy.get("min_contributors", 3)):
        reasons.append(f"too_few_contributors ({contributors})")

    lic = str(repo_meta.get("license_spdx") or "").upper()
    if not lic or lic in ("NONE", "NOASSERTION"):
        reasons.append("missing_license")
    elif lic not in PERMISSIVE_LICENSES and lic not in STRONG_COPYLEFT_LICENSES:
        reasons.append(f"unapproved_license ({lic})")

    pushed_dt = _parse_iso_dt(repo_meta.get("pushed_at", ""))
    max_stale = int(policy.get("max_days_since_push_active", 120))
    if not pushed_dt or (now - pushed_dt).days > max_stale:
        age = (now - pushed_dt).days if pushed_dt else 9999
        reasons.append(f"stale_push ({age}d)")

    stars = int(repo_meta.get("stargazers_count") or 0)
    created_dt = _parse_iso_dt(repo_meta.get("created_at", ""))
    age_days = max(1, (now - created_dt).days) if created_dt else 365
    velocity = stars / max(1.0, age_days / 30.0)

    min_est = int(policy.get("min_stars_established", 5000))
    min_brk = int(policy.get("min_stars_breakout", 1500))
    max_brk_age = int(policy.get("breakout_max_age_days", 180))
    min_vel = float(policy.get("min_breakout_monthly_velocity", 500))

    established_ok = stars >= min_est
    breakout_ok = stars >= min_brk and age_days <= max_brk_age and velocity >= min_vel
    if not (established_ok or breakout_ok):
        reasons.append(f"below_star_velocity_threshold (stars={stars}, age={age_days}d, vel={velocity:.0f}/mo)")

    return len(reasons) == 0, reasons


def score_candidate(
    repo_meta: Dict[str, Any],
    source_families: Set[str],
    policy: Dict[str, Any],
    now: datetime,
) -> Dict[str, Any]:
    """Compute transparent 0-100 Composite Quality Score with optional +15 cross-source consensus bonus."""
    stars = int(repo_meta.get("stargazers_count") or 0)
    created_dt = _parse_iso_dt(repo_meta.get("created_at", ""))
    age_months = max(1.0, (now - created_dt).days / 30.0) if created_dt else 12.0
    velocity = stars / age_months

    # 1. Momentum (30 pts)
    mom = min(30.0, (min(velocity, 10000.0) / 10000.0) * 18.0 + (min(stars, 100000) / 100000.0) * 12.0)

    # 2. Engineering substance (25 pts)
    contrib = int(repo_meta.get("contributors_count") or 1)
    size_kb = int(repo_meta.get("size") or 0)
    pushed_dt = _parse_iso_dt(repo_meta.get("pushed_at", ""))
    days_since_push = (now - pushed_dt).days if pushed_dt else 180
    freshness_pts = 10.0 if days_since_push <= 14 else (7.0 if days_since_push <= 45 else 3.0)
    substance = min(25.0, min(contrib, 10) * 1.0 + (5.0 if size_kb >= 500 else 2.5) + freshness_pts)

    haystack = " ".join(
        [
            str(repo_meta.get("full_name") or ""),
            str(repo_meta.get("description") or ""),
            " ".join(repo_meta.get("topics") or []),
        ]
    ).lower()

    # 3. DevOps / Cloud / Platform fit (20 pts)
    devops_hits = sum(1 for kw in DEVOPS_KEYWORDS if kw in haystack)
    devops_fit = min(20.0, devops_hits * 4.0)

    # 4. Multi-agent portability (15 pts)
    port_hits = sum(1 for kw in PORTABILITY_KEYWORDS if kw in haystack)
    portability = min(15.0, port_hits * 3.75)

    # 5. License & hygiene (10 pts)
    lic = str(repo_meta.get("license_spdx") or "").upper()
    if lic in PERMISSIVE_LICENSES:
        lic_pts = 10.0
    elif lic in STRONG_COPYLEFT_LICENSES:
        lic_pts = 5.0
    else:
        lic_pts = 0.0

    consensus_bonus = float(policy.get("cross_source_consensus_bonus", 15.0)) if len(source_families) >= 2 else 0.0
    total = min(100.0, round(mom + substance + devops_fit + portability + lic_pts + consensus_bonus, 1))
    return {
        "total": total,
        "momentum": round(mom, 1),
        "substance": round(substance, 1),
        "devops_fit": round(devops_fit, 1),
        "portability": round(portability, 1),
        "license_pts": round(lic_pts, 1),
        "consensus_bonus": round(consensus_bonus, 1),
        "velocity_per_month": round(velocity, 1),
    }


def _gh_headers() -> Dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT}
    token = GH_TOKEN or os.getenv("GITHUB_TOKEN") or ""
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _extract_repo_meta_dict(d: Dict[str, Any], contributors_count: int = 0) -> Dict[str, Any]:
    return {
        "full_name": d.get("full_name") or "",
        "url": d.get("html_url") or "",
        "description": d.get("description") or "",
        "stargazers_count": int(d.get("stargazers_count") or 0),
        "forks_count": int(d.get("forks_count") or 0),
        "fork": bool(d.get("fork")),
        "archived": bool(d.get("archived")),
        "language": d.get("language") or "Unknown",
        "license_spdx": (d.get("license") or {}).get("spdx_id") or "",
        "pushed_at": str(d.get("pushed_at") or ""),
        "created_at": str(d.get("created_at") or ""),
        "size": int(d.get("size") or 0),
        "topics": list(d.get("topics") or []),
        "contributors_count": contributors_count,
    }


async def refresh_existing_repos(
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
) -> Dict[str, Any]:
    """Refresh live GitHub stats, resolve org transfers, and detect archived/stale demotions."""
    policy = registry.get("policy", {})
    stale_days = int(policy.get("archive_after_stale_days", 180))
    headers = _gh_headers()

    refreshed_count = 0
    stats_changed = False
    transfers: List[Tuple[str, str]] = []
    demotions: List[Dict[str, Any]] = []

    for pillar in registry.get("pillars", []):
        kept: List[Dict[str, Any]] = []
        for repo in pillar.get("repos", []):
            slug = repo["full_name"]
            try:
                resp = await client.get(f"https://api.github.com/repos/{slug}", headers=headers)
                if resp.status_code in (404, 410):
                    if not repo.get("pinned"):
                        demoted = dict(repo)
                        demoted["former_pillar"] = pillar["heading"]
                        demoted["demotion_reason"] = f"HTTP {resp.status_code} upstream"
                        demoted["demoted_on"] = now.strftime("%Y-%m-%d")
                        demotions.append(demoted)
                        stats_changed = True
                        continue
                    kept.append(repo)
                    continue
                if resp.status_code != 200:
                    log_event(f"[WARN] GitHub refresh {slug}: HTTP {resp.status_code}")
                    kept.append(repo)
                    continue

                d = resp.json()
                refreshed_count += 1
                new_full = d.get("full_name") or slug
                if new_full.lower() != slug.lower():
                    transfers.append((slug, new_full))
                    repo["notes"] = f"transferred from {slug}"
                    repo["full_name"] = new_full
                    repo["url"] = d.get("html_url") or f"https://github.com/{new_full}"
                    stats_changed = True

                old_stars = int(repo.get("stars") or 0)
                new_stars = int(d.get("stargazers_count") or old_stars)
                new_pushed = str(d.get("pushed_at") or "")[:10]
                new_lang = d.get("language") or repo.get("language")
                new_lic = (d.get("license") or {}).get("spdx_id") or repo.get("license")
                new_arch = bool(d.get("archived"))

                if new_stars != old_stars or new_pushed != repo.get("pushed_at") or new_lic != repo.get("license") or new_arch != bool(repo.get("archived")):
                    stats_changed = True
                repo["prev_stars"] = old_stars
                repo["stars"] = new_stars
                repo["delta_30d"] = max(0, new_stars - old_stars)
                if new_pushed:
                    repo["pushed_at"] = new_pushed
                if new_lang:
                    repo["language"] = new_lang
                if new_lic:
                    repo["license"] = new_lic
                repo["archived"] = new_arch

                pushed_dt = _parse_iso_dt(d.get("pushed_at") or "")
                is_stale = bool(pushed_dt and (now - pushed_dt).days > stale_days)
                if new_arch:
                    repo["status"] = "archived"
                elif is_stale:
                    repo["status"] = "stale"
                else:
                    repo["status"] = "active"

                # Demote newly archived/stale unpinned repos only if already not explicitly retained
                if (new_arch or is_stale) and not repo.get("pinned") and repo.get("demote_on_archive", True):
                    if repo.get("status") != "archived" or "archived" not in str(repo.get("title") or "").lower():
                        demoted = dict(repo)
                        demoted["former_pillar"] = pillar["heading"]
                        demoted["demotion_reason"] = f"Archived upstream ({new_pushed})" if new_arch else f"Stale >{stale_days}d (last push {new_pushed})"
                        demoted["demoted_on"] = now.strftime("%Y-%m-%d")
                        demotions.append(demoted)
                        continue
            except Exception as e:
                log_event(f"[WARN] GitHub refresh error for {slug}: {str(e)[:100]}")
            kept.append(repo)
        pillar["repos"] = kept

    return {
        "refreshed_count": refreshed_count,
        "stats_changed": stats_changed,
        "transfers": transfers,
        "demotions": demotions,
    }


async def _fetch_github_candidates(
    sources: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
    cand_map: Dict[str, Dict[str, Any]],
) -> int:
    headers = _gh_headers()
    created_90d = (now - timedelta(days=90)).strftime("%Y-%m-%d")
    pushed_90d = (now - timedelta(days=90)).strftime("%Y-%m-%d")
    queries: List[Tuple[str, str]] = []
    for pid, qlist in (sources.get("github_pillar_queries") or {}).items():
        for q in qlist:
            queries.append((pid, f"{q} pushed:>{pushed_90d} archived:false"))
    for q in sources.get("github_breakout_queries") or []:
        queries.append(("breakout", f"{q.replace('{created_90d}', created_90d)} pushed:>{pushed_90d} archived:false"))

    count = 0
    for label, q in queries:
        try:
            url = f"https://api.github.com/search/repositories?q={quote_plus(q)}&sort=stars&order=desc&per_page=10"
            resp = await client.get(url, headers=headers)
            if resp.status_code != 200:
                log_event(f"[WARN] GitHub search ({label}): HTTP {resp.status_code}")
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
                if label in PILLAR_KEYWORDS:
                    entry["hint_pillar"] = label
                count += 1
        except Exception as e:
            log_event(f"[WARN] GitHub search error ({label}): {str(e)[:100]}")
    return count


async def _fetch_hn_candidates(
    sources: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
    cand_map: Dict[str, Dict[str, Any]],
) -> int:
    cutoff_ts = int((now - timedelta(days=60)).timestamp())
    count = 0
    for q in sources.get("hacker_news_queries") or []:
        try:
            url = (
                f"https://hn.algolia.com/api/v1/search?query={quote_plus(q)}"
                f"&tags=story&numericFilters=points>49,created_at_i>{cutoff_ts}&hitsPerPage=15"
            )
            resp = await client.get(url, headers={"User-Agent": USER_AGENT})
            if resp.status_code != 200:
                log_event(f"[WARN] HN Algolia query '{q}': HTTP {resp.status_code}")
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
            log_event(f"[WARN] HN Algolia error '{q}': {str(e)[:100]}")
    return count


async def _fetch_mcp_registry_candidates(
    sources: Dict[str, Any],
    client: httpx.AsyncClient,
    cand_map: Dict[str, Dict[str, Any]],
) -> int:
    reg_url = sources.get("mcp_registry_url")
    if not reg_url:
        return 0
    count = 0
    try:
        resp = await client.get(reg_url, headers={"User-Agent": USER_AGENT})
        if resp.status_code != 200:
            log_event(f"[WARN] MCP Registry: HTTP {resp.status_code}")
            return 0
        for row in resp.json().get("servers", []):
            srv = row.get("server") or row
            repo_url = (srv.get("repository") or {}).get("url") or ""
            slug = canonicalize_github_repo(repo_url)
            if not slug:
                continue
            entry = cand_map[slug.lower()]
            entry["slug"] = slug
            entry["source_families"].add("mcp_registry")
            entry["source_signals"].append(f"MCP Registry: {srv.get('name', slug)}")
            entry["hint_pillar"] = entry.get("hint_pillar") or "tools"
            count += 1
    except Exception as e:
        log_event(f"[WARN] MCP Registry error: {str(e)[:100]}")
    return count


async def _fetch_ecosystem_repo_candidates(
    sources: Dict[str, Any],
    client: httpx.AsyncClient,
    cand_map: Dict[str, Dict[str, Any]],
) -> int:
    headers = _gh_headers()
    count = 0
    for eco_repo in sources.get("ecosystem_repos") or []:
        try:
            resp = await client.get(f"https://api.github.com/repos/{eco_repo}/readme", headers=headers)
            if resp.status_code != 200:
                log_event(f"[WARN] Ecosystem README {eco_repo}: HTTP {resp.status_code}")
                continue
            raw_b64 = resp.json().get("content") or ""
            txt = base64.b64decode(raw_b64).decode("utf-8", errors="ignore")
            for slug in extract_github_repos_from_text(txt):
                if slug.lower() == eco_repo.lower():
                    continue
                entry = cand_map[slug.lower()]
                entry["slug"] = slug
                entry["source_families"].add("ecosystem")
                entry["source_signals"].append(f"Ecosystem:{eco_repo}")
                count += 1
        except Exception as e:
            log_event(f"[WARN] Ecosystem fetch error {eco_repo}: {str(e)[:100]}")
    return count


def _parse_feed_entries(content: bytes) -> List[Dict[str, Any]]:
    """Parse RSS/Atom entries via feedparser when installed, falling back to stdlib XML."""
    try:
        import feedparser  # type: ignore

        parsed = feedparser.parse(content)
        out: List[Dict[str, Any]] = []
        for item in parsed.entries[:25]:
            pub_tuple = item.get("published_parsed") or item.get("updated_parsed")
            pub_dt = datetime(*pub_tuple[:6], tzinfo=MADRID_TZ) if pub_tuple else None
            out.append(
                {
                    "title": str(item.get("title") or ""),
                    "link": str(item.get("link") or ""),
                    "summary": str(item.get("summary") or ""),
                    "pub_dt": pub_dt,
                }
            )
        return out
    except ImportError:
        pass

    out = []
    try:
        root = ET.fromstring(content)
    except ET.ParseError:
        return out
    # RSS 2.0 <item>
    for item in root.findall(".//item")[:25]:
        pub_raw = (item.findtext("pubDate") or "").strip()
        pub_dt = None
        if pub_raw:
            try:
                pub_dt = parsedate_to_datetime(pub_raw).astimezone(MADRID_TZ)
            except Exception:
                pub_dt = None
        out.append(
            {
                "title": (item.findtext("title") or "").strip(),
                "link": (item.findtext("link") or "").strip(),
                "summary": (item.findtext("description") or "").strip(),
                "pub_dt": pub_dt,
            }
        )
    if out:
        return out
    # Atom <entry>
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//a:entry", ns)[:25]:
        link_el = entry.find("a:link", ns)
        link_href = link_el.get("href", "") if link_el is not None else ""
        pub_raw = (entry.findtext("a:published", default="", namespaces=ns) or entry.findtext("a:updated", default="", namespaces=ns)).strip()
        pub_dt = _parse_iso_dt(pub_raw) if pub_raw else None
        out.append(
            {
                "title": (entry.findtext("a:title", default="", namespaces=ns) or "").strip(),
                "link": link_href,
                "summary": (entry.findtext("a:summary", default="", namespaces=ns) or entry.findtext("a:content", default="", namespaces=ns) or "").strip(),
                "pub_dt": pub_dt,
            }
        )
    return out


async def _fetch_rss_candidates(
    sources: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
    cand_map: Dict[str, Dict[str, Any]],
) -> int:
    cutoff = now - timedelta(days=35)
    count = 0
    for feed_url in sources.get("rss_feeds") or []:
        try:
            resp = await client.get(feed_url, headers={"User-Agent": USER_AGENT}, follow_redirects=True)
            if resp.status_code != 200:
                log_event(f"[WARN] RSS feed {feed_url}: HTTP {resp.status_code}")
                continue
            entries = await asyncio.to_thread(_parse_feed_entries, resp.content)
            for item in entries:
                pub_dt = item.get("pub_dt")
                if pub_dt and pub_dt < cutoff:
                    continue
                blob = f"{item.get('link') or ''} {item.get('title') or ''} {item.get('summary') or ''}"
                for slug in extract_github_repos_from_text(blob):
                    entry = cand_map[slug.lower()]
                    entry["slug"] = slug
                    entry["source_families"].add("rss")
                    entry["source_signals"].append(f"RSS: {str(item.get('title') or '')[:60]}")
                    count += 1
        except Exception as e:
            log_event(f"[WARN] RSS error {feed_url}: {str(e)[:100]}")
    return count


def _build_exclusion_set(registry: Dict[str, Any], now: datetime) -> Set[str]:
    excluded: Set[str] = set()
    for p in registry.get("pillars", []):
        for r in p.get("repos", []):
            excluded.add(r["full_name"].lower())
    for a in registry.get("alumni", []) or []:
        excluded.add(a["full_name"].lower())
    cooldown_days = int((registry.get("policy") or {}).get("rejection_cooldown_days", 90))
    for rej in registry.get("rejected_cooldown", []) or []:
        dt = _parse_iso_dt(rej.get("rejected_on", ""))
        if dt and (now - dt).days < cooldown_days:
            excluded.add(str(rej.get("full_name") or "").lower())
    return excluded


async def discover_candidates_multi_source(
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    now: datetime,
    max_enrich: int = 40,
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Run all 5 discovery families, apply MVQ + anti-astroturf + consensus + hysteresis, return shortlist."""
    sources = registry.get("discovery_sources") or {}
    policy = registry.get("policy") or {}
    excluded = _build_exclusion_set(registry, now)
    cand_map: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"slug": "", "source_families": set(), "source_signals": []})

    gh_n, hn_n, mcp_n, eco_n, rss_n = await asyncio.gather(
        _fetch_github_candidates(sources, client, now, cand_map),
        _fetch_hn_candidates(sources, client, now, cand_map),
        _fetch_mcp_registry_candidates(sources, client, cand_map),
        _fetch_ecosystem_repo_candidates(sources, client, cand_map),
        _fetch_rss_candidates(sources, client, now, cand_map),
    )
    source_counts = {"github": gh_n, "hacker_news": hn_n, "mcp_registry": mcp_n, "ecosystem": eco_n, "rss": rss_n}

    # Prioritize candidates appearing in multiple sources or with prefetched high stars
    pool = [v for k, v in cand_map.items() if k not in excluded and v["slug"]]
    pool.sort(
        key=lambda v: (
            len(v["source_families"]),
            int((v.get("prefetched_meta") or {}).get("stargazers_count") or 0),
        ),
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
                ok, fail_reasons = passes_mvq_and_anti_astroturf(meta, policy, now)
                if not ok:
                    return None
                sc = score_candidate(meta, entry["source_families"], policy, now)
                pillar_id = classify_pillar(meta)
                return {
                    "meta": meta,
                    "pillar_id": pillar_id,
                    "score": sc,
                    "source_families": sorted(entry["source_families"]),
                    "source_signals": entry["source_signals"][:5],
                }
            except Exception as e:
                log_event(f"[WARN] Candidate enrich error {slug}: {str(e)[:80]}")
                return None

    enriched_raw = await asyncio.gather(*[_enrich_one(e) for e in pool[:max_enrich]])
    qualified = [e for e in enriched_raw if e is not None]

    # Deduplicate after org-transfer canonicalization
    deduped: Dict[str, Dict[str, Any]] = {}
    for q in qualified:
        k = q["meta"]["full_name"].lower()
        if k not in deduped or q["score"]["total"] > deduped[k]["score"]["total"]:
            deduped[k] = q
    qualified = list(deduped.values())

    # Apply hysteresis when a pillar is at max_active_per_pillar
    max_slot = int(policy.get("max_active_per_pillar", 8))
    hysteresis = float(policy.get("hysteresis_margin", 10.0))
    pillar_floor: Dict[str, float] = {}
    for p in registry.get("pillars", []):
        repos = p.get("repos", [])
        active_repos = [r for r in repos if not r.get("archived")]
        if len(active_repos) >= max_slot:
            unpinned = [r for r in active_repos if not r.get("pinned")]
            if unpinned:
                lowest = min(unpinned, key=lambda r: int(r.get("stars") or 0))
                pillar_floor[p["id"]] = float(lowest.get("last_score", 60.0))
            else:
                pillar_floor[p["id"]] = 101.0  # Fully pinned pillar cannot be displaced automatically

    by_pillar: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for q in qualified:
        floor = pillar_floor.get(q["pillar_id"])
        if floor is not None and q["score"]["total"] < floor + hysteresis:
            continue
        by_pillar[q["pillar_id"]].append(q)

    shortlist: List[Dict[str, Any]] = []
    for pid, items in by_pillar.items():
        items.sort(key=lambda x: x["score"]["total"], reverse=True)
        shortlist.extend(items[:3])
    shortlist.sort(key=lambda x: x["score"]["total"], reverse=True)
    return shortlist[:8], source_counts


async def _fetch_readme_snippet(slug: str, client: httpx.AsyncClient) -> str:
    try:
        resp = await client.get(f"https://api.github.com/repos/{slug}/readme", headers=_gh_headers())
        if resp.status_code == 200:
            txt = base64.b64decode(resp.json().get("content") or "").decode("utf-8", errors="ignore")
            return txt[:1200]
    except Exception as e:
        log_event(f"[WARN] README fetch {slug}: {str(e)[:80]}")
    return ""


async def _call_free_github_models(prompt: str) -> Optional[List[Dict[str, Any]]]:
    if os.getenv("DISABLE_GITHUB_MODELS", "true").lower() == "true":
        return None
    token = os.getenv("GITHUB_MODELS_TOKEN") or GH_TOKEN or ""
    if not token:
        return None
    for model in ("openai/gpt-4.1-mini", "openai/gpt-4o-mini"):
        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                resp = await client.post(
                    "https://models.github.ai/inference/chat/completions",
                    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0.1,
                    },
                )
            if resp.status_code == 200:
                try:
                    raw = resp.json()["choices"][0]["message"]["content"]
                except (ValueError, KeyError, IndexError, TypeError):
                    log_event(f"[WARN] GitHub Models ({model}) returned non-JSON or retired stub HTTP 200.")
                    return None
                m = re.search(r"\[.*\]", raw, re.DOTALL)
                if m:
                    return json.loads(m.group(0))
        except Exception as e:
            log_event(f"[WARN] GitHub Models ({model}) failed: {str(e)[:100]}")
    return None


async def editorial_review_candidates(
    shortlist: List[Dict[str, Any]],
    registry: Dict[str, Any],
    client: httpx.AsyncClient,
    skip_ai: bool = False,
) -> Tuple[List[Dict[str, Any]], str]:
    """Run €0.00 free-first AI overlap & editorial check. Fail-closed on outage."""
    if not shortlist or skip_ai:
        return [], "skipped"

    policy = registry.get("policy") or {}
    max_adds = int(policy.get("max_additions_per_run", 2))
    max_per_pillar = int(policy.get("max_additions_per_pillar_per_run", 1))

    roster_lines = []
    for p in registry.get("pillars", []):
        names = ", ".join(f"{r['full_name']} ({r.get('best_fit', '')[:60]})" for r in p.get("repos", []))
        roster_lines.append(f"- {p['id']}: {names}")

    cand_blocks = []
    for c in shortlist:
        snippet = await _fetch_readme_snippet(c["meta"]["full_name"], client)
        cand_blocks.append(
            json.dumps(
                {
                    "full_name": c["meta"]["full_name"],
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
        "You are the Nubenetes Editorial Committee for the bounded 'Open-Source Agentic AI Stack' hub.\n"
        f"CURRENT ROSTER:\n" + "\n".join(roster_lines) + "\n\n"
        f"CANDIDATES:\n" + "\n".join(cand_blocks) + "\n\n"
        f"RULES:\n"
        f"- Select AT MOST {max_adds} repos total and AT MOST {max_per_pillar} per pillar.\n"
        "- Say decision='ADD' ONLY if the repo adds a genuinely distinct capability or clearly beats an incumbent for DevOps/Cloud/Platform Engineers.\n"
        "- Reject duplicates, hype wrappers, or off-topic repos with decision='SKIP'.\n"
        "- Return ONLY a JSON list of objects with keys: full_name, decision ('ADD'|'SKIP'), pillar ('harnesses'|'skills'|'memory'|'tools'), title, best_fit (<=85 chars), summary (2-3 crisp O'Reilly-style sentences mentioning language, license, DevOps value), complexity ('Beginner'|'Intermediate'|'Advanced'), tags (list of uppercase bracket tags), rationale."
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
            log_event(f"[WARN] Gemini fallback editorial review failed: {str(e)[:120]}")

    if not decisions:
        return [], "unavailable (fail-closed)"

    by_slug = {c["meta"]["full_name"].lower(): c for c in shortlist}
    approved: List[Dict[str, Any]] = []
    pillar_adds: Dict[str, int] = defaultdict(int)
    for d in decisions:
        if str(d.get("decision") or "").upper() != "ADD":
            continue
        slug = str(d.get("full_name") or "").lower()
        pid = str(d.get("pillar") or "").lower()
        if slug not in by_slug or pid not in PILLAR_KEYWORDS:
            continue
        if len(approved) >= max_adds or pillar_adds[pid] >= max_per_pillar:
            continue
        cand = by_slug[slug]
        meta = cand["meta"]
        approved.append(
            {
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
                "tags": list(d.get("tags") or ["[EMERGING]", "[AI-AGENTS]"])[:4],
                "best_fit": str(d.get("best_fit") or meta["description"][:80]),
                "summary": str(d.get("summary") or meta["description"]),
                "notes": "AGPL-3.0" if "AGPL" in meta["license_spdx"].upper() else "",
                "last_score": cand["score"]["total"],
                "pillar_id": pid,
                "rationale": str(d.get("rationale") or ""),
                "source_families": cand["source_families"],
            }
        )
        pillar_adds[pid] += 1
    return approved, provider


def _apply_additions_with_slot_cap(
    registry: Dict[str, Any],
    approved: List[Dict[str, Any]],
    now: datetime,
) -> List[Dict[str, Any]]:
    """Insert approved repos while respecting max_active_per_pillar by rotating lowest unpinned entry to alumni."""
    policy = registry.get("policy") or {}
    max_slot = int(policy.get("max_active_per_pillar", 8))
    rotated: List[Dict[str, Any]] = []
    pillars_by_id = {p["id"]: p for p in registry.get("pillars", [])}

    for add in approved:
        pid = add.pop("pillar_id")
        add.pop("rationale", None)
        add.pop("source_families", None)
        pillar = pillars_by_id.get(pid)
        if not pillar:
            continue
        repos = pillar.setdefault("repos", [])
        if len(repos) >= max_slot:
            unpinned = [r for r in repos if not r.get("pinned")]
            if not unpinned:
                continue
            victim = min(unpinned, key=lambda r: (0 if r.get("archived") else 1, int(r.get("stars") or 0)))
            repos.remove(victim)
            victim_copy = dict(victim)
            victim_copy["former_pillar"] = pillar["heading"]
            victim_copy["demotion_reason"] = f"Superseded by {add['full_name']}"
            victim_copy["demoted_on"] = now.strftime("%Y-%m-%d")
            registry.setdefault("alumni", []).append(victim_copy)
            rotated.append(victim_copy)
        repos.append(add)
    return rotated


def _build_report_markdown(summary: Dict[str, Any], mode: str, dry_run: bool) -> str:
    lines = [
        f"### Agentic AI Stack Automated Sync Report ({mode}{' · DRY RUN' if dry_run else ''})",
        "",
        f"- **Refreshed active repos:** `{summary['refreshed_count']}`",
        f"- **Stats/metadata changed:** `{summary['stats_changed']}`",
        f"- **Roster changed (requires review):** `{summary['roster_changed']}`",
        f"- **AI Editorial Provider:** `{summary['ai_provider']}`",
        f"- **Discovery source hits:** " + ", ".join(f"`{k}: {v}`" for k, v in summary["source_counts"].items()),
        "",
    ]
    if summary["transfers"]:
        lines.append("#### Org Transfers Auto-Resolved")
        for old_s, new_s in summary["transfers"]:
            lines.append(f"- `{old_s}` → `{new_s}`")
        lines.append("")
    if summary["added"]:
        lines.append("#### Approved Additions")
        for a in summary["added"]:
            lines.append(f"- **`{a['full_name']}`** ({format_stars_compact(a['stars'])} ★, `{a['license']}`) — {a['best_fit']}")
        lines.append("")
    if summary["demoted"]:
        lines.append("#### Demoted to Alumni (Mandate 1 Preserved)")
        for d in summary["demoted"]:
            lines.append(f"- `{d['full_name']}` ({d.get('former_pillar')}) — {d.get('demotion_reason')}")
        lines.append("")
    if summary["shortlist"]:
        lines.append("#### Multi-Source Shortlist (Scored)")
        lines.append("")
        lines.append("| Repo | Pillar | Stars | Score | Consensus | Sources |")
        lines.append("| :--- | :--- | ---: | ---: | :---: | :--- |")
        for c in summary["shortlist"]:
            m = c["meta"]
            sc = c["score"]
            cons = f"+{int(sc['consensus_bonus'])}" if sc["consensus_bonus"] > 0 else "0"
            lines.append(
                f"| [{m['full_name']}]({m['url']}) | `{c['pillar_id']}` | `{format_stars_compact(m['stargazers_count'])}` | **{sc['total']}** | `{cons}` | {', '.join(c['source_families'])} |"
            )
        lines.append("")
    return "\n".join(lines).strip() + "\n"


async def run_updater(
    mode: str = "full_curation",
    dry_run: bool = False,
    skip_ai: bool = False,
    report_file: Optional[str] = None,
    summary_json: Optional[str] = None,
) -> Dict[str, Any]:
    now = datetime.now(MADRID_TZ)
    registry = load_agentic_stack_registry(REGISTRY_PATH)

    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        refresh_res = await refresh_existing_repos(registry, client, now)
        demoted = list(refresh_res["demotions"])
        if demoted:
            registry.setdefault("alumni", []).extend(demoted)

        shortlist: List[Dict[str, Any]] = []
        source_counts: Dict[str, int] = {}
        approved: List[Dict[str, Any]] = []
        ai_provider = "skipped (stats_only)"

        if mode == "full_curation":
            shortlist, source_counts = await discover_candidates_multi_source(registry, client, now)
            approved, ai_provider = await editorial_review_candidates(shortlist, registry, client, skip_ai=skip_ai)
            if approved:
                approved_copy = [dict(a) for a in approved]
                rotated = _apply_additions_with_slot_cap(registry, [dict(a) for a in approved], now)
                demoted.extend(rotated)
                approved = approved_copy

    roster_changed = bool(approved or demoted)
    stats_changed = bool(refresh_res["stats_changed"])
    has_changes = roster_changed or stats_changed

    if not dry_run and has_changes:
        registry["last_verified_date"] = now.strftime("%Y-%m-%d")
        save_agentic_stack_registry(registry, REGISTRY_PATH)
        with open(V1_PAGE_PATH, "w", encoding="utf-8") as f:
            f.write(render_v1_agentic_stack_markdown(registry))
        sync_registry_to_inventory(registry)

    summary = {
        "has_changes": has_changes,
        "stats_changed": stats_changed,
        "roster_changed": roster_changed,
        "refreshed_count": refresh_res["refreshed_count"],
        "transfers": refresh_res["transfers"],
        "added": approved,
        "demoted": demoted,
        "shortlist": shortlist,
        "source_counts": source_counts,
        "ai_provider": ai_provider,
    }
    report_md = _build_report_markdown(summary, mode, dry_run)
    print(report_md)
    if report_file:
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_md)
    if summary_json:
        serializable = {
            "has_changes": has_changes,
            "stats_changed": stats_changed,
            "roster_changed": roster_changed,
            "refreshed_count": refresh_res["refreshed_count"],
            "added_count": len(approved),
            "demoted_count": len(demoted),
            "shortlist_count": len(shortlist),
            "source_counts": source_counts,
            "ai_provider": ai_provider,
        }
        with open(summary_json, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-source bounded-slot updater for agentic-ai-stack.")
    parser.add_argument("--mode", choices=("stats_only", "full_curation"), default="full_curation")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-ai", action="store_true")
    parser.add_argument("--report-file", default=None)
    parser.add_argument("--summary-json", default=None)
    args = parser.parse_args()
    asyncio.run(
        run_updater(
            mode=args.mode,
            dry_run=args.dry_run,
            skip_ai=args.skip_ai,
            report_file=args.report_file,
            summary_json=args.summary_json,
        )
    )


if __name__ == "__main__":
    main()
