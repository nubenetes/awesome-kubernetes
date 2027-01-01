import json
import os
import re
import unittest
import yaml


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestPipelineInvariants(unittest.TestCase):
    """Guardrails enforcing zero-token publishing, Mandate 11 sync, category consistency, OKF v0.3, and parser safety."""

    def test_mandate_11_curation_sources_synced_with_workflow_ui(self):
        sources_path = os.path.join(REPO_ROOT, "data/curation_sources.yaml")
        workflow_path = os.path.join(REPO_ROOT, ".github/workflows/01.1.agentic_cron.yml")
        with open(sources_path, "r", encoding="utf-8") as f:
            sources = yaml.safe_load(f).get("sources", [])
        with open(workflow_path, "r", encoding="utf-8") as f:
            workflow_text = f.read()

        for entry in sources:
            topic = entry["topic"]
            self.assertIn(
                topic,
                workflow_text,
                f"Mandate 11 violation: topic '{topic}' missing from 01.1.agentic_cron.yml",
            )

        wf_yaml = yaml.safe_load(workflow_text)
        triggers = wf_yaml.get(True, wf_yaml.get("on", {}))
        dispatch_inputs = triggers.get("workflow_dispatch", {}).get("inputs", {})
        self.assertLessEqual(
            len(dispatch_inputs),
            25,
            f"01.1.agentic_cron.yml has {len(dispatch_inputs)} workflow_dispatch inputs (GitHub limit is 25)",
        )

    def test_v2_publisher_is_strictly_zero_ai_token(self):
        pub_path = os.path.join(REPO_ROOT, ".github/workflows/04.1.agentic_v2_publish.yml")
        with open(pub_path, "r", encoding="utf-8") as f:
            pub_text = f.read()
        self.assertNotIn("GEMINI_API_KEY", pub_text, "04.1. V2 Publisher must remain strictly 0-AI-token")
        self.assertNotIn("src.news_digest", pub_text, "src.news_digest belongs exclusively in 09. Weekly Digest")

    def test_v2_ai_curator_does_not_trigger_on_push(self):
        ai_path = os.path.join(REPO_ROOT, ".github/workflows/03.2.agentic_v2_ai.yml")
        with open(ai_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        triggers = data.get(True, data.get("on", {}))
        self.assertNotIn("push", triggers, "03.2. V2 AI Curator must not fire on master pushes")

    def test_deploy_workflow_enables_social_card_imaging(self):
        deploy_path = os.path.join(REPO_ROOT, ".github/workflows/06.deploy_final.yml")
        with open(deploy_path, "r", encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("mkdocs-material[imaging]", txt)
        self.assertIn("libcairo2-dev", txt)

    def test_new_hubs_and_display_names_consistent_across_pipeline(self):
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, get_readable_category
        from src.news_digest import NewsDigestEngine

        for slug, expected_title in [("ocp5", "OCP 5"), ("ai-rag-okf", "AI RAG & OKF")]:
            self.assertIn(slug, NUBENETES_CATEGORIES)
            self.assertEqual(get_readable_category(slug), expected_title)
            self.assertTrue(any(slug in cats for cats in FAST_DIMS.values()))
            self.assertTrue(any(slug in cats for cats in NewsDigestEngine.DIGEST_CATEGORIES.values()))

        expected_polished = {
            "GoogleCloudPlatform": "Google Cloud Platform (GCP)",
            "ChromeDevTools": "Chrome DevTools",
            "ibm_cloud": "IBM Cloud",
            "developerportals": "Developer Portals",
            "securityascode": "Security as Code",
            "dotnet": ".NET",
            "devsecops": "DevSecOps",
            "openshift": "OpenShift",
            "eu-sovereign-cloud": "EU Sovereign Cloud Overview & TCO",
            "eu-cloud-spain": "Spain Sovereign Cloud & Private DCs",
            "eu-cloud-germany": "Germany Sovereign Cloud & Private DCs",
            "eu-cloud-france": "France Sovereign Cloud & Private DCs",
            "eu-cloud-italy": "Italy Sovereign Cloud & Private DCs",
            "eu-cloud-benelux": "Netherlands & Benelux Cloud & DCs",
            "eu-cloud-switzerland-dach": "Switzerland & Austria (Alpine Sovereign)",
            "eu-cloud-nordics": "Nordics Green Cloud & AI Factories",
            "eu-cloud-uk": "United Kingdom Sovereign Cloud & DCs",
            "eu-cloud-iac-maturity": "IaC Automation & Maturity vs Hyperscalers",
            "eu-cloud-workloads-stack": "Hypervisors, IaaS, K8s & Sovereign AI",
            "eu-cloud-resilience-sla": "RPO, RTO, SLAs, DRP & Replication",
        }
        for slug, expected in expected_polished.items():
            self.assertEqual(get_readable_category(slug), expected)

    def test_eu_sovereign_pillar_registered_and_rendered(self):
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine
        from src.eu_sovereign_blueprints import EU_SOVEREIGN_BLUEPRINTS

        eu_slugs = [
            "eu-sovereign-cloud",
            "eu-cloud-spain",
            "eu-cloud-germany",
            "eu-cloud-france",
            "eu-cloud-italy",
            "eu-cloud-benelux",
            "eu-cloud-switzerland-dach",
            "eu-cloud-nordics",
            "eu-cloud-uk",
            "eu-cloud-iac-maturity",
            "eu-cloud-workloads-stack",
            "eu-cloud-resilience-sla",
        ]
        retired_slugs = ["eu-cloud-france-germany", "eu-cloud-italy-uk-nordics"]
        dim_name = "European Sovereign Cloud & Private DCs"
        self.assertIn(dim_name, FAST_DIMS)
        self.assertIn("European Sovereign Cloud", NewsDigestEngine.DIGEST_CATEGORIES)

        with open(os.path.join(REPO_ROOT, "v2-mkdocs.yml"), "r", encoding="utf-8") as f:
            v2_mkdocs_txt = f.read()
        with open(os.path.join(REPO_ROOT, "mkdocs.yml"), "r", encoding="utf-8") as f:
            v1_mkdocs_txt = f.read()
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            overrides_txt = f.read()
        with open(os.path.join(REPO_ROOT, "v2-docs/api/index.json"), "r", encoding="utf-8") as f:
            api_catalog = json.load(f)

        self.assertIn(dim_name, api_catalog.get("dimensions", []))
        api_slugs = {c["slug"] for c in api_catalog.get("categories", [])}

        for rslug in retired_slugs:
            rfname = f"{rslug}.md"
            self.assertNotIn(rslug, NUBENETES_CATEGORIES)
            self.assertNotIn(rfname, EU_SOVEREIGN_BLUEPRINTS)
            self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "docs", rfname)))
            self.assertFalse(os.path.exists(os.path.join(REPO_ROOT, "v2-docs", rfname)))
            self.assertRegex(v2_mkdocs_txt, rf"{re.escape(rfname)}:\s+eu-cloud-")

        for slug in eu_slugs:
            fname = f"{slug}.md"
            self.assertIn(slug, NUBENETES_CATEGORIES)
            self.assertIn(slug, DISPLAY_NAMES)
            self.assertIn(slug, FAST_DIMS[dim_name])
            self.assertIn(slug, NewsDigestEngine.DIGEST_CATEGORIES["European Sovereign Cloud"])
            self.assertIn(fname, EU_SOVEREIGN_BLUEPRINTS)
            self.assertIn(fname, v2_mkdocs_txt)
            self.assertIn(fname, v1_mkdocs_txt)
            self.assertIn(f"/{slug}/", overrides_txt)
            self.assertIn(slug, api_slugs)
            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            self.assertTrue(os.path.exists(v2_path), f"Missing generated V2 page {v2_path}")
            with open(v2_path, "r", encoding="utf-8") as f:
                v2_body = f.read()
            self.assertIn('okf_version: "0.3"', v2_body[:600])
            self.assertIn("type: curation-hub", v2_body[:600])
            self.assertIn(EU_SOVEREIGN_BLUEPRINTS[fname].splitlines()[0], v2_body)

        with open(os.path.join(REPO_ROOT, "v2-docs/eu-sovereign-cloud.md"), "r", encoding="utf-8") as f:
            eu_overview_txt = f.read()
        self.assertIn('<div class="eu-hub-grid"', eu_overview_txt)
        for card_slug in eu_slugs[1:]:
            self.assertIn(f'href="/{card_slug}/"', eu_overview_txt)
        self.assertLess(
            eu_overview_txt.index("### European Country and Regional Pre-Sales Hubs"),
            eu_overview_txt.index("### The 4 Levels of Cloud Sovereignty"),
        )

    def test_neoclouds_pillar_registered_and_rendered(self):
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine
        from src.neoclouds_blueprints import NEOCLOUDS_BLUEPRINTS

        neocloud_slugs = [
            "neoclouds",
            "neoclouds-europe",
            "neoclouds-north-america",
            "neoclouds-apac",
            "neoclouds-mena",
            "neoclouds-latam-africa",
            "neoclouds-architecture-stack",
            "neoclouds-iac-finops-sla",
        ]
        dim_name = "Neoclouds & GPU AI Clouds"
        self.assertIn(dim_name, FAST_DIMS)
        self.assertIn(dim_name, NewsDigestEngine.DIGEST_CATEGORIES)

        with open(os.path.join(REPO_ROOT, "v2-mkdocs.yml"), "r", encoding="utf-8") as f:
            v2_mkdocs_txt = f.read()
        with open(os.path.join(REPO_ROOT, "mkdocs.yml"), "r", encoding="utf-8") as f:
            v1_mkdocs_txt = f.read()
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            overrides_txt = f.read()
        with open(os.path.join(REPO_ROOT, "v2-docs/api/index.json"), "r", encoding="utf-8") as f:
            api_catalog = json.load(f)

        self.assertIn(dim_name, api_catalog.get("dimensions", []))
        api_slugs = {c["slug"] for c in api_catalog.get("categories", [])}

        for slug in neocloud_slugs:
            fname = f"{slug}.md"
            self.assertIn(slug, NUBENETES_CATEGORIES)
            self.assertIn(slug, DISPLAY_NAMES)
            self.assertIn(slug, FAST_DIMS[dim_name])
            self.assertIn(slug, NewsDigestEngine.DIGEST_CATEGORIES[dim_name])
            self.assertIn(fname, NEOCLOUDS_BLUEPRINTS)
            self.assertIn(fname, v2_mkdocs_txt)
            self.assertIn(fname, v1_mkdocs_txt)
            self.assertIn(f"/{slug}/", overrides_txt)
            self.assertIn(slug, api_slugs)
            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            self.assertTrue(os.path.exists(v2_path), f"Missing generated V2 page {v2_path}")
            with open(v2_path, "r", encoding="utf-8") as f:
                v2_body = f.read()
            self.assertIn('okf_version: "0.3"', v2_body[:600])
            self.assertIn("type: curation-hub", v2_body[:600])
            self.assertIn(NEOCLOUDS_BLUEPRINTS[fname].splitlines()[0], v2_body)

        with open(os.path.join(REPO_ROOT, "v2-docs/neoclouds.md"), "r", encoding="utf-8") as f:
            neo_overview_txt = f.read()
        self.assertIn('<div class="eu-hub-grid"', neo_overview_txt)
        for card_slug in neocloud_slugs[1:] + ["eu-sovereign-cloud"]:
            self.assertIn(f'href="/{card_slug}/"', neo_overview_txt)
        self.assertIn("### Neoclouds vs Sovereign Cloud: Overlap, Convergence and Legal Distinction", neo_overview_txt)
        self.assertIn("CLOUD Act", neo_overview_txt)

        with open(os.path.join(REPO_ROOT, "v2-docs/neoclouds-europe.md"), "r", encoding="utf-8") as f:
            neo_eu_txt = f.read()
        for eu_sister in (
            "eu-cloud-benelux",
            "eu-cloud-france",
            "eu-cloud-germany",
            "eu-cloud-spain",
            "eu-cloud-italy",
            "eu-cloud-nordics",
            "eu-cloud-switzerland-dach",
            "eu-cloud-uk",
        ):
            self.assertIn(f"/{eu_sister}/", neo_eu_txt)

    def test_neoclouds_blueprints_have_clickable_provider_links_and_valid_anchors(self):
        from markdown.extensions.toc import slugify
        from src.neoclouds_blueprints import NEOCLOUDS_BLUEPRINTS

        min_links = {
            "neoclouds.md": 150,
            "neoclouds-europe.md": 100,
        }
        for fname, body in NEOCLOUDS_BLUEPRINTS.items():
            ext_links = re.findall(r"\]\((https://[^)\s]+)\)", body)
            expected_min = min_links.get(fname, 40)
            self.assertGreaterEqual(
                len(ext_links),
                expected_min,
                f"Expected >= {expected_min} clickable external provider/tool links in {fname}, got {len(ext_links)}",
            )

            headings = re.findall(r"^#{1,6}\s+(.+)$", body, re.MULTILINE)
            heading_slugs = {slugify(h.strip(), "-") for h in headings}
            internal_anchors = re.findall(r'(?:\]\(#|href="#)([^")\s]+)', body)
            self.assertGreater(len(internal_anchors), 0, f"Expected internal TOC/card anchors in {fname}")
            for anchor in internal_anchors:
                self.assertIn(
                    anchor,
                    heading_slugs,
                    f"Broken internal anchor #{anchor} in {fname}; known slugs={sorted(heading_slugs)}",
                )

            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            with open(v2_path, "r", encoding="utf-8") as f:
                v2_body = f.read()
            for url in ext_links[:10]:
                self.assertIn(url, v2_body, f"Rendered V2 page {fname} missing blueprint link {url}")

        with open(os.path.join(REPO_ROOT, "docs/static/v2_elite.css"), "r", encoding="utf-8") as f:
            css_txt = f.read()
        self.assertGreaterEqual(
            css_txt.count("--md-typeset-a-color"),
            2,
            "v2_elite.css must set --md-typeset-a-color for both light and slate dark mode",
        )

    def test_eu_sovereign_blueprints_have_clickable_provider_links_and_valid_anchors(self):
        from markdown.extensions.toc import slugify
        from src.eu_sovereign_blueprints import EU_SOVEREIGN_BLUEPRINTS

        min_links = {
            "eu-sovereign-cloud.md": 40,
        }
        for fname, body in EU_SOVEREIGN_BLUEPRINTS.items():
            ext_links = re.findall(r"\]\((https://[^)\s]+)\)", body)
            expected_min = min_links.get(fname, 15)
            self.assertGreaterEqual(
                len(ext_links),
                expected_min,
                f"Expected >= {expected_min} clickable external provider/tool links in {fname}, got {len(ext_links)}",
            )

            headings = re.findall(r"^#{1,6}\s+(.+)$", body, re.MULTILINE)
            heading_slugs = {slugify(h.strip(), "-") for h in headings}
            internal_anchors = re.findall(r'(?:\]\(#|href="#)([^")\s]+)', body)
            self.assertGreater(len(internal_anchors), 0, f"Expected internal TOC/card anchors in {fname}")
            for anchor in internal_anchors:
                self.assertIn(
                    anchor,
                    heading_slugs,
                    f"Broken internal anchor #{anchor} in {fname}; known slugs={sorted(heading_slugs)}",
                )

            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            with open(v2_path, "r", encoding="utf-8") as f:
                v2_body = f.read()
            for url in ext_links[:12]:
                self.assertIn(url, v2_body, f"Rendered V2 page {fname} missing blueprint link {url}")

        with open(os.path.join(REPO_ROOT, "v2-docs/eu-sovereign-cloud.md"), "r", encoding="utf-8") as f:
            eu_main = f.read()
        self.assertIn("EU and Associated European Jurisdictional Boundary", eu_main)
        self.assertIn("Post-Brexit", eu_main)

    def test_announce_banner_preserves_permanent_flagships(self):
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            html_txt = f.read()
        m = re.search(r"\{%\s*block announce\s*%\}(.*?)\{%\s*endblock\s*%\}", html_txt, re.DOTALL)
        self.assertIsNotNone(m, "announce block must exist in docs/overrides/main.html")
        banner = m.group(1)
        for href in (
            "/eu-sovereign-cloud/",
            "/neoclouds/",
            "/ocp5/",
            "/ai-rag-okf/",
            "/tech-digest/",
            "/videos/",
        ):
            self.assertIn(href, banner, f"Permanent link {href} missing from announce banner")
        self.assertNotIn("/eu-cloud-spain/", banner)

    def test_v2_mermaid_blocks_have_bounded_line_lengths(self):
        for rel in (
            "v2-docs/ai-engineering.md",
            "v2-docs/eu-sovereign-cloud.md",
            "v2-docs/introduction.md",
            "v2-docs/neoclouds.md",
            "v2-docs/neoclouds-architecture-stack.md",
        ):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            blocks = re.findall(r"```mermaid\n(.*?)\n```", txt, re.DOTALL)
            self.assertGreaterEqual(len(blocks), 1, f"Expected Mermaid diagram in {rel}")
            for block in blocks:
                body = re.sub(r"%%\{.*?\}%%", "", block, flags=re.DOTALL)
                for label in re.findall(r'(?:\"([^\"]+)\"|[\[{]\(?([^\]}\n]+)\)?)', body):
                    raw = label[0] or label[1]
                    for part in re.split(r"<br\s*/?>", raw):
                        clean = part.strip().strip('"')
                        self.assertLessEqual(
                            len(clean),
                            32,
                            f"Mermaid line too long ({len(clean)} chars) in {rel}: {clean!r}",
                        )
            if rel == "v2-docs/eu-sovereign-cloud.md":
                for hub_label in (
                    "Germany Sovereign",
                    "France Sovereign",
                    "Netherlands & Benelux",
                    "Switzerland & Austria",
                    "Spain Sovereign",
                    "Italy Sovereign",
                    "Nordics 3-AZ & Green",
                    "United Kingdom",
                ):
                    self.assertIn(hub_label, blocks[0])

    def test_boilerplate_and_historical_heuristics(self):
        from src.fast_enrich import is_boilerplate_summary
        from src.v2_optimizer import V2VisionEngine

        self.assertTrue(is_boilerplate_summary("Technical documentation and implementation reference for Foo (General)."))
        self.assertTrue(is_boilerplate_summary("Curated technical resource in Kubernetes."))
        self.assertTrue(is_boilerplate_summary(""))
        self.assertFalse(
            is_boilerplate_summary(
                "Cilium provides eBPF-based networking, observability, and L7 security for Kubernetes clusters with native Gateway API support."
            )
        )

        # Active CNCF Graduated or recently pushed GitHub repo must NOT be archived despite old creation year
        self.assertFalse(
            V2VisionEngine._is_historical_item(
                {"year": "2015", "cncf_status": "graduated", "gh_pushed": "2026-11-01", "tags": ["[DE FACTO STANDARD]"]}
            )
        )
        self.assertFalse(
            V2VisionEngine._is_historical_item(
                {"year": "2019", "gh_pushed": "2025-09-12", "tags": ["[ENTERPRISE-STABLE]"]}
            )
        )
        # Pre-2022 blog post or explicitly [LEGACY] or unmaintained repo MUST be historical
        self.assertTrue(V2VisionEngine._is_historical_item({"year": "2020", "tags": ["[GUIDE]"]}))
        self.assertTrue(V2VisionEngine._is_historical_item({"year": "2025", "tags": ["[LEGACY]"]}))
        self.assertTrue(V2VisionEngine._is_historical_item({"year": "2020", "gh_pushed": "2020-05-01", "tags": []}))

    def test_okf_endpoints_and_frontmatter_present(self):
        llms_full = os.path.join(REPO_ROOT, "v2-docs/llms-full.txt")
        api_index = os.path.join(REPO_ROOT, "v2-docs/api/index.json")
        self.assertTrue(os.path.exists(llms_full), "v2-docs/llms-full.txt must exist")
        self.assertTrue(os.path.exists(api_index), "v2-docs/api/index.json must exist")
        with open(api_index, "r", encoding="utf-8") as f:
            catalog = json.load(f)
        self.assertEqual(catalog.get("okf_version"), "0.3")
        self.assertGreater(len(catalog.get("categories", [])), 50)
        for hub in ("v2-docs/ocp5.md", "v2-docs/ai-rag-okf.md"):
            with open(os.path.join(REPO_ROOT, hub), "r", encoding="utf-8") as f:
                head = f.read(600)
            self.assertIn('okf_version: "0.3"', head)
            self.assertIn("type: curation-hub", head)
            self.assertIn("trust: verified", head)

    def test_v2_cwv_blueprints_gallery_and_partitioned_api_invariants(self):
        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "docs/images/container_with_cars_v2.avif")))
        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "docs/images/container_with_cars_v2.webp")))
        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "docs/static/fonts/inter-latin.woff2")))
        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "docs/static/fonts/inter-latin-ext.woff2")))

        with open(os.path.join(REPO_ROOT, "v2-mkdocs.yml"), "r", encoding="utf-8") as f:
            v2_yml = f.read()
        self.assertNotIn("fonts.googleapis.com", v2_yml)
        self.assertNotIn("static/ai_atlas.js", v2_yml)
        self.assertIn("blueprints.md", v2_yml)

        with open(os.path.join(REPO_ROOT, "v2-docs/index.md"), "r", encoding="utf-8") as f:
            idx_txt = f.read()
        self.assertIn("<picture>", idx_txt)
        self.assertIn('fetchpriority="high"', idx_txt)
        self.assertIn('width="2200" height="728"', idx_txt)
        self.assertIn('loading="lazy" decoding="async"', idx_txt)

        tags_path = os.path.join(REPO_ROOT, "v2-docs/tags.md")
        self.assertLess(os.path.getsize(tags_path), 1_600_000)
        with open(tags_path, "r", encoding="utf-8") as f:
            self.assertIn("exclude: true", f.read(300))
        with open(os.path.join(REPO_ROOT, "v2-docs/topic-map.md"), "r", encoding="utf-8") as f:
            self.assertIn("exclude: true", f.read(350))

        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "v2-docs/blueprints.md")))
        bp_json_path = os.path.join(REPO_ROOT, "v2-docs/api/blueprints.json")
        self.assertTrue(os.path.exists(bp_json_path))
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertEqual(bp_data.get("okf_version"), "0.3")
        self.assertGreaterEqual(bp_data.get("count", 0), 55)

        self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, "v2-docs/api/categories/terraform.json")))
        with open(os.path.join(REPO_ROOT, "v2-docs/llms-full.txt"), "r", encoding="utf-8") as f:
            self.assertIn("## Visual Architecture Blueprints", f.read())

        for vfile in ("ai-agents.md", "cloud-native.md", "devops-iac.md", "fundamentals.md", "index.md"):
            with open(os.path.join(REPO_ROOT, "v2-docs/videos", vfile), "r", encoding="utf-8") as f:
                vtxt = f.read()
            self.assertNotIn("<iframe", vtxt, f"Raw <iframe> must not appear in v2-docs/videos/{vfile}")

    def test_v1_bullet_regex_captures_description_without_swallowing_nested_bullets(self):
        sample = (
            "- **(2026)** [Parent Resource](https://example.com/parent) 🌟 - Full parent description here.\n"
            "  - [Nested Child](https://example.com/child) - Child description.\n"
            "- [Multiline Item](https://example.com/multi) - First line\n"
            "  continued description on indented line.\n"
        )
        pat = r'^\s*-\s*(?:\*\*\(\d{4}\)\*\*\s+)?\[([^\]]+)\]\(([^\)]+)\)([^\n]*(?:\n\s{2,}(?!\s*[-*]\s).*)*)'
        matches = list(re.finditer(pat, sample, re.MULTILINE))
        self.assertEqual(len(matches), 3)
        self.assertEqual(matches[0].group(1), "Parent Resource")
        self.assertIn("Full parent description here.", matches[0].group(3))
        self.assertEqual(matches[1].group(1), "Nested Child")
        self.assertIn("Child description.", matches[1].group(3))
        self.assertEqual(matches[2].group(1), "Multiline Item")
        self.assertIn("continued description on indented line.", matches[2].group(3))

    def test_quicknav_popovers_have_css_anchor_pairings(self):
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            html_txt = f.read()
        with open(os.path.join(REPO_ROOT, "docs/static/v2_elite.css"), "r", encoding="utf-8") as f:
            css_txt = f.read()

        targets = sorted(set(re.findall(r'popovertarget="(nb-pop-[^"]+)"', html_txt)))
        self.assertGreater(len(targets), 10)
        for pop_id in targets:
            self.assertIn(f'[popovertarget="{pop_id}"]', css_txt, f"Missing anchor-name CSS for {pop_id}")
            self.assertIn(f"#{pop_id}", css_txt, f"Missing position-anchor CSS for #{pop_id}")

    def test_pr_gatekeeper_two_stage_security_and_doc_invariants(self):
        from src.safety_readme import check_readme

        linter_path = os.path.join(REPO_ROOT, ".github/workflows/07.2.markdown_linter.yml")
        guardian_path = os.path.join(REPO_ROOT, ".github/workflows/07.1.pr_guardian.yml")
        pub_path = os.path.join(REPO_ROOT, ".github/workflows/04.1.agentic_v2_publish.yml")
        deploy_path = os.path.join(REPO_ROOT, ".github/workflows/06.deploy_final.yml")

        with open(linter_path, "r", encoding="utf-8") as f:
            linter_txt = f.read()
            linter_yaml = yaml.safe_load(linter_txt)
        self.assertEqual(linter_yaml.get("permissions"), {"contents": "read"})
        self.assertNotIn("GEMINI_API_KEY", linter_txt, "Stage 1 sandbox must hold 0 AI secrets")
        self.assertNotIn("pr_guardian", linter_txt, "Stage 1 sandbox must not execute PR Python scripts")

        with open(guardian_path, "r", encoding="utf-8") as f:
            guardian_txt = f.read()
            guardian_yaml = yaml.safe_load(guardian_txt)
        triggers = guardian_yaml.get(True, guardian_yaml.get("on", {}))
        self.assertIn("workflow_run", triggers)
        self.assertNotIn("pull_request_target", triggers, "Must use workflow_run rather than pull_request_target")
        self.assertNotIn("pull_request.head.ref", guardian_txt, "Stage 2 must NEVER check out untrusted PR code")
        self.assertIn("ref: master", guardian_txt)
        self.assertNotIn("models", guardian_yaml.get("permissions", {}))
        self.assertIn('DISABLE_GITHUB_MODELS: "true"', guardian_txt)
        self.assertEqual(guardian_yaml.get("permissions", {}).get("actions"), "write")
        self.assertIn("gh workflow run", guardian_txt, "07.1 must actively dispatch downstream only on real merge")

        # 03.2, 04.1, and 06.1 must NOT use passive workflow_run triggers (prevents wasted runs on rejected/held/idle PRs)
        ai_path = os.path.join(REPO_ROOT, ".github/workflows/03.2.agentic_v2_ai.yml")
        for downstream_path in (ai_path, pub_path, deploy_path):
            with open(downstream_path, "r", encoding="utf-8") as f:
                wf = yaml.safe_load(f)
            wf_triggers = wf.get(True, wf.get("on", {}))
            self.assertNotIn(
                "workflow_run",
                wf_triggers,
                f"{os.path.basename(downstream_path)} must use active workflow_dispatch instead of passive workflow_run",
            )
            self.assertIn("workflow_dispatch", wf_triggers)

        # 06.1 must not trigger directly on docs/** push (deferred to 04.1 so V1+V2 deploy together in a single pass)
        with open(deploy_path, "r", encoding="utf-8") as f:
            deploy_yaml = yaml.safe_load(f)
        deploy_push_paths = deploy_yaml.get(True, deploy_yaml.get("on", {})).get("push", {}).get("paths", [])
        self.assertNotIn("docs/**", deploy_push_paths, "06.1 must not double-deploy on V1-only docs/** pushes")
        self.assertIn("v2-docs/**", deploy_push_paths)

        # All active producer workflows must hold actions: write and invoke gh workflow run
        for producer_rel in (
            ".github/workflows/03.1.agentic_v2_metadata.yml",
            ".github/workflows/03.2.agentic_v2_ai.yml",
            ".github/workflows/03.3.agentic_v2_videos.yml",
            ".github/workflows/04.1.agentic_v2_publish.yml",
            ".github/workflows/09.weekly_digest.yml",
        ):
            p_full = os.path.join(REPO_ROOT, producer_rel)
            with open(p_full, "r", encoding="utf-8") as f:
                p_txt = f.read()
                p_yaml = yaml.safe_load(p_txt)
            self.assertEqual(p_yaml.get("permissions", {}).get("actions"), "write", f"{producer_rel} needs actions: write")
            self.assertIn("gh workflow run", p_txt, f"{producer_rel} must actively dispatch downstream")

        for doc_name in ("AGENTS.md", "GEMINI.md", "CLAUDE.md", "README.md"):
            self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, doc_name)), f"Missing {doc_name}")
        self.assertTrue(check_readme(), "README.md failed 15-section integrity check")

    def test_evaluate_and_score_resources_handles_none_description_and_summary(self):
        import asyncio
        from unittest.mock import AsyncMock, patch
        from src.v2_optimizer import V2VisionEngine

        engine = V2VisionEngine.__new__(V2VisionEngine)
        engine.render_only = False
        engine.inventory = {
            "https://example.com/tool": {
                "title": "Example Tool",
                "description": None,
                "ai_summary": None,
                "status": "online",
            }
        }
        engine.dimensions = {"AI": ["ai"]}
        engine.special_assets_rules = {"special_assets": []}
        engine.library_criteria = "TEST"

        sample_links = [
            {
                "title": "Example Tool",
                "url": "https://example.com/tool",
                "description": None,
                "ai_summary": None,
                "original_file": "ai.md",
            }
        ]

        with (
            patch("src.v2_optimizer.call_gemini_with_retry", new=AsyncMock(return_value={"results": []})),
            patch("src.inventory_manager.save_inventory"),
        ):
            res = asyncio.run(engine._evaluate_and_score_resources(sample_links))
        self.assertIsInstance(res, list)

    def test_evaluate_handles_null_gemini_fields_and_debate_precedence(self):
        import asyncio
        from unittest.mock import AsyncMock, patch
        from src.v2_optimizer import V2VisionEngine

        engine = V2VisionEngine.__new__(V2VisionEngine)
        engine.render_only = False
        engine.inventory = {
            "https://example.com/a": {"title": "Five Star", "description": None, "status": "online"},
            "https://example.com/b": {"title": "Three Star", "description": None, "status": "online"},
        }
        engine.dimensions = {"AI": ["ai"]}
        engine.special_assets_rules = {"special_assets": []}
        engine.library_criteria = "TEST"

        sample_links = [
            {"title": "Five Star", "url": "https://example.com/a", "description": None, "original_file": "ai.md"},
            {"title": "Three Star", "url": "https://example.com/b", "description": None, "original_file": "ai.md"},
        ]

        gemini_payload = {
            "results": [
                {"idx": 0, "stars": 5, "summary": None, "tags": None, "hierarchy": None},
                {"idx": 1, "stars": 3, "summary": None, "tags": None, "hierarchy": None},
            ]
        }
        debate_mock = AsyncMock(return_value=(65, ["[EMERGING]"], "Debated summary", {}))
        with (
            patch("src.v2_optimizer.call_gemini_with_retry", new=AsyncMock(return_value=gemini_payload)),
            patch("src.inventory_manager.save_inventory"),
            patch("src.v2_debate.run_debate_protocol", new=debate_mock),
        ):
            res = asyncio.run(engine._evaluate_and_score_resources(sample_links))

        self.assertEqual(len(res), 2)
        # Only stars=3 should trigger debate; stars=5 without special tags must NOT be debated
        self.assertEqual(debate_mock.await_count, 1)
        self.assertEqual(debate_mock.await_args.args[0]["url"], "https://example.com/b")

    def test_run_debate_protocol_handles_none_fields(self):
        import asyncio
        import tempfile
        from unittest.mock import patch
        import src.v2_debate as v2_debate

        item = {
            "url": "https://example.com/null-debate-item",
            "title": None,
            "description": None,
            "ai_summary": None,
            "tags": None,
            "stars": None,
            "impact_score": None,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_mem = os.path.join(tmpdir, "health_learning.json")
            with (
                patch.object(v2_debate, "DEBATE_MEMORY_FILE", tmp_mem),
                patch.dict(os.environ, {"MOCK_DEBATE": "true"}),
            ):
                score, tags, summary, _ = asyncio.run(v2_debate.run_debate_protocol(item))
        self.assertIsInstance(score, int)
        self.assertIsInstance(tags, list)
        self.assertIsInstance(summary, str)

    def test_all_gemini_workflows_enforce_hard_cost_budget(self):
        import glob

        wf_dir = os.path.join(REPO_ROOT, ".github/workflows")
        for wf_path in sorted(glob.glob(os.path.join(wf_dir, "*.yml"))):
            with open(wf_path, "r", encoding="utf-8") as f:
                txt = f.read()
            wf_name = os.path.basename(wf_path)
            if wf_name == "04.2.agentic_v2_pr_only.yml":
                self.assertNotIn("GEMINI_API_KEY", txt, "04.2 render-only workflow must not expose GEMINI_API_KEY")
            if "GEMINI_API_KEY_1" in txt:
                self.assertIn(
                    "GEMINI_MAX_COST_EUR",
                    txt,
                    f"{wf_name} uses GEMINI_API_KEY_1 without GEMINI_MAX_COST_EUR hard cap",
                )
                m = re.search(r"GEMINI_MAX_COST_EUR:\s*(?:\$\{\{[^}]*\|\|\s*)?'([0-9.]+)'", txt)
                self.assertIsNotNone(m, f"Could not parse GEMINI_MAX_COST_EUR default in {wf_name}")
                self.assertLessEqual(float(m.group(1)), 1.00, f"{wf_name} cost cap exceeds 1.00 EUR")
                self.assertIn(
                    "GEMINI_COST_OPTIMAL: 'true'",
                    txt,
                    f"{wf_name} must enable GEMINI_COST_OPTIMAL dynamic Lite-first discovery",
                )
                self.assertIn(
                    "DISABLE_GITHUB_MODELS: 'true'",
                    txt,
                    f"{wf_name} must disable retired GitHub Models by default",
                )
                for banned in ("'gemini-2.5-flash'", "'gemini-2.0-", "'gemini-4-argon'", "'gemini-3.8-flash-lite'"):
                    self.assertNotIn(banned, txt, f"{wf_name} must not hardcode deprecated/nonexistent {banned}")

    def test_agentic_curator_evaluate_no_session_tracker_unbound_local(self):
        import asyncio
        from unittest.mock import AsyncMock, MagicMock, patch
        import src.agentic_curator as curator_mod

        fake_curator = MagicMock()
        fake_curator.inventory = {}
        fake_curator._save_inventory = MagicMock()
        sample_assets = [{"url": "https://example.com/k8s-tool", "title": "K8s Tool", "source_type": "rss"}]
        with (
            patch.dict(os.environ, {"CURATION_TWO_STAGE_TRIAGE": "false"}),
            patch.object(curator_mod, "AgenticCurator", return_value=fake_curator),
            patch.object(curator_mod, "_deep_fetch_content", new=AsyncMock(return_value=("K8s content", {}))),
            patch.object(curator_mod, "call_gemini_with_retry", new=AsyncMock(return_value=[])),
            patch("src.inventory_manager.save_inventory"),
        ):
            res = asyncio.run(curator_mod.evaluate_extracted_assets(sample_assets))
        self.assertIsInstance(res, dict)

    def test_get_github_activity_handles_null_license_and_fragments(self):
        import asyncio
        from unittest.mock import patch
        import httpx
        import src.agentic_curator as curator_mod

        seen = []

        class _FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, url, headers=None, timeout=10.0):
                seen.append(url)
                return httpx.Response(
                    200,
                    json={
                        "stargazers_count": 42,
                        "pushed_at": "2026-12-15T10:00:00Z",
                        "license": None,
                    },
                )

        with patch("src.agentic_curator.httpx.AsyncClient", return_value=_FakeClient()):
            meta = asyncio.run(curator_mod._get_github_activity("https://github.com/org/repo.git#readme"))
        self.assertEqual(seen, ["https://api.github.com/repos/org/repo"])
        self.assertEqual(meta["gh_stars"], 42)
        self.assertEqual(meta["gh_pushed"], "2026-12-15T10:00:00Z")
        self.assertEqual(meta["gh_license"], "N/A")

    def test_scoring_mandates_compact_and_debate_guardrails(self):
        import asyncio
        import tempfile
        from unittest.mock import patch
        import src.v2_debate as v2_debate
        from src.gemini_utils import SESSION_TRACKER
        from src.mandate_ingestor import get_scoring_mandates, get_system_mandates

        compact = get_scoring_mandates()
        full = get_system_mandates()
        self.assertGreater(len(compact), 100)
        self.assertLess(len(compact), 3000)
        if full:
            self.assertLess(len(compact), len(full) / 4)

        SESSION_TRACKER.reset()
        v2_debate.reset_debate_counter()

        # 1. Fast-pass score 75 must NOT escalate to full debate (only [76, 82] escalates)
        calls_75 = []

        async def _mock_gemini_75(prompt, **kwargs):
            calls_75.append(kwargs)
            return {"score": 75, "justification": "Below 80.", "summary": "Summary", "tags": ["[GUIDE]"]}

        item_75 = {
            "url": "https://example.com/score-75",
            "title": "Score 75 Item",
            "description": "Desc",
            "tags": ["[GUIDE]"],
            "impact_score": 75,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_mem = os.path.join(tmpdir, "health_learning.json")
            with (
                patch.object(v2_debate, "DEBATE_MEMORY_FILE", tmp_mem),
                patch("src.config.GEMINI_API_KEYS", ["dummy-ci-key"]),
                patch("src.v2_debate.call_gemini_with_retry", side_effect=_mock_gemini_75),
                patch.dict(os.environ, {"MOCK_DEBATE": "false"}),
            ):
                score, _, _, _ = asyncio.run(v2_debate.run_debate_protocol(item_75, is_new_link=True))
        self.assertEqual(score, 75)
        self.assertEqual(len(calls_75), 1)
        self.assertEqual(calls_75[0]["role"], "FastPass-Evaluator")
        self.assertTrue(calls_75[0].get("prefer_lite"))

        # 2. Borderline score 78 escalates to 3 debaters (NO grounding) and skips Debate-Synthesis if final < 80
        v2_debate.reset_debate_counter()
        calls_78 = []

        async def _mock_gemini_78(prompt, **kwargs):
            calls_78.append(kwargs)
            role = kwargs.get("role", "")
            if role == "FastPass-Evaluator":
                return {"score": 78, "justification": "Borderline.", "summary": "FP summary", "tags": ["[GUIDE]"]}
            if role.startswith("Debater-"):
                return {"score": 72, "justification": "Moderate."}
            raise AssertionError(f"Unexpected role {role} called")

        item_78 = {
            "url": "https://example.com/score-78",
            "title": "Score 78 Item",
            "description": "Desc",
            "tags": ["[GUIDE]"],
            "impact_score": 78,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_mem = os.path.join(tmpdir, "health_learning.json")
            with (
                patch.object(v2_debate, "DEBATE_MEMORY_FILE", tmp_mem),
                patch("src.config.GEMINI_API_KEYS", ["dummy-ci-key"]),
                patch("src.v2_debate.call_gemini_with_retry", side_effect=_mock_gemini_78),
                patch.dict(os.environ, {"MOCK_DEBATE": "false"}),
            ):
                score, _, _, _ = asyncio.run(v2_debate.run_debate_protocol(item_78, is_new_link=True))
        self.assertEqual(score, 72)
        roles_called = [c["role"] for c in calls_78]
        self.assertEqual(len(roles_called), 4)
        self.assertNotIn("Debate-Synthesis", roles_called)
        for c in calls_78:
            if c["role"].startswith("Debater-"):
                self.assertFalse(c["use_grounding"], f"{c['role']} must not use grounding")

    def test_main_noise_prefilter_drops_prereleases_and_dedups_repo_releases(self):
        from src.main import filter_noisy_assets

        assets = [
            {"url": "https://github.com/kubernetes/kubernetes/releases/tag/v1.39.0-alpha.0", "timestamp": "2026-12-04T00:00:00Z"},
            {"url": "https://github.com/crossplane/crossplane/releases/tag/v2.5.0-rc.1", "timestamp": "2026-12-03T00:00:00Z"},
            {"url": "https://github.com/hashicorp/terraform/releases/tag/v1.17.2", "timestamp": "2026-11-11T00:00:00Z"},
            {"url": "https://github.com/hashicorp/terraform/releases/tag/v1.17.3", "timestamp": "2026-12-02T00:00:00Z"},
            {"url": "https://example.com/post-1", "timestamp": "2026-12-01T00:00:00Z"},
            {"url": "https://example.com/post-2", "timestamp": "2026-11-20T00:00:00Z"},
        ]
        filtered, pre_dropped, rel_deduped = filter_noisy_assets(assets, max_links=2)
        self.assertEqual(pre_dropped, 2)
        self.assertEqual(rel_deduped, 1)
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["url"], "https://github.com/hashicorp/terraform/releases/tag/v1.17.3")
        self.assertEqual(filtered[1]["url"], "https://example.com/post-1")

    def test_curation_sources_no_duplicate_releases_or_commit_feeds(self):
        sources_path = os.path.join(REPO_ROOT, "data/curation_sources.yaml")
        with open(sources_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        feeds = [u for s in data.get("sources", []) for u in s.get("feeds", [])]
        watch = {r.lower() for s in data.get("sources", []) for r in s.get("github_repos_watch", [])}
        self.assertEqual([u for u in feeds if "/commits/" in u], [])
        dup_rel = []
        for u in feeds:
            m = re.search(r"github\.com/([^/]+/[^/]+)/releases\.atom", u)
            if m and m.group(1).lower() in watch:
                dup_rel.append(u)
        self.assertEqual(dup_rel, [])

    def test_rss_extractor_skips_undated_and_caps_per_feed(self):
        import asyncio
        import sys
        from datetime import datetime, timedelta
        from types import SimpleNamespace
        from unittest.mock import patch
        from src.config import MADRID_TZ

        class _FakeEntry(SimpleNamespace):
            def get(self, key, default=None):
                return getattr(self, key, default)

        now = datetime.now(MADRID_TZ)
        fake_feed = SimpleNamespace(
            bozo=False,
            feed={"title": "Test Feed"},
            entries=[
                _FakeEntry(link="https://example.com/undated", title="Undated", summary="No date"),
                _FakeEntry(link="https://example.com/old", title="Old", summary="Old", published_parsed=(now - timedelta(days=60)).timetuple()),
                _FakeEntry(link="https://example.com/new-1", title="New 1", summary="N1", published_parsed=(now - timedelta(days=3)).timetuple()),
                _FakeEntry(link="https://example.com/new-2", title="New 2", summary="N2", published_parsed=(now - timedelta(days=1)).timetuple()),
                _FakeEntry(link="https://example.com/new-3", title="New 3", summary="N3", published_parsed=(now - timedelta(days=2)).timetuple()),
            ],
        )

        class _FakeResp:
            content = b"<rss/>"

            def raise_for_status(self):
                return None

        class _FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, *args, **kwargs):
                return _FakeResp()

        fake_fp = SimpleNamespace(parse=lambda *args, **kwargs: fake_feed)
        with (
            patch.dict(sys.modules, {"feedparser": fake_fp}),
            patch.dict(os.environ, {"RSS_MAX_PER_FEED": "2"}),
            patch("httpx.AsyncClient", return_value=_FakeClient()),
        ):
            from src.ingestion_rss import RSSDataExtractor

            extractor = RSSDataExtractor()
            items = asyncio.run(extractor.fetch_links_since(now - timedelta(days=10), ["https://example.com/rss"]))

        self.assertEqual([i["url"] for i in items], ["https://example.com/new-2", "https://example.com/new-3"])

    def test_two_stage_triage_filters_before_deep_fetch(self):
        import asyncio
        from unittest.mock import patch
        from src.agentic_curator import _triage_assets_fast
        from src.gemini_utils import SESSION_TRACKER

        SESSION_TRACKER.reset()
        triage_calls = []

        async def _mock_triage(prompt, **kwargs):
            triage_calls.append(kwargs)
            return [
                {"idx": 0, "keep": True, "reason": "Core K8s operator"},
                {"idx": 1, "keep": False, "reason": "Corporate press release"},
            ]

        assets = [
            {"url": "https://nubenetes.com/videos/demo", "title": "Nubenetes Video", "source_type": "nubenetes"},
            {"url": "https://example.com/k8s-operator", "title": "K8s Operator Deep Dive", "source_type": "rss", "text": "CRD architecture"},
            {"url": "https://example.com/press", "title": "Press Release", "source_type": "rss", "text": "Quarterly news"},
        ]
        with patch("src.agentic_curator.call_gemini_with_retry", side_effect=_mock_triage):
            kept, filtered = asyncio.run(_triage_assets_fast(assets))

        self.assertEqual([a["url"] for a in kept], ["https://nubenetes.com/videos/demo", "https://example.com/k8s-operator"])
        self.assertIn("https://example.com/press", filtered)
        self.assertEqual(len(triage_calls), 1)
        self.assertTrue(triage_calls[0]["allow_free_tier"])
        self.assertTrue(triage_calls[0]["prefer_lite"])

    def test_deduplicate_markdown_headings_preserves_frontmatter_and_fences(self):
        from src.v2_optimizer import deduplicate_markdown_headings

        raw = (
            "---\n"
            "title: RAG & OKF\n"
            "description: \"# Test\"\n"
            "---\n\n"
            "# Title\n\n"
            "### The 2026 Hybrid Knowledge Stack Decision Framework\n\n"
            "```bash\n"
            "# The 2026 Hybrid Knowledge Stack Decision Framework\n"
            "echo ok\n"
            "```\n\n"
            "## The 2026 Hybrid Knowledge Stack Decision Framework\n"
            "## The 2026 Hybrid Knowledge Stack Decision Framework\n"
        )
        out = deduplicate_markdown_headings(raw)
        self.assertIn('description: "# Test"', out)
        self.assertIn("# The 2026 Hybrid Knowledge Stack Decision Framework\necho ok", out)
        self.assertIn("### The 2026 Hybrid Knowledge Stack Decision Framework", out)
        self.assertIn("## The 2026 Hybrid Knowledge Stack Decision Framework (1)", out)
        self.assertIn("## The 2026 Hybrid Knowledge Stack Decision Framework (2)", out)

    def test_decide_smart_injection_adds_blank_line_after_table(self):
        import asyncio
        from unittest.mock import patch
        from src.agentic_curator import AgenticCurator

        curator = AgenticCurator()
        content = (
            "## Evaluations\n\n"
            "| Tool | Notes |\n"
            "| :--- | :--- |\n"
            "| LangSmith | Tracing |\n\n"
            "## Tracing\n"
        )
        asset = {
            "url": "https://example.com/eval-guide",
            "title": "Eval Guide",
            "year": "2026",
            "description": "Practical evaluation guide.",
        }

        async def _fake_call(*args, **kwargs):
            return "## Evaluations"

        with patch("src.agentic_curator.call_gemini_with_retry", side_effect=_fake_call):
            updated = asyncio.run(curator.decide_smart_injection(content, asset))

        self.assertIn(
            "| LangSmith | Tracing |\n\n  - **(2026)** [Eval Guide](https://example.com/eval-guide)",
            updated,
        )

    def test_all_workflows_hardened_permissions_concurrency_timeout_and_sha_pins(self):
        import glob

        sha_re = re.compile(r"^[0-9a-fA-F]{40}$")
        wf_dir = os.path.join(REPO_ROOT, ".github/workflows")
        wf_files = sorted(glob.glob(os.path.join(wf_dir, "*.yml")))
        self.assertGreaterEqual(len(wf_files), 17)

        for wf_path in wf_files:
            wf_name = os.path.basename(wf_path)
            with open(wf_path, "r", encoding="utf-8") as f:
                raw = f.read()
            data = yaml.safe_load(raw)
            self.assertIsInstance(data, dict, f"{wf_name} is not a valid YAML mapping")

            jobs = data.get("jobs", {})
            self.assertTrue(jobs, f"{wf_name} defines no jobs")

            has_top_perms = "permissions" in data
            has_top_conc = "concurrency" in data

            for job_id, job in jobs.items():
                self.assertTrue(
                    has_top_perms or "permissions" in job,
                    f"{wf_name} job '{job_id}' missing explicit permissions",
                )
                self.assertTrue(
                    has_top_conc or "concurrency" in job,
                    f"{wf_name} job '{job_id}' missing explicit concurrency",
                )
                self.assertIn(
                    "timeout-minutes",
                    job,
                    f"{wf_name} job '{job_id}' missing timeout-minutes",
                )
                for step in job.get("steps", []):
                    uses = step.get("uses")
                    if not uses or uses.startswith("./") or uses.startswith("docker://"):
                        continue
                    self.assertIn("@", uses, f"{wf_name} uses unpinned action: {uses}")
                    _, ref = uses.rsplit("@", 1)
                    self.assertRegex(
                        ref,
                        sha_re,
                        f"{wf_name} action '{uses}' must be pinned to a 40-char commit SHA",
                    )


    def test_v2_portal_usability_signal_hygiene_and_topic_map(self):
        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            overrides_html = f.read()
        self.assertIn('popovertarget="nb-pop-blueprints"', overrides_html)

        with open(os.path.join(REPO_ROOT, "v2-docs/topic-map.md"), "r", encoding="utf-8") as f:
            topic_map = f.read()
        self.assertIn("nb-tm-controls", topic_map)
        self.assertIn('data-dim="Cloud Providers (Hyperscalers)"', topic_map)
        self.assertIn('data-dim="Platform &amp; Site Reliability"', topic_map)
        tm_cloud_match = re.search(
            r'<section class="topic-map-dim" data-dim="Cloud Providers \(Hyperscalers\)"[^>]*>.*?</section>',
            topic_map,
            re.DOTALL,
        )
        self.assertIsNotNone(tm_cloud_match, "Cloud Providers section missing from topic-map.md")
        self.assertIn("aws-databases.md", tm_cloud_match.group(0))
        tm_plat_match = re.search(
            r'<section class="topic-map-dim" data-dim="Platform &amp; Site Reliability"[^>]*>.*?</section>',
            topic_map,
            re.DOTALL,
        )
        self.assertIsNotNone(tm_plat_match, "Platform & Site Reliability section missing from topic-map.md")
        self.assertIn("monitoring.md", tm_plat_match.group(0))

        with open(os.path.join(REPO_ROOT, "v2-docs/tags.md"), "r", encoding="utf-8") as f:
            tags_txt = f.read()
        self.assertIn("nb-tags-controls", tags_txt)
        self.assertNotIn("{#case-study-2}", tags_txt)
        self.assertNotIn("{#cicd}", tags_txt)

        for digest_rel in ("v2-docs/tech-digest.md", "v2-docs/industry-digest.md"):
            with open(os.path.join(REPO_ROOT, digest_rel), "r", encoding="utf-8") as f:
                self.assertIn("nb-digest-controls", f.read(), f"{digest_rel} missing nb-digest-controls")
        for bad_slug in (
            "/Infrastructure as Code/",
            "/Security and Compliance/",
            "/xamarin/",
            "/stackstorm/",
            "/uncategorized/",
            "/newsql/",
            "/chef/",
        ):
            self.assertNotIn(bad_slug, topic_map, f"Ghost/redirect slug {bad_slug} leaked into topic-map.md")

        for rel in ("v2-docs/kubernetes.md", "v2-docs/sre.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn('class="v2-cat-intel"', txt, f"{rel} missing Category Intelligence Bar")
            self.assertIn('id="curated-resources"', txt, f"{rel} missing #curated-resources boundary marker")
            self.assertNotIn("[EN CONTENT]", txt, f"{rel} leaked [EN CONTENT] badge")
            self.assertNotIn("[YAML CONTENT]", txt, f"{rel} leaked [YAML CONTENT] badge")
            self.assertNotIn("[GO CONTENT]", txt, f"{rel} leaked [GO CONTENT] badge")
            self.assertNotIn("v2-sparkline", txt, f"{rel} still renders synthetic hash sparkline")
            h2_headings = re.findall(r"^##\s+(.+)$", txt, re.MULTILINE)
            if h2_headings:
                self.assertNotEqual(
                    h2_headings[0].strip(),
                    "Standard Reference",
                    f"{rel} must not lead with unclassified '## Standard Reference'",
                )

    def test_agentic_ai_stack_hub_registered_and_rendered(self):
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine

        slug = "agentic-ai-stack"
        self.assertIn(slug, NUBENETES_CATEGORIES)
        self.assertIn(slug, FAST_DIMS["AI"])
        self.assertEqual(DISPLAY_NAMES.get(slug), "Open-Source Agentic AI Stack")
        self.assertIn(slug, NewsDigestEngine.DIGEST_CATEGORIES["AI & Agents"])

        for cfg in ("mkdocs.yml", "v2-mkdocs.yml"):
            with open(os.path.join(REPO_ROOT, cfg), "r", encoding="utf-8") as f:
                self.assertIn("agentic-ai-stack.md", f.read(), f"{cfg} missing agentic-ai-stack.md")

        expected_urls = [
            "https://github.com/affaan-m/ECC",
            "https://github.com/DietrichGebert/ponytail",
            "https://github.com/codewhale-hq/Codewhale",
            "https://github.com/BigPizzaV3/CodexPlusPlus",
            "https://github.com/nanocoai/nanoclaw",
            "https://github.com/esengine/DeepSeek-Reasonix",
            "https://github.com/tt-a1i/archify",
            "https://github.com/mvanhorn/last30days-skill",
            "https://github.com/emilkowalski/skills",
            "https://github.com/ayghri/i-have-adhd",
            "https://github.com/alibaba/open-code-review",
            "https://github.com/virgiliojr94/book-to-skill",
            "https://github.com/KnowifyLab/Understand-Anything",
            "https://github.com/colbymchenry/codegraph",
            "https://github.com/DeusData/codebase-memory-mcp",
            "https://github.com/volcengine/OpenViking",
            "https://github.com/garrytan/gbrain",
            "https://github.com/rohitg00/agentmemory",
            "https://github.com/Panniantong/Agent-Reach",
            "https://github.com/heygen-com/hyperframes",
            "https://github.com/cheaper-inference/OmniRoute",
            "https://github.com/koala73/worldmonitor",
            "https://github.com/headroomlabs-ai/headroom",
            "https://github.com/tinyfish-io/tinyfish-cookbook",
        ]
        expected_pillars_by_file = {
            "docs/agentic-ai-stack.md": [
                "1. Agent Harnesses",
                "2. Agent Skills",
                "3. Agent Memory and Knowledge Graphs",
                "4. Agent Tools, Gateways and Context Compression",
            ],
            "v2-docs/agentic-ai-stack.md": [
                "1. Agent Harnesses",
                "2. Agent Skills",
                "3. Agent Memory And Knowledge Graphs",
                "4. Agent Tools Gateways And Context Compression",
            ],
        }

        for rel, expected_pillars in expected_pillars_by_file.items():
            full_path = os.path.join(REPO_ROOT, rel)
            self.assertTrue(os.path.exists(full_path), f"{rel} does not exist")
            with open(full_path, "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertNotIn("github.com/tt-ali/archify", txt, f"{rel} still contains broken tt-ali/archify typo")
            for pillar in expected_pillars:
                self.assertIn(f"## {pillar}", txt, f"{rel} missing pillar heading '## {pillar}'")
            for url in expected_urls:
                self.assertIn(url, txt, f"{rel} missing canonical URL {url}")
            self.assertIn("archived", txt.lower(), f"{rel} missing DeepSeek-Reasonix archive notice")

        with open(os.path.join(REPO_ROOT, "v2-docs/agentic-ai-stack.md"), "r", encoding="utf-8") as f:
            v2_txt = f.read()
        self.assertIn("resource_count: 24", v2_txt)
        self.assertIn("fresh_2025_2026_count: 24", v2_txt)
        self.assertIn('class="v2-cat-intel"', v2_txt)
        self.assertIn("The 4-Pillar Open-Source Agentic AI Stack", v2_txt)

    def test_lakehouse_databricks_snowflake_pillar_registered_and_rendered(self):
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine
        from src.cloud_landing_zone_blueprints import CLOUD_LANDING_ZONE_BLUEPRINTS

        slugs = ["lakehouse-data-platforms", "databricks", "snowflake"]
        svgs = [
            "docs/images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg",
            "docs/images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg",
            "docs/images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg",
        ]
        for svg in svgs:
            self.assertTrue(os.path.exists(os.path.join(REPO_ROOT, svg)), f"Missing SVG {svg}")

        for cfg in ("mkdocs.yml", "v2-mkdocs.yml"):
            with open(os.path.join(REPO_ROOT, cfg), "r", encoding="utf-8") as f:
                cfg_txt = f.read()
            for slug in slugs:
                self.assertIn(f"{slug}.md", cfg_txt, f"{cfg} missing {slug}.md")

        with open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), "r", encoding="utf-8") as f:
            overrides_txt = f.read()
        self.assertIn('popovertarget="nb-pop-lakehouse"', overrides_txt)

        for slug in slugs:
            fname = f"{slug}.md"
            self.assertIn(slug, NUBENETES_CATEGORIES)
            self.assertIn(slug, DISPLAY_NAMES)
            self.assertIn(slug, FAST_DIMS["Data & Advanced Analytics"])
            self.assertIn(slug, NewsDigestEngine.DIGEST_CATEGORIES["Data, Messaging & Storage"])
            self.assertIn(fname, CLOUD_LANDING_ZONE_BLUEPRINTS)
            self.assertIn(f"/{slug}/", overrides_txt)
            v1_path = os.path.join(REPO_ROOT, "docs", fname)
            v2_path = os.path.join(REPO_ROOT, "v2-docs", fname)
            self.assertTrue(os.path.exists(v1_path), f"Missing V1 {v1_path}")
            self.assertTrue(os.path.exists(v2_path), f"Missing V2 {v2_path}")
            with open(v2_path, "r", encoding="utf-8") as f:
                v2_txt = f.read()
            self.assertIn('class="v2-cat-intel"', v2_txt, f"{v2_path} missing Category Intelligence Bar")
            self.assertIn('id="curated-resources"', v2_txt, f"{v2_path} missing #curated-resources marker")
            self.assertIn(CLOUD_LANDING_ZONE_BLUEPRINTS[fname].splitlines()[0], v2_txt)

        with open(os.path.join(REPO_ROOT, "src/agentic_curator.py"), "r", encoding="utf-8") as f:
            curator_txt = f.read()
        for slug in slugs:
            self.assertIn(f"'{slug}'", curator_txt)

    def test_nutanix_hub_dhi_blueprint_and_curation_sources_registered(self):
        import xml.etree.ElementTree as ET
        from src.config import NUBENETES_CATEGORIES
        from src.fast_enrich import DIMENSIONS as FAST_DIMS, DISPLAY_NAMES
        from src.news_digest import NewsDigestEngine
        from src.cloud_landing_zone_blueprints import CLOUD_LANDING_ZONE_BLUEPRINTS

        svg_path = os.path.join(
            REPO_ROOT, "docs/images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg"
        )
        self.assertTrue(os.path.isfile(svg_path), f"Missing SVG {svg_path}")
        ET.parse(svg_path)
        svg_txt = open(svg_path, encoding="utf-8").read().lower()
        self.assertNotIn("linkedin.com", svg_txt)
        self.assertNotIn("licdn.com", svg_txt)

        for cfg in ("mkdocs.yml", "v2-mkdocs.yml"):
            cfg_txt = open(os.path.join(REPO_ROOT, cfg), encoding="utf-8").read()
            self.assertIn("nutanix.md", cfg_txt, f"{cfg} missing nutanix.md")

        overrides_txt = open(os.path.join(REPO_ROOT, "docs/overrides/main.html"), encoding="utf-8").read()
        self.assertIn('href="/nutanix/"', overrides_txt)

        self.assertIn("nutanix", NUBENETES_CATEGORIES)
        self.assertIn("nutanix", DISPLAY_NAMES)
        self.assertIn("nutanix", FAST_DIMS["The Container Stack"])
        self.assertIn("nutanix", NewsDigestEngine.DIGEST_CATEGORIES["Virtualization & Private Cloud"])
        self.assertIn("nutanix.md", CLOUD_LANDING_ZONE_BLUEPRINTS)

        curator_txt = open(os.path.join(REPO_ROOT, "src/agentic_curator.py"), encoding="utf-8").read()
        self.assertIn("'nutanix'", curator_txt)

        sources_txt = open(os.path.join(REPO_ROOT, "data/curation_sources.yaml"), encoding="utf-8").read()
        for expected in (
            '"nutanix"',
            "https://www.nutanix.dev/feed/",
            "UCWpj3JNtbBxs-7dFZk19dWA",
            "nutanix-cloud-native/cluster-api-provider-nutanix",
            "nutanix/terraform-provider-nutanix",
            "nutanix/ntnx-api-mcp-server",
        ):
            self.assertIn(expected, sources_txt)

        radar_txt = open(os.path.join(REPO_ROOT, "data/official_radar_channels.yaml"), encoding="utf-8").read()
        self.assertIn("UCWpj3JNtbBxs-7dFZk19dWA", radar_txt)

        v1_txt = open(os.path.join(REPO_ROOT, "docs/nutanix.md"), encoding="utf-8").read()
        v2_txt = open(os.path.join(REPO_ROOT, "v2-docs/nutanix.md"), encoding="utf-8").read()
        self.assertIn("nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg", v1_txt)
        self.assertIn('class="v2-cat-intel"', v2_txt)
        self.assertIn('id="curated-resources"', v2_txt)
        for token in ("VCF 9.x", "Nutanix", "Proxmox VE"):
            self.assertIn(token, v2_txt)

    def test_quicknav_closed_popovers_hidden_and_all_v2_internal_anchors_valid(self):
        import glob
        import markdown

        css = open(os.path.join(REPO_ROOT, "docs/static/v2_elite.css"), encoding="utf-8").read()
        self.assertIn(".nb-quicknav__menu:not(:popover-open)", css)
        self.assertIn("display: none !important;", css)
        self.assertIn(".nb-quicknav__menu--cols:popover-open", css)
        base_menu_m = re.search(r"\.nb-quicknav__menu\s*\{([^}]*)\}", css)
        self.assertIsNotNone(base_menu_m)
        self.assertNotIn("display: flex", base_menu_m.group(1))
        cols_menu_m = re.search(r"\.nb-quicknav__menu--cols\s*\{([^}]*)\}", css)
        self.assertIsNotNone(cols_menu_m)
        self.assertNotIn("display: grid", cols_menu_m.group(1))

        cache = {}
        def render_ids(rel):
            if rel in cache:
                return cache[rel]
            full = os.path.join(REPO_ROOT, "v2-docs", rel)
            if not os.path.exists(full):
                cache[rel] = None
                return None
            txt = open(full, encoding="utf-8").read()
            if txt.startswith("---\n"):
                parts = txt.split("\n---\n", 1)
                if len(parts) == 2:
                    txt = parts[1]
            # Strip :prefix-icon: shortcodes on heading lines to match MkDocs Material's
            # toc slug output without importing mkdocs-material in lightweight CI.
            cleaned = re.sub(
                r"(?m)^(#{1,6}\s+.*)$",
                lambda m: re.sub(r":[a-z0-9]+-[a-z0-9_-]+:", "", m.group(1)),
                txt,
            )
            md_inst = markdown.Markdown(
                extensions=[
                    "admonition", "pymdownx.details", "pymdownx.superfences",
                    "attr_list", "md_in_html", "toc",
                    "pymdownx.tabbed", "pymdownx.mark", "tables",
                ],
                extension_configs={
                    "toc": {"permalink": True},
                },
            )
            html_out = md_inst.convert(cleaned)
            ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html_out))
            ids.update(re.findall(r'\bid=["\']([^"\']+)["\']', txt))
            cache[rel] = ids
            return ids

        asset_exts = (".svg", ".png", ".webp", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".json", ".txt", ".xml", ".css", ".js", ".woff2")
        broken = []
        v2_root = os.path.join(REPO_ROOT, "v2-docs")
        for path in sorted(glob.glob(os.path.join(v2_root, "**/*.md"), recursive=True)):
            rel = os.path.relpath(path, v2_root)
            txt = open(path, encoding="utf-8").read()
            self.assertNotIn("{{__BP_FIRST_ANCHOR__}}", txt, f"Unresolved blueprint placeholder in {rel}")
            hrefs = re.findall(r'href=["\']([^"\']+)["\']', txt)
            md_links = re.findall(r'(?<!!)\[[^\]]+\]\(([^)\s]+)\)', txt)
            for raw in hrefs + md_links:
                u = raw.strip()
                if not u or u.startswith(("mailto:", "javascript:", "tel:")):
                    continue
                if u.startswith(("http://", "https://")):
                    if u.startswith("https://nubenetes.com"):
                        u = u[len("https://nubenetes.com"):] or "/"
                    else:
                        continue
                path_no_q = u.partition("#")[0].partition("?")[0]
                if path_no_q.lower().endswith(asset_exts) or u.startswith(("/api/", "/images/", "images/")):
                    continue
                if u.startswith("/v1/"):
                    v1_sub = path_no_q[len("/v1/"):].strip("/")
                    v1_cands = ["docs/index.md"] if not v1_sub else [f"docs/{v1_sub}.md", f"docs/{v1_sub}/index.md"]
                    if not any(os.path.exists(os.path.join(REPO_ROOT, c)) for c in v1_cands):
                        broken.append((rel, raw, "MISSING_V1_PAGE"))
                    continue
                if u.startswith("#"):
                    frag = u[1:]
                    if not frag:
                        continue
                    ids = render_ids(rel)
                    if ids is not None and frag not in ids:
                        broken.append((rel, raw, "MISSING_SAME_PAGE_ANCHOR"))
                    continue
                _, _, frag = u.partition("#")
                if not path_no_q:
                    if frag:
                        ids = render_ids(rel)
                        if ids is not None and frag not in ids:
                            broken.append((rel, raw, "MISSING_QUERY_ANCHOR"))
                    continue
                if path_no_q.startswith("/"):
                    clean_p = path_no_q.strip("/")
                    cands = ["index.md"] if not clean_p else [f"{clean_p}.md", os.path.join(clean_p, "index.md")]
                else:
                    norm_p = os.path.normpath(os.path.join(os.path.dirname(rel), path_no_q))
                    cands = [norm_p] if norm_p.endswith(".md") else [f"{norm_p}.md", os.path.join(norm_p, "index.md")]
                target_rel = next((c for c in cands if os.path.exists(os.path.join(v2_root, c))), None)
                if not target_rel:
                    broken.append((rel, raw, f"MISSING_V2_PAGE cands={cands}"))
                elif frag:
                    t_ids = render_ids(target_rel)
                    if t_ids is not None and frag not in t_ids:
                        broken.append((rel, raw, f"MISSING_ANCHOR_IN_{target_rel}"))

        self.assertEqual(broken, [], f"Broken V2 internal links/anchors: {broken}")

    def test_azure_platform_engineering_lab_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_azure_platform_engineering_lab_golden_paths.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing Azure Platform Engineering Lab SVG")
        ET.parse(svg_path)

        v2_iac_path = os.path.join(REPO_ROOT, "v2-docs", "iac.md")
        with open(v2_iac_path, "r", encoding="utf-8") as f:
            iac_md = f.read()
        for token in (
            "## Architectural Blueprint: Self-Service Azure Platform Engineering Lab",
            "web-app-v1",
            "container-app-v1",
            "aks-workload-v1",
            "AZURE_ABSENT",
            "https://github.com/Jamonygr/azure-platform-engineering-lab",
            "https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md",
        ):
            self.assertIn(token, iac_md)
        self.assertNotIn("lnkd.in", iac_md)
        self.assertNotIn("linkedin.com", iac_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 104)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "azure platform engineering lab" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 Azure Platform Engineering Lab blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertIn("https://github.com/Jamonygr/azure-platform-engineering-lab", bp["repo_urls"])
        self.assertNotIn("AI & MLOps", bp["roles"])

    def test_azure_devops_dual_pipeline_terraform_nginx_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_azure_devops_dual_pipeline_terraform_nginx_vm.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing Azure DevOps dual-pipeline SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_text = f.read()
        self.assertNotIn("genric_template", svg_text)
        self.assertNotIn("linkedin.com", svg_text)

        v2_cicd_path = os.path.join(REPO_ROOT, "v2-docs", "cicd.md")
        with open(v2_cicd_path, "r", encoding="utf-8") as f:
            cicd_md = f.read()
        for token in (
            "## Architectural Blueprint: Decoupled Dual-Pipeline Azure DevOps CI and CD",
            "azure-pipelines-infra.yml",
            "azure-pipelines-app.yml",
            "PublishPipelineArtifact@1",
            "CopyFilesOverSSH@0",
            "nginx -t",
        ):
            self.assertIn(token, cicd_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 105)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "dual-pipeline" in bp["title"].lower() and "nginx" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 Azure DevOps dual-pipeline blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertIn("Azure", bp["clouds"])
        self.assertIn("Platform & IaC", bp["roles"])
        self.assertNotIn("AI & MLOps", bp["roles"])

    def test_blueprint_svg_intrinsic_dimensions_and_no_excess_whitespace(self):
        import markdown

        css_path = os.path.join(REPO_ROOT, "docs", "static", "v2_elite.css")
        with open(css_path, "r", encoding="utf-8") as f:
            css_txt = f.read()

        # Global .devops-stack-image must not force portrait 1164/1216 letterboxing onto landscape SVGs.
        base_m = re.search(r"\.devops-stack-image\s*\{([^}]+)\}", css_txt)
        self.assertIsNotNone(base_m)
        self.assertIn("aspect-ratio: auto;", base_m.group(1))
        self.assertNotIn("1164 / 1216", base_m.group(1))
        self.assertIn('.devops-stack-image[src$="devops-big-picture.svg"]', css_txt)

        # Verify VMware exit blueprint embeds explicit intrinsic dimensions and compiles cleanly.
        vmware_path = os.path.join(REPO_ROOT, "v2-docs", "vmware-exit-virtualization.md")
        with open(vmware_path, "r", encoding="utf-8") as f:
            vm_md = f.read()
        self.assertIn(
            'nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-image width="1600" height="1120" }',
            vm_md,
        )
        rendered_html = markdown.markdown(vm_md[:4500], extensions=["extra", "admonition", "toc"])
        self.assertIn('width="1600"', rendered_html)
        self.assertIn('height="1120"', rendered_html)

        # Ensure zero 3+ consecutive newline runs outside fenced code blocks across all V2 category hubs.
        fence_re = re.compile(r"```[\s\S]*?```")
        bad_pages = []
        v2_root = os.path.join(REPO_ROOT, "v2-docs")
        skip_non_category = {"index.md", "industry-digest.md", "tech-digest.md"}
        for name in sorted(os.listdir(v2_root)):
            if not name.endswith(".md") or name in skip_non_category:
                continue
            with open(os.path.join(v2_root, name), "r", encoding="utf-8") as f:
                txt = f.read()
            # Use a non-empty sentinel so adjacent \n\n around a removed code fence do not merge falsely.
            stripped = fence_re.sub("FENCED_CODE_BLOCK", txt)
            if re.search(r"\n{3,}", stripped):
                bad_pages.append(name)
        self.assertEqual(bad_pages, [], f"V2 pages with excessive blank lines: {bad_pages}")

    def test_foundry_byo_aks_blueprint_and_personal_source_tags(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_microsoft_foundry_byo_aks_kata_agt_mcp.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing Foundry BYO AKS SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        self.assertNotIn("linkedin.com", svg_txt)
        self.assertNotIn("licdn.com", svg_txt)

        repo_url = "https://github.com/lyantovski/foundry-hosted-agents-on-aks"
        medium_url = (
            "https://medium.com/@lioryantovski/"
            "microsoft-foundry-hosted-agents-on-aks-bring-your-own-aks-cluster-foundry-will-provide-a-control-de64326331a6"
        )

        v2_ai_path = os.path.join(REPO_ROOT, "v2-docs", "ai-agents-mcp.md")
        with open(v2_ai_path, "r", encoding="utf-8") as f:
            ai_md = f.read()
        for token in (
            "## Architectural Blueprint: Microsoft Foundry Hosted Agents on Bring-Your-Own AKS",
            "KataVmIsolation",
            "foundry-egress-proxy",
            "delete_order",
            "standby_pool",
            repo_url,
            medium_url,
        ):
            self.assertIn(token, ai_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 106)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "bring-your-own aks" in bp["title"].lower() and "kata" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 Foundry BYO AKS blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertFalse(bp["on_homepage"])
        self.assertIn("Azure", bp["clouds"])
        self.assertIn("Kubernetes & CNCF", bp["clouds"])
        self.assertIn("AI & MLOps", bp["roles"])
        self.assertIn("Security & Governance", bp["roles"])
        self.assertIn(repo_url, bp["repo_urls"])
        self.assertIn(repo_url, bp["personal_repo_urls"])
        self.assertIn(medium_url, bp["medium_article_urls"])

        personal_repo_bps = [b for b in bp_data["blueprints"] if b.get("personal_repo_urls")]
        medium_bps = [b for b in bp_data["blueprints"] if b.get("medium_article_urls")]
        self.assertGreaterEqual(len(personal_repo_bps), 3, "Expected >= 3 GitHub Personal Repo blueprints")
        self.assertGreaterEqual(len(medium_bps), 3, "Expected >= 3 Medium Personal Article blueprints")
        for expected_repo in (
            repo_url,
            "https://github.com/Jamonygr/azure-platform-engineering-lab",
            "https://github.com/roie9876/azure-fde",
        ):
            self.assertTrue(
                any(expected_repo in b["personal_repo_urls"] for b in personal_repo_bps),
                f"Missing personal repo {expected_repo} in blueprints.json",
            )

        gallery_path = os.path.join(REPO_ROOT, "v2-docs", "blueprints.md")
        with open(gallery_path, "r", encoding="utf-8") as f:
            gallery_md = f.read()
        self.assertIn('data-bp-filter="GitHub Personal Repo"', gallery_md)
        self.assertIn('data-bp-filter="Medium Personal Article"', gallery_md)
        self.assertIn("✍️ Article ↗", gallery_md)

    def test_azure_container_hosting_decision_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_azure_app_service_vs_container_apps_vs_aks.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing App Service vs Container Apps vs AKS SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in ("linkedin.com", "lnkd.in", "licdn.com", "/es-es/"):
            self.assertNotIn(forbidden, svg_txt)

        v2_azure_path = os.path.join(REPO_ROOT, "v2-docs", "azure.md")
        with open(v2_azure_path, "r", encoding="utf-8") as f:
            azure_md = f.read()
        for token in (
            "## Architectural Blueprint: Azure App Service vs. Azure Container Apps vs. AKS — Choose by What Your Team Can Operate",
            "```mermaid",
            "flowchart TD",
            "https://learn.microsoft.com/en-us/azure/architecture/guide/choose-azure-container-service",
            "https://learn.microsoft.com/en-us/azure/architecture/guide/container-service-general-considerations",
            "AKS Automatic",
            "Private Endpoints",
            "Consumption",
        ):
            self.assertIn(token, azure_md)
        self.assertNotIn("/es-es/azure/architecture/guide/", azure_md)
        self.assertNotIn("lnkd.in", azure_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 107)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "app service vs. azure container apps vs. aks" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 Azure Container Hosting blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertEqual(bp["category_slug"], "azure")
        self.assertFalse(bp["on_homepage"])
        self.assertIn("Azure", bp["clouds"])
        self.assertIn("Kubernetes & CNCF", bp["clouds"])
        for role in ("Platform & IaC", "Kubernetes & SRE", "Security & Governance", "FinOps & Strategy"):
            self.assertIn(role, bp["roles"])
        self.assertNotIn("AI & MLOps", bp["roles"])

    def test_kubernetes_v1_38_ai_agents_dra_dynamic_pods_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing Kubernetes v1.38 AI Agents SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in (
            "linkedin.com", "lnkd.in", "licdn.com", "particiones", "tu turno",
        ):
            self.assertNotIn(forbidden, svg_txt)
        self.assertNotIn("réplicas en bloque", svg_txt)

        v2_rel_path = os.path.join(REPO_ROOT, "v2-docs", "kubernetes-releases.md")
        with open(v2_rel_path, "r", encoding="utf-8") as f:
            rel_md = f.read()
        for token in (
            "## Architectural Blueprint: Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs",
            "https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/",
            "https://nikila.dev/devops/kubernetes-v1-38-field-guide/",
            "DRAPartitionableDevices",
            "KEP-4815",
            "KEP-5075",
            "KEP-5007",
            "KEP-6276",
            "KEP-2837",
            "KEP-3157",
            "KEP-4006",
            "KEP-5972",
            "KEP-6395",
            "WatchList",
            "v5.channel.k8s.io",
            "--subresource=resize",
            "DynamicContainers",
            "DynamicNodeLocalEphemeralVolumes",
            "WorkloadWithDeployment",
            "Agent Substrate",
        ):
            self.assertIn(token, rel_md)
        self.assertNotIn("lnkd.in", rel_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 108)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "lotus of the heart" in bp["title"].lower() and "ai agents" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 consolidated K8s v1.38 AI blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertEqual(bp["category_slug"], "kubernetes-releases")
        self.assertFalse(bp["on_homepage"])
        self.assertIn("Kubernetes & CNCF", bp["clouds"])
        self.assertNotIn("GCP", bp["clouds"])
        self.assertIn("Platform & IaC", bp["roles"])
        self.assertIn("Kubernetes & SRE", bp["roles"])
        self.assertIn("AI & MLOps", bp["roles"])

    def test_azure_blob_storage_top_to_bottom_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_azure_blob_storage_top_to_bottom_hierarchy.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing Azure Blob Storage top-to-bottom SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in ("linkedin.com", "lnkd.in"):
            self.assertNotIn(forbidden, svg_txt)

        v2_azure_path = os.path.join(REPO_ROOT, "v2-docs", "azure.md")
        with open(v2_azure_path, "r", encoding="utf-8") as f:
            azure_md = f.read()
        for token in (
            "## Architectural Blueprint: Azure Blob Storage Top-to-Bottom Hierarchy — Storage Account, Containers, Block vs. Append vs. Page Blobs, Access Tiers and Zero-Trust Non-Negotiables",
            "Block Blobs",
            "Append Blobs",
            "Page Blobs",
            "allowSharedKeyAccess",
            "privatelink.blob.core.windows.net",
            "https://learn.microsoft.com/en-us/azure/storage/common/storage-account-overview",
            "https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-overview",
            "https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blob-pageblob-overview",
            "https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview",
        ):
            self.assertIn(token, azure_md)
        self.assertNotIn("lnkd.in", azure_md)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 109)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "azure blob storage top-to-bottom blueprint" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 Azure Blob Storage blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertEqual(bp["category_slug"], "azure")
        self.assertFalse(bp["on_homepage"])
        self.assertEqual(bp["clouds"], ["Azure"])
        for role in ("Platform & IaC", "Kubernetes & SRE", "Security & Governance", "FinOps & Strategy"):
            self.assertIn(role, bp["roles"])
        self.assertNotIn("AI & MLOps", bp["roles"])

    def test_gcp_waf_agentic_ai_reliability_blueprint_and_curated_link_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_gcp_waf_agentic_ai_reliability.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing GCP WAF Agentic AI Reliability SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in ("linkedin.com", "lnkd.in"):
            self.assertNotIn(forbidden, svg_txt)

        target_url = "https://docs.cloud.google.com/architecture/framework/perspectives/agentic-ai/reliability"
        for rel in ("docs/GoogleCloudPlatform.md", "v2-docs/GoogleCloudPlatform.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn(target_url, txt, f"{rel} missing GCP WAF Agentic AI Reliability URL")
            self.assertIn("monolithic", txt.lower())
            self.assertIn("SNAT", txt)
            self.assertIn("idempotency", txt.lower())
            self.assertIn("OpenTelemetry", txt)
            self.assertNotIn("lnkd.in", txt)
            self.assertNotIn("linkedin.com", txt)

        with open(os.path.join(REPO_ROOT, "v2-docs", "GoogleCloudPlatform.md"), "r", encoding="utf-8") as f:
            v2_gcp = f.read()
        self.assertIn(
            "## Architectural Blueprint: Google Cloud Well-Architected Framework for Agentic AI Reliability — Deconstructing Monolithic Agents, Resilient State, Fault Tolerance, Non-Deterministic Evals and Deterministic Boundaries",
            v2_gcp,
        )
        self.assertIn("Deconstruct Monolithic Agents", v2_gcp)

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 110)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "google cloud well-architected framework: agentic ai reliability" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 GCP WAF Agentic AI Reliability blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertEqual(bp["category_slug"], "GoogleCloudPlatform")
        self.assertFalse(bp["on_homepage"])
        self.assertIn("GCP", bp["clouds"])
        for role in ("Kubernetes & SRE", "AI & MLOps", "Security & Governance"):
            self.assertIn(role, bp["roles"])

    def test_local_first_p2p_agentic_reliability_trac_blueprint_invariants(self):
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(
            REPO_ROOT,
            "docs",
            "images",
            "nubenetes_cloud_vs_local_first_p2p_agentic_reliability.svg",
        )
        self.assertTrue(os.path.isfile(svg_path), "Missing local-first P2P agentic reliability SVG")
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in ("linkedin.com", "lnkd.in"):
            self.assertNotIn(forbidden, svg_txt)

        agent_hub_url = "https://github.com/Trac-Systems/agent-hub"
        intercom_url = "https://github.com/Trac-Systems/intercom"
        for rel in ("docs/ai-agents-mcp.md", "v2-docs/ai-agents-mcp.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                txt = f.read()
            self.assertIn(agent_hub_url, txt, f"{rel} missing Trac AgentHub URL")
            self.assertIn(intercom_url, txt, f"{rel} missing Trac Intercom URL")
            self.assertIn("Local-First", txt)
            self.assertIn("Ed25519", txt)
            self.assertIn("Hyperswarm", txt)
            self.assertNotIn("lnkd.in", txt)

        with open(os.path.join(REPO_ROOT, "v2-docs", "ai-agents-mcp.md"), "r", encoding="utf-8") as f:
            v2_ai = f.read()
        self.assertIn(
            "## Architectural Blueprint: Cloud-Managed vs. Local-First and Peer-to-Peer Agentic Reliability — Control-Plane Independence, Owner-Held Fail-Closed Boundaries and Signed Peer Transport",
            v2_ai,
        )
        self.assertIn("AGENT_HUB_COUNTER=off", v2_ai)
        self.assertIn("## Local-first And P2P Agent Runtimes", v2_ai)

        with open(os.path.join(REPO_ROOT, "v2-docs", "GoogleCloudPlatform.md"), "r", encoding="utf-8") as f:
            v2_gcp = f.read()
        self.assertIn(
            "ai-agents-mcp.md#architectural-blueprint-cloud-managed-vs-local-first-and-peer-to-peer-agentic-reliability-control-plane-independence-owner-held-fail-closed-boundaries-and-signed-peer-transport",
            v2_gcp,
        )

        bp_json_path = os.path.join(REPO_ROOT, "v2-docs", "api", "blueprints.json")
        with open(bp_json_path, "r", encoding="utf-8") as f:
            bp_data = json.load(f)
        self.assertGreaterEqual(bp_data["count"], 111)
        matches = [
            bp for bp in bp_data["blueprints"]
            if "cloud-managed vs. local-first and peer-to-peer agentic reliability" in bp["title"].lower()
        ]
        self.assertEqual(len(matches), 1, f"Expected 1 local-first P2P reliability blueprint, found {len(matches)}")
        bp = matches[0]
        self.assertEqual(bp["category_slug"], "ai-agents-mcp")
        self.assertFalse(bp["on_homepage"])
        self.assertIn("EU Sovereign & On-Prem", bp["clouds"])
        self.assertIn("Kubernetes & CNCF", bp["clouds"])
        for role in ("Kubernetes & SRE", "AI & MLOps", "Security & Governance"):
            self.assertIn(role, bp["roles"])
        self.assertIn(agent_hub_url, bp["repo_urls"])
        self.assertEqual(bp["personal_repo_urls"], [])

    def test_capi_rke2_fleet_blueprint_and_brechas_es_integration(self):
        """Blueprint #112 (GitOps+CAPI+RKE2) and brechas.es (EU Spain + MCP + curation sources) stay synced."""
        import xml.etree.ElementTree as ET

        svg_path = os.path.join(REPO_ROOT, "docs", "images", "nubenetes_capi_gitops_rke2_onprem_fleet.svg")
        self.assertTrue(os.path.isfile(svg_path))
        ET.parse(svg_path)
        with open(svg_path, "r", encoding="utf-8") as f:
            svg_txt = f.read().lower()
        for forbidden in ("linkedin.com", "lnkd.in", "licdn.com"):
            self.assertNotIn(forbidden, svg_txt)

        for rel in ("docs/rancher.md", "v2-docs/rancher.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                rtxt = f.read()
            self.assertIn("nubenetes_capi_gitops_rke2_onprem_fleet.svg", rtxt)
            self.assertIn("https://github.com/kubernetes-sigs/cluster-api", rtxt)
            self.assertIn("CAPRKE2", rtxt)
            if rel.startswith("v2-docs/"):
                self.assertIn("MachineHealthCheck", rtxt)

        for rel in ("docs/eu-cloud-spain.md", "v2-docs/eu-cloud-spain.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                stxt = f.read()
            self.assertIn("https://brechas.es", stxt)
            self.assertIn("https://github.com/midudev/brechas.es", stxt)
            self.assertIn("MCP", stxt)
            if rel.startswith("v2-docs/"):
                self.assertNotIn("[==midudev/brechas.es:", stxt)
                self.assertNotIn("🌟🌟🌟🌟🌟🌟", stxt)

        with open(os.path.join(REPO_ROOT, "v2-docs", "eu-cloud-spain.md"), "r", encoding="utf-8") as f:
            self.assertIn("[SPANISH CONTENT]", f.read())

        with open(os.path.join(REPO_ROOT, "v2-docs", "tags.md"), "r", encoding="utf-8") as f:
            self.assertNotIn("🌟🌟🌟🌟🌟🌟", f.read())

        from src.inventory_manager import load_inventory
        inv = load_inventory()
        self.assertNotIn("https://github.com/midudev/brechas.es", inv)
        self.assertEqual(inv["https://brechas.es"]["stars"], 5)
        self.assertGreaterEqual(inv["https://brechas.es"]["gh_stars"], 150)
        bad_stars = [
            (u, e.get("stars"))
            for u, e in inv.items()
            if isinstance(e, dict) and isinstance(e.get("stars"), (int, float)) and e["stars"] > 5
        ]
        self.assertEqual(bad_stars, [], f"Inventory entries with curator stars > 5: {bad_stars}")

        with open(os.path.join(REPO_ROOT, "v2-docs", "index.md"), "r", encoding="utf-8") as f:
            idx_txt = f.read()
        self.assertIn('class="nb-cyber-spotlight"', idx_txt)
        self.assertIn('<nav class="nb-cyber-spotlight__actions"', idx_txt)
        import re
        self.assertEqual(len(re.findall(r'<span class="nb-cyber-pill(?:\s|")', idx_txt)), 9)
        self.assertNotIn("nb-cyber-spotlight__btn--mcp", idx_txt)
        self.assertLess(idx_txt.index('class="nb-cyber-spotlight"'), idx_txt.index("## Trending Now"))
        for token in (
            "https://eurepoc.eu",
            "https://eurepoc.eu/database/",
            "https://brechas.es",
            "https://brechas.es/conectar/",
            "https://bonjourlafuite.eu.org",
            "https://bonjourlafuite.eu.org/feed.xml",
            "https://ukdatabreachtracker.co.uk",
            "https://ukdatabreachtracker.co.uk/llms.txt",
            "https://datalekt.nl",
            "https://datalekt.nl/feed/",
            "https://swissthreatwatch.ch",
            "https://swissthreatwatch.ch/feed.xml",
            "https://www.cyberinfo.no",
            "https://www.enforcementtracker.com",
            "https://cert-agid.gov.it",
            "https://cert-agid.gov.it/feed/",
            "/eu-sovereign-cloud/#pan-european-cyber-and-breach-intelligence",
        ):
            self.assertIn(token, idx_txt)

        eu_radar_spec = (
            ("eu-sovereign-cloud.md", "https://eurepoc.eu", None),
            ("eu-cloud-spain.md", "https://brechas.es", "[SPANISH CONTENT]"),
            ("eu-cloud-france.md", "https://bonjourlafuite.eu.org", "[FRENCH CONTENT]"),
            ("eu-cloud-uk.md", "https://ukdatabreachtracker.co.uk", None),
            ("eu-cloud-benelux.md", "https://datalekt.nl", "[DUTCH CONTENT]"),
            ("eu-cloud-switzerland-dach.md", "https://swissthreatwatch.ch", None),
            ("eu-cloud-nordics.md", "https://www.cyberinfo.no", "[NORWEGIAN CONTENT]"),
            ("eu-cloud-germany.md", "https://www.enforcementtracker.com", None),
            ("eu-cloud-italy.md", "https://cert-agid.gov.it", "[ITALIAN CONTENT]"),
        )
        for fname, url, lang_tag in eu_radar_spec:
            self.assertIn(url, inv, f"Missing in inventory: {url}")
            self.assertLessEqual(inv[url]["stars"], 5)
            with open(os.path.join(REPO_ROOT, "docs", fname), "r", encoding="utf-8") as f:
                self.assertIn(url, f.read(), f"Missing {url} in docs/{fname}")
            with open(os.path.join(REPO_ROOT, "v2-docs", fname), "r", encoding="utf-8") as f:
                v2_txt = f.read()
            self.assertIn(url, v2_txt, f"Missing {url} in v2-docs/{fname}")
            if lang_tag:
                self.assertIn(lang_tag, v2_txt, f"Missing {lang_tag} in v2-docs/{fname}")

        for xref in ("docs/neoclouds-europe.md", "docs/devsecops.md"):
            with open(os.path.join(REPO_ROOT, xref), "r", encoding="utf-8") as f:
                xtxt = f.read()
            self.assertIn("https://eurepoc.eu", xtxt) if xref.endswith("devsecops.md") else self.assertIn("/eu-sovereign-cloud/", xtxt)
            self.assertIn("/eu-cloud-france/", xtxt)
            self.assertIn("/eu-cloud-italy/", xtxt)

        for rel in ("docs/devsecops.md", "docs/ai-agents-mcp.md"):
            with open(os.path.join(REPO_ROOT, rel), "r", encoding="utf-8") as f:
                self.assertIn("https://brechas.es", f.read())

        with open(os.path.join(REPO_ROOT, "data", "curation_sources.yaml"), "r", encoding="utf-8") as f:
            cs_txt = f.read()
        for feed in (
            "https://brechas.es/rss.xml",
            "https://eurepoc.eu/feed/",
            "https://bonjourlafuite.eu.org/feed.xml",
            "https://ukdatabreachtracker.co.uk/feed/",
            "https://cert-agid.gov.it/feed/",
            "https://datalekt.nl/feed/",
            "https://swissthreatwatch.ch/feed.xml",
        ):
            self.assertIn(feed, cs_txt)
        self.assertIn("midudev/brechas.es", cs_txt)
        self.assertIn("kubernetes-sigs/cluster-api", cs_txt)
        self.assertIn("rancher/cluster-api-provider-rke2", cs_txt)
        self.assertIn("rancher/turtles", cs_txt)

    def test_youtube_mosaic_v1_v2_alignment_and_svg_css_isolation(self):
        """V1 & V2 YouTube mosaics stay Mandate-19/23 synced with isolated SVG & Flexbox CSS."""
        from src.reorganize_mosaic import (
            build_v1_mosaic_markdown_from_channels,
            build_v2_mosaic_markdown_from_channels,
            load_inventory_channels,
        )

        with open(os.path.join(REPO_ROOT, "docs", "static", "v2_elite.css"), "r", encoding="utf-8") as f:
            v2_css = f.read()
        self.assertIn('.md-typeset center img[src$=".svg"]:not(.channel-logo)', v2_css)
        self.assertNotIn('.md-typeset center img[src$=".svg"] {', v2_css)
        self.assertIn(".mosaic-cat-block > p:not(.mosaic-cat-label)", v2_css)
        self.assertIn("display: flex;", v2_css)
        self.assertIn("flex-wrap: wrap;", v2_css)
        self.assertIn(".mosaic-cat-block img.channel-logo", v2_css)

        with open(os.path.join(REPO_ROOT, "docs", "static", "extra.css"), "r", encoding="utf-8") as f:
            v1_css = f.read()
        self.assertIn('.md-typeset center a > img[style*="width:7%"]:not(.channel-logo)', v1_css)
        self.assertIn("aspect-ratio: 1 / 1;", v1_css)
        self.assertIn("object-fit: contain;", v1_css)

        with open(os.path.join(REPO_ROOT, "scripts", "mkdocs_hooks.py"), "r", encoding="utf-8") as f:
            hooks_txt = f.read()
        m_assets = re.search(r"_VERSIONED_ASSETS\s*=\s*\(([^)]+)\)", hooks_txt)
        self.assertIsNotNone(m_assets)
        self.assertIn('"extra.css"', m_assets.group(1))
        self.assertIn('"v2_elite.css"', m_assets.group(1))

        channels = load_inventory_channels()
        self.assertGreaterEqual(len(channels), 140)
        for ch in channels:
            img_path = os.path.join(REPO_ROOT, "docs", ch["image"])
            self.assertTrue(os.path.isfile(img_path), f"Missing mosaic logo: {img_path}")

        with open(os.path.join(REPO_ROOT, "docs", "index.md"), "r", encoding="utf-8") as f:
            v1_idx = f.read()
        with open(os.path.join(REPO_ROOT, "v2-docs", "index.md"), "r", encoding="utf-8") as f:
            v2_idx = f.read()

        expected_v1 = build_v1_mosaic_markdown_from_channels(channels)
        expected_v2 = build_v2_mosaic_markdown_from_channels(channels)
        self.assertIn(expected_v1, v1_idx)
        self.assertIn(expected_v2, v2_idx)

    def test_v2_optimizer_slugify_matches_markdown_without_markdown_import(self):
        from markdown.extensions.toc import slugify as md_slugify
        from src.v2_optimizer import _slugify_toc_heading

        with open(os.path.join(REPO_ROOT, "src", "v2_optimizer.py"), "r", encoding="utf-8") as f:
            src_txt = f.read()
        self.assertIsNone(
            re.search(r"^\s*(?:from\s+markdown\b|import\s+markdown\b)", src_txt, re.MULTILINE),
            "src/v2_optimizer.py must not import third-party 'markdown' (absent on slim 04.1/04.2/01.3/01.4 CI runners)",
        )

        samples = [
            "Architectural Blueprint: Snowflake & Iceberg",
            "Podcasts (Español) — Autenticación Cross-Tenant",
            "CI/CD & GitOps: 2026 -- Production Guide",
            "žlutý kůň úpěl ďábelské ódy",
            "Multi-Cloud 3-Tier Security (AWS, Azure, GCP)",
            "Azure App Service vs. Container Apps vs. AKS?",
        ]
        for s in samples:
            self.assertEqual(_slugify_toc_heading(s, "-"), md_slugify(s, "-"), f"Mismatch for {s!r}")

    def test_hijacked_redirect_guard_three_layers(self):
        from src.gemini_utils import is_invalid_or_generic_redirect

        # Layer 1a: Previously confirmed hijacked domains are explicitly blocked
        for bad_url in (
            "https://liveslot168-rtpp.cyou/ls168-fld",
            "https://gavang18.tv",
            "https://gavangtvttbde.tv",
            "https://xoilac11.me",
            "https://xoilacvae.cc",
            "https://tintucbongda.biz",
            "https://utsuwafd.com",
        ):
            is_bad, reason = is_invalid_or_generic_redirect("", bad_url)
            self.assertTrue(is_bad, f"Expected confirmed hijacked URL to be blocked: {bad_url}")
            self.assertTrue(reason)

        # Layer 1b: Unseen gambling/pirated-sports host patterns & burner TLDs
        for bad_url in (
            "https://slot88.xyz",
            "https://situsgacor.com",
            "https://xoilac99.tv",
            "https://gavang24.tv",
            "https://bongda88.net",
            "https://casino777.org",
            "https://totallynew.cyou/promo",
            "https://totallynew.cfd",
            "https://totallynew.sbs",
        ):
            is_bad, reason = is_invalid_or_generic_redirect("", bad_url)
            self.assertTrue(is_bad, f"Expected spam host/TLD to be blocked: {bad_url}")
            self.assertIn(reason, ("hijacked_spam_host", "hijacked_spam_tld"))

        # Layer 1c: Cross-domain redirect onto secondary burner spam TLD
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://dead-k8s-app.io",
            "https://new-promo.icu",
            "<html><head><title>Promo</title></head></html>",
        )
        self.assertTrue(is_bad)
        self.assertEqual(reason, "hijacked_spam_tld")

        # Layer 1d: Legitimate tech domains must NEVER be false-positived
        for good_url in (
            "https://github.com/slok/sloth",
            "https://bitbucket.org/workspace/repo",
            "https://www.cyberciti.biz/faq/linux-ip-command-examples-usage-syntax",
            "https://tech.buzzfeed.com/continuous-deployments-at-buzzfeed-d171f76c1ac4",
            "https://medium.com/@ScrumPokerPro/cloud-native-architecture-with-kubernetes-and-argocd-ebecda7784b8",
        ):
            is_bad, reason = is_invalid_or_generic_redirect("", good_url)
            self.assertFalse(is_bad, f"False positive on legitimate URL {good_url}: {reason}")

        # Layer 2: Multilingual gambling / pirated-streaming HTML even on innocuous .com hosts
        for html in (
            "<html><head><title>asia99 เว็บสล็อตออนไลน์ มาแรงมากที่สุดในประเทศไทย</title></head></html>",
            "<html><head><title>Situs Slot Gacor Hari Ini</title></head></html>",
            "<html><head><title>Xem trực tiếp bóng đá HD</title></head></html>",
            "<html><head><title>Best online slot games 2027</title></head></html>",
        ):
            is_bad, reason = is_invalid_or_generic_redirect(
                "https://old-tool.io",
                "https://innocuous-domain.com",
                html,
                expected_title="Old Tool",
            )
            self.assertTrue(is_bad, f"Expected multilingual spam HTML to be blocked: {html}")
            self.assertEqual(reason, "hijacked_spam_content")

        # Layer 3: Unrelated cross-domain root takeover without brand/title affinity
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://old-k8s-tool.io",
            "https://randomnewbuyer.com/",
            "<html><head><title>Best Dentists in Ohio</title></head></html>",
            expected_title="Old K8s Tool",
        )
        self.assertTrue(is_bad)
        self.assertEqual(reason, "cross_domain_hijack_suspect")

        # Layer 3 legitimate migrations must be allowed
        legit_cases = [
            (
                "https://cloud.google.com/vpc/docs/shared-vpc",
                "https://docs.cloud.google.com/vpc/docs/shared-vpc",
                "<html><head><title>Shared VPC</title></head></html>",
                "Shared VPC",
                False,
            ),
            (
                "https://k8spatterns.io",
                "https://k8spatterns.com",
                "<html><head><title>Kubernetes Patterns</title></head></html>",
                "k8spatterns.io",
                False,
            ),
            (
                "https://docs.confident-ai.com",
                "https://deepeval.com",
                "<html><head><title>DeepEval by Confident AI</title></head></html>",
                "DeepEval Docs",
                False,
            ),
            (
                "https://admiralty.io",
                "https://github.com/admiraltyio/admiralty",
                "<html><head><title>admiraltyio/admiralty</title></head></html>",
                "Admiralty",
                False,
            ),
            (
                "https://adictosaltrabajo.com/2016/10/26/monitorizacion-dynatrace",
                "https://beyondtechnotes.com/2016/10/26/monitorizacion-dynatrace",
                "<html><head><title>Monitorizacion con Dynatrace</title></head></html>",
                "Monitorizacion con Dynatrace",
                False,
            ),
            (
                "https://kubestone.io",
                "https://github.com/kubestone/kubestone",
                "<html><head><title>kubestone/kubestone</title></head></html>",
                "kubestone.io",
                True,
            ),
        ]
        for orig, final, html, title, ai_rescue in legit_cases:
            is_bad, reason = is_invalid_or_generic_redirect(
                orig, final, html, expected_title=title, is_ai_rescue=ai_rescue
            )
            self.assertFalse(is_bad, f"Legitimate move rejected ({orig} -> {final}): {reason}")

        # AI rescue must STILL reject gambling/spam content
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://kubestone.io",
            "https://neutral-domain.com",
            "<html><head><title>Slot Gacor Maxwin</title></head></html>",
            expected_title="kubestone.io",
            is_ai_rescue=True,
        )
        self.assertTrue(is_bad)
        self.assertEqual(reason, "hijacked_spam_content")

    def test_gitops_manager_atomic_commit_and_concise_audit_summary(self):
        import tempfile
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch
        from src.gitops_manager import RepositoryController

        # 1. Verify _commit_updates_atomically batches updates & deletions into 1 tree + 1 commit
        ctrl = RepositoryController.__new__(RepositoryController)
        fake_repo = MagicMock()
        fake_ref = MagicMock()
        fake_ref.object.sha = "base-sha-1"
        fake_parent = MagicMock()
        fake_parent.tree.sha = "base-tree-sha"
        fake_repo.get_git_ref.return_value = fake_ref
        fake_repo.get_git_commit.return_value = fake_parent
        fake_repo.get_git_tree.return_value = SimpleNamespace(
            tree=[
                SimpleNamespace(path="docs/old.md", type="blob"),
                SimpleNamespace(path="docs/a.md", type="blob"),
            ]
        )
        fake_repo.create_git_blob.side_effect = [
            SimpleNamespace(sha="blob-1"),
            SimpleNamespace(sha="blob-2"),
        ]
        fake_repo.create_git_tree.return_value = SimpleNamespace(sha="new-tree-sha")
        fake_repo.create_git_commit.return_value = SimpleNamespace(sha="new-commit-sha-123456")
        ctrl.repository = fake_repo

        ok = ctrl._commit_updates_atomically(
            "bot/test-atomic",
            {"docs/a.md": "new a", "docs/b.md": "new b", "docs/old.md": None, "docs/missing.md": None},
            "chore: atomic test",
        )
        self.assertTrue(ok)
        self.assertEqual(fake_repo.create_git_blob.call_count, 2)
        self.assertEqual(fake_repo.create_git_tree.call_count, 1)
        tree_elems = fake_repo.create_git_tree.call_args.args[0]
        self.assertEqual([e._identity["path"] for e in tree_elems], ["docs/a.md", "docs/b.md", "docs/old.md"])
        self.assertEqual(fake_repo.create_git_commit.call_count, 1)
        fake_ref.edit.assert_called_once_with(sha="new-commit-sha-123456")

        # 2. Verify apply_multi_file_changes posts <=1 concise summary comment for 2,500 rows & writes artifact
        posted_comments = []
        created_prs = []

        def fake_create_pull(title, body, head, base):
            pr = SimpleNamespace(
                html_url="https://github.com/nubenetes/awesome-kubernetes/pull/999",
                create_issue_comment=lambda msg: posted_comments.append(msg),
            )
            created_prs.append((title, body, head, base))
            return pr

        fake_repo2 = MagicMock()
        fake_repo2.get_branch.return_value = SimpleNamespace(commit=SimpleNamespace(sha="base-sha"))
        fake_repo2.create_pull.side_effect = fake_create_pull
        ctrl2 = RepositoryController.__new__(RepositoryController)
        ctrl2.repository = fake_repo2
        ctrl2.default_branch_name = "master"

        rows = [
            {
                "status": "INCLUDED" if i < 2 else "FILTERED",
                "impact_score": 80 if i < 2 else 10,
                "language": "EN",
                "type": "Reference",
                "post_date": "2027-01-01",
                "source": "Health Checker",
                "reason": "OK" if i < 2 else ("hijacked_spam_content" if i == 2 else "Dead: 404"),
                "title": f"Resource {i}",
                "url": f"https://example.com/resource-{i}",
            }
            for i in range(2500)
        ]

        orig_cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmpdir:
            try:
                os.chdir(tmpdir)
                with (
                    patch.dict("os.environ", {"GITHUB_RUN_ID": "12345"}),
                    patch.object(ctrl2, "_commit_updates_atomically", return_value=True),
                ):
                    huge_safety = (
                        "<!-- SAFETY_GUARD_STATUS: FAIL -->\n"
                        "## 🛡️ Platinum Safety & Mandate Audit: ❌ FAILED\n"
                        "### 🔴 Critical Failures\n- bad\n"
                        "### 🟡 Warnings & Recommendations\n" + ("- warn line\n" * 4000)
                    )
                    pr_url = ctrl2.apply_multi_file_changes(
                        {"docs/a.md": "hello"},
                        {"total_extracted": 2500, "full_report": rows},
                        safety_report=huge_safety,
                    )
                self.assertEqual(pr_url, "https://github.com/nubenetes/awesome-kubernetes/pull/999")
                self.assertTrue(os.path.isfile("audit_matrix_report.md"))
                self.assertTrue(os.path.isfile("safety_audit_report.md"))
                with open("audit_matrix_report.md", "r", encoding="utf-8") as f:
                    artifact_txt = f.read()
                self.assertIn("https://example.com/resource-2499", artifact_txt)
            finally:
                os.chdir(orig_cwd)

        self.assertIn("<!-- SAFETY_GUARD_STATUS: FAIL -->", created_prs[0][1])
        self.assertEqual(len(posted_comments), 2)  # 1 safety summary + 1 audit matrix summary
        self.assertIn("Audit Matrix Summary", posted_comments[1])
        self.assertIn("Showing **50** of **2500** rows", posted_comments[1])
        self.assertIn("Dead: 404", posted_comments[1])
        self.assertIn("hijacked_spam_content", posted_comments[1])

    def test_client_side_redirect_cloaking_and_pinned_markdownlint(self):
        from src.gemini_utils import is_invalid_or_generic_redirect

        # Meta refresh to unrelated external domain -> blocked
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://innocent-tech.io/guide",
            "https://innocent-tech.io/guide",
            '<html><head><meta http-equiv="refresh" content="0;url=https://evil-casino.com/promo"></head></html>',
        )
        self.assertTrue(is_bad)
        self.assertEqual(reason, "client_side_redirect_cloaking")

        # JS window.location.replace to unrelated external domain -> blocked
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://innocent-tech.io/guide",
            "https://innocent-tech.io/guide",
            '<html><head><script>window.location.replace("https://evil-phish.com/login")</script></head></html>',
        )
        self.assertTrue(is_bad)
        self.assertEqual(reason, "client_side_redirect_cloaking")

        # Same-domain meta refresh -> allowed
        is_bad, reason = is_invalid_or_generic_redirect(
            "https://docs.example.com/old",
            "https://docs.example.com/old",
            '<html><head><meta http-equiv="refresh" content="0;url=https://docs.example.com/new"></head></html>',
        )
        self.assertFalse(is_bad, f"Same-domain meta refresh should be allowed: {reason}")

        # Normal page without redirects -> allowed
        is_bad, _ = is_invalid_or_generic_redirect(
            "https://docs.example.com/guide",
            "https://docs.example.com/guide",
            "<html><head><title>Guide</title></head><body>Hello Kubernetes</body></html>",
        )
        self.assertFalse(is_bad)

        # Verify markdownlint-cli2 is version-pinned in 07.2.markdown_linter.yml
        linter_path = os.path.join(REPO_ROOT, ".github/workflows/07.2.markdown_linter.yml")
        with open(linter_path, "r", encoding="utf-8") as f:
            linter_txt = f.read()
        self.assertIn("npm install -g markdownlint-cli2@0.25.0", linter_txt)

    def test_v2_megahub_h2_consolidation_and_no_redundant_inpage_tocs(self):
        from src.v2_optimizer import V2VisionEngine

        # Build a synthetic Mega-Hub tree with >18 H2s, canonical aliases, and 1-link singletons
        tree = {
            "Security": {"__links__": [{"url": "https://example.com/s1", "title": "S1"}, {"url": "https://example.com/s2", "title": "S2"}]},
            "Security and Compliance": {"__links__": [{"url": "https://example.com/s3", "title": "S3"}]},
            "Securities": {"__links__": [{"url": "https://example.com/s4", "title": "S4"}]},
            "Networking": {"__links__": [{"url": "https://example.com/n1", "title": "N1"}, {"url": "https://example.com/n2", "title": "N2"}]},
            "Observability": {"__links__": [{"url": "https://example.com/o1", "title": "O1"}, {"url": "https://example.com/o2", "title": "O2"}]},
            "Storage": {"__links__": [{"url": "https://example.com/st1", "title": "ST1"}, {"url": "https://example.com/st2", "title": "ST2"}]},
            "Autoscaling": {"__links__": [{"url": "https://example.com/a1", "title": "A1"}, {"url": "https://example.com/a2", "title": "A2"}]},
            "Network Ingress": {"__links__": [{"url": "https://example.com/n3", "title": "N3"}]},
            "General Reference": {"__links__": [{"url": "https://example.com/g1", "title": "G1"}]},
        }
        expected_urls = {f"https://example.com/{p}" for p in ("s1", "s2", "s3", "s4", "n1", "n2", "n3", "o1", "o2", "st1", "st2", "a1", "a2", "g1")}
        for i in range(15):
            u = f"https://example.com/singleton-{i}"
            expected_urls.add(u)
            tree[f"Micro Topic {i} Storage"] = {"__links__": [{"url": u, "title": f"M{i}"}]}

        def _collect_urls(node):
            acc = {l["url"] for l in node.get("__links__", [])}
            for k, v in node.items():
                if k != "__links__" and isinstance(v, dict):
                    acc |= _collect_urls(v)
            return acc

        compacted = V2VisionEngine._compact_content_tree(tree, "kubernetes.md", set())
        self.assertEqual(_collect_urls(compacted), expected_urls, "Compaction must never lose any URL")
        self.assertNotIn("General Reference", compacted)
        self.assertNotIn("Securities", compacted)
        h2_keys = [k for k in compacted if k != "__links__"]
        self.assertLessEqual(len(h2_keys), 10, f"Expected consolidated H2s <= 10, got {len(h2_keys)}: {h2_keys}")

        # Verify generated Mega-Hubs and duplicate in-page TOC removal
        with open(os.path.join(REPO_ROOT, "v2-docs/kubernetes.md"), "r", encoding="utf-8") as f:
            k8s_txt = f.read()
        with open(os.path.join(REPO_ROOT, "v2-docs/ai-agents-mcp.md"), "r", encoding="utf-8") as f:
            ai_txt = f.read()
        k8s_h2 = re.findall(r"^##\s+.+$", k8s_txt, re.M)
        ai_h2 = re.findall(r"^##\s+.+$", ai_txt, re.M)
        self.assertLessEqual(len(k8s_h2), 80, f"kubernetes.md still has {len(k8s_h2)} H2s")
        self.assertLessEqual(len(ai_h2), 60, f"ai-agents-mcp.md still has {len(ai_h2)} H2s")

        with open(os.path.join(REPO_ROOT, "v2-docs/tags.md"), "r", encoding="utf-8") as f:
            tags_txt = f.read()
        self.assertNotIn("## Table of Contents", tags_txt)

        with open(os.path.join(REPO_ROOT, "v2-docs/enterprise-ai-platforms.md"), "r", encoding="utf-8") as f:
            ent_txt = f.read()
        self.assertNotIn("1. [Architectural Paradigm Shift:", ent_txt)

    def test_deduplicate_markdown_headings_siblings_only_eliminates_cross_section_suffixes(self):
        from src.v2_optimizer import deduplicate_markdown_headings

        raw = (
            "# Kubernetes\n\n"
            "## Chapter A\n\n"
            "### Official Documentation and References\n\n"
            "### Official Documentation and References\n\n"
            "## Chapter B\n\n"
            "### Official Documentation and References\n\n"
            "#### Resources\n\n"
            "## Chapter C\n\n"
            "#### Resources\n"
        )
        out = deduplicate_markdown_headings(raw, siblings_only=True)
        # Siblings under Chapter A still get disambiguated
        self.assertIn("### Official Documentation and References (1)", out)
        # Cross-chapter subheadings stay clean without (1)/(2) suffixes
        self.assertEqual(out.count("### Official Documentation and References\n"), 2)
        self.assertEqual(out.count("#### Resources\n"), 2)
        self.assertNotIn("#### Resources (1)", out)

        # Verify generated v2-docs/*.md pages no longer emit artificial cross-section suffixes
        v2_dir = os.path.join(REPO_ROOT, "v2-docs")
        offenders = []
        bad_re = re.compile(r"^#{2,6}\s+(?:Official Documentation and References|Resources|Core Architecture and Control Loop)\s+\(\d+\)\s*$", re.M)
        for root, _, files in os.walk(v2_dir):
            for fn in files:
                if not fn.endswith(".md"):
                    continue
                rel = os.path.relpath(os.path.join(root, fn), v2_dir)
                with open(os.path.join(root, fn), "r", encoding="utf-8") as f:
                    txt = f.read()
                hits = bad_re.findall(txt)
                if hits:
                    offenders.append((rel, hits[:3]))
        self.assertEqual(offenders, [], f"Found artificial heading suffixes in v2-docs: {offenders[:5]}")

    def test_v2_mkdocs_has_no_duplicate_devops_tools_entry(self):
        with open(os.path.join(REPO_ROOT, "v2-mkdocs.yml"), "r", encoding="utf-8") as f:
            mkdocs_txt = f.read()
        self.assertEqual(mkdocs_txt.count("devops-tools.md"), 1)

    def test_mkdocs_hooks_post_build_minifies_static_assets_in_place(self):
        import importlib.util
        import shutil
        import subprocess
        import tempfile
        from scripts.mkdocs_hooks import on_post_build

        has_css = importlib.util.find_spec("csscompressor") is not None
        has_js = importlib.util.find_spec("jsmin") is not None
        has_node = shutil.which("node") is not None

        targets = ("extra.css", "v2_elite.css", "v2_filter.js", "v2_explore.js", "ai_atlas.js", "v2_advisor.js", "extra.js")
        with tempfile.TemporaryDirectory() as tmpdir:
            static_dst = os.path.join(tmpdir, "static")
            js_dst = os.path.join(tmpdir, "javascript")
            os.makedirs(static_dst, exist_ok=True)
            os.makedirs(js_dst, exist_ok=True)
            orig_sizes = {}
            dst_map = {}
            for fn in targets:
                if fn == "extra.js":
                    src = os.path.join(REPO_ROOT, "docs", "javascript", fn)
                    dst = os.path.join(js_dst, fn)
                else:
                    src = os.path.join(REPO_ROOT, "docs", "static", fn)
                    dst = os.path.join(static_dst, fn)
                shutil.copy2(src, dst)
                orig_sizes[fn] = os.path.getsize(dst)
                dst_map[fn] = dst

            on_post_build({"site_dir": tmpdir})

            for fn in targets:
                dst = dst_map[fn]
                self.assertTrue(os.path.isfile(dst), f"Expected {fn} preserved in-place")
                self.assertFalse(os.path.exists(dst.replace(".js", ".min.js").replace(".css", ".min.css")))
                new_size = os.path.getsize(dst)
                if fn.endswith(".css") and has_css:
                    self.assertLess(new_size, orig_sizes[fn], f"Expected {fn} to shrink ({new_size} >= {orig_sizes[fn]})")
                if fn.endswith(".js") and has_js:
                    self.assertLess(new_size, orig_sizes[fn], f"Expected {fn} to shrink ({new_size} >= {orig_sizes[fn]})")
                    if has_node:
                        chk = subprocess.run(["node", "--check", dst], capture_output=True, text=True)
                        self.assertEqual(chk.returncode, 0, f"Minified {fn} failed syntax check: {chk.stderr}")

    def test_wave4_hero_omnisearch_and_breadcrumbs_present(self):
        with open(os.path.join(REPO_ROOT, "v2-docs", "index.md"), "r", encoding="utf-8") as f:
            idx_txt = f.read()
        self.assertIn("nb-hero-omnisearch", idx_txt)
        self.assertIn("nb-hero-search-trigger", idx_txt)
        self.assertNotIn("{{BP_TOTAL}}", idx_txt)

        with open(os.path.join(REPO_ROOT, "docs", "overrides", "main.html"), "r", encoding="utf-8") as f:
            main_txt = f.read()
        self.assertIn('"@type": "BreadcrumbList"', main_txt)
        self.assertIn("page.meta.dimension", main_txt)


if __name__ == "__main__":
    unittest.main()
