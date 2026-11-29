"""Automated invariants for 'From Prompts to MCP Agents: The AI Engineering Big Picture' SVG and V2 pages."""

import math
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


class TestAIBigPicture(unittest.TestCase):
    def test_svg_in_sync_and_covers_core_ai_pillars(self):
        from src.ai_big_picture_generator import (
            DEFAULT_SVG_OUT,
            LAYERS,
            build_ai_big_picture_section,
            render_ai_big_picture_svg,
        )

        expected_svg = render_ai_big_picture_svg()
        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            actual_svg = f.read()

        self.assertEqual(
            actual_svg,
            expected_svg,
            "docs/images/ai-big-picture.svg is stale; regenerate via python3 -m src.ai_big_picture_generator",
        )

        section_md = build_ai_big_picture_section()
        for layer in LAYERS:
            self.assertIn(html_safe := layer["name"].replace("&", "&amp;"), actual_svg)
            self.assertIn(layer["name"], section_md)
            self.assertTrue(html_safe)
        self.assertIn("MCP", actual_svg)
        self.assertIn("AI &amp; K8s Platform", actual_svg)
        self.assertIn("K8s AI Platforms", actual_svg)
        self.assertIn("The AI Engineering Big Picture", actual_svg)

    def test_svg_wcag_contrast_and_geometry_non_overlap(self):
        from src.ai_big_picture_generator import (
            CANVAS_WIDTH,
            CARD_BG,
            CENTER_Y,
            DEFAULT_SVG_OUT,
            LAYERS,
        )

        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            svg_txt = f.read()

        root = ET.fromstring(svg_txt)
        ns = "{http://www.w3.org/2000/svg}"
        layer_by_id = {layer["id"]: layer for layer in LAYERS}

        # 1. Pills must not overlap horizontally, sit inside canvas, and stay inside their ring
        pills = [r for r in root.findall(f".//{ns}rect") if r.attrib.get("data-role") == "layer-pill"]
        self.assertEqual(len(pills), 5)
        bounds = sorted(
            (float(p.attrib["x"]), float(p.attrib["x"]) + float(p.attrib["width"]))
            for p in pills
        )
        for (_, right_a), (left_b, _) in zip(bounds, bounds[1:]):
            self.assertGreater(left_b - right_a, 20.0, f"Adjacent layer pills too close: {right_a} vs {left_b}")
        self.assertGreater(bounds[0][0], 0.0)
        self.assertLess(bounds[-1][1], CANVAS_WIDTH)

        # 2. Sector labels must remain spaced apart and strictly inside their circle boundary
        sector_labels = [t for t in root.findall(f".//{ns}text") if t.attrib.get("data-role") == "sector-label"]
        self.assertGreaterEqual(len(sector_labels), 30)
        coords = []
        for lbl in sector_labels:
            lx = float(lbl.attrib["x"])
            ly = float(lbl.attrib["y"])
            layer = layer_by_id[lbl.attrib["data-layer"]]
            dist = math.hypot(lx - layer["cx"], ly - CENTER_Y)
            self.assertLess(
                dist,
                layer["r"] - 14.0,
                f"Label in {layer['id']} too close to circle perimeter: dist={dist:.1f}, r={layer['r']}",
            )
            coords.append((lx, ly, layer["id"]))

        for i in range(len(coords)):
            for j in range(i + 1, len(coords)):
                d = math.hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1])
                self.assertGreaterEqual(
                    d,
                    42.0,
                    f"Sector labels too close ({d:.1f}px): {coords[i]} vs {coords[j]}",
                )

        # 3. WCAG AA contrast (>= 4.5:1) for all text and tspan elements against their surface
        for t in root.findall(f".//{ns}text"):
            role = t.attrib.get("data-role", "")
            layer_id = t.attrib.get("data-layer", "")
            fill = t.attrib.get("fill", "")
            self.assertTrue(fill.startswith("#") and len(fill) == 7, f"Expected 6-digit hex fill, got {fill!r}")
            if role == "layer-title":
                bg = layer_by_id[layer_id]["pill_bg"]
            elif layer_id in layer_by_id:
                bg = layer_by_id[layer_id]["fill"]
            else:
                bg = CARD_BG
            ratio = _contrast_ratio(fill, bg)
            self.assertGreaterEqual(
                ratio,
                4.5,
                f"Contrast ratio too low ({ratio:.2f}) for role={role!r} fill={fill} on bg={bg}",
            )
            for tspan in t.findall(f"{ns}tspan"):
                span_fill = tspan.attrib.get("fill")
                if span_fill:
                    span_ratio = _contrast_ratio(span_fill, bg)
                    self.assertGreaterEqual(span_ratio, 4.5)

    def test_v2_index_order_and_ai_hub_pages(self):
        from src.ai_big_picture_generator import build_ai_big_picture_section

        md_snippet = build_ai_big_picture_section(heading_level="##", include_anchor_note=True)
        rendered_html = markdown.markdown(md_snippet, extensions=["admonition", "md_in_html", "attr_list"])
        self.assertIn("<ul", rendered_html)
        self.assertIn("<li", rendered_html)
        self.assertIn('class="devops-stack-image"', rendered_html)
        self.assertIn('class="devops-stack-link"', rendered_html)
        self.assertIn('target="_blank"', rendered_html)
        self.assertIn("Layer-by-Layer AI Production Breakdown", rendered_html)
        self.assertLess(
            rendered_html.index("devops-stack-visual"),
            rendered_html.index("devops-stack-guide"),
            "Image must render above the bullet-point breakdown",
        )
        toolbar_html = rendered_html.split("devops-stack-toolbar", 1)[1].split("devops-stack-guide", 1)[0]
        self.assertIn('<span class="devops-stack-badge">', toolbar_html)
        self.assertNotIn("<pre>", toolbar_html)

        # Verify every referenced .md target and SVG image actually exists in v2-docs/
        for target in re.findall(r"\]\(([^)]+\.(?:md|svg))\)", md_snippet):
            self.assertTrue(
                os.path.exists(os.path.join(REPO_ROOT, "v2-docs", target)),
                f"Linked V2 target v2-docs/{target} does not exist",
            )

        for rel in ("v2-docs/index.md", "v2-docs/ai-agents-mcp.md", "v2-docs/ai.md", "v2-docs/ai-engineering.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("images/ai-big-picture.svg", txt, f"{rel} missing AI Big Picture SVG embed")
            self.assertIn("The AI Engineering Big Picture: From Prompts to MCP Agents", txt, f"{rel} missing heading")
            self.assertIn("AI & MCP Agents", txt, f"{rel} missing AI & MCP Agents layer bullet")
            self.assertIn("AI & K8s Platform", txt, f"{rel} missing AI & K8s Platform layer bullet")
            for h in re.findall(r"^#{1,6}\s+(.+)$", txt, re.MULTILINE):
                if "AI Engineering Big Picture" in h or "Layer-by-Layer" in h:
                    self.assertNotIn("&", h)

        # Verify homepage ordering: DevOps Big Picture -> AI Engineering Big Picture -> Cloud Native Universe
        with open(os.path.join(REPO_ROOT, "v2-docs/index.md"), "r", encoding="utf-8") as f:
            index_txt = f.read()
        devops_pos = index_txt.index("## The DevOps Big Picture: From ls to kubectl")
        ai_pos = index_txt.index("## The AI Engineering Big Picture: From Prompts to MCP Agents")
        mosaic_pos = index_txt.index("## The Cloud Native Universe We Track")
        self.assertLess(devops_pos, ai_pos, "AI Big Picture must appear right after DevOps Big Picture")
        self.assertLess(ai_pos, mosaic_pos, "AI Big Picture must appear before Cloud Native Universe mosaic")


if __name__ == "__main__":
    unittest.main()
