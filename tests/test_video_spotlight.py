import os
import tempfile
import unittest
from html.parser import HTMLParser

import markdown

from src.inventory_manager import load_inventory
from src.v2_video_portal import (
    PINNED_VIDEOS_PATH,
    VIDEO_SPOTLIGHT_END,
    VIDEO_SPOTLIGHT_START,
    build_video_spotlight_md,
    compute_video_impact_score,
    extract_youtube_id,
    format_compact_views,
    is_nubenetes_video,
    is_podcast_video,
    load_pinned_podcasts,
    load_pinned_shorts,
    load_pinned_videos,
    refresh_index_video_spotlight,
    to_embed_url,
)


class _StrictTagBalanceParser(HTMLParser):
    VOID_TAGS = {"img", "br", "hr", "input", "meta", "link"}

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs):
        if tag not in self.VOID_TAGS:
            self.stack.append(tag)

    def handle_endtag(self, tag: str):
        if tag in self.VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"Mismatched </{tag}>; stack={self.stack}")
        else:
            self.stack.pop()


class TestVideoSpotlight(unittest.TestCase):
    def test_spotlight_renders_visible_pinned_cards_and_folded_dynamic_recent_drawer(self):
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

        md = build_video_spotlight_md(inv, max_items=8, pinned_videos_path=None)
        self.assertTrue(md.startswith(VIDEO_SPOTLIGHT_START))
        self.assertTrue(md.endswith(VIDEO_SPOTLIGHT_END))
        self.assertIn("## Featured and Recent Videos", md)
        # Zero iframes on homepage (lazy-loaded ytimg thumbnails only)
        self.assertNotIn("<iframe", md)
        self.assertIn('loading="lazy"', md)
        self.assertIn("https://i.ytimg.com/vi/Duvy6xS8R0k/hqdefault.jpg", md)
        self.assertIn("https://i.ytimg.com/vi/AtB588q1j2g/hqdefault.jpg", md)
        # Deep links to exact video anchors
        self.assertIn('href="/videos/fundamentals/#video-Duvy6xS8R0k"', md)
        self.assertIn('href="/videos/ai-agents/#video-AtB588q1j2g"', md)
        # Pinned cards appear BEFORE the folded recent drawer
        self.assertLess(md.index("video-spotlight-grid"), md.index("video-recent-details"))
        # All 6 folded drawers are present and closed by default (no `open` attribute)
        self.assertIn('data-video-drawer="nubenetes-en-shorts"', md)
        self.assertIn('data-video-drawer="nubenetes-en-long"', md)
        self.assertIn('data-video-drawer="nubenetes-es-shorts"', md)
        self.assertIn('data-video-drawer="nubenetes-es-long"', md)
        self.assertIn('data-video-drawer="nubenetes-podcasts"', md)
        self.assertIn('data-video-drawer="external-curated"', md)
        self.assertNotIn('video-recent-details" open', md)
        # Markdown inside <details> renders cleanly into <ol><li> with ZERO broken <pre><code> blocks or DOM leaks
        rendered_html = markdown.markdown(md, extensions=["md_in_html", "attr_list", "admonition", "pymdownx.details"])
        self.assertIn("<ol", rendered_html)
        self.assertIn("<li", rendered_html)
        self.assertNotIn("<pre>", rendered_html, "4-space-indented HTML must never leak into <pre><code> blocks")
        self.assertNotIn("<article", rendered_html, "Must not emit <article> tags that interfere with MkDocs .md-content__inner")
        parser = _StrictTagBalanceParser()
        parser.feed(rendered_html)
        self.assertEqual(parser.errors, [], f"Unbalanced HTML tags: {parser.errors}")
        self.assertEqual(parser.stack, [], f"Unclosed HTML tags: {parser.stack}")

    def test_declarative_pinned_videos_yaml_survives_stripped_inventory(self):
        pinned = load_pinned_videos(PINNED_VIDEOS_PATH)
        self.assertGreaterEqual(len(pinned), 2, "data/pinned_videos.yaml must define pinned spotlight videos")
        # Even if inventory is completely empty (e.g., flags reset), all pinned YAML entries render in order
        md = build_video_spotlight_md({}, max_items=max(len(pinned), 17), pinned_videos_path=PINNED_VIDEOS_PATH)
        positions = []
        for spec in pinned:
            self.assertIn(spec["id"], md, f"Pinned video {spec['id']} missing from spotlight")
            self.assertIn(spec["spotlight_label"], md)
            positions.append(md.index(spec["id"]))
        self.assertEqual(positions, sorted(positions), "Pinned videos must render in exact YAML order")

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
            ok = refresh_index_video_spotlight(inv, index_path=tmp_path, pinned_videos_path=None)
            self.assertTrue(ok)
            with open(tmp_path, "r", encoding="utf-8") as f:
                updated = f.read()
            self.assertNotIn("\nold\n", updated)
            self.assertIn("## Featured and Recent Videos", updated)
            self.assertIn("Manfred Tech Career Report 2026", updated)
            self.assertIn("## The DevOps Big Picture: From ls to kubectl", updated)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_rendered_v2_portal_has_spotlight_section_and_all_pinned_videos(self):
        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            index_md = f.read()
        self.assertIn(VIDEO_SPOTLIGHT_START, index_md)
        self.assertIn(VIDEO_SPOTLIGHT_END, index_md)
        self.assertIn("## Featured and Recent Videos", index_md)
        self.assertIn('class="video-spotlight-grid"', index_md)
        self.assertIn('class="video-ranked-drawers" markdown="1"', index_md)
        self.assertNotIn('video-recent-details" open', index_md)

        # Every video in data/pinned_videos.yaml must be permanently displayed on the homepage
        pinned_specs = load_pinned_videos(PINNED_VIDEOS_PATH)
        for spec in pinned_specs:
            self.assertIn(spec["id"], index_md, f"Pinned video {spec['id']} missing from v2-docs/index.md")
            self.assertIn(spec["spotlight_label"], index_md)

        # Fixed 3-column desktop spotlight row + pure-CSS toggle for overflow pinned cards
        import re as _re
        self.assertIn('id="spotlight-expand-more"', index_md)
        self.assertIn('class="video-spotlight-card video-spotlight-card--extra"', index_md)
        self.assertIn(f"Show {len(pinned_specs) - 3} more Pinned", index_md)
        self.assertIn("https://i.ytimg.com/vi/OoNCZa84c_E/hqdefault.jpg", index_md)
        m_spot = _re.search(r'<div class="video-spotlight-grid">(.*?)<label for="spotlight-expand-more"', index_md, _re.S)
        self.assertIsNotNone(m_spot)
        spot_cards = _re.findall(r'<div class="(video-spotlight-card(?: [^"]*)?)">', m_spot.group(1))
        self.assertEqual(len(spot_cards), len(pinned_specs))
        self.assertEqual(sum("--extra" not in c for c in spot_cards), 3)
        self.assertEqual(sum("--extra" in c for c in spot_cards), len(pinned_specs) - 3)

        # Section order: Trending Now -> Featured and Recent Videos -> Foundations Track / DevOps Big Picture
        trending_pos = index_md.index("## Trending Now")
        videos_pos = index_md.index("## Featured and Recent Videos")
        devops_pos = index_md.index("### The DevOps Big Picture: From ls to kubectl")
        self.assertLess(trending_pos, videos_pos)
        self.assertLess(videos_pos, devops_pos)

        with open("v2-docs/videos/fundamentals.md", "r", encoding="utf-8") as f:
            fund_md = f.read()
        self.assertIn('<div id="video-Duvy6xS8R0k" class="v2-video-anchor"></div>', fund_md)
        first_h2 = [ln for ln in fund_md.splitlines() if ln.startswith("## ")][0]
        self.assertEqual(first_h2, "## Tech Career and Industry")

        with open("v2-docs/videos/ai-agents.md", "r", encoding="utf-8") as f:
            ai_md = f.read()
        self.assertIn('<div id="video-AtB588q1j2g" class="v2-video-anchor"></div>', ai_md)
        first_ai_h2 = [ln for ln in ai_md.splitlines() if ln.startswith("## ")][0]
        self.assertEqual(first_ai_h2, "## AI Engineering and Career Architecture")

        with open("docs/static/v2_filter.js", "r", encoding="utf-8") as f:
            js = f.read()
        self.assertIn("openTargetVideoFromHash", js)
        self.assertIn("#video-", js)

        # Shorts strip rendered on homepage with expandable 2nd row and all 5 Top-15 drawers
        self.assertIn('class="video-shorts-strip"', index_md)
        self.assertIn('class="video-shorts-grid"', index_md)
        self.assertIn('id="shorts-expand-more"', index_md)
        self.assertIn('video-short-card--extra', index_md)
        self.assertIn("Show 10 more Shorts", index_md)
        self.assertIn('class="video-short-card__lang">ES</span>', index_md)
        for key in (
            "nubenetes-en-shorts",
            "nubenetes-en-long",
            "nubenetes-es-shorts",
            "nubenetes-es-long",
            "nubenetes-podcasts",
            "external-curated",
        ):
            self.assertIn(f'data-video-drawer="{key}"', index_md)
        self.assertIn("Top 15 Nubenetes Shorts (English", index_md)
        self.assertIn("Top 15 Nubenetes Deep Dives (English", index_md)
        self.assertIn("Top 15 Nubenetes Shorts (Spanish", index_md)
        self.assertIn("Top 15 Nubenetes Deep Dives (Spanish", index_md)
        self.assertIn("Top 15 Nubenetes Podcasts (English & Spanish", index_md)
        self.assertIn("Top 15 Community & External Videos in Nubenetes", index_md)
        self.assertNotIn("Nubenetes Shorts (Español", index_md)
        self.assertNotIn("Nubenetes Deep Dives (Español", index_md)
        for spec in load_pinned_shorts(PINNED_VIDEOS_PATH):
            self.assertIn(spec["id"], index_md, f"Pinned Short {spec['id']} missing from v2-docs/index.md")
            self.assertIn(
                f'href="https://www.youtube.com/shorts/{spec["id"]}" target="_blank" rel="noopener noreferrer"',
                index_md,
            )

        with open("docs/static/v2_elite.css", "r", encoding="utf-8") as f:
            css = f.read()
        self.assertIn(".video-spotlight-grid", css)
        m_grid = _re.search(r'\.video-spotlight-grid\s*\{([^}]*)\}', css)
        self.assertIsNotNone(m_grid)
        self.assertIn("grid-template-columns: repeat(3, minmax(0, 1fr))", m_grid.group(1))
        self.assertIn(".video-spotlight-toggle", css)
        self.assertIn(".video-spotlight-card--extra", css)
        self.assertIn(".video-shorts-grid", css)
        self.assertIn(".video-short-card", css)
        self.assertIn(".video-media-tabs", css)
        self.assertIn(".video-media-grid", css)
        self.assertIn(".video-media-card", css)

    def test_unified_podcasts_and_deep_dives_tabbed_strip(self):
        import re as _re

        self.assertTrue(
            is_podcast_video(
                "https://www.youtube.com/watch?v=abc12345678&list=PLBMAtCXWYfZA",
                {"title": "Some Architecture Discussion"},
            )
        )
        self.assertFalse(
            is_podcast_video(
                "https://www.youtube.com/shorts/abc12345678",
                {"title": "Podcast Clip [Short]", "is_short": True},
            )
        )

        pinned_pods = load_pinned_podcasts(PINNED_VIDEOS_PATH)
        self.assertEqual(len(pinned_pods), 4, "data/pinned_videos.yaml must define 4 pinned Row-1 podcasts (2 EN + 2 ES)")

        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            index_md = f.read()

        self.assertIn('class="video-media-tabs"', index_md)
        self.assertIn('id="media-tab-podcasts"', index_md)
        self.assertIn('id="media-tab-deepdives"', index_md)
        self.assertIn('id="podcasts-expand-more"', index_md)
        self.assertIn('id="deepdives-expand-more"', index_md)
        self.assertIn("Show 16 more Podcasts", index_md)
        self.assertIn("Show 16 more Deep Dives", index_md)
        self.assertIn("Nubenetes Podcasts", index_md)
        self.assertIn("Nubenetes Deep Dives", index_md)
        self.assertLess(index_md.index("video-shorts-strip"), index_md.index("video-media-tabs"))
        self.assertLess(index_md.index("video-media-tabs"), index_md.index("video-ranked-drawers"))

        m_tabs = _re.search(r'<div class="video-media-tabs">(.*?)<div class="video-ranked-drawers"', index_md, _re.S)
        self.assertIsNotNone(m_tabs)
        tabs_html = m_tabs.group(0)
        self.assertNotIn("<iframe", tabs_html)

        m_pod = _re.search(r'<div class="video-media-panel video-media-panel--podcasts">(.*?)<div class="video-media-panel video-media-panel--deepdives">', tabs_html, _re.S)
        m_deep = _re.search(r'<div class="video-media-panel video-media-panel--deepdives">(.*?)<div class="video-ranked-drawers"', tabs_html, _re.S)
        self.assertIsNotNone(m_pod)
        self.assertIsNotNone(m_deep)
        pod_cards = _re.findall(r'class="video-media-card video-media-card--podcast([^"]*)"', m_pod.group(1))
        deep_cards = _re.findall(r'class="video-media-card video-media-card--deepdive([^"]*)"', m_deep.group(1))
        self.assertEqual(len(pod_cards), 20)
        self.assertEqual(sum("--extra" in c for c in pod_cards), 16)
        self.assertEqual(len(deep_cards), 20)
        self.assertEqual(sum("--extra" in c for c in deep_cards), 16)

        pod_ids = set(_re.findall(r'i\.ytimg\.com/vi/([A-Za-z0-9_-]{11})/mqdefault\.jpg', m_pod.group(1)))
        deep_ids = set(_re.findall(r'i\.ytimg\.com/vi/([A-Za-z0-9_-]{11})/mqdefault\.jpg', m_deep.group(1)))
        self.assertEqual(len(pod_ids), 20)
        self.assertEqual(len(deep_ids), 20)
        self.assertEqual(pod_ids & deep_ids, set(), "Podcasts and Deep Dives must have zero overlapping videos")

        inv = load_inventory()
        by_vid = {
            extract_youtube_id(to_embed_url(u)): (u, e)
            for u, e in inv.items()
            if isinstance(e, dict) and extract_youtube_id(to_embed_url(u))
        }
        non_nube_pods = [v for v in pod_ids if v in by_vid and not is_nubenetes_video(*by_vid[v])]
        non_nube_deep = [v for v in deep_ids if v in by_vid and not is_nubenetes_video(*by_vid[v])]
        self.assertEqual(non_nube_pods, [], f"Podcasts tab must only include @nubenetes items: {non_nube_pods}")
        self.assertEqual(non_nube_deep, [], f"Deep Dives tab must only include @nubenetes items: {non_nube_deep}")

        m_sh = _re.search(r'<div class="video-shorts-strip">(.*?)<div class="video-media-tabs">', index_md, _re.S)
        self.assertIsNotNone(m_sh)
        short_ids = set(_re.findall(r'youtube\.com/shorts/([A-Za-z0-9_-]{11})', m_sh.group(1)))
        non_nube_shorts = [v for v in short_ids if v in by_vid and not is_nubenetes_video(*by_vid[v])]
        self.assertEqual(non_nube_shorts, [], f"Quick-Hit Shorts strip must only include @nubenetes items: {non_nube_shorts}")

        for spec in pinned_pods:
            self.assertIn(spec["id"], m_pod.group(1))

    def test_shorts_strip_hybrid_ranking_and_impact_scoring(self):
        self.assertEqual(format_compact_views(50), "")
        self.assertEqual(format_compact_views(420), "420")
        self.assertEqual(format_compact_views(12400), "12.4k")
        self.assertEqual(format_compact_views(1500000), "1.5M")

        ref_ts = 1796000000.0
        recent_high_engagement = {
            "yt_views": 18500,
            "yt_likes": 950,
            "yt_comments": 85,
            "stars": 5,
            "discovered_at": "2026-11-28T10:00:00+01:00",
            "year": "2026",
        }
        recent_low_engagement = {
            "yt_views": 120,
            "yt_likes": 5,
            "yt_comments": 0,
            "stars": 5,
            "discovered_at": "2026-11-28T10:00:00+01:00",
            "year": "2026",
        }
        old_viral_classic = {
            "yt_views": 500000,
            "yt_likes": 12000,
            "yt_comments": 400,
            "stars": 5,
            "discovered_at": "2021-01-01T10:00:00+01:00",
            "year": "2021",
        }
        self.assertGreater(
            compute_video_impact_score(recent_high_engagement, ref_ts),
            compute_video_impact_score(recent_low_engagement, ref_ts),
        )
        self.assertGreater(
            compute_video_impact_score(recent_high_engagement, ref_ts),
            compute_video_impact_score(old_viral_classic, ref_ts),
        )

        inv = {
            "https://www.youtube.com/watch?v=MainTalk001": {
                "title": "Main Pinned Talk",
                "category": "Fundamentals",
                "technology": "Cloud Fundamentals",
                "year": "2026",
                "stars": 5,
                "is_featured_video": True,
                "highlight_on_index": True,
                "video_order": 1,
                "discovered_at": "2026-11-28T10:00:00+01:00",
                "ai_summary": "Main talk.",
            },
            "https://www.youtube.com/shorts/PinShort001": {
                "title": "OpenShift 5 Architectural Short [Short]",
                "category": "Architecture and Cloud Strategy",
                "technology": "OpenShift 5",
                "year": "2026",
                "stars": 5,
                "is_featured_video": True,
                "highlight_short": True,
                "short_order": 1,
                "short_badge": "OPENSHIFT 5",
                "discovered_at": "2026-11-20T10:00:00+01:00",
                "ai_summary": "OpenShift 5 summary.",
            },
            "https://www.youtube.com/shorts/DynShortHi1": {
                "title": "High-Impact ARO Short [Short]",
                "category": "Architecture and Cloud Strategy",
                "technology": "ARO HCP",
                "company": "Nubenetes",
                "year": "2026",
                "stars": 5,
                "yt_views": 14200,
                "yt_likes": 600,
                "yt_comments": 40,
                "is_featured_video": True,
                "discovered_at": "2026-11-28T10:00:00+01:00",
                "ai_summary": "ARO HCP short.",
            },
            "https://www.youtube.com/shorts/ExtShortNo1": {
                "title": "Third-Party Viral Short [Short]",
                "category": "Architecture and Cloud Strategy",
                "technology": "Kubernetes",
                "year": "2026",
                "stars": 5,
                "yt_views": 99000,
                "yt_likes": 5000,
                "yt_comments": 200,
                "is_featured_video": True,
                "discovered_at": "2026-11-28T10:00:00+01:00",
                "ai_summary": "External short.",
            },
            "https://www.youtube.com/watch?v=LongTalkHi1": {
                "title": "High-Impact Long Talk",
                "category": "Observability and Monitoring",
                "technology": "OpenTelemetry",
                "year": "2026",
                "stars": 5,
                "yt_views": 12400,
                "yt_likes": 500,
                "yt_comments": 30,
                "is_featured_video": True,
                "discovered_at": "2026-11-28T10:00:00+01:00",
                "ai_summary": "OTel deep dive.",
            },
        }
        md = build_video_spotlight_md(inv, max_items=6, max_shorts=5, pinned_videos_path=None)
        self.assertIn('class="video-shorts-strip"', md)
        self.assertIn("PinShort001", md)
        self.assertIn("DynShortHi1", md)
        import re as _re
        shorts_section = _re.search(r'<div class="video-shorts-strip">(.*?)<div class="video-ranked-drawers"', md, _re.S)
        self.assertIsNotNone(shorts_section)
        self.assertNotIn("ExtShortNo1", shorts_section.group(1))
        self.assertIn("14.2k views", md)
        self.assertIn("12.4k views", md)
        # Strict HTML balance & zero iframes
        self.assertNotIn("<iframe", md)
        rendered_html = markdown.markdown(md, extensions=["md_in_html", "attr_list", "admonition", "pymdownx.details"])
        parser = _StrictTagBalanceParser()
        parser.feed(rendered_html)
        self.assertEqual(parser.errors, [], f"Unbalanced HTML tags: {parser.errors}")
        self.assertEqual(parser.stack, [], f"Unclosed HTML tags: {parser.stack}")

    def test_pin_expiration_iso_duration_and_weekly_stats_cron(self):
        from datetime import date
        from src.v2_video_portal import parse_iso8601_duration

        self.assertEqual(parse_iso8601_duration("PT1M8S"), "1:08")
        self.assertEqual(parse_iso8601_duration("PT58S"), "0:58")
        self.assertEqual(parse_iso8601_duration("PT1H2M5S"), "1:02:05")
        self.assertEqual(parse_iso8601_duration(""), "")

        yaml_sample = (
            "pinned_shorts:\n"
            "  - id: ActiveShort1\n"
            "    expires_at: '2027-03-01'\n"
            "    order: 1\n"
            "  - id: ExpiredShort\n"
            "    expires_at: '2026-11-01'\n"
            "    order: 2\n"
        )
        with tempfile.NamedTemporaryFile("w+", suffix=".yaml", delete=False, encoding="utf-8") as tmp:
            tmp.write(yaml_sample)
            tmp_path = tmp.name
        try:
            active = load_pinned_shorts(tmp_path, reference_date=date(2026, 12, 1))
            self.assertEqual([x["id"] for x in active], ["ActiveShort1"])
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        with open(".github/workflows/03.3.agentic_v2_videos.yml", "r", encoding="utf-8") as f:
            wf = f.read()
        self.assertIn("cron: '0 6 * * 0'", wf)
        self.assertIn("--stats-only", wf)

    def test_video_hub_drawers_jsonld_and_shorts_discovery_hooks(self):
        import json as _json
        import re as _re

        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            idx_md = f.read()
        with open("v2-docs/videos/index.md", "r", encoding="utf-8") as f:
            hub_md = f.read()

        for label, doc in (("v2-docs/index.md", idx_md), ("v2-docs/videos/index.md", hub_md)):
            m = _re.search(r'<script type="application/ld\+json">(.*?)</script>', doc)
            self.assertIsNotNone(m, f"Missing VideoObject JSON-LD in {label}")
            payload = _json.loads(m.group(1))
            self.assertEqual(payload.get("@type"), "ItemList")
            self.assertGreater(payload.get("numberOfItems", 0), 0)
            self.assertEqual(payload["itemListElement"][0]["item"]["@type"], "VideoObject")

        self.assertIn("## Top Ranked Videos by Format and Language", hub_md)
        for key in (
            "nubenetes-en-shorts",
            "nubenetes-en-long",
            "nubenetes-es-shorts",
            "nubenetes-es-long",
            "nubenetes-podcasts",
            "external-curated",
        ):
            self.assertIn(f'data-video-drawer="{key}"', hub_md)
        self.assertIn("Top 15 Nubenetes Podcasts (English & Spanish", hub_md)

        with open("src/enrich_videos.py", "r", encoding="utf-8") as f:
            enrich_src = f.read()
        self.assertIn("https://www.youtube.com/@nubenetes/shorts", enrich_src)
        self.assertIn("NUBENETES_PODCAST_PLAYLISTS", enrich_src)
        self.assertIn("feeds/videos.xml?playlist_id=", enrich_src)
        self.assertIn("yt_unavailable_at", enrich_src)

    def test_microsoft_learn_aks_for_it_admins_playlist_integration(self):
        with open("v2-docs/videos/index.md", "r", encoding="utf-8") as f:
            hub_md = f.read()
        with open("v2-docs/videos/cloud-native.md", "r", encoding="utf-8") as f:
            cn_md = f.read()
        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            idx_md = f.read()

        # Dedicated Official Cloud Vendor table precedes @nubenetes NotebookLM tracks (with zero embedded player/syllabus clutter)
        vendor_heading = "## Official Cloud Vendor Video Courses and Learning Playlists"
        nube_heading = "## Official Nubenetes NotebookLM Video Playlists"
        self.assertIn(vendor_heading, hub_md)
        self.assertIn(nube_heading, hub_md)
        self.assertLess(hub_md.index(vendor_heading), hub_md.index(nube_heading))
        self.assertIn("https://www.youtube.com/playlist?list=PLfdgU1_-HAx8", hub_md)
        self.assertIn("/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins", hub_md)
        self.assertNotIn("video-lazy-container", hub_md)
        self.assertNotIn("Expand Complete 36-Episode Syllabus", hub_md)
        self.assertNotIn("<iframe", hub_md)
        # Keep official vendor playlist isolated from @nubenetes-only NotebookLM section
        nube_section = hub_md[hub_md.index(nube_heading):]
        self.assertNotIn("PLfdgU1_-HAx8", nube_section)

        # Homepage Spotlight renders PLfdgU1_-HAx8 cleanly inside the 3-card row linking to Learning Dimensions
        self.assertIn('href="/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins"', idx_md)
        self.assertIn("https://i.ytimg.com/vi/U-0idLC4JKA/hqdefault.jpg", idx_md)
        self.assertIn("https://www.youtube.com/playlist?list=PLfdgU1_-HAx8", idx_md)

        # Learning Dimensions subpage keeps the collapsible embedded playlist player with accurate vendor badge
        self.assertIn("Microsoft Learn · Official Vendor Video Playlist", cn_md)
        self.assertIn('data-video-id="playlist-PLfdgU1_-HAx8"', cn_md)

    def test_aws_and_gcp_official_vendor_playlists_integration(self):
        with open("v2-docs/videos/index.md", "r", encoding="utf-8") as f:
            hub_md = f.read()
        with open("v2-docs/videos/cloud-native.md", "r", encoding="utf-8") as f:
            cn_md = f.read()
        with open("v2-docs/index.md", "r", encoding="utf-8") as f:
            idx_md = f.read()

        vendor_heading = "## Official Cloud Vendor Video Courses and Learning Playlists"
        primary_heading = "### 🏆 Primary Recommended Tracks (Start Here — 1 per Cloud)"
        comp_heading = "### 📚 Complementary Vendor Tracks (Official Conference Sessions, Live Demos & Updates)"
        nube_heading = "## Official Nubenetes NotebookLM Video Playlists"

        self.assertIn(primary_heading, hub_md)
        self.assertIn(comp_heading, hub_md)
        self.assertLess(hub_md.index(vendor_heading), hub_md.index(primary_heading))
        self.assertLess(hub_md.index(primary_heading), hub_md.index(comp_heading))
        self.assertLess(hub_md.index(comp_heading), hub_md.index(nube_heading))

        primary_section = hub_md[hub_md.index(primary_heading):hub_md.index(comp_heading)]
        comp_section = hub_md[hub_md.index(comp_heading):hub_md.index(nube_heading)]
        nube_section = hub_md[hub_md.index(nube_heading):]

        for pid in ("PL2yQDdvlhXf-Gzj7psv0r9d1u9_yYAGus", "PLIivdWyY5sqLZY4WH03ns4Pt2B8VzE1fq"):
            self.assertIn(pid, primary_section)
            self.assertNotIn(pid, nube_section)
            self.assertIn(pid, idx_md)
            self.assertRegex(
                cn_md,
                rf'data-video-id="playlist-{pid}"[^>]*data-channel="vendor"[^>]*data-format="playlist"',
            )

        # Retired 2023 GKE Essentials playlist must be completely removed
        for doc in (hub_md, idx_md, cn_md):
            self.assertNotIn("PLIivdWyY5sqLQ3m7WJDfBdMMqO12Q0vqg", doc)

        for comp_pid in (
            "PL2yQDdvlhXf9A21fHF45j_sciYhGuuWXb",
            "PLehXSATXjcQHdGTNwl0f_JZqQT_tkA0ca",
            "PLehXSATXjcQF7HOXqizHlrT8D9y0fY3V1",
            "PLBgogxgQVM9tEGqcLF7DL_Q0sst5RvPLn",
            "PLUtwsPnFtFfU",
            "PLIivdWyY5sqJ6sJ1CtBPjczMOae4TFQk3",
        ):
            self.assertIn(comp_pid, comp_section)
            self.assertNotIn(comp_pid, nube_section)

        # Homepage Spotlight order at the end: AKS -> AWS EKS -> GCP Next 2026
        self.assertLess(idx_md.index("U-0idLC4JKA"), idx_md.index("kgmgtiOYrS0"))
        self.assertLess(idx_md.index("kgmgtiOYrS0"), idx_md.index("yVvLjWDmb0Y"))

    def test_video_bugfixes_anchors_provenance_outliers_and_zero_iframes(self):
        import re as _re
        from pathlib import Path
        from src.v2_video_portal import (
            _format_video_duration,
            classify_video_provenance,
            is_technical_engineering_video,
        )

        # ISO-8601 duration bug fixed
        self.assertEqual(_format_video_duration({"yt_duration": "PT23M21S"}), "23:21")
        self.assertEqual(_format_video_duration({"yt_duration": "PT1H2M5S"}), "1:02:05")
        self.assertEqual(_format_video_duration({"title": "Talk (12:34)"}), "12:34")

        # 3-tier provenance classification
        self.assertEqual(
            classify_video_provenance("https://www.youtube.com/playlist?list=PLRghby2v9o6Q", {})[0],
            "nubenetes",
        )
        self.assertEqual(
            classify_video_provenance(
                "https://www.youtube.com/playlist?list=PLfdgU1_-HAx8",
                {"company": "Microsoft Learn"},
            ),
            ("vendor", "Microsoft Learn"),
        )
        self.assertEqual(
            classify_video_provenance(
                "https://www.youtube.com/watch?v=abc12345678",
                {"title": "Kubernetes: The Documentary"},
            )[0],
            "community",
        )

        # Non-engineering outliers excluded from Top-15 ranking
        self.assertFalse(is_technical_engineering_video("https://www.youtube.com/watch?v=cdZZpaB2kDM", {"title": "Elon Musk talks Twitter"}))
        self.assertFalse(is_technical_engineering_video("https://www.youtube.com/watch?v=aZ5EsdnpLMI", {"title": "Artificial Intelligence | 60 Minutes"}))
        self.assertFalse(is_technical_engineering_video("https://www.youtube.com/watch?v=hAwtrJlBVJY", {"title": "The Brutal Truth Behind Tech Layoffs"}))
        self.assertTrue(is_technical_engineering_video("https://www.youtube.com/watch?v=k8sTalk1234", {"title": "Kubernetes Internals"}))

        # No raw PT..S duration leak in visible HTML (JSON-LD legitimately uses ISO-8601) & no outliers in Top-15 drawers
        idx_md = Path("v2-docs/index.md").read_text(encoding="utf-8")
        idx_visible = _re.sub(r'<script type="application/ld\+json">.*?</script>', '', idx_md, flags=_re.S)
        hub_md = Path("v2-docs/videos/index.md").read_text(encoding="utf-8")
        hub_visible = _re.sub(r'<script type="application/ld\+json">.*?</script>', '', hub_md, flags=_re.S)
        self.assertNotIn("PT23M21S", idx_visible)
        self.assertNotIn("PT26M4S", idx_visible)
        self.assertIn('<span class="video-media-card__duration">23:21</span>', idx_visible)
        self.assertIn("nb-vidhub-controls", hub_md)
        self.assertIn("v2-mosaic-bridge", idx_md)
        for outlier_id in ("cdZZpaB2kDM", "aZ5EsdnpLMI", "hAwtrJlBVJY"):
            self.assertNotIn(outlier_id, idx_visible)
            self.assertNotIn(outlier_id, hub_visible)

        # Every video subpage card has non-empty Architectural Summary, anchor & deterministic data-channel
        for sub in ("ai-agents.md", "cloud-native.md", "devops-iac.md", "fundamentals.md"):
            txt = Path("v2-docs/videos", sub).read_text(encoding="utf-8")
            cards = _re.findall(r'\?\?\? note "[^"]+"(.*?)(?=\n<div id="(?:video|playlist)-|\n## |\Z)', txt, _re.S)
            self.assertGreater(len(cards), 0, f"No cards found in {sub}")
            for card in cards:
                m_sum = _re.search(r'!!! info "Architectural Summary"\n(.*?)\n\s*<center', card, _re.S)
                self.assertIsNotNone(m_sum, f"Missing Architectural Summary in {sub}")
                self.assertTrue(m_sum.group(1).strip(), f"Blank Architectural Summary in {sub}")
                self.assertRegex(card, r'data-channel="(?:nubenetes|vendor|community)"')
                self.assertRegex(card, r'data-format="(?:playlist|podcast|deep-dive|short)"')

        cn_md = Path("v2-docs/videos/cloud-native.md").read_text(encoding="utf-8")
        self.assertIn('<div id="playlist-PLfdgU1_-HAx8" class="v2-video-anchor"></div>', cn_md)
        self.assertRegex(
            cn_md,
            r'data-video-id="playlist-PLfdgU1_-HAx8"[^>]*data-channel="vendor"',
        )

        # Zero raw <iframe> tags across ALL rendered V2 markdown pages (including jenkins.md & about.md)
        raw_iframe_pages = [
            str(p) for p in Path("v2-docs").rglob("*.md")
            if "<iframe" in p.read_text(encoding="utf-8").lower()
        ]
        self.assertEqual(raw_iframe_pages, [], f"Found raw <iframe> in: {raw_iframe_pages}")

    def test_video_hub_learning_dimensions_overhaul_invariants(self):
        import re as _re
        from pathlib import Path

        hub_md = Path("v2-docs/videos/index.md").read_text(encoding="utf-8")
        # Upgraded 4-card Learning Dimensions grid with live counts & format quick links
        self.assertIn('class="nb-vid-dim-grid"', hub_md)
        self.assertIn('id="nb-vidhub-domain"', hub_md)
        self.assertIn('class="nb-vidhub-pill-row nb-vidhub-cloud-row"', hub_md)
        self.assertIn("76 playlists", hub_md)
        # Ensure MD001 heading hierarchy inside Learning Dimensions cards (<h3>, never <h4>)
        dim_block = _re.search(r'<div class="nb-vid-dim-grid" markdown="0">(.*?)</div>\s*\n\s*## Top Ranked Videos', hub_md, _re.S)
        self.assertIsNotNone(dim_block)
        self.assertIn("<h3", dim_block.group(1))
        self.assertNotIn("<h4", dim_block.group(1))

        hub_pids = list(dict.fromkeys(_re.findall(r"youtube\.com/playlist\?list=([A-Za-z0-9_-]+)", hub_md)))
        self.assertGreaterEqual(len(hub_pids), 76)
        dim_pids = set()

        for sub in ("ai-agents.md", "cloud-native.md", "devops-iac.md", "fundamentals.md"):
            txt = Path("v2-docs/videos", sub).read_text(encoding="utf-8")
            # Cross-dimension switcher & clickable stats bar present above .v2-resources-start
            self.assertIn("nb-viddim-intel", txt, f"Missing dimension intel bar in {sub}")
            self.assertIn('class="nb-viddim-tabs"', txt, f"Missing dimension tabs in {sub}")
            self.assertIn('class="v2-resources-start"', txt, f"Missing .v2-resources-start in {sub}")
            # Consolidated, non-duplicate H2 chapters (<= 12 per page)
            h2s = [ln[3:].strip() for ln in txt.splitlines() if ln.startswith("## ")]
            self.assertLessEqual(len(h2s), 12, f"Too many fragmented H2s in {sub}: {len(h2s)}")
            self.assertEqual(len(h2s), len(set(h2s)), f"Duplicate H2s in {sub}: {h2s}")
            # Zero malformed /embed/ hrefs and zero double-escaped &amp;amp; entities
            self.assertEqual(_re.findall(r'href="https://www\.youtube\.com/embed/[^"]*"', txt), [], f"Found /embed/ href in {sub}")
            self.assertNotIn("&amp;amp;", txt, f"Found double-escaped &amp;amp; in {sub}")
            # Structured taxonomy tags & actions present
            self.assertIn('data-vtag="', txt, f"Missing data-vtag taxonomy badges in {sub}")
            self.assertIn('class="v2-video-copy-btn"', txt, f"Missing Copy Link action in {sub}")
            self.assertIn('class="v2-video-hub-link"', txt, f"Missing companion V2 Hub link in {sub}")
            dim_pids.update(_re.findall(r'id="playlist-([A-Za-z0-9_-]+)"', txt))

        missing_pids = [p for p in hub_pids if p not in dim_pids]
        self.assertEqual(missing_pids, [], f"Hub playlists missing from Learning Dimensions: {missing_pids}")


if __name__ == "__main__":
    unittest.main()
