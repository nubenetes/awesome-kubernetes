import asyncio
import json
import os
import time
import unittest
from unittest.mock import patch

import httpx

import src.gemini_utils as gemini_utils
from src.gemini_utils import (
    call_gemini_with_retry,
    classify_model_metadata,
    discover_optimal_models,
    is_flash_model,
    is_pro_frontier_model,
    select_models_for_task,
)


def _build_catalog(raw_entries):
    meta_map = {}
    pool = []
    for raw in raw_entries:
        meta = classify_model_metadata(raw)
        meta_map[meta["name"]] = meta
        pool.append(meta["name"])
    return pool, meta_map


class TestGeminiModelSelector(unittest.TestCase):
    def test_gen4_hydrogen_beats_3_8_flash_for_fast_tasks(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-3.8-flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.7-flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-argon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-omni-1.2-flash", "inputTokenLimit": 131072, "outputTokenLimit": 65536},
            {"name": "models/gemini-flash-latest", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        fast = select_models_for_task(pool, meta, prefer_flash=True, use_grounding=False)
        self.assertEqual(fast[0], "gemini-4-hydrogen")
        self.assertEqual(fast[1], "gemini-3.8-flash")
        self.assertNotIn("gemini-4-carbon", fast)
        self.assertNotIn("gemini-4-argon", fast)
        # Omni and evergreen fall behind main versioned models
        self.assertGreater(fast.index("gemini-flash-latest"), fast.index("gemini-3.7-flash"))
        self.assertGreater(fast.index("gemini-omni-1.2-flash"), fast.index("gemini-flash-latest"))

    def test_unknown_future_codename_scheme_auto_adopted(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            # Brand-new Gen-5 naming without any legacy keywords or descriptive prose
            {"name": "models/gemini-5-zephyr", "description": "Gemini 5 Zephyr", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-5-titan", "description": "Gemini 5 Titan", "inputTokenLimit": 2097152, "outputTokenLimit": 32768},
        ])
        fast = select_models_for_task(pool, meta, prefer_flash=True, use_grounding=False)
        frontier = select_models_for_task(pool, meta, prefer_flash=False, use_grounding=True)

        # Gen 5 outranks Gen 4 on both paths without hardcoding "zephyr"/"titan"
        self.assertEqual(fast[0], "gemini-5-zephyr")
        self.assertIn("gemini-4-hydrogen", fast)
        self.assertEqual(frontier[0], "gemini-5-titan")
        self.assertIn("gemini-4-carbon", frontier)

    def test_description_fallback_infers_tiers_for_new_names(self):
        pool, meta = _build_catalog([
            {
                "name": "models/gemini-5-aurora",
                "description": "Most capable complex reasoning flagship model.",
                "inputTokenLimit": 1048576,
                "outputTokenLimit": 65536,
            },
            {
                "name": "models/gemini-5-breeze",
                "description": "Fast everyday workhorse model for rapid responses.",
                "inputTokenLimit": 1048576,
                "outputTokenLimit": 65536,
            },
        ])
        self.assertEqual(meta["gemini-5-aurora"]["tier"], "frontier")
        self.assertEqual(meta["gemini-5-breeze"]["tier"], "fast")

        fast = select_models_for_task(pool, meta, prefer_flash=True)
        frontier = select_models_for_task(pool, meta, prefer_flash=False)
        self.assertEqual(fast, ["gemini-5-breeze"])
        self.assertEqual(frontier, ["gemini-5-aurora"])

    def test_minor_version_and_stability_ordering(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-3.8-flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.10-flash-preview", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.10-flash-exp", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.10-flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        fast = select_models_for_task(pool, meta, prefer_flash=True)
        self.assertEqual(
            fast,
            [
                "gemini-3.10-flash",
                "gemini-3.10-flash-preview",
                "gemini-3.10-flash-exp",
                "gemini-3.8-flash",
            ],
        )

    def test_env_overrides_take_priority(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-4-hydrogen"},
            {"name": "models/gemini-4-carbon"},
        ])
        with patch.dict(os.environ, {"GEMINI_FAST_MODEL": "gemini-custom-fast", "GEMINI_PRO_MODEL": "gemini-custom-pro"}):
            fast = select_models_for_task(pool, meta, prefer_flash=True)
            frontier = select_models_for_task(pool, meta, use_grounding=True)
        self.assertEqual(fast[0], "gemini-custom-fast")
        self.assertEqual(frontier[0], "gemini-custom-pro")

    def test_role_predicates(self):
        self.assertTrue(is_flash_model("gemini-4-hydrogen"))
        self.assertTrue(is_flash_model("gemini-3.8-flash"))
        self.assertTrue(is_pro_frontier_model("gemini-4-carbon"))
        self.assertTrue(is_pro_frontier_model("gemini-4-argon"))
        self.assertFalse(is_pro_frontier_model("gemini-3-flash-preview"))

    def test_speed_tokens_outrank_frontier_tokens_in_compound_names(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-4-ultra"},
            {"name": "models/gemini-4-ultra-fast"},
            {"name": "models/gemini-4-ultra-lite"},
        ])
        self.assertEqual(meta["gemini-4-ultra"]["tier"], "frontier")
        self.assertEqual(meta["gemini-4-ultra-fast"]["tier"], "fast")
        self.assertEqual(meta["gemini-4-ultra-lite"]["tier"], "lite")
        self.assertEqual(select_models_for_task(pool, meta, prefer_flash=True)[0], "gemini-4-ultra-fast")

    def test_unversioned_aliases_and_grounding_respects_prefer_flash(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-pro"},
            {"name": "models/gemini-pro-latest"},
            {"name": "models/gemini-4-carbon"},
            {"name": "models/gemini-4-hydrogen"},
        ])
        self.assertTrue(meta["gemini-pro"]["is_evergreen"])
        self.assertTrue(meta["gemini-pro-latest"]["is_evergreen"])
        # prefer_flash=True with use_grounding=True stays on Fast tier for cost control
        fast_grounded = select_models_for_task(pool, meta, prefer_flash=True, use_grounding=True)
        self.assertEqual(fast_grounded[0], "gemini-4-hydrogen")
        self.assertNotIn("gemini-4-carbon", fast_grounded)
        # prefer_flash=False with use_grounding=True selects Frontier tier
        frontier_grounded = select_models_for_task(pool, meta, prefer_flash=False, use_grounding=True)
        self.assertEqual(frontier_grounded[0], "gemini-4-carbon")
        self.assertNotIn("gemini-4-hydrogen", frontier_grounded)

    def test_discovery_fallback_is_not_sticky(self):
        class _FakeResp:
            def __init__(self, code, payload):
                self.status_code = code
                self._payload = payload

            def json(self):
                return self._payload

        responses = [
            _FakeResp(500, {}),
            _FakeResp(200, {
                "models": [
                    {
                        "name": "models/gemini-5-photon",
                        "supportedGenerationMethods": ["generateContent"],
                        "inputTokenLimit": 1048576,
                        "outputTokenLimit": 65536,
                    }
                ]
            }),
        ]

        class _FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, *args, **kwargs):
                return responses.pop(0)

        with patch.object(gemini_utils, "DISCOVERED_MODELS", []), \
             patch.object(gemini_utils, "DISCOVERED_MODEL_METADATA", {}), \
             patch.object(gemini_utils, "_DISCOVERY_USED_FALLBACK", False), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
             patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeClient()):
            first = asyncio.run(discover_optimal_models())
            self.assertIn("gemini-4-hydrogen", first)
            second = asyncio.run(discover_optimal_models())
            self.assertEqual(second, ["gemini-5-photon"])


