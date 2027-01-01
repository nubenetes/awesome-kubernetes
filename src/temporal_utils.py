"""Unified temporal, freshness, and license governance helpers for Nubenetes V2.

Pure Python standard library module so slim CI runners, local scripts, and MCP
servers can import it with zero external dependencies.
"""

from __future__ import annotations

import os
import re
from datetime import datetime
from typing import Any, Dict, Optional, Tuple

_DATED_URL_SLASH_RE = re.compile(
    r"/(20(?:0[8-9]|1\d|2[0-9]))/(?:0[1-9]|1[0-2])(?:/|$|-)"
)
_DATED_URL_DASH_RE = re.compile(
    r"/(20(?:0[8-9]|1\d|2[0-9]))-(?:0[1-9]|1[0-2])-(?:[0-2]\d|3[01])(?:/|$|-|\.)"
)
_UNKNOWN_LIC_TOKENS = frozenset({"", "N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN", "OTHER"})

_PERMISSIVE_LICENSE_PATTERNS = (
    "apache-2.0",
    "apache 2",
    "mit",
    "bsd-2-clause",
    "bsd-3-clause",
    "bsd",
    "isc",
    "mpl-2.0",
    "cc-by-4.0",
    "cc-by-3.0",
    "cc0",
    "unlicense",
    "0bsd",
    "zlib",
    "wtfpl",
)
_RESTRICTIVE_LICENSE_PATTERNS = (
    "bsl",
    "busl",
    "sspl",
    "elv2",
    "elastic-2.0",
    "agpl",
    "commons-clause",
    "cc-by-nc",
    "fsl-",
    "rsal",
)
_COPYLEFT_LICENSE_PATTERNS = (
    "gpl",
    "lgpl",
    "epl",
    "eupl",
    "cdla-sharing",
)


def current_portal_year(now: Optional[datetime] = None) -> int:
    """Return the active calendar year used for rolling portal freshness windows."""
    return (now or datetime.now()).year


def fresh_window_years(current_year: Optional[int] = None) -> Tuple[int, int]:
    """Return the inclusive rolling 24+ month freshness window ``(min_year, max_year)``.

    Uses ``current_year - 2`` through ``current_year`` so that even on January 1
    the window still covers at least two full preceding years of releases.
    """
    yr = current_portal_year() if current_year is None else int(current_year)
    return (yr - 2, yr)


def fresh_window_label(current_year: Optional[int] = None) -> str:
    """Return the display label for the rolling freshness window (e.g. ``Fresh (2025–2027)``)."""
    min_y, max_y = fresh_window_years(current_year)
    return f"Fresh ({min_y}–{max_y})"


def infer_published_year(
    url: str,
    entry: Dict[str, Any],
    max_year: Optional[int] = None,
) -> int:
    """Infer publication/creation year non-destructively without mutating inventory.

    Priority:
      1. Valid 4-digit ``entry["year"]`` in ``2000..max_year``
      2. ``entry["gh_created"]`` prefix (``YYYY-MM-DD``) in ``2008..max_year``
      3. Explicit dated URL path segment (``/YYYY/MM/`` or ``/YYYY-MM-DD``) in ``2008..max_year``
    Returns ``0`` when unknown.
    """
    cap = current_portal_year() if max_year is None else int(max_year)

    raw_year = str(entry.get("year") or "").strip()
    if raw_year.isdigit() and len(raw_year) == 4:
        yr = int(raw_year)
        if 2000 <= yr <= cap:
            return yr

    gh_created = str(entry.get("gh_created") or "").strip()
    if len(gh_created) >= 4 and gh_created[:4].isdigit():
        yr = int(gh_created[:4])
        if 2008 <= yr <= cap:
            return yr

    url_str = str(url or "")
    if url_str:
        m = _DATED_URL_SLASH_RE.search(url_str) or _DATED_URL_DASH_RE.search(url_str)
        if m:
            yr = int(m.group(1))
            if 2008 <= yr <= cap:
                return yr

    return 0


