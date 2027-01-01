"""Whole-portal Visual Architecture Blueprints synchronization invariant tests.

Ensures every rendered Nubenetes V2 portal surface stays synchronized whenever a
visual architecture blueprint or domain track is added, moved, or updated:
- Homepage Hero badge, Start Here & Track Guide counts/summaries, Quick Decision Matrix,
  track card open/folded counts, and bottom Reference strip (``v2-docs/index.md``)
- Track heading parity and per-track counts vs. ``v2-docs/api/blueprints.json``
- Filterable gallery (``v2-docs/blueprints.md``), API catalog (``v2-docs/api/index.json``),
  and AI ingestion manifests (``v2-docs/llms.txt``, ``v2-docs/llms-full.txt``)
- Internal ``#anchor`` resolution across Start Here, Decision Matrix, and category hubs
- Physical SVG asset presence and valid XML parsing under ``docs/images/``
"""

import json
import os
import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter

from markdown.extensions.toc import slugify

from src.blueprints_gallery import get_svg_intrinsic_dimensions


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2_DIR = os.path.join(REPO_ROOT, "v2-docs")
IMAGES_DIR = os.path.join(REPO_ROOT, "docs", "images")


def _measure_svg_vertical_padding(svg_path: str) -> tuple[float, float, float, float] | None:
    """Measure ``(vb_w, vb_h, top_pad, bot_pad)`` of drawn geometry inside an SVG viewBox."""
    root = ET.parse(svg_path).getroot()
    vb = [float(p) for p in re.split(r"[\s,]+", (root.attrib.get("viewBox") or "").strip()) if p]
    if len(vb) != 4:
        return None
    _vb_x, vb_y, vb_w, vb_h = vb
    min_y, max_y = float("inf"), float("-inf")
    skip_tags = {
        "defs", "style", "title", "desc", "metadata", "clipPath", "mask",
        "linearGradient", "radialGradient", "filter", "marker", "pattern",
    }

    def parse_translate_y(tr: str) -> float:
        dy = 0.0
        for m in re.finditer(r"translate\(\s*([-+0-9.eE]+)(?:[\s,]+([-+0-9.eE]+))?\s*\)", tr or ""):
            if m.group(2) is not None:
                dy += float(m.group(2))
        return dy

    def walk(el: ET.Element, ty: float) -> None:
        nonlocal min_y, max_y
        tag = el.tag.rsplit("}", 1)[-1]
        if tag in skip_tags:
            return
        cur_ty = ty + parse_translate_y(el.attrib.get("transform", ""))
        if tag == "rect":
            y = float(el.attrib.get("y", 0) or 0) + cur_ty
            h_raw = el.attrib.get("height", "0")
            h = vb_h if "%" in h_raw else float(re.sub(r"[a-zA-Z]+$", "", h_raw) or 0)
            if 0 < h < vb_h * 0.92:
                min_y = min(min_y, y)
                max_y = max(max_y, y + h)
        elif tag in ("text", "image", "use", "foreignObject"):
            if "y" in el.attrib:
                y = float(re.sub(r"[a-zA-Z%]+$", "", el.attrib["y"]) or 0) + cur_ty
                h = float(re.sub(r"[a-zA-Z%]+$", "", el.attrib.get("height", "0")) or 0)
                min_y = min(min_y, y - 16.0)
                max_y = max(max_y, y + max(h, 6.0))
        elif tag in ("circle", "ellipse"):
            cy = float(el.attrib.get("cy", 0) or 0) + cur_ty
            ry = float(el.attrib.get("ry", el.attrib.get("r", 0)) or 0)
            if 0 < ry < vb_h * 0.46:
                min_y = min(min_y, cy - ry)
                max_y = max(max_y, cy + ry)
        elif tag == "line":
            if "y1" in el.attrib and "y2" in el.attrib:
                y1 = float(el.attrib["y1"]) + cur_ty
                y2 = float(el.attrib["y2"]) + cur_ty
                if abs(y2 - y1) < vb_h * 0.92:
                    min_y = min(min_y, y1, y2)
                    max_y = max(max_y, y1, y2)
        elif tag in ("polyline", "polygon"):
            nums = [float(n) for n in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", el.attrib.get("points", ""))]
            ys = [nums[i] + cur_ty for i in range(1, len(nums), 2)]
            if ys and (max(ys) - min(ys)) < vb_h * 0.92:
                min_y = min(min_y, min(ys))
                max_y = max(max_y, max(ys))
        elif tag == "path":
            for m in re.finditer(r"[ML]\s*[-+]?\d*\.?\d+[\s,]+([-+]?\d*\.?\d+)", el.attrib.get("d", "")):
                y = float(m.group(1)) + cur_ty
                if vb_y < y < vb_y + vb_h:
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)
        for child in el:
            walk(child, cur_ty)

    walk(root, 0.0)
    top_pad = max(0.0, min_y - vb_y)
    bot_pad = max(0.0, (vb_y + vb_h) - max_y)
    return vb_w, vb_h, top_pad, bot_pad


