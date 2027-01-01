"""Unit tests for the multi-source bounded-slot agentic-ai-stack updater and renderer."""

import asyncio
import copy
import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from src.agentic_stack_renderer import (
    format_stars_compact,
    load_agentic_stack_registry,
    render_v1_agentic_stack_markdown,
    render_v2_agentic_stack_overview,
)
from src.agentic_stack_updater import (
    _apply_additions_with_slot_cap,
    _build_exclusion_set,
    canonicalize_github_repo,
    classify_pillar,
    extract_github_repos_from_text,
    passes_mvq_and_anti_astroturf,
    refresh_existing_repos,
    score_candidate,
)
from src.config import MADRID_TZ
from src.pr_guardian import evaluate_single_pr


class TestAgenticStackUpdater(unittest.TestCase):
    """Validate registry integrity, renderers, anti-astroturf filters, scoring, and PR hold gate."""

    def setUp(self):
        self.now = datetime(2026, 12, 27, 12, 0, tzinfo=MADRID_TZ)
        self.registry = load_agentic_stack_registry()
        self.policy = self.registry["policy"]

    def test_registry_schema_and_verified_sources(self):
        pillars = self.registry["pillars"]
        self.assertEqual(len(pillars), 4)
        all_repos = [r for p in pillars for r in p["repos"]]
        self.assertEqual(len(all_repos), 24)
        names = {r["full_name"] for r in all_repos}
        self.assertIn("tt-a1i/archify", names)
        self.assertNotIn("tt-ali/archify", names)
        self.assertIn("codewhale-hq/Codewhale", names)
        self.assertIn("KnowifyLab/Understand-Anything", names)
        self.assertIn("cheaper-inference/OmniRoute", names)

        sources = self.registry["discovery_sources"]
        self.assertNotIn("ossinsight", str(sources).lower())
        self.assertIn("registry.modelcontextprotocol.io", sources["mcp_registry_url"])
        self.assertGreaterEqual(len(sources["rss_feeds"]), 5)
        self.assertLessEqual(self.policy["max_additions_per_run"], 2)
        self.assertLessEqual(self.policy["max_additions_per_pillar_per_run"], 1)

    def test_format_stars_compact(self):
        self.assertEqual(format_stars_compact(329973), "330k")
        self.assertEqual(format_stars_compact(2375), "2.4k")
        self.assertEqual(format_stars_compact(2000), "2k")
        self.assertEqual(format_stars_compact(850), "850")

    def test_render_v2_and_v1_include_tabs_delta_and_alumni_drawer(self):
        reg = copy.deepcopy(self.registry)
        reg["pillars"][0]["repos"][0]["delta_30d"] = 4200
        reg["alumni"] = [
            {
                "full_name": "example/old-agent",
                "url": "https://github.com/example/old-agent",
                "title": "Old Agent",
                "stars": 12000,
                "former_pillar": "1. Agent Harnesses",
                "demotion_reason": "Archived upstream (2026-10-01)",
                "demoted_on": "2026-12-27",
                "summary": "Archived test repo.",
            }
        ]
        v2 = render_v2_agentic_stack_overview(reg)
        self.assertIn("## The 4-Pillar Open-Source Agentic AI Stack (24 Verified Repositories)", v2)
        self.assertIn('=== "1. Harnesses (6)"', v2)
        self.assertIn("(+4.2k)", v2)
        self.assertIn('??? note "Alumni and Archived References (1)"', v2)
        self.assertIn("example/old-agent", v2)

        v1 = render_v1_agentic_stack_markdown(reg)
        self.assertIn("## 1. Agent Harnesses", v1)
        self.assertIn("## Alumni and Archived References", v1)
        self.assertIn("https://github.com/tt-a1i/archify", v1)
        self.assertNotIn("github.com/tt-ali/archify", v1)
        self.assertIn("```mermaid", v1)
        self.assertIn("```yaml", v1)

    def test_canonicalize_and_extract_github_repos(self):
        self.assertEqual(canonicalize_github_repo("https://github.com/tt-a1i/archify.git"), "tt-a1i/archify")
        self.assertIsNone(canonicalize_github_repo("https://github.com/topics/ai-agents"))
        found = extract_github_repos_from_text("Check https://github.com/foo/bar and https://github.com/baz/qux.git!")
        self.assertEqual(found, {"foo/bar", "baz/qux"})

    def test_anti_astroturf_filters(self):
        good = {
            "full_name": "acme/agent-harness",
            "description": "Production Kubernetes coding agent harness in Rust",
            "fork": False,
            "archived": False,
            "size": 1200,
            "contributors_count": 8,
            "license_spdx": "MIT",
            "pushed_at": (self.now - timedelta(days=5)).isoformat(),
            "created_at": (self.now - timedelta(days=120)).isoformat(),
            "stargazers_count": 3200,
        }
        ok, reasons = passes_mvq_and_anti_astroturf(good, self.policy, self.now)
        self.assertTrue(ok, reasons)

        for bad_patch, expected_tok in [
            ({"fork": True}, "is_fork"),
            ({"archived": True}, "is_archived"),
            ({"contributors_count": 1}, "too_few_contributors"),
            ({"size": 12}, "size_too_small"),
            ({"license_spdx": ""}, "missing_license"),
            ({"full_name": "acme/awesome-agent-skills"}, "awesome_or_list_repo"),
            ({"pushed_at": (self.now - timedelta(days=200)).isoformat()}, "stale_push"),
        ]:
            bad = dict(good, **bad_patch)
            ok, reasons = passes_mvq_and_anti_astroturf(bad, self.policy, self.now)
            self.assertFalse(ok)
            self.assertTrue(any(expected_tok in r for r in reasons), reasons)

    def test_cross_source_consensus_bonus_and_pillar_classification(self):
        meta = {
            "full_name": "acme/k8s-codegraph-mcp",
            "description": "Local tree-sitter code knowledge graph for Claude Code and Kubernetes via MCP",
            "topics": ["code-intelligence", "mcp"],
            "stargazers_count": 20000,
            "contributors_count": 6,
            "size": 1000,
            "license_spdx": "Apache-2.0",
            "pushed_at": (self.now - timedelta(days=3)).isoformat(),
            "created_at": (self.now - timedelta(days=150)).isoformat(),
        }
        s1 = score_candidate(meta, {"github"}, self.policy, self.now)
        s2 = score_candidate(meta, {"github", "hacker_news"}, self.policy, self.now)
        self.assertEqual(s1["consensus_bonus"], 0.0)
        self.assertEqual(s2["consensus_bonus"], 15.0)
        self.assertGreater(s2["total"], s1["total"])
        self.assertEqual(classify_pillar(meta), "memory")

    def test_slot_cap_and_rejection_cooldown(self):
        reg = copy.deepcopy(self.registry)
        reg["rejected_cooldown"] = [
            {"full_name": "spam/recent-reject", "rejected_on": (self.now - timedelta(days=10)).strftime("%Y-%m-%d")},
            {"full_name": "old/expired-reject", "rejected_on": (self.now - timedelta(days=120)).strftime("%Y-%m-%d")},
        ]
        excl = _build_exclusion_set(reg, self.now)
        self.assertIn("spam/recent-reject", excl)
        self.assertNotIn("old/expired-reject", excl)

        # Fill pillar 1 to max (8), then insert 1 new repo and confirm 1 unpinned rotates to alumni
        p0 = reg["pillars"][0]
        while len(p0["repos"]) < self.policy["max_active_per_pillar"]:
            p0["repos"].append(
                {
                    "full_name": f"dummy/r{len(p0['repos'])}",
                    "url": f"https://github.com/dummy/r{len(p0['repos'])}",
                    "title": f"Dummy {len(p0['repos'])}",
                    "stars": 1000,
                    "pinned": False,
                    "archived": False,
                }
            )
        rotated = _apply_additions_with_slot_cap(
            reg,
            [
                {
                    "pillar_id": "harnesses",
                    "full_name": "new/breakout-harness",
                    "url": "https://github.com/new/breakout-harness",
                    "title": "Breakout Harness",
                    "stars": 15000,
                    "pinned": False,
                    "archived": False,
                }
            ],
            self.now,
        )
        self.assertEqual(len(p0["repos"]), self.policy["max_active_per_pillar"])
        self.assertEqual(len(rotated), 1)
        self.assertEqual(len(reg["alumni"]), 1)

    def test_refresh_resolves_org_transfer(self):
        reg = {
            "policy": {"archive_after_stale_days": 180},
            "pillars": [
                {
                    "id": "harnesses",
                    "heading": "1. Agent Harnesses",
                    "repos": [
                        {
                            "full_name": "old-org/demo",
                            "url": "https://github.com/old-org/demo",
                            "title": "Demo",
                            "stars": 1000,
                            "pushed_at": "2026-12-01",
                            "language": "Go",
                            "license": "MIT",
                            "archived": False,
                            "pinned": True,
                            "status": "active",
                        }
                    ],
                }
            ],
        }

        class _Resp:
            status_code = 200

            def json(self):
                return {
                    "full_name": "new-org/demo",
                    "html_url": "https://github.com/new-org/demo",
                    "stargazers_count": 1500,
                    "pushed_at": "2026-12-26T00:00:00Z",
                    "language": "Go",
                    "license": {"spdx_id": "MIT"},
                    "archived": False,
                }

        class _Client:
            async def get(self, url, headers=None):
                return _Resp()

        res = asyncio.run(refresh_existing_repos(reg, _Client(), self.now))
        self.assertEqual(res["transfers"], [("old-org/demo", "new-org/demo")])
        repo = reg["pillars"][0]["repos"][0]
        self.assertEqual(repo["full_name"], "new-org/demo")
        self.assertEqual(repo["delta_30d"], 500)

    def test_pr_guardian_holds_internal_bot_roster_pr(self):
        repo = MagicMock()
        repo.full_name = "nubenetes/awesome-kubernetes"
        pr = MagicMock()
        pr.number = 999
        pr.state = "open"
        pr.draft = False
        pr.user.login = "github-actions[bot]"
        pr.head.ref = "bot/agentic-stack-monthly-123"
        pr.head.sha = "a" * 40
        pr.head.repo.full_name = "nubenetes/awesome-kubernetes"
        pr.base.repo.full_name = "nubenetes/awesome-kubernetes"
        pr.base.ref = "master"
        pr.body = "<!-- HOLD_FOR_MAINTAINER_REVIEW -->\nMonthly roster update."
        pr.labels = []
        pr.get_files.return_value = [MagicMock(filename="data/agentic_ai_stack.yaml", status="modified")]
        pr.get_issue_comments.return_value = []
        pr.get_reviews.return_value = []

        with patch("src.pr_guardian._sync_labels") as mock_labels, patch("src.pr_guardian._upsert_pr_comment"):
            out = asyncio.run(evaluate_single_pr(repo, pr, linter_conclusion="success", dry_run=True))
        self.assertEqual(out["decision"], "HELD")
        mock_labels.assert_called_once()

    def test_editorial_review_skips_retired_github_models_and_uses_valid_gemini_kwargs(self):
        import os
        from unittest.mock import AsyncMock
        from src.agentic_stack_updater import editorial_review_candidates

        shortlist = [
            {
                "meta": {
                    "full_name": "acme/new-agent-tool",
                    "stargazers_count": 5000,
                    "language": "Rust",
                    "license_spdx": "Apache-2.0",
                    "description": "Fast agentic CLI tool.",
                },
                "pillar_id": "harnesses",
                "score": {"total": 85},
                "source_families": ["github"],
            }
        ]
        captured = {}

        async def _fake_gemini(prompt, **kwargs):
            captured.update(kwargs)
            return [{"full_name": "acme/new-agent-tool", "decision": "SKIP", "rationale": "Test"}]

        with (
            patch.dict(os.environ, {"GEMINI_FREE_PR_KEY": "free_k", "DISABLE_GITHUB_MODELS": "true"}, clear=False),
            patch("src.agentic_stack_updater._fetch_readme_snippet", new=AsyncMock(return_value="README")),
            patch("src.agentic_stack_updater.httpx.AsyncClient", side_effect=AssertionError("GitHub Models must not be called")),
            patch("src.gemini_utils.call_gemini_with_retry", side_effect=_fake_gemini),
        ):
            approved, provider = asyncio.run(editorial_review_candidates(shortlist, self.registry, MagicMock()))
        self.assertEqual(approved, [])
        self.assertIn("Flash-Lite", provider)
        self.assertTrue(captured.get("prefer_lite"))
        self.assertTrue(captured.get("prefer_flash"))
        self.assertTrue(captured.get("allow_free_tier"))
        self.assertNotIn("use_lite", captured)


if __name__ == "__main__":
    unittest.main()