class TestGeminiRetryResilience(unittest.TestCase):
    def setUp(self):
        gemini_utils.THROTTLED_MODELS.clear()

    def tearDown(self):
        gemini_utils.THROTTLED_MODELS.clear()

    def _run_call(self, post_side_effect, sleep_side_effect=None, max_retries=1, prefer_flash=False, catalog_entries=None):
        pool, meta = _build_catalog(catalog_entries or [
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-argon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
        ])
        fake_keys_data = [{"key": "k1", "type": "PAY-AS-YOU-GO", "label": "Test Key"}]

        class _FakeResp:
            def __init__(self, code, payload):
                self.status_code = code
                self._payload = payload
                self.text = json.dumps(payload)

            def json(self):
                return self._payload

        class _FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def post(self, *args, **kwargs):
                res = post_side_effect(*args, **kwargs)
                if isinstance(res, Exception):
                    raise res
                return _FakeResp(*res)

        async def _invoke():
            with patch.object(gemini_utils, "GLOBAL_AI_SEMAPHORE", asyncio.Semaphore(5)), \
                 patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
                 patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", fake_keys_data), \
                 patch.object(gemini_utils, "CURRENT_KEY_INDEX", 0), \
                 patch.object(gemini_utils, "GLOBAL_COOLDOWN_UNTIL", 0), \
                 patch.object(gemini_utils, "DISCOVERED_MODELS", pool), \
                 patch.object(gemini_utils, "DISCOVERED_MODEL_METADATA", meta), \
                 patch.object(gemini_utils, "_DISCOVERY_USED_FALLBACK", False), \
                 patch.object(gemini_utils.SESSION_TRACKER, "track_call"), \
                 patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeClient()):
                if sleep_side_effect is not None:
                    with patch("src.gemini_utils.asyncio.sleep", side_effect=sleep_side_effect) as sleep_mock:
                        result = await call_gemini_with_retry.__wrapped__(
                            "test prompt",
                            response_format="json",
                            max_retries=max_retries,
                            prefer_flash=prefer_flash,
                            use_grounding=True,
                            role="Curator",
                        )
                        return result, sleep_mock
                result = await call_gemini_with_retry.__wrapped__(
                    "test prompt",
                    response_format="json",
                    max_retries=max_retries,
                    prefer_flash=prefer_flash,
                    use_grounding=True,
                    role="Curator",
                )
                return result, None

        return asyncio.run(_invoke())

    def test_read_timeout_uses_short_per_key_cooldown_not_global_ban(self):
        attempts = []
        ok_payload = {"candidates": [{"content": {"parts": [{"text": '[{"ok": true}]'}]}}]}

        def _post(url, **kwargs):
            attempts.append(url)
            if len(attempts) == 1:
                return httpx.ReadTimeout("timed out")
            return (200, ok_payload)

        before = time.time()
        result, _ = self._run_call(_post, max_retries=1)
        self.assertEqual(result, [{"ok": True}])
        self.assertNotIn("global_gemini-4-carbon", gemini_utils.THROTTLED_MODELS)
        self.assertIn("0_gemini-4-carbon", gemini_utils.THROTTLED_MODELS)
        cooldown_remaining = gemini_utils.THROTTLED_MODELS["0_gemini-4-carbon"] - before
        self.assertGreater(cooldown_remaining, 0)
        self.assertLessEqual(cooldown_remaining, 30)

    def test_between_round_cooldown_runs_inside_attempt_loop(self):
        attempts = []
        sleep_calls = []
        ok_payload = {"candidates": [{"content": {"parts": [{"text": '[{"ok": true}]'}]}}]}

        def _post(url, **kwargs):
            attempts.append(url)
            # Fail both models in round 0, succeed on first call of round 1
            if len(attempts) <= 2:
                return httpx.ReadTimeout("timed out")
            return (200, ok_payload)

        async def _fake_sleep(delay):
            sleep_calls.append(delay)
            gemini_utils.THROTTLED_MODELS.clear()

        result, _ = self._run_call(_post, sleep_side_effect=_fake_sleep, max_retries=1)
        self.assertEqual(result, [{"ok": True}])
        self.assertEqual(len(attempts), 3)
        self.assertIn(2.0, sleep_calls)

    def test_fast_grounded_call_escalates_to_frontier_only_on_failure(self):
        attempts = []
        ok_payload = {"candidates": [{"content": {"parts": [{"text": '[{"ok": true}]'}]}}]}

        def _post(url, **kwargs):
            attempts.append(url)
            if "gemini-4-hydrogen" in url:
                return (503, {})
            return (200, ok_payload)

        catalog = [
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
        ]
        result, _ = self._run_call(_post, max_retries=0, prefer_flash=True, catalog_entries=catalog)
        self.assertEqual(result, [{"ok": True}])
        self.assertEqual(len(attempts), 2)
        self.assertIn("models/gemini-4-hydrogen:", attempts[0])
        self.assertIn("models/gemini-4-carbon:", attempts[1])

    def test_session_tracker_tier_cost_and_grounding_accounting(self):
        fake_keys = [{"key": "k1", "type": "PAY-AS-YOU-GO", "label": "Test Key"}]
        _, meta = _build_catalog([
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.8-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        with patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", fake_keys), \
             patch.object(gemini_utils, "DISCOVERED_MODEL_METADATA", meta):
            tracker = gemini_utils.GeminiSessionTracker()
            tracker.track_call(
                0, "gemini-4-hydrogen", 200,
                {"promptTokenCount": 1_000_000, "candidatesTokenCount": 0},
                role="Curator", use_grounding=True,
            )
            tracker.track_call(
                0, "gemini-4-carbon", 200,
                {"promptTokenCount": 0, "candidatesTokenCount": 1_000_000},
                role="Debate-Synthesis", use_grounding=False,
            )
            tracker.track_call(
                0, "gemini-3.8-flash-lite", 200,
                {"promptTokenCount": 1_000_000, "candidatesTokenCount": 1_000_000},
                role="General", use_grounding=False,
            )
            self.assertEqual(tracker.grounded_calls, 1)
            self.assertEqual(tracker.tier_tokens["fast"], [1_000_000, 0])
            self.assertEqual(tracker.tier_tokens["frontier"], [0, 1_000_000])
            self.assertEqual(tracker.tier_tokens["lite"], [1_000_000, 1_000_000])
            report = tracker.get_intelligence_report()
            self.assertIn("**Grounded Search Calls**: 1", report)
            self.assertIn("**Tier Token Breakdown**:", report)
            # 0.28 + 10.00 + (0.08 + 0.30) = 10.6600 EUR
            self.assertIn("10.6600 €", report)


if __name__ == "__main__":
    unittest.main()
