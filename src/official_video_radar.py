#!/usr/bin/env python3
"""
Monthly auto-rotating Official Ecosystem Video Radar for Nubenetes V2 homepage.

Completely isolated from:
- data/pinned_videos.yaml (the 9 manual permanent spotlight cards)
- data/inventory.sql / data/inventory.yaml
- @nubenetes (UCnrc0CFnNJSG2Kt4Ohdr3UA) — strictly excluded.
"""
from __future__ import annotations

import argparse
import asyncio
import html
import json
import math
import os
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
import yaml

OFFICIAL_RADAR_CHANNELS_PATH = "data/official_radar_channels.yaml"
OFFICIAL_RADAR_SNAPSHOT_PATH = "data/official_radar_videos.yaml"
PINNED_VIDEOS_PATH = "data/pinned_videos.yaml"
OFFICIAL_RADAR_START = "<!-- OFFICIAL_RADAR_START -->"
OFFICIAL_RADAR_END = "<!-- OFFICIAL_RADAR_END -->"
VIDEO_SPOTLIGHT_END = "<!-- VIDEO_SPOTLIGHT_END -->"
NUBENETES_CHANNEL_ID = "UCnrc0CFnNJSG2Kt4Ohdr3UA"

_NOISE_RE = re.compile(
    r"(?:"
    r"#shorts\b|/shorts/|"
    r"\b(?:asia pacific|apac|india|hindi|tamil|telugu|bengali|marathi|portugu[eê]s|brasil|migrou|servidores virtuais)\b|"
    r"\b(?:mlb|team usa|halloween|square enix|customer story|in the field|behind the tech|trailer|teaser|giveaway|"
    r"renfe|dgt|hacienda|mi pc|unboxing|gaming|crypto scam|celebrating|partners?\s+interviews?|course preview|"
    r"qdk chemistry|scf calculations|"
    r"toc meeting|wg meeting|neurodiversity|deaf and hard of hearing|community call|ringing red hatters|"
    r"smart inbox|gmail|word,\s*excel|powerpoint|soccer stats|rocket game|murder mystery|defiant jazz|"
    r"new way now|cyber motion|digital twins|smart warehouses|crackeo|rsa|estamos en peligro|"
    r"noticias programaci\w*|ofertas tech|no code|data expo|executive recap|highlights of kubecon|"
    r"ai-3025|on the pc|old security playbook|history of servers|workday without leaving|"
    r"ai coding in 2026|copilot day live|copilot app walkthrough|copilot memory|picking ai models manually|"
    r"cuenta [eé]l solo|peaje a tus agentes|ya no lee el c[oó]digo|ya no copi[aá]s|"
    r"te escucha y te avisa|dise[ñn]o feo|en cualquier pc|vibe coding|le instal[eé] linux|mini pc)"
    r")",
    re.I,
)

_K8S_PLATFORM_RE = re.compile(
    r"\b(?:"
    r"kubernetes|k8s|aks|eks|gke|openshift|rancher|rke2|k0s|k3s|talos|kubevirt|kueue|kyverno|"
    r"nutanix|ahv|nkp|prism|proxmox|harvester|vsphere|vcf|"
    r"cilium|tetragon|ebpf|istio|gateway api|karpenter|keda|helm|cluster api|"
    r"bare[- ]metal|on[- ]prem(?:ises)?|hybrid cloud|cloud native|cncf|kubecon|"
    r"containers?|contenedores|docker|multi[- ]tenant|sovereign cloud|cloud run|"
    r"foundry agent service|developer platform|openchoreo|openriti|clusters?|"
    r"spectro cloud|openshift virtualization|sles|"
    r"nube|servidor|kernel|linux|aws|azure|gcp|google cloud|amplify|postgres|nginx"
    r")\b",
    re.I,
)

_IAC_DEVOPS_RE = re.compile(
    r"\b(?:"
    r"terraform|opentofu|bicep|pulumi|ansible|playbooks?|iac|infrastructure as code|"
    r"gitops|argo cd|argocd|gitsync|ci/cd|devops|devsecops|platform engineering|"
    r"software factory|codedeploy|sandboxes?|governance|deploy(?:ing|ment)?|"
    r"orchestrat(?:or|ion|e)|orquestador|"
    r"bash|ingenier[ií]a del caos|hackean|prompt injection|context rot|"
    r"ingenier[ií]a de contexto|documentar|archify|self-host|tu propio servidor"
    r")\b",
    re.I,
)

_OBS_SRE_RE = re.compile(
    r"\b(?:"
    r"observability|observabilidad|opentelemetry|otel|prometheus|grafana|datadog|"
    r"tempo|loki|alloy|monitoring|monitorizaci[oó]n|sre|site reliability|"
    r"incident|disaster|resiliency|chaos|slo|finops|agent observability|"
    r"network dependencies|waf|load balancer|intrusion detection"
    r")\b",
    re.I,
)

_AGENTIC_AI_RE = re.compile(
    r"\b(?:"
    r"ai agents?|agentes de ia|agentic|agent harness|harness engineering|agent substrate|"
    r"lightspeed|mcp|model context protocol|foundry|vllm|nim|gpu operator|"
    r"ai workloads?|ai infrastructure|inference|post[- ]trained|subagentes|claude code|agent skills?"
    r")\b",
    re.I,
)

_PROD_OPS_CONTEXT_RE = re.compile(
    r"\b(?:"
    r"production|producci[oó]n|architecture|arquitectura|platform|plataforma|"
    r"harness|orchestrat(?:or|ion|e)|orquestador|mcp|sandbox(?:es)?|deploy(?:ing|ment)?|"
    r"operate|operations|enterprise|cluster|kubernetes|k8s|on[- ]prem"
    r")\b",
    re.I,
)

_HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}
_HTTP_COOKIES = {
    "CONSENT": "YES+cb.20210328-17-p0.en+FX+410",
    "SOCS": "CAISHAgBEhJnd3NfMjAyMzA4MTAtMF9SQzIaAmVuIAEaBgiAo_CmBg",
}


