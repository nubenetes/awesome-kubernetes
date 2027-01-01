import asyncio
import json
import os
import re
import httpx
import yaml
import hashlib
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from src.config import GH_TOKEN, TARGET_REPO, GEMINI_API_KEY, NUBENETES_CATEGORIES, MADRID_TZ, INVENTORY_DIR
from src.gitops_manager import RepositoryController
from src.gemini_utils import (
    call_gemini_with_retry,
    normalize_url,
    clean_toc_text,
    fetch_youtube_metadata,
    run_gemini_batch_job,
    SESSION_TRACKER,
    GeminiBudgetExceeded,
)
from src.logger import log_event

# Configuration
V1_DIR = "docs"

def get_best_category_match(suggested: str) -> str:
    if not suggested: return "uncategorized"
    suggested = suggested.lower().strip()
    for cat in NUBENETES_CATEGORIES:
        if suggested in cat or cat in suggested: return cat
    return "uncategorized"

async def _get_github_activity(url: str) -> Dict:
    match = re.search(r'github\.com/([^/]+/[^/]+)', url)
    if not match: return {}
    repo = match.group(1).split('#')[0].split('?')[0].rstrip('/')
    if repo.endswith(".git"):
        repo = repo[:-4]
    api_url = f"https://api.github.com/repos/{repo}"
    headers = {"Authorization": f"token {GH_TOKEN}"} if GH_TOKEN else {}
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
                    "gh_license": lic_id,
                }
    except Exception as e:
        log_event(f"[WARN] fetch GitHub activity for {url}: {str(e)[:100]}")
    return {}

async def _deep_fetch_content(url: str) -> Tuple[str, Dict]:
    # MANDATE 25: Special handling for YouTube
    if "youtube.com" in url or "youtu.be" in url:
        log_event(f"    [YT] Detected YouTube link: {url}. Fetching native metadata...")
        meta = await fetch_youtube_metadata(url)
        if meta:
            # Combine title and description to feed the AI
            content = f"TITLE: {meta['raw_title']}\nDESCRIPTION: {meta['raw_description']}"
            return content, {"og_image": f"https://img.youtube.com/vi/{url.split('v=')[-1].split('&')[0]}/maxresdefault.jpg" if "v=" in url else ""}

    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=15.0) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                # Basic metadata extraction
                og_image = ""
                img_match = re.search(r'meta property="og:image" content="(.*?)"', resp.text)
                if img_match: og_image = img_match.group(1)
                return resp.text, {"og_image": og_image}
    except Exception as e:
        log_event(f"[WARN] deep fetch content for {url}: {str(e)[:100]}")
    return "", {}

async def _triage_assets_fast(assets: List[Dict]) -> Tuple[List[Dict], Dict[str, Dict]]:
    """Stage-1 ultra-cheap/free triage on Title+URL+snippet (before HTML download & deep curation)."""
    kept: List[Dict] = []
    filtered_map: Dict[str, Dict] = {}
    to_triage: List[Dict] = []

    for asset in assets:
        if "nubenetes" in str(asset.get("source_type", "")).lower():
            kept.append(asset)
        else:
            to_triage.append(asset)

    if not to_triage:
        return kept, filtered_map

    TRIAGE_BATCH_SIZE = 50
    for start in range(0, len(to_triage), TRIAGE_BATCH_SIZE):
        if SESSION_TRACKER.is_budget_exceeded():
            kept.extend(to_triage[start:])
            break
        batch = to_triage[start : start + TRIAGE_BATCH_SIZE]
        items_text = "\n".join(
            f"{idx}. {str(a.get('title') or 'Untitled')[:120]} | {a['url']} | {str(a.get('text') or a.get('context') or '')[:200].replace(chr(10), ' ')}"
            for idx, a in enumerate(batch)
        )
        prompt = (
            "You are a Cloud Native & AI Infrastructure Triage Gatekeeper (2026).\n"
            "Decide which candidate resources warrant deep curation (impact >= 80 potential).\n"
            "KEEP genuine engineering deep-dives, Kubernetes/OpenShift/eBPF/IaC/FinOps/Security/AI Infrastructure tools, benchmarks, or architectural guides.\n"
            "DROP corporate press releases, generic marketing announcements, hiring posts, weekly roundups, minor patch releases, and off-topic general news.\n"
            'Respond ONLY JSON list: [{"idx": int, "keep": bool, "reason": "short reason"}]\n\n'
            f"CANDIDATES:\n{items_text}"
        )
        try:
            verdicts = await call_gemini_with_retry(
                prompt,
                response_format="json",
                prefer_flash=True,
                prefer_lite=True,
                use_grounding=False,
                allow_free_tier=True,
                role="Triage-Lite",
            )
            if not isinstance(verdicts, list):
                kept.extend(batch)
                continue
            verdict_by_idx = {
                int(v["idx"]): v for v in verdicts if isinstance(v, dict) and str(v.get("idx", "")).lstrip("-").isdigit()
            }
            for idx, asset in enumerate(batch):
                v = verdict_by_idx.get(idx)
                if v is None or v.get("keep", True):
                    kept.append(asset)
                else:
                    filtered_map[asset["url"]] = {
                        "status": "FILTERED",
                        "reason": f"Stage-1 Triage: {str(v.get('reason') or 'Low engineering signal')[:80]}",
                        "impact_score": 0,
                    }
        except GeminiBudgetExceeded:
            raise
        except Exception as e:
            log_event(f"[WARN] Stage-1 triage failed ({str(e)[:80]}); failing open for batch.")
            kept.extend(batch)

    return kept, filtered_map


