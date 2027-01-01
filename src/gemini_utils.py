import httpx
import asyncio
import random
import json
import re
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from src.config import GEMINI_API_KEYS, GEMINI_API_VERSION, GEMINI_API_KEYS_DATA
from src.logger import log_event

# Global state for rate limiting and discovery
CURRENT_KEY_INDEX = 0
DISCOVERED_MODELS: List[str] = []
DISCOVERED_MODEL_METADATA: Dict[str, Dict[str, Any]] = {}
_DISCOVERY_USED_FALLBACK = False
DISCOVERED_FREE_MODELS: List[str] = []
_FREE_DISCOVERY_KEY_ID: Optional[str] = None
_FREE_KEY_UNAVAILABLE_MODELS: set = set()
GLOBAL_COOLDOWN_UNTIL = 0
THROTTLED_MODELS = {} # {model_name: timestamp}
NO_THINKING_CONFIG_MODELS: set = set()
_MINIMAL_UNSUPPORTED_MODELS: set = set()
_FREE_TIER_COOLDOWN: Dict[str, float] = {}
EXHAUSTED_SPEND_CAP_KEYS: set = set()
GLOBAL_AI_SEMAPHORE = asyncio.Semaphore(15) # Increased to 15 for high-tier processing

def _is_spend_cap_429(text: str) -> bool:
    """Return True when a 429 error body indicates a hard monthly project spend cap."""
    lower = (text or "").lower()
    return "monthly spending cap" in lower or "spend cap" in lower

# Conservative Jan 2027 EUR per 1M token rates (1 USD ~ 0.95 EUR safety margin)
TIER_RATES_EUR = {"lite": (0.30, 2.40), "fast": (1.45, 7.15), "frontier": (3.80, 19.00)}
DEFAULT_GROUNDING_EUR_PER_1K = 14.0

PRO_FRONTIER_TOKENS = ("pro", "argon", "carbon", "neon", "ultra")
FAST_TOKENS = ("flash", "helium", "hydrogen", "turbo", "workhorse", "fast")
LITE_TOKENS = ("lite", "nano", "micro", "tiny")