def load_radar_config(channels_path: str = OFFICIAL_RADAR_CHANNELS_PATH) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    with open(channels_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    cfg = dict(data.get("config") or {})
    excluded = {str(x).strip() for x in (cfg.get("excluded_channel_ids") or []) if str(x).strip()}
    excluded.add(NUBENETES_CHANNEL_ID)
    cfg["excluded_channel_ids"] = sorted(excluded)
    cfg.setdefault("en_total", 9)
    cfg.setdefault("es_total", 9)
    cfg.setdefault("visible_per_language", 3)
    cfg.setdefault("window_days", 30)
    cfg.setdefault("fallback_window_days", 45)
    cfg.setdefault("extended_fallback_window_days", 90)
    cfg.setdefault("max_per_vendor_group", 1)
    cfg.setdefault("fallback_max_per_vendor_group", 2)
    cfg.setdefault("min_duration_seconds", 180)
    cfg.setdefault("default_min_views_en", 500)
    cfg.setdefault("default_min_views_es", 2000)
    channels = [c for c in (data.get("channels") or []) if isinstance(c, dict) and c.get("channel_id")]
    return cfg, channels


def load_pinned_video_ids(pinned_path: str = PINNED_VIDEOS_PATH) -> set[str]:
    """Return all video and thumbnail IDs pinned in data/pinned_videos.yaml so Radar never duplicates them."""
    if not pinned_path or not os.path.exists(pinned_path):
        return set()
    try:
        with open(pinned_path, "r", encoding="utf-8") as f:
            payload = yaml.safe_load(f) or {}
    except Exception:
        return set()
    ids: set[str] = set()
    for section in ("pinned_videos", "pinned_shorts", "pinned_podcasts"):
        for item in payload.get(section) or []:
            if not isinstance(item, dict):
                continue
            for key in ("id", "thumb_video_id"):
                val = str(item.get(key) or "").strip()
                if val:
                    ids.add(val)
    return ids


def parse_iso8601_duration_seconds(raw: str) -> int:
    s = str(raw or "").strip().upper()
    if not s:
        return 0
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s)
    if not m:
        return 0
    days = int(m.group(1) or 0)
    hours = int(m.group(2) or 0)
    minutes = int(m.group(3) or 0)
    seconds = int(m.group(4) or 0)
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def format_duration_mmss(duration_sec: int) -> str:
    sec = int(duration_sec or 0)
    if sec <= 0:
        return ""
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def format_compact_views(count: int) -> str:
    n = max(int(count or 0), 0)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        val = n / 1_000
        return f"{val:.0f}k" if val >= 100 else f"{val:.1f}k"
    return str(n)


def clean_video_summary(raw_text: str, max_len: int = 155) -> str:
    text = html.unescape(str(raw_text or ""))
    raw_lines = []
    for ln in text.splitlines():
        raw_ln = ln.strip()
        if not raw_ln:
            continue
        # Drop link-pointer lines ("Topic → https://..."), promo blocks, emails, and social handles.
        if re.search(r"[→►✉️📧📚👉🖥🚀🌐]|@[a-z0-9.-]+\.[a-z]{2,}|amzn\.to|bit\.ly|www\.", raw_ln, re.I):
            continue
        if re.search(
            r"\b(?:mi academia|s[ií]gueme|sigan a|contacto profesional|respuesta no garantizada|"
            r"design patterns|head first|cracking the coding interview|clean architecture|"
            r"refactoring|clean code|introduction to algorithms|noticias semanales|"
            r"silla ergon[oó]mica|libernovo|enlace afiliado|afiliado|hostinger|"
            r"featured in this video|executive summary|c[oó]mprala aqu[ií]|aprende a crear software profesional)\b|"
            r"^(?:host|guest|producer|panelists?|moderator|presenters?)\s*:",
            raw_ln,
            re.I,
        ):
            continue
        had_url = bool(re.search(r"https?://\S+", raw_ln))
        s = re.sub(r"https?://\S+", " ", raw_ln)
        s = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", s)
        s = re.sub(r"#[\w-]+", " ", s)
        s = re.sub(r"\s+", " ", s).strip(" -|•·:")
        if not s:
            continue
        if had_url and (
            len(s) < 55
            or re.search(
                r"\b(?:en|de|del|a|al|para|por|con|on|at|in|by|for|from|to|via|here|aqu[ií])\s*$",
                s,
                re.I,
            )
        ):
            continue
        if re.search(
            r"^(?:subscribe|follow us|connect with|chapters|timestamps|links|resources|"
            r"learn more|read more|check out our|join us|social media|watch next|"
            r"sign up|register|download|get started|copyright|©|speaker|libros|books|"
            r"checke[aá]|mir[aá]|visit[aá]|descarg[aá]|entr[aá]|prob[aá]|us[aá]|"
            r"comunicado|fuente|source|sponsor|patrocin|auspici|apoy[aá]|sumate|[uú]nete|"
            r"seguime|s[ií]guenos|cup[oó]n|descuento|newsletter|discord|telegram|"
            r"instagram|linkedin|twitter|curso)\b",
            s,
            re.I,
        ):
            continue
        raw_lines.append(s)
    joined = " ".join(raw_lines)
    joined = re.sub(r"\s+", " ", joined).strip()
    if len(joined) < 25:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", joined)
    out = parts[0].strip()
    idx = 1
    while len(out) < 60 and idx < len(parts):
        out = f"{out} {parts[idx].strip()}"
        idx += 1
    if len(out) > max_len:
        cut = out[: max_len - 1].rsplit(" ", 1)[0]
        out = (cut if len(cut) >= 60 else out[: max_len - 1]).rstrip(",;:- ") + "…"
    return out


def is_excluded_noise(title: str, description: str = "", url: str = "") -> bool:
    hay = f"{title or ''} {url or ''} {(description or '')[:400]}"
    return bool(_NOISE_RE.search(hay))