def extract_pushed_ym(entry: Dict[str, Any]) -> Tuple[int, str]:
    """Parse ``gh_pushed`` (or ``gh_last_commit``) into ``(pushed_year, pushed_ym)``."""
    raw = str(entry.get("gh_pushed") or entry.get("gh_last_commit") or "").strip()
    if len(raw) >= 4 and raw[:4].isdigit():
        yr = int(raw[:4])
        if 2000 <= yr <= current_portal_year() + 1:
            if len(raw) >= 7 and raw[4] == "-" and raw[5:7].isdigit():
                return (yr, raw[:7])
            return (yr, str(yr))
    return (0, "")


def extract_added_ym(entry: Dict[str, Any]) -> str:
    """Parse ``discovered_at`` into ``YYYY-MM-DD`` or ``YYYY-MM`` (or ``""``)."""
    raw = str(entry.get("discovered_at") or "").strip()
    if len(raw) >= 10 and raw[:4].isdigit() and raw[4] == "-" and raw[5:7].isdigit() and raw[7] == "-" and raw[8:10].isdigit():
        return raw[:10]
    if len(raw) >= 7 and raw[:4].isdigit() and raw[4] == "-" and raw[5:7].isdigit():
        return raw[:7]
    return ""


def is_fresh_resource(
    entry: Dict[str, Any],
    url: str = "",
    current_year: Optional[int] = None,
) -> bool:
    """Return True if a resource's inferred publication year or GitHub push is within the rolling freshness window."""
    yr = current_portal_year() if current_year is None else int(current_year)
    min_y, _ = fresh_window_years(yr)
    pub_y = infer_published_year(url or str(entry.get("url") or ""), entry, max_year=yr)
    push_y, _ = extract_pushed_ym(entry)
    return max(pub_y, push_y) >= min_y


def classify_license(lic_raw: Any) -> Tuple[str, str]:
    """Normalize an SPDX license identifier and classify its governance tier.

    Returns ``(clean_license, kind)`` where ``kind`` is one of:
      - ``"permissive"`` (Apache-2.0, MIT, BSD, ISC, MPL-2.0, CC-BY, Unlicense, 0BSD, Zlib)
      - ``"restrictive"`` (BSL, BUSL, SSPL, ELv2, AGPL, Commons Clause, CC-BY-NC)
      - ``"copyleft"`` (GPL, LGPL, EPL)
      - ``"other"`` (recognized non-empty string outside the above sets)
      - ``""`` (unknown / missing / NOASSERTION)
    """
    clean = str(lic_raw or "").strip()
    if clean.upper() in _UNKNOWN_LIC_TOKENS:
        return ("", "")

    low = clean.lower()
    if any(tok in low for tok in _RESTRICTIVE_LICENSE_PATTERNS):
        return (clean, "restrictive")
    if any(tok in low for tok in _PERMISSIVE_LICENSE_PATTERNS):
        return (clean, "permissive")
    if any(tok in low for tok in _COPYLEFT_LICENSE_PATTERNS):
        return (clean, "copyleft")
    return (clean, "other")


def is_archived_entry(entry: Dict[str, Any]) -> bool:
    """Return True if an entry is marked archived upstream or in CNCF/tags."""
    if bool(entry.get("gh_archived")):
        return True
    if str(entry.get("cncf_status") or "").strip().lower() == "archived":
        return True
    tags = entry.get("tags") or []
    return any(str(t).strip().upper() == "[ARCHIVED]" for t in tags)


def sync_quicknav_blueprint_count(overrides_path: str, bp_count: int) -> bool:
    """Smart-update hardcoded blueprint counts inside ``docs/overrides/main.html``."""
    if not overrides_path or not os.path.isfile(overrides_path) or bp_count <= 0:
        return False
    with open(overrides_path, "r", encoding="utf-8") as fh:
        orig = fh.read()

    updated = re.sub(
        r"Architecture Blueprints \(\d+\)",
        f"Architecture Blueprints ({bp_count})",
        orig,
    )
    updated = re.sub(
        r"All \d+ Blueprints Gallery",
        f"All {bp_count} Blueprints Gallery",
        updated,
    )

    if updated != orig:
        with open(overrides_path, "w", encoding="utf-8") as fh:
            fh.write(updated)
        return True
    return False
