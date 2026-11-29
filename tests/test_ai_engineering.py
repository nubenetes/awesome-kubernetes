"""Automated invariants for AI Engineering dynamic chart generation, readability, and child pages."""

import json
import os
import re
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _hex_to_rgb(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _relative_luminance(hex_color: str) -> float:
    def _chan(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = _hex_to_rgb(hex_color)
    return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b)


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


class TestAIEngineeringHub(unittest.TestCase):
    def test_svg_chart_in_sync_with_yaml_and_responds_to_data_changes(self):
        from src.ai_engineering_generator import (
            DEFAULT_SVG_OUT,
            generate_skills_table_md,
            load_skills_data,
            render_skills_svg,
        )

        data = load_skills_data()
        expected_svg = render_skills_svg(data)
        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            actual_svg = f.read()

        self.assertEqual(
            actual_svg,
            expected_svg,
            "docs/images/ai-engineering-skills-2026.svg is stale; regenerate via python3 -m src.ai_engineering_generator",
        )

        # Verify dynamic regeneration adapts cleanly when data changes
        mutated = json.loads(json.dumps(data))
        mutated["skills"][0]["share"] = 71.2
        mutated["skills"].append({"rank": 19, "name": "Evaluation Harnesses", "share": 9.8, "pillar": "prod"})
        mutated["skills"].append({"rank": 20, "name": "MCP Protocols", "share": 9.1, "pillar": "app"})
        mutated_svg = render_skills_svg(mutated)
        self.assertIn("71.2%", mutated_svg)
        self.assertIn("Evaluation Harnesses", mutated_svg)
        self.assertIn("MCP Protocols", mutated_svg)

        root_orig = ET.fromstring(expected_svg)
        root_mut = ET.fromstring(mutated_svg)
        h_orig = int(root_orig.attrib["viewBox"].split()[3])
        h_mut = int(root_mut.attrib["viewBox"].split()[3])
        self.assertGreater(h_mut, h_orig, "SVG height must expand dynamically when new skills are added")

        table_md = generate_skills_table_md(mutated)
        self.assertIn("71.2%", table_md)
        self.assertIn("Evaluation Harnesses", table_md)

    def test_svg_chart_readability_non_overlap_and_wcag_contrast(self):
        from src.ai_engineering_generator import DEFAULT_SVG_OUT, load_skills_data

        data = load_skills_data()
        expected_skills = data["skills"]
        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            svg_txt = f.read()

        root = ET.fromstring(svg_txt)
        vb_parts = [float(x) for x in root.attrib["viewBox"].split()]
        vb_width, vb_height = vb_parts[2], vb_parts[3]
        self.assertGreater(vb_width, 800)
        self.assertGreater(vb_height, 600)

        ns = "{http://www.w3.org/2000/svg}"
        text_nodes = root.findall(f".//{ns}text")

        skill_labels = [t for t in text_nodes if t.attrib.get("data-role") == "skill-label"]
        skill_pcts = [t for t in text_nodes if t.attrib.get("data-role") == "skill-pct"]
        axis_ticks = [t for t in text_nodes if t.attrib.get("data-role") == "axis-tick"]
        bars = [r for r in root.findall(f".//{ns}rect") if r.attrib.get("data-role") == "skill-bar"]

        self.assertEqual(len(skill_labels), len(expected_skills))
        self.assertEqual(len(skill_pcts), len(expected_skills))
        self.assertEqual(len(bars), len(expected_skills))

        rendered_names = [t.text for t in skill_labels]
        for s in expected_skills:
            self.assertIn(s["name"], rendered_names, f"Full skill name {s['name']} missing from SVG")

        # 1. Row vertical separation (>= 24px) prevents vertical text collisions
        y_coords = [float(t.attrib["y"]) for t in skill_labels]
        for y1, y2 in zip(y_coords, y_coords[1:]):
            self.assertGreaterEqual(y2 - y1, 24.0, f"Skill labels too close vertically: {y1} vs {y2}")

        # 2. Axis ticks horizontal separation (>= 60px) prevents horizontal label collisions
        tick_xs = [float(t.attrib["x"]) for t in axis_ticks]
        for x1, x2 in zip(tick_xs, tick_xs[1:]):
            self.assertGreaterEqual(x2 - x1, 60.0, f"X-axis ticks too close horizontally: {x1} vs {x2}")

        # 3. Bar widths monotonically non-increasing and pct labels fit cleanly before badge column (x=894)
        bar_widths = [float(b.attrib["width"]) for b in bars]
        for w1, w2 in zip(bar_widths, bar_widths[1:]):
            self.assertGreaterEqual(w1, w2, "Bars must be ordered monotonically descending")
        for p in skill_pcts:
            px = float(p.attrib["x"])
            self.assertLess(px + 48.0, 894.0, f"Percentage label at x={px} risks colliding with pillar badge")

        # 4. WCAG AA contrast (>= 4.5:1) against dark card backgrounds (#0f172a / #131c31 / #1e293b)
        for t in text_nodes:
            fill = t.attrib.get("fill", "")
            self.assertTrue(fill.startswith("#") and len(fill) == 7, f"Text fill must be explicit 6-digit hex: {fill!r}")
            for bg in ("#0f172a", "#131c31", "#1e293b"):
                ratio = _contrast_ratio(fill, bg)
                self.assertGreaterEqual(
                    ratio,
                    4.5,
                    f"Low-contrast text {t.text!r} ({fill} on {bg}) ratio={ratio:.2f} < 4.5",
                )

    def test_no_unreadable_xychart_beta_in_ai_engineering_pages(self):
        for rel in ("docs/ai-engineering.md", "v2-docs/ai-engineering.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertNotIn("xychart-beta", txt, f"Overlapping xychart-beta must not be used in {rel}")
            self.assertIn("images/ai-engineering-skills-2026.svg", txt, f"{rel} must embed the dynamic SVG chart")

    def test_ai_engineering_pillar_and_child_pages_registered_and_linked(self):
        from markdown.extensions.toc import slugify
        from src.ai_engineering_blueprint import get_ai_engineering_blueprints
        from src.ai_engineering_generator import load_skills_data
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine

        slugs = [
            "ai-engineering",
            "ai-eng-core-stack",
            "ai-eng-app-frameworks",
            "ai-eng-infra-cloud",
            "ai-eng-prod-evals",
        ]
        blueprints = get_ai_engineering_blueprints()

        with open(os.path.join(REPO_ROOT, "mkdocs.yml"), "r", encoding="utf-8") as f:
            v1_mkdocs = f.read()
        with open(os.path.join(REPO_ROOT, "v2-mkdocs.yml"), "r", encoding="utf-8") as f:
            v2_mkdocs = f.read()
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            overrides_html = f.read()
        with open(os.path.join(REPO_ROOT, "v2-docs/api/index.json"), "r", encoding="utf-8") as f:
            api_catalog = json.load(f)
        api_slugs = {c["slug"] for c in api_catalog.get("categories", [])}

        for slug in slugs:
            fname = f"{slug}.md"
            self.assertIn(slug, NUBENETES_CATEGORIES)
            self.assertIn(slug, DISPLAY_NAMES)
            self.assertIn(slug, FAST_DIMS["AI"])
            self.assertIn(slug, NewsDigestEngine.DIGEST_CATEGORIES["AI & Agents"])
            self.assertIn(fname, blueprints)
            self.assertIn(fname, v1_mkdocs)
            self.assertIn(fname, v2_mkdocs)
            self.assertIn(f"/{slug}/", overrides_html)
            self.assertIn(slug, api_slugs)
            self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "docs", fname)), f"Missing docs/{fname}")
            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            self.assertTrue(os.path.exists(v2_path), f"Missing v2-docs/{fname}")

            with open(v2_path, "r", encoding="utf-8") as f:
                v2_txt = f.read()
            self.assertIn('<div class="eu-hub-grid"', v2_txt, f"Expected clickable button grid in {v2_path}")

            body = blueprints[fname]
            headings = re.findall(r"^#{1,6}\s+(.+)$", body, re.MULTILINE)
            heading_slugs = {slugify(h.strip(), "-") for h in headings}
            for anchor in re.findall(r'(?:\]\(#|href="#)([^")\s]+)', body):
                self.assertIn(anchor, heading_slugs, f"Broken anchor #{anchor} in {fname}")

        with open(os.path.join(REPO_ROOT, "v2-docs/ai-engineering.md"), "r", encoding="utf-8") as f:
            parent_v2 = f.read()
        for child_slug in slugs[1:]:
            self.assertIn(f'href="/{child_slug}/"', parent_v2)

        with open(os.path.join(REPO_ROOT, "v2-docs/index.md"), "r", encoding="utf-8") as f:
            index_v2 = f.read()
        self.assertIn('href="/ai-engineering/"', index_v2, "Explore the Ecosystem on V2 index must include /ai-engineering/")

        # Ensure V1 and V2 tables mirror all percentages from data/ai_engineering_skills.yaml
        with open(os.path.join(REPO_ROOT, "docs/ai-engineering.md"), "r", encoding="utf-8") as f:
            parent_v1 = f.read()
        for skill in load_skills_data()["skills"]:
            pct_str = f"{float(skill['share']):.1f}%"
            self.assertIn(pct_str, parent_v1)
            self.assertIn(pct_str, parent_v2)


if __name__ == "__main__":
    unittest.main()