def _extract_heading_slugs(markdown_text: str) -> set[str]:
    """Return GitHub/Python-Markdown TOC slugs for all H2-H4 headings."""
    return {
        slugify(m.group(1).strip(), "-")
        for m in re.finditer(r"^#{2,4}\s+(.+)$", markdown_text, re.MULTILINE)
    }


def _strip_details_blocks(text: str) -> str:
    """Remove folded <details>...</details> sections so open hero visuals are isolated."""
    return re.sub(r"<details\b.*?</details>", "", text, flags=re.DOTALL)


class TestBlueprintsPortalSync(unittest.TestCase):
    """Validate strict parity across all Visual Architecture Blueprint portal outputs."""

    @classmethod
    def setUpClass(cls) -> None:
        with open(os.path.join(V2_DIR, "index.md"), "r", encoding="utf-8") as f:
            cls.index_md = f.read()
        with open(os.path.join(V2_DIR, "blueprints.md"), "r", encoding="utf-8") as f:
            cls.blueprints_md = f.read()
        with open(os.path.join(V2_DIR, "api", "blueprints.json"), "r", encoding="utf-8") as f:
            cls.blueprints_json = json.load(f)
        with open(os.path.join(V2_DIR, "api", "index.json"), "r", encoding="utf-8") as f:
            cls.index_json = json.load(f)
        with open(os.path.join(V2_DIR, "llms.txt"), "r", encoding="utf-8") as f:
            cls.llms_txt = f.read()
        with open(os.path.join(V2_DIR, "llms-full.txt"), "r", encoding="utf-8") as f:
            cls.llms_full_txt = f.read()

    def test_blueprints_json_and_index_stats_counts_match(self) -> None:
        """API blueprints.json, api/index.json, llms.txt, llms-full.txt, and gallery agree on total count."""
        blueprints = self.blueprints_json["blueprints"]
        total = len(blueprints)
        self.assertGreaterEqual(total, 59)
        self.assertEqual(self.blueprints_json.get("count"), total)
        self.assertEqual(
            self.index_json.get("stats", {}).get("v2_architecture_blueprints"),
            total,
        )
        self.assertIn(f"all {total} original", self.llms_txt)
        self.assertIn(f"the {total} architecture blueprints", self.llms_txt)
        self.assertIn(f"Visual Architecture Blueprints ({total} Original Diagrams)", self.llms_full_txt)
        self.assertIn(f"**{total} Nubenetes vector SVG blueprints**", self.blueprints_md)
        self.assertEqual(self.blueprints_md.count('<article class="nb-bp-card"'), total)

        overrides_path = os.path.join(REPO_ROOT, "docs", "overrides", "main.html")
        with open(overrides_path, "r", encoding="utf-8") as f:
            overrides_html = f.read()
        self.assertIn('popovertarget="nb-pop-blueprints"', overrides_html)
        self.assertIn(f"Architecture Blueprints ({total})", overrides_html)
        self.assertIn(f"All {total} Blueprints Gallery", overrides_html)

    def test_homepage_start_here_counts_tracks_and_open_folded_balance(self) -> None:
        """Homepage Hero badge, Start-Here counts, Reference strip, and 7 track counts match rendered H3 cards."""
        blueprints = self.blueprints_json["blueprints"]
        total = len(blueprints)
        track_counts = Counter(int(bp["track_number"]) for bp in blueprints)

        self.assertIn(f'<div class="hero-badge-title">{total} Blueprints</div>', self.index_md)
        self.assertIn(f"[{chr(0x1F4D0)} {total} Architecture Blueprints](blueprints.md)", self.index_md)
        self.assertIn(f"**{total} original, vendor-neutral visual architecture blueprints**", self.index_md)
        self.assertIn(f"filter all `{total}` vector diagrams", self.index_md)
        self.assertIn(f"any of the `{total}` individual blueprints", self.index_md)

        m_open = re.search(
            r"showcasing\s+\*\*(\d+)\s+homepage highlights\*\*\s+\(\*\*(\d+)\s+flagship panoramas open by default\*\*,\s+\*\*(\d+)\s+foundational track anchors folded on demand\*\*\)",
            self.index_md,
        )
        self.assertIsNotNone(m_open, "Start Here homepage showcase / open / folded summary count line is missing")
        guide_home_total = int(m_open.group(1))
        guide_open = int(m_open.group(2))
        guide_folded = int(m_open.group(3))
        self.assertEqual(guide_open + guide_folded, guide_home_total)
        self.assertGreaterEqual(guide_home_total, 18)
        self.assertLessEqual(guide_home_total, 30)
        self.assertLess(guide_home_total, total)

        # Count actual H3 cards and open vs folded cards inside the slimmed homepage tracks band.
        tracks_band = self.index_md.split("## Foundations, Kubernetes and Multi-Cloud Security", 1)[1].split(
            "## The Cloud Native Universe We Track", 1
        )[0]
        h3_blocks = re.split(r"^###\s+", tracks_band, flags=re.MULTILINE)[1:]
        self.assertEqual(len(h3_blocks), guide_home_total)

        actual_open = 0
        for block in h3_blocks:
            has_open_attr = any(re.search(r"\bopen\b", tag) for tag in re.findall(r"<details\b[^>]*>", block))
            has_outside_img = bool(re.search(r"<img\b|!\[", _strip_details_blocks(block)))
            if has_open_attr or has_outside_img:
                actual_open += 1

        self.assertEqual(actual_open, guide_open)
        self.assertEqual(guide_home_total - actual_open, guide_folded)
        self.assertEqual(sum(1 for bp in blueprints if bp.get("on_homepage")), guide_home_total)
        self.assertTrue(all(bp.get("on_homepage") for bp in blueprints if bp["is_flagship_open"]))

        # Verify applied stack-specific blueprints stay in /blueprints/ and out of homepage H3 cards.
        for applied_sub in (
            "Self-Service Azure Platform Engineering Lab",
            "Azure DevOps Dual-Pipeline CI and CD",
        ):
            bp_match = [bp for bp in blueprints if applied_sub.lower() in bp["title"].lower()]
            self.assertEqual(len(bp_match), 1)
            self.assertFalse(bp_match[0]["on_homepage"])
            self.assertIn(bp_match[0]["anchor"], self.blueprints_md)
            self.assertNotIn(f"### {bp_match[0]['title']}", self.index_md)

        # Verify per-track /blueprints/?track=N bridge CTAs exist on slimmed tracks and quicknav lists all 8 tracks.
        self.assertEqual(len(track_counts), 8)
        for tnum, cnt in sorted(track_counts.items()):
            self.assertGreaterEqual(cnt, 8, f"Track {tnum} too small ({cnt})")
            self.assertLessEqual(cnt, 20, f"Track {tnum} exceeds balance cap ({cnt})")
            if cnt > sum(1 for bp in blueprints if bp["track_number"] == tnum and bp.get("on_homepage")):
                self.assertIn(f'/blueprints/?track={tnum}', tracks_band)

        overrides_path = os.path.join(REPO_ROOT, "docs", "overrides", "main.html")
        with open(overrides_path, "r", encoding="utf-8") as f:
            overrides_html = f.read()
        for tnum in range(1, 9):
            self.assertIn(f'/blueprints/?track={tnum}', overrides_html)

        # Verify Start-Here 2x4 track cards match actual per-track counts and list all blueprints.
        start_here = self.index_md.split("## Visual Architecture Blueprints: Start Here and Track Guide", 1)[1].split(
            "## Foundations, Kubernetes and Multi-Cloud Security", 1
        )[0]
        listed_tracks = re.findall(
            r'<article class="nb-start-track" data-start-track="(\d+)">.*?'
            r'<a class="nb-start-track__title" href="#([^"]+)">([^<]+)</a>.*?'
            r'data-start-track-count="\d+">(\d+)\s+blueprints</span>',
            start_here,
            re.DOTALL,
        )
        self.assertEqual(len(listed_tracks), len(track_counts))
        index_slugs = _extract_heading_slugs(self.index_md)
        listed_sum = 0
        for idx_str, anchor, _label, count_str in listed_tracks:
            track_num = int(idx_str)
            track_cnt = int(count_str)
            self.assertIn(anchor, index_slugs, f"Track {track_num} anchor #{anchor} missing from index.md")
            self.assertEqual(track_cnt, track_counts[track_num], f"Track {track_num} count mismatch")
            listed_sum += track_cnt
        self.assertEqual(listed_sum, total)

        # Ensure every blueprint appears as a clickable <li> link inside track drawers, with no h2/h3/h4 tags.
        drawer_blocks = re.findall(
            r'<details class="nb-start-track__details">(.*?)</details>',
            start_here,
            re.DOTALL,
        )
        self.assertEqual(len(drawer_blocks), len(track_counts))
        drawer_li_count = sum(len(re.findall(r'<li><a href="[^"]+">', blk)) for blk in drawer_blocks)
        self.assertEqual(drawer_li_count, total)
        tracks_wrap = start_here.split('<div class="nb-start-tracks-wrap"', 1)[1].split('<div class="nb-role-paths"', 1)[0]
        role_paths = start_here.split('<div class="nb-role-paths"', 1)[1].split('*Navigation Tip:*', 1)[0]
        self.assertIsNone(re.search(r"<h[2-4]\b", tracks_wrap + role_paths, re.IGNORECASE))

        # Verify dynamic Quick Decision Matrix count matches actual table rows.
        m_dm = re.search(r"Quick Decision Matrix:.*?\((\d+)\s+Real Scenarios\)", start_here)
        self.assertIsNotNone(m_dm, "Quick Decision Matrix dynamic scenario count missing")
        dm_rows = len(re.findall(r"(?m)^\| \*\*", start_here.split("Quick Decision Matrix:", 1)[1]))
        self.assertEqual(int(m_dm.group(1)), dm_rows)

    def test_start_here_and_decision_matrix_anchors_resolve(self) -> None:
        """Every internal #anchor and cross-page /<slug>/#<frag> link (MD or HTML) in Start Here resolves."""
        start_here = self.index_md.split("## Visual Architecture Blueprints: Start Here and Track Guide", 1)[1].split(
            "## Foundations, Kubernetes and Multi-Cloud Security", 1
        )[0]
        index_slugs = _extract_heading_slugs(self.index_md)
        internal_refs = [m.group(1) for m in re.finditer(r"\]\(#([^)\s]+)\)", start_here)]
        internal_refs.extend(m.group(1) for m in re.finditer(r'href="#([^"\s]+)"', start_here))
        broken = [ref for ref in internal_refs if ref not in index_slugs]
        self.assertEqual(broken, [], f"Broken internal Start-Here / Decision Matrix anchors: {broken}")

        page_slugs_cache: dict[str, set[str]] = {}
        broken_cross: list[str] = []
        cross_refs = [(m.group(1), m.group(2)) for m in re.finditer(r"\]\(/([A-Za-z0-9_-]+)/#([^)\s]+)\)", start_here)]
        cross_refs.extend(
            (m.group(1), m.group(2)) for m in re.finditer(r'href="/([A-Za-z0-9_-]+)/#([^"\s]+)"', start_here)
        )
        for slug, frag in cross_refs:
            md_path = os.path.join(V2_DIR, f"{slug}.md")
            if not os.path.isfile(md_path):
                broken_cross.append(f"/{slug}/#{frag} (missing page)")
                continue
            if md_path not in page_slugs_cache:
                with open(md_path, "r", encoding="utf-8") as f:
                    page_slugs_cache[md_path] = _extract_heading_slugs(f.read())
            if frag not in page_slugs_cache[md_path]:
                broken_cross.append(f"/{slug}/#{frag} (missing anchor)")
        self.assertEqual(broken_cross, [], f"Broken cross-page Start-Here / Decision Matrix anchors: {broken_cross}")

    def test_all_catalog_svgs_exist_and_parse_and_deep_dives_resolve(self) -> None:
        """Every blueprint in api/blueprints.json points to a valid XML SVG under docs/images and an existing V2 page."""
        page_slugs_cache: dict[str, set[str]] = {}

        for bp in self.blueprints_json["blueprints"]:
            svg_rel = bp["primary_svg"].lstrip("/")
            if svg_rel.startswith("images/"):
                svg_rel = svg_rel[len("images/"):]
            svg_path = os.path.join(IMAGES_DIR, svg_rel)
            self.assertTrue(os.path.isfile(svg_path), f"Missing SVG for {bp['id']}: {svg_path}")
            ET.parse(svg_path)

            deep_dive = bp["deep_dive_url"].strip()
            path_part, _, frag = deep_dive.partition("#")
            slug = path_part.strip("/")
            self.assertTrue(slug, f"Expected non-empty category slug in deep_dive_url for {bp['id']}: {deep_dive}")
            md_path = os.path.join(V2_DIR, f"{slug}.md")
            self.assertTrue(os.path.isfile(md_path), f"Missing V2 hub page for {bp['id']}: {md_path}")
            if frag:
                if md_path not in page_slugs_cache:
                    with open(md_path, "r", encoding="utf-8") as f:
                        page_slugs_cache[md_path] = _extract_heading_slugs(f.read())
                self.assertIn(frag, page_slugs_cache[md_path], f"Broken deep-dive anchor #{frag} in {slug}.md for {bp['id']}")

    def test_blueprint_classifier_precision_and_category_metadata(self) -> None:
        """Word-boundary classifier eliminates substring leaks and provides category metadata & open parity."""
        blueprints = self.blueprints_json["blueprints"]
        by_title_sub = {bp["title"]: bp for bp in blueprints}

        def find_bp(substr: str) -> dict:
            for title, bp in by_title_sub.items():
                if substr.lower() in title.lower():
                    return bp
            raise AssertionError(f"Blueprint matching {substr!r} not found")

        for bp in blueprints:
            self.assertTrue(bp.get("category_slug"), f"Missing category_slug on {bp['id']}")
            self.assertTrue(bp.get("category_title"), f"Missing category_title on {bp['id']}")

        m_open = re.search(r"\*\*(\d+)\s+flagship panoramas open by default\*\*", self.index_md)
        self.assertIsNotNone(m_open)
        self.assertEqual(sum(1 for bp in blueprints if bp["is_flagship_open"]), int(m_open.group(1)))

        ai_count = sum(1 for bp in blueprints if "AI & MLOps" in bp["roles"])
        self.assertGreaterEqual(ai_count, 35)
        self.assertLessEqual(ai_count, 60)

        # Pure Kubernetes / Docker / Observability blueprints must not receive false-positive AI & MLOps tags
        for substr in (
            "Docker and Kubernetes",
            "Complete Kubernetes Pod Lifecycle",
            "Container Stop Signals",
            "OpenTelemetry Collector Architecture",
        ):
            self.assertNotIn("AI & MLOps", find_bp(substr)["roles"], f"False AI & MLOps tag on {substr}")

        # Substring & prose-mention leak guards across audited catalog
        self.assertNotIn("Azure", find_bp("NVIDIA Garak")["clouds"])
        self.assertNotIn("AWS", find_bp("Gemini Cloud Assist")["clouds"])
        for substr in ("Post-Scrum", "Beyond Culture Fit", "Silent Talent Attrition"):
            self.assertNotIn("EU Sovereign & On-Prem", find_bp(substr)["clouds"], f"False EU DORA tag on {substr}")

        self.assertEqual(find_bp("HPA vs. VPA vs. Cluster Autoscaler")["clouds"], ["Kubernetes & CNCF"])
        agc_clouds = find_bp("Azure Application Gateway for Containers")["clouds"]
        self.assertNotIn("AWS", agc_clouds)
        self.assertNotIn("GCP", agc_clouds)
        self.assertIn("Azure", agc_clouds)
        self.assertIn("Kubernetes & CNCF", agc_clouds)

        p2p_bp = find_bp("Cloud-Managed vs. Local-First")
        self.assertNotIn("GCP", p2p_bp["clouds"])
        self.assertIn("https://github.com/Trac-Systems/agent-hub", p2p_bp["repo_urls"])
        self.assertIn("https://github.com/Trac-Systems/intercom", p2p_bp["repo_urls"])

        self.assertNotIn("AWS", find_bp("Post-Scrum Methodologies")["clouds"])
        self.assertNotIn("AI & MLOps", find_bp("Beyond Culture Fit")["roles"])

        capi_rke2_bp = find_bp("Declarative On-Premises Kubernetes Fleet Management")
        self.assertTrue(capi_rke2_bp["deep_dive_url"].startswith("/rancher/#"))
        self.assertIn("https://github.com/kubernetes-sigs/cluster-api", capi_rke2_bp["repo_urls"])
        self.assertIn("https://github.com/rancher/cluster-api-provider-rke2", capi_rke2_bp["repo_urls"])
        self.assertIn("EU Sovereign & On-Prem", capi_rke2_bp["clouds"])
        self.assertIn("Kubernetes & CNCF", capi_rke2_bp["clouds"])

        sf_clouds = find_bp("Snowflake AI Data Cloud")["clouds"]
        for c in ("AWS", "Azure", "GCP"):
            self.assertIn(c, sf_clouds)

        devops_2030_roles = set(find_bp("DevOps 2030 Strategic Blueprint")["roles"])
        self.assertEqual(
            devops_2030_roles,
            {"Platform & IaC", "Kubernetes & SRE", "AI & MLOps", "Security & Governance", "FinOps & Strategy"},
        )

    def test_all_blueprint_svgs_have_tight_vertical_bounds_and_zero_letterbox_css(self) -> None:
        """All catalog SVGs keep tight vertical padding, CSS uses aspect-ratio: auto, and embeds match viewBox 1:1."""
        # 1. CSS anti-letterboxing invariant on shared image classes.
        css_path = os.path.join(REPO_ROOT, "docs", "static", "v2_elite.css")
        with open(css_path, "r", encoding="utf-8") as f:
            css_txt = f.read()
        for sel in (r"\.devops-stack-image\s*\{([^}]+)\}", r"\.devops-stack-image--agentic-9l\s*\{([^}]+)\}"):
            m = re.search(sel, css_txt)
            self.assertIsNotNone(m, f"Missing CSS rule matching {sel}")
            block = m.group(1)
            self.assertIn("aspect-ratio: auto;", block, f"CSS rule {sel} must preserve aspect-ratio: auto;")
            self.assertNotIn("1164 / 1216", block, f"CSS rule {sel} must not hardcode portrait 1164 / 1216")
            self.assertNotIn("1600 / 1020", block, f"CSS rule {sel} must not hardcode mismatched 1600 / 1020")

        # 2. Tight vertical canvas bounds across all catalog SVGs.
        all_svgs = sorted({
            u.rsplit("/", 1)[-1]
            for bp in self.blueprints_json["blueprints"]
            for u in bp["svg_urls"]
        })
        self.assertGreaterEqual(len(all_svgs), 120)
        padded_svgs: list[tuple[str, float, float]] = []
        for fname in all_svgs:
            svg_path = os.path.join(IMAGES_DIR, fname)
            bounds = _measure_svg_vertical_padding(svg_path)
            self.assertIsNotNone(bounds, f"SVG missing valid 4-value viewBox: {fname}")
            _vb_w, _vb_h, top_pad, bot_pad = bounds
            if top_pad > 65.0 or bot_pad > 80.0:
                padded_svgs.append((fname, round(top_pad, 1), round(bot_pad, 1)))
        self.assertEqual(padded_svgs, [], f"SVGs with excessive empty vertical canvas padding: {padded_svgs}")

        # 3. 1:1 viewBox intrinsic width/height attributes across gallery and Markdown diagram embeds.
        dims = get_svg_intrinsic_dimensions(IMAGES_DIR)
        missing_gallery_wh: list[str] = []
        for m in re.finditer(r'<img\b[^>]*src="/images/([^"]+\.svg)"[^>]*>', self.blueprints_md):
            tag, fname = m.group(0), m.group(1)
            wh = dims.get(fname)
            self.assertIsNotNone(wh, f"Missing intrinsic dimensions for gallery SVG {fname}")
            w, h = wh
            if f'width="{w}"' not in tag or f'height="{h}"' not in tag:
                missing_gallery_wh.append(fname)
        self.assertEqual(missing_gallery_wh, [], f"Gallery SVG <img> tags missing viewBox width/height: {missing_gallery_wh}")

        md_img_re = re.compile(r"!\[[^\]]*\]\((?:/?images/)([A-Za-z0-9_.-]+\.svg)\)(?:\{:\s*([^}]*?)\s*\})?")
        pages = {"index.md"} | {
            bp["deep_dive_url"].partition("#")[0].strip("/") + ".md"
            for bp in self.blueprints_json["blueprints"]
        }
        missing_md_wh: list[tuple[str, str, str]] = []
        for rel_page in sorted(pages):
            with open(os.path.join(V2_DIR, rel_page), "r", encoding="utf-8") as f:
                page_txt = f.read()
            for m in md_img_re.finditer(page_txt):
                fname, attrs = m.group(1), m.group(2) or ""
                wh = dims.get(fname)
                if not wh or wh[0] < 400:
                    continue
                w, h = wh
                if f'width="{w}"' not in attrs or f'height="{h}"' not in attrs:
                    missing_md_wh.append((rel_page, fname, attrs))
        self.assertEqual(missing_md_wh, [], f"Markdown diagram SVG embeds missing viewBox width/height: {missing_md_wh}")

    def test_no_linkedin_post_or_shortener_urls_across_all_blueprints(self) -> None:
        """All blueprint sources, SVGs, gallery, API JSON, and llms manifests exclude social-post and shortener URLs."""
        rx = re.compile(
            r"lnkd\.in|licdn\.com|linkedin\.com/(?:posts|feed|safety/go|pulse|search)|HASH_TAG_FROM_FEED",
            re.IGNORECASE,
        )
        violations: list[str] = []

        # Scan blueprint source modules and rendered portal outputs
        with open(os.path.join(REPO_ROOT, "src/cloud_landing_zone_blueprints.py"), encoding="utf-8") as fh:
            facade_txt = fh.read()
        targets: list[tuple[str, str]] = [
            ("src/cloud_landing_zone_blueprints.py", facade_txt),
            ("v2-docs/blueprints.md", self.blueprints_md),
            ("v2-docs/index.md", self.index_md),
            ("v2-docs/api/blueprints.json", json.dumps(self.blueprints_json)),
            ("v2-docs/llms.txt", self.llms_txt),
            ("v2-docs/llms-full.txt", self.llms_full_txt),
        ]
        bp_data_dir = os.path.join(REPO_ROOT, "src", "blueprints_data")
        if os.path.isdir(bp_data_dir):
            for fname in sorted(os.listdir(bp_data_dir)):
                if fname.endswith(".py"):
                    rel_mod = f"src/blueprints_data/{fname}"
                    with open(os.path.join(bp_data_dir, fname), encoding="utf-8") as fh:
                        targets.append((rel_mod, fh.read()))
        with open(os.path.join(REPO_ROOT, "src/v2_optimizer.py"), encoding="utf-8") as fh:
            v2_opt_txt = fh.read()
        if "## Visual Architecture Blueprints: Start Here and Track Guide" in v2_opt_txt and "## The Cloud Native Universe We Track" in v2_opt_txt:
            bp_band = v2_opt_txt.split("## Visual Architecture Blueprints: Start Here and Track Guide", 1)[1].split(
                "## The Cloud Native Universe We Track", 1
            )[0]
            targets.append(("src/v2_optimizer.py[blueprints]", bp_band))

        for label, content in targets:
            for m in rx.finditer(content):
                violations.append(f"{label}: {m.group(0)}")

        all_svgs = sorted({
            u.rsplit("/", 1)[-1]
            for bp in self.blueprints_json["blueprints"]
            for u in bp["svg_urls"]
        })
        for fname in all_svgs:
            with open(os.path.join(IMAGES_DIR, fname), "r", encoding="utf-8") as f:
                svg_txt = f.read()
            for m in rx.finditer(svg_txt):
                violations.append(f"docs/images/{fname}: {m.group(0)}")

        self.assertEqual(violations, [], f"Social-post or shortener URLs found in blueprint assets: {violations}")

    def test_blueprints_right_sidebar_taxonomy_tree_synced(self) -> None:
        """v2-docs/blueprints.md ships a complete 2-level Track -> Category Hubs tree matching api/blueprints.json."""
        total = self.blueprints_json["count"]
        self.assertIn('id="nb-bp-toc"', self.blueprints_md)
        self.assertIn('id="nb-bp-toc-total"', self.blueprints_md)
        self.assertIn('id="nb-bp-toc-expand"', self.blueprints_md)
        self.assertIn('id="nb-bp-toc-reset"', self.blueprints_md)

        for tnum in range(1, 9):
            self.assertIn(f'id="track-{tnum}" class="nb-bp-track-section" data-track-section="{tnum}" tabindex="-1"', self.blueprints_md)
            self.assertIn(f'data-bp-toc-track="{tnum}"', self.blueprints_md)
            self.assertIn(f'data-bp-toc-toggle="{tnum}"', self.blueprints_md)

        nested_counts = [int(m) for m in re.findall(r'data-toc-cat-count="\d+:[^"]+">(\d+)<', self.blueprints_md)]
        self.assertEqual(sum(nested_counts), total, f"Nested sidebar hub counts sum {sum(nested_counts)} != {total}")

        expected_cats = {bp["category_slug"] for bp in self.blueprints_json["blueprints"]}
        global_cats = set(re.findall(r'data-bp-toc-global-cat="([^"]+)"', self.blueprints_md))
        self.assertEqual(global_cats, expected_cats, f"Sidebar global hubs mismatch: {global_cats ^ expected_cats}")


if __name__ == "__main__":
    unittest.main()
