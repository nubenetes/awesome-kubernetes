"""Automated invariants for 'LLM Gateway vs API Gateway vs AI Proxy' SVG and V2 pages."""

import os
import re
import unittest
import xml.etree.ElementTree as ET

import markdown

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


class TestAIGateways(unittest.TestCase):
    def test_svg_in_sync_and_complete_without_third_party_handles(self):
        from src.ai_gateways_generator import (
            DEFAULT_SVG_OUT,
            LANES,
            build_ai_gateways_section,
            render_ai_gateways_svg,
        )

        expected_svg = render_ai_gateways_svg()
        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            actual_svg = f.read()

        self.assertEqual(
            actual_svg,
            expected_svg,
            "docs/images/nubenetes_ai_gateways_comparison.svg is stale; regenerate via python3 -m src.ai_gateways_generator",
        )

        section_md = build_ai_gateways_section()
        for forbidden in ("Raju Dandigam", "raju-dandigam"):
            self.assertNotIn(forbidden, actual_svg)
            self.assertNotIn(forbidden, section_md)

        for lane in LANES:
            self.assertIn(lane["title"], actual_svg)
            self.assertIn(lane["title"], section_md)
            for tool in lane["tools"]:
                self.assertIn(tool["name"], actual_svg)
                self.assertIn(tool["name"], section_md)

    def test_svg_wcag_aa_contrast(self):
        from src.ai_gateways_generator import DEFAULT_SVG_OUT, LANES

        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            svg_txt = f.read()

        root = ET.fromstring(svg_txt)
        ns = "{http://www.w3.org/2000/svg}"
        lane_by_id = {lane["id"]: lane for lane in LANES}

        for t in root.findall(f".//{ns}text"):
            fill = t.attrib.get("fill", "")
            self.assertTrue(fill.startswith("#") and len(fill) == 7, f"Expected 6-digit hex fill, got {fill!r}")
            explicit_bg = t.attrib.get("data-bg", "")
            lane_id = t.attrib.get("data-lane", "")
            role = t.attrib.get("data-role", "")
            if explicit_bg:
                bg = explicit_bg
            elif role == "flow-step":
                bg = "#FFFFFF"
            elif lane_id in lane_by_id:
                bg = lane_by_id[lane_id]["lane_bg"]
            else:
                bg = "#F9F8F4"
            ratio = _contrast_ratio(fill, bg)
            self.assertGreaterEqual(
                ratio,
                4.5,
                f"Low contrast ({ratio:.2f}) for role={role!r} lane={lane_id!r} fill={fill} on bg={bg}",
            )

    def test_v2_index_and_api_pages_and_markdown_rendering(self):
        from src.ai_gateways_generator import build_ai_gateways_section

        md_snippet = build_ai_gateways_section(heading_level="##", include_anchor_note=True)
        rendered_html = markdown.markdown(md_snippet, extensions=["admonition", "md_in_html", "attr_list"])
        self.assertIn("<ul", rendered_html)
        self.assertIn("<li", rendered_html)
        self.assertIn('class="devops-stack-image devops-stack-image--ai-gateways"', rendered_html)
        self.assertIn('class="devops-stack-link"', rendered_html)
        self.assertIn('target="_blank"', rendered_html)
        self.assertIn("The 3 Main Types of Gateways", rendered_html)
        self.assertLess(
            rendered_html.index("devops-stack-visual"),
            rendered_html.index("devops-stack-guide"),
            "Diagram must appear above the bullet-point breakdown",
        )
        toolbar_html = rendered_html.split("devops-stack-toolbar", 1)[1].split("devops-stack-guide", 1)[0]
        self.assertIn('<span class="devops-stack-badge">', toolbar_html)
        self.assertNotIn("<pre>", toolbar_html, "Toolbar badge must not render as an indented code block")

        with open(os.path.join(REPO_ROOT, "docs/static/v2_elite.css"), "r", encoding="utf-8") as f:
            css_txt = f.read()
        self.assertIn(".devops-stack-image--ai-gateways", css_txt)
        self.assertIn("aspect-ratio: 1320 / 1360;", css_txt)

        for target in re.findall(r"\]\(([^)]+\.(?:md|svg))\)", md_snippet):
            self.assertTrue(
                os.path.exists(os.path.join(REPO_ROOT, "v2-docs", target)),
                f"Linked V2 target v2-docs/{target} does not exist",
            )

        for rel, expected_heading in (
            ("v2-docs/index.md", "### AI Gateways Compared: LLM Gateway vs API Gateway vs AI Proxy"),
            ("v2-docs/api.md", "## AI Gateways Compared: LLM Gateway vs API Gateway vs AI Proxy"),
        ):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("images/nubenetes_ai_gateways_comparison.svg", txt, f"{rel} missing SVG embed")
            self.assertIn(expected_heading, txt, f"{rel} missing heading")
            section_txt = txt.split(expected_heading, 1)[1].split("\n## ", 1)[0]
            if rel == "v2-docs/index.md":
                self.assertIn('<details class="devops-stack-details"', section_txt)
            else:
                self.assertNotIn("<details", section_txt)
            for h in re.findall(r"^#{1,6}\s+(.+)$", txt, re.MULTILINE):
                if "AI Gateways Compared" in h or "The 3 Main Types of Gateways" in h or "Key Difference" in h:
                    self.assertNotIn("&", h)


if __name__ == "__main__":
    unittest.main()
