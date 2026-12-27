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


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2_DIR = os.path.join(REPO_ROOT, "v2-docs")
IMAGES_DIR = os.path.join(REPO_ROOT, "docs", "images")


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

        # Verify per-track /blueprints/?track=N bridge CTAs exist on slimmed tracks.
        for tnum in range(1, 8):
            if track_counts[tnum] > sum(1 for bp in blueprints if bp["track_number"] == tnum and bp.get("on_homepage")):
                self.assertIn(f'/blueprints/?track={tnum}', tracks_band)

        # Verify Start-Here numbered track items 1..7 match actual per-track counts.
        start_here = self.index_md.split("## Visual Architecture Blueprints: Start Here and Track Guide", 1)[1].split(
            "## Foundations, Kubernetes and Multi-Cloud Security", 1
        )[0]
        listed_tracks = re.findall(r"^(\d+)\.\s+\*\*\[([^\]]+)\]\(#([^)]+)\)\*\*\s+\(`(\d+)`\s+blueprints\)", start_here, re.MULTILINE)
        self.assertEqual(len(listed_tracks), len(track_counts))
        index_slugs = _extract_heading_slugs(self.index_md)
        listed_sum = 0
        for idx_str, _label, anchor, count_str in listed_tracks:
            track_num = int(idx_str)
            track_cnt = int(count_str)
            self.assertIn(anchor, index_slugs, f"Track {track_num} anchor #{anchor} missing from index.md")
            self.assertEqual(track_cnt, track_counts[track_num], f"Track {track_num} count mismatch")
            listed_sum += track_cnt
        self.assertEqual(listed_sum, total)

    def test_start_here_and_decision_matrix_anchors_resolve(self) -> None:
        """Every internal #anchor and cross-page /<slug>/#<frag> link in Start Here and Decision Matrix resolves."""
        start_here = self.index_md.split("## Visual Architecture Blueprints: Start Here and Track Guide", 1)[1].split(
            "## Foundations, Kubernetes and Multi-Cloud Security", 1
        )[0]
        index_slugs = _extract_heading_slugs(self.index_md)
        broken = [m.group(1) for m in re.finditer(r"\]\(#([^)]+)\)", start_here) if m.group(1) not in index_slugs]
        self.assertEqual(broken, [], f"Broken internal Start-Here / Decision Matrix anchors: {broken}")

        page_slugs_cache: dict[str, set[str]] = {}
        broken_cross: list[str] = []
        for m in re.finditer(r"\]\(/([A-Za-z0-9_-]+)/#([^)\s]+)\)", start_here):
            slug, frag = m.group(1), m.group(2)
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

        # Substring cloud/sovereignty leak guards
        self.assertNotIn("Azure", find_bp("NVIDIA Garak")["clouds"])
        self.assertNotIn("AWS", find_bp("Gemini Cloud Assist")["clouds"])
        for substr in ("Post-Scrum", "Beyond Culture Fit", "Silent Talent Attrition"):
            self.assertNotIn("EU Sovereign & On-Prem", find_bp(substr)["clouds"], f"False EU DORA tag on {substr}")

        sf_clouds = find_bp("Snowflake AI Data Cloud")["clouds"]
        for c in ("AWS", "Azure", "GCP"):
            self.assertIn(c, sf_clouds)

        devops_2030_roles = set(find_bp("DevOps 2030 Strategic Blueprint")["roles"])
        self.assertEqual(
            devops_2030_roles,
            {"Platform & IaC", "Kubernetes & SRE", "AI & MLOps", "Security & Governance", "FinOps & Strategy"},
        )


if __name__ == "__main__":
    unittest.main()
