"""Dedicated Visual Architecture Blueprints catalog extractor & gallery renderer.

Extracts structured metadata for all Visual Architecture Blueprints curated in
``v2-docs/index.md`` (original vector SVG blueprints across balanced
domain tracks) so Nubenetes can power:
1. Interactive filterable ``v2-docs/blueprints.md`` (``/blueprints/``)
2. Machine-readable ``v2-docs/api/blueprints.json`` (OKF v0.3)
3. Rich blueprint entries inside ``v2-docs/llms.txt`` & ``v2-docs/llms-full.txt``
"""

import html
import re
from typing import Dict, List


_BLUEPRINTS_START = "## Foundations, Kubernetes and Multi-Cloud Security"
_BLUEPRINTS_END = "## The Cloud Native Universe We Track"


def _slugify_heading(text: str) -> str:
    clean = html.unescape(text).lower().replace("&", "")
    clean = re.sub(r"[^a-z0-9\s-]", "", clean)
    clean = re.sub(r"\s+", "-", clean.strip())
    clean = re.sub(r"-+", "-", clean)
    return clean.strip("-")


def _strip_markdown(text: str) -> str:
    txt = html.unescape(text)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"[`*_]{1,3}", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def _classify_clouds(blob: str, track_title: str) -> List[str]:
    low = f"{blob} {track_title}".lower()
    clouds: List[str] = []
    if any(k in low for k in ("azure", "aks", "entra", "bicep", "avm", "managed devops pools")):
        clouds.append("Azure")
    if any(k in low for k in ("aws", "eks", "bedrock", "sagemaker", "vpc", "karpenter")):
        clouds.append("AWS")
    if any(k in low for k in ("gcp", "gke", "google cloud", "vertex ai", "cloud armor", "cloud run")):
        clouds.append("GCP")
    if any(k in low for k in ("sovereign", "eu ", "dora", "on-prem", "bare-metal", "bare metal", "openshift", "harvester", "talos", "vmware", "neocloud")):
        clouds.append("EU Sovereign & On-Prem")
    if any(k in low for k in ("kubernetes", "k8s", "docker", "cncf", "gitops", "argo", "flux", "helm", "ebpf", "opentelemetry", "istio", "cilium", "gateway api", "cloudnativepg", "kafka", "crossplane")):
        clouds.append("Kubernetes & CNCF")
    if not clouds:
        clouds.append("Kubernetes & CNCF")
    return clouds


def _classify_roles(blob: str, track_title: str) -> List[str]:
    low = f"{blob} {track_title}".lower()
    roles: List[str] = []
    if any(k in low for k in ("terraform", "iac", "opentofu", "crossplane", "ansible", "gitops", "argo", "flux", "ci/cd", "pipeline", "jenkins", "simulated stacks", "avm", "platform")):
        roles.append("Platform & IaC")
    if any(k in low for k in ("kubernetes", "sre", "observability", "opentelemetry", "grafana", "datadog", "ebpf", "autoscal", "backup", "disaster recovery", "stop signal", "pod lifecycle", "kafka", "service mesh")):
        roles.append("Kubernetes & SRE")
    if any(k in low for k in ("ai", "agent", "rag", "mcp", "mlops", "llm", "inference", "gpu", "kubeflow", "foundry", "bedrock", "vertex", "neocloud")):
        roles.append("AI & MLOps")
    if any(k in low for k in ("security", "zero-trust", "zero trust", "waf", "policy", "rbac", "secret", "kms", "entra", "compliance", "dora", "nis2")):
        roles.append("Security & Governance")
    if any(k in low for k in ("finops", "cost", "tco", "budget", "post-scrum", "scrum", "kanban", "ai-dlc", "software factor", "pm ", "role evolution")):
        roles.append("FinOps & Strategy")
    if not roles:
        roles.append("Platform & IaC")
    return roles


