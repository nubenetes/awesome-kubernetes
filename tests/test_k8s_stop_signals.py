"""Automated invariants for 'Kubernetes 1.38 (KEP-4960): Container Stop Signals' SVG and V2 pages."""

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


class TestK8sStopSignals(unittest.TestCase):
    def test_svg_in_sync_yaml_complete_and_vendor_agnostic(self):
        from src.k8s_stop_signals_generator import (
            DEFAULT_SVG_OUT,
            build_k8s_stop_signals_section,
            render_k8s_stop_signals_svg,
        )

        expected_svg = render_k8s_stop_signals_svg()
        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            actual_svg = f.read()

        self.assertEqual(
            actual_svg,
            expected_svg,
            "docs/images/nubenetes_k8s_stop_signals_kep4960.svg is stale; "
            "regenerate via python3 -m src.k8s_stop_signals_generator",
        )

        folded_md = build_k8s_stop_signals_section(folded=True, include_anchor_note=True)
        unfolded_md = build_k8s_stop_signals_section(folded=False, include_anchor_note=False)

        for blob in (actual_svg, folded_md, unfolded_md):
            lower_blob = blob.lower()
            for forbidden in ("edera", "edera-dev"):
                self.assertNotIn(forbidden, lower_blob)

        root = ET.fromstring(actual_svg)
        ns = "{http://www.w3.org/2000/svg}"
        rendered_text = "\n".join("".join(t.itertext()) for t in root.findall(f".//{ns}text"))

        for marker in (
            "stopSignal: SIGQUIT",
            "name: linux",
            "terminationGracePeriodSeconds: 45",
            "resources:",
            "requests:",
            "KEP-4960",
            "1.38",
            "1.33",
        ):
            self.assertIn(marker, rendered_text, f"Missing expected marker {marker!r} in SVG text")

        for md_marker in (
            "KEP-4960",
            "1.38",
            "1.33",
            "stopSignal",
            "spec.os.name",
            "terminationGracePeriodSeconds",
            "SIGQUIT",
            "SIGTERM",
            "SIGKILL",
            "containerd",
            "CRI-O",
        ):
            self.assertIn(md_marker, unfolded_md, f"Missing expected marker {md_marker!r} in Markdown guide")

    def test_svg_wcag_aa_contrast(self):
        from src.k8s_stop_signals_generator import DEFAULT_SVG_OUT

        with open(DEFAULT_SVG_OUT, "r", encoding="utf-8") as f:
            svg_txt = f.read()

        root = ET.fromstring(svg_txt)
        ns = "{http://www.w3.org/2000/svg}"

        for t in root.findall(f".//{ns}text"):
            parent_bg = t.attrib.get("data-bg", "#FFFFFF")
            parent_fill = t.attrib.get("fill", "")
            role = t.attrib.get("data-role", "")
            self.assertTrue(
                parent_fill.startswith("#") and len(parent_fill) == 7,
                f"Expected 6-digit hex fill, got {parent_fill!r}",
            )
            parent_ratio = _contrast_ratio(parent_fill, parent_bg)
            self.assertGreaterEqual(
                parent_ratio,
                4.5,
                f"Low contrast ({parent_ratio:.2f}) for role={role!r} fill={parent_fill} on bg={parent_bg}",
            )

            for span in t.findall(f"{ns}tspan"):
                s_fill = span.attrib.get("fill", parent_fill)
                s_bg = span.attrib.get("data-bg", parent_bg)
                ratio = _contrast_ratio(s_fill, s_bg)
                self.assertGreaterEqual(
                    ratio,
                    4.5,
                    f"Low tspan contrast ({ratio:.2f}) for {span.text!r} fill={s_fill} on bg={s_bg}",
                )

    def test_folded_vs_unfolded_markdown_and_v2_pages(self):
        from src.k8s_stop_signals_generator import build_k8s_stop_signals_section

        folded_md = build_k8s_stop_signals_section(heading_level="##", folded=True, include_anchor_note=True)
        unfolded_md = build_k8s_stop_signals_section(heading_level="##", folded=False, include_anchor_note=False)

        self.assertIn('<details class="devops-stack-details"', folded_md)
        self.assertNotIn("<details", unfolded_md)

        for variant_name, md_snippet in (("folded", folded_md), ("unfolded", unfolded_md)):
            rendered_html = markdown.markdown(md_snippet, extensions=["admonition", "md_in_html", "attr_list"])
            self.assertIn("<ul", rendered_html, variant_name)
            self.assertIn("<li", rendered_html, variant_name)
            self.assertIn('class="devops-stack-image devops-stack-image--k8s-stop-signals"', rendered_html, variant_name)
            self.assertIn('class="devops-stack-link"', rendered_html, variant_name)
            self.assertIn('target="_blank"', rendered_html, variant_name)
            self.assertIn("Why SIGTERM Breaks Zero-Downtime Rollouts", rendered_html, variant_name)
            self.assertLess(
                rendered_html.index("devops-stack-visual"),
                rendered_html.index("Why SIGTERM Breaks Zero-Downtime Rollouts"),
                f"{variant_name}: Diagram must appear above the bullet-point breakdown",
            )
            toolbar_html = rendered_html.split("devops-stack-toolbar", 1)[1].split("devops-stack-guide", 1)[0]
            self.assertIn('<span class="devops-stack-badge">', toolbar_html, variant_name)
            self.assertNotIn("<pre>", toolbar_html, f"{variant_name}: Toolbar badge must not render as code block")

            for target in re.findall(r"\]\(([^)#]+\.(?:md|svg))(?:#[^)]+)?\)", md_snippet):
                self.assertTrue(
                    os.path.exists(os.path.join(REPO_ROOT, "v2-docs", target)),
                    f"Linked V2 target v2-docs/{target} does not exist",
                )

        with open(os.path.join(REPO_ROOT, "docs/static/v2_elite.css"), "r", encoding="utf-8") as f:
            css_txt = f.read()
        self.assertIn(".devops-stack-image--k8s-stop-signals", css_txt)
        self.assertIn("aspect-ratio: 1320 / 960;", css_txt)

        with open(os.path.join(REPO_ROOT, "v2-docs/index.md"), "r", encoding="utf-8") as f:
            index_txt = f.read()
        self.assertIn("## Kubernetes 1.38 (KEP-4960): Container Stop Signals", index_txt)
        kep_idx_section = index_txt.split("## Kubernetes 1.38 (KEP-4960): Container Stop Signals", 1)[1].split(
            "## The Cloud Native Universe We Track", 1
        )[0]
        self.assertIn('<details class="devops-stack-details"', kep_idx_section)
        self.assertIn("images/nubenetes_k8s_stop_signals_kep4960.svg", kep_idx_section)

        with open(os.path.join(REPO_ROOT, "v2-docs/kubernetes-releases.md"), "r", encoding="utf-8") as f:
            rel_txt = f.read()
        self.assertIn("## Kubernetes 1.38 (KEP-4960): Container Stop Signals", rel_txt)
        kep_rel_section = rel_txt.split("## Kubernetes 1.38 (KEP-4960): Container Stop Signals", 1)[1].split(
            "\n## ", 1
        )[0]
        self.assertNotIn("<details", kep_rel_section)
        self.assertIn("images/nubenetes_k8s_stop_signals_kep4960.svg", kep_rel_section)

        for txt in (index_txt, rel_txt):
            for h in re.findall(r"^#{1,6}\s+(.+)$", txt, re.MULTILINE):
                if (
                    "KEP-4960" in h
                    or "Why SIGTERM Breaks" in h
                    or "How KEP-4960 Works" in h
                    or "Prerequisites Before Enabling" in h
                ):
                    self.assertNotIn("&", h)


if __name__ == "__main__":
    unittest.main()
