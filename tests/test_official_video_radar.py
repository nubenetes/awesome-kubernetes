import re
import unittest
from datetime import date
from pathlib import Path

from src.official_video_radar import (
    NUBENETES_CHANNEL_ID,
    OFFICIAL_RADAR_CHANNELS_PATH,
    OFFICIAL_RADAR_END,
    OFFICIAL_RADAR_SNAPSHOT_PATH,
    OFFICIAL_RADAR_START,
    clean_video_summary,
    is_excluded_noise,
    load_radar_config,
    select_monthly_radar,
)


def _cand(
    vid: str,
    cid: str,
    vg: str,
    title: str,
    pub: str,
    views: int,
    lang: str = "en",
    dur: int = 900,
    desc: str = "",
):
    return {
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "title": title,
        "description": desc or f"Deep technical walkthrough on {title}.",
        "published_at": pub,
        "views": views,
        "likes": views // 40,
        "comments": views // 400,
        "duration_sec": dur,
        "live_broadcast_content": "none",
        "channel_id": cid,
        "channel_name": vg,
        "badge": vg.upper(),
        "vendor_group": vg,
        "language": lang,
    }


class TestOfficialVideoRadar(unittest.TestCase):
    def test_nubenetes_and_noise_are_strictly_excluded(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        self.assertIn(NUBENETES_CHANNEL_ID, cfg["excluded_channel_ids"])
        ref = date(2026, 12, 23)
        cands = [
            _cand("nub12345678", NUBENETES_CHANNEL_ID, "nubenetes", "Kubernetes AI Agents Deep Dive", "2026-12-20", 999999),
            _cand("shr12345678", "UC1", "aws", "Kubernetes Tips #shorts", "2026-12-20", 50000, dur=55),
            _cand("apc12345678", "UC2", "gcp", "Kubernetes Asia Pacific Summit Recap", "2026-12-20", 50000),
            _cand("mlb12345678", "UC3", "gcp", "MLB + Gemini on Google Cloud", "2026-12-20", 500000),
            _cand("rsa12345678", "UC5", "es_a", "Todo lo que tenés que saber sobre el crackeo a RSA", "2026-12-20", 100000, lang="es"),
            _cand("rst12345678", "UC6", "es_b", "Por qué TODO se está reescribiendo en Rust", "2026-12-20", 400000, lang="es"),
            _cand("voy12345678", "UC7", "openai", "Introducing OpenAI Voyager", "2026-12-20", 1600000),
            _cand("toc12345678", "UC8", "cncf", "TOC Meeting 2026 12 08 - Sandbox Review", "2026-12-20", 5000),
            _cand("ok112345678", "UC4", "cncf", "Kubernetes Gateway API in Production", "2026-12-20", 12000),
        ]
        selected = select_monthly_radar(cands, cfg, reference_date=ref)
        ids = [v["video_id"] for v in selected]
        self.assertEqual(ids, ["ok112345678"])
        self.assertTrue(is_excluded_noise("New Way Now: Asia Pacific Kubernetes"))
        self.assertTrue(is_excluded_noise("Demo #shorts", "", "https://www.youtube.com/shorts/abc12345678"))
        self.assertTrue(is_excluded_noise("TOC Meeting 2026 12 08 - Sandbox Review"))

    def test_agentic_ai_on_kubernetes_outranks_generic_videos(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        ref = date(2026, 12, 23)
        cands = [
            _cand("iac12345678", "UC1", "redhat", "What is an Ansible Playbook?", "2026-12-20", 40000),
            _cand("k8s_ai_1234", "UC2", "cncf", "Treating Kubernetes as a Lean Kernel for AI Agents on Bare-Metal", "2026-12-18", 2000),
        ]
        selected = select_monthly_radar(cands, cfg, reference_date=ref)
        self.assertEqual([v["video_id"] for v in selected], ["k8s_ai_1234", "iac12345678"])

    def test_window_fallback_diversity_and_spanish_cap_with_en_backfill(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        ref = date(2026, 12, 23)
        cands = [
            # 4 ES videos (only 3 should be chosen, max 1 per vendor_group)
            _cand("es100000001", "UCes1", "es_a", "Agentes de IA en Kubernetes", "2026-12-18", 250000, lang="es"),
            _cand("es200000002", "UCes2", "es_b", "Agent Harness en 15 minutos para producción", "2026-12-15", 120000, lang="es"),
            _cand("es300000003", "UCes3", "es_c", "Observabilidad con OpenTelemetry en Kubernetes", "2026-12-12", 90000, lang="es"),
            _cand("es400000004", "UCes4", "es_d", "Docker y Terraform desde cero", "2026-12-11", 80000, lang="es"),
            # Duplicate vendor_group in EN (only 1 should win)
            _cand("en100000001", "UCen1", "aws", "Amazon EKS Auto Mode Deep Dive", "2026-12-20", 80000),
            _cand("en1dup00002", "UCen1b", "aws", "AWS ECS & Kubernetes Networking", "2026-12-19", 70000),
            _cand("en200000002", "UCen2", "azure", "AKS Confidential Computing Architecture", "2026-12-18", 60000),
            _cand("en300000003", "UCen3", "gcp", "GKE Inference with vLLM and TPUs", "2026-12-17", 50000),
            _cand("en400000004", "UCen4", "cncf", "Cilium eBPF & OpenTelemetry at Scale", "2026-12-16", 40000),
            _cand("en500000005", "UCen5", "github", "GitHub Copilot Coding Agent Harness", "2026-12-15", 35000),
            # 6th EN falls into 45-day fallback window
            _cand("en600000006", "UCen6", "nvidia", "NVIDIA Nemotron LLM Inference on K8s", "2026-11-15", 30000),
            # Too old even for fallback (>45 days)
            _cand("old00000007", "UCen7", "redhat", "OpenShift Virtualization Overview", "2026-10-01", 90000),
        ]
        selected = select_monthly_radar(cands, cfg, reference_date=ref)
        self.assertEqual(len(selected), 9)
        self.assertEqual(sum(1 for v in selected if v["language"] == "es"), 3)
        self.assertEqual(sum(1 for v in selected if v["language"] == "en"), 6)
        vgs = [v["vendor_group"] for v in selected]
        self.assertEqual(len(vgs), len(set(vgs)), "Must enforce max 1 video per vendor_group")
        self.assertIn("en600000006", [v["video_id"] for v in selected])
        self.assertNotIn("old00000007", [v["video_id"] for v in selected])
        # Row 1 order: 2 EN + 1 ES
        self.assertEqual([v["language"] for v in selected[:3]], ["en", "en", "es"])
        # Explicit 30-day expiration stamp
        self.assertTrue(all(v["expires_at"] == "2027-01-22" for v in selected))

        # Backfill EN when fewer than 3 ES videos qualify
        no_es = [c for c in cands if c["language"] == "en" and c["video_id"] != "en1dup00002"]
        sel_no_es = select_monthly_radar(no_es, cfg, reference_date=ref)
        self.assertEqual(len(sel_no_es), 6)
        self.assertEqual(sum(1 for v in sel_no_es if v["language"] == "es"), 0)

    def test_clean_video_summary_strips_links_and_promo_boilerplate(self):
        raw_google = (
            "Google Antigravity → https://g.dev/ai/antigravity-gcs\n"
            "How did AI coding change in 2026, and what comes next in 2027?\n"
        )
        self.assertTrue(clean_video_summary(raw_google).startswith("How did AI coding change in 2026"))
        raw_promo = (
            "► Mi Academia de Ciencias de la Computación: https://link.example\n"
            "Sígueme en https://instagram.com/example\n"
            "bettatechyt@gmail.com\n"
        )
        self.assertEqual(clean_video_summary(raw_promo), "")
        raw_short_intro = "That’s a wrap! 2026 has been a landmark year for AI research across reasoning and science."
        self.assertIn("landmark year for AI research", clean_video_summary(raw_short_intro))
        raw_es_cta = (
            "Hablemos del supuesto crackeo al RSA.\n"
            "Checkeá VulnFox en https://vulnfox.example\n"
            "Comunicado de https://example.com\n"
        )
        cleaned_es = clean_video_summary(raw_es_cta)
        self.assertEqual(cleaned_es, "Hablemos del supuesto crackeo al RSA.")
        self.assertNotIn("Checkeá", cleaned_es)
        self.assertNotIn("Comunicado", cleaned_es)

    def test_rendered_homepage_radar_and_workflow_wiring(self):
        import json

        idx_md = Path("v2-docs/index.md").read_text(encoding="utf-8")
        self.assertIn(OFFICIAL_RADAR_START, idx_md)
        self.assertIn(OFFICIAL_RADAR_END, idx_md)
        self.assertLess(idx_md.index("<!-- VIDEO_SPOTLIGHT_END -->"), idx_md.index(OFFICIAL_RADAR_START))
        self.assertLess(idx_md.index(OFFICIAL_RADAR_END), idx_md.index("## Visual Architecture Blueprints: Start Here and Track Guide"))

        radar_block = idx_md[idx_md.index(OFFICIAL_RADAR_START):idx_md.index(OFFICIAL_RADAR_END)]
        self.assertIn('id="official-radar-expand-more"', radar_block)
        self.assertNotIn("<iframe", radar_block.lower())
        self.assertNotIn(NUBENETES_CHANNEL_ID, radar_block)

        cards = re.findall(r'<div class="(video-spotlight-card(?: [^"]*)?)">', radar_block)
        self.assertEqual(len(cards), 9)
        self.assertEqual(sum("--extra" not in c for c in cards), 3)
        self.assertEqual(sum("--extra" in c for c in cards), 6)

        m_jsonld = re.search(r'<script type="application/ld\+json">(.*?)</script>', radar_block)
        self.assertIsNotNone(m_jsonld)
        payload = json.loads(m_jsonld.group(1))
        self.assertEqual(payload.get("@type"), "ItemList")
        self.assertEqual(payload.get("numberOfItems"), 9)

        # Snapshot exists and has zero @nubenetes items
        snap_txt = Path(OFFICIAL_RADAR_SNAPSHOT_PATH).read_text(encoding="utf-8")
        self.assertNotIn(NUBENETES_CHANNEL_ID, snap_txt)

        # Monthly + weekly workflow wired
        wf = Path(".github/workflows/03.3.agentic_v2_videos.yml").read_text(encoding="utf-8")
        self.assertIn("python src/official_video_radar.py", wf)
        self.assertIn("python src/official_video_radar.py --stats-only", wf)
        self.assertIn("data/official_radar_videos.yaml", wf)


if __name__ == "__main__":
    unittest.main()
