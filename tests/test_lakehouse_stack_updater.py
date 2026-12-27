"""Unit tests for the Cloud Data Platforms & Open Lakehouse living-index updater and renderer."""

import copy
import unittest
from datetime import datetime, timedelta

from src.config import MADRID_TZ
from src.lakehouse_stack_renderer import (
    load_lakehouse_stack_registry,
    render_v1_lakehouse_page_markdown,
    render_v2_lakehouse_page_matrix,
)
from src.lakehouse_stack_updater import (
    _apply_lakehouse_additions,
    classify_lakehouse_target,
)


class TestLakehouseStackUpdater(unittest.TestCase):
    """Validate 3-page registry integrity, dynamic renderers, routing, and bounded slot caps."""

    def setUp(self):
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=MADRID_TZ)
        self.registry = load_lakehouse_stack_registry()
        self.policy = self.registry["policy"]

    def test_registry_schema_and_verified_sources(self):
        pages = self.registry["pages"]
        self.assertEqual(set(pages.keys()), {"lakehouse-data-platforms", "databricks", "snowflake"})
        for slug, page in pages.items():
            self.assertEqual(len(page["pillars"]), 4, f"{slug} must have 4 pillars")
            self.assertTrue(page["svg_path"].endswith(".svg"))
            total_items = sum(len(p["items"]) for p in page["pillars"])
            self.assertGreaterEqual(total_items, 10, f"{slug} has too few entries")

        sources = self.registry["discovery_sources"]
        self.assertNotIn("ossinsight", str(sources).lower())
        self.assertIn("registry.modelcontextprotocol.io", sources["mcp_registry_url"])
        self.assertGreaterEqual(len(sources["rss_feeds"]), 5)
        self.assertLessEqual(self.policy["max_additions_per_run"], 2)
        self.assertLessEqual(self.policy["max_additions_per_page_per_run"], 1)
        self.assertEqual(self.policy["max_active_per_pillar"], 10)
        lh_urls = {i["url"] for p in pages["lakehouse-data-platforms"]["pillars"] for i in p["items"]}
        db_urls = {i["url"] for p in pages["databricks"]["pillars"] for i in p["items"]}
        sf_urls = {i["url"] for p in pages["snowflake"]["pillars"] for i in p["items"]}
        self.assertIn("https://opentofu.org/docs/intro/", lh_urls)
        self.assertIn("https://docs.getdbt.com/docs/deploy/continuous-integration", lh_urls)
        self.assertIn("https://docs.databricks.com/aws/en/dev-tools/ci-cd/", db_urls)
        self.assertIn("https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces", db_urls)
        self.assertIn("https://www.pulumi.com/registry/packages/databricks/", db_urls)
        self.assertIn("https://docs.snowflake.com/en/developer-guide/git/git-overview", sf_urls)
        self.assertIn("https://docs.snowflake.com/en/developer-guide/snowflake-cli/index", sf_urls)
        self.assertIn("https://www.pulumi.com/registry/packages/snowflake/", sf_urls)

    def test_render_v2_matrix_and_alumni_drawer(self):
        reg = copy.deepcopy(self.registry)
        reg["pages"]["lakehouse-data-platforms"]["pillars"][2]["items"][0]["delta_30d"] = 350
        reg["pages"]["snowflake"]["alumni"] = [
            {
                "full_name": "example/old-snow-tool",
                "url": "https://github.com/example/old-snow-tool",
                "title": "Old Snow Tool",
                "stars": 1200,
                "former_pillar": "3. Infrastructure as Code Terraform CLI and Declarative Schema GitOps",
                "demotion_reason": "Archived upstream (2026-10-01)",
                "demoted_on": "2026-12-27",
                "summary": "Archived test entry.",
            }
        ]
        v2_lh = render_v2_lakehouse_page_matrix(reg, "lakehouse-data-platforms")
        self.assertIn("### Quick-Comparison Matrix and Automated Living Index", v2_lh)
        self.assertIn('=== "1. Formats & Catalogs', v2_lh)
        self.assertIn("`Official Docs`", v2_lh)
        self.assertIn("(+350)", v2_lh)

        v2_sf = render_v2_lakehouse_page_matrix(reg, "snowflake")
        self.assertIn('??? note "Alumni and Archived References (1)"', v2_sf)
        self.assertIn("example/old-snow-tool", v2_sf)

    def test_render_v1_preserves_svg_and_callout(self):
        for slug in ("lakehouse-data-platforms", "databricks", "snowflake"):
            md = render_v1_lakehouse_page_markdown(self.registry, slug)
            self.assertIn('<center markdown="1">', md)
            self.assertIn(self.registry["pages"][slug]["svg_path"], md)
            self.assertIn("\n> ", md)
            for p in self.registry["pages"][slug]["pillars"]:
                self.assertIn(f"## {p['heading']}", md)

    def test_classify_lakehouse_target_routes_across_three_pages(self):
        self.assertEqual(
            classify_lakehouse_target({"full_name": "acme/databricks-mcp", "description": "Databricks Unity Catalog MCP server", "topics": []}),
            ("databricks", "governance"),
        )
        self.assertEqual(
            classify_lakehouse_target({"full_name": "acme/snow-spcs", "description": "Deploy GPU containers on Snowflake Snowpark Container Services", "topics": []}),
            ("snowflake", "spcs"),
        )
        self.assertEqual(
            classify_lakehouse_target({"full_name": "acme/lakekeeper", "description": "Apache Iceberg REST catalog written in Rust", "topics": ["apache-iceberg"]}),
            ("lakehouse-data-platforms", "formats"),
        )
        self.assertEqual(
            classify_lakehouse_target({"full_name": "apache/airflow", "description": "Workflow orchestrator for Databricks, Snowflake, and Kubernetes", "topics": ["airflow", "workflow"]}),
            ("lakehouse-data-platforms", "transform"),
        )
        transform_pillar = next(p for p in self.registry["pages"]["lakehouse-data-platforms"]["pillars"] if p["id"] == "transform")
        self.assertIn("apache/airflow", [item.get("full_name") for item in transform_pillar["items"]])

    def test_slot_cap_rotates_lowest_unpinned_to_alumni(self):
        reg = copy.deepcopy(self.registry)
        p = reg["pages"]["lakehouse-data-platforms"]["pillars"][0]
        p["items"] = [
            {"kind": "repo", "full_name": f"dummy/r{i}", "url": f"https://github.com/dummy/r{i}", "title": f"R{i}", "stars": 1000 + i, "pinned": False, "archived": False}
            for i in range(self.policy["max_active_per_pillar"])
        ]
        rotated = _apply_lakehouse_additions(
            reg,
            [
                {
                    "page_slug": "lakehouse-data-platforms",
                    "pillar_id": "formats",
                    "kind": "repo",
                    "full_name": "new/iceberg-catalog",
                    "url": "https://github.com/new/iceberg-catalog",
                    "title": "Iceberg Catalog",
                    "stars": 12000,
                    "pinned": False,
                    "archived": False,
                }
            ],
            self.now,
        )
        self.assertEqual(len(p["items"]), self.policy["max_active_per_pillar"])
        self.assertEqual(len(rotated), 1)
        self.assertEqual(len(reg["pages"]["lakehouse-data-platforms"]["alumni"]), 1)
        self.assertEqual(rotated[0]["full_name"], "dummy/r0")


if __name__ == "__main__":
    unittest.main()
