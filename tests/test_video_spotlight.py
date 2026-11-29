import os
import tempfile
import unittest

from src.v2_video_portal import (
    VIDEO_SPOTLIGHT_END,
    VIDEO_SPOTLIGHT_START,
    build_video_spotlight_md,
    refresh_index_video_spotlight,
)


class TestVideoSpotlight(unittest.TestCase):
    def test_spotlight_pins_highlighted_and_deduplicates_playlists(self):
        inv = {
            "https://www.youtube.com/watch?v=Duvy6xS8R0k": {
                "title": "El mercado tech en España no cuadra: el Tech Career Report 2026 de Manfred, explicado",
                "spotlight_label": "Manfred Tech Career Report 2026",
                "category": "Fundamentals",
                "technology": "Tech Career and Industry",
                "year": "2026",
                "stars": 5,
                "language": "Spanish",
                "is_featured_video": True,
                "highlight_on_index": True,
                "video_order": 1,
                "discovered_at": "2026-11-29T16:30:00+01:00",
                "ai_summary": "Analysis of the Spanish tech job market based on Manfred's report. [SPANISH CONTENT]",
            },
            "https://www.youtube.com/watch?v=AtB588q1j2g": {
                "title": "Así monté una Software Factory con GitHub Copilot",
                "spotlight_label": "GitHub Copilot Software Factory",
                "category": "AI and Future Operations",
                "technology": "GitHub Copilot and AI Agents",
                "year": "2026",
                "stars": 5,
                "language": "Spanish",
                "is_featured_video": True,
                "highlight_on_index": True,
                "video_order": 2,
                "discovered_at": "2026-11-29T16:29:00+01:00",
                "ai_summary": "Walkthrough of building a Software Factory with GitHub Copilot. [SPANISH CONTENT]",
            },
        }
        # Simulate a 6-episode playlist flood sharing one technology sub-topic
        for idx in range(6):
            inv[f"https://www.youtube.com/watch?v=PlaylistEp0{idx}"] = {
                "title": f"Foundry Agents Series Episode {idx}",
                "category": "AI and Future Operations",
                "technology": "Microsoft Foundry on AKS",
                "year": "2026",
                "stars": 5,
                "is_featured_video": True,
                "video_order": idx,
                "discovered_at": "2026-11-28T21:00:00+01:00",
                "ai_summary": f"Episode {idx} summary.",
            }
        # Distinct DevOps talk
        inv["https://www.youtube.com/watch?v=DevOpsTalk01"] = {
            "title": "OpenTelemetry eBPF Zero-Code Tracing",
            "category": "Observability and Monitoring",
            "technology": "OpenTelemetry and eBPF",
            "year": "2026",
            "stars": 5,
            "is_featured_video": True,
            "video_order": 5,
            "discovered_at": "2026-11-27T10:00:00+01:00",
            "ai_summary": "Deep dive into kernel-level eBPF tracing.",
        }

        md = build_video_spotlight_md(inv, max_items=8)
        self.assertTrue(md.startswith(VIDEO_SPOTLIGHT_START))
        self.assertTrue(md.endswith(VIDEO_SPOTLIGHT_END))
        self.assertIn(
            '??? tip "🎥 Featured and Recent Videos — Manfred Tech Career Report 2026 · GitHub Copilot Software Factory (+2 recent talks)"',
            md,
        )
        # Links only: zero embeds or thumbnails on homepage
        self.assertNotIn("<iframe", md)
        self.assertNotIn("<img", md)
        # Deep links to exact video anchors
        self.assertIn("](/videos/fundamentals/#video-Duvy6xS8R0k)", md)
        self.assertIn("](/videos/ai-agents/#video-AtB588q1j2g)", md)
        # Playlist deduplicated to 1 episode (Episode 0)
        self.assertIn("Foundry Agents Series Episode 0", md)
        self.assertNotIn("Foundry Agents Series Episode 1", md)
        # [SPANISH CONTENT] appears once per Spanish row (not duplicated in takeaway)
        manfred_line = [ln for ln in md.splitlines() if "Duvy6xS8R0k" in ln][0]
        self.assertEqual(manfred_line.count("[SPANISH CONTENT]"), 1)

    def test_refresh_index_video_spotlight_updates_markers_idempotently(self):
        inv = {
            "https://www.youtube.com/watch?v=Duvy6xS8R0k": {
                "title": "Manfred Report 2026",
                "spotlight_label": "Manfred Tech Career Report 2026",
                "category": "Fundamentals",
                "technology": "Tech Career and Industry",
                "year": "2026",
                "stars": 5,
                "is_featured_video": True,
                "highlight_on_index": True,
                "video_order": 1,
                "ai_summary": "Summary.",
            }
        }
        sample_index = (
            "## Trending Now\n\n<div>cards</div>\n\n"
            f"{VIDEO_SPOTLIGHT_START}\nold\n{VIDEO_SPOTLIGHT_END}\n\n"
            "## The DevOps Big Picture: From ls to kubectl\n"
        )
        with tempfile.NamedTemporaryFile("w+", suffix=".md", delete=False, encoding="utf-8") as tmp:
            tmp.write(sample_index)
            tmp_path = tmp.name

        try:
            ok = refresh_index_video_spotlight(inv, index_path=tmp_path)
            self.assertTrue(ok)
            with open(tmp_path, "r", encoding="utf-8") as f:
                updated = f.read()
            self.assertNotIn("\nold\n", updated)
            self.assertIn("Manfred Tech Career Report 2026", updated)
            self.assertIn("## The DevOps Big Picture: From ls to kubectl", updated)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_rendered_v2_portal_has_spotlight_and_deep_link_hooks(self):
        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            index_md = f.read()
        self.assertIn(VIDEO_SPOTLIGHT_START, index_md)
        self.assertIn(VIDEO_SPOTLIGHT_END, index_md)
        self.assertIn("Manfred Tech Career Report 2026", index_md)
        self.assertIn("GitHub Copilot Software Factory", index_md)
        self.assertIn("/videos/fundamentals/#video-Duvy6xS8R0k", index_md)
        self.assertIn("/videos/ai-agents/#video-AtB588q1j2g", index_md)

        with open("v2-docs/videos/fundamentals.md", "r", encoding="utf-8") as f:
            fund_md = f.read()
        self.assertIn('<div id="video-Duvy6xS8R0k" class="v2-video-anchor"></div>', fund_md)
        # Highlighted section should appear first in fundamentals.md
        first_h2 = [ln for ln in fund_md.splitlines() if ln.startswith("## ")][0]
        self.assertEqual(first_h2, "## Tech Career and Industry")

        with open("v2-docs/videos/ai-agents.md", "r", encoding="utf-8") as f:
            ai_md = f.read()
        self.assertIn('<div id="video-AtB588q1j2g" class="v2-video-anchor"></div>', ai_md)
        first_ai_h2 = [ln for ln in ai_md.splitlines() if ln.startswith("## ")][0]
        self.assertEqual(first_ai_h2, "## GitHub Copilot and AI Agents")

        with open("docs/static/v2_filter.js", "r", encoding="utf-8") as f:
            js = f.read()
        self.assertIn("openTargetVideoFromHash", js)
        self.assertIn("#video-", js)


if __name__ == "__main__":
    unittest.main()