def compute_topic_relevance(title: str, description: str = "") -> tuple[float, int, int]:
    """Return (weighted_score, title_match_count, total_distinct_matches).

    Strictly aligned with Kubernetes (cloud & on-prem), IaC, Observability,
    DevOps, and SRE — giving highest priority to Agentic AI Platforms on K8s.
    """
    t = str(title or "")
    d = str(description or "")[:900]
    td = f"{t} {d}"

    t_k8s = {m.group(0).lower() for m in _K8S_PLATFORM_RE.finditer(t)}
    t_iac = {m.group(0).lower() for m in _IAC_DEVOPS_RE.finditer(t)}
    t_obs = {m.group(0).lower() for m in _OBS_SRE_RE.finditer(t)}
    t_ai = {m.group(0).lower() for m in _AGENTIC_AI_RE.finditer(t)}

    all_k8s = t_k8s | {m.group(0).lower() for m in _K8S_PLATFORM_RE.finditer(d)}
    all_iac = t_iac | {m.group(0).lower() for m in _IAC_DEVOPS_RE.finditer(d)}
    all_obs = t_obs | {m.group(0).lower() for m in _OBS_SRE_RE.finditer(d)}
    all_ai = t_ai | {m.group(0).lower() for m in _AGENTIC_AI_RE.finditer(d)}

    title_hits = len(t_k8s | t_iac | t_obs | t_ai)
    total_hits = len(all_k8s | all_iac | all_obs | all_ai)
    if title_hits < 1:
        return (0.0, 0, total_hits)

    has_k8s = bool(all_k8s)
    has_iac = bool(all_iac)
    has_obs = bool(all_obs)
    has_ai = bool(all_ai)
    has_prod_ctx = bool(_PROD_OPS_CONTEXT_RE.search(td))

    # Strict domain gate: must touch K8s, IaC/DevOps, Observability/SRE,
    # OR Agentic AI explicitly framed around production/platform/architecture/ops.
    if not (has_k8s or has_iac or has_obs or (has_ai and has_prod_ctx)):
        return (0.0, title_hits, total_hits)

    # Priority tier bonus so Agentic AI + Kubernetes (cloud & on-prem) always ranks first.
    if has_k8s and has_ai:
        tier_bonus = 10.0
    elif has_k8s and (has_iac or has_obs):
        tier_bonus = 6.5
    elif has_obs and has_ai:
        tier_bonus = 5.0
    elif has_k8s or (has_iac and has_ai):
        tier_bonus = 4.0
    else:
        tier_bonus = 2.0

    keyword_score = (
        len(all_k8s) * 2.5
        + len(all_iac) * 1.8
        + len(all_obs) * 1.8
        + len(all_ai) * 2.0
        + len(t_k8s) * 1.0
        + len(t_ai) * 0.75
    )
    score = tier_bonus + min(keyword_score, 12.0)
    return (round(score, 2), title_hits, total_hits)


def _parse_pub_date(raw_date: str) -> date | None:
    s = str(raw_date or "").strip()
    if not s:
        return None
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        return None


def _score_candidate(item: dict[str, Any], window_days: int, ref_date: date) -> float:
    pub_d = _parse_pub_date(item.get("published_at", ""))
    age_days = (ref_date - pub_d).days if pub_d else window_days
    views = max(int(item.get("views") or 0), 0)
    likes = max(int(item.get("likes") or 0), 0)
    comments = max(int(item.get("comments") or 0), 0)
    rel_score = float(item.get("relevance_score") or 0.0)
    recency_bonus = max(0.0, (window_days - age_days) / max(window_days, 1)) * 1.2
    engagement_bonus = min(math.log10(likes + comments * 2 + 1) * 0.35, 1.5)
    return round(
        math.log10(views + 10) * 1.15
        + min(rel_score, 22.0) * 0.75
        + recency_bonus
        + engagement_bonus,
        3,
    )


