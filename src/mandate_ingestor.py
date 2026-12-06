import os
import re
import yaml
import json
from src.logger import log_event

GEMINI_MD_PATH = "GEMINI.md"
PROMPTS_DIR = "src/ai_prompts"
MANDATES_JSON = os.path.join(PROMPTS_DIR, "system_mandates.json")

class MandateIngestor:
    """
    Transforms GEMINI.md natural language mandates into structured system instructions 
    consumable by Python scripts. This creates a direct bridge between documentation and AI behavior.
    """
    def __init__(self):
        os.makedirs(PROMPTS_DIR, exist_ok=True)

    def extract_mandates(self) -> dict:
        if not os.path.exists(GEMINI_MD_PATH): return {}
        
        content = open(GEMINI_MD_PATH, "r").read()
        # Extract the Core Mandates section
        mandates_section = re.search(r'## 🧠 Core Mandates\n(.*?)\n##', content, re.DOTALL)
        if not mandates_section: return {}

        # Extract individual numbered mandates
        mandates = re.findall(r'(\d+)\.\s+\*\*(.*?)\*\*:\s*(.*?)(?=\n\d+\.|\n\n|\Z)', mandates_section.group(1), re.DOTALL)
        
        structured = {}
        for num, title, desc in mandates:
            structured[num] = {
                "title": title.strip(),
                "instruction": desc.strip().replace("\n    - ", " ").replace("\n", " ")
            }
        
        # Extract Architecture mandates (27 & 28 are critical for V2)
        architecture_mandates = re.findall(r'(\d+)\.\s+\*\*(.*?)\*\*:\s*(.*?)(?=\n\d+\.|\n\n|\Z)', content, re.DOTALL)
        for num, title, desc in architecture_mandates:
            if int(num) >= 20: # Specialized metadata/architecture rules
                structured[num] = {
                    "title": title.strip(),
                    "instruction": desc.strip().replace("\n    - ", " ").replace("\n", " ")
                }

        return structured

    def save_system_instructions(self):
        mandates = self.extract_mandates()
        if not mandates:
            log_event("[!] No mandates found in GEMINI.md to ingest.")
            return

        # Create a consolidated system prompt snippet
        system_snippet = "NUBENETES SYSTEM MANDATES:\n"
        for num, data in sorted(mandates.items(), key=lambda x: int(x[0])):
            system_snippet += f"- [{num}] {data['title']}: {data['instruction']}\n"

        with open(MANDATES_JSON, "w") as f:
            json.dump({"system_snippet": system_snippet, "raw_mandates": mandates}, f, indent=2)
        
        log_event(f"[OK] Ingested {len(mandates)} mandates from GEMINI.md into {MANDATES_JSON}")

SCORING_MANDATE_IDS = ("3", "4", "10", "16", "17", "35", "36", "37")

_COMPACT_FALLBACK_MANDATES = (
    "NUBENETES SCORING MANDATES:\n"
    "- [3] MVQ: Penalize GitHub/GitLab repos with >4 years of inactivity.\n"
    "- [4] Style Guide: 2-5 sentence high-density O'Reilly summaries (architectural value, features, significance); no clickbait.\n"
    "- [10] Linguistic Diversity: Professional English summaries for V2; preserve native language for localized V1; tag non-English content.\n"
    "- [16] Elite Selection: Deprioritize stale (>4y) low-star (<30) repos from V2 Elite.\n"
    "- [17] Chronology: Extract publication year (YYYY or N/A) and deliver neutral 2026 Cloud Architect value.\n"
    "- [35] URL Precision: Reject generic landing redirects and preserve specific technical deep-links.\n"
    "- [36] Reputation Filter: Flag unstable, abandoned, or vaporware tools with reputation_penalty.\n"
    "- [37] License Compliance: Favor permissive OSS licenses (MIT, Apache-2.0, BSD); penalize restrictive/BSL/SSPL.\n"
)


def get_system_mandates() -> str:
    """Helper for other scripts to load the current mandates."""
    if os.path.exists(MANDATES_JSON):
        try:
            return json.load(open(MANDATES_JSON, "r")).get("system_snippet", "")
        except Exception as e:
            log_event(f"[WARN] Failed to load system mandates: {str(e)[:100]}")
            return ""
    return ""


def get_scoring_mandates(max_chars_per_mandate: int = 220) -> str:
    """Return a compact subset of evaluation mandates (~400 tokens vs ~8.8k) for scoring/debate prompts."""
    if os.path.exists(MANDATES_JSON):
        try:
            raw = json.load(open(MANDATES_JSON, "r")).get("raw_mandates", {})
            lines = ["NUBENETES SCORING MANDATES:"]
            for mid in SCORING_MANDATE_IDS:
                entry = raw.get(mid)
                if not entry:
                    continue
                title = str(entry.get("title", "")).strip()
                instr = re.sub(r"\s+", " ", str(entry.get("instruction", ""))).strip()
                if len(instr) > max_chars_per_mandate:
                    instr = instr[: max_chars_per_mandate - 3].rstrip() + "..."
                lines.append(f"- [{mid}] {title}: {instr}")
            if len(lines) > 1:
                return "\n".join(lines) + "\n"
        except Exception as e:
            log_event(f"[WARN] Failed to load compact scoring mandates: {str(e)[:100]}")
    return _COMPACT_FALLBACK_MANDATES

if __name__ == "__main__":
    ingestor = MandateIngestor()
    ingestor.save_system_instructions()