_FRONTIER_SUBRANK = {"ultra": 4, "carbon": 3, "argon": 2, "neon": 2, "pro": 1}
_FAST_SUBRANK = {"helium": 2, "hydrogen": 1}
_GEN4_ELEMENT_TOKENS = ("carbon", "neon", "argon", "helium", "hydrogen")
_DEPRECATED_REPLACEMENTS = {
    "gemini-4-argon": "gemini-4-carbon",
    "gemini-3.7-flash": "gemini-3.8-flash",
    "gemini-3.5-flash": "gemini-3.6-flash",
    "gemini-2.5-pro": "gemini-3.8-flash",
    "gemini-2.5-flash": "gemini-3.5-flash-lite",
    "gemini-2.0-flash": "gemini-3.5-flash-lite",
    "gemini-2.0-flash-001": "gemini-3.5-flash-lite",
    "gemini-2.0-flash-lite": "gemini-3.5-flash-lite",
    "gemini-2.0-flash-lite-001": "gemini-3.5-flash-lite",
}
_DEPRECATED_MODELS = set(_DEPRECATED_REPLACEMENTS.keys()) | {
    "gemini-3-pro-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-flash-lite-preview-09-2025",
    "gemini-2.5-flash-preview-05-20",
    "gemini-2.5-flash-preview-09-2025",
}
_DEFAULT_FREE_FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.1-flash-lite",
    "gemini-helium",
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-flash-latest",
]
_EXCLUDED_MODEL_SUBSTRINGS = (
    "tts", "image", "transcribe", "robotics", "computer-use",
    "banana", "customtools", "embedding", "aqa", "imagen",
    "veo", "learnlm", "lyria", "deep-research", "native-audio",
)
_DEFAULT_FALLBACK_METADATA = [
    {"name": "gemini-4-carbon", "displayName": "Gemini 4 Carbon", "description": "Gemini 4 Carbon", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-4-neon", "displayName": "Gemini 4 Neon", "description": "Gemini 4 Neon", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-helium", "displayName": "Gemini Helium", "description": "Gemini Helium", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-4-hydrogen", "displayName": "Gemini 4 Hydrogen", "description": "Gemini 4 Hydrogen", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-3.8-flash", "displayName": "Gemini 3.8 Flash", "description": "Gemini 3.8 Flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-3.5-flash-lite", "displayName": "Gemini 3.5 Flash-Lite", "description": "Gemini 3.5 Flash-Lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-3.1-pro-preview", "displayName": "Gemini 3.1 Pro Preview", "description": "Gemini 3.1 Pro Preview", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-flash-lite-latest", "displayName": "Gemini Flash-Lite Latest", "description": "Latest release of Gemini Flash-Lite", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-flash-latest", "displayName": "Gemini Flash Latest", "description": "Latest release of Gemini Flash", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "gemini-pro-latest", "displayName": "Gemini Pro Latest", "description": "Latest release of Gemini Pro", "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
]


def _tokenize_model_text(text: str) -> set:
    return set(t for t in re.split(r"[^a-z0-9]+", (text or "").lower()) if t)


def classify_model_metadata(raw_model: Dict[str, Any]) -> Dict[str, Any]:
    """Parse Gemini API model JSON into normalized version, stability, and tier metadata."""
    name = (raw_model.get("name") or "").replace("models/", "")
    name_lower = name.lower()
    display_name = raw_model.get("displayName") or ""
    description = raw_model.get("description") or ""
    name_tokens = _tokenize_model_text(name_lower)
    desc_tokens = _tokenize_model_text(f"{display_name} {description}")

    # Parse version from model ID (API `version` field is unreliable across Gen-4 models).
    major, minor = 0, 0
    is_omni = "omni" in name_tokens
    ver_match = re.search(r"gemini-(\d+)(?:\.(\d+))?", name_lower)
    if ver_match:
        major = int(ver_match.group(1))
        minor = int(ver_match.group(2)) if ver_match.group(2) is not None else 0
    elif (name_tokens & set(_GEN4_ELEMENT_TOKENS)) and ("latest" not in name_tokens):
        major, minor = 4, 0

    is_evergreen = (major == 0 and not is_omni)

    if name_tokens & {"exp", "experimental"}:
        stability = 0
    elif name_tokens & {"preview", "beta", "alpha"}:
        stability = 1
    elif "latest" in name_tokens:
        stability = 2
    else:
        stability = 3

    # Tier inference: check speed/lightweight qualifiers before frontier tokens so e.g. "ultra-fast" stays fast.
    frontier_subrank = 0
    fast_subrank = max((_FAST_SUBRANK.get(t, 0) for t in name_tokens), default=0)
    if name_tokens & set(LITE_TOKENS):
        tier = "lite"
    elif name_tokens & set(FAST_TOKENS):
        tier = "fast"
    elif name_tokens & set(PRO_FRONTIER_TOKENS):
        tier = "frontier"
        frontier_subrank = max((_FRONTIER_SUBRANK.get(t, 1) for t in name_tokens if t in _FRONTIER_SUBRANK), default=1)
    elif (desc_tokens & {"flagship", "frontier"}) or ("complex reasoning" in description.lower()) or ("most capable" in description.lower()):
        tier = "frontier"
        frontier_subrank = 1
    elif (desc_tokens & {"smallest", "lightweight", "minimal"}) or ("cost-efficient" in description.lower()):
        tier = "lite"
    elif desc_tokens & {"fast", "workhorse", "everyday", "rapid", "efficient", "balanced"}:
        tier = "fast"
    else:
        tier = "unknown"

    return {
        "name": name,
        "major": major,
        "minor": minor,
        "is_omni": is_omni,
        "is_evergreen": is_evergreen,
        "stability": stability,
        "tier": tier,
        "frontier_subrank": frontier_subrank,
        "fast_subrank": fast_subrank,
        "input_limit": int(raw_model.get("inputTokenLimit") or 0),
        "output_limit": int(raw_model.get("outputTokenLimit") or 0),
        "description": description,
    }


def is_pro_frontier_model(model_name: str) -> bool:
    """Return True if a model belongs to the Pro/Frontier reasoning tier."""
    meta = DISCOVERED_MODEL_METADATA.get(model_name)
    if meta:
        return meta["tier"] == "frontier"
    return bool(_tokenize_model_text(model_name) & set(PRO_FRONTIER_TOKENS))


def is_flash_model(model_name: str) -> bool:
    """Return True if a model belongs to the Fast/Flash/Lite efficiency tier."""
    meta = DISCOVERED_MODEL_METADATA.get(model_name)
    if meta:
        return meta["tier"] in ("fast", "lite")
    tokens = _tokenize_model_text(model_name)
    return bool(tokens & (set(FAST_TOKENS) | set(LITE_TOKENS)))

def get_model_rates_eur(model: str) -> Tuple[float, float]:
    """Return conservative (input_eur_per_1m, output_eur_per_1m) rates for a Gemini or free-tier model."""
    name_lower = (model or "").lower()
    if name_lower.startswith(("github-models/", "free:")):
        return (0.0, 0.0)
    tokens = _tokenize_model_text(name_lower)
    if tokens & set(LITE_TOKENS):
        if "gemini-2." in name_lower:
            return (0.12, 0.45)
        if "gemini-3.1-" in name_lower:
            return (0.25, 1.45)
        return (0.30, 2.40)
    if tokens & {"carbon", "argon", "ultra"}:
        return (3.80, 19.00)
    if "neon" in tokens:
        return (2.85, 14.25)
    if "pro" in tokens:
        ver_match = re.search(r"gemini-(\d+)", name_lower)
        major = int(ver_match.group(1)) if ver_match else 0
        return (3.80, 19.00) if major >= 4 else (2.00, 12.00)
    if tokens & {"helium", "hydrogen"}:
        return (1.45, 7.15)
    if "flash" in tokens:
        if "gemini-2." in name_lower:
            return (0.30, 2.40)
        if "gemini-3-flash" in name_lower:
            return (0.50, 2.90)
        return (1.45, 7.15)
    meta_tier = DISCOVERED_MODEL_METADATA.get(model, {}).get("tier")
    if meta_tier == "lite":
        return (0.30, 2.40)
    if meta_tier == "fast":
        return (1.45, 7.15)
    # Fail-closed: unknown future models default to conservative frontier rates
    return TIER_RATES_EUR["frontier"]


class GeminiBudgetExceeded(Exception):
    pass

class GeminiSessionTracker:
    def __init__(self):
        self.reset()

    def reset(self):
        self.model_usage = {} # {model_name: count}
        self.model_tokens: Dict[str, List[int]] = {} # {model_name: [input_tokens, output_incl_thinking]}
        self.model_cached_tokens: Dict[str, int] = {}
        self.model_batch_discount_eur: float = 0.0
        self.key_stats = {i: {"calls": 0, "429s": 0, "404s": 0, "type": GEMINI_API_KEYS_DATA[i]["type"], "label": GEMINI_API_KEYS_DATA[i]["label"]} for i in range(len(GEMINI_API_KEYS))}
        self.discovery_log = []
        self.start_time = datetime.now()
        self.total_throttles = 0
        self.total_tokens_prompt = 0
        self.total_tokens_tool_prompt = 0
        self.total_tokens_cached = 0
        self.total_tokens_completion = 0
        self.total_tokens_thoughts = 0
        self.tier_tokens = {"frontier": [0, 0], "fast": [0, 0], "lite": [0, 0]}
        self.tier_thought_tokens = {"frontier": 0, "fast": 0, "lite": 0}
        self.grounded_calls = 0
        self.grounded_queries = 0
        self.free_tier_calls = 0
        self.batch_calls = 0
        self.total_successful_calls = 0
        self.budget_tripped_reason: Optional[str] = None
        self.cache_hits = 0
        self.est_tokens_saved = 0

    def track_cache_hit(self, est_tokens: int = 1500):
        self.cache_hits += 1
        self.est_tokens_saved += est_tokens

    def _resolve_model_tier(self, model: str) -> str:
        meta_tier = DISCOVERED_MODEL_METADATA.get(model, {}).get("tier")
        if meta_tier in ("frontier", "fast", "lite"):
            return meta_tier
        if is_pro_frontier_model(model):
            return "frontier"
        if _tokenize_model_text(model) & set(LITE_TOKENS):
            return "lite"
        return "fast"

    def track_call(
        self,
        key_idx: int,
        model: str,
        status: int,
        usage: Dict = None,
        role: str = "General",
        use_grounding: bool = False,
        grounding_queries: int = 0,
        is_free_tier: bool = False,
        is_batch: bool = False,
    ):
        if status == 200:
            self.model_usage[model] = self.model_usage.get(model, 0) + 1
            self.total_successful_calls += 1
            if is_free_tier:
                self.free_tier_calls += 1
            if is_batch:
                self.batch_calls += 1
            # Track by Role for Agentic Observability
            if key_idx not in self.key_stats:
                key_meta = GEMINI_API_KEYS_DATA[key_idx] if key_idx < len(GEMINI_API_KEYS_DATA) else {"type": "UNKNOWN", "label": f"Key {key_idx+1}"}
                self.key_stats[key_idx] = {"calls": 0, "429s": 0, "404s": 0, "type": key_meta["type"], "label": key_meta["label"]}
            self.key_stats[key_idx].setdefault("roles", {})
            self.key_stats[key_idx]["roles"][role] = self.key_stats[key_idx]["roles"].get(role, 0) + 1
            if use_grounding:
                self.grounded_calls += 1
                self.grounded_queries += max(int(grounding_queries or 0), 1)

            if usage:
                prompt_tokens = int(usage.get("promptTokenCount", 0) or 0)
                tool_prompt_tokens = int(usage.get("toolUsePromptTokenCount", 0) or 0)
                completion_tokens = int(usage.get("candidatesTokenCount", 0) or 0)
                thought_tokens = int(usage.get("thoughtsTokenCount", 0) or 0)
                total_tokens = int(usage.get("totalTokenCount", 0) or 0)
                accounted = prompt_tokens + tool_prompt_tokens + completion_tokens + thought_tokens
                unaccounted_out = max(0, total_tokens - accounted)
                billable_input = prompt_tokens + tool_prompt_tokens
                cached_tokens = min(int(usage.get("cachedContentTokenCount", 0) or 0), billable_input)
                billable_thoughts = thought_tokens + unaccounted_out
                billable_output = completion_tokens + billable_thoughts

                self.total_tokens_prompt += billable_input
                self.total_tokens_tool_prompt += tool_prompt_tokens
                self.total_tokens_cached += cached_tokens
                self.total_tokens_completion += completion_tokens
                self.total_tokens_thoughts += billable_thoughts
                tier = self._resolve_model_tier(model)
                self.tier_tokens[tier][0] += billable_input
                # Google bills thinking tokens at output token rates.
                self.tier_tokens[tier][1] += billable_output
                self.tier_thought_tokens[tier] += billable_thoughts
                mt = self.model_tokens.setdefault(model, [0, 0])
                mt[0] += billable_input
                mt[1] += billable_output
                if cached_tokens > 0:
                    self.model_cached_tokens[model] = self.model_cached_tokens.get(model, 0) + cached_tokens
                if is_batch:
                    p_rate, c_rate = get_model_rates_eur(model)
                    non_cached = max(0, billable_input - cached_tokens)
                    call_cost = (
                        ((non_cached * p_rate) + (cached_tokens * p_rate * 0.10) + (billable_output * c_rate))
                        / 1_000_000
                    )
                    self.model_batch_discount_eur += call_cost * 0.50
        
        if key_idx not in self.key_stats:
            key_meta = GEMINI_API_KEYS_DATA[key_idx] if key_idx < len(GEMINI_API_KEYS_DATA) else {"type": "UNKNOWN", "label": f"Key {key_idx+1}"}
            self.key_stats[key_idx] = {"calls": 0, "429s": 0, "404s": 0, "type": key_meta["type"], "label": key_meta["label"]}
        self.key_stats[key_idx]["calls"] += 1
        if status == 429: 
            self.key_stats[key_idx]["429s"] += 1
            self.total_throttles += 1
        if status == 404: self.key_stats[key_idx]["404s"] += 1

    def token_cost_eur(self) -> float:
        if self.model_tokens:
            total = 0.0
            for m, (inp, out) in self.model_tokens.items():
                p_rate, c_rate = get_model_rates_eur(m)
                cached = min(self.model_cached_tokens.get(m, 0), inp)
                non_cached = max(0, inp - cached)
                total += (
                    (non_cached * p_rate / 1_000_000)
                    + (cached * p_rate * 0.10 / 1_000_000)
                    + (out * c_rate / 1_000_000)
                )
            return max(0.0, total - self.model_batch_discount_eur)
        return sum(
            (self.tier_tokens[t][0] * p_rate / 1_000_000) + (self.tier_tokens[t][1] * c_rate / 1_000_000)
            for t, (p_rate, c_rate) in TIER_RATES_EUR.items()
        )

    def grounding_cost_eur(self) -> float:
        rate = float(os.getenv("GEMINI_GROUNDING_EUR_PER_1K", str(DEFAULT_GROUNDING_EUR_PER_1K)))
        return self.grounded_queries * rate / 1000.0

    def estimated_cost_eur(self) -> float:
        return self.token_cost_eur() + self.grounding_cost_eur()

    def get_max_cost_eur(self) -> float:
        raw = os.getenv("GEMINI_MAX_COST_EUR") or os.getenv("CURATION_MAX_COST_EUR") or "2.00"
        return float(raw)

    def get_max_calls(self) -> int:
        return int(os.getenv("GEMINI_MAX_CALLS", "500"))

    def get_max_grounded_calls(self) -> int:
        return int(os.getenv("GEMINI_MAX_GROUNDED_CALLS", "60"))

    def is_budget_exceeded(self) -> bool:
        est_cost = self.estimated_cost_eur()
        max_cost = self.get_max_cost_eur()
        if est_cost >= max_cost:
            if not self.budget_tripped_reason:
                self.budget_tripped_reason = f"Estimated cost €{est_cost:.2f} reached cap €{max_cost:.2f}"
            return True
        max_calls = self.get_max_calls()
        if self.total_successful_calls >= max_calls:
            if not self.budget_tripped_reason:
                self.budget_tripped_reason = f"Successful AI calls {self.total_successful_calls} reached cap {max_calls}"
            return True
        return False

    def assert_within_budget(self) -> None:
        if self.is_budget_exceeded():
            log_event(f"  [🚨] BUDGET GUARD TRIPPED: {self.budget_tripped_reason}")
            raise GeminiBudgetExceeded(self.budget_tripped_reason)

    def get_intelligence_report(self) -> str:
        report = "\n### 🧠 AI Intelligence & Observability Report\n\n"
        report += "#### 🤖 Agentic Roles & Model Selection (Dynamic)\n"
        report += f"Execution utilized a multi-agent Analyst-Auditor workflow for maximum robustness.\n\n"
        
        report += "| Agent Role | Model Used | Successes |\n| :--- | :--- | :---: |\n"
        role_stats = {}
        for idx, stats in self.key_stats.items():
            for role, count in stats.get("roles", {}).items():
                role_stats[role] = role_stats.get(role, 0) + count
        
        for role, count in role_stats.items():
            report += f"| **{role}** | Dynamic Selection | **{count}** |\n"
        
        report += "\n#### 🤖 Model Performance Matrix\n"
        report += "| Model Used | Successful Calls | Est. Cost (EUR) | Hierarchy Logic |\n| :--- | :---: | :---: | :--- |\n"
        usage_items = sorted(self.model_usage.items(), key=lambda x: x[1], reverse=True)
        for model, count in usage_items:
            logic = "Elite Auditor (High Reasoning)" if is_pro_frontier_model(model) else "Fast Analyst (High Speed)"
            inp, out = self.model_tokens.get(model, (0, 0))
            p_rate, c_rate = get_model_rates_eur(model)
            cached = min(self.model_cached_tokens.get(model, 0), inp)
            non_cached = max(0, inp - cached)
            m_cost = (non_cached * p_rate / 1_000_000) + (cached * p_rate * 0.10 / 1_000_000) + (out * c_rate / 1_000_000)
            report += f"| `{model}` | **{count}** | €{m_cost:.2f} | {logic} |\n"
        if not self.model_usage: report += "| No AI calls | 0 | €0.00 | N/A |\n"
        
        report += "\n#### 🔑 API Infrastructure & Quota Management\n"
        report += "| Key Index | Type | Provider Label | Usage | Errors (429/404) |\n| :--- | :--- | :--- | :---: | :---: |\n"
        for idx, stats in self.key_stats.items():
            usage_bar = "█" * min(stats["calls"] // 5, 10) or "░"
            report += f"| Key {idx+1} | `{stats['type']}` | {stats['label']} | {usage_bar} ({stats['calls']}) | {stats['429s']} / {stats['404s']} |\n"
        
        report += f"\n#### 📊 Consumption and Efficiency Metrics (2026 Units)\n"
        report += f"- **Total Prompt Tokens**: {self.total_tokens_prompt:,}\n"
        report += f"- **Total Completion Tokens**: {self.total_tokens_completion:,}\n"
        report += f"- **Thinking Tokens (billed as Output)**: {self.total_tokens_thoughts:,}\n"
        report += f"- **Cached Input Tokens (90% off)**: {self.total_tokens_cached:,}\n"
        report += f"- **Free-Tier Calls (€0.00)**: {self.free_tier_calls}\n"
        report += f"- **Batch API Calls (-50% discount)**: {self.batch_calls}\n"
        report += f"- **Grounded Search Calls**: {self.grounded_calls}\n"
        report += f"- **Grounded Search Queries**: {self.grounded_queries}\n"
        f_p, f_c = self.tier_tokens["frontier"]
        fa_p, fa_c = self.tier_tokens["fast"]
        l_p, l_c = self.tier_tokens["lite"]
        report += f"- **Tier Token Breakdown**: Frontier ({f_p:,} P / {f_c:,} C) | Fast ({fa_p:,} P / {fa_c:,} C) | Lite ({l_p:,} P / {l_c:,} C)\n"
        
        tok_cost = self.token_cost_eur()
        grd_cost = self.grounding_cost_eur()
        est_cost_eur = tok_cost + grd_cost
        max_cost = self.get_max_cost_eur()
        report += f"- **💰 Estimated Cost (EUR)**: **€{est_cost_eur:.2f}** (Tokens: €{tok_cost:.2f} + Grounding worst-case: €{grd_cost:.2f} | Hard Cap: €{max_cost:.2f})\n"
        if self.budget_tripped_reason:
            report += f"- **🛑 Budget Guard Status**: Triggered ({self.budget_tripped_reason})\n"
        
        # Cache-First Metrics
        hit_ratio = (self.cache_hits / (self.cache_hits + sum(self.model_usage.values())) * 100) if (self.cache_hits + sum(self.model_usage.values())) > 0 else 0
        report += f"- **Database-First Cache Hits**: **{self.cache_hits}** ({hit_ratio:.1f}% hit ratio)\n"
        report += f"- **Estimated Tokens Saved**: ~{self.est_tokens_saved:,} (Zero-API cost)\n"
        report += f"- **Execution Efficiency**: {((self.total_tokens_completion / self.total_tokens_prompt * 100) if self.total_tokens_prompt > 0 else 0):.1f}% (Completion/Prompt)\n"

        status_msg = f"{len(DISCOVERED_MODELS)} models verified."
        if self.total_throttles > 0:
            status_msg += f" **Adaptive Tiering active ({self.total_throttles} throttles managed).**"
        
        report += f"\n*Status: {status_msg} System auto-adopted newest versions found.*"
        return report

SESSION_TRACKER = GeminiSessionTracker()

def _frontier_sort_key(meta: Dict[str, Any]) -> tuple:
    """Lexicographic ranking for reasoning/grounding tasks (Pro/Frontier + newer unknown generations)."""
    return (
        1 if not meta["is_omni"] else 0,
        1 if not meta["is_evergreen"] else 0,
        meta["major"],
        1 if meta["tier"] == "frontier" else 0,
        meta["minor"],
        meta["frontier_subrank"],
        meta["stability"],
        meta["input_limit"],
        meta["output_limit"],
    )


def _fast_sort_key(meta: Dict[str, Any]) -> tuple:
    """Lexicographic ranking for high-throughput tasks (Fast/Helium/Hydrogen + newer unknown generations)."""
    tier_rank = {"fast": 2, "unknown": 1, "lite": 0}.get(meta["tier"], -1)
    return (
        1 if not meta["is_omni"] else 0,
        1 if not meta["is_evergreen"] else 0,
        meta["major"],
        tier_rank,
        meta["minor"],
        meta.get("fast_subrank", 0),
        meta["stability"],
        meta["output_limit"],
        meta["input_limit"],
    )


def _lite_sort_key(meta: Dict[str, Any]) -> tuple:
    """Lexicographic ranking for lightweight classification/heading tasks (Lite > Fast > unknown)."""
    tier_rank = {"lite": 3, "fast": 2, "unknown": 1}.get(meta["tier"], -1)
    return (
        1 if not meta["is_omni"] else 0,
        1 if not meta["is_evergreen"] else 0,
        tier_rank,
        meta["major"],
        meta["minor"],
        meta.get("fast_subrank", 0),
        meta["stability"],
        meta["output_limit"],
        meta["input_limit"],
    )


def _cost_band(meta: Dict[str, Any]) -> int:
    """Classify a model into a conservative blended EUR cost band (lower = cheaper)."""
    inp, out = get_model_rates_eur(meta["name"])
    blended = inp + 0.35 * out
    if meta["tier"] == "lite" and blended < 0.50:
        return 0
    if meta["tier"] == "lite" or blended <= 1.60:
        return 1
    if meta["tier"] == "fast" and blended <= 4.50:
        return 2
    return 3


def select_models_for_task(
    models_pool: List[str],
    metadata_map: Optional[Dict[str, Dict[str, Any]]] = None,
    prefer_flash: bool = False,
    use_grounding: bool = False,
    prefer_lite: bool = False,
    cost_optimal: Optional[bool] = None,
) -> List[str]:
    """Select and order candidate models using version-first tuple ranking and optional FinOps cost-optimal ordering."""
    meta_by_name = metadata_map or {}
    candidates = [meta_by_name.get(m) or classify_model_metadata({"name": m}) for m in models_pool]
    use_cost_optimal = (
        cost_optimal
        if cost_optimal is not None
        else (os.getenv("GEMINI_COST_OPTIMAL", "false").strip().lower() == "true")
    )

    if prefer_lite:
        override = os.getenv("GEMINI_LITE_MODEL", "").strip()
        selected = [c for c in candidates if c["tier"] in ("lite", "fast", "unknown")]
        if not selected:
            selected = candidates
        if use_cost_optimal:
            ordered = [
                c["name"]
                for c in sorted(
                    selected,
                    key=lambda c: (
                        1 if not c["is_omni"] else 0,
                        -_cost_band(c),
                        1 if c["stability"] >= 2 else 0,
                        1 if not c["is_evergreen"] else 0,
                        c["major"],
                        c["minor"],
                        c.get("fast_subrank", 0),
                        c["stability"],
                        c["output_limit"],
                    ),
                    reverse=True,
                )
            ]
        else:
            ordered = [c["name"] for c in sorted(selected, key=_lite_sort_key, reverse=True)]
        default_fallbacks = [
            "gemini-3.5-flash-lite",
            "gemini-flash-lite-latest",
            "gemini-2.5-flash-lite",
            "gemini-helium",
            "gemini-4-hydrogen",
            "gemini-flash-latest",
        ]
    elif not prefer_flash:
        override = os.getenv("GEMINI_PRO_MODEL", "").strip()
        frontier_known = [c for c in candidates if c["tier"] == "frontier" and not c["is_evergreen"]]
        max_frontier_major = max((c["major"] for c in frontier_known), default=0)
        selected = [
            c for c in candidates
            if c["tier"] == "frontier"
            or (c["tier"] == "unknown" and not c["is_omni"] and c["major"] >= max_frontier_major)
        ]
        if not selected:
            selected = candidates
        ordered = [c["name"] for c in sorted(selected, key=_frontier_sort_key, reverse=True)]
        default_fallbacks = ["gemini-4-carbon", "gemini-4-neon", "gemini-3.1-pro-preview", "gemini-pro-latest"]
    else:
        override = os.getenv("GEMINI_FAST_MODEL", "").strip()
        selected = [c for c in candidates if c["tier"] in ("lite", "fast", "unknown")]
        if not selected:
            selected = candidates
        if use_cost_optimal:
            band_prio_map = {1: 4, 0: 3, 2: 2, 3: 1}
            ordered = [
                c["name"]
                for c in sorted(
                    selected,
                    key=lambda c: (
                        1 if not c["is_omni"] else 0,
                        band_prio_map[_cost_band(c)],
                        1 if c["stability"] >= 2 else 0,
                        1 if not c["is_evergreen"] else 0,
                        c["major"],
                        c["minor"],
                        c.get("fast_subrank", 0),
                        c["stability"],
                        c["output_limit"],
                    ),
                    reverse=True,
                )
            ]
            default_fallbacks = [
                "gemini-3.5-flash-lite",
                "gemini-flash-lite-latest",
                "gemini-helium",
                "gemini-4-hydrogen",
                "gemini-3.8-flash",
                "gemini-flash-latest",
            ]
        else:
            ordered = [c["name"] for c in sorted(selected, key=_fast_sort_key, reverse=True)]
            default_fallbacks = ["gemini-helium", "gemini-4-hydrogen", "gemini-3.8-flash", "gemini-flash-latest"]

    if override.lower() in ("", "auto", "auto-cost", "auto-lite", "dynamic"):
        override = ""
    elif override.lower() in _DEPRECATED_REPLACEMENTS:
        override = _DEPRECATED_REPLACEMENTS[override.lower()]

    result = ordered or default_fallbacks
    if override:
        result = [override] + [m for m in result if m != override]
    return result


async def discover_optimal_models():
    global DISCOVERED_MODELS, DISCOVERED_MODEL_METADATA, _DISCOVERY_USED_FALLBACK
    if DISCOVERED_MODELS and not _DISCOVERY_USED_FALLBACK:
        return DISCOVERED_MODELS

    log_event("[*] Starting AI Model Auto-Discovery...", section_break=True)
    discovered_meta: Dict[str, Dict[str, Any]] = {}
    _DISCOVERY_USED_FALLBACK = False

    for key in GEMINI_API_KEYS:
        try:
            async with httpx.AsyncClient() as client:
                url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/models?key={key}"
                resp = await client.get(url, timeout=10)
                if resp.status_code == 200:
                    for m in resp.json().get("models", []):
                        name = m.get("name", "").replace("models/", "")
                        name_lower = name.lower()
                        if not name_lower.startswith("gemini-"):
                            continue
                        if name_lower in _DEPRECATED_MODELS:
                            continue
                        if any(ex in name_lower for ex in _EXCLUDED_MODEL_SUBSTRINGS):
                            continue
                        if "generateContent" not in m.get("supportedGenerationMethods", []):
                            continue
                        if int(m.get("inputTokenLimit") or 32768) < 32768:
                            continue
                        if name not in discovered_meta:
                            discovered_meta[name] = classify_model_metadata(m)
                elif resp.status_code == 429:
                    log_event("  [!] Discovery Key is rate-limited (429). Skipping.")
        except Exception as e:
            log_event(f"[WARN] model discovery for key: {str(e)[:100]}")

    if not discovered_meta:
        log_event("  [!] Discovery failed. Falling back to safe defaults.")
        _DISCOVERY_USED_FALLBACK = True
        for raw in _DEFAULT_FALLBACK_METADATA:
            meta = classify_model_metadata(raw)
            discovered_meta[meta["name"]] = meta

    DISCOVERED_MODEL_METADATA = discovered_meta
    ranked = sorted(
        discovered_meta.values(),
        key=lambda c: (
            1 if not c["is_omni"] else 0,
            1 if not c["is_evergreen"] else 0,
            c["major"],
            c["minor"],
            1 if c["tier"] == "frontier" else 0,
            c["frontier_subrank"],
            c["stability"],
            c["output_limit"],
        ),
        reverse=True,
    )
    DISCOVERED_MODELS = [c["name"] for c in ranked]
    log_event(f"  [+] Discovered {len(DISCOVERED_MODELS)} suitable models.")
    log_event(f"  [+] Top Tier AI: {', '.join(DISCOVERED_MODELS[:3])}")
    return DISCOVERED_MODELS

class GeminiDiagnostics:
    def __init__(self):
        self.attempts = []

    def add_attempt(self, model: str, status: int, error: str = None, response_text: str = None):
        self.attempts.append({"model": model, "status": status, "error": error, "response_preview": response_text[:200] if response_text else None})

    def get_report(self) -> str:
        report = "DIAGNÓSTICO GEMINI:\n"
        for i, a in enumerate(self.attempts):
            report += f"  {i+1}. [{a['model']}] Status: {a['status']}"
            if a['error']: report += f" | Error: {a['error']}"
            if a['response_preview']: report += f" | Resp: {a['response_preview']}"
            report += "\n"
        return report

async def resolve_url(url: str) -> str:
    shorteners = ['t.co', 'bit.ly', 'buff.ly', 'goo.gl', 'tinyurl.com', 't.ly', 'rb.gy', 'is.gd', 'drp.li', 't.me', 'lnkd.in']
    try: domain = url.split("//")[-1].split("/")[0].lower()
    except Exception as e:
        log_event(f"[WARN] parse domain from URL {url[:50]}: {str(e)[:100]}")
        return url
    final_url, max_hops, current_hop = url, 5, 0
    async with httpx.AsyncClient(follow_redirects=True, timeout=8) as client:
        while current_hop < max_hops:
            try:
                current_domain = final_url.split("//")[-1].split("/")[0].lower()
                if current_hop > 0 and current_domain not in shorteners: break
                resp = await client.head(final_url, timeout=5)
                new_url = str(resp.url)
                if new_url == final_url: break
                final_url, current_hop = new_url, current_hop + 1
            except Exception as e:
                log_event(f"[WARN] resolve URL hop for {final_url[:50]}: {str(e)[:100]}")
                break
    
    # Mandate 34: Prevent multiple trailing slashes using centralized utility
    return sanitize_trailing_slashes(final_url)

def clean_toc_text(text: str) -> str:
    """
    Ensures technical titles and TOC entries are robust.
    Strips emojis, replaces ampersands, and removes special chars.
    """
    if not text: return ""
    # 1. Replace ampersands
    text = text.replace("&", "and")
    # 2. Strip Emojis (Regex for Unicode emoji ranges)
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    # 3. Strip other common problematic non-alphanumeric chars (except spaces and hyphens)
    text = re.sub(r'[^\w\s\-.]', '', text)
    return text.strip()

async def get_github_activity(url: str) -> Dict:
    """
    Mandate 15: Fetch real-time GitHub metadata (stars, license, last push).
    """
    default_meta = {
        "gh_stars": 0,
        "gh_pushed": None,  # date field: unknown = None, never the string "N/A"
        "gh_license": "N/A"
    }
    match = re.search(r'github\.com/([^/]+/[^/]+)', url)
    if not match: return default_meta
    repo = match.group(1).split('#')[0].split('?')[0].rstrip('/')
    if repo.endswith(".git"):
        repo = repo[:-4]
    api_url = f"https://api.github.com/repos/{repo}"
    
    # Import GH_TOKEN from config locally to avoid circular dependencies
    try:
        from src.config import GH_TOKEN
        headers = {"Authorization": f"token {GH_TOKEN}"} if GH_TOKEN else {}
    except Exception as e:
        log_event(f"[WARN] import GH_TOKEN for GitHub activity: {str(e)[:100]}")
        headers = {}

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(api_url, headers=headers, timeout=10.0)
            if resp.status_code == 200:
                data = resp.json()
                lic = data.get("license")
                lic_id = (lic.get("spdx_id") or "N/A") if isinstance(lic, dict) else "N/A"
                return {
                    "gh_stars": data.get("stargazers_count", 0),
                    "gh_pushed": data.get("pushed_at"),
                    "gh_license": lic_id
                }
    except Exception as e:
        log_event(f"[WARN] fetch GitHub activity for {url}: {str(e)[:100]}")
    return default_meta


def sanitize_trailing_slashes(url: str) -> str:
    """
    Mandate 34: Enforces a ZERO trailing slash policy.
    Removes ALL trailing slashes and question marks from the end of the URL.
    Also repairs malformed protocol prefixes (e.g. 'ttps://', 'https:/https://')
    and duplicated locale path segments (e.g. '/en-us/en-us/').
    """
    if not url: return url
    url = url.strip()
    # Repair malformed protocol prefixes
    url = re.sub(r'^https?:/+(?=https?://)', '', url, flags=re.IGNORECASE)
    if url.lower().startswith('ttps://'):
        url = 'h' + url
    elif url.lower().startswith('ttp://'):
        url = 'h' + url
    url = re.sub(r'^(https?):/+([^/])', r'\1://\2', url, flags=re.IGNORECASE)
    if '://' not in url: return url
    # Collapse duplicated locale path segments (e.g. /en-us/en-us/ or /en-us/en-gb/)
    url = re.sub(r'/(en-us|en-gb)/(?:en-us|en-gb)(/|$)', r'/\1\2', url, flags=re.IGNORECASE)
    # Remove all trailing slashes and question marks from the end of the entire string
    return url.rstrip('/').rstrip('?')


# Patterns in redirect target URLs that indicate a soft-404, login wall, or parked/spam redirect
INVALID_REDIRECT_SUBSTRINGS = (
    "article_not_found",
    "page-removed",
    "page-not-found",
    "?404=",
    "showredirectnotfoundbanner=true",
    "oauth2/v2.0/authorize",
    "oauth2/authorize",
    "login.microsoftonline.com",
    "ciamlogin.com",
    "id.atlassian.com/login",
    "accounts.google.com/servicelogin",
    "platform.qa.com/login",
    "newsletter.thelongcommit.com/subscribe",
    "acg-notice.pluralsight.com",
    "ww-landing-azure-for-architects.html",
    "ambking1234.limo",
    "jnetoto808.com",
    "andara88do.com",
    "visittheswamp.com",
    "koterstore.nl",
    "travelrasik.com",
    "ww547.coffeeapplied.com",
    "x1f.one",
    "yellow-scope.com",
    "frontdeskchat.com",
    "uniquedresses.nl",
    "liveslot168-rtpp.cyou",
    "gavang18.tv",
    "gavangtvttbde.tv",
    "xoilac11.me",
    "xoilacvae.cc",
    "tintucbongda.biz",
    "utsuwafd.com",
)

HIJACKED_SPAM_HOST_RE = re.compile(
    r"(?:"
    r"xoilac|gavang|bongda|tintucbongda|liveslot|pgslot|"
    r"slot\d+|slot(?:gacor|online|vip|88|168|777)|"
    r"gacor|togel|judol|sbobet|maxwin|casino|baccarat|jackpot|"
    r"[a-z0-9]+(?:88|168|777|888)(?:bet|slot|toto|win|vip)"
    r")",
    re.IGNORECASE,
)

HIJACKED_SPAM_TLDS_UNCONDITIONAL = (".cyou", ".cfd", ".sbs")
HIJACKED_SPAM_TLDS = (
    ".cyou",
    ".cfd",
    ".sbs",
    ".icu",
    ".quest",
    ".rest",
    ".bond",
    ".hair",
    ".skin",
    ".beauty",
)

HIJACKED_CONTENT_INDICATORS = (
    # Thai gambling / slot sites
    "เว็บสล็อต",
    "สล็อตออนไลน์",
    "สล็อตเว็บตรง",
    "คาสิโนออนไลน์",
    "แทงบอลออนไลน์",
    "บาคาร่าออนไลน์",
    # Indonesian gambling / slot sites
    "slot gacor",
    "situs slot",
    "judi online",
    "togel online",
    "bandar togel",
    "agen sbobet",
    "rtp slot",
    "maxwin",
    # Vietnamese gambling / pirated sports streaming
    "trực tiếp bóng đá",
    "xem bóng đá trực tuyến",
    "nhà cái uy tín",
    "cá cược bóng đá",
    "kèo nhà cái",
    "xoilac",
    "gà vàng tv",
    # English gambling / casino spam
    "online slot games",
    "real money casino",
    "online gambling site",
    "sports betting odds",
)

TRUSTED_CROSS_DOMAIN_DESTINATIONS = {
    "github.com",
    "gitlab.com",
    "codeberg.org",
    "bitbucket.org",
    "github.io",
    "gitlab.io",
    "kubernetes.io",
    "cncf.io",
    "linuxfoundation.org",
    "apache.org",
    "google.com",
    "microsoft.com",
    "amazon.com",
    "redhat.com",
    "ibm.com",
    "cisco.com",
    "vmware.com",
    "docker.com",
    "hashicorp.com",
    "cloudflare.com",
    "oracle.com",
    "nvidia.com",
    "siderolabs.com",
    "tigera.io",
    "puppet.com",
    "pluralsight.com",
    "eset.com",
    "howtogeek.com",
    "dnsimple.com",
    "claude.com",
    "anthropic.com",
    "openai.com",
    "meta.ai",
    "grok.com",
    "readthedocs.io",
    "readthedocs.org",
    "youtube.com",
    "youtu.be",
    "wikipedia.org",
    "archive.org",
}

_TWO_LABEL_CCTLDS = {
    "co.uk",
    "org.uk",
    "gov.uk",
    "ac.uk",
    "com.au",
    "net.au",
    "org.au",
    "com.br",
    "com.mx",
    "com.ar",
    "com.es",
    "com.vn",
    "co.jp",
    "ne.jp",
    "or.jp",
    "co.in",
    "co.nz",
    "co.za",
    "co.kr",
    "com.sg",
    "com.tw",
    "com.hk",
}

_AFFINITY_STOPWORDS = {
    "docs",
    "blog",
    "home",
    "index",
    "http",
    "https",
    "html",
    "site",
    "page",
    "info",
    "official",
    "welcome",
    "cloud",
    "tech",
    "tool",
    "tools",
    "free",
    "best",
    "online",
    "guide",
    "learn",
    "intro",
    "mini",
    "with",
    "from",
    "that",
    "this",
    "your",
    "using",
    "getting",
    "started",
    "overview",
}


def _extract_registrable_domain(host: str) -> str:
    """Best-effort eTLD+1 extraction without external dependencies."""
    h = (host or "").strip().lower().split(":", 1)[0].rstrip(".")
    if h.startswith("www."):
        h = h[4:]
    parts = [p for p in h.split(".") if p]
    if len(parts) <= 2:
        return ".".join(parts)
    if ".".join(parts[-2:]) in _TWO_LABEL_CCTLDS and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def _domain_stem(registrable_domain: str) -> str:
    parts = [p for p in (registrable_domain or "").split(".") if p]
    if not parts:
        return ""
    if len(parts) >= 3 and ".".join(parts[-2:]) in _TWO_LABEL_CCTLDS:
        return parts[-3]
    return parts[0]


def _extract_html_title_and_meta(response_text: str) -> str:
    """Extract <title>, og:title, and meta description from the head chunk of HTML."""
    head = (response_text or "")[:15000]
    snippets = []
    m_title = re.search(r"<title[^>]*>(.*?)</title>", head, re.IGNORECASE | re.DOTALL)
    if m_title:
        snippets.append(m_title.group(1))
    for pat in (
        r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:title["\']',
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']',
    ):
        for m in re.finditer(pat, head, re.IGNORECASE):
            snippets.append(m.group(1))
    return re.sub(r"\s+", " ", " ".join(snippets)).strip().lower()


_META_REFRESH_URL_RE = re.compile(
    r'<meta[^>]+http-equiv=["\']?refresh["\']?[^>]+content=["\'][^"\']*url\s*=\s*([^"\'\s>]+)',
    re.IGNORECASE,
)
_JS_LOCATION_REDIRECT_RE = re.compile(
    r'(?:window\.|top\.|self\.)?location(?:\.href\s*=|\.(?:replace|assign)\s*\()\s*["\'](https?://[^"\']+)["\']',
    re.IGNORECASE,
)


def _detect_client_side_redirect_cloaking(final_url: str, response_text: str) -> Optional[str]:
    """Detect <meta http-equiv=refresh> or immediate JS location redirects to unrelated external domains."""
    from urllib.parse import urlparse

    head = (response_text or "")[:15000]
    final_host = urlparse(final_url).netloc.lower().split(":", 1)[0].rstrip(".")
    final_reg = _extract_registrable_domain(final_host)

    candidate_targets = [m.group(1).strip() for m in _META_REFRESH_URL_RE.finditer(head)]
    for script_m in re.finditer(r"<script\b[^>]*>(.*?)</script>", head, re.IGNORECASE | re.DOTALL):
        script_body = script_m.group(1)
        for js_m in _JS_LOCATION_REDIRECT_RE.finditer(script_body):
            candidate_targets.append(js_m.group(1).strip())

    for target in candidate_targets:
        if not target.lower().startswith(("http://", "https://")):
            continue
        t_host = urlparse(target).netloc.lower().split(":", 1)[0].rstrip(".")
        t_reg = _extract_registrable_domain(t_host)
        if HIJACKED_SPAM_HOST_RE.search(t_host) or t_host.endswith(HIJACKED_SPAM_TLDS):
            return "client_side_redirect_cloaking"
        if final_reg and t_reg and t_reg != final_reg and t_reg not in TRUSTED_CROSS_DOMAIN_DESTINATIONS:
            return "client_side_redirect_cloaking"
    return None

PARKING_TEXT_INDICATORS = (
    "buy this domain",
    "parked free",
    "domain is for sale",
    "this domain is for sale",
    "hugedomains.com",
    "sedoparking.com",
    "dan.com",
    "afternic.com",
)

GENERIC_REDIRECT_PATH_RE = re.compile(
    r"^/?(en|en-us|en-gb|es|fr|de|en_us|fr-fr)?/?"
    r"(blog|blogs|resources|resources/blog|products|product|company/blog|"
    r"devops|cloud|learn|training|training/browse|community|insights|perspectives|"
    r"think|index\.html|home|login|subscribe|l/products|what-we-do/entertainment|"
    r"service/payment-methods|category/asia|idira|cloud-foundation|products/nginx|"
    r"products/continuous-delivery|products/ai-sre|solutions/observability-for-developers|"
    r"en/blog/channel/open-source-communities|en/blog/channel/red-hat-ansible-automation|"
    r"en/technologies/management/ansible|en_us/about-splunk/acquisitions/splunk-on-call\.html|"
    r"en_us/appdynamics-joins-splunk\.html|observability|cloud-guru|releases|demos|juju|"
    r"selenium|garage|capabilities/ci-cd-workflows|topic/development|software-development)?/?$",
    re.IGNORECASE,
)


def is_invalid_or_generic_redirect(
    original_url: str,
    final_url: str,
    response_text: str = "",
    expected_title: str = "",
    is_ai_rescue: bool = False,
) -> Tuple[bool, str]:
    """
    Validates whether a redirect from `original_url` to `final_url` (or `final_url` itself)
    is a soft-404, login wall, domain-parking/spam/hijacked page, or a precision-destroying
    generic homepage/hub or unrelated cross-domain redirect.
    Returns (is_invalid: bool, reason: str).
    """
    from urllib.parse import urlparse
    if not final_url:
        return True, "empty_url"

    f_lower = final_url.lower()
    for bad_sub in INVALID_REDIRECT_SUBSTRINGS:
        if bad_sub in f_lower:
            return True, f"soft_404_or_login_redirect ({bad_sub})"
    p_final = urlparse(final_url)
    final_host = p_final.netloc.lower().split(":", 1)[0].rstrip(".")
    if re.search(r"(?:^|/)(?:404(?:\.html?|\.php|\.aspx)?)(?:/|$|\?)", p_final.path.lower()):
        return True, "soft_404_or_login_redirect (/404)"

    # Layer 1: Deterministic gambling/spam host & burner TLD checks
    if HIJACKED_SPAM_HOST_RE.search(final_host):
        return True, "hijacked_spam_host"
    if final_host.endswith(HIJACKED_SPAM_TLDS_UNCONDITIONAL):
        return True, "hijacked_spam_tld"

    # Layer 2: Multilingual parking, gambling, pirated-streaming HTML signatures & client-side cloaking
    if response_text:
        t_lower = response_text[:15000].lower()
        if any(pk in t_lower for pk in PARKING_TEXT_INDICATORS):
            return True, "parked_domain"
        if any(hc in t_lower for hc in HIJACKED_CONTENT_INDICATORS):
            return True, "hijacked_spam_content"
        cloaking_reason = _detect_client_side_redirect_cloaking(final_url, response_text)
        if cloaking_reason:
            return True, cloaking_reason

    # Reject missing-slash domain corruption like https://blog.openshift.comintroduction-...
    if re.search(r"\.(com|io|org|net|dev)[a-z0-9]{3,}-", final_host):
        return True, "corrupted_domain_missing_slash"

    if not original_url:
        return False, "OK"

    u_clean = sanitize_trailing_slashes(original_url)
    f_clean = sanitize_trailing_slashes(final_url)
    if u_clean.lower() == f_clean.lower():
        return False, "OK"

    p_orig = urlparse(u_clean)
    orig_host = p_orig.netloc.lower().split(":", 1)[0].rstrip(".")
    orig_path = p_orig.path.rstrip("/")
    final_path = p_final.path.rstrip("/")

    orig_segs = [s for s in orig_path.split("/") if s and s.lower() not in ("en", "en-us", "en-gb", "es", "fr", "de")]
    final_segs = [s for s in final_path.split("/") if s and s.lower() not in ("en", "en-us", "en-gb", "es", "fr", "de")]

    # If the original URL was a specific deep link (>= 1 meaningful segment) and redirected to a generic root/hub path
    if len(orig_segs) >= 1:
        if GENERIC_REDIRECT_PATH_RE.match(final_path):
            return True, "generic_redirect_loss"
        if len(orig_segs) >= 2 and len(final_segs) == 0:
            return True, "generic_redirect_loss"
        if any(kw in final_path.lower() for kw in ("/training/browse", "/page-removed", "/page-not-found", "/login")):
            return True, "generic_redirect_loss"

    # Layer 3: Cross-domain affinity guard (blocks silent expired-domain takeovers)
    orig_reg = _extract_registrable_domain(orig_host)
    final_reg = _extract_registrable_domain(final_host)
    if not is_ai_rescue and orig_reg and final_reg and orig_reg != final_reg:
        if final_host.endswith(HIJACKED_SPAM_TLDS):
            return True, "hijacked_spam_tld"
        if (
            response_text
            and final_reg not in TRUSTED_CROSS_DOMAIN_DESTINATIONS
            and (len(orig_segs) == 0 or len(final_segs) <= 1)
        ):
            orig_stem = _domain_stem(orig_reg)
            final_stem = _domain_stem(final_reg)
            orig_stem_compact = re.sub(r"[^a-z0-9]", "", orig_stem)
            final_stem_compact = re.sub(r"[^a-z0-9]", "", final_stem)

            orig_host_no_tld = orig_host
            if orig_reg in orig_host_no_tld:
                prefix = orig_host_no_tld[: -len(orig_reg)].rstrip(".")
                orig_host_no_tld = f"{prefix} {orig_stem}".strip()

            raw_sources = f"{orig_host_no_tld} {orig_path} {expected_title}".lower()
            orig_tokens = {
                tok
                for tok in re.findall(r"[a-z0-9]{4,}", raw_sources)
                if tok not in _AFFINITY_STOPWORDS
            }
            if len(orig_stem_compact) >= 4:
                orig_tokens.add(orig_stem_compact)

            final_surface = f"{final_host} {final_path} {_extract_html_title_and_meta(response_text)}".lower()
            final_surface_compact = re.sub(r"[^a-z0-9]", "", final_surface)

            stem_affiliated = False
            if len(orig_stem_compact) >= 4:
                if orig_stem_compact in final_surface_compact:
                    stem_affiliated = True
                elif len(final_stem_compact) >= 4 and (
                    final_stem_compact in orig_stem_compact
                    or (
                        len(orig_stem_compact) >= 5
                        and len(final_stem_compact) >= 5
                        and orig_stem_compact[:4] == final_stem_compact[:4]
                    )
                ):
                    stem_affiliated = True

            token_affiliated = any(tok in final_surface for tok in orig_tokens)
            if orig_tokens and not stem_affiliated and not token_affiliated:
                return True, "cross_domain_hijack_suspect"

    return False, "OK"

def normalize_url(url: str) -> str:
    """
    Normalización de URLs de alta precisión para Nubenetes.
    Preserva anclajes de línea (#L) y evita forzar minúsculas en rutas profundas.
    """
    if not url: return ""
    
    # 0. Mandate 34: Cleanup redundant slashes first
    url = sanitize_trailing_slashes(url)
    
    # 1. Separar fragmento (pero preservar si es técnico como #L123)
    fragment = ""
    if "#" in url:
        url, fragment = url.split("#", 1)
        if not re.match(r'^L\d+', fragment): fragment = "" # Solo preservamos anclajes de línea
    
    # 2. Limpiar parámetros de tracking social (UTM, etc.)
    # Mandate 24: Systematically remove trackers (X.com, LinkedIn, RedHat intcmp)
    url = re.sub(r'(\?|&)(utm_[^&]+|s=[^&]+|t=[^&]+|ref=[^&]+|fbclid=[^&]+|intcmp=[^&]+|mc_cid=[^&]+|mc_eid=[^&]+)', '', url)
    # Mandate 34: Remove all trailing slashes and question marks for internal canonical comparison
    url = url.rstrip("/").rstrip("?")
    
    # 3. Normalizar protocolo y dominio (Case Insensitive)
    match = re.match(r'^(https?://)([^/]+)(.*)', url, re.IGNORECASE)
    if match:
        proto, domain, path = match.groups()
        # El dominio es Case-Insensitive, el path puede ser Case-Sensitive
        url = f"https://{domain.lower()}{path}"
    
    return f"{url}#{fragment}" if fragment else url

def is_fuzzy_duplicate(url_a: str, url_b: str) -> bool:
    return normalize_url(url_a) == normalize_url(url_b)
class GeminiQuotaExhausted(Exception):
    pass

def handle_retry_error(retry_state):
    import sys
    exc = retry_state.outcome.exception()
    log_event(f"  [🚨] CIRCUIT BREAKER TRIPPED: Tenacity exhausted retries. Exception: {exc}")
    log_event("  Emitting exit code 42.")
    sys.exit(42)

def _build_thinking_config(model: str, budget: Optional[int]) -> Optional[Dict[str, Any]]:
    """Build version-appropriate Gemini ThinkingConfig (`thinkingBudget` for Gen-2, `thinkingLevel` for Gen-3/4+)."""
    if budget is None or model in NO_THINKING_CONFIG_MODELS:
        return None
    name_lower = (model or "").lower()
    if "gemini-2." in name_lower:
        return {"thinkingBudget": int(budget)}
    tokens = _tokenize_model_text(name_lower)
    minimal_unsupported = (
        model in _MINIMAL_UNSUPPORTED_MODELS
        or ("hydrogen" in tokens)
        or ("3.8-flash" in name_lower)
        or is_pro_frontier_model(model)
    )
    if int(budget) == 0 and not minimal_unsupported:
        return {"thinkingLevel": "MINIMAL"}
    return {"thinkingLevel": "LOW"}


def _extract_candidate_text(resp_data: Any) -> str:
    """Null-safely extract non-thought text parts from a Gemini generateContent JSON payload."""
    if not isinstance(resp_data, dict):
        return ""
    cands = resp_data.get("candidates")
    if not isinstance(cands, list) or not cands or not isinstance(cands[0], dict):
        return ""
    content_obj = cands[0].get("content")
    if not isinstance(content_obj, dict):
        return ""
    parts = content_obj.get("parts")
    if not isinstance(parts, list):
        return ""
    return "".join(
        str(p.get("text", ""))
        for p in parts
        if isinstance(p, dict) and "text" in p and not p.get("thought", False)
    )


def _parse_json_or_text(text_resp: str, response_format: str) -> Optional[Any]:
    """Extract JSON payload when requested, otherwise return stripped text."""
    if response_format == "json":
        match = re.search(r"\{.*\}|\[.*\]", text_resp or "", re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception as e:
                log_event(f"[WARN] parse JSON response: {str(e)[:100]}")
        return None
    return (text_resp or "").strip()


async def _try_github_models_free(prompt: str, response_format: str, role: str) -> Optional[Any]:
    """Tier 0 (€0.00): Opt-in GitHub Models inference (retired July 30, 2026; disabled by default)."""
    if os.getenv("DISABLE_GITHUB_MODELS", "true").lower() == "true":
        return None
    token = (os.getenv("GITHUB_MODELS_TOKEN") or os.getenv("GH_TOKEN") or "").strip()
    if not token or len(prompt) > 28000:
        return None
    if _FREE_TIER_COOLDOWN.get("github_models", 0) > time.time():
        return None

    env_model = (os.getenv("GITHUB_MODELS_ID") or "").strip()
    candidate_models: List[str] = []
    for m in (env_model, "openai/gpt-4.1-mini", "openai/gpt-4o-mini"):
        if m and m not in candidate_models:
            candidate_models.append(m)

    async with httpx.AsyncClient(timeout=25.0) as client:
        for model_id in candidate_models:
            try:
                resp = await client.post(
                    "https://models.github.ai/inference/chat/completions",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model_id,
                        "temperature": 0.0,
                        "messages": [
                            {"role": "system", "content": "You are a precise technical curator. Follow output format strictly."},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                if resp.status_code == 200 and (resp.text or "").strip():
                    try:
                        payload_json = resp.json()
                    except Exception:
                        _FREE_TIER_COOLDOWN["github_models"] = time.time() + 3600
                        log_event(f"  [FREE-AI] GitHub Models ({model_id}) returned non-JSON HTTP 200 ({(resp.text or '')[:80]}); cooling down 3600s.")
                        break
                    content = (payload_json.get("choices", [{}])[0].get("message", {}).get("content", ""))
                    parsed = _parse_json_or_text(content, response_format)
                    if parsed is not None:
                        SESSION_TRACKER.track_call(
                            0, f"github-models/{model_id}", 200, {}, role=role, use_grounding=False, is_free_tier=True
                        )
                        log_event(f"    [FREE-AI] Success: GitHub Models ({model_id}, €0.00) | Role: {role}")
                        return parsed
                elif resp.status_code in (404, 410):
                    _FREE_TIER_COOLDOWN["github_models"] = time.time() + 3600
                    log_event(f"  [FREE-AI] GitHub Models HTTP {resp.status_code}; cooling down 3600s.")
                    break
                elif resp.status_code in (401, 403, 429):
                    _FREE_TIER_COOLDOWN["github_models"] = time.time() + 120
                    log_event(f"  [FREE-AI] GitHub Models HTTP {resp.status_code}; cooling down 120s.")
                    break
                else:
                    log_event(f"  [FREE-AI] GitHub Models ({model_id}) HTTP {resp.status_code}: {(resp.text or '')[:120]}")
            except Exception as e:
                log_event(f"[WARN] GitHub Models ({model_id}) unavailable: {str(e)[:100]}")
    return None


async def discover_free_tier_models(free_key: str) -> List[str]:
    """Dynamically discover Lite/Fast models accessible to `GEMINI_FREE_PR_KEY`, cached per key suffix."""
    global DISCOVERED_FREE_MODELS, _FREE_DISCOVERY_KEY_ID
    key_id = (free_key or "")[-8:]
    if DISCOVERED_FREE_MODELS and _FREE_DISCOVERY_KEY_ID == key_id:
        return list(DISCOVERED_FREE_MODELS)

    discovered: List[Dict[str, Any]] = []
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            if hasattr(client, "get"):
                url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/models"
                resp = await client.get(url, headers={"x-goog-api-key": free_key}, timeout=10.0)
                if resp.status_code == 200:
                    seen = set()
                    for m in resp.json().get("models", []):
                        name = (m.get("name") or "").replace("models/", "")
                        name_lower = name.lower()
                        if name in seen or not name_lower.startswith("gemini-"):
                            continue
                        if name_lower in _DEPRECATED_MODELS:
                            continue
                        if any(ex in name_lower for ex in _EXCLUDED_MODEL_SUBSTRINGS):
                            continue
                        if "generateContent" not in m.get("supportedGenerationMethods", []):
                            continue
                        if int(m.get("inputTokenLimit") or 32768) < 32768:
                            continue
                        meta = classify_model_metadata(m)
                        if meta["tier"] in ("lite", "fast"):
                            discovered.append(meta)
                            seen.add(name)
    except Exception as e:
        log_event(f"[WARN] free-tier model discovery skipped: {str(e)[:100]}")

    if discovered:
        def _free_sort_key(c: Dict[str, Any]) -> tuple:
            if c["tier"] == "lite" and (c["major"] >= 3 or c["is_evergreen"]):
                group = 3
            elif c["tier"] == "fast":
                group = 2
            else:
                # Legacy Gen-2 Lite last so newer keys never hit 2.5-flash-lite 404 first
                group = 1
            return (
                1 if not c["is_omni"] else 0,
                group,
                1 if c["stability"] >= 2 else 0,
                1 if not c["is_evergreen"] else 0,
                c["major"],
                c["minor"],
                c.get("fast_subrank", 0),
                c["stability"],
                c["output_limit"],
            )

        ordered = [c["name"] for c in sorted(discovered, key=_free_sort_key, reverse=True)]
        for alias in ("gemini-flash-lite-latest", "gemini-flash-latest"):
            if alias not in ordered:
                ordered.append(alias)
        DISCOVERED_FREE_MODELS = ordered
        _FREE_DISCOVERY_KEY_ID = key_id
        return list(ordered)

    return list(_DEFAULT_FREE_FALLBACK_MODELS)


async def _try_gemini_free_key(prompt: str, response_format: str, role: str) -> Optional[Any]:
    """Tier 1a (€0.00): Self-healing Google AI Studio Free-Tier API key (`GEMINI_FREE_PR_KEY`)."""
    free_key = (os.getenv("GEMINI_FREE_PR_KEY") or "").strip()
    if not free_key or _FREE_TIER_COOLDOWN.get("gemini_free", 0) > time.time():
        return None

    env_model = os.getenv("GEMINI_FREE_MODEL", "").strip()
    if env_model.lower() in ("", "auto", "auto-cost", "auto-lite", "dynamic"):
        env_model = ""
    elif env_model.lower() in _DEPRECATED_REPLACEMENTS:
        env_model = _DEPRECATED_REPLACEMENTS[env_model.lower()]

    discovered = await discover_free_tier_models(free_key)
    candidates: List[str] = []
    for m in ([env_model] if env_model else []) + discovered:
        if m and m not in candidates and m not in _FREE_KEY_UNAVAILABLE_MODELS:
            if _FREE_TIER_COOLDOWN.get(f"free_model:{m}", 0) <= time.time():
                candidates.append(m)

    if not candidates:
        return None

    rate_limit_hits = 0
    async with httpx.AsyncClient(timeout=30.0) as client:
        for model_id in candidates:
            url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/models/{model_id}:generateContent"
            headers = {"x-goog-api-key": free_key, "Content-Type": "application/json"}
            payload: Dict[str, Any] = {"contents": [{"parts": [{"text": prompt}]}]}
            t_cfg = _build_thinking_config(model_id, 0)
            if t_cfg is not None:
                payload["generationConfig"] = {"thinkingConfig": t_cfg}
            try:
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code == 400 and "thinking" in (resp.text or "").lower() and "generationConfig" in payload:
                    cur_tcfg = payload["generationConfig"].get("thinkingConfig", {})
                    if cur_tcfg.get("thinkingLevel") == "MINIMAL" and "minimal" in (resp.text or "").lower():
                        _MINIMAL_UNSUPPORTED_MODELS.add(model_id)
                        payload["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "LOW"}
                        resp = await client.post(url, headers=headers, json=payload)
                    if resp.status_code == 400 and "thinking" in (resp.text or "").lower() and "generationConfig" in payload:
                        NO_THINKING_CONFIG_MODELS.add(model_id)
                        payload.pop("generationConfig", None)
                        resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text = _extract_candidate_text(data)
                    parsed = _parse_json_or_text(text, response_format)
                    if parsed is not None:
                        usage = data.get("usageMetadata", {})
                        SESSION_TRACKER.track_call(
                            0, f"free:{model_id}", 200, usage, role=role, use_grounding=False, is_free_tier=True
                        )
                        log_event(f"    [FREE-AI] Success: GEMINI_FREE_PR_KEY ({model_id}, €0.00) | Role: {role}")
                        return parsed
                    continue
                body_lower = (resp.text or "").lower()
                if resp.status_code == 404 or (
                    resp.status_code in (400, 403)
                    and any(tok in body_lower for tok in ("no longer available", "deprecated", "not found", "not supported"))
                ):
                    _FREE_KEY_UNAVAILABLE_MODELS.add(model_id)
                    log_event(f"  [FREE-AI] Evicting unavailable free model `{model_id}` (HTTP {resp.status_code}).")
                    continue
                if resp.status_code == 429:
                    if _is_spend_cap_429(resp.text):
                        _FREE_TIER_COOLDOWN["gemini_free"] = time.time() + 3600
                        log_event("  [FREE-AI] GEMINI_FREE_PR_KEY hit monthly spend cap; cooling down 3600s.")
                        return None
                    if "limit: 0" in body_lower:
                        _FREE_KEY_UNAVAILABLE_MODELS.add(model_id)
                        log_event(f"  [FREE-AI] Evicting zero-quota free model `{model_id}` (limit: 0).")
                        continue
                    _FREE_TIER_COOLDOWN[f"free_model:{model_id}"] = time.time() + 60
                    rate_limit_hits += 1
                    log_event(f"  [FREE-AI] GEMINI_FREE_PR_KEY (`{model_id}`) rate-limited (429); cooling down 60s.")
                    if rate_limit_hits < 2:
                        continue
                    _FREE_TIER_COOLDOWN["gemini_free"] = time.time() + 60
                    break
                log_event(f"  [FREE-AI] GEMINI_FREE_PR_KEY (`{model_id}`) HTTP {resp.status_code}: {(resp.text or '')[:120]}")
            except Exception as e:
                log_event(f"[WARN] GEMINI_FREE_PR_KEY (`{model_id}`) call failed: {str(e)[:100]}")
    return None


async def create_gemini_context_cache(system_instruction: str, model: str, ttl_seconds: int = 1800) -> Optional[str]:
    """Opt-in explicit Gemini Context Cache (90% input discount) for large shared instructions (>=12k chars)."""
    if os.getenv("GEMINI_ENABLE_CONTEXT_CACHE", "false").lower() != "true":
        return None
    if not GEMINI_API_KEYS or len(system_instruction or "") < 12000:
        return None
    url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/cachedContents?key={GEMINI_API_KEYS[0]}"
    payload = {
        "model": f"models/{model}",
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "ttl": f"{ttl_seconds}s",
    }
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code == 200:
                return resp.json().get("name")
            log_event(f"[WARN] Context cache creation returned HTTP {resp.status_code}: {resp.text[:120]}")
    except Exception as e:
        log_event(f"[WARN] create_gemini_context_cache failed: {str(e)[:100]}")
    return None


async def run_gemini_batch_job(
    prompts: List[str],
    model: str = "",
    response_format: str = "json",
    role: str = "Batch-Curator",
    poll_interval: float = 15.0,
    max_wait_seconds: int = 1800,
) -> Optional[List[Any]]:
    """Submit an asynchronous Gemini Batch API job (-50% official token rate) and return parsed results."""
    if not prompts or not GEMINI_API_KEYS:
        return None
    SESSION_TRACKER.assert_within_budget()
    target_model = (model or "").strip()
    if not target_model:
        env_fast = os.getenv("GEMINI_FAST_MODEL", "").strip()
        if env_fast.lower() in ("", "auto", "auto-cost", "auto-lite", "dynamic"):
            pool = await discover_optimal_models()
            selected = select_models_for_task(pool, DISCOVERED_MODEL_METADATA, prefer_flash=True)
            target_model = selected[0] if selected else "gemini-3.5-flash-lite"
        else:
            target_model = env_fast
    if target_model.lower() in _DEPRECATED_REPLACEMENTS:
        target_model = _DEPRECATED_REPLACEMENTS[target_model.lower()]
    api_key = GEMINI_API_KEYS[0]
    submit_url = (
        f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/models/{target_model}:batchGenerateContent?key={api_key}"
    )
    batch_t_cfg = _build_thinking_config(target_model, 0)
    requests_payload = []
    for p in prompts:
        req_obj: Dict[str, Any] = {"contents": [{"parts": [{"text": p}]}]}
        if batch_t_cfg is not None:
            req_obj["generationConfig"] = {"thinkingConfig": batch_t_cfg}
        requests_payload.append({"request": req_obj})
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            submit_resp = await client.post(submit_url, json={"batch": {"displayName": role, "inputConfig": {"requests": {"requests": requests_payload}}}})
            if submit_resp.status_code != 200:
                log_event(f"[WARN] Batch submit HTTP {submit_resp.status_code}: {submit_resp.text[:150]}")
                return None
            op_data = submit_resp.json()
            op_name = op_data.get("name")
            if not op_name:
                return None

            deadline = time.monotonic() + max_wait_seconds
            while not op_data.get("done"):
                if time.monotonic() >= deadline:
                    log_event(f"[WARN] Batch job {op_name} timed out after {max_wait_seconds}s.")
                    return None
                await asyncio.sleep(poll_interval)
                poll_url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/{op_name}?key={api_key}"
                poll_resp = await client.get(poll_url)
                if poll_resp.status_code == 200:
                    op_data = poll_resp.json()
                    state = (op_data.get("metadata") or {}).get("state", "")
                    if state in ("JOB_STATE_FAILED", "JOB_STATE_CANCELLED"):
                        log_event(f"[WARN] Batch job {op_name} ended with state {state}")
                        return None

            inlined = (
                ((op_data.get("response") or {}).get("inlinedResponses") or {}).get("inlinedResponses")
                or op_data.get("inlinedResponses")
                or []
            )
            results: List[Any] = []
            for item in inlined:
                resp_obj = item.get("response") if isinstance(item, dict) else {}
                usage = (resp_obj or {}).get("usageMetadata", {})
                SESSION_TRACKER.track_call(
                    0, target_model, 200, usage, role=role, use_grounding=False, is_batch=True
                )
                text = _extract_candidate_text(resp_obj)
                results.append(_parse_json_or_text(text, response_format))
            return results if len(results) == len(prompts) else None
    except Exception as e:
        log_event(f"[WARN] run_gemini_batch_job failed: {str(e)[:120]}")
        return None


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=4, max=60),
    retry=retry_if_exception_type(GeminiQuotaExhausted),
    retry_error_callback=handle_retry_error
)
async def call_gemini_with_retry(
    prompt: str,
    response_format: str = "json",
    max_retries: int = 3,
    prefer_flash: bool = False,
    use_grounding: bool = False,
    role: str = "General",
    prefer_lite: bool = False,
    thinking_budget: Optional[int] = None,
    allow_free_tier: bool = False,
    cached_content: Optional[str] = None,
):
    global CURRENT_KEY_INDEX, GLOBAL_COOLDOWN_UNTIL
    
    if os.environ.get("MOCK_DEBATE") == "true":
        log_event(f"    [MOCK AI] Intercepted call for role '{role}' in mock mode.")
        if "Analyst-Fast" in role or "Analyst-Grounded" in role:
            results = []
            for line in prompt.splitlines():
                line = line.strip()
                match = re.match(r'^(\d+)\.\s+(.*?)\s+\((https?://.*?)\)', line)
                if match:
                    idx = int(match.group(1))
                    title = match.group(2)
                    url = match.group(3)
                    stars = 3
                    if "awesome" in title.lower() or "best" in title.lower():
                        stars = 5
                    elif "operator" in title.lower() or "kubernetes" in title.lower():
                        stars = 4
                    results.append({
                        "idx": idx,
                        "year": "2026",
                        "stars": stars,
                        "hierarchy": ["Platform", "Reference"],
                        "tags": ["Resource", "Documentation"],
                        "summary": f"A curated reference on {title} for modern cloud native architectures.",
                        "language": "English",
                        "type": "Reference",
                        "complexity": "Intermediate",
                        "is_microservice": False
                    })
            return {"results": results}
        
        elif "Curator" in role:
            results = []
            for line in prompt.splitlines():
                line = line.strip()
                match = re.match(r'^-\s+(https?://[^\s:]+):', line)
                if match:
                    url = match.group(1)
                    results.append({
                        "url": url,
                        "impact_score": 60,
                        "reputation_penalty": False,
                        "reputation_summary": "Clean reputation on community channels.",
                        "pub_date": "2026-01-01",
                        "primary_category": "Kubernetes",
                        "suggested_new_category": "Kubernetes",
                        "title": "Reference Resource",
                        "desc": "A validated Cloud Native resource.",
                        "en_summary": "A high-density reference guide containing validated implementation practices.",
                        "language": "English",
                        "type": "Reference",
                        "level": "Intermediate",
                        "technical_hierarchy": ["Kubernetes"],
                        "tags": ["RESOURCE", "DOCKER"],
                        "is_microservice": False
                    })
            return results
            
        elif "Link-Rescue" in role:
            results = []
            for line in prompt.splitlines():
                line = line.strip()
                match = re.match(r'^-\s+(.*?)\s*\|\s*(https?://[^\s]+)', line)
                if match:
                    title = match.group(1)
                    url = match.group(2)
                    results.append({
                        "old_url": url,
                        "new_url": url
                    })
            return results

        elif "PR-Guardian" in role:
            return "APPROVED\nNo violations found. Compliance with Nubenetes standards is 100%."

        if response_format == "json":
            return {}
        else:
            return "APPROVED"

    SESSION_TRACKER.assert_within_budget()
    if use_grounding and SESSION_TRACKER.grounded_calls >= SESSION_TRACKER.get_max_grounded_calls():
        log_event(
            f"  [BUDGET] Grounded search cap ({SESSION_TRACKER.get_max_grounded_calls()}) reached; "
            f"downgrading {role} to non-grounded."
        )
        use_grounding = False

    if (allow_free_tier or os.getenv("GEMINI_FREE_FIRST", "false").lower() == "true") and not use_grounding:
        free_res = await _try_github_models_free(prompt, response_format, role)
        if free_res is not None:
            return free_res
        free_res = await _try_gemini_free_key(prompt, response_format, role)
        if free_res is not None:
            return free_res

    if not GEMINI_API_KEYS:
        raise ValueError("No GEMINI_API_KEYS configured.")

    models_pool = await discover_optimal_models()
    diagnostics = GeminiDiagnostics()
    consecutive_429s = 0
    base_wait_time = 2.0
    
    # 1. Smart Filtering and Re-ordering (version-first, future-scheme resilient)
    models = select_models_for_task(
        models_pool,
        DISCOVERED_MODEL_METADATA,
        prefer_flash=prefer_flash,
        use_grounding=use_grounding,
        prefer_lite=prefer_lite,
    )
    cost_optimal_active = os.getenv("GEMINI_COST_OPTIMAL", "false").strip().lower() == "true"
    candidate_models = list(models[:5])
    if prefer_lite:
        fallback_tier = select_models_for_task(
            models_pool,
            DISCOVERED_MODEL_METADATA,
            prefer_flash=True,
            use_grounding=use_grounding,
            prefer_lite=False,
        )
        for m in fallback_tier:
            if m not in candidate_models:
                candidate_models.append(m)
                break
    elif not prefer_flash or (use_grounding and not cost_optimal_active):
        fallback_tier = select_models_for_task(
            models_pool,
            DISCOVERED_MODEL_METADATA,
            prefer_flash=not prefer_flash,
            use_grounding=use_grounding,
        )
        for m in fallback_tier:
            if m not in candidate_models:
                candidate_models.append(m)
                break

    if thinking_budget is not None:
        effective_thinking_budget: Optional[int] = thinking_budget
    elif prefer_lite or prefer_flash:
        raw_budget = os.getenv("GEMINI_FAST_THINKING_BUDGET", "0").strip()
        effective_thinking_budget = int(raw_budget) if raw_budget and int(raw_budget) >= 0 else None
    else:
        raw_budget = os.getenv("GEMINI_FRONTIER_THINKING_BUDGET", "512").strip()
        effective_thinking_budget = int(raw_budget) if raw_budget and int(raw_budget) >= 0 else None

    total_keys = len(GEMINI_API_KEYS)
    
    async with GLOBAL_AI_SEMAPHORE:
        for attempt_round in range(max_retries + 1):
            now = time.time()
            if now < GLOBAL_COOLDOWN_UNTIL:
                await asyncio.sleep(GLOBAL_COOLDOWN_UNTIL - now)

            for key_offset in range(total_keys):
                current_idx = (CURRENT_KEY_INDEX + key_offset) % total_keys
                if current_idx in EXHAUSTED_SPEND_CAP_KEYS:
                    continue
                api_key = GEMINI_API_KEYS[current_idx]
                key_label = GEMINI_API_KEYS_DATA[current_idx]["label"]
                
                async with httpx.AsyncClient() as client:
                    # Limit the number of models to try per key to avoid excessive timeouts
                    for model in candidate_models:
                        SESSION_TRACKER.assert_within_budget()
                        now_ts = time.time()
                        if THROTTLED_MODELS.get(f"{current_idx}_{model}", 0) > now_ts or THROTTLED_MODELS.get(f"global_{model}", 0) > now_ts:
                            continue
                        
                        # Mandate 13: Detailed tracing for long-running workflows
                        # log_event(f"    [AI] Attempt: Key {current_idx+1} ({key_label}) | Model: {model}")

                        full_model_name = f"models/{model}"
                        api_url = f"https://generativelanguage.googleapis.com/{GEMINI_API_VERSION}/{full_model_name}:generateContent?key={api_key}"
                        
                        try:
                            # --- TOOL ENABLING (MCP-LIKE GROUNDING) ---
                            payload = {
                                "contents": [{"parts": [{"text": prompt}]}],
                                "tools": [{"google_search": {}}] if use_grounding else []
                            }
                            if cached_content:
                                payload["cachedContent"] = cached_content
                            t_cfg = _build_thinking_config(model, effective_thinking_budget)
                            if t_cfg is not None:
                                payload["generationConfig"] = {"thinkingConfig": t_cfg}
                            
                            # TELEMETRY: Log Payload Size
                            payload_size = len(json.dumps(payload))
                            log_event(f"    [TELEMETRY] Attempting Key {current_idx+1} | Model: {model} | Payload: ~{payload_size//4} tokens")
                            
                            request_timeout = 90.0 if use_grounding else 45.0
                            response = await client.post(api_url, json=payload, timeout=request_timeout)
                            if (
                                response.status_code == 400
                                and "thinking" in (response.text or "").lower()
                                and "generationConfig" in payload
                            ):
                                cur_tcfg = payload["generationConfig"].get("thinkingConfig", {})
                                if cur_tcfg.get("thinkingLevel") == "MINIMAL" and "minimal" in (response.text or "").lower():
                                    _MINIMAL_UNSUPPORTED_MODELS.add(model)
                                    payload["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "LOW"}
                                    log_event(f"  [WARN] Model {model} rejected MINIMAL thinkingLevel (HTTP 400); retrying with LOW.")
                                    response = await client.post(api_url, json=payload, timeout=request_timeout)
                                if (
                                    response.status_code == 400
                                    and "thinking" in (response.text or "").lower()
                                    and "generationConfig" in payload
                                ):
                                    NO_THINKING_CONFIG_MODELS.add(model)
                                    payload.pop("generationConfig", None)
                                    log_event(f"  [WARN] Model {model} rejected thinkingConfig (HTTP 400); retrying without it.")
                                    response = await client.post(api_url, json=payload, timeout=request_timeout)
                            
                            resp_json = {}
                            try: resp_json = response.json()
                            except Exception as e:
                                log_event(f"[WARN] parse Gemini response JSON: {str(e)[:100]}")
                            
                            usage = resp_json.get("usageMetadata", {})
                            grounding_queries = 0
                            if response.status_code == 200 and use_grounding:
                                cands = resp_json.get("candidates") or []
                                if cands and isinstance(cands[0], dict):
                                    gm = cands[0].get("groundingMetadata") or {}
                                    queries = gm.get("webSearchQueries") or []
                                    grounding_queries = len(queries) if isinstance(queries, list) else 0
                                grounding_queries = max(grounding_queries, 1)
                            SESSION_TRACKER.track_call(
                                current_idx,
                                model,
                                response.status_code,
                                usage,
                                role=role,
                                use_grounding=use_grounding,
                                grounding_queries=grounding_queries,
                            )
                            
                            if response.status_code == 200:
                                log_event(
                                    f"    [AI] Success: Key {current_idx+1} | Model: {model} | Role: {role} | "
                                    f"Tokens: P={usage.get('promptTokenCount',0)} C={usage.get('candidatesTokenCount',0)} T={usage.get('thoughtsTokenCount',0)}"
                                )
                                CURRENT_KEY_INDEX = current_idx
                                if isinstance(resp_json.get("candidates"), list) and resp_json["candidates"]:
                                    text_resp = _extract_candidate_text(resp_json)
                                    if response_format == "json":
                                        match = re.search(r'\{.*\}|\[.*\]', text_resp, re.DOTALL)
                                        if match:
                                            try:
                                                data = json.loads(match.group(0))
                                                return data
                                            except Exception as e:
                                                log_event(f"[WARN] parse Gemini content JSON for model {model}: {str(e)[:100]}")
                                        
                                        # QUALITY UPGRADE: If flash failed parsing, don't give up on the key, try a Pro/Frontier model
                                        if is_flash_model(model) and any(is_pro_frontier_model(m) for m in candidate_models):
                                            diagnostics.add_attempt(model, 200, "Flash JSON error - Upgrading to Pro/Frontier...")
                                            continue 
                                            
                                        diagnostics.add_attempt(model, 200, "JSON not found")
                                        THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + 60
                                        continue 
                                    return text_resp
                                diagnostics.add_attempt(model, 200, "No candidates")
                                THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + 60
                                continue 
                                
                            elif response.status_code == 429:
                                consecutive_429s += 1
                                
                                # TELEMETRY: Log Exact Rejection Reason
                                log_event(f"    [TELEMETRY] 429 Details: {response.text[:200]}")

                                if _is_spend_cap_429(response.text):
                                    EXHAUSTED_SPEND_CAP_KEYS.add(current_idx)
                                    log_event(f"  [🚨] HARD SPEND CAP on Key {current_idx+1} (`{model}`): skipping remaining models on this key (no backoff).")
                                    break
                                
                                # 2. ADAPTIVE TIERING: Mark this specific model as throttled
                                throttle_duration = 30 if is_pro_frontier_model(model) else 15
                                THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + throttle_duration
                                
                                # 3. GLOBAL THROTTLING: Slow down entire engine
                                GLOBAL_COOLDOWN_UNTIL = time.time() + 3.0 
                                
                                wait = min(60.0, base_wait_time * (1.8 ** (consecutive_429s - 1)) + random.uniform(1.0, 2.0))
                                log_event(f"  [!] API 429 on `{model}` (Key {current_idx+1}). Tiering down & backing off {wait:.1f}s...")
                                await asyncio.sleep(wait)
                                
                                # Continue to next model in current key (likely Flash)
                                continue 
                                
                            elif response.status_code == 404 or (
                                response.status_code == 400
                                and any(tok in (response.text or "").lower() for tok in ("no longer available", "deprecated"))
                            ):
                                THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + 86400
                                diagnostics.add_attempt(model, response.status_code, "Unavailable/Deprecated")
                                continue 
                            elif response.status_code in [500, 503, 504]:
                                log_event(f"    [TELEMETRY] Server Error {response.status_code} on `{model}`: {response.text[:200]}")
                                THROTTLED_MODELS[f"global_{model}"] = time.time() + 600
                                diagnostics.add_attempt(model, response.status_code, "Server Error")
                                continue 
                            else:
                                log_event(f"    [TELEMETRY] Unknown Error {response.status_code}: {response.text[:200]}")
                                THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + 120
                                diagnostics.add_attempt(model, response.status_code, "API Error", response.text)
                                continue 
                                
                        except httpx.TimeoutException as e:
                            log_event(f"    [TELEMETRY] Timeout during request on `{model}` ({request_timeout}s): {type(e).__name__}")
                            SESSION_TRACKER.track_call(current_idx, model, 0, {}, role=role, use_grounding=use_grounding)
                            THROTTLED_MODELS[f"{current_idx}_{model}"] = time.time() + 20
                            diagnostics.add_attempt(model, 0, f"Timeout: {type(e).__name__}")
                            continue
                        except Exception as e:
                            log_event(f"    [TELEMETRY] Exception during request on `{model}`: {type(e).__name__} - {e}")
                            SESSION_TRACKER.track_call(current_idx, model, 0, {}, role=role, use_grounding=use_grounding)
                            THROTTLED_MODELS[f"global_{model}"] = time.time() + 120
                            diagnostics.add_attempt(model, 0, str(e))
                            continue

            if total_keys > 0 and all(i in EXHAUSTED_SPEND_CAP_KEYS for i in range(total_keys)):
                import sys
                log_event("  [🚨] CIRCUIT BREAKER TRIPPED: All configured Gemini API keys exceeded their monthly spending cap. Emitting exit code 42.")
                sys.exit(42)

            if attempt_round < max_retries:
                wait_round = base_wait_time * (2 ** attempt_round)
                log_event(f"  [!] Exhausted tier options in round {attempt_round+1}. Cooling down {wait_round}s...")
                await asyncio.sleep(wait_round)

    log_event("  [!] QUOTA EXHAUSTED: All keys and models rate-limited. Triggering Tenacity backoff...")
    raise GeminiQuotaExhausted(f"Critical Gemini failure after adaptive tiering.\n{diagnostics.get_report()}")

async def fetch_youtube_metadata(url: str) -> Optional[Dict]:
    """
    Fetches high-fidelity basic metadata (title, description) from a YouTube page.
    Prioritizes Official YouTube Data API v3 if YOUTUBE_API_KEY is available.
    Fallbacks to yt-dlp and eventually standard fetch.
    """
    from src.config import YOUTUBE_API_KEY
    
    # Handle Playlist URLs (playlist?list=... or embed/videoseries?list=...)
    if "list=" in url and "v=" not in url and "youtu.be/" not in url and "/shorts/" not in url:
        pl_id = url.split("list=")[-1].split("&")[0].split("#")[0]
        if YOUTUBE_API_KEY and pl_id:
            try:
                api_url = f"https://www.googleapis.com/youtube/v3/playlists?part=snippet&id={pl_id}&key={YOUTUBE_API_KEY}"
                async with httpx.AsyncClient() as client:
                    resp = await client.get(api_url, timeout=10.0)
                    if resp.status_code == 200:
                        data = resp.json()
                        if data.get("items"):
                            snippet = data["items"][0]["snippet"]
                            log_event(f"    [YT-API] Playlist success for {pl_id}: {snippet.get('title')}")
                            return {
                                "raw_title": snippet.get("title", "").strip(),
                                "raw_description": snippet.get("description", "").strip()[:3000]
                            }
            except Exception as e:
                log_event(f"    [YT-API] Playlist failed for {pl_id}: {e}")
        # Fallback: scrape playlistMetadataRenderer from youtube.com/playlist?list=...
        if pl_id:
            try:
                cookies = {"CONSENT": "YES+cb.20210328-17-p0.en+FX+410", "SOCS": "CAISHAgBEhJnd3NfMjAyMzA4MTAtMF9SQzIaAmVuIAEaBgiAo_CmBg"}
                headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
                async with httpx.AsyncClient(cookies=cookies, headers=headers, follow_redirects=True, timeout=15.0) as client:
                    resp = await client.get(f"https://www.youtube.com/playlist?list={pl_id}")
                    if resp.status_code == 200:
                        m = re.search(r"var ytInitialData = (\{.*?\});</script>", resp.text)
                        if m:
                            yt_data = json.loads(m.group(1))
                            pl_meta = {}
                            def _walk_pl_meta(o):
                                if isinstance(o, dict):
                                    if "playlistMetadataRenderer" in o:
                                        pmr = o["playlistMetadataRenderer"]
                                        pl_meta["title"] = pmr.get("title", "").strip()
                                        pl_meta["desc"] = pmr.get("description", "").strip()
                                    for v in o.values():
                                        _walk_pl_meta(v)
                                elif isinstance(o, list):
                                    for i in o:
                                        _walk_pl_meta(i)
                            _walk_pl_meta(yt_data)
                            if pl_meta.get("title"):
                                return {
                                    "raw_title": pl_meta["title"],
                                    "raw_description": pl_meta.get("desc", "")[:3000]
                                }
            except Exception as e:
                log_event(f"    [!] Playlist scrape failed for {pl_id}: {e}")
        return None

    # Extract Video ID
    vid = None
    if "/embed/" in url: vid = url.split("/embed/")[-1].split("?")[0].split("/")[0]
    elif "/shorts/" in url: vid = url.split("/shorts/")[-1].split("?")[0].split("/")[0]
    elif "youtu.be/" in url: vid = url.split("youtu.be/")[-1].split("?")[0].split("/")[0]
    elif "v=" in url: vid = url.split("v=")[-1].split("&")[0]
    
    if not vid: return None

    # STRATEGY 1: Official YouTube Data API v3 (Guaranteed success)
    if YOUTUBE_API_KEY:
        try:
            api_url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={vid}&key={YOUTUBE_API_KEY}"
            async with httpx.AsyncClient() as client:
                resp = await client.get(api_url, timeout=10.0)
                if resp.status_code == 200:
                    data = resp.json()
                    if data.get("items"):
                        snippet = data["items"][0]["snippet"]
                        log_event(f"    [YT-API] Success for {vid}: {snippet.get('title')}")
                        return {
                            "raw_title": snippet.get("title", "").strip(),
                            "raw_description": snippet.get("description", "").strip()[:3000]
                        }
        except Exception as e:
            log_event(f"    [YT-API] Failed for {vid}: {e}")

    # STRATEGY 2: Robust Extraction (yt-dlp)
    try:
        import yt_dlp
        from youtube_transcript_api import YouTubeTranscriptApi
        
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'force_generic_extractor': False,
            'no_warnings': True,
            'extractor_args': {
                'youtube': {
                    'player_client': ['android', 'web_embedded'],
                    'skip': ['dash', 'hls']
                }
            }
        }

        # Extract basic info
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'YouTube Video')
            description = info.get('description', '')

        # Attempt to get transcript
        transcript_text = ""
        try:
            transcript = YouTubeTranscriptApi.get_transcript(vid, languages=['en', 'es'])
            transcript_text = " ".join([t['text'] for t in transcript[:100]])
        except Exception as e:
            log_event(f"[WARN] fetch YouTube transcript for {vid}: {str(e)[:100]}")

        full_description = f"{description}\n\n[Transcript Snippet]: {transcript_text}" if transcript_text else description

        return {
            "raw_title": title.strip(),
            "raw_description": full_description.strip()[:3000]
        }
    except Exception as e:
        log_event(f"    [!] Robust fetch failed for {url}: {e}")
        return None
