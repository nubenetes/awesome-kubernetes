import json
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
    load_pinned_video_ids,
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
    def test_nubenetes_pinned_and_noise_are_strictly_excluded(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        self.assertIn(NUBENETES_CHANNEL_ID, cfg["excluded_channel_ids"])
        ref = date(2026, 12, 23)
        cands = [
            _cand("nub12345678", NUBENETES_CHANNEL_ID, "nubenetes", "Kubernetes AI Agents Deep Dive", "2026-12-20", 999999),
            _cand("pin12345678", "UC9", "returngis", "Software Factory con GitHub Copilot", "2026-12-20", 99999, lang="es"),
            _cand("shr12345678", "UC1", "aws", "Kubernetes Tips #shorts", "2026-12-20", 50000, dur=55),
            _cand("apc12345678", "UC2", "gcp", "Kubernetes Asia Pacific Summit Recap", "2026-12-20", 50000),
            _cand("mlb12345678", "UC3", "gcp", "MLB + Gemini on Google Cloud", "2026-12-20", 500000),
            _cand("rsa12345678", "UC5", "es_a", "Todo lo que tenés que saber sobre el crackeo a RSA", "2026-12-20", 100000, lang="es"),
            _cand("rst12345678", "UC6", "es_b", "Por qué TODO se está reescribiendo en Rust", "2026-12-20", 400000, lang="es"),
            _cand("voy12345678", "UC7", "openai", "Introducing OpenAI Voyager", "2026-12-20", 1600000),
            _cand("toc12345678", "UC8", "cncf", "TOC Meeting 2026 12 08 - Sandbox Review", "2026-12-20", 5000),
            _cand("ok112345678", "UC4", "cncf", "Kubernetes Gateway API in Production", "2026-12-20", 12000),
        ]
        grouped = select_monthly_radar(cands, cfg, reference_date=ref, excluded_video_ids={"pin12345678"})
        self.assertEqual([v["video_id"] for v in grouped["en"]], ["ok112345678"])
        self.assertEqual(grouped["es"], [])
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
        grouped = select_monthly_radar(cands, cfg, reference_date=ref)
        self.assertEqual([v["video_id"] for v in grouped["en"]], ["k8s_ai_1234", "iac12345678"])

    def test_separate_9_en_and_9_es_with_diversity_and_fallback(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        ref = date(2026, 12, 23)
        cands = []
        en_topics = [
            ("aws", "Amazon EKS Auto Mode for AI Agents"),
            ("azure", "AKS Confidential Computing Architecture"),
            ("gcp", "GKE Inference with vLLM and TPUs"),
            ("cncf", "Cilium eBPF & OpenTelemetry at Scale"),
            ("github", "GitHub Copilot Coding Agent Harness"),
            ("nvidia", "NVIDIA Nemotron On-Prem AI Inference"),
            ("docker", "Docker Hardened Images for Kubernetes"),
            ("redhat", "OpenShift 5 and Lightspeed AI"),
            ("grafana", "Grafana Agent Observability with MCP"),
            ("datadog", "Datadog SRE Agent Insights"),
        ]
        for i, (vg, title) in enumerate(en_topics, 1):
            pub = "2026-11-15" if i == 9 else "2026-12-18"
            cands.append(_cand(f"en{i:09d}", f"UCen{i}", vg, title, pub, 10000 + i * 1000))
        # Duplicate vendor_group in EN must not double-count
        cands.append(_cand("endup000001", "UCen1b", "aws", "AWS EKS Networking Deep Dive", "2026-12-20", 90000))

        es_topics = [
            ("es1", "Agentes de IA en Kubernetes"),
            ("es2", "Agent Harness en 15 minutos para producción"),
            ("es3", "Observabilidad con OpenTelemetry en Kubernetes"),
            ("es4", "Docker y Terraform desde cero"),
            ("es5", "Aprende DevOps con Linux, Nginx y Bash"),
            ("es6", "Prompt Injection en Agentes de IA"),
            ("es7", "Context rot e ingeniería de contexto en agentes"),
            ("es8", "Hosting y Postgres en AWS Amplify"),
            ("es9", "Aprende MCP y servidores para agentes"),
            ("es10", "Nix y Flakes reproducibles sin contenedores"),
        ]
        for i, (vg, title) in enumerate(es_topics, 1):
            cands.append(_cand(f"es{i:09d}", f"UCes{i}", vg, title, "2026-12-15", 20000 + i * 1000, lang="es"))
        cands.append(_cand("old00000007", "UCold", "suse", "OpenShift Virtualization Overview", "2026-10-01", 90000))

        grouped = select_monthly_radar(cands, cfg, reference_date=ref)
        self.assertEqual(len(grouped["en"]), 9)
        self.assertEqual(len(grouped["es"]), 9)
        self.assertEqual(len({v["vendor_group"] for v in grouped["en"]}), 9)
        self.assertEqual(len({v["vendor_group"] for v in grouped["es"]}), 9)
        self.assertNotIn("old00000007", [v["video_id"] for v in grouped["en"]])
        self.assertTrue(all(v["expires_at"] == "2027-01-22" for v in grouped["en"] + grouped["es"]))

    def test_progressive_fallback_fills_shortfall_during_holiday_lull(self):
        cfg, _ = load_radar_config(OFFICIAL_RADAR_CHANNELS_PATH)
        ref = date(2027, 1, 1)
        cands = [
            # 6 distinct ES vendors inside the primary 30d window
            _cand("es_fazt_001", "UCf", "fazt", "MCP, CLI, llms.txt para agentes", "2026-12-30", 22000, lang="es"),
            _cand("es_gent_001", "UCg", "gentleman", "Qué es el context rot en agentes", "2026-12-19", 14600, lang="es"),
            _cand("es_hola_001", "UCh", "holamundo", "Las mejores skills y MCP ahora", "2026-12-31", 21600, lang="es"),
            _cand("es_prgx_001", "UCp", "programadorx", "n8n Cloud vs tu propio servidor", "2026-12-06", 144000, lang="es"),
            _cand("es_rtng_001", "UCr", "returngis", "Nix y Flakes: entornos reproducibles sin contenedores", "2026-12-02", 3300, lang="es"),
            _cand("es_cdly_001", "UCc", "codelytv", "Cómo crear un producto usando una Software Factory", "2026-12-16", 14200, lang="es"),
            # 7th distinct ES vendor at 58d (within extended 90d fallback window)
            _cand("es_azau_001", "UCa", "azaustre", "Hermes en mi servidor: configuración real", "2026-11-04", 2500, lang="es"),
            # Two extra <=45d videos from existing ES vendors (23d and 38d)
            _cand("es_rtng_002", "UCr", "returngis", "Adiós al código sin documentar: Archify con agentes", "2026-12-09", 4900, lang="es"),
            _cand("es_cdly_002", "UCc", "codelytv", "Agent Harness en 15 minutos", "2026-11-24", 24800, lang="es"),
            # One extra 56d video from an existing ES vendor (should lose to the two <=45d second picks)
            _cand("es_hola_002", "UCh", "holamundo", "Así desarrollo aplicaciones con agentes de IA", "2026-11-06", 146000, lang="es"),
            # Stale video at 110d (>90d) must stay excluded
            _cand("es_old_0001", "UCo", "stale_es", "Agentes de IA en Kubernetes en producción", "2026-09-13", 500000, lang="es"),
        ]
        grouped = select_monthly_radar(cands, cfg, reference_date=ref)
        es = grouped["es"]
        es_ids = [v["video_id"] for v in es]
        self.assertEqual(len(es), 9)
        self.assertEqual(len({v["vendor_group"] for v in es}), 7)
        self.assertIn("es_azau_001", es_ids)
        self.assertIn("es_rtng_002", es_ids)
        self.assertIn("es_cdly_002", es_ids)
        self.assertNotIn("es_hola_002", es_ids)
        self.assertNotIn("es_old_0001", es_ids)
        counts: dict[str, int] = {}
        for v in es:
            counts[v["vendor_group"]] = counts.get(v["vendor_group"], 0) + 1
        self.assertTrue(all(c <= 2 for c in counts.values()))

    def test_clean_video_summary_strips_links_sponsors_and_cta_boilerplate(self):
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
        raw_es_cta = (
            "Hablemos del supuesto crackeo al RSA.\n"
            "Checkeá VulnFox en https://vulnfox.example\n"
            "Comunicado de https://example.com\n"
        )
        self.assertEqual(clean_video_summary(raw_es_cta), "Hablemos del supuesto crackeo al RSA.")
        raw_sponsor = "LiberNovo Omni Pro, la silla ergonómica dinámica que uso cada día.\n"
        self.assertEqual(clean_video_summary(raw_sponsor), "")

    def test_rendered_homepage_radar_9_en_and_9_es_and_workflow_wiring(self):
        idx_md = Path("v2-docs/index.md").read_text(encoding="utf-8")
        self.assertIn(OFFICIAL_RADAR_START, idx_md)
        self.assertIn(OFFICIAL_RADAR_END, idx_md)
        self.assertLess(idx_md.index("<!-- VIDEO_SPOTLIGHT_END -->"), idx_md.index(OFFICIAL_RADAR_START))
        self.assertLess(idx_md.index(OFFICIAL_RADAR_END), idx_md.index("## Visual Architecture Blueprints: Start Here and Track Guide"))

        radar_block = idx_md[idx_md.index(OFFICIAL_RADAR_START):idx_md.index(OFFICIAL_RADAR_END)]
        self.assertNotIn("<iframe", radar_block.lower())
        self.assertNotIn(NUBENETES_CHANNEL_ID, radar_block)

        # English group MUST appear clearly separated BEFORE Spanish group
        en_marker = '<div class="video-radar-group video-radar-group--en">'
        es_marker = '<div class="video-radar-group video-radar-group--es">'
        self.assertIn(en_marker, radar_block)
        self.assertIn(es_marker, radar_block)
        self.assertLess(radar_block.index(en_marker), radar_block.index(es_marker))

        en_block = radar_block[radar_block.index(en_marker):radar_block.index(es_marker)]
        es_block = radar_block[radar_block.index(es_marker):]

        for block, tid in ((en_block, "official-radar-en-expand-more"), (es_block, "official-radar-es-expand-more")):
            self.assertIn(f'id="{tid}"', block)
            cards = re.findall(r'<div class="(video-spotlight-card(?: [^"]*)?)">', block)
            self.assertEqual(len(cards), 9)
            self.assertEqual(sum("--extra" not in c for c in cards), 3)
            self.assertEqual(sum("--extra" in c for c in cards), 6)

        # Zero pinned video duplication inside Radar
        for pid in load_pinned_video_ids():
            if len(pid) == 11:
                self.assertNotIn(pid, radar_block, f"Pinned video {pid} duplicated inside Official Radar")

        m_jsonld = re.search(r'<script type="application/ld\+json">(.*?)</script>', radar_block)
        self.assertIsNotNone(m_jsonld)
        payload = json.loads(m_jsonld.group(1))
        self.assertEqual(payload.get("@type"), "ItemList")
        self.assertEqual(payload.get("numberOfItems"), 18)

        snap_txt = Path(OFFICIAL_RADAR_SNAPSHOT_PATH).read_text(encoding="utf-8")
        self.assertNotIn(NUBENETES_CHANNEL_ID, snap_txt)

        wf = Path(".github/workflows/03.3.agentic_v2_videos.yml").read_text(encoding="utf-8")
        self.assertIn("python src/official_video_radar.py", wf)
        self.assertIn("python src/official_video_radar.py --stats-only", wf)
        self.assertIn("data/official_radar_videos.yaml", wf)


if __name__ == "__main__":
    unittest.main()
