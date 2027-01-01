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
        gemini_utils.NO_THINKING_CONFIG_MODELS.clear()
        gemini_utils._MINIMAL_UNSUPPORTED_MODELS.clear()
        gemini_utils._FREE_TIER_COOLDOWN.clear()
        gemini_utils.DISCOVERED_FREE_MODELS.clear()
        gemini_utils._FREE_DISCOVERY_KEY_ID = None
        gemini_utils._FREE_KEY_UNAVAILABLE_MODELS.clear()
        gemini_utils.SESSION_TRACKER.reset()

    def tearDown(self):
        gemini_utils.THROTTLED_MODELS.clear()
        gemini_utils.NO_THINKING_CONFIG_MODELS.clear()
        gemini_utils._MINIMAL_UNSUPPORTED_MODELS.clear()
        gemini_utils._FREE_TIER_COOLDOWN.clear()
        gemini_utils.DISCOVERED_FREE_MODELS.clear()
        gemini_utils._FREE_DISCOVERY_KEY_ID = None
        gemini_utils._FREE_KEY_UNAVAILABLE_MODELS.clear()
        gemini_utils.SESSION_TRACKER.reset()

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
            {"name": "models/gemini-4-neon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.8-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        with patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", fake_keys), \
             patch.object(gemini_utils, "DISCOVERED_MODEL_METADATA", meta):
            self.assertTrue(is_pro_frontier_model("gemini-4-neon"))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-4-neon"), (2.85, 14.25))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-5-mystery"), (3.80, 19.00))
            self.assertEqual(gemini_utils.get_model_rates_eur("github-models/openai/gpt-4.1-mini"), (0.0, 0.0))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-2.5-flash-lite"), (0.12, 0.45))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-3.1-flash-lite"), (0.25, 1.45))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-3.5-flash-lite"), (0.30, 2.40))
            self.assertEqual(gemini_utils.get_model_rates_eur("gemini-helium"), (1.45, 7.15))

            tracker = gemini_utils.GeminiSessionTracker()
            # Includes toolUsePromptTokenCount (500k) + totalTokenCount delta safety net (100k unaccounted -> output)
            tracker.track_call(
                0, "gemini-4-hydrogen", 200,
                {
                    "promptTokenCount": 500_000,
                    "toolUsePromptTokenCount": 500_000,
                    "candidatesTokenCount": 0,
                    "thoughtsTokenCount": 400_000,
                    "totalTokenCount": 1_500_000,
                },
                role="Curator", use_grounding=True, grounding_queries=1,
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
            self.assertEqual(tracker.grounded_queries, 1)
            self.assertEqual(tracker.total_tokens_thoughts, 500_000)
            self.assertEqual(tracker.tier_tokens["fast"], [1_000_000, 500_000])
            self.assertEqual(tracker.tier_tokens["frontier"], [0, 1_000_000])
            self.assertEqual(tracker.tier_tokens["lite"], [1_000_000, 1_000_000])
            report = tracker.get_intelligence_report()
            self.assertIn("**Thinking Tokens (billed as Output)**: 500,000", report)
            self.assertIn("**Grounded Search Calls**: 1", report)
            self.assertIn("**Grounded Search Queries**: 1", report)
            self.assertIn("**Tier Token Breakdown**:", report)
            self.assertIn("Est. Cost (EUR)", report)
            # Token cost: (1.45 + 0.5*7.15) + 19.00 + (0.30 + 2.40) = 5.025 + 19.00 + 2.70 = 26.725 EUR
            # Grounding cost: 1 query * 14.00 / 1000 = 0.014 EUR -> Total = 26.739 -> €26.74
            self.assertAlmostEqual(tracker.token_cost_eur(), 26.725, places=4)
            self.assertAlmostEqual(tracker.grounding_cost_eur(), 0.014, places=4)
            self.assertIn("€5.03", report)
            self.assertIn("€19.00", report)
            self.assertIn("€26.74", report)

    def test_cached_input_and_batch_discounts(self):
        fake_keys = [{"key": "k1", "type": "PAY-AS-YOU-GO", "label": "Test Key"}]
        with patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", fake_keys):
            tracker = gemini_utils.GeminiSessionTracker()
            # 1M input (900k cached at 90% off -> 0.145*0.1? Wait: 100k*1.45 + 900k*0.145 = 0.145 + 0.1305 = 0.2755)
            # + 0 output, with is_batch=True (-50%) -> 0.13775 EUR
            tracker.track_call(
                0, "gemini-2.5-flash", 200,
                {"promptTokenCount": 1_000_000, "cachedContentTokenCount": 900_000, "candidatesTokenCount": 0},
                role="Batch-Curator", is_batch=True,
            )
            # gemini-2.5-flash rate = (0.30, 2.40):
            # non-cached = 0.1 * 0.30 = 0.03; cached = 0.9 * 0.03 = 0.027 -> sum = 0.057 -> batch 50% = 0.0285 EUR
            self.assertEqual(tracker.total_tokens_cached, 900_000)
            self.assertEqual(tracker.batch_calls, 1)
            self.assertAlmostEqual(tracker.token_cost_eur(), 0.0285, places=5)
            report = tracker.get_intelligence_report()
            self.assertIn("**Cached Input Tokens (90% off)**: 900,000", report)
            self.assertIn("**Batch API Calls (-50% discount)**: 1", report)

    def test_free_first_cascade_github_models_then_free_key_then_paid(self):
        calls = []

        class _FakeResp:
            def __init__(self, code, payload):
                self.status_code = code
                self._payload = payload
                self.text = json.dumps(payload)

            def json(self):
                return self._payload

        def _make_client(post_fn):
            class _FakeClient:
                async def __aenter__(self):
                    return self

                async def __aexit__(self, *args):
                    return False

                async def post(self, url, **kwargs):
                    return post_fn(url, **kwargs)

            return _FakeClient()

        # Case 1: GitHub Models succeeds at €0.00, paid Gemini never called
        def _post_gh_ok(url, **kwargs):
            calls.append(url)
            if "models.github.ai" in url:
                return _FakeResp(200, {"choices": [{"message": {"content": '{"ok": "gh"}'}}]})
            raise AssertionError(f"Unexpected paid call {url}")

        with patch.dict(os.environ, {"GEMINI_FREE_FIRST": "true", "DISABLE_GITHUB_MODELS": "false", "GITHUB_MODELS_TOKEN": "gh_tok", "GEMINI_FREE_PR_KEY": "free_k"}), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
             patch("src.gemini_utils.httpx.AsyncClient", side_effect=lambda *a, **kw: _make_client(_post_gh_ok)):
            res = asyncio.run(call_gemini_with_retry.__wrapped__("hello", response_format="json", prefer_flash=True, role="Triage-Lite"))
        self.assertEqual(res, {"ok": "gh"})
        self.assertEqual(gemini_utils.SESSION_TRACKER.free_tier_calls, 1)
        self.assertEqual(gemini_utils.SESSION_TRACKER.estimated_cost_eur(), 0.0)

        # Case 2: GitHub Models returns 429 -> cascades to GEMINI_FREE_PR_KEY at €0.00 (key in header, not URL)
        gemini_utils.SESSION_TRACKER.reset()
        gemini_utils._FREE_TIER_COOLDOWN.clear()
        calls.clear()

        def _post_free_key_ok(url, **kwargs):
            hdrs = kwargs.get("headers") or {}
            calls.append((url, hdrs))
            if "models.github.ai" in url:
                return _FakeResp(429, {"error": "rate limit"})
            if hdrs.get("x-goog-api-key") == "free_k":
                return _FakeResp(200, {"candidates": [{"content": {"parts": [{"text": '{"ok": "free_gemini"}'}]}}], "usageMetadata": {"promptTokenCount": 100, "candidatesTokenCount": 10}})
            raise AssertionError(f"Unexpected paid call {url}")

        with patch.dict(os.environ, {"GEMINI_FREE_FIRST": "true", "DISABLE_GITHUB_MODELS": "false", "GITHUB_MODELS_TOKEN": "gh_tok", "GEMINI_FREE_PR_KEY": "free_k"}), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
             patch("src.gemini_utils.httpx.AsyncClient", side_effect=lambda *a, **kw: _make_client(_post_free_key_ok)):
            res = asyncio.run(call_gemini_with_retry.__wrapped__("hello", response_format="json", prefer_flash=True, role="Triage-Lite"))
        self.assertEqual(res, {"ok": "free_gemini"})
        self.assertEqual(gemini_utils.SESSION_TRACKER.free_tier_calls, 1)
        self.assertEqual(gemini_utils.SESSION_TRACKER.estimated_cost_eur(), 0.0)
        self.assertTrue(all("key=" not in u for u, _ in calls))

    def test_free_tier_default_skips_retired_github_models_and_self_heals_404_and_429(self):
        post_calls = []

        class _FakeResp:
            def __init__(self, code, payload):
                self.status_code = code
                self._payload = payload
                self.text = json.dumps(payload)

            def json(self):
                return self._payload

        def _make_client(get_fn, post_fn):
            class _FakeClient:
                async def __aenter__(self):
                    return self

                async def __aexit__(self, *args):
                    return False

                async def get(self, url, **kwargs):
                    return get_fn(url, **kwargs)

                async def post(self, url, **kwargs):
                    return post_fn(url, **kwargs)

            return _FakeClient()

        free_catalog = {
            "models": [
                {"name": "models/gemini-2.5-flash-lite", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                {"name": "models/gemini-3.5-flash-lite", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                {"name": "models/gemini-helium", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                {"name": "models/gemini-4-carbon", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            ]
        }

        def _get(url, **kwargs):
            return _FakeResp(200, free_catalog)

        def _post(url, **kwargs):
            post_calls.append(url)
            if "models.github.ai" in url:
                raise AssertionError("Retired GitHub Models must be skipped by default")
            if "gemini-2.5-flash-lite" in url:
                return _FakeResp(404, {"error": {"code": 404, "message": "This model models/gemini-2.5-flash-lite is no longer available to new users."}})
            if "gemini-3.5-flash-lite" in url:
                if len(post_calls) == 2:
                    return _FakeResp(200, {"candidates": [{"content": {"parts": [{"text": '{"ok": "healed_35"}'}]}}], "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 10}})
                return _FakeResp(429, {"error": {"code": 429, "message": "Quota exceeded for requests per minute"}})
            if "gemini-helium" in url:
                return _FakeResp(200, {"candidates": [{"content": {"parts": [{"text": '{"ok": "rotated_helium"}'}]}}], "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 10}})
            raise AssertionError(f"Unexpected call {url}")

        env = {"GEMINI_FREE_FIRST": "true", "GITHUB_MODELS_TOKEN": "gh_tok", "GEMINI_FREE_PR_KEY": "free_k1", "GEMINI_FREE_MODEL": "gemini-2.5-flash-lite"}
        with patch.dict(os.environ, env, clear=False), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
             patch("src.gemini_utils.httpx.AsyncClient", side_effect=lambda *a, **kw: _make_client(_get, _post)):
            # First call: 2.5-flash-lite 404 evicted -> succeeds on 3.5-flash-lite (€0.00)
            res1 = asyncio.run(call_gemini_with_retry.__wrapped__("hello", response_format="json", prefer_flash=True, role="Triage-Lite"))
            self.assertEqual(res1, {"ok": "healed_35"})
            self.assertIn("gemini-2.5-flash-lite", gemini_utils._FREE_KEY_UNAVAILABLE_MODELS)
            self.assertNotIn("gemini-4-carbon", gemini_utils.DISCOVERED_FREE_MODELS)

            # Second call: skips evicted 2.5-flash-lite, hits 429 on 3.5-flash-lite, rotates to gemini-helium (€0.00)
            res2 = asyncio.run(call_gemini_with_retry.__wrapped__("hello again", response_format="json", prefer_flash=True, role="Triage-Lite"))
            self.assertEqual(res2, {"ok": "rotated_helium"})
            self.assertEqual(sum(1 for u in post_calls if "gemini-2.5-flash-lite" in u), 1)
            self.assertEqual(gemini_utils.SESSION_TRACKER.estimated_cost_eur(), 0.0)
            self.assertEqual(gemini_utils.SESSION_TRACKER.free_tier_calls, 2)

    def test_cost_optimal_mode_evolves_across_generations_and_deprecations(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-helium", "displayName": "Gemini Helium", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.8-flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.5-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.1-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-2.5-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-flash-lite-latest", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-flash-latest", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-5-mystery", "description": "Gemini 5 Mystery", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        self.assertEqual(meta["gemini-helium"]["major"], 4)
        self.assertFalse(meta["gemini-helium"]["is_evergreen"])
        self.assertEqual(meta["gemini-helium"]["tier"], "fast")

        with patch.dict(os.environ, {"GEMINI_COST_OPTIMAL": "true", "GEMINI_FAST_MODEL": "gemini-2.5-flash"}, clear=False):
            fast_remapped = select_models_for_task(pool, meta, prefer_flash=True)
            self.assertEqual(fast_remapped[0], "gemini-3.5-flash-lite")

        with patch.dict(os.environ, {"GEMINI_COST_OPTIMAL": "true"}, clear=False):
            lite_order = select_models_for_task(pool, meta, prefer_flash=True, prefer_lite=True)
            self.assertEqual(lite_order[0], "gemini-2.5-flash-lite")
            self.assertEqual(lite_order[1], "gemini-3.5-flash-lite")
            self.assertGreater(lite_order.index("gemini-5-mystery"), lite_order.index("gemini-helium"))

            fast_order = select_models_for_task(pool, meta, prefer_flash=True, prefer_lite=False)
            self.assertEqual(fast_order[0], "gemini-3.5-flash-lite")
            self.assertIn("gemini-helium", fast_order)
            self.assertLess(fast_order.index("gemini-helium"), fast_order.index("gemini-4-hydrogen"))
            self.assertGreater(fast_order.index("gemini-5-mystery"), fast_order.index("gemini-3.8-flash"))

            # Future generation: 2.5 & 3.x removed, gemini-5.0-flash-lite appears -> auto-promoted to #1
            future_pool, future_meta = _build_catalog([
                {"name": "models/gemini-helium", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                {"name": "models/gemini-5.0-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                {"name": "models/gemini-flash-lite-latest", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            ])
            self.assertEqual(select_models_for_task(future_pool, future_meta, prefer_flash=True)[0], "gemini-5.0-flash-lite")
            self.assertEqual(select_models_for_task(future_pool, future_meta, prefer_flash=True, prefer_lite=True)[0], "gemini-5.0-flash-lite")

        # discover_optimal_models filters deprecated endpoints
        class _FakeResp:
            status_code = 200

            def json(self):
                return {
                    "models": [
                        {"name": "models/gemini-4-argon", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576},
                        {"name": "models/gemini-2.5-flash", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576},
                        {"name": "models/gemini-3.5-flash-lite", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576},
                        {"name": "models/gemini-helium", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576},
                    ]
                }

        class _FakeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, *args, **kwargs):
                return _FakeResp()

        with patch.object(gemini_utils, "DISCOVERED_MODELS", []), \
             patch.object(gemini_utils, "DISCOVERED_MODEL_METADATA", {}), \
             patch.object(gemini_utils, "_DISCOVERY_USED_FALLBACK", False), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["k1"]), \
             patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeClient()):
            discovered = asyncio.run(discover_optimal_models())
        self.assertNotIn("gemini-4-argon", discovered)
        self.assertNotIn("gemini-2.5-flash", discovered)
        self.assertIn("gemini-3.5-flash-lite", discovered)
        self.assertIn("gemini-helium", discovered)

    def test_run_gemini_batch_job_submits_polls_and_tracks_discount(self):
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

            async def post(self, url, **kwargs):
                return _FakeResp(200, {"name": "batches/123", "done": False})

            async def get(self, url, **kwargs):
                return _FakeResp(
                    200,
                    {
                        "name": "batches/123",
                        "done": True,
                        "metadata": {"state": "JOB_STATE_SUCCEEDED"},
                        "response": {
                            "inlinedResponses": {
                                "inlinedResponses": [
                                    {"response": {"candidates": [{"content": {"parts": [{"text": '{"a": 1}'}]}}], "usageMetadata": {"promptTokenCount": 1_000_000, "candidatesTokenCount": 0}}},
                                ]
                            }
                        },
                    },
                )

        with patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
             patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeClient()):
            res = asyncio.run(gemini_utils.run_gemini_batch_job(["prompt 1"], model="gemini-2.5-flash", poll_interval=0.0))

        self.assertEqual(res, [{"a": 1}])
        self.assertEqual(gemini_utils.SESSION_TRACKER.batch_calls, 1)
        # 1M input on gemini-2.5-flash = 0.30 EUR, 50% batch discount -> 0.15 EUR
        self.assertAlmostEqual(gemini_utils.SESSION_TRACKER.token_cost_eur(), 0.15, places=4)

    def test_prefer_lite_routing_and_no_frontier_escalation(self):
        pool, meta = _build_catalog([
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
            {"name": "models/gemini-3.8-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        lite_models = select_models_for_task(pool, meta, prefer_flash=True, prefer_lite=True)
        self.assertEqual(lite_models[0], "gemini-3.8-flash-lite")
        self.assertEqual(lite_models[1], "gemini-4-hydrogen")
        self.assertNotIn("gemini-4-carbon", lite_models)

        # Fallback to fast if no lite model exists
        pool_no_lite, meta_no_lite = _build_catalog([
            {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 32768},
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ])
        lite_fallback = select_models_for_task(pool_no_lite, meta_no_lite, prefer_flash=True, prefer_lite=True)
        self.assertEqual(lite_fallback, ["gemini-4-hydrogen"])

    def test_budget_guard_blocks_calls_after_cost_or_call_cap(self):
        attempts = []

        def _post(url, **kwargs):
            attempts.append(url)
            return (200, {"candidates": [{"content": {"parts": [{"text": '{"ok": true}'}]}}]})

        with patch.dict(os.environ, {"GEMINI_MAX_COST_EUR": "0.01", "GEMINI_MAX_CALLS": "500"}):
            gemini_utils.SESSION_TRACKER.tier_tokens["fast"] = [100_000, 0]  # 0.028 EUR > 0.01 EUR
            with self.assertRaises(gemini_utils.GeminiBudgetExceeded):
                self._run_call(_post, max_retries=0, prefer_flash=True)
        self.assertEqual(len(attempts), 0)

        gemini_utils.SESSION_TRACKER.reset()
        with patch.dict(os.environ, {"GEMINI_MAX_COST_EUR": "10.00", "GEMINI_MAX_CALLS": "2"}):
            gemini_utils.SESSION_TRACKER.total_successful_calls = 2
            with self.assertRaises(gemini_utils.GeminiBudgetExceeded):
                self._run_call(_post, max_retries=0, prefer_flash=True)
        self.assertEqual(len(attempts), 0)

    def test_grounded_cap_downgrades_to_non_grounded_and_thinking_budget_400_fallback(self):
        captured_payloads = []
        ok_payload = {"candidates": [{"content": {"parts": [{"text": '[{"ok": true}]'}]}}]}

        def _post(url, **kwargs):
            payload = kwargs.get("json", {})
            captured_payloads.append(json.loads(json.dumps(payload)))
            if "generationConfig" in payload:
                return (400, {"error": {"message": "thinkingConfig is not supported on this model"}})
            return (200, ok_payload)

        catalog = [
            {"name": "models/gemini-4-hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
        ]
        gemini_utils.SESSION_TRACKER.grounded_calls = 5
        with patch.dict(os.environ, {"GEMINI_MAX_GROUNDED_CALLS": "5", "GEMINI_FAST_THINKING_BUDGET": "0"}):
            result, _ = self._run_call(_post, max_retries=0, prefer_flash=True, catalog_entries=catalog)

        self.assertEqual(result, [{"ok": True}])
        self.assertEqual(len(captured_payloads), 2)
        # Grounding downgraded to empty tools list because cap (5) was already reached
        self.assertEqual(captured_payloads[0]["tools"], [])
        self.assertEqual(captured_payloads[0]["generationConfig"]["thinkingConfig"], {"thinkingLevel": "LOW"})
        # Second attempt retried without generationConfig and cached model
        self.assertNotIn("generationConfig", captured_payloads[1])
        self.assertIn("gemini-4-hydrogen", gemini_utils.NO_THINKING_CONFIG_MODELS)

    def test_thinking_level_minimal_low_fallback_grounded_free_downgrade_and_null_candidate(self):
        self.assertEqual(gemini_utils._build_thinking_config("gemini-2.5-flash-lite", 0), {"thinkingBudget": 0})
        self.assertEqual(gemini_utils._build_thinking_config("gemini-3.5-flash-lite", 0), {"thinkingLevel": "MINIMAL"})
        self.assertEqual(gemini_utils._build_thinking_config("gemini-helium", 0), {"thinkingLevel": "MINIMAL"})
        self.assertEqual(gemini_utils._build_thinking_config("gemini-4-hydrogen", 0), {"thinkingLevel": "LOW"})
        self.assertEqual(gemini_utils._extract_candidate_text({"candidates": [{"content": None, "finishReason": "SAFETY"}]}), "")

        # 1. MINIMAL -> LOW downgrade without stripping thinkingConfig
        seen_tcfgs = []

        def _post_minimal_400(url, **kwargs):
            payload = kwargs.get("json", {})
            tcfg = (payload.get("generationConfig") or {}).get("thinkingConfig")
            seen_tcfgs.append(tcfg)
            if tcfg == {"thinkingLevel": "MINIMAL"}:
                return (400, {"error": {"message": "thinkingLevel MINIMAL is not supported for this model"}})
            return (200, {"candidates": [{"content": {"parts": [{"text": '[{"ok": true}]'}]}}]})

        res, _ = self._run_call(
            _post_minimal_400,
            max_retries=0,
            prefer_flash=True,
            catalog_entries=[{"name": "models/gemini-5.0-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536}],
        )
        self.assertEqual(res, [{"ok": True}])
        self.assertEqual(seen_tcfgs, [{"thinkingLevel": "MINIMAL"}, {"thinkingLevel": "LOW"}])
        self.assertIn("gemini-5.0-flash-lite", gemini_utils._MINIMAL_UNSUPPORTED_MODELS)
        self.assertNotIn("gemini-5.0-flash-lite", gemini_utils.NO_THINKING_CONFIG_MODELS)

        # 2. Grounding cap downgrade happens BEFORE Free-Tier check so downgraded calls run at €0.00
        gemini_utils.SESSION_TRACKER.reset()
        gemini_utils.SESSION_TRACKER.grounded_calls = 5

        class _FakeResp:
            def __init__(self, code, payload):
                self.status_code = code
                self._payload = payload
                self.text = json.dumps(payload)

            def json(self):
                return self._payload

        class _FakeFreeClient:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def get(self, url, **kwargs):
                return _FakeResp(200, {"models": [{"name": "models/gemini-3.5-flash-lite", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576}]})

            async def post(self, url, **kwargs):
                hdrs = kwargs.get("headers") or {}
                if hdrs.get("x-goog-api-key") == "free_k":
                    return _FakeResp(200, {"candidates": [{"content": {"parts": [{"text": '{"ok": "free_after_downgrade"}'}]}}], "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 10}})
                raise AssertionError(f"Paid key should not be hit after grounding downgrade: {url}")

        with patch.dict(os.environ, {"GEMINI_FREE_FIRST": "true", "GEMINI_FREE_PR_KEY": "free_k", "GEMINI_MAX_GROUNDED_CALLS": "5"}, clear=False), \
             patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k"]), \
             patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
             patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeFreeClient()):
            res_free = asyncio.run(call_gemini_with_retry.__wrapped__("hello", response_format="json", prefer_flash=True, use_grounding=True, role="Curator"))
        self.assertEqual(res_free, {"ok": "free_after_downgrade"})
        self.assertEqual(gemini_utils.SESSION_TRACKER.estimated_cost_eur(), 0.0)

        # 3. GEMINI_COST_OPTIMAL=true blocks Frontier escalation on grounded prefer_flash=True calls
        gemini_utils.SESSION_TRACKER.reset()
        gemini_utils.THROTTLED_MODELS.clear()
        attempted_urls = []

        def _post_all_503(url, **kwargs):
            attempted_urls.append(url)
            if "gemini-4-carbon" in url:
                raise AssertionError("GEMINI_COST_OPTIMAL must not escalate grounded prefer_flash calls to gemini-4-carbon")
            return (503, {})

        with patch.dict(os.environ, {"GEMINI_COST_OPTIMAL": "true", "GEMINI_FREE_FIRST": "false"}, clear=False):
            with self.assertRaises(gemini_utils.GeminiQuotaExhausted):
                self._run_call(
                    _post_all_503,
                    max_retries=0,
                    prefer_flash=True,
                    catalog_entries=[
                        {"name": "models/gemini-3.5-flash-lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                        {"name": "models/gemini-helium", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                        {"name": "models/gemini-4-carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
                    ],
                )
        self.assertTrue(len(attempted_urls) >= 2)
        self.assertFalse(any("gemini-4-carbon" in u for u in attempted_urls))

    def test_spend_cap_429_fails_fast_with_exit_42_without_sleep(self):
        calls = []
        sleeps = []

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

            async def post(self, url, **kwargs):
                calls.append(url)
                return _FakeResp(
                    429,
                    {"error": {"code": 429, "message": "Your project has exceeded its monthly spending cap. Please go to AI Studio."}},
                )

        async def _fake_sleep(secs):
            sleeps.append(secs)

        async def _fake_discover():
            return ["gemini-2.5-flash", "gemini-2.5-flash-lite"]

        self.assertTrue(gemini_utils._is_spend_cap_429("Your project has exceeded its monthly spending cap."))
        self.assertTrue(gemini_utils._is_spend_cap_429("Project spend cap reached"))
        self.assertFalse(gemini_utils._is_spend_cap_429("Quota exceeded for requests per minute"))

        gemini_utils.EXHAUSTED_SPEND_CAP_KEYS.clear()
        gemini_utils.THROTTLED_MODELS.clear()
        try:
            with patch.dict(os.environ, {"GEMINI_FREE_FIRST": "false", "MOCK_AI": "false"}), \
                 patch.object(gemini_utils, "GEMINI_API_KEYS", ["paid_k1"]), \
                 patch.object(gemini_utils, "GEMINI_API_KEYS_DATA", [{"key": "paid_k1", "type": "PAY-AS-YOU-GO", "label": "Paid"}]), \
                 patch.object(gemini_utils, "discover_optimal_models", side_effect=_fake_discover), \
                 patch("src.gemini_utils.httpx.AsyncClient", return_value=_FakeClient()), \
                 patch("src.gemini_utils.asyncio.sleep", side_effect=_fake_sleep):
                with self.assertRaises(SystemExit) as cm:
                    asyncio.run(call_gemini_with_retry("hello", response_format="json", prefer_flash=True, role="Curator"))
            self.assertEqual(cm.exception.code, 42)
            self.assertEqual(len(calls), 1)
            self.assertEqual(len(sleeps), 0)
        finally:
            gemini_utils.EXHAUSTED_SPEND_CAP_KEYS.clear()
            gemini_utils.THROTTLED_MODELS.clear()


if __name__ == "__main__":
    unittest.main()
