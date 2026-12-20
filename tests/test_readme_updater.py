import os
import re
import unittest

from src.readme_updater import (
    ECOSYSTEM_PILLARS,
    FALLBACK_PILLAR,
    build_pillar_metrics,
    classify_category_to_pillar,
)
from src.safety_readme import check_readme


class TestReadmeUpdaterPillars(unittest.TestCase):
    def test_no_duplicate_category_slugs(self):
        seen = {}
        duplicates = []
        for pillar in ECOSYSTEM_PILLARS:
            for slug in pillar["categories"]:
                if slug in seen:
                    duplicates.append((slug, seen[slug], pillar["name"]))
                seen[slug] = pillar["name"]
        self.assertEqual(duplicates, [], f"Duplicate category slugs found: {duplicates}")

    def test_all_docs_pages_map_to_explicit_pillar(self):
        explicit_pillars = {p["name"] for p in ECOSYSTEM_PILLARS}
        unmapped = []
        for filename in sorted(os.listdir("docs")):
            if not filename.endswith(".md"):
                continue
            slug = filename[:-3]
            pillar = classify_category_to_pillar(slug)
            if pillar not in explicit_pillars:
                unmapped.append((slug, pillar))
        self.assertEqual(
            unmapped,
            [],
            f"docs/*.md pages fell back to '{FALLBACK_PILLAR}': {unmapped}",
        )

    def test_exact_match_takes_precedence_over_prefixes(self):
        self.assertEqual(
            classify_category_to_pillar("kubernetes-security"),
            "Security and DevSecOps",
        )
        self.assertEqual(
            classify_category_to_pillar("kubernetes-monitoring"),
            "SRE, Observability and Platform Eng",
        )
        self.assertEqual(
            classify_category_to_pillar("kubernetes-networking"),
            "Networking and Service Mesh",
        )

    def test_prefix_auto_classification_and_fallback(self):
        self.assertEqual(
            classify_category_to_pillar("ai-new-hub"),
            "AI, Agents, MCP and MLOps",
        )
        self.assertEqual(
            classify_category_to_pillar("eu-cloud-poland"),
            "Sovereign Cloud and AI Neoclouds",
        )
        self.assertEqual(
            classify_category_to_pillar("neoclouds-arctic"),
            "Sovereign Cloud and AI Neoclouds",
        )
        self.assertEqual(
            classify_category_to_pillar("kubernetes-new"),
            "Kubernetes and Containers",
        )
        self.assertEqual(
            classify_category_to_pillar("aws-new"),
            "Hyperscalers and Public Cloud",
        )
        self.assertEqual(
            classify_category_to_pillar("novel-domain"),
            FALLBACK_PILLAR,
        )

    def test_build_pillar_metrics_totals_and_table_columns(self):
        sample_counts = {
            "kubernetes": 100,
            "ai-agents-mcp": 80,
            "eu-cloud-spain": 20,
            "neoclouds": 10,
            "terraform": 50,
            "kubernetes-security": 30,
        }
        metrics = build_pillar_metrics(sample_counts)
        self.assertEqual(sum(metrics["pillar_totals"].values()), sum(sample_counts.values()))
        self.assertIn("AI, Agents, MCP and MLOps", metrics["pillar_totals"])
        self.assertIn("Sovereign Cloud and AI Neoclouds", metrics["pillar_totals"])
        self.assertNotIn(FALLBACK_PILLAR, metrics["pillar_totals"])
        self.assertNotIn(FALLBACK_PILLAR, metrics["pillar_chart"])

        rows = metrics["pillar_summary"].splitlines()
        self.assertGreaterEqual(len(rows), 3)
        for row in rows:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            self.assertEqual(len(cells), 5, f"Expected 5 columns in row: {row}")

    def test_pillar_names_avoid_ampersands(self):
        for pillar in ECOSYSTEM_PILLARS:
            self.assertNotIn("&", pillar["name"])
            self.assertNotIn("&", pillar["scope"])

    def test_readme_contains_dynamic_pillar_markers_and_passes_safety(self):
        with open("README.md", "r", encoding="utf-8") as f:
            readme = f.read()

        self.assertIn("<!-- PILLAR_CHART_START -->", readme)
        self.assertIn("<!-- PILLAR_CHART_END -->", readme)
        self.assertIn("<!-- PILLAR_SUMMARY_START -->", readme)
        self.assertIn("<!-- PILLAR_SUMMARY_END -->", readme)
        self.assertIn("AI, Agents, MCP and MLOps", readme)
        self.assertIn("Sovereign Cloud and AI Neoclouds", readme)
        self.assertIsNone(re.search(r'"Specialized Topics"\s*:', readme))
        self.assertTrue(check_readme())


if __name__ == "__main__":
    unittest.main()
