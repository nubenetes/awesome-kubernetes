import os
import re
import subprocess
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

    def test_readme_links_anchors_workflows_and_headings_are_valid(self):
        with open("README.md", "r", encoding="utf-8") as f:
            readme = f.read()

        lines = readme.splitlines()

        def gh_slug(heading: str) -> str:
            h = re.sub(r"<[^>]+>", "", heading)
            h = re.sub(r"`([^`]+)`", r"\1", h)
            h = h.lower().strip()
            h = re.sub(r"[^\w\s-]", "", h)
            h = re.sub(r"\s", "-", h)
            return h

        anchors = set()
        seen_subsections = {}
        in_code = False
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in re.finditer(r'<a\s+id=["\']([^"\']+)["\']', line):
                anchors.add(m.group(1))
            m = re.match(r"^(#{2,6})\s+(.*)$", line)
            if m:
                level, title = len(m.group(1)), m.group(2).strip()
                anchors.add(gh_slug(title))
                if level <= 4:
                    self.assertNotIn("&", title, f"Ampersand in heading L{i}: {title}")
                if level == 3:
                    nm = re.match(r"^(\d+\.\d+)\.", title)
                    if nm:
                        num = nm.group(1)
                        self.assertNotIn(
                            num,
                            seen_subsections,
                            f"Duplicate subsection number {num} at L{i} (prev L{seen_subsections.get(num)})",
                        )
                        seen_subsections[num] = i

        # 1. All internal #anchor links resolve
        broken_anchors = []
        in_code = False
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in re.finditer(r"\[([^\]]+)\]\(#([^)]+)\)", line):
                target = m.group(2)
                if target not in anchors:
                    broken_anchors.append((i, m.group(0)))
        self.assertEqual(broken_anchors, [], f"Broken internal anchors: {broken_anchors}")

        # 2. All TOC entries avoid '&'
        toc_section = readme.split("---", 1)[0]
        for i, line in enumerate(toc_section.splitlines(), 1):
            if line.strip().startswith(("*", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")):
                for m in re.finditer(r"\[([^\]]+)\]\(#([^)]+)\)", line):
                    self.assertNotIn("&", m.group(1), f"Ampersand in TOC entry L{i}: {m.group(1)}")

        # 3. All GitHub workflow URLs point to real workflow files
        actual_workflows = set(os.listdir(".github/workflows"))
        missing_workflows = []
        for i, line in enumerate(lines, 1):
            for m in re.finditer(r"actions/workflows/([A-Za-z0-9._-]+\.yml)", line):
                wf = m.group(1)
                if wf not in actual_workflows:
                    missing_workflows.append((i, wf))
        self.assertEqual(missing_workflows, [], f"Missing workflow URLs: {missing_workflows}")

        # 4. All relative local file links exist on disk and are git-tracked
        tracked_files = set()
        tracked_dirs = set()
        if os.path.isdir(".git"):
            git_out = subprocess.check_output(["git", "ls-files"], text=True)
            tracked_files = set(git_out.splitlines())
            for path in tracked_files:
                parts = path.split("/")
                for idx in range(1, len(parts)):
                    tracked_dirs.add("/".join(parts[:idx]))

        broken_files = []
        in_code = False
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in re.finditer(r"\[([^\]]+)\]\(([^)#]+?)(?:#[^)]+)?\)", line):
                target = m.group(2).strip()
                if target.startswith(("http://", "https://", "mailto:", "#")) or target == "URL":
                    continue
                norm = target.rstrip("/")
                exists = os.path.exists(target)
                tracked_ok = (not tracked_files) or (norm in tracked_files) or (norm in tracked_dirs)
                if not exists or not tracked_ok:
                    broken_files.append((i, m.group(0)))
        self.assertEqual(broken_files, [], f"Broken or untracked relative file links: {broken_files}")


if __name__ == "__main__":
    unittest.main()