def extract_blueprints_catalog(index_md: str) -> List[Dict]:
    """Parse all 7 domain tracks and their Visual Architecture Blueprints from index.md."""
    if _BLUEPRINTS_START not in index_md:
        raise ValueError(f"Could not locate {_BLUEPRINTS_START!r} in index_md")
    start_idx = index_md.index(_BLUEPRINTS_START)
    end_idx = index_md.index(_BLUEPRINTS_END, start_idx) if _BLUEPRINTS_END in index_md[start_idx:] else len(index_md)
    region = index_md[start_idx:end_idx]

    # Split into track sections on top-level `## <Track>` headings.
    track_matches = list(re.finditer(r"(?m)^## ([^\n]+)$", region))
    catalog: List[Dict] = []

    for t_i, t_m in enumerate(track_matches):
        track_number = t_i + 1
        track_title = html.unescape(t_m.group(1).strip())
        t_start = t_m.end()
        t_end = track_matches[t_i + 1].start() if t_i + 1 < len(track_matches) else len(region)
        track_body = region[t_start:t_end]

        card_matches = list(re.finditer(r"(?m)^### ([^\n]+)$", track_body))
        for c_i, c_m in enumerate(card_matches):
            raw_title = c_m.group(1).strip()
            title = html.unescape(raw_title)
            anchor = _slugify_heading(raw_title)
            c_start = c_m.end()
            c_end = card_matches[c_i + 1].start() if c_i + 1 < len(card_matches) else len(track_body)
            block = track_body[c_start:c_end]

            svgs_raw = re.findall(r"\(((?:/?images/)[^)]+\.svg)\)", block)
            svg_urls: List[str] = []
            for s in svgs_raw:
                norm = s if s.startswith("/") else f"/{s}"
                if norm not in svg_urls:
                    svg_urls.append(norm)
            if not svg_urls:
                continue

            badge_m = re.search(r'<span class="devops-stack-badge">([^<]+)</span>', block)
            badge = html.unescape(badge_m.group(1).strip()) if badge_m else track_title

            info_m = re.search(r'!!! [a-z]+ "([^"]+)"\n((?:\s{4}.*\n)+)', block)
            summary_raw = ""
            if info_m:
                summary_raw = " ".join(line.strip() for line in info_m.group(2).splitlines())
            summary = _strip_markdown(summary_raw)
            if len(summary) > 260:
                summary = summary[:257].rsplit(" ", 1)[0] + "..."

            # Primary category deep-dive link (prefer the explicit 👉 Explore link, else first category .md link).
            deep_url = f"/#{anchor}"
            explore_m = re.search(r"👉\s*\[\*\*[^\]]+\*\*\]\(([a-zA-Z0-9_-]+)\.md(#[^)]+)?\)", block)
            if explore_m:
                deep_url = f"/{explore_m.group(1)}/{explore_m.group(2) or ''}"
            else:
                any_md = re.search(r"\]\(([a-zA-Z0-9_-]+)\.md(#[^)]+)?\)", block)
                if any_md:
                    deep_url = f"/{any_md.group(1)}/{any_md.group(2) or ''}"

            repos = sorted(set(re.findall(r"https://github\.com/nubenetes/[A-Za-z0-9_.-]+", block)))
            videos_found = set(
                v.replace("&amp;", "&")
                for v in re.findall(
                    r"https://www\.youtube\.com/(?:playlist\?list=[A-Za-z0-9_-]+|watch\?v=[A-Za-z0-9_-]+(?:&amp;list=[A-Za-z0-9_-]+|&list=[A-Za-z0-9_-]+)?)",
                    block,
                )
            )
            # Also detect internal Video Hub companion links (e.g., videos/index.md#anchor or /videos/#anchor)
            for vm in re.finditer(
                r"\]\(((?:https://nubenetes\.com)?/?videos(?:/[a-zA-Z0-9_-]+)?(?:\.md)?/?(?:#[A-Za-z0-9_-]+)?)\)",
                block,
            ):
                raw_v = vm.group(1).strip()
                if raw_v.startswith("https://nubenetes.com"):
                    raw_v = raw_v[len("https://nubenetes.com"):]
                path_p, _, frag_p = raw_v.partition("#")
                path_p = path_p.strip("/")
                path_p = re.sub(r"\.md$", "", path_p)
                if path_p.endswith("/index"):
                    path_p = path_p[:-len("/index")]
                norm_v = f"/{path_p}/" + (f"#{frag_p}" if frag_p else "")
                videos_found.add(norm_v)
            videos = sorted(videos_found)

            is_open = (
                "devops-stack-showcase--open" in block
                or '<details class="devops-stack-details"' not in block
            )

            blob = f"{title} {badge} {summary}"
            catalog.append({
                "id": f"bp-{len(catalog) + 1:02d}",
                "title": title,
                "anchor": anchor,
                "home_url": f"https://nubenetes.com/#{anchor}",
                "track_number": track_number,
                "track_title": track_title,
                "is_flagship_open": is_open,
                "badge": badge,
                "primary_svg": svg_urls[0],
                "svg_urls": svg_urls,
                "svg_count": len(svg_urls),
                "deep_dive_url": deep_url,
                "repo_urls": repos,
                "video_urls": videos,
                "clouds": _classify_clouds(blob, track_title),
                "roles": _classify_roles(blob, track_title),
                "summary": summary,
            })

    if len(catalog) < 55:
        raise ValueError(f"Expected >= 55 architecture blueprints, found {len(catalog)}")
    return catalog