async def evaluate_extracted_assets(raw_assets: List[Dict]) -> Dict[str, Dict]:
    evaluations = {}
    curator = AgenticCurator()
    to_evaluate = []
    
    # Mandate 2: Load Blacklist
    memory_file = "src/memory/health_learning.json"
    domain_blacklist = set()
    if os.path.exists(memory_file):
        try:
            memory_data = json.load(open(memory_file, "r"))
            domain_blacklist = set(memory_data.get("blacklisted_domains", []))
        except Exception as e:
            log_event(f"[WARN] load blacklist from health_learning.json: {str(e)[:100]}")

    # 1. Pre-filter
    for asset in raw_assets:
        url = asset["url"]
        norm_url = normalize_url(url)
        if any(domain in url.lower() for domain in domain_blacklist):
            evaluations[url] = {"status": "FILTERED", "reason": "Blacklisted"}
            continue
        if norm_url in curator.inventory:
            cached = curator.inventory[norm_url]
            if cached.get("status") == "review_required":
                evaluations[url] = {**cached, "status": "REVIEW_PENDING"}
                continue
            if cached.get("title") and cached.get("hierarchy"):
                SESSION_TRACKER.track_cache_hit(est_tokens=2200)
                evaluations[url] = {**cached, "status": "INCLUDED"}
                continue
        to_evaluate.append(asset)

    if not to_evaluate: return evaluations

    if os.getenv("CURATION_TWO_STAGE_TRIAGE", "true").lower() == "true":
        before_triage = len(to_evaluate)
        to_evaluate, triage_filtered = await _triage_assets_fast(to_evaluate)
        if triage_filtered:
            from src.inventory_manager import update_inventory_entry
            now_ts = datetime.now().timestamp()
            for u, info in triage_filtered.items():
                evaluations[u] = info
                update_inventory_entry(curator.inventory, normalize_url(u), {"status": "FILTERED", "score": 0, "last_checked": now_ts})
            curator._save_inventory()
        log_event(
            f"[TRIAGE] Kept {len(to_evaluate)}/{before_triage} candidates for Stage-2 deep curation "
            f"(dropped {len(triage_filtered)})."
        )
        if not to_evaluate:
            return evaluations

    # 2. SMART BATCHING WITH REPUTATION FILTER (Mandate 32)
    BATCH_SIZE = 20
    curator_grounding = os.getenv("CURATOR_USE_GROUNDING", "false").lower() == "true"
    enable_debate = os.getenv("ENABLE_DEBATE", "false").lower() == "true"
    use_batch_api = (
        os.getenv("GEMINI_USE_BATCH_API", "false").lower() == "true"
        and not curator_grounding
    )
    from src.mandate_ingestor import get_scoring_mandates
    dynamic_mandates = get_scoring_mandates()

    async def _build_batch_prompt(batch):
        batch_data = []
        for asset in batch:
            web_content, rich_meta = await _deep_fetch_content(asset["url"])
            c_hash = hashlib.sha256(web_content.encode()).hexdigest() if web_content else "N/A"
            gh_meta = await _get_github_activity(asset["url"]) if "github.com" in asset["url"] else {}
            
            mvq_penalty = False
            pushed = gh_meta.get("gh_pushed")
            if pushed and str(pushed).strip().upper() not in ("N/A", "NONE"):
                try:
                    ld = datetime.fromisoformat(str(pushed).replace("Z", "+00:00"))
                    if (datetime.now(ld.tzinfo) - ld).days > (365 * 4): mvq_penalty = True
                except Exception as e:
                    log_event(f"[WARN] MVQ penalty date parse for {asset['url']}: {str(e)[:100]}")
            
            batch_data.append({
                "asset": asset, "content": web_content[:1500], "hash": c_hash, 
                "mvq_penalty": mvq_penalty, "gh_meta": gh_meta, "rich_meta": rich_meta
            })

        reputation_instr = (
            "- Perform a real-time web search for each resource.\n"
            if curator_grounding
            else "- Evaluate reputation and maturity from the fetched page content, GitHub activity, and technical context.\n"
        )
        prompt = (
            "You act as a Senior Technical Librarian in 2026.\n" + dynamic_mandates +
            "Analyze these resources and provide high-density metadata.\n"
            "PHASE 1: SOCIAL PROOF & REPUTATION (Mandate 32)\n"
            f"{reputation_instr}"
            "- If the community (Reddit, Hacker News) reports the tool as 'unstable', 'abandoned', or 'vaporware', set reputation_penalty: true.\n"
            "PHASE 2: LINGUISTIC DIVERSITY & CLASSIFICATION\n"
            "- Calculate 'impact_score' (0-100) based on architectural value, innovation, and technical depth (>= 80 is required for inclusion). Prioritize Public Cloud & Enterprise AI Platforms (Azure AI Foundry, Amazon Bedrock & AgentCore, Google Cloud Vertex AI & ADK, Red Hat OpenShift AI, IBM watsonx, Databricks Mosaic AI), AI Knowledge & Retrieval architectures (RAG, Open Knowledge Format / OKF, LLM Wikis, GraphRAG, LightRAG, vectorless reasoning RAG / PageIndex, Cache-Augmented Generation / CAG, Contextual Retrieval, persistent agent memory like Mem0/Graphiti/Letta/Cognee, vector databases), Red Hat OpenShift 5 (OCP 5, OpenShift Lightspeed agentic ops, MCP, OLM v1, HyperShift, OpenShift Virtualization 5, OKD 5), and Kubernetes-native AI/GPU operators.\n"
            f"- Assign a 'primary_category' strictly from this list: {', '.join(NUBENETES_CATEGORIES)}\n"
            "- For RAG, Open Knowledge Format (OKF), LLM Wikis, GraphRAG, LightRAG, PageIndex / vectorless retrieval, Cache-Augmented Generation (CAG), Contextual Retrieval, vector databases (Qdrant, Weaviate, Milvus, pgvector, Chroma), RAG evaluation (Ragas), or persistent AI agent memory (Mem0, Graphiti, Letta, Cognee), assign primary_category 'ai-rag-okf'.\n"
            "- For AI Engineering career roadmaps, job-market skill benchmarks (Stanford AI Index, PwC AI Jobs Barometer, GitHub Octoverse, Stack Overflow Survey), or general 2026 AI Engineering stack overviews, assign primary_category 'ai-engineering'. Route specialized AI Engineering resources to their pillar child pages: 'ai-eng-core-stack' (PyTorch, PEFT/LoRA, FastAPI/Pydantic Python AI, prompting), 'ai-eng-app-frameworks' (LangChain, LangGraph, PydanticAI, Vercel AI SDK), 'ai-eng-prod-evals' (Promptfoo, DeepEval, Arize Phoenix, LangSmith, LLM evals/observability), or 'ai-eng-infra-cloud' (vLLM, SGLang, LiteLLM, AI Docker/K8s serving).\n"
            "- For Forward Deployed Engineering (FDE) roles, embedded delivery playbooks, field engineering roadmaps, upstream productization loops, or AI-assisted cloud field agents (such as azure-fde), assign primary_category 'forward-deployed-engineering' and include the [FDE] tag.\n"
            "- For open-source agent harnesses, portable SKILL.md agent skills, local code/decision memory graphs, and agent context-compression or model-routing tools, assign primary_category 'agentic-ai-stack'.\n"
            "- For Databricks platform updates, Unity Catalog, Delta Lake/UniForm, Photon, Lakeflow/DLT, Databricks Asset Bundles (DABs), databricks/databricks Terraform provider, or Mosaic AI/MLflow enterprise lakehouse features, assign primary_category 'databricks'.\n"
            "- For Snowflake AI Data Cloud, Virtual Warehouses, native Apache Iceberg tables, Apache Polaris/Horizon Catalog, Snowpark Container Services (SPCS), Cortex AI, Snowflake MCP Server, snow CLI, or snowflakedb/snowflake Terraform provider resources, assign primary_category 'snowflake'.\n"
            "- For vendor-neutral cloud data platforms and open lakehouse ecosystems (Apache Iceberg, Apache Hudi, ClickHouse, Trino, StarRocks, Apache Doris, DuckDB, dbt, SQLMesh, Dagster, Kubeflow Spark Operator, Microsoft Fabric, BigQuery, Redshift/S3 Tables), assign primary_category 'lakehouse-data-platforms'.\n"
            "- For Nutanix Cloud Platform (AHV hypervisor, AOS storage, Prism Central, Flow SDN, Nutanix Move, Nutanix Cloud Clusters NC2, Nutanix Kubernetes Platform NKP, CAPX/CAREN, Nutanix CSI, NDB, NAI, or ntnx-api-mcp-server), assign primary_category 'nutanix' and include the [NUTANIX] and [VIRTUALIZATION] tags.\n"
            "- For VMware vSphere 8 EOGS, Broadcom VCF alternatives, OpenShift Virtualization, KubeVirt, Konveyor Forklift / MTV, Migration Planner, Harvester HCI, Proxmox VE ESXi migration, or VM-to-Kubernetes modernization strategies, assign primary_category 'vmware-exit-virtualization' and include the [VIRTUALIZATION] tag.\n"
            "- For core OpenShift 5 / OCP 5 / OpenShift Lightspeed / OLM v1 / HyperShift / OKD 5 / MicroShift 5 / RHCOS 10 platform resources, assign primary_category 'ocp5' (reserve 'ocp4' strictly for OCP 4.x legacy content).\n"
            "- If none fit well, use 'uncategorized' and propose a better one in 'suggested_new_category'.\n"
            "- Identify TECHNICAL_HIERARCHY: List (max 10 strings) Area > Topic > Subtopics.\n"
            "PHASE 3: HIGH-DENSITY TECHNICAL SUMMARIES (Mandate 4)\n"
            "- Provide an 'en_summary' that is technical, professional and dense.\n"
            "- Include architectural value, key features, and technical significance. Style: O'Reilly technical.\n"
            "- Format: Use paragraphs and bullet points if necessary. Aim for 2-5 sentences of depth.\n"
            "PHASE 4: MULTI-DIMENSIONAL TAGGING\n"
            "- Assign tags. You MUST include:\n"
            "  1. 1 to 2 maturity tags from: [DE FACTO STANDARD], [ENTERPRISE-STABLE], [EMERGING], [GUIDE], [CASE STUDY], [COMMUNITY-TOOL], [LEGACY].\n"
            "  2. Fine-grained technical/architectural tags from the content (e.g., [EBPF], [WASM], [GITOPS], [IAC], [SERVICE-MESH], [SERVERLESS], [MLOPS], [CLOUD-AI], [GPU], [LLM], [MCP], [FDE], [AI], [DB]). Keep them uppercase and wrapped in brackets.\n"
            "PHASE 5: COMPANY & GEO CLASSIFICATION\n"
            "- Identify 'company': The company/organization that authored or is the primary subject (e.g., 'Google', 'Netflix', 'CNCF', 'Independent').\n"
            "- Identify 'geo_region': The HQ region of that company. Use one of: 'americas', 'europe', 'spain', 'asia_pacific', 'global'.\n"
            "Respond ONLY JSON list: [{\"url\": \"...\", \"impact_score\": int, \"reputation_penalty\": bool, \"reputation_summary\": \"...\", \"pub_date\": \"YYYY-MM-DD\", \"primary_category\": \"...\", \"suggested_new_category\": \"...\", \"title\": \"...\", \"desc\": \"...\", \"en_summary\": \"High-density summary...\", \"language\": \"...\", \"type\": \"...\", \"level\": \"...\", \"technical_hierarchy\": [...], \"tags\": [...], \"is_microservice\": bool, \"company\": \"...\", \"geo_region\": \"...\"}, ...]\n\n"
            "RESOURCES:\n" + "\n".join([f"- {d['asset']['url']}: (MVQ Penalty: {d['mvq_penalty']}) {d['content']}" for d in batch_data])
        )
        return batch_data, prompt

    async def _apply_curator_results(batch_data, results):
        if not isinstance(results, list):
            return
        res_map = {normalize_url(r.get("url", "")): r for r in results}
        for d in batch_data:
            url = d["asset"]["url"]
            norm_url = normalize_url(url)
            data = res_map.get(norm_url)
            if not data:
                # Fallback 1: Case-insensitive match on normalized url
                for r in results:
                    if normalize_url(r.get("url", "")).lower() == norm_url.lower():
                        data = r
                        break
            if not data:
                # Fallback 2: Check if domain and path suffix match (handling protocol/www differences)
                from urllib.parse import urlparse
                p_url = urlparse(url)
                for r in results:
                    r_url = r.get("url", "")
                    p_r = urlparse(r_url)
                    if p_url.netloc.replace("www.", "") == p_r.netloc.replace("www.", "") and p_url.path.rstrip("/") == p_r.path.rstrip("/"):
                        data = r
                        break
            
            if not data: continue
            score = data.get("impact_score", 50)
            if data.get("reputation_penalty"):
                log_event(f"  [!] REPUTATION ALERT: {data['title']} flagged.")
                score = max(score - 30, 10)
            
            # Consensus Debate Protocol trigger (opt-in via ENABLE_DEBATE=true) for borderline scores around 80
            final_tags = data.get("tags", [])
            refined_summary = data.get("en_summary", data["desc"])
            
            if enable_debate and 76 <= score <= 84 and not SESSION_TRACKER.is_budget_exceeded():
                from src.v2_debate import run_debate_protocol
                temp_item = {
                    "title": data["title"],
                    "url": url,
                    "description": data["desc"],
                    "ai_summary": refined_summary,
                    "tags": final_tags,
                    "impact_score": score
                }
                score, final_tags, refined_summary, debate_data = await run_debate_protocol(temp_item, is_new_link=True)
            
            primary_cat = get_best_category_match(data.get("primary_category"))
            is_primary = "nubenetes" in d["asset"].get("source_type", "Social").lower()
            if score >= (5 if is_primary else 80) and primary_cat:
                eval_data = {
                    "title": data["title"], "description": data["desc"], "ai_summary": refined_summary,
                    "language": data.get("language", "English"), "resource_type": data.get("type", "Reference"),
                    "complexity": data.get("level", "Intermediate"), "hierarchy": data.get("technical_hierarchy", ["General"]),
                    "tags": final_tags, "is_microservice": data.get("is_microservice", False), "year": str(data.get("pub_date") or "N/A")[:4],
                    "stars": min(max(score // 20, 0), 5), "impact_score": score, "content_hash": d["hash"],
                    "reputation_status": "Vetted" if not data.get("reputation_penalty") else "Suspicious",
                    "reputation_summary": data.get("reputation_summary", ""),
                    "source_provenance": d["asset"].get("source_type", "Social"), "social_preview_url": d["rich_meta"].get("og_image", ""),
                    "company": data.get("company", ""), "geo_region": data.get("geo_region", ""),
                    "category": primary_cat, "status": "online", "last_checked": datetime.now().timestamp(),
                    "discovered_at": datetime.now(MADRID_TZ).isoformat(),
                    "last_ai_eval": datetime.now(MADRID_TZ).isoformat(),
                    "suggested_new_category": data.get("suggested_new_category", ""),
                    "addition_method": {
                        "rss": "rss_ingestion", "GitHub Trending": "github_trending",
                        "Twitter": "twitter_ingestion", "nubenetes": "manual"
                    }.get(d["asset"].get("source_type", ""), "automatic"),
                    **d["gh_meta"]
                }
                if "youtube.com" in url or "youtu.be" in url:
                    title_desc = f"{data['title']} {data['desc']}".lower()
                    keywords = ["agent", "mcp", "rag", "okf", "open knowledge format", "graphrag", "lightrag", "pageindex", "cache-augmented", "mem0", "graphiti", "letta", "cognee", "qdrant", "weaviate", "pgvector", "foundry", "bedrock", "vertex", "sagemaker", "watsonx", "kaito", "kserve", "vllm", "terraform", "avm", "azure", "finops", "ebpf", "istio", "openshift", "ocp5", "ocp 5", "hypershift", "lightspeed", "kubevirt", "okd", "argocd", "gitops", "devops", "kubernetes", "sre", "mlops", "copilot", "gemini", "claude", "openai", "autogen", "crewai"]
                    if is_primary or any(k in title_desc for k in keywords):
                        eval_data["is_featured_video"] = True
                        eval_data["is_enriched"] = False
                        if is_primary:
                            eval_data["company"] = "Nubenetes"
                from src.inventory_manager import update_inventory_entry
                update_inventory_entry(curator.inventory, norm_url, eval_data)
                evaluations[url] = {**eval_data, "status": "INCLUDED"}
            else:
                evaluations[url] = {"status": "FILTERED"}
                from src.inventory_manager import update_inventory_entry
                update_inventory_entry(curator.inventory, norm_url, {"status": "FILTERED", "score": score, "last_checked": datetime.now().timestamp()})
        curator._save_inventory()

    async def process_sub_batch(batch):
        if SESSION_TRACKER.is_budget_exceeded():
            return
        batch_data, prompt = await _build_batch_prompt(batch)
        try:
            results = await call_gemini_with_retry(
                prompt,
                use_grounding=curator_grounding,
                prefer_flash=True,
                allow_free_tier=not curator_grounding,
                role="Curator",
            )
            await _apply_curator_results(batch_data, results)
        except GeminiBudgetExceeded:
            log_event("  [BUDGET] Stopping Curator batch due to budget cap.")
            curator._save_inventory()
            raise
        except Exception as e: log_event(f"  [!] Batch AI Error: {e}")

    sub_batches = [to_evaluate[i:i+BATCH_SIZE] for i in range(0, len(to_evaluate), BATCH_SIZE)]
    if use_batch_api and len(sub_batches) > 1 and not SESSION_TRACKER.is_budget_exceeded():
        prepared = [await _build_batch_prompt(b) for b in sub_batches]
        batch_results = await run_gemini_batch_job(
            [p for _, p in prepared],
            response_format="json",
            role="Batch-Curator",
        )
        if batch_results is not None:
            for (b_data, _), res in zip(prepared, batch_results):
                await _apply_curator_results(b_data, res)
            return evaluations

    for b in sub_batches:
        if SESSION_TRACKER.is_budget_exceeded():
            break
        await process_sub_batch(b)
            
    return evaluations

class AgenticCurator:
    def __init__(self, load_inv: bool = True):
        self._git_controller = None
        self.docs_dir = "docs"
        self.inventory = self._load_inventory() if load_inv else {}

    @property
    def git_controller(self):
        if self._git_controller is None:
            self._git_controller = RepositoryController(GH_TOKEN, TARGET_REPO)
        return self._git_controller

    def _load_inventory(self) -> Dict:
        from src.inventory_manager import load_inventory
        return load_inventory()

    def _save_inventory(self):
        from src.inventory_manager import save_inventory
        save_inventory(self.inventory)

    async def discover_new_curation_sources(self) -> List[str]:
        """D) Autonomous Discovery: Periodically find new high-trust sources."""
        log_event("[*] Executing Autonomous Source Discovery (Grounding Mode)...")
        prompt = "Identify 5 high-quality Cloud Native or K8s engineering blogs or 'Awesome' repos active in 2026. Return ONLY JSON list of URLs."
        try:
            return await call_gemini_with_retry(prompt, use_grounding=True)
        except Exception as e:
            log_event(f"[WARN] autonomous source discovery: {str(e)[:100]}")
            return []

    async def decide_smart_injection(self, content: str, asset: Dict) -> str:
        # Extract headers from the markdown content
        lines = content.splitlines()
        headers = [line.strip() for line in lines if line.strip().startswith("#")]
        
        # Build prompt for LLM (using Flash for speed/cost/reliability)
        prompt = (
            "You are a Cloud Native Technical Librarian.\n"
            "Given a list of headers in a Markdown document and a new link to curate, "
            "select the most specific header under which the link belongs.\n\n"
            f"HEADERS:\n" + "\n".join(headers) + "\n\n"
            f"NEW LINK:\n"
            f"Title: {asset.get('title')}\n"
            f"URL: {asset.get('url')}\n"
            f"Description: {asset.get('description')}\n\n"
            "Respond ONLY with the exact header from the list (including '#' symbols, e.g. '## Kubernetes Tools').\n"
            "If no existing header matches perfectly, respond with 'NEW_HEADER: ## Proposed Name' (matching the appropriate heading level like ## or ###).\n"
            "If it doesn't fit anywhere and should be appended at the end of the document, respond with 'APPEND'."
        )
        
        selected_header = "APPEND"
        if SESSION_TRACKER.is_budget_exceeded():
            log_event("  [BUDGET] Budget cap reached; skipping LLM heading selection and defaulting to APPEND.")
        else:
            try:
                # Use Lite/Fast tier to minimize heading-classification cost
                ai_res = await call_gemini_with_retry(
                    prompt,
                    response_format="text",
                    prefer_flash=True,
                    prefer_lite=True,
                    allow_free_tier=True,
                    role="General",
                )
                if ai_res:
                    selected_header = ai_res.strip().strip("'\"")
            except GeminiBudgetExceeded:
                log_event("  [BUDGET] LLM injection decision skipped due to budget cap. Defaulting to APPEND.")
                selected_header = "APPEND"
            except Exception as e:
                log_event(f"  [!] LLM injection decision failed: {e}. Defaulting to APPEND.")
                selected_header = "APPEND"

        # Format the link line according to Mandate 17
        year = asset.get("year")
        year_str = str(year).strip() if year is not None else ""
        year_prefix = f"**({year_str})** " if year_str and year_str.lower() not in ("n/a", "none", "null", "unknown", "") else ""
        link_line = f"  - {year_prefix}[{asset['title']}]({asset['url']}) 🌟 - {asset['description']}"

        # Perform programmatic insertion in Python
        if selected_header == "APPEND":
            return content.rstrip() + "\n\n" + link_line + "\n"

        if selected_header.startswith("NEW_HEADER:"):
            new_h = selected_header.split("NEW_HEADER:", 1)[1].strip()
            return content.rstrip() + f"\n\n{new_h}\n{link_line}\n"

        # Else, find the header (exact or fuzzy match) and insert under it
        header_idx = -1
        for idx, line in enumerate(lines):
            if line.strip() == selected_header.strip():
                header_idx = idx
                break

        # Fuzzy match if exact match fails
        if header_idx == -1:
            clean_sel = selected_header.replace("#", "").strip().lower()
            for idx, line in enumerate(lines):
                if line.strip().startswith("#"):
                    clean_line = line.replace("#", "").strip().lower()
                    if clean_line == clean_sel:
                        header_idx = idx
                        selected_header = line
                        break

        if header_idx == -1:
            # Fallback to append if AI proposed header not found in the list
            return content.rstrip() + "\n\n" + link_line + "\n"

        # Insert under selected_header
        # Find the end of this header's section: when we hit a header of the same or higher level
        header_level = len(selected_header) - len(selected_header.lstrip('#'))
        insert_idx = len(lines)
        for idx in range(header_idx + 1, len(lines)):
            line = lines[idx].strip()
            if line.startswith("#"):
                line_level = len(line) - len(line.lstrip('#'))
                if line_level <= header_level:
                    insert_idx = idx
                    break

        # Move insert_idx backward past any trailing blank lines
        while insert_idx > header_idx + 1 and lines[insert_idx - 1].strip() == "":
            insert_idx -= 1

        # MD058: Ensure a blank line separates a preceding Markdown table row from the new bullet
        if insert_idx > 0 and lines[insert_idx - 1].lstrip().startswith("|"):
            lines.insert(insert_idx, "")
            insert_idx += 1

        lines.insert(insert_idx, link_line)
        return "\n".join(lines) + "\n"

    async def apply_semantic_interlinking(self, evaluations: Dict):
        log_event("[*] Applying Semantic Interlinking (Mandate 5)...")
        # Logic implementation for Mandate 5
        pass

    async def suggest_reorganization(self):
        """MANDATE 11 & 32: System Maintenance."""
        log_event("[*] Platinum Maintenance: Syncing Workflow UI (Mandate 11)...")
        try:
            from src.sync_workflow_ui import WorkflowUISync
            WorkflowUISync().sync_ui()
        except Exception as e:
            log_event(f"  [!] UI Sync Error: {e}")

        log_event("[*] Platinum Maintenance: Vaporware Reputation Audit (Mandate 32)...")
        # Identify suspicious tools for further grounding
        suspicious = [u for u, m in self.inventory.items() if m.get("reputation_status") == "Suspicious"]
        if suspicious:
            log_event(f"  [!] Auditing {len(suspicious)} suspicious resources via Grounding...")
            # Detailed grounding logic would go here in a batch