def select_monthly_radar(
    candidates: list[dict[str, Any]],
    config: dict[str, Any],
    reference_date: date | None = None,
    excluded_video_ids: set[str] | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Deterministically filter, score, diversify, and split into {'en': [...], 'es': [...]}."""
    ref_date = reference_date or datetime.now(timezone.utc).date()
    en_total = int(config.get("en_total", 9))
    es_total = int(config.get("es_total", 9))
    window_days = int(config.get("window_days", 30))
    fallback_window_days = int(config.get("fallback_window_days", 45))
    extended_fallback_days = max(int(config.get("extended_fallback_window_days", 90)), fallback_window_days)
    max_per_vendor = int(config.get("max_per_vendor_group", 1))
    fallback_max_per_vendor = max(int(config.get("fallback_max_per_vendor_group", 2)), max_per_vendor)
    min_dur = int(config.get("min_duration_seconds", 180))
    min_views_en = int(config.get("default_min_views_en", 500))
    min_views_es = int(config.get("default_min_views_es", 2000))
    excluded_ids = {str(x).strip() for x in (config.get("excluded_channel_ids") or [])}
    excluded_ids.add(NUBENETES_CHANNEL_ID)
    blocked_vids = {str(x).strip() for x in (excluded_video_ids or set()) if str(x).strip()}

    expires_at = (ref_date + timedelta(days=window_days)).isoformat()

    def _eligible(max_age: int) -> list[dict[str, Any]]:
        out = []
        seen_vids = set()
        for raw in candidates:
            vid = str(raw.get("video_id") or "").strip()
            cid = str(raw.get("channel_id") or "").strip()
            if not vid or vid in seen_vids or vid in blocked_vids:
                continue
            if not cid or cid in excluded_ids:
                continue
            url = str(raw.get("url") or f"https://www.youtube.com/watch?v={vid}").strip()
            title = str(raw.get("title") or "").strip()
            desc = str(raw.get("description") or "").strip()
            if not title or is_excluded_noise(title, desc, url):
                continue
            live_state = str(raw.get("live_broadcast_content") or "").strip().lower()
            if live_state in ("upcoming", "live"):
                continue
            dur_sec = int(raw.get("duration_sec") or 0)
            if dur_sec > 0 and dur_sec < min_dur:
                continue
            pub_d = _parse_pub_date(raw.get("published_at", ""))
            if not pub_d:
                continue
            age_days = (ref_date - pub_d).days
            if age_days < -1 or age_days > max_age:
                continue
            lang = str(raw.get("language") or "en").strip().lower()
            views = max(int(raw.get("views") or 0), 0)
            ch_min = raw.get("min_views")
            if ch_min is not None:
                req_views = int(ch_min)
            elif lang == "es":
                req_views = min_views_es
            else:
                req_views = 500 if age_days <= 5 else min_views_en
            if views < req_views:
                continue
            rel_score, title_hits, total_hits = compute_topic_relevance(title, desc)
            if rel_score < 2.5 or (title_hits < 1 and total_hits < 2):
                continue
            item = dict(raw)
            item["video_id"] = vid
            item["url"] = f"https://www.youtube.com/watch?v={vid}"
            item["language"] = "es" if lang == "es" else "en"
            item["relevance_score"] = rel_score
            item["published_at"] = pub_d.isoformat()
            item["expires_at"] = expires_at
            item["radar_score"] = _score_candidate(item, max_age, ref_date)
            item["summary"] = (
                clean_video_summary(raw.get("summary") or desc)
                or f"Recent technical session from {raw.get('channel_name') or 'official channel'}."
            )
            seen_vids.add(vid)
            out.append(item)
        out.sort(key=lambda x: (-x["radar_score"], -int(x.get("views") or 0), x["published_at"], x["video_id"]))
        return out

    def _fill_lang(
        items: list[dict[str, Any]],
        lang: str,
        target: int,
        picked: list[dict[str, Any]],
        picked_vids: set[str],
        vendor_counts: dict[str, int],
        vendor_cap: int,
    ) -> None:
        for c in items:
            if len(picked) >= target:
                break
            if c["language"] != lang or c["video_id"] in picked_vids:
                continue
            vg = str(c.get("vendor_group") or c.get("channel_id")).lower()
            if vendor_counts.get(vg, 0) >= vendor_cap:
                continue
            picked.append(c)
            picked_vids.add(c["video_id"])
            vendor_counts[vg] = vendor_counts.get(vg, 0) + 1

    pool = _eligible(window_days)
    en_picked: list[dict[str, Any]] = []
    es_picked: list[dict[str, Any]] = []
    en_vids: set[str] = set()
    es_vids: set[str] = set()
    en_vendors: dict[str, int] = {}
    es_vendors: dict[str, int] = {}

    # Pass 1: primary rolling window (30d), strict 1/vendor cap
    _fill_lang(pool, "en", en_total, en_picked, en_vids, en_vendors, max_per_vendor)
    _fill_lang(pool, "es", es_total, es_picked, es_vids, es_vendors, max_per_vendor)

    fallback_pool: list[dict[str, Any]] | None = None
    extended_pool: list[dict[str, Any]] | None = None

    # Pass 2: fallback window (45d), strict 1/vendor cap
    if (len(en_picked) < en_total or len(es_picked) < es_total) and fallback_window_days > window_days:
        fallback_pool = _eligible(fallback_window_days)
        if len(en_picked) < en_total:
            _fill_lang(fallback_pool, "en", en_total, en_picked, en_vids, en_vendors, max_per_vendor)
        if len(es_picked) < es_total:
            _fill_lang(fallback_pool, "es", es_total, es_picked, es_vids, es_vendors, max_per_vendor)

    # Pass 3: extended window (90d), still strict 1/vendor cap to maximize channel diversity
    if (len(en_picked) < en_total or len(es_picked) < es_total) and extended_fallback_days > fallback_window_days:
        extended_pool = _eligible(extended_fallback_days)
        if len(en_picked) < en_total:
            _fill_lang(extended_pool, "en", en_total, en_picked, en_vids, en_vendors, max_per_vendor)
        if len(es_picked) < es_total:
            _fill_lang(extended_pool, "es", es_total, es_picked, es_vids, es_vendors, max_per_vendor)

    # Pass 4: relaxed vendor cap (2/vendor), fresh-first (45d pool before 90d pool)
    if (len(en_picked) < en_total or len(es_picked) < es_total) and fallback_max_per_vendor > max_per_vendor:
        if fallback_pool is None:
            fallback_pool = _eligible(fallback_window_days)
        if len(en_picked) < en_total:
            _fill_lang(fallback_pool, "en", en_total, en_picked, en_vids, en_vendors, fallback_max_per_vendor)
        if len(es_picked) < es_total:
            _fill_lang(fallback_pool, "es", es_total, es_picked, es_vids, es_vendors, fallback_max_per_vendor)

        if (len(en_picked) < en_total or len(es_picked) < es_total) and extended_fallback_days > fallback_window_days:
            if extended_pool is None:
                extended_pool = _eligible(extended_fallback_days)
            if len(en_picked) < en_total:
                _fill_lang(extended_pool, "en", en_total, en_picked, en_vids, en_vendors, fallback_max_per_vendor)
            if len(es_picked) < es_total:
                _fill_lang(extended_pool, "es", es_total, es_picked, es_vids, es_vendors, fallback_max_per_vendor)

    return {"en": en_picked[:en_total], "es": es_picked[:es_total]}


async def _fetch_channel_atom(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    channel: dict[str, Any],
) -> list[dict[str, Any]]:
    cid = str(channel["channel_id"]).strip()
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"
    items: list[dict[str, Any]] = []
    async with sem:
        try:
            resp = await client.get(url)
            if resp.status_code != 200:
                return items
            root = ET.fromstring(resp.content)
            ns = {
                "a": "http://www.w3.org/2005/Atom",
                "yt": "http://www.youtube.com/xml/schemas/2015",
                "m": "http://search.yahoo.com/mrss/",
            }
            feed_title = root.findtext("a:title", "", ns).strip()
            for entry in root.findall("a:entry", ns):
                vid = (entry.findtext("yt:videoId", "", ns) or "").strip()
                link_el = entry.find("a:link", ns)
                link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
                if not vid:
                    m = re.search(r"[?&]v=([A-Za-z0-9_-]{11})", link)
                    vid = m.group(1) if m else ""
                if not vid:
                    continue
                views = 0
                st_el = entry.find(".//m:statistics", ns)
                if st_el is not None:
                    views = int(st_el.attrib.get("views", "0") or 0)
                desc = (entry.findtext(".//m:description", "", ns) or entry.findtext("a:summary", "", ns) or "").strip()
                items.append({
                    "video_id": vid,
                    "url": link or f"https://www.youtube.com/watch?v={vid}",
                    "title": (entry.findtext("a:title", "", ns) or "").strip(),
                    "description": desc,
                    "published_at": (entry.findtext("a:published", "", ns) or "")[:10],
                    "views": views,
                    "likes": 0,
                    "comments": 0,
                    "duration_sec": 0,
                    "live_broadcast_content": "",
                    "channel_id": cid,
                    "channel_handle": str(channel.get("handle") or ""),
                    "channel_name": str(channel.get("name") or feed_title or ""),
                    "badge": str(channel.get("badge") or channel.get("name") or ""),
                    "vendor_group": str(channel.get("vendor_group") or cid),
                    "language": str(channel.get("language") or "en"),
                    "tier": str(channel.get("tier") or "official_vendor"),
                    "min_views": channel.get("min_views"),
                })
        except Exception:
            return items
    return items


async def _fetch_channel_uploads_playlist(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    channel: dict[str, Any],
    api_key: str,
    max_results: int = 30,
) -> list[dict[str, Any]]:
    cid = str(channel["channel_id"]).strip()
    if not api_key or not cid.startswith("UC"):
        return []
    playlist_id = f"UU{cid[2:]}"
    items: list[dict[str, Any]] = []
    async with sem:
        try:
            resp = await client.get(
                "https://www.googleapis.com/youtube/v3/playlistItems",
                params={
                    "part": "snippet,contentDetails",
                    "playlistId": playlist_id,
                    "maxResults": max_results,
                    "key": api_key,
                },
            )
            if resp.status_code != 200:
                return items
            data = resp.json()
            for entry in data.get("items") or []:
                cd = entry.get("contentDetails") or {}
                sn = entry.get("snippet") or {}
                res_id = sn.get("resourceId") or {}
                vid = str(cd.get("videoId") or res_id.get("videoId") or "").strip()
                if not vid:
                    continue
                pub_raw = str(cd.get("videoPublishedAt") or sn.get("publishedAt") or "").strip()
                items.append({
                    "video_id": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "title": str(sn.get("title") or "").strip(),
                    "description": str(sn.get("description") or "").strip(),
                    "published_at": pub_raw[:10],
                    "views": 0,
                    "likes": 0,
                    "comments": 0,
                    "duration_sec": 0,
                    "live_broadcast_content": "",
                    "channel_id": cid,
                    "channel_handle": str(channel.get("handle") or ""),
                    "channel_name": str(channel.get("name") or sn.get("channelTitle") or ""),
                    "badge": str(channel.get("badge") or channel.get("name") or ""),
                    "vendor_group": str(channel.get("vendor_group") or cid),
                    "language": str(channel.get("language") or "en"),
                    "tier": str(channel.get("tier") or "official_vendor"),
                    "min_views": channel.get("min_views"),
                })
        except Exception as e:
            from src.logger import log_event
            log_event(f"[WARN] official_video_radar playlistItems failed for {cid}: {str(e)[:100]}")
            return items
    return items


async def _enrich_with_youtube_api(
    client: httpx.AsyncClient,
    items: list[dict[str, Any]],
    api_key: str,
) -> None:
    if not api_key or not items:
        return
    by_id: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        by_id.setdefault(it["video_id"], []).append(it)
    ids = list(by_id.keys())
    for i in range(0, len(ids), 50):
        batch = ids[i : i + 50]
        try:
            resp = await client.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "statistics,contentDetails,snippet",
                    "id": ",".join(batch),
                    "key": api_key,
                },
            )
            if resp.status_code != 200:
                break
            data = resp.json()
            for v in data.get("items") or []:
                vid = v.get("id", "")
                stats = v.get("statistics") or {}
                cd = v.get("contentDetails") or {}
                sn = v.get("snippet") or {}
                dur_sec = parse_iso8601_duration_seconds(cd.get("duration", ""))
                for target in by_id.get(vid, []):
                    if "viewCount" in stats:
                        target["views"] = int(stats["viewCount"])
                    if "likeCount" in stats:
                        target["likes"] = int(stats["likeCount"])
                    if "commentCount" in stats:
                        target["comments"] = int(stats["commentCount"])
                    if dur_sec > 0:
                        target["duration_sec"] = dur_sec
                    if sn.get("liveBroadcastContent"):
                        target["live_broadcast_content"] = str(sn["liveBroadcastContent"])
                    if sn.get("description") and len(str(sn["description"])) > len(target.get("description", "")):
                        target["description"] = str(sn["description"])
        except Exception:
            break


async def _fetch_watch_duration_fallback(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    item: dict[str, Any],
) -> None:
    if int(item.get("duration_sec") or 0) > 0:
        return
    async with sem:
        try:
            resp = await client.get(f"https://www.youtube.com/watch?v={item['video_id']}")
            if resp.status_code != 200:
                return
            m = re.search(r'"lengthSeconds":"(\d+)"', resp.text)
            if m:
                item["duration_sec"] = int(m.group(1))
            if '"isLiveNow":true' in resp.text:
                item["live_broadcast_content"] = "live"
            elif '"isUpcoming":true' in resp.text:
                item["live_broadcast_content"] = "upcoming"
        except Exception:
            return


async def _discover_and_refresh_async(
    channels_path: str = OFFICIAL_RADAR_CHANNELS_PATH,
    snapshot_path: str = OFFICIAL_RADAR_SNAPSHOT_PATH,
    api_key: str | None = None,
    stats_only: bool = False,
    reference_date: date | None = None,
) -> dict[str, Any]:
    ref_date = reference_date or datetime.now(timezone.utc).date()
    cfg, channels = load_radar_config(channels_path)
    api_key = api_key if api_key is not None else os.getenv("YOUTUBE_API_KEY", "").strip()

    # In --stats-only mode, refresh existing snapshot counts unless expired.
    if stats_only and os.path.exists(snapshot_path):
        with open(snapshot_path, "r", encoding="utf-8") as f:
            existing = yaml.safe_load(f) or {}
        exp_d = _parse_pub_date(existing.get("expires_at", ""))
        existing_en = list(existing.get("english_videos") or [])
        existing_es = list(existing.get("spanish_videos") or [])
        existing_videos = existing_en + existing_es
        if exp_d and ref_date < exp_d and existing_en and existing_es:
            async with httpx.AsyncClient(
                headers=_HTTP_HEADERS, cookies=_HTTP_COOKIES, follow_redirects=True, timeout=15.0
            ) as client:
                if api_key:
                    await _enrich_with_youtube_api(client, existing_videos, api_key)
                else:
                    sem = asyncio.Semaphore(8)
                    by_vid = {v["video_id"]: v for v in existing_videos if v.get("video_id")}
                    ch_map = {c["channel_id"]: c for c in channels}
                    target_chs = [ch_map[v["channel_id"]] for v in existing_videos if v.get("channel_id") in ch_map]
                    unique_chs = list({c["channel_id"]: c for c in target_chs}.values())
                    batches = await asyncio.gather(*(_fetch_channel_atom(client, sem, c) for c in unique_chs))
                    for batch in batches:
                        for row in batch:
                            if row["video_id"] in by_vid and int(row.get("views") or 0) > 0:
                                by_vid[row["video_id"]]["views"] = row["views"]
            existing["stats_refreshed_at"] = ref_date.isoformat()
            with open(snapshot_path, "w", encoding="utf-8") as f:
                yaml.safe_dump(existing, f, allow_unicode=True, sort_keys=False)
            return existing

    # Full monthly refresh (or auto-rotate on expiration).
    sem = asyncio.Semaphore(8)
    pinned_ids = load_pinned_video_ids()
    excluded_ids = set(cfg.get("excluded_channel_ids") or [])
    ch_map = {str(c["channel_id"]).strip(): c for c in channels}
    async with httpx.AsyncClient(
        headers=_HTTP_HEADERS, cookies=_HTTP_COOKIES, follow_redirects=True, timeout=15.0
    ) as client:
        batches = await asyncio.gather(*(_fetch_channel_atom(client, sem, ch) for ch in channels))
        raw_candidates: list[dict[str, Any]] = []
        seen_raw_vids: set[str] = set()
        for batch in batches:
            for it in batch:
                vid = str(it.get("video_id") or "").strip()
                if vid and vid not in seen_raw_vids:
                    raw_candidates.append(it)
                    seen_raw_vids.add(vid)

        # Supplement Atom feeds (capped at 15 latest items) with YouTube Data API v3 uploads playlist.
        if api_key:
            pl_batches = await asyncio.gather(
                *(_fetch_channel_uploads_playlist(client, sem, ch, api_key, max_results=30) for ch in channels)
            )
            for batch in pl_batches:
                for it in batch:
                    vid = str(it.get("video_id") or "").strip()
                    if vid and vid not in seen_raw_vids:
                        raw_candidates.append(it)
                        seen_raw_vids.add(vid)

        # Carry forward still-valid candidates from the prior snapshot when pushed off the 15-item Atom feed.
        if os.path.exists(snapshot_path):
            try:
                with open(snapshot_path, "r", encoding="utf-8") as f:
                    prev_snap = yaml.safe_load(f) or {}
                for prev in list(prev_snap.get("english_videos") or []) + list(prev_snap.get("spanish_videos") or []):
                    if not isinstance(prev, dict):
                        continue
                    vid = str(prev.get("video_id") or "").strip()
                    cid = str(prev.get("channel_id") or "").strip()
                    if not vid or vid in seen_raw_vids or vid in pinned_ids:
                        continue
                    if not cid or cid in excluded_ids or cid not in ch_map:
                        continue
                    ch = ch_map[cid]
                    raw_candidates.append({
                        "video_id": vid,
                        "url": str(prev.get("url") or f"https://www.youtube.com/watch?v={vid}").strip(),
                        "title": str(prev.get("title") or "").strip(),
                        "description": str(prev.get("summary") or "").strip(),
                        "summary": str(prev.get("summary") or "").strip(),
                        "published_at": str(prev.get("published_at") or "")[:10],
                        "views": int(prev.get("views") or 0),
                        "likes": int(prev.get("likes") or 0),
                        "comments": int(prev.get("comments") or 0),
                        "duration_sec": int(prev.get("duration_sec") or 0),
                        "live_broadcast_content": "",
                        "channel_id": cid,
                        "channel_handle": str(ch.get("handle") or prev.get("channel_handle") or ""),
                        "channel_name": str(ch.get("name") or prev.get("channel_name") or ""),
                        "badge": str(ch.get("badge") or ch.get("name") or prev.get("badge") or ""),
                        "vendor_group": str(ch.get("vendor_group") or cid),
                        "language": str(ch.get("language") or prev.get("language") or "en"),
                        "tier": str(ch.get("tier") or "official_vendor"),
                        "min_views": ch.get("min_views"),
                    })
                    seen_raw_vids.add(vid)
            except Exception as e:
                from src.logger import log_event
                log_event(f"[WARN] official_video_radar prior snapshot seed failed: {str(e)[:100]}")

        max_age = max(int(cfg.get("extended_fallback_window_days", 90)), int(cfg.get("fallback_window_days", 45)))
        shortlist: list[dict[str, Any]] = []
        for it in raw_candidates:
            if it["channel_id"] in excluded_ids or it["video_id"] in pinned_ids:
                continue
            if is_excluded_noise(it["title"], it["description"], it["url"]):
                continue
            pub_d = _parse_pub_date(it["published_at"])
            if not pub_d or (ref_date - pub_d).days > max_age:
                continue
            rel, th, ah = compute_topic_relevance(it["title"], it["description"])
            if rel < 2.5 or (th < 1 and ah < 2):
                continue
            shortlist.append(it)

        if api_key:
            await _enrich_with_youtube_api(client, shortlist, api_key)
        else:
            en_short = sorted(
                (it for it in shortlist if str(it.get("language") or "en").lower() != "es"),
                key=lambda x: (-int(x.get("views") or 0), x["published_at"]),
            )[:60]
            es_short = sorted(
                (it for it in shortlist if str(it.get("language") or "en").lower() == "es"),
                key=lambda x: (-int(x.get("views") or 0), x["published_at"]),
            )[:40]
            dur_targets: list[dict[str, Any]] = []
            seen_dur_vids: set[str] = set()
            for it in en_short + es_short:
                if it["video_id"] not in seen_dur_vids:
                    dur_targets.append(it)
                    seen_dur_vids.add(it["video_id"])
            dur_sem = asyncio.Semaphore(8)
            await asyncio.gather(*(_fetch_watch_duration_fallback(client, dur_sem, it) for it in dur_targets))

    grouped = select_monthly_radar(shortlist, cfg, reference_date=ref_date, excluded_video_ids=pinned_ids)

    def _serialize(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for it in items:
            out.append({
                "video_id": it["video_id"],
                "url": it["url"],
                "title": it["title"],
                "channel_id": it["channel_id"],
                "channel_handle": it.get("channel_handle", ""),
                "channel_name": it.get("channel_name", ""),
                "badge": it.get("badge", ""),
                "vendor_group": it.get("vendor_group", ""),
                "language": it["language"],
                "published_at": it["published_at"],
                "expires_at": it["expires_at"],
                "views": int(it.get("views") or 0),
                "likes": int(it.get("likes") or 0),
                "comments": int(it.get("comments") or 0),
                "duration_sec": int(it.get("duration_sec") or 0),
                "relevance_score": float(it.get("relevance_score") or 0.0),
                "radar_score": float(it.get("radar_score") or 0.0),
                "summary": it["summary"],
            })
        return out

    en_videos = _serialize(grouped["en"])
    es_videos = _serialize(grouped["es"])
    window_days = int(cfg.get("window_days", 30))
    snapshot = {
        "cycle_month": ref_date.strftime("%Y-%m"),
        "generated_at": ref_date.isoformat(),
        "stats_refreshed_at": ref_date.isoformat(),
        "expires_at": (ref_date + timedelta(days=window_days)).isoformat(),
        "window_days": window_days,
        "visible_per_language": int(cfg.get("visible_per_language", 3)),
        "english_count": len(en_videos),
        "spanish_count": len(es_videos),
        "total_videos": len(en_videos) + len(es_videos),
        "english_videos": en_videos,
        "spanish_videos": es_videos,
    }
    Path(snapshot_path).parent.mkdir(parents=True, exist_ok=True)
    with open(snapshot_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(snapshot, f, allow_unicode=True, sort_keys=False)
    return snapshot


def discover_and_refresh_radar(
    channels_path: str = OFFICIAL_RADAR_CHANNELS_PATH,
    snapshot_path: str = OFFICIAL_RADAR_SNAPSHOT_PATH,
    api_key: str | None = None,
    stats_only: bool = False,
    reference_date: date | None = None,
) -> dict[str, Any]:
    return asyncio.run(
        _discover_and_refresh_async(
            channels_path=channels_path,
            snapshot_path=snapshot_path,
            api_key=api_key,
            stats_only=stats_only,
            reference_date=reference_date,
        )
    )


def _build_radar_jsonld(videos: list[dict[str, Any]]) -> str:
    items = []
    for idx, v in enumerate(videos, start=1):
        vid = str(v.get("video_id") or "").strip()
        if not vid:
            continue
        obj: dict[str, Any] = {
            "@type": "VideoObject",
            "name": str(v.get("title") or "").strip(),
            "description": str(v.get("summary") or v.get("title") or "").strip(),
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
            "embedUrl": f"https://www.youtube.com/embed/{vid}",
            "contentUrl": f"https://www.youtube.com/watch?v={vid}",
        }
        pub = str(v.get("published_at") or "").strip()
        if len(pub) == 10:
            obj["uploadDate"] = f"{pub}T00:00:00Z"
        dur_sec = int(v.get("duration_sec") or 0)
        if dur_sec > 0:
            h, rem = divmod(dur_sec, 3600)
            m, s = divmod(rem, 60)
            iso = "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + (f"{s}S" if s or (not h and not m) else "")
            obj["duration"] = iso
        views = max(int(v.get("views") or 0), 0)
        if views > 0:
            obj["interactionStatistic"] = {
                "@type": "InteractionCounter",
                "interactionType": {"@type": "WatchAction"},
                "userInteractionCount": views,
            }
        items.append({"@type": "ListItem", "position": idx, "item": obj})
    if not items:
        return ""
    payload = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Nubenetes Official Ecosystem Video Radar",
        "numberOfItems": len(items),
        "itemListElement": items,
    }
    safe_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{safe_json}</script>'


def _render_radar_group(
    group_key: str,
    heading: str,
    videos: list[dict[str, Any]],
    visible: int,
    toggle_id: str,
    more_label: str,
    less_label: str,
) -> list[str]:
    if not videos:
        return []
    extra_count = max(len(videos) - visible, 0)
    out = [
        f'<div class="video-radar-group video-radar-group--{group_key}">',
        f'<div class="video-radar-subhead">{heading}</div>',
        f'<input type="checkbox" id="{toggle_id}" class="video-spotlight-toggle">',
        '<div class="video-spotlight-grid">',
    ]
    for idx, v in enumerate(videos):
        vid = str(v["video_id"]).strip()
        watch_url = f"https://www.youtube.com/watch?v={vid}"
        title = str(v.get("title") or "YouTube Video").strip()
        esc_title = html.escape(title, quote=True)
        badge = html.escape(str(v.get("badge") or v.get("channel_name") or "OFFICIAL"), quote=True)
        ch_name = html.escape(str(v.get("channel_name") or "Official Channel"), quote=True)
        pub_at = html.escape(str(v.get("published_at") or ""), quote=True)
        views_txt = format_compact_views(int(v.get("views") or 0))
        dur_txt = format_duration_mmss(int(v.get("duration_sec") or 0))
        summary = html.escape(str(v.get("summary") or "").strip(), quote=False)
        is_es = str(v.get("language") or "en").lower() == "es"
        card_cls = "video-spotlight-card video-spotlight-card--extra" if idx >= visible else "video-spotlight-card"

        out.append(f'<div class="{card_cls}">')
        out.append(
            f'<a href="{watch_url}" target="_blank" rel="noopener noreferrer" class="video-spotlight-card__media" aria-label="{esc_title}">'
        )
        out.append(
            f'  <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{esc_title}" width="480" height="360" loading="lazy" decoding="async" class="video-spotlight-card__thumb" />'
        )
        out.append(f'  <span class="video-spotlight-card__badge">{badge}</span>')
        if is_es:
            out.append('  <span class="video-spotlight-card__lang">ES</span>')
        if dur_txt:
            out.append(f'  <span class="video-spotlight-card__duration">{dur_txt}</span>')
        out.append('  <span class="video-spotlight-card__play" aria-hidden="true">▶</span>')
        out.append("</a>")
        out.append('<div class="video-spotlight-card__body">')
        out.append(f'  <div class="video-spotlight-card__meta">{ch_name} · {pub_at} · {views_txt} views</div>')
        out.append(
            f'  <div class="video-spotlight-card__title"><a href="{watch_url}" target="_blank" rel="noopener noreferrer">{esc_title}</a></div>'
        )
        if summary:
            out.append(f'  <p class="video-spotlight-card__summary">{summary}</p>')
        out.append('  <div class="video-spotlight-card__actions">')
        out.append(
            f'    <a href="{watch_url}" target="_blank" rel="noopener noreferrer" class="video-spotlight-card__cta">Watch on YouTube ↗</a>'
        )
        out.append("  </div>")
        out.append("</div>")
        out.append("</div>")

    out.append("</div>")
    if extra_count > 0:
        out.append(f'<label for="{toggle_id}" class="video-shorts-showmore video-spotlight-showmore">')
        out.append(f'  <span class="video-shorts-showmore__more">▼ {more_label}</span>')
        out.append(f'  <span class="video-shorts-showmore__less">▲ {less_label}</span>')
        out.append("</label>")
    out.append("</div>")
    return out


def build_official_radar_md(snapshot_path: str = OFFICIAL_RADAR_SNAPSHOT_PATH) -> str:
    if not snapshot_path or not os.path.exists(snapshot_path):
        return ""
    with open(snapshot_path, "r", encoding="utf-8") as f:
        snap = yaml.safe_load(f) or {}

    en_videos = [
        v for v in (snap.get("english_videos") or [])
        if isinstance(v, dict) and v.get("video_id") and str(v.get("channel_id") or "").strip() != NUBENETES_CHANNEL_ID
    ]
    es_videos = [
        v for v in (snap.get("spanish_videos") or [])
        if isinstance(v, dict) and v.get("video_id") and str(v.get("channel_id") or "").strip() != NUBENETES_CHANNEL_ID
    ]
    if not en_videos and not es_videos:
        return ""

    visible = int(snap.get("visible_per_language") or 3)
    cycle_month = str(snap.get("cycle_month") or "").strip()
    expires_at = str(snap.get("expires_at") or "").strip()
    generated_at = str(snap.get("generated_at") or "").strip()

    try:
        cycle_label = date.fromisoformat(f"{cycle_month}-01").strftime("%b %Y")
    except ValueError:
        cycle_label = cycle_month or "Current"

    lines = [
        OFFICIAL_RADAR_START,
        "",
        "## Official Ecosystem Video Radar",
        "",
        '<div class="video-spotlight-section video-spotlight-section--radar">',
        '<div class="video-radar-header">',
        '<span class="video-radar-header__title">📡 Monthly Auto-Refresh Radar · Kubernetes, Agentic AI Platforms (Cloud/On-Prem), IaC, Observability &amp; SRE</span>',
        f'<span class="video-radar-header__meta">Cycle {html.escape(cycle_label)} · Updated {html.escape(generated_at)} · Auto-rotates {html.escape(expires_at)} · {len(en_videos)} EN Official + {len(es_videos)} ES</span>',
        "</div>",
    ]

    # Block 1: English Official Channels FIRST
    en_extra = max(len(en_videos) - visible, 0)
    lines.extend(
        _render_radar_group(
            group_key="en",
            heading=f"🌐 English Official Channels · {len(en_videos)} Picks (US / Global Verified)",
            videos=en_videos,
            visible=visible,
            toggle_id="official-radar-en-expand-more",
            more_label=f"Show {en_extra} more English Official Picks ({len(en_videos)} total)",
            less_label="Collapse English Official Picks",
        )
    )

    # Block 2: Spanish Ecosystem Picks SECOND
    es_extra = max(len(es_videos) - visible, 0)
    lines.extend(
        _render_radar_group(
            group_key="es",
            heading=f"🇪🇸 Spanish Ecosystem Picks · {len(es_videos)} Picks (DevOps, K8s &amp; Agentic AI)",
            videos=es_videos,
            visible=visible,
            toggle_id="official-radar-es-expand-more",
            more_label=f"Show {es_extra} more Spanish Picks ({len(es_videos)} total)",
            less_label="Collapse Spanish Picks",
        )
    )

    lines.append("</div>")
    lines.append("")
    lines.append('<div class="video-spotlight-footer">')
    lines.append(
        '<span class="video-spotlight-note">🔄 Auto-refreshes monthly (30-day rolling window) from <code>data/official_radar_channels.yaml</code> · Strictly excludes <code>@nubenetes</code> · 0 iframes</span>'
    )
    lines.append("</div>")
    lines.append("")

    jsonld = _build_radar_jsonld(en_videos + es_videos)
    if jsonld:
        lines.append(jsonld)
        lines.append("")
    lines.append(OFFICIAL_RADAR_END)
    return "\n".join(lines)


def refresh_index_official_radar(
    index_path: str = "v2-docs/index.md",
    snapshot_path: str = OFFICIAL_RADAR_SNAPSHOT_PATH,
) -> bool:
    if not os.path.exists(index_path):
        return False
    radar_md = build_official_radar_md(snapshot_path=snapshot_path)
    if not radar_md:
        return False
    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()
    if OFFICIAL_RADAR_START in content and OFFICIAL_RADAR_END in content:
        before, rest = content.split(OFFICIAL_RADAR_START, 1)
        _, after = rest.split(OFFICIAL_RADAR_END, 1)
        updated = f"{before}{radar_md}{after}"
    elif VIDEO_SPOTLIGHT_END in content:
        before, after = content.split(VIDEO_SPOTLIGHT_END, 1)
        updated = f"{before}{VIDEO_SPOTLIGHT_END}\n\n{radar_md}{after}"
    else:
        return False
    if updated != content:
        with open(index_path, "w", encoding="utf-8") as f:
            f.write(updated)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh Nubenetes Official Ecosystem Video Radar.")
    parser.add_argument("--stats-only", action="store_true", help="Refresh view counts (auto-rotates if expired).")
    parser.add_argument("--render-only", action="store_true", help="Render v2-docs/index.md from existing snapshot.")
    args = parser.parse_args()

    if not args.render_only:
        snap = discover_and_refresh_radar(stats_only=args.stats_only)
        print(
            f"Official Radar snapshot saved: {snap['total_videos']} videos "
            f"({snap['english_count']} EN + {snap['spanish_count']} ES), expires {snap['expires_at']}"
        )
    ok = refresh_index_official_radar()
    print(f"Refreshed v2-docs/index.md official radar section: {ok}")


if __name__ == "__main__":
    main()