def render_blueprints_gallery_md(catalog: List[Dict]) -> str:
    """Render v2-docs/blueprints.md as a filterable visual gallery of all blueprints."""
    total = len(catalog)
    tracks: Dict[int, Dict] = {}
    for item in catalog:
        tnum = item["track_number"]
        tracks.setdefault(tnum, {"title": item["track_title"], "items": []})["items"].append(item)

    cloud_filters = ["Azure", "AWS", "GCP", "Kubernetes & CNCF", "EU Sovereign & On-Prem"]
    role_filters = ["Platform & IaC", "Kubernetes & SRE", "AI & MLOps", "Security & Governance", "FinOps & Strategy"]
    asset_defs = [
        ("Has Companion Video", "📺 Video Series", lambda it: bool(it.get("video_urls"))),
        ("Has GitHub Repo", "🐙 GitHub Repo", lambda it: bool(it.get("repo_urls"))),
    ]
    cloud_counts = {cf: sum(1 for it in catalog if cf in it["clouds"]) for cf in cloud_filters}
    role_counts = {rf: sum(1 for it in catalog if rf in it["roles"]) for rf in role_filters}
    asset_counts = {key: sum(1 for it in catalog if pred(it)) for key, _lbl, pred in asset_defs}

    lines = [
        "---",
        "type: architecture-gallery",
        'okf_version: "0.3"',
        'name: "Nubenetes Visual Architecture Blueprints Gallery"',
        "trust: verified",
        "freshness: active",
        f'description: "Interactive visual catalog of all {total} original Nubenetes Cloud Native, Kubernetes, Agentic AI, Sovereign Cloud, GitOps, and Platform Engineering vector SVG architecture blueprints."',
        "search:",
        "  boost: 3",
        "---",
        "",
        "# Visual Architecture Blueprints Gallery",
        "",
        f'!!! info "{total} Original Dark-Slate Vector Architecture Blueprints Across {len(tracks)} Balanced Domain Tracks"',
        f"    Browse and filter all **{total} Nubenetes vector SVG blueprints** by cloud ecosystem, engineering role, or domain track. Every card links directly to its full **Category Deep Dive** (comparison matrix, YAML/CLI patterns, and HTTP-200 official references), full-resolution vector SVG, and machine-readable **[`/api/blueprints.json`](/api/blueprints.json)** / **[`/llms-full.txt`](/llms-full.txt)** endpoints.",
        "",
        '<div class="nb-bp-gallery" markdown="0">',
        '<div class="nb-bp-gallery-controls">',
        '<div class="nb-bp-controls-top">',
        '<div class="v2-search-wrapper">',
        '<label for="nb-bp-search" class="visually-hidden">Filter architecture blueprints</label>',
        '<input id="nb-bp-search" type="search" class="v2-search-input" placeholder="Search blueprints (e.g. CAF, WAF, eBPF, RAG, Karpenter, DORA)..." autocomplete="off" />',
        '<kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>',
        '</div>',
        '<div class="v2-sort-group">',
        '<label for="nb-bp-track" class="v2-sort-label">Track</label>',
        '<select id="nb-bp-track" class="v2-sort-select">',
        '<option value="all" selected>All 7 Tracks</option>',
    ]
    for tnum in sorted(tracks.keys()):
        ttitle = html.escape(tracks[tnum]["title"])
        tcnt = len(tracks[tnum]["items"])
        lines.append(f'<option value="{tnum}">{tnum}. {ttitle} ({tcnt})</option>')
    lines.extend([
        '</select>',
        '</div>',
        '</div>',
        '<div class="nb-bp-pill-row" role="group" aria-label="Filter blueprints by Cloud, Role, or Companion Asset">',
        f'<button type="button" class="nb-bp-pill active" data-bp-filter="all" data-bp-group="all" aria-pressed="true"><span class="v2-pill-label">All Blueprints</span><span class="v2-pill-count">{total}</span></button>',
    ])
    for cf in cloud_filters:
        cf_esc = html.escape(cf, quote=True)
        lines.append(f'<button type="button" class="nb-bp-pill" data-bp-filter="{cf_esc}" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">{cf_esc}</span><span class="v2-pill-count">{cloud_counts[cf]}</span></button>')
    for rf in role_filters:
        rf_esc = html.escape(rf, quote=True)
        lines.append(f'<button type="button" class="nb-bp-pill" data-bp-filter="{rf_esc}" data-bp-group="role" aria-pressed="false"><span class="v2-pill-label">{rf_esc}</span><span class="v2-pill-count">{role_counts[rf]}</span></button>')
    for akey, albl, _pred in asset_defs:
        if asset_counts[akey] > 0:
            ak_esc = html.escape(akey, quote=True)
            al_esc = html.escape(albl)
            lines.append(f'<button type="button" class="nb-bp-pill" data-bp-filter="{ak_esc}" data-bp-group="asset" aria-pressed="false"><span class="v2-pill-label">{al_esc}</span><span class="v2-pill-count">{asset_counts[akey]}</span></button>')
    lines.extend([
        '</div>',
        '<div class="v2-filter-stats">',
        f'<span class="v2-stats-summary">Showing <strong id="nb-bp-visible">{total}</strong> of <strong>{total}</strong> blueprints</span>',
        '<button type="button" id="nb-bp-reset" class="v2-reset-btn" hidden>Reset filters</button>',
        '</div>',
        '</div>',
    ])

    card_idx = 0
    for tnum in sorted(tracks.keys()):
        ttitle = html.escape(tracks[tnum]["title"])
        lines.append(f'<section class="nb-bp-track-section" data-track-section="{tnum}">')
        lines.append(f'<h2>Track {tnum}: {ttitle}</h2>')
        lines.append('<div class="nb-bp-grid">')
        for item in tracks[tnum]["items"]:
            card_idx += 1
            card_tags = list(item["clouds"]) + list(item["roles"])
            if item.get("video_urls"):
                card_tags.append("Has Companion Video")
            if item.get("repo_urls"):
                card_tags.append("Has GitHub Repo")
            tags_joined = "|".join(card_tags)
            svgs_joined = "|".join(item["svg_urls"])
            search_blob = f"{item['title']} {item['badge']} {item['summary']} {item['track_title']} {' '.join(card_tags)}"
            lazy_attrs = "" if card_idx <= 2 else ' loading="lazy" decoding="async"'
            title_esc = html.escape(item["title"])
            title_attr = html.escape(item["title"], quote=True)
            badge_esc = html.escape(item["badge"])
            summary_esc = html.escape(item["summary"])
            svg_esc = html.escape(item["primary_svg"], quote=True)
            deep_esc = html.escape(item["deep_dive_url"], quote=True)

            lines.append(
                f'<article class="nb-bp-card" data-track="{tnum}" '
                f'data-tags="{html.escape(tags_joined, quote=True)}" '
                f'data-svgs="{html.escape(svgs_joined, quote=True)}" '
                f'data-bp-title="{title_attr}" '
                f'data-deep-url="{deep_esc}" '
                f'data-search="{html.escape(search_blob, quote=True)}">'
            )
            lines.append(
                f'<a class="nb-bp-card__visual" href="{svg_esc}" target="_blank" rel="noopener noreferrer" '
                f'title="Inspect diagram: {title_attr}">'
                f'<img class="nb-bp-card__img" src="{svg_esc}" alt="{title_attr}"{lazy_attrs} />'
                f'</a>'
            )
            lines.append('<div class="nb-bp-card__body">')
            lines.append('<div class="nb-bp-card__badges">')
            lines.append(f'<span class="nb-bp-card__badge">{badge_esc}</span>')
            lines.append('</div>')
            lines.append(f'<h3 class="nb-bp-card__title">{title_esc}</h3>')
            if summary_esc:
                lines.append(f'<p class="nb-bp-card__summary">{summary_esc}</p>')
            lines.append('<div class="nb-bp-card__actions">')
            lines.append(f'<a class="nb-bp-card__action" href="{deep_esc}">📖 Deep Dive</a>')
            lines.append(
                f'<a class="nb-bp-card__action nb-bp-card__action--svg" href="{svg_esc}" target="_blank" rel="noopener noreferrer">'
                f'🔍 SVG{" (" + str(item["svg_count"]) + ")" if item["svg_count"] > 1 else ""} ↗</a>'
            )
            if item["repo_urls"]:
                repo_esc = html.escape(item["repo_urls"][0], quote=True)
                lines.append(
                    f'<a class="nb-bp-card__action" href="{repo_esc}" target="_blank" rel="noopener noreferrer">🐙 Repo ↗</a>'
                )
            if item["video_urls"]:
                vid_url = item["video_urls"][0]
                vid_esc = html.escape(vid_url, quote=True)
                ext_attrs = ' target="_blank" rel="noopener noreferrer"' if vid_url.startswith("http") else ""
                lines.append(
                    f'<a class="nb-bp-card__action" href="{vid_esc}"{ext_attrs}>📺 Series{" ↗" if ext_attrs else ""}</a>'
                )
            lines.append('</div>')
            lines.append('</div>')
            lines.append('</article>')
        lines.append('</div>')
        lines.append('</section>')

    lines.extend([
        '</div>',
        "",
    ])
    return "\n".join(lines)
