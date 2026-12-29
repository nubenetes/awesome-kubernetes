import html
import json
import math
import yaml
import os
import re
from datetime import date, datetime
from src.config import MADRID_TZ
from src.logger import log_event

INVENTORY_PATH = "data/inventory.yaml"
PINNED_VIDEOS_PATH = "data/pinned_videos.yaml"
VIDEOS_DIR = "v2-docs/videos"
VIDEO_SPOTLIGHT_START = "<!-- VIDEO_SPOTLIGHT_START -->"
VIDEO_SPOTLIGHT_END = "<!-- VIDEO_SPOTLIGHT_END -->"

PLAYLIST_DATES = {
    "PLXtR-bPJqsng": "Dec 2026",
    "PLWWYjsdvUwVE": "Dec 2026",
    "PLSiV_fcUcoHc": "Dec 2026",
    "PLDUUxWPCUnQs": "Dec 2026",
    "PLYLndwQDYq9I": "Dec 2026",
    "PLfkep3Pg5NfA": "Dec 2026",
    "PLBr9Mb1r_dWM": "Dec 2026",
    "PLelL9hvj6Tfo": "Dec 2026",
    "PLRghby2v9o6Q": "Dec 2026",
    "PLdo13p7J73n4": "Dec 2026",
    "PLaeTtfcGN1dw": "Dec 2026",
    "PLfL-UbeVCZqs": "Dec 2026",
    "PLb6TCKk2t0DE": "Dec 2026",
    "PLIft90MRSSsI": "Nov 2026",
    "PLTnJqweOdjPU": "Nov 2026",
    "PLTWdjaOFYLCg": "Nov 2026",
    "PLU_tovQ-veEc": "Nov 2026",
    "PLGAd0E0sFnHo": "Nov 2026",
    "PLLvKIaVqVF78": "Dec 2026",
    "PLc06IRjYpC80": "Nov 2026",
    "PLa99gsQrC--U": "Dec 2026",
    "PLckcDbnSNdbE": "Dec 2026",
    "PLLNGug_lQ4z8": "Nov 2026",
    "PLC-ZWbf-4aBg": "Nov 2026",
    "PLZOsodxc3GIM": "Nov 2026",
    "PLGtiisOtFk3s": "Nov 2026",
    "PLPVDu1Q58BQM": "Nov 2026",
    "PLEy77ddIvsH4": "Nov 2026",
    "PLPshE-mkC590": "Nov 2026",
    "PLE9XanQNEMZs": "Dec 2026",
    "PLXDBfnEd7RX8": "Dec 2026",
    "PLF-sI1t2ehbs": "Dec 2026",
    "PLIHPlQVunY48": "Dec 2026",
    "PLCvH88mzNLo8": "Nov 2026",
    "PLUlxI33bzjWQ": "Dec 2026",
    "PLAs2nHm8nh2A": "Dec 2026",
    "PLBZl7QsgYjrw": "Dec 2026",
    "PLNKD2Ya-t0zM": "Oct 2026",
    "PLCgDGrDt3kNU": "Oct 2026",
    "PLaNxiRbEBYJ8": "Oct 2026",
    "PLc2WtEw1pojo": "Oct 2026",
    "PLDbL5Dh24a5g": "Oct 2026",
    "PLWGYAgXdQh44": "Oct 2026",
    "PLI0K_-6LrXgM": "Oct 2026",
    "PLRTV86SuuRbk": "Oct 2026",
    "PLZhOsH66dFmw": "Oct 2026",
    "PLYmAuttxFYjA": "Oct 2026",
    "PLIDgJtbMXQ6s": "Oct 2026",
    "PLBUzSeBwfM7M": "Oct 2026",
    "PLcUy0RRCT9fg": "Oct 2026",
    "PLcCUAwooFb6s": "Dec 2026",
    "PLUt4PJvFTysY": "Sep 2026",
    "PLOb7y_S6Kcd8": "Sep 2026",
    "PLZ-bpd1sEISs": "Sep 2026",
    "PLR6nHneHUvqU": "Sep 2026",
    "PLYbmzkhLGOtI": "Dec 2026",
    "PLMiMCcgzkPpw": "Sep 2026",
    "PLaqfcvWjZHso": "Sep 2026",
    "PLcgcGU_pGpv8": "Sep 2026",
    "PLNtKxnT9mK7g": "Sep 2026",
    "PLRz_DgUi73hc": "Sep 2026",
    "PLWwVdOapXzDc": "Sep 2026",
    "PLH1sVn4CEfPY": "Sep 2026",
    "PLQAXmE_Qq4bU": "Sep 2026",
    "PLY9afYE9hx70": "Sep 2026",
    "PLKhyB4rhIIjw": "Sep 2026",
    "PLMgCx_Yg_x48": "Sep 2026",
    "PLVaF5eQPP4Uc": "Dec 2026",
    "PLPVp_aWNumcM": "Sep 2026",
    "PLBMAtCXWYfZA": "Dec 2026",
    "PLB-3xSV3dAoU": "Dec 2026",
}

def to_embed_url(url):
    if not url:
        return ""
    url = html.unescape(str(url).strip())
    # If playlist
    if "playlist?list=" in url or "/embed/videoseries" in url:
        match = re.search(r"[?&]list=([^&#]+)", url)
        if match:
            return f"https://www.youtube-nocookie.com/embed/videoseries?list={match.group(1)}"
        return url.replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/")
    
    video_id = None
    if "youtu.be/" in url:
        match = re.search(r"youtu\.be/([^?&#/]+)", url)
        if match:
            video_id = match.group(1)
    elif "/shorts/" in url:
        match = re.search(r"/shorts/([^?&#/]+)", url)
        if match:
            video_id = match.group(1)
    elif "embed/" in url:
        return url.replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/")
    else:
        match = re.search(r"[?&]v=([^&#]+)", url)
        if match:
            video_id = match.group(1)
            
    if video_id:
        list_match = re.search(r"[?&]list=([^&#]+)", url)
        t_match = re.search(r"[?&]t=([^&#]+)", url)
        params = []
        if list_match:
            params.append(f"list={list_match.group(1)}")
        if t_match:
            t_val = t_match.group(1)
            seconds = 0
            time_matches = re.findall(r"(\d+)(h|m|s)?", t_val)
            if time_matches:
                for val, unit in time_matches:
                    val_int = int(val)
                    if unit == "h":
                        seconds += val_int * 3600
                    elif unit == "m":
                        seconds += val_int * 60
                    else:
                        seconds += val_int
                params.append(f"start={seconds}")
            elif t_val.isdigit():
                params.append(f"start={t_val}")
        
        query_string = f"?{f'&'.join(params)}" if params else ""
        return f"https://www.youtube-nocookie.com/embed/{video_id}{query_string}"
        
    return url

def extract_playlist_id(url):
    if not url:
        return None
    u = html.unescape(str(url).strip())
    m = re.search(r"[?&]list=([^&#]+)", u)
    return m.group(1) if m else None

def extract_youtube_id(url):
    if not url:
        return None
    if "playlist?list=" in url or "list=" in url:
        return None
    video_id = None
    if "embed/" in url:
        match = re.search(r"embed/([^?&#/]+)", url)
        if match:
            video_id = match.group(1)
    elif "/shorts/" in url:
        match = re.search(r"/shorts/([^?&#/]+)", url)
        if match:
            video_id = match.group(1)
    elif "youtu.be/" in url:
        match = re.search(r"youtu\.be/([^?&#/]+)", url)
        if match:
            video_id = match.group(1)
    else:
        match = re.search(r"[?&]v=([^&#]+)", url)
        if match:
            video_id = match.group(1)
    return video_id


def normalize_watch_url(
    raw_url: str,
    video_id: str | None = None,
    plist_id: str | None = None,
    is_short: bool = False,
) -> str:
    """Return a clean canonical YouTube watch/shorts/playlist URL without /embed/ or double-escaped entities."""
    u = html.unescape(str(raw_url or "").strip())
    if plist_id and not video_id:
        return f"https://www.youtube.com/playlist?list={plist_id}"
    if video_id:
        if is_short or "/shorts/" in u.lower():
            return f"https://www.youtube.com/shorts/{video_id}"
        from urllib.parse import parse_qs, urlencode, urlsplit
        keep_params = []
        try:
            qs = parse_qs(urlsplit(u).query, keep_blank_values=False)
            for key in ("list", "clip", "clipt", "t", "start"):
                vals = qs.get(key)
                if vals and vals[0]:
                    out_k = "t" if key == "start" else key
                    keep_params.append((out_k, vals[0]))
        except Exception as e:
            log_event(f"[WARN] normalize_watch_url query parse: {str(e)[:80]}")
        query = urlencode([("v", video_id), *keep_params])
        return f"https://www.youtube.com/watch?{query}"
    return u


HUB_PLAYLIST_SUPPLEMENT: list[dict] = [
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLDUUxWPCUnQs",
        "title": "Nubenetes Cloud Data & Open Lakehouse: Iceberg, ClickHouse, Trino, Airflow 3 & K8s",
        "category": "Cloud Data Platforms",
        "technology": "Cloud Data Platforms and Open Lakehouse",
        "summary": (
            "21-part progressive masterclass (7 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 12 Technical Shorts) "
            "companion to Blueprint #98 — Cloud Data Platforms & Open Lakehouse: DevOps/SRE mental models, "
            "Apache Iceberg v3, Delta UniForm, Apache Hudi, Unity Catalog vs. Apache Polaris, 8-platform matrix, "
            "sovereign air-gapped Kubernetes & Red Hat OpenShift 5, Apache Airflow 3 vs. Dagster/Lakeflow/Dynamic Tables, "
            "Multi-IaC & Multi-CI/CD, governed MCP semantic layers, EU Data Act (Jan 2027), and EUR FinOps."
        ),
        "video_order": 1,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLSiV_fcUcoHc",
        "title": "Nubenetes Databricks Architecture: Unity Catalog, Terraform, DABs, K8s & Mosaic AI",
        "category": "Cloud Data Platforms",
        "technology": "Databricks Enterprise Architecture",
        "summary": (
            "18-part progressive masterclass (6 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 10 Technical Shorts) "
            "companion to Blueprint #99 — Databricks Enterprise Reference Architecture: split Control vs. Compute "
            "Planes across AWS, Azure Databricks, and GCP, Delta Lake Liquid Clustering & UniForm Iceberg, "
            "Unity Catalog & Metric Views MCP, Multi-IaC (Terraform, OpenTofu, Bicep/AVM, Pulumi) & DABs, "
            "keyless OIDC CI/CD, Airflow 3, AKS/EKS/GKE/OpenShift 5, Mosaic AI, MLflow 3, and DBU FinOps in Euros."
        ),
        "video_order": 2,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLWWYjsdvUwVE",
        "title": "Nubenetes Snowflake Architecture: Warehouses, Iceberg, SPCS Kubernetes, IaC & Cortex AI",
        "category": "Cloud Data Platforms",
        "technology": "Snowflake Enterprise Architecture",
        "summary": (
            "18-part progressive masterclass (6 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 10 Technical Shorts) "
            "companion to Blueprint #100 — Snowflake AI Data Cloud Reference Architecture: 3-layer shared-data "
            "SaaS architecture, native Apache Iceberg tables & Apache Polaris REST Catalog, Snowpark Container "
            "Services (SPCS) managed Kubernetes vs. AKS/EKS/GKE/OpenShift 5, zero-ACCOUNTADMIN Multi-IaC "
            "(Terraform, OpenTofu, Pulumi), snow CLI, Schemachange, dbt Slim CI, Zero-Copy Clone PR pipelines, "
            "Snowflake Native Git, Apache Airflow 3 vs. Dynamic Tables, Cortex AI & MCP, and Credit FinOps in Euros."
        ),
        "video_order": 3,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLXtR-bPJqsng",
        "title": "Nubenetes Azure Cross-Tenant Identity: Secretless Managed Identity & Workload Federation",
        "category": "Cloud Native",
        "technology": "Microsoft Azure and Entra ID",
        "summary": (
            "13-part progressive masterclass (5 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 6 Technical Shorts) "
            "companion to Blueprint #102 — Secretless Cross-Tenant Authentication on Azure: User-Assigned Managed "
            "Identities (UAMI), Multitenant App Registrations (AzureADMultipleOrgs), Entra Workload Identity "
            "Federation (api://AzureADTokenExchange), Azure Container Apps, Functions, Automation Accounts, and AKS, "
            "Python/.NET ClientAssertionCredential auto-refresh, 5 enterprise scenarios, Azure Lighthouse vs. Entra B2B "
            "decision rules, AADSTS troubleshooting, and €0.00 token-exchange FinOps."
        ),
        "video_order": 4,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLYLndwQDYq9I",
        "title": "Nubenetes Forward Deployed Engineering (FDE): Multi-Cloud, Kubernetes & AI Agents",
        "category": "AI and Future Operations",
        "technology": "AI Engineering and Career Architecture",
        "summary": (
            "32-part progressive masterclass (10 Long Deep Dives + 2 Deep Dive Podcasts EN/ES + 20 Technical Shorts) "
            "companion to Blueprint #82 — Forward Deployed Engineering (FDE): Palantir (~2009) origins to 2026 AI labs, "
            "4-stage embedded-to-upstream loop, MCP + SKILL.md + Context Engineering + 12-Factor Agents, hyperscaler "
            "and Kubernetes deep dives across Azure/AKS, AWS/EKS, GCP/GKE, and Red Hat OpenShift 5.x, zero-trust "
            "identity, Promptfoo evals, Arize Phoenix, OpenTelemetry GenAI, GitOps IaC handover, and EUR FinOps."
        ),
        "video_order": 3,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLdo13p7J73n4",
        "title": "Nubenetes AI Software Factories: GitHub, Azure DevOps, FinOps & Air-Gapped",
        "category": "AI and Future Operations",
        "technology": "AI Engineering and Career Architecture",
        "summary": (
            "25-part architectural masterclass (8 deep dives + 1 Deep Dive Podcast + 16 Technical Shorts) "
            "covering the 5-level maturity ladder to Lights-Off Dark Factories, Post-Scrum SWE/DevOps/SRE/IaC loops, "
            "GitHub Actions and Copilot Coding Agent, Azure DevOps Pipelines + Microsoft Foundry/AKS, GitLab Duo, "
            "AWS AI-DLC, OpenGitOps/Argo CD, Promptfoo/Langfuse evals, gVisor/OIDC Zero-Trust security, air-gapped "
            "sovereign vLLM topologies, and Euro FinOps."
        ),
        "video_order": 5,
        "year": "2026",
        "company": "Nubenetes",
        "source_provenance": "Official @nubenetes YouTube Channel",
        "is_nubenetes": True,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLUtwsPnFtFfU",
        "title": "AI Builder Essentials",
        "category": "AI and Future Operations",
        "technology": "AI Engineering and Career Architecture",
        "summary": (
            "Official Google Cloud Tech studio-produced 2026 engineering series (21 videos) covering security skills "
            "for AI agents from Google security engineers, agentic system design, custom evaluations, and AI harness "
            "architecture."
        ),
        "video_order": 12,
        "year": "2026",
        "company": "Google Cloud Tech",
        "source_provenance": "Official Google Cloud Tech Channel",
        "is_nubenetes": False,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLehXSATXjcQHdGTNwl0f_JZqQT_tkA0ca",
        "title": "Learn Kubernetes and EKS",
        "category": "Cloud Native",
        "technology": "Amazon EKS and Kubernetes on AWS",
        "summary": (
            "Structured 15-episode AWS DevRel lightboard ramp hosted by Sai Vennam: containers, Pods and Deployments, "
            "EKS Auto Mode, Karpenter, Pod Identity vs. IRSA, Kro, GitOps, Terraform Blueprints, Crossplane, ACK, and ROSA."
        ),
        "video_order": 15,
        "year": "2025",
        "company": "AWS",
        "source_provenance": "Official AWS Containers from the Couch",
        "is_nubenetes": False,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PL2yQDdvlhXf9A21fHF45j_sciYhGuuWXb",
        "title": "AWS re:Invent 2024 - Kubernetes",
        "category": "Cloud Native",
        "technology": "Amazon EKS and Kubernetes on AWS",
        "summary": (
            "13 official AWS re:Invent 2024 stage sessions dedicated 100% to Amazon EKS: Future of Kubernetes on AWS "
            "(KUB201), EKS Auto Mode (KUB204), Karpenter (KUB312), Networking (KUB406), Security (KUB315), "
            "Observability (KUB323), and Hybrid Nodes."
        ),
        "video_order": 16,
        "year": "2025",
        "company": "AWS Events",
        "source_provenance": "Official AWS Events Channel",
        "is_nubenetes": False,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLehXSATXjcQF7HOXqizHlrT8D9y0fY3V1",
        "title": "EKS/Kubernetes — Rolling Live Demos",
        "category": "Cloud Native",
        "technology": "Amazon EKS and Kubernetes on AWS",
        "summary": (
            "Ongoing AWS Containers from the Couch live demo stream (182 videos, active through Feb 2026) covering "
            "EKS Capabilities (ACK + Argo CD), EKS MCP Server + Kiro, Amazon FSx, and GenAI/GPU workloads on Kubernetes."
        ),
        "video_order": 17,
        "year": "2026",
        "company": "AWS",
        "source_provenance": "Official AWS Containers from the Couch",
        "is_nubenetes": False,
        "stars": 4,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLBgogxgQVM9tEGqcLF7DL_Q0sst5RvPLn",
        "title": "Google Cloud Security Showcase",
        "category": "Cloud Native",
        "technology": "Google Kubernetes Engine GKE on Google Cloud",
        "summary": (
            "79 official Google Cloud security and cluster hardening videos (active through Jun 2026), including "
            "Kubernetes security with CIS GKE Benchmark, VPC Service Controls, and Privileged Access Management."
        ),
        "video_order": 15,
        "year": "2026",
        "company": "Google Cloud",
        "source_provenance": "Official Google Cloud Channel",
        "is_nubenetes": False,
        "stars": 5,
    },
    {
        "raw_url": "https://www.youtube.com/playlist?list=PLIivdWyY5sqJ6sJ1CtBPjczMOae4TFQk3",
        "title": "Container Bytes — Monthly GKE Updates",
        "category": "Cloud Native",
        "technology": "Google Kubernetes Engine GKE on Google Cloud",
        "summary": (
            "19 short monthly Google Cloud Tech release recaps (This Month in GKE, Autopilot Compute Platform, "
            "GKE Inference Reference Architecture, and GenAI workloads on GKE)."
        ),
        "video_order": 16,
        "year": "2025",
        "company": "Google Cloud Tech",
        "source_provenance": "Official Google Cloud Tech Channel",
        "is_nubenetes": False,
        "stars": 4,
    },
]


DIMENSION_CHAPTER_ORDER: dict[str, list[str]] = {
    "ai-agents.md": [
        "AI Engineering and Career Architecture",
        "Model Context Protocol and Agentic Security",
        "AI SRE and Autonomous Cloud Operations",
        "Microsoft Foundry and Azure AI Gateway",
        "RAG Open Knowledge Format and Graph Architectures",
        "Agentic AI FinOps and Cost Engineering",
        "Enterprise AI Platforms and Kubernetes MLOps",
        "Applied Clinical and Healthcare AI",
        "LLM Foundations Browser AI and Developer Workflows",
    ],
    "devops-iac.md": [
        "Terraform Azure Verified Modules and Azure DevOps",
        "Cloud Architecture Landing Zones and Local Emulators",
        "OpenTelemetry and eBPF Observability",
        "Grafana Prometheus SLOs and Monitoring Platforms",
        "GitOps Argo CD and CI CD Pipelines",
        "Zero-Trust IAM Entra ID and Compliance",
        "Software Supply Chain SBOM and DevSecOps",
        "FinOps and Cloud Cost Governance",
        "Platform Engineering Backstage and SRE",
    ],
    "cloud-native.md": [
        "Azure Kubernetes Service AKS for IT Admins",
        "Amazon EKS and Kubernetes on AWS",
        "Google Kubernetes Engine GKE on Google Cloud",
        "Enterprise Kubernetes Migration and Autoscaling",
        "Azure Containers AKS ACA and ARO HCP",
        "Red Hat OpenShift and Virtualization",
        "Bare-Metal GPU Clouds and NVIDIA NVKE",
        "Service Mesh Istio Ambient and Gateway API",
        "Apache Kafka 4 x and Event Streaming",
        "Containers Serverless Web Platform and Systems",
    ],
    "fundamentals.md": [
        "Tech Career and Industry",
        "Bilingual Cloud Native Podcasts",
        "Cloud Native Foundations and Tutorials",
        "Engineering Documentaries and Open Source History",
        "Engineering Leadership and Global Teams",
        "Kubernetes Contributor Onboarding and CNCF",
    ],
}


def normalize_dimension_chapter(filename: str, v: dict) -> str:
    """Consolidate fragmented technology labels into crisp ordered chapters per Learning Dimension."""
    raw_tech = clean_header(v.get("technology", "Cloud Native")) or "Cloud Native"
    title = str(v.get("title") or "")
    summary = str(v.get("summary") or "")
    tech_low = raw_tech.lower()
    head_low = f"{raw_tech} {title}".lower()
    plist_id = extract_playlist_id(v.get("url", "")) or extract_playlist_id(v.get("raw_url", "")) or ""

    if filename == "ai-agents.md":
        if plist_id in {"PLelL9hvj6Tfo", "PLYLndwQDYq9I", "PLdo13p7J73n4", "PLaeTtfcGN1dw", "PLUtwsPnFtFfU"}:
            return "AI Engineering and Career Architecture"
        if any(k in head_low for k in ("career", "forward deployed", "software factor", "48-concept", "swe vs", "ai engineering")):
            return "AI Engineering and Career Architecture"
        if any(k in head_low for k in ("medical", "clinical", "imagen médica", "healthcare", "radiology")):
            return "Applied Clinical and Healthcare AI"
        if any(k in head_low for k in ("finops", "cost", "pricing", "tco", "token budget")) and not ("gateway" in tech_low and "finops" not in tech_low):
            return "Agentic AI FinOps and Cost Engineering"
        if any(k in head_low for k in ("rag", "okf", "open knowledge", "graphrag", "lightrag", "graph architecture", "karpathy", "pageindex", "mem0", "graphiti")):
            return "RAG Open Knowledge Format and Graph Architectures"
        if any(k in head_low for k in ("skillevaluator", "ghostjacking", "mcp sre", "agent security", "skill evaluator")):
            return "Model Context Protocol and Agentic Security"
        if any(k in head_low for k in ("sre agent", "ops agent", "gemini cloud assist", "ai sre", "agentic operations", "self-healing", "incident response", "observability")):
            return "AI SRE and Autonomous Cloud Operations"
        if any(k in head_low for k in ("foundry", "ai gateway", "aigateway")):
            return "Microsoft Foundry and Azure AI Gateway"
        if any(k in head_low for k in ("mcp", "model context protocol")):
            return "Model Context Protocol and Agentic Security"
        if any(k in head_low for k in ("claude code", "copilot", "built-in ai", "webgpu", "web standards", "stanford", "neural network", "llm", "reasoning", "langchain", "langgraph", "genkit", "android", "mobile", "post-training")):
            return "LLM Foundations Browser AI and Developer Workflows"
        return "Enterprise AI Platforms and Kubernetes MLOps"

    if filename == "devops-iac.md":
        if any(k in head_low for k in ("supply chain", "sbom", "cosign", "sigstore", "nvkr", "spiffe", "spire", "confidential container", "devsecops")):
            return "Software Supply Chain SBOM and DevSecOps"
        if any(k in head_low for k in ("entra", "zero-trust", "zero trust", "oidc", "oauth", "keycloak", "rhbk", "worm", "verifactu", "webauthn", "passkey", "iam", "rego")):
            return "Zero-Trust IAM Entra ID and Compliance"
        if any(k in head_low for k in ("aws emulator", "naming tool", "landing zone", "caf ", "alz ", "private link", "bastion", "hashicorp stack", "netbox")):
            return "Cloud Architecture Landing Zones and Local Emulators"
        if any(k in head_low for k in ("grafana", "prometheus", "alloy", "datadog", "slo", "sli", "p99", "monitoring platform", "dynatrace")):
            return "Grafana Prometheus SLOs and Monitoring Platforms"
        if any(k in head_low for k in ("opentelemetry", "otel", "ebpf", "obi")):
            return "OpenTelemetry and eBPF Observability"
        if any(k in head_low for k in ("finops", "cost", "rightsizing", "opencost", "kubecost", "ahub", "hybrid iaas")):
            return "FinOps and Cloud Cost Governance"
        if any(k in head_low for k in ("gitops", "argo", "jenkins", "github actions", "azure devops", "bitbucket", "ci/cd", "cicd", "tibco", "bwce")) and "terraform" not in tech_low:
            return "GitOps Argo CD and CI CD Pipelines"
        if any(k in head_low for k in ("terraform", "avm", "bicep", "azapi", "azurerm", "iac", "infrastructure as code")):
            return "Terraform Azure Verified Modules and Azure DevOps"
        if any(k in head_low for k in ("backstage", "platform engineering", "sre", "jevops", "decision architecture", "observability")):
            return "Platform Engineering Backstage and SRE"
        return "Terraform Azure Verified Modules and Azure DevOps"

    if filename == "cloud-native.md":
        if plist_id == "PLfdgU1_-HAx8" or raw_tech == "Azure Kubernetes Service AKS for IT Admins":
            return "Azure Kubernetes Service AKS for IT Admins"
        if plist_id in {"PL2yQDdvlhXf-Gzj7psv0r9d1u9_yYAGus", "PLehXSATXjcQHdGTNwl0f_JZqQT_tkA0ca", "PL2yQDdvlhXf9A21fHF45j_sciYhGuuWXb", "PLehXSATXjcQF7HOXqizHlrT8D9y0fY3V1"} or raw_tech == "Amazon EKS and Kubernetes on AWS":
            return "Amazon EKS and Kubernetes on AWS"
        if plist_id in {"PLIivdWyY5sqLZY4WH03ns4Pt2B8VzE1fq", "PLBgogxgQVM9tEGqcLF7DL_Q0sst5RvPLn", "PLIivdWyY5sqJ6sJ1CtBPjczMOae4TFQk3"} or raw_tech == "Google Kubernetes Engine GKE on Google Cloud":
            return "Google Kubernetes Engine GKE on Google Cloud"
        if any(k in head_low for k in ("nvke", "dsx os", "bare-metal gpu", "bare metal gpu")):
            return "Bare-Metal GPU Clouds and NVIDIA NVKE"
        if any(k in head_low for k in ("kafka", "kraft", "strimzi", "debezium", "pulsar", "rabbitmq", "nats", "event broker", "event streaming")):
            return "Apache Kafka 4 x and Event Streaming"
        if any(k in head_low for k in ("istio", "ambient", "service mesh", "gateway api", "traefik", "ebpf and service mesh", "ingress")):
            return "Service Mesh Istio Ambient and Gateway API"
        if any(k in head_low for k in ("aro ", "hcp", "hosted control plane", "container apps", "aca ", "aci ", "azure container", "azure naming", "azure verified", "azure architecture", "azure caf", "sql server iaas")):
            return "Azure Containers AKS ACA and ARO HCP"
        if any(k in head_low for k in ("openshift", "ocp", "telco edge", "portworx")):
            return "Red Hat OpenShift and Virtualization"
        if any(k in head_low for k in ("aws cli", "aws emulator", "rails", "hotwire", "rust", "git ", "vs code", "web performance", "modern web", "webauthn", "modular monolith", "distributed systems", "knative", "serverless container", "docker", "postgresql")):
            return "Containers Serverless Web Platform and Systems"
        if any(k in head_low for k in ("kubernetes", "k8s", "gke", "eks", "aks", "autoscal", "karpenter", "keda", "vm", "multi-distro", "cilium", "platform engineering")):
            return "Enterprise Kubernetes Migration and Autoscaling"
        if "podcast" in summary.lower():
            return "Enterprise Kubernetes Migration and Autoscaling"
        return "Containers Serverless Web Platform and Systems"

    if filename == "fundamentals.md":
        if "tech career" in tech_low or "manfred" in head_low:
            return "Tech Career and Industry"
        if plist_id in {"PLBMAtCXWYfZA", "PLB-3xSV3dAoU"} or "podcast" in head_low:
            return "Bilingual Cloud Native Podcasts"
        if "contributor orientation" in head_low:
            return "Kubernetes Contributor Onboarding and CNCF"
        if "documentary" in head_low:
            return "Engineering Documentaries and Open Source History"
        if any(k in head_low for k in ("employer of record", "eor", "leadership", "global teams", "native teams")):
            return "Engineering Leadership and Global Teams"
        return "Cloud Native Foundations and Tutorials"

    return raw_tech


def compute_video_tags_and_hub(
    v: dict,
    prov_key: str,
    fmt_key: str,
    is_sp: bool,
) -> tuple[list[tuple[str, str]], tuple[str, str]]:
    """Return deterministic (facet_key, display_label) tags and closest V2 category hub link."""
    tags: list[tuple[str, str]] = []
    seen_keys: set[str] = set()

    def _add(key: str, label: str) -> None:
        if key not in seen_keys:
            seen_keys.add(key)
            tags.append((key, label))

    if prov_key == "nubenetes":
        _add("NUBENETES", "@NUBENETES")
    elif prov_key == "vendor":
        _add("VENDOR", "OFFICIAL VENDOR")
    else:
        _add("EXTERNAL", "COMMUNITY")

    fmt_labels = {
        "playlist": ("PLAYLIST", "PLAYLIST"),
        "podcast": ("PODCAST", "PODCAST"),
        "short": ("SHORT", "SHORT"),
        "deep-dive": ("DEEP-DIVE", "DEEP DIVE"),
    }
    fk, fl = fmt_labels.get(fmt_key, ("DEEP-DIVE", "DEEP DIVE"))
    _add(fk, fl)

    haystack = f"{v.get('title') or ''} {v.get('technology') or ''} {v.get('category') or ''} {v.get('summary') or ''}".lower()
    domain_rules = [
        ("AZURE", "AZURE", r"\b(azure|aks|avm|bicep|entra|foundry|aro)\b"),
        ("AWS", "AWS", r"\b(aws|eks|fargate|bedrock|karpenter|cloudformation)\b"),
        ("GCP", "GCP", r"\b(gcp|google cloud|gke|vertex ai|cloud run|gemini cloud assist)\b"),
        ("OPENSHIFT", "OPENSHIFT", r"\b(openshift|aro|ocp|hypershift|red hat|rhbk|ossm)\b"),
        ("KUBERNETES", "KUBERNETES", r"\b(kubernetes|k8s|aks|eks|gke|helm|kubectl|kubecon|cncf|k3s|talos|rke2|nvke)\b"),
        ("AI-MCP", "AI & MCP", r"\b(mcp|model context protocol|agentic|ai agent|ai agents|sre agent|ops agent|llm|vllm|copilot|claude code|mlops|foundry|genai)\b"),
        ("RAG-OKF", "RAG & OKF", r"\b(rag|okf|open knowledge format|graphrag|lightrag|pageindex|cag|mem0|graphiti|letta)\b"),
        ("TERRAFORM-IAC", "TERRAFORM & IAC", r"\b(terraform|opentofu|bicep|avm|pulumi|crossplane|ansible|iac|infrastructure as code|azapi)\b"),
        ("GITOPS-CICD", "GITOPS & CI/CD", r"\b(gitops|argocd|argo cd|flux|jenkins|github actions|tekton|ci/cd|cicd|bitbucket pipelines)\b"),
        ("EBPF-OTEL", "EBPF & OTEL", r"\b(ebpf|opentelemetry|otel|obi|cilium|grafana|alloy|prometheus|observability|datadog|slo|sli)\b"),
        ("FINOPS", "FINOPS", r"\b(finops|kubecost|opencost|tco|rightsizing|cost optimization|pricing)\b"),
        ("SECURITY", "SECURITY & IAM", r"\b(zero-trust|zero trust|oidc|oauth2|entra id|keycloak|sbom|cosign|sigstore|spiffe|spire|devsecops|kyverno|opa|rego|worm|passkeys|webauthn|confidential containers)\b"),
        ("KAFKA-DATA", "KAFKA & DATA", r"\b(kafka|kraft|strimzi|debezium|pulsar|rabbitmq|nats|event streaming|postgresql)\b"),
        ("SOVEREIGN-EU", "SOVEREIGN-EU", r"\b(sovereign|air-gapped|ens alto|eu ai act|verifactu|spain central|secnumcloud)\b"),
    ]
    added_domain = 0
    for key, label, pat in domain_rules:
        if re.search(pat, haystack):
            _add(key, label)
            added_domain += 1
            if added_domain >= 4:
                break

    if is_sp:
        _add("SPANISH", "SPANISH CONTENT")

    # Closest companion V2 category hub
    hub = ("/kubernetes/", "Kubernetes Hub")
    if "RAG-OKF" in seen_keys:
        hub = ("/ai-rag-okf/", "RAG & OKF Hub")
    elif "forward deployed" in haystack:
        hub = ("/forward-deployed-engineering/", "FDE Hub")
    elif "software factor" in haystack:
        hub = ("/project-management-methodology/", "Delivery Hub")
    elif "foundry" in haystack or "enterprise ai platform" in haystack:
        hub = ("/enterprise-ai-platforms/", "Enterprise AI Hub")
    elif "sre agent" in haystack or "ops agent" in haystack or "gemini cloud assist" in haystack:
        hub = ("/monitoring/", "Observability Hub")
    elif "AI-MCP" in seen_keys and any(w in haystack for w in ("mcp", "agent", "copilot", "claude")):
        hub = ("/ai-agents-mcp/", "AI Agents & MCP Hub")
    elif "AI-MCP" in seen_keys:
        hub = ("/ai-engineering/", "AI Engineering Hub")
    elif "TERRAFORM-IAC" in seen_keys:
        hub = ("/terraform/", "Terraform Hub")
    elif "jenkins" in haystack:
        hub = ("/jenkins/", "Jenkins Hub")
    elif "GITOPS-CICD" in seen_keys:
        hub = ("/gitops/", "GitOps Hub")
    elif "EBPF-OTEL" in seen_keys:
        hub = ("/monitoring/", "Observability Hub")
    elif "FINOPS" in seen_keys:
        hub = ("/finops/", "FinOps Hub")
    elif "SECURITY" in seen_keys and "KUBERNETES" in seen_keys:
        hub = ("/kubernetes-security/", "K8s Security Hub")
    elif "SECURITY" in seen_keys:
        hub = ("/securityascode/", "Security as Code Hub")
    elif "KAFKA-DATA" in seen_keys:
        hub = ("/message-queue/", "Messaging & Kafka Hub")
    elif "istio" in haystack or "service mesh" in haystack or "gateway api" in haystack:
        hub = ("/istio/", "Service Mesh Hub")
    elif "OPENSHIFT" in seen_keys:
        hub = ("/ocp5/", "OpenShift 5 Hub")
    elif "AZURE" in seen_keys:
        hub = ("/azure/", "Azure Hub")
    elif "AWS" in seen_keys:
        hub = ("/aws/", "AWS Hub")
    elif "GCP" in seen_keys:
        hub = ("/GoogleCloudPlatform/", "Google Cloud Hub")
    elif "devops" in haystack or "leadership" in haystack or "career" in haystack:
        hub = ("/devops/", "DevOps Hub")

    return tags, hub

def get_target_file(category, technology):
    cat_lower = category.lower()
    tech_lower = technology.lower()

    if "agent" in tech_lower or "mcp" in tech_lower or "ai and future operations" in cat_lower or "llm" in tech_lower or "chatgpt" in tech_lower:
        return "ai-agents.md", "AI Agents and MCP"
    elif "mlops" in tech_lower or "data science" in cat_lower or "machine learning" in tech_lower:
        return "ai-agents.md", "AI Agents and MCP"
    elif "security" in cat_lower or "devsecops" in tech_lower or "zero trust" in tech_lower or "vulnerability" in tech_lower or "supply chain" in tech_lower or "sbom" in tech_lower or "cosign" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "infrastructure as code" in cat_lower or "observability" in cat_lower or "monitoring" in cat_lower or "devops" in tech_lower or "iac" in tech_lower or "sre" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "terraform" in tech_lower or "ansible" in tech_lower or "pulumi" in tech_lower or "crossplane" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "gitops" in tech_lower or "argo" in tech_lower or "flux" in tech_lower or "tekton" in tech_lower or "jenkins" in tech_lower or "cicd" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "prometheus" in tech_lower or "grafana" in tech_lower or "alloy" in tech_lower or "opentelemetry" in tech_lower or "otel" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "finops" in tech_lower or "cost" in tech_lower or "kubecost" in tech_lower:
        return "devops-iac.md", "DevOps, IaC, and SRE"
    elif "fundamentals" in cat_lower or "certification" in tech_lower or "cka" in tech_lower or "training" in cat_lower:
        return "fundamentals.md", "Fundamentals"
    elif "kafka" in tech_lower or "event streaming" in cat_lower or "messaging" in cat_lower:
        return "cloud-native.md", "Cloud Native Core"
    elif "aws" in tech_lower or "azure" in tech_lower or "gcp" in tech_lower or "google cloud" in tech_lower:
        return "cloud-native.md", "Cloud Native Core"
    elif "openshift" in tech_lower or "red hat" in tech_lower or "rancher" in tech_lower:
        return "cloud-native.md", "Cloud Native Core"
    elif "vmware" in tech_lower or "proxmox" in tech_lower or "virtualization" in tech_lower:
        return "cloud-native.md", "Cloud Native Core"
    elif "docker" in tech_lower or "container" in tech_lower or "podman" in tech_lower:
        return "cloud-native.md", "Cloud Native Core"
    elif "python" in tech_lower or "golang" in tech_lower or "java" in tech_lower or "javascript" in tech_lower:
        return "fundamentals.md", "Fundamentals"
    else:
        return "cloud-native.md", "Cloud Native Core"


def clean_header(text):
    t = re.sub(r'^\d+\.\s*', '', str(text or ""))
    t = t.replace("&", "and")
    t = re.sub(r'[^a-zA-Z0-9\s-]', ' ', t)
    t = re.sub(r'\s+', ' ', t)
    return t.strip()


def get_slug(text):
    t = clean_header(text).lower()
    t = re.sub(r'[^a-z0-9\s-]', '', t)
    t = re.sub(r'[\s-]+', '-', t)
    return t.strip('-')


def is_spanish(title, summary, language=""):
    if str(language or "").strip().lower() == "spanish":
        return True
    if "[SPANISH CONTENT]" in str(summary or "") or "[SPANISH CONTENT]" in str(title or ""):
        return True
    t = str(title or "").strip()
    if t.startswith("¿") or t.startswith("¡"):
        return True
    if re.search(r"[ñ¿¡áéíóúÁÉÍÓÚ]", t):
        return True
    return False


def is_nubenetes_video(url: str, entry: dict) -> bool:
    """Return True if the video belongs to the official @nubenetes channel (NotebookLM series)."""
    if not isinstance(entry, dict):
        return False
    if bool(entry.get("is_nubenetes")):
        return True
    plist_id = extract_playlist_id(url)
    if plist_id and plist_id in PLAYLIST_DATES:
        return True
    if str(entry.get("podcast_playlist_id") or "").strip() in {"PLBMAtCXWYfZA", "PLB-3xSV3dAoU"}:
        return True
    comp = str(entry.get("company") or "").strip().lower()
    prov = str(entry.get("source_provenance") or "").strip().lower()
    title = str(entry.get("title") or "").strip().lower()
    return (
        "nubenetes" in comp
        or "nubenetes" in prov
        or title.startswith("nubenetes ")
        or title.startswith("⭐ nubenetes ")
    )


def classify_video_provenance(url: str, entry: dict) -> tuple[str, str]:
    """Classify a video/playlist deterministically into ('nubenetes'|'vendor'|'community', label)."""
    if is_nubenetes_video(url, entry):
        return ("nubenetes", "@nubenetes")
    e = entry if isinstance(entry, dict) else {}
    company = str(e.get("company") or "").strip()
    comp_low = company.lower()
    vendor_tokens = (
        "microsoft", "google", "red hat", "cncf", "linux foundation",
        "aws", "amazon", "hashicorp", "nvidia", "grafana", "openai",
        "anthropic", "docker", "vmware", "cloudflare", "databricks",
    )
    if comp_low and any(tok in comp_low for tok in vendor_tokens):
        return ("vendor", company)
    haystack = f"{e.get('title') or ''} {url or ''}"
    pattern_map = [
        (r"\b(microsoft learn|microsoft ignite|azure friday|microsoft mechanics|aks for it admins)\b", "Microsoft"),
        (r"\b(google i/o|google cloud|cloud next|google ai)\b", "Google Cloud"),
        (r"\b(kubecon|cloudnativecon|cncf|kubernetes new contributor orientation)\b", "CNCF"),
        (r"\b(red hat|openshift commons)\b", "Red Hat"),
        (r"\b(aws re:invent|amazon web services)\b", "AWS"),
        (r"\b(hashicorp|terraform enterprise)\b", "HashiCorp"),
        (r"\b(grafana labs|grafanacon|grafana cloud)\b", "Grafana"),
        (r"\b(openai podcast|openai devday)\b", "OpenAI"),
    ]
    for pat, label in pattern_map:
        if re.search(pat, haystack, flags=re.I):
            return ("vendor", label)
    return ("community", "Community")


def is_technical_engineering_video(url: str, entry: dict) -> bool:
    """Exclude non-engineering mass-media/layoff outliers from Top-15 ranking drawers only."""
    vid = extract_youtube_id(to_embed_url(url))
    if vid in {"cdZZpaB2kDM", "aZ5EsdnpLMI", "hAwtrJlBVJY"}:
        return False
    title = str((entry or {}).get("title") or "") if isinstance(entry, dict) else ""
    if re.search(r"\b(60 minutes|elon musk talks twitter|brutal truth behind tech layoffs)\b", title, flags=re.I):
        return False
    return True


def _parse_year_int(val) -> int:
    s = str(val or "").strip()
    return int(s) if s.isdigit() else 0


def _parse_discovered_ts(val) -> float:
    s = str(val or "").strip()
    if not s:
        return 0.0
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def _sanitize_link_title(title: str) -> str:
    t = re.sub(r'\[SPANISH CONTENT\]', '', str(title or ""), flags=re.I)
    t = t.replace("[", "(").replace("]", ")")
    t = re.sub(r'\s+', ' ', t).strip()
    return t or "Curated Video"


def _shorten_spotlight_label(entry: dict) -> str:
    explicit = str(entry.get("spotlight_label") or "").strip()
    if explicit:
        return explicit.replace('"', "'")
    t = re.sub(r'^[⭐🌟🎬\s]+', '', str(entry.get("title") or "")).strip()
    t = re.sub(r'\[SPANISH CONTENT\]', '', t, flags=re.I).strip()
    t = re.sub(r'\s*\(\d{1,2}:\d{2}\)\s*$', '', t).strip()
    if " | " in t:
        t = t.split(" | ", 1)[0].strip()
    if t.startswith("Nubenetes ") and len(t) > 46:
        t = t[len("Nubenetes "):].strip()
    if len(t) > 44:
        cut = t[:43].rsplit(" ", 1)[0]
        t = (cut if len(cut) >= 24 else t[:43]).rstrip(":,- ") + "…"
    return t.replace('"', "'")


def _one_line_takeaway(summary: str, max_len: int = 175) -> str:
    s = re.sub(r'\[SPANISH CONTENT\]', '', str(summary or ""), flags=re.I)
    s = re.sub(r'^\s*(Curator Insight|Live Grounding)\s*:\s*', '', s, flags=re.I)
    s = re.sub(r'\s+', ' ', s).strip()
    if not s:
        return ""
    first_sentence = re.split(r'(?<=[.!?])\s+', s, maxsplit=1)[0].strip()
    if len(first_sentence) <= max_len:
        return first_sentence
    cut = first_sentence[: max_len - 1].rsplit(" ", 1)[0]
    return (cut if len(cut) >= 60 else first_sentence[: max_len - 1]).rstrip(",;:- ") + "…"


def is_short_video(url: str, entry: dict) -> bool:
    """Detect whether a featured video entry is a vertical YouTube Short."""
    if not isinstance(entry, dict):
        return False
    if bool(entry.get("is_short")) or bool(entry.get("highlight_short")):
        return True
    u = str(url or "").lower()
    if "/shorts/" in u:
        return True
    t = str(entry.get("title") or "").lower()
    return "[short]" in t or "(short)" in t


def is_podcast_video(url: str, entry: dict) -> bool:
    """Detect whether a featured video entry is a NotebookLM / channel Podcast episode."""
    if not isinstance(entry, dict) or is_short_video(url, entry):
        return False
    if bool(entry.get("is_podcast")) or bool(entry.get("highlight_podcast")):
        return True
    pl_id = str(entry.get("podcast_playlist_id") or "").strip()
    if pl_id in {"PLBMAtCXWYfZA", "PLB-3xSV3dAoU"}:
        return True
    u = str(url or "")
    if "PLBMAtCXWYfZA" in u or "PLB-3xSV3dAoU" in u:
        return True
    t = str(entry.get("title") or "").lower()
    return "podcast" in t


def format_compact_views(views: int) -> str:
    """Format YouTube view counts compactly (e.g., 12.4k, 1.5M); hide tiny counts <100."""
    try:
        n = int(views or 0)
    except (TypeError, ValueError):
        return ""
    if n < 100:
        return ""
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.1f}k".replace(".0k", "k")
    return str(n)


def compute_video_impact_score(entry: dict, ref_ts: float) -> float:
    """
    Deterministic hybrid Impact + Recency score (0 AI tokens):
    Combines YouTube engagement (views + 2x likes + 3x comments on a log10 scale)
    and editorial stars with a 45-day half-life recency decay anchored to `ref_ts`.
    """
    if not isinstance(entry, dict):
        return 0.0
    views = max(int(entry.get("yt_views") or 0), 0)
    likes = max(int(entry.get("yt_likes") or 0), 0)
    comments = max(int(entry.get("yt_comments") or 0), 0)
    stars = max(int(entry.get("stars") or 3), 1)
    disc_ts = _parse_discovered_ts(entry.get("discovered_at"))
    if ref_ts > 0 and disc_ts > 0:
        age_days = max((ref_ts - disc_ts) / 86400.0, 0.0)
    else:
        year_int = _parse_year_int(entry.get("year"))
        age_days = 90.0 if year_int >= 2026 else (270.0 if year_int == 2025 else 730.0)
    recency_decay = 1.0 / (1.0 + age_days / 45.0)
    if views + likes + comments > 0:
        engagement = (
            math.log10(views + 1)
            + 2.0 * math.log10(likes + 1)
            + 3.0 * math.log10(comments + 1)
        )
        base_quality = 1.0 + engagement * 0.45 + (stars / 5.0)
    else:
        base_quality = 1.0 + (stars / 5.0)
    return round(base_quality * recency_decay, 6)


def _is_pin_expired(raw_expires_at, reference_date: date | None = None) -> bool:
    s = str(raw_expires_at or "").strip()
    if not s:
        return False
    try:
        exp_date = date.fromisoformat(s[:10])
    except ValueError:
        return False
    today = reference_date or datetime.now(MADRID_TZ).date()
    return today > exp_date


def parse_iso8601_duration(raw: str) -> str:
    """Convert YouTube ISO-8601 duration (e.g. PT1M8S, PT1H2M5S) to '1:08' / '1:02:05'."""
    s = str(raw or "").strip().upper()
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", s)
    if not m:
        return ""
    hours = int(m.group(1) or 0)
    minutes = int(m.group(2) or 0)
    seconds = int(m.group(3) or 0)
    if hours == 0 and minutes == 0 and seconds == 0:
        return ""
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def _format_video_duration(entry: dict) -> str:
    if not isinstance(entry, dict):
        return ""
    dur = str(entry.get("yt_duration") or "").strip()
    if dur:
        if dur.upper().startswith("PT"):
            parsed = parse_iso8601_duration(dur)
            if parsed:
                return parsed
        else:
            return dur
    title = str(entry.get("title") or "")
    m = re.search(r"\((\d{1,2}:\d{2}(?::\d{2})?)\)", title)
    return m.group(1) if m else ""


def _duration_to_seconds(dur_str: str) -> int:
    s = str(dur_str or "").strip()
    if not s:
        return -1
    if s.upper().startswith("PT"):
        s = parse_iso8601_duration(s)
    if not s:
        return -1
    parts = s.split(":")
    if not all(p.isdigit() for p in parts):
        return -1
    if len(parts) == 2:
        return int(parts[0]) * 60 + int(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    return -1


def _is_fresh_video(entry: dict, ref_ts: float, days: int = 14) -> bool:
    if not isinstance(entry, dict) or ref_ts <= 0:
        return False
    ts = _parse_discovered_ts(entry.get("yt_published_at")) or _parse_discovered_ts(entry.get("discovered_at"))
    if ts <= 0:
        return False
    age_days = (ref_ts - ts) / 86400.0
    return 0.0 <= age_days <= float(days)


def _load_registry_list(
    path: str | None,
    key: str,
    default_url_prefix: str,
    reference_date: date | None = None,
) -> list[dict]:
    if not path or not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = yaml.safe_load(f) or {}
        if isinstance(payload, dict):
            items = payload.get(key)
        else:
            items = payload if key == "pinned_videos" else []
        if not isinstance(items, list):
            return []
        valid = []
        for idx, raw in enumerate(items, start=1):
            if not isinstance(raw, dict):
                continue
            if _is_pin_expired(raw.get("expires_at"), reference_date=reference_date):
                continue
            url = str(raw.get("url") or "").strip()
            vid = str(raw.get("id") or "").strip()
            if not url and vid:
                url = f"{default_url_prefix}{vid}"
            if not url:
                continue
            item = dict(raw)
            item["url"] = url
            item["id"] = vid or extract_youtube_id(to_embed_url(url)) or ""
            item["order"] = int(raw.get("order", idx))
            valid.append(item)
        valid.sort(key=lambda x: (x["order"], x["url"]))
        return valid
    except Exception as e:
        log_event(f"[WARN] Failed to load {key} from {path}: {str(e)[:100]}")
        return []


def load_pinned_videos(
    path: str | None = PINNED_VIDEOS_PATH,
    reference_date: date | None = None,
) -> list[dict]:
    """Load declarative permanently pinned homepage videos from data/pinned_videos.yaml."""
    return _load_registry_list(path, "pinned_videos", "https://www.youtube.com/watch?v=", reference_date=reference_date)


def load_pinned_shorts(
    path: str | None = PINNED_VIDEOS_PATH,
    reference_date: date | None = None,
) -> list[dict]:
    """Load declarative pinned Shorts for the homepage Quick-Hit Shorts strip."""
    return _load_registry_list(path, "pinned_shorts", "https://www.youtube.com/shorts/", reference_date=reference_date)


def load_pinned_podcasts(
    path: str | None = PINNED_VIDEOS_PATH,
    reference_date: date | None = None,
) -> list[dict]:
    """Load declarative pinned Podcasts for the homepage Deep-Dive Podcasts tab."""
    return _load_registry_list(path, "pinned_podcasts", "https://www.youtube.com/watch?v=", reference_date=reference_date)


def merge_pinned_videos_into_inventory(
    inventory: dict,
    pinned_videos_path: str | None = PINNED_VIDEOS_PATH,
) -> dict:
    """
    Return a shallow-merged inventory copy ensuring every entry declared in
    data/pinned_videos.yaml (`pinned_videos`, `pinned_shorts`, and `pinned_podcasts`)
    is permanently present, marked featured/highlighted, and ordered deterministically
    even if inventory flags were reset.
    """
    merged = dict(inventory) if isinstance(inventory, dict) else {}
    pinned_specs = load_pinned_videos(pinned_videos_path)
    pinned_short_specs = load_pinned_shorts(pinned_videos_path)
    pinned_podcast_specs = load_pinned_podcasts(pinned_videos_path)
    if not pinned_specs and not pinned_short_specs and not pinned_podcast_specs:
        return merged

    id_to_url = {}
    for url, entry in merged.items():
        if not isinstance(entry, dict):
            continue
        vid = extract_youtube_id(to_embed_url(url))
        if vid and vid not in id_to_url:
            id_to_url[vid] = url

    for spec in pinned_specs:
        spec_url = spec["url"]
        spec_vid = spec.get("id") or extract_youtube_id(to_embed_url(spec_url))
        target_url = spec_url if spec_url in merged else id_to_url.get(spec_vid, spec_url)
        existing = dict(merged.get(target_url) or {})

        for key in ("title", "category", "technology", "year", "language", "stars", "ai_summary", "description", "company"):
            if not existing.get(key) and spec.get(key) is not None:
                existing[key] = spec[key]

        existing["is_featured_video"] = True
        existing["highlight_on_index"] = True
        existing["pinned_from_registry"] = True
        existing["video_order"] = spec["order"]
        if spec.get("spotlight_label"):
            existing["spotlight_label"] = spec["spotlight_label"]
        if spec.get("badge"):
            existing["pin_badge"] = spec["badge"]
        if spec.get("thumb_video_id"):
            existing["thumb_video_id"] = spec["thumb_video_id"]
        if spec.get("hub_href"):
            existing["hub_href"] = spec["hub_href"]
        if str(existing.get("status") or "").lower() == "dead":
            existing["status"] = "online"

        merged[target_url] = existing
        if spec_vid:
            id_to_url[spec_vid] = target_url

    for spec in pinned_short_specs:
        spec_url = spec["url"]
        spec_vid = spec.get("id") or extract_youtube_id(to_embed_url(spec_url))
        target_url = spec_url if spec_url in merged else id_to_url.get(spec_vid, spec_url)
        existing = dict(merged.get(target_url) or {})

        for key in ("title", "category", "technology", "year", "language", "stars", "ai_summary", "description"):
            if not existing.get(key) and spec.get(key) is not None:
                existing[key] = spec[key]

        existing["is_featured_video"] = True
        existing["is_short"] = True
        existing["highlight_short"] = True
        existing["pinned_short_from_registry"] = True
        existing["short_order"] = spec["order"]
        existing["short_row"] = int(spec.get("row", 1))
        if spec.get("spotlight_label"):
            existing["spotlight_label"] = spec["spotlight_label"]
        if spec.get("badge"):
            existing["short_badge"] = spec["badge"]
        if str(existing.get("status") or "").lower() == "dead":
            existing["status"] = "online"

        merged[target_url] = existing
        if spec_vid:
            id_to_url[spec_vid] = target_url

    for spec in pinned_podcast_specs:
        spec_url = spec["url"]
        spec_vid = spec.get("id") or extract_youtube_id(to_embed_url(spec_url))
        target_url = spec_url if spec_url in merged else id_to_url.get(spec_vid, spec_url)
        existing = dict(merged.get(target_url) or {})

        for key in (
            "title",
            "category",
            "technology",
            "year",
            "language",
            "stars",
            "ai_summary",
            "description",
            "yt_duration",
            "podcast_playlist_id",
        ):
            if not existing.get(key) and spec.get(key) is not None:
                existing[key] = spec[key]

        existing["is_featured_video"] = True
        existing["is_podcast"] = True
        existing["is_nubenetes"] = True
        existing["highlight_podcast"] = True
        existing["pinned_podcast_from_registry"] = True
        existing["podcast_order"] = spec["order"]
        if spec.get("badge"):
            existing["podcast_badge"] = spec["badge"]
        if str(existing.get("status") or "").lower() == "dead":
            existing["status"] = "online"

        merged[target_url] = existing
        if spec_vid:
            id_to_url[spec_vid] = target_url

    return merged


def _format_compact_count(n: int) -> str:
    try:
        val = int(n or 0)
    except (TypeError, ValueError):
        return "0"
    if val >= 1_000_000:
        return f"{val / 1_000_000:.1f}M".replace(".0M", "M")
    if val >= 1_000:
        return f"{val / 1_000:.1f}k".replace(".0k", "k")
    return str(val)


def _format_video_date(entry: dict) -> str:
    for field in ("yt_published_at", "discovered_at"):
        raw = str(entry.get(field) or "").strip()
        if len(raw) >= 10 and raw[:4].isdigit() and raw[4] == "-":
            return raw[:10]
    year = str(entry.get("year") or "").strip()
    return year if year and year != "N/A" else ""


def _engagement_total(entry: dict) -> int:
    if not isinstance(entry, dict):
        return 0
    return (
        max(int(entry.get("yt_views") or 0), 0)
        + max(int(entry.get("yt_likes") or 0), 0)
        + max(int(entry.get("yt_comments") or 0), 0)
    )


def build_video_spotlight_md(
    inventory: dict,
    max_items: int = 17,
    visible_pinned: int = 3,
    max_shorts: int = 15,
    visible_shorts: int = 5,
    max_podcasts: int = 20,
    visible_podcasts: int = 4,
    max_deep_dives: int = 20,
    visible_deep_dives: int = 4,
    pinned_videos_path: str | None = PINNED_VIDEOS_PATH,
) -> str:
    """
    Build a deterministic, zero-AI-token '## Featured and Recent Videos' section for v2-docs/index.md.
    - Permanently pinned videos (from data/pinned_videos.yaml + highlight_on_index entries) render
      as 16:9 spotlight cards with lazy-loaded YouTube thumbnails and zero iframes: 1 visible row
      of 3 cards on desktop + a 1-click CSS toggle revealing remaining pinned cards.
    - Quick-Hit Shorts strip shows 1 visible row of 5 vertical Shorts + a 1-click CSS toggle
      revealing up to 15 Shorts total.
    - Unified 16:9 Media Switcher (`Deep-Dive Podcasts` default tab | `Long-Form Deep Dives` 1-click tab)
      renders 4 visible cards + a 1-click CSS toggle expanding up to 20 items per tab with zero duplicates.
    - Folded Top Curated Talks drawers list up to 15 talks ranked numerically by
      (yt_views + yt_likes + yt_comments) with date and engagement metrics.
    """
    if not isinstance(inventory, dict):
        return ""

    effective_inv = merge_pinned_videos_into_inventory(inventory, pinned_videos_path=pinned_videos_path)

    raw_videos = []
    for url, entry in effective_inv.items():
        if not isinstance(entry, dict) or not entry.get("is_featured_video"):
            continue
        if str(entry.get("status") or "online").lower() == "dead":
            continue
        raw_videos.append((url, entry))

    if not raw_videos:
        return ""

    total_videos = len(raw_videos)
    ref_ts = max((_parse_discovered_ts(e.get("discovered_at")) for _, e in raw_videos), default=0.0)

    pinned = [
        (u, e) for u, e in raw_videos if bool(e.get("highlight_on_index"))
    ]
    unpinned = [
        (u, e) for u, e in raw_videos if not bool(e.get("highlight_on_index"))
    ]

    pinned.sort(
        key=lambda item: (
            0 if item[1].get("pinned_from_registry") else 1,
            item[1].get("video_order", 999),
            -_parse_discovered_ts(item[1].get("discovered_at")),
            -_parse_year_int(item[1].get("year")),
            -(item[1].get("stars") or 0),
            item[0],
        )
    )

    pinned_selected = []
    shorts_selected = []
    recent_selected = []
    seen_video_ids = set()
    seen_subtopics = set()
    seen_short_subtopics = set()

    for url, entry in pinned:
        if len(pinned_selected) >= max_items:
            break
        vid = extract_youtube_id(to_embed_url(url)) or url
        if vid in seen_video_ids:
            continue
        filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
        clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
        seen_video_ids.add(vid)
        seen_subtopics.add((filename, clean_tech))
        pinned_selected.append((url, entry))

    # Build Quick-Hit Shorts strip:
    # Row 1 (visible_shorts=5): pinned_shorts(row=1) + dynamic Shorts (1 per track)
    # Row 2 (expandable +5): pinned_shorts(row>=2) + remaining top-impact dynamic Shorts
    if max_shorts > 0:
        row1_pinned = [
            (u, e) for u, e in unpinned
            if bool(e.get("highlight_short")) and int(e.get("short_row", 1)) <= 1
        ]
        row2_pinned = [
            (u, e) for u, e in unpinned
            if bool(e.get("highlight_short")) and int(e.get("short_row", 1)) >= 2
        ]
        dynamic_shorts_pool = [
            (u, e) for u, e in unpinned
            if not bool(e.get("highlight_short"))
            and is_nubenetes_video(u, e)
            and is_short_video(u, e)
        ]

        def _pinned_short_key(item):
            return (
                0 if item[1].get("pinned_short_from_registry") else 1,
                item[1].get("short_order", item[1].get("video_order", 999)),
                -compute_video_impact_score(item[1], ref_ts),
                item[0],
            )

        row1_pinned.sort(key=_pinned_short_key)
        row2_pinned.sort(key=_pinned_short_key)
        dynamic_shorts_pool.sort(
            key=lambda item: (
                -compute_video_impact_score(item[1], ref_ts),
                -_engagement_total(item[1]),
                -_parse_discovered_ts(item[1].get("discovered_at")),
                -_parse_year_int(item[1].get("year")),
                -(item[1].get("stars") or 0),
                item[1].get("video_order", 999),
                item[0],
            )
        )

        row1_cap = min(visible_shorts, max_shorts)
        for url, entry in row1_pinned:
            if len(shorts_selected) >= row1_cap:
                break
            vid = extract_youtube_id(to_embed_url(url))
            if not vid or vid in seen_video_ids:
                continue
            filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
            clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
            seen_video_ids.add(vid)
            seen_short_subtopics.add((filename, clean_tech))
            shorts_selected.append((url, entry, True))

        row1_dynamic_tracks = set()
        spanish_dynamic_selected = 0
        max_spanish_dynamic = 3
        # Row 1 dynamic slots prefer English majority Shorts first
        for url, entry in dynamic_shorts_pool:
            if len(shorts_selected) >= row1_cap:
                break
            vid = extract_youtube_id(to_embed_url(url))
            if not vid or vid in seen_video_ids:
                continue
            is_sp_sh = is_spanish(entry.get("title", ""), entry.get("ai_summary") or entry.get("description") or "", entry.get("language", ""))
            if is_sp_sh:
                continue
            filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
            clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
            if (filename, clean_tech) in seen_short_subtopics or filename in row1_dynamic_tracks:
                continue
            seen_video_ids.add(vid)
            seen_short_subtopics.add((filename, clean_tech))
            row1_dynamic_tracks.add(filename)
            shorts_selected.append((url, entry, False))

        # Fill Rows 2 & 3 (slots visible_shorts .. max_shorts-1):
        # pinned row>=2 first, then balanced mix (majority English + up to 3 top Spanish Shorts)
        if max_shorts > len(shorts_selected):
            for url, entry in row2_pinned:
                if len(shorts_selected) >= max_shorts:
                    break
                vid = extract_youtube_id(to_embed_url(url))
                if not vid or vid in seen_video_ids:
                    continue
                filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
                clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
                seen_video_ids.add(vid)
                seen_short_subtopics.add((filename, clean_tech))
                shorts_selected.append((url, entry, True))

            en_dynamic = [
                (u, e) for u, e in dynamic_shorts_pool
                if not is_spanish(e.get("title", ""), e.get("ai_summary") or e.get("description") or "", e.get("language", ""))
            ]
            es_dynamic = [
                (u, e) for u, e in dynamic_shorts_pool
                if is_spanish(e.get("title", ""), e.get("ai_summary") or e.get("description") or "", e.get("language", ""))
            ]
            # Reserve up to max_spanish_dynamic slots for top Spanish Shorts (when available)
            es_quota = min(max_spanish_dynamic, len(es_dynamic), max(max_shorts - len(shorts_selected) - 1, 0))
            en_target = max_shorts - es_quota

            for pass_strict in (True, False):
                for url, entry in en_dynamic:
                    if len(shorts_selected) >= en_target:
                        break
                    vid = extract_youtube_id(to_embed_url(url))
                    if not vid or vid in seen_video_ids:
                        continue
                    filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
                    clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
                    if pass_strict and (filename, clean_tech) in seen_short_subtopics:
                        continue
                    seen_video_ids.add(vid)
                    seen_short_subtopics.add((filename, clean_tech))
                    shorts_selected.append((url, entry, False))

            for pass_strict in (True, False):
                for url, entry in es_dynamic:
                    if len(shorts_selected) >= max_shorts or spanish_dynamic_selected >= max_spanish_dynamic:
                        break
                    vid = extract_youtube_id(to_embed_url(url))
                    if not vid or vid in seen_video_ids:
                        continue
                    filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
                    clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
                    if pass_strict and (filename, clean_tech) in seen_short_subtopics:
                        continue
                    seen_video_ids.add(vid)
                    seen_short_subtopics.add((filename, clean_tech))
                    spanish_dynamic_selected += 1
                    shorts_selected.append((url, entry, False))

            # If still below max_shorts, backfill with remaining English Shorts
            for url, entry in en_dynamic:
                if len(shorts_selected) >= max_shorts:
                    break
                vid = extract_youtube_id(to_embed_url(url))
                if not vid or vid in seen_video_ids:
                    continue
                seen_video_ids.add(vid)
                shorts_selected.append((url, entry, False))

    def _select_balanced_media(
        candidates: list[tuple[str, dict]],
        max_total: int,
        target_es: int,
        pinned_first: list[tuple[str, dict]] | None = None,
    ) -> list[tuple[str, dict, bool]]:
        """Select up to `max_total` distinct non-duplicate items with EN/ES balance & topic diversity."""
        selected: list[tuple[str, dict, bool]] = []
        seen_subtopics_local: set[tuple[str, str]] = set()
        if max_total <= 0:
            return selected

        en_cnt = 0
        es_cnt = 0

        for url, entry in (pinned_first or []):
            if len(selected) >= max_total:
                break
            vid = extract_youtube_id(to_embed_url(url))
            if not vid or vid in seen_video_ids:
                continue
            raw_sum = entry.get("ai_summary") or entry.get("description") or ""
            sp = is_spanish(entry.get("title", ""), raw_sum, entry.get("language", ""))
            filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
            clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
            seen_video_ids.add(vid)
            seen_subtopics_local.add((filename, clean_tech))
            selected.append((url, entry, True))
            if sp:
                es_cnt += 1
            else:
                en_cnt += 1

        en_dyn = []
        es_dyn = []
        for url, entry in candidates:
            vid = extract_youtube_id(to_embed_url(url))
            if not vid or vid in seen_video_ids:
                continue
            raw_sum = entry.get("ai_summary") or entry.get("description") or ""
            if is_spanish(entry.get("title", ""), raw_sum, entry.get("language", "")):
                es_dyn.append((url, entry))
            else:
                en_dyn.append((url, entry))

        target_en = max_total - min(target_es, max_total)

        def _take_from_pool(pool: list[tuple[str, dict]], limit_fn, strict_subtopic: bool) -> bool:
            for url, entry in pool:
                if len(selected) >= max_total or not limit_fn():
                    return False
                vid = extract_youtube_id(to_embed_url(url))
                if not vid or vid in seen_video_ids:
                    continue
                filename, _ = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
                clean_tech = (clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native").lower()
                if strict_subtopic and (filename, clean_tech) in seen_subtopics_local:
                    continue
                seen_video_ids.add(vid)
                seen_subtopics_local.add((filename, clean_tech))
                selected.append((url, entry, False))
                return True
            return False

        # Interleave EN & ES in balanced ratio while enforcing subtopic diversity first
        for strict in (True, False):
            progressed = True
            while len(selected) < max_total and progressed:
                progressed = False
                if en_cnt < target_en:
                    if _take_from_pool(en_dyn, lambda: en_cnt < target_en, strict):
                        en_cnt += 1
                        progressed = True
                if len(selected) >= max_total:
                    break
                if es_cnt < target_es:
                    if _take_from_pool(es_dyn, lambda: es_cnt < target_es, strict):
                        es_cnt += 1
                        progressed = True

        # Backfill any remaining capacity regardless of target split so we fill up to max_total
        for pool in (en_dyn, es_dyn):
            for url, entry in pool:
                if len(selected) >= max_total:
                    break
                vid = extract_youtube_id(to_embed_url(url))
                if not vid or vid in seen_video_ids:
                    continue
                seen_video_ids.add(vid)
                selected.append((url, entry, False))

        return selected

    def _media_sort_key(item: tuple[str, dict]):
        return (
            -compute_video_impact_score(item[1], ref_ts),
            -_engagement_total(item[1]),
            -_parse_discovered_ts(item[1].get("discovered_at")),
            -_parse_year_int(item[1].get("year")),
            -(item[1].get("stars") or 0),
            item[1].get("video_order", 999),
            item[0],
        )

    # Tab 1 (default): Deep-Dive Architectural Podcasts (4 visible + 16 expandable = 20, 50/50 EN/ES)
    podcasts_selected: list[tuple[str, dict, bool]] = []
    if max_podcasts > 0:
        pinned_pod_pool = [
            (u, e)
            for u, e in unpinned
            if bool(e.get("highlight_podcast")) and not is_short_video(u, e)
        ]
        pinned_pod_pool.sort(
            key=lambda item: (
                0 if item[1].get("pinned_podcast_from_registry") else 1,
                item[1].get("podcast_order", item[1].get("video_order", 999)),
                -compute_video_impact_score(item[1], ref_ts),
                item[0],
            )
        )
        dyn_pod_pool = [
            (u, e)
            for u, e in unpinned
            if not bool(e.get("highlight_podcast"))
            and is_nubenetes_video(u, e)
            and is_podcast_video(u, e)
        ]
        dyn_pod_pool.sort(key=_media_sort_key)
        podcasts_selected = _select_balanced_media(
            dyn_pod_pool,
            max_total=max_podcasts,
            target_es=max_podcasts // 2,
            pinned_first=pinned_pod_pool,
        )

    # Tab 2 (1-click switch): Strictly @nubenetes NotebookLM Long-Form Deep Dives (4 + 16 = 20, non-short & non-podcast)
    deep_dives_selected: list[tuple[str, dict, bool]] = []
    if max_deep_dives > 0:
        dyn_deep_pool = [
            (u, e)
            for u, e in unpinned
            if not bool(e.get("highlight_podcast"))
            and is_nubenetes_video(u, e)
            and not is_short_video(u, e)
            and not is_podcast_video(u, e)
        ]
        dyn_deep_pool.sort(key=_media_sort_key)
        deep_dives_selected = _select_balanced_media(
            dyn_deep_pool,
            max_total=max_deep_dives,
            target_es=max(min(5, max_deep_dives // 4), 1),
            pinned_first=None,
        )

    # Build 5 Top-15 engagement-ranked buckets (individual YouTube videos only):
    # 1. Nubenetes EN Shorts | 2. Nubenetes EN Long | 3. Nubenetes ES Shorts
    # 4. Nubenetes ES Long   | 5. External Community Videos (non-NotebookLM)
    def _rank_bucket(candidates: list[tuple[str, dict]], limit: int = 15) -> list[tuple[str, dict]]:
        candidates.sort(
            key=lambda item: (
                -_engagement_total(item[1]),
                -int(item[1].get("yt_views") or 0),
                -int(item[1].get("yt_likes") or 0),
                -int(item[1].get("yt_comments") or 0),
                -compute_video_impact_score(item[1], ref_ts),
                -_parse_discovered_ts(item[1].get("discovered_at")),
                item[1].get("video_order", 999),
                item[0],
            )
        )
        picked = []
        local_seen = set()
        for u, e in candidates:
            if len(picked) >= limit:
                break
            vid = extract_youtube_id(to_embed_url(u))
            if not vid or vid in local_seen:
                continue
            local_seen.add(vid)
            picked.append((u, e))
        return picked

    nub_en_shorts_raw = []
    nub_en_long_raw = []
    nub_es_shorts_raw = []
    nub_es_long_raw = []
    nub_podcasts_raw = []
    external_raw = []

    for u, e in raw_videos:
        vid = extract_youtube_id(to_embed_url(u))
        if not vid:
            continue
        raw_sum = e.get("ai_summary") or e.get("description") or ""
        sp = is_spanish(e.get("title", ""), raw_sum, e.get("language", ""))
        sh = is_short_video(u, e)
        pod = is_podcast_video(u, e)
        if not is_nubenetes_video(u, e):
            if is_technical_engineering_video(u, e):
                external_raw.append((u, e))
        elif pod:
            nub_podcasts_raw.append((u, e))
        elif sp and sh:
            nub_es_shorts_raw.append((u, e))
        elif sp and not sh:
            nub_es_long_raw.append((u, e))
        elif not sp and sh:
            nub_en_shorts_raw.append((u, e))
        else:
            nub_en_long_raw.append((u, e))

    drawer_limit = max(min(max_items, 15), 1)
    ranked_drawers = [
        (
            "nubenetes-en-shorts",
            "⚡ Top {n} Nubenetes Shorts (English · Views + Likes + Comments)",
            _rank_bucket(nub_en_shorts_raw, limit=drawer_limit),
            "No English Nubenetes Shorts indexed yet.",
        ),
        (
            "nubenetes-en-long",
            "🎬 Top {n} Nubenetes Deep Dives (English · Views + Likes + Comments)",
            _rank_bucket(nub_en_long_raw, limit=drawer_limit),
            "No English Nubenetes long-form talks indexed yet.",
        ),
        (
            "nubenetes-es-shorts",
            "⚡ Top {n} Nubenetes Shorts (Spanish · Views + Likes + Comments)",
            _rank_bucket(nub_es_shorts_raw, limit=drawer_limit),
            "No Spanish Nubenetes Shorts indexed yet.",
        ),
        (
            "nubenetes-es-long",
            "🎬 Top {n} Nubenetes Deep Dives (Spanish · Views + Likes + Comments)",
            _rank_bucket(nub_es_long_raw, limit=drawer_limit),
            "No Spanish Nubenetes long-form talks indexed yet.",
        ),
        (
            "nubenetes-podcasts",
            "🎙️ Top {n} Nubenetes Podcasts (English & Spanish · Views + Likes + Comments)",
            _rank_bucket(nub_podcasts_raw, limit=drawer_limit),
            "No Nubenetes Podcasts indexed yet.",
        ),
        (
            "external-curated",
            "🌍 Top {n} Community & External Videos in Nubenetes (Non-NotebookLM · Views + Likes + Comments)",
            _rank_bucket(external_raw, limit=drawer_limit),
            "No external curated videos indexed yet.",
        ),
    ]

    if (
        not pinned_selected
        and not shorts_selected
        and not podcasts_selected
        and not deep_dives_selected
        and not any(items for _, _, items, _ in ranked_drawers)
    ):
        return ""

    # If no videos are explicitly pinned, promote up to 2 top external/long videos into the spotlight row
    if not pinned_selected:
        fallback_pool = ranked_drawers[4][2] or ranked_drawers[1][2] or ranked_drawers[0][2]
        pinned_selected = fallback_pool[:2]

    def _resolve_video_links(url: str, entry: dict) -> tuple[str, str, str, str]:
        embed_url = to_embed_url(url)
        video_id = extract_youtube_id(embed_url)
        filename, theme_title = get_target_file(
            entry.get("category", "General"),
            entry.get("technology", "Cloud Native"),
        )
        hub_slug = filename[:-3] if filename.endswith(".md") else filename
        clean_tech = clean_header(entry.get("technology", "Cloud Native")) or "Cloud Native"
        if entry.get("hub_href"):
            hub_href = str(entry["hub_href"]).strip()
            watch_href = f"https://www.youtube.com/watch?v={video_id}" if video_id else url
        elif video_id:
            hub_href = f"/videos/{hub_slug}/#video-{video_id}"
            watch_href = f"https://www.youtube.com/watch?v={video_id}"
        elif extract_playlist_id(url):
            hub_href = f"/videos/{hub_slug}/#playlist-{extract_playlist_id(url)}"
            watch_href = url
        else:
            hub_href = f"/videos/{hub_slug}/#{get_slug(clean_tech)}"
            watch_href = url
        return video_id or "", theme_title, hub_href, watch_href

    extra_pinned_count = max(len(pinned_selected) - visible_pinned, 0)
    lines = [
        VIDEO_SPOTLIGHT_START,
        "",
        "## Featured and Recent Videos",
        "",
        '<div class="video-spotlight-section">',
    ]
    if extra_pinned_count > 0:
        lines.append('<input type="checkbox" id="spotlight-expand-more" class="video-spotlight-toggle" />')
    lines.append('<div class="video-spotlight-grid">')

    for idx, (url, entry) in enumerate(pinned_selected):
        video_id, theme_title, hub_href, watch_href = _resolve_video_links(url, entry)
        safe_title = _sanitize_link_title(entry.get("title", "YouTube Video"))
        html_title = html.escape(safe_title)
        raw_summary = entry.get("ai_summary") or entry.get("description") or ""
        is_sp = is_spanish(entry.get("title", ""), raw_summary, entry.get("language", ""))
        year = str(entry.get("year") or "").strip()
        year_part = f" · {year}" if year and year != "N/A" else ""
        label_str = _shorten_spotlight_label(entry)
        meta_parts = [theme_title + year_part]
        if label_str and label_str.lower() != theme_title.lower():
            meta_parts.append(label_str)
        views_label = format_compact_views(entry.get("yt_views", 0))
        if views_label:
            meta_parts.append(f"{views_label} views")
        if is_sp:
            meta_parts.append("[SPANISH CONTENT]")
        meta_html = html.escape(" · ".join(meta_parts))
        takeaway_html = html.escape(_one_line_takeaway(raw_summary, max_len=165))
        badge_text = html.escape(str(entry.get("pin_badge") or "PINNED"))
        lang_code = "ES" if is_sp else "EN"
        lang_badge = f'<span class="video-spotlight-card__lang">{lang_code}</span>'
        dur_str = _format_video_duration(entry)
        dur_badge = f'<span class="video-spotlight-card__duration">{html.escape(dur_str)}</span>' if dur_str else ""

        thumb_id = video_id or str(entry.get("thumb_video_id") or "").strip()
        if not thumb_id:
            m_v = re.search(r"[?&]v=([A-Za-z0-9_-]{11})", url or "")
            if m_v:
                thumb_id = m_v.group(1)
        if thumb_id:
            open_title = f"Open {html_title} in Video Hub"
            play_label = "▶ Watch" if video_id else ("▶ Open Series" if "series" in safe_title.lower() else "▶ Open Course")
            media_lines = [
                f'<a href="{hub_href}" class="video-spotlight-card__media" title="{open_title}">',
                f'<img src="https://i.ytimg.com/vi/{thumb_id}/hqdefault.jpg" alt="{html_title}" loading="lazy" decoding="async" class="video-spotlight-card__thumb" />',
                f'<span class="video-spotlight-card__badge">📌 {badge_text}</span>',
                lang_badge,
            ]
            if dur_badge:
                media_lines.append(dur_badge)
            media_lines.extend([
                f'<span class="video-spotlight-card__play" aria-hidden="true">{play_label}</span>',
                '</a>',
            ])
        else:
            media_lines = [
                f'<a href="{hub_href}" class="video-spotlight-card__media video-spotlight-card__media--playlist" title="Open {html_title} in Video Hub">',
                f'<span class="video-spotlight-card__badge">📌 {badge_text}</span>',
                lang_badge,
                '<span class="video-spotlight-card__play" aria-hidden="true">▶ Open Series</span>',
                '</a>',
            ]

        extra_cls = " video-spotlight-card--extra" if idx >= visible_pinned else ""
        lines.append(f'<div class="video-spotlight-card{extra_cls}">')
        lines.extend(media_lines)
        lines.extend([
            '<div class="video-spotlight-card__body">',
            f'<div class="video-spotlight-card__meta" title="{meta_html}">{meta_html}</div>',
            f'<div class="video-spotlight-card__title"><a href="{hub_href}">{html_title}</a></div>',
            f'<p class="video-spotlight-card__summary">{takeaway_html}</p>',
            '<div class="video-spotlight-card__actions">',
            f'<a href="{hub_href}" class="video-spotlight-card__cta" title="Open {html_title} in Video Hub">▶ Video Hub</a>',
            f'<a href="{watch_href}" class="video-spotlight-card__yt" target="_blank" rel="noopener noreferrer">YouTube ↗</a>',
            '</div>',
            '</div>',
            '</div>',
        ])

    lines.append("</div>")
    if extra_pinned_count > 0:
        lines.append(
            f'<label for="spotlight-expand-more" class="video-shorts-showmore video-spotlight-showmore">'
            f'<span class="video-shorts-showmore__more">▼ Show {extra_pinned_count} more Pinned</span>'
            f'<span class="video-shorts-showmore__less">▲ Show fewer Pinned</span>'
            f'</label>'
        )

    if shorts_selected:
        extra_shorts_count = max(len(shorts_selected) - visible_shorts, 0)
        lines.extend([
            '<div class="video-shorts-strip">',
            '<div class="video-shorts-header">',
            '<span class="video-shorts-header__title">⚡ Quick-Hit Architectural Shorts</span>',
            '<span class="video-shorts-header__sub">60-second signals · Pinned + Top Impact</span>',
            '</div>',
        ])
        if extra_shorts_count > 0:
            lines.append('<input type="checkbox" id="shorts-expand-more" class="video-shorts-toggle" />')
        lines.append('<div class="video-shorts-grid">')
        for idx, (url, entry, is_pinned_short) in enumerate(shorts_selected):
            video_id, theme_title, _, watch_href = _resolve_video_links(url, entry)
            short_yt_href = f"https://www.youtube.com/shorts/{video_id}" if video_id else watch_href
            safe_title = _sanitize_link_title(entry.get("title", "YouTube Short"))
            short_title = re.sub(r'\s*\((Short|\d{1,2}:\d{2})\)\s*', ' ', safe_title, flags=re.I).strip()
            short_title = re.sub(r'\s+', ' ', short_title)
            html_title = html.escape(short_title)
            raw_badge = str(entry.get("short_badge") or ("PINNED SHORT" if is_pinned_short else "SHORT"))
            badge_prefix = "📌 " if is_pinned_short else ("🆕 " if _is_fresh_video(entry, ref_ts) else "⚡ ")
            badge_html = html.escape(raw_badge)
            is_sp_card = is_spanish(entry.get("title", ""), entry.get("ai_summary") or entry.get("description") or "", entry.get("language", ""))
            lang_pill = '<span class="video-short-card__lang">ES</span>' if is_sp_card else ""
            dur_str = _format_video_duration(entry)
            dur_html = f'<span class="video-short-card__duration">{html.escape(dur_str)}</span>' if dur_str else ""
            views_label = format_compact_views(entry.get("yt_views", 0))
            meta_parts = [theme_title]
            if views_label:
                meta_parts.append(f"{views_label} views")
            meta_html = html.escape(" · ".join(meta_parts))
            extra_cls = " video-short-card--extra" if idx >= visible_shorts else ""
            card_lines = [
                f'<div class="video-short-card{extra_cls}">',
                f'<a href="{short_yt_href}" target="_blank" rel="noopener noreferrer" class="video-short-card__media" title="Watch {html_title} on YouTube">',
                f'<img src="https://i.ytimg.com/vi/{video_id}/hqdefault.jpg" alt="{html_title}" loading="lazy" decoding="async" class="video-short-card__thumb" />',
                f'<span class="video-short-card__badge">{badge_prefix}{badge_html}</span>',
            ]
            if lang_pill:
                card_lines.append(lang_pill)
            if dur_html:
                card_lines.append(dur_html)
            card_lines.extend([
                '<span class="video-short-card__play" aria-hidden="true">▶</span>',
                '</a>',
                '<div class="video-short-card__body">',
                f'<div class="video-short-card__title"><a href="{short_yt_href}" target="_blank" rel="noopener noreferrer">{html_title}</a></div>',
                f'<div class="video-short-card__meta">{meta_html}</div>',
                '</div>',
                '</div>',
            ])
            lines.extend(card_lines)
        lines.append("</div>")
        if extra_shorts_count > 0:
            lines.append(
                f'<label for="shorts-expand-more" class="video-shorts-showmore">'
                f'<span class="video-shorts-showmore__more">▼ Show {extra_shorts_count} more Shorts</span>'
                f'<span class="video-shorts-showmore__less">▲ Show fewer Shorts</span>'
                f'</label>'
            )
        lines.append("</div>")

    if podcasts_selected or deep_dives_selected:
        def _render_media_panel(
            panel_cls: str,
            toggle_id: str,
            items: list[tuple[str, dict, bool]],
            visible_count: int,
            item_noun_plural: str,
            is_podcast_panel: bool,
        ) -> list[str]:
            p_lines = [f'<div class="video-media-panel {panel_cls}">']
            extra_cnt = max(len(items) - visible_count, 0)
            if extra_cnt > 0:
                p_lines.append(f'<input type="checkbox" id="{toggle_id}" class="video-media-expand-toggle" />')
            p_lines.append('<div class="video-media-grid">')
            for idx, (url, entry, is_pinned_item) in enumerate(items):
                video_id, theme_title, hub_href, watch_href = _resolve_video_links(url, entry)
                raw_title = str(entry.get("title") or ("Architectural Podcast" if is_podcast_panel else "Architectural Deep Dive"))
                clean_t = _sanitize_link_title(raw_title)
                clean_t = re.sub(r'^\s*Podcast:\s*', '', clean_t, flags=re.I).strip()
                clean_t = re.sub(r'\s*\((?:NotebookLM\s+)?Podcast(?:\s*\|\s*[^)]*)?\)\s*$', '', clean_t, flags=re.I).strip()
                clean_t = re.sub(r'\s*\|\s*(?:ALZ 2026 Podcast|Masterclass en Español Podcast)\s*$', '', clean_t, flags=re.I).strip()
                html_title = html.escape(clean_t or raw_title)
                raw_sum = entry.get("ai_summary") or entry.get("description") or ""
                is_sp_card = is_spanish(raw_title, raw_sum, entry.get("language", ""))
                lang_pill = f'<span class="video-media-card__lang">{"ES" if is_sp_card else "EN"}</span>'
                dur_str = _format_video_duration(entry)
                dur_html = f'<span class="video-media-card__duration">{html.escape(dur_str)}</span>' if dur_str else ""
                views_label = format_compact_views(entry.get("yt_views", 0))
                meta_parts = [theme_title]
                if views_label:
                    meta_parts.append(f"{views_label} views")
                meta_html = html.escape(" · ".join(meta_parts))
                extra_cls = " video-media-card--extra" if idx >= visible_count else ""

                if is_podcast_panel:
                    pl_id = str(entry.get("podcast_playlist_id") or ("PLB-3xSV3dAoU" if is_sp_card else "PLBMAtCXWYfZA")).strip()
                    card_href = f"https://www.youtube.com/watch?v={video_id}&amp;list={pl_id}" if video_id else watch_href
                    link_attrs = ' target="_blank" rel="noopener noreferrer"'
                    raw_badge = str(entry.get("podcast_badge") or ("PINNED PODCAST" if is_pinned_item else ("ES PODCAST" if is_sp_card else "EN PODCAST")))
                    badge_prefix = "📌 " if is_pinned_item else "🎙️ "
                    play_sym = "🎙️"
                else:
                    card_href = hub_href if video_id else watch_href
                    link_attrs = "" if video_id else ' target="_blank" rel="noopener noreferrer"'
                    raw_badge = "🆕 DEEP DIVE" if _is_fresh_video(entry, ref_ts) else "🎬 DEEP DIVE"
                    badge_prefix = ""
                    play_sym = "▶"

                badge_html = html.escape(raw_badge)
                thumb_src = f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg" if video_id else "https://i.ytimg.com/vi/9O1hM2fqfvI/mqdefault.jpg"
                card_cls = " video-media-card--podcast" if is_podcast_panel else " video-media-card--deepdive"
                p_lines.extend([
                    f'<div class="video-media-card{card_cls}{extra_cls}">',
                    f'<a href="{card_href}"{link_attrs} class="video-media-card__media" title="Open {html_title}">',
                    f'<img src="{thumb_src}" alt="{html_title}" loading="lazy" decoding="async" class="video-media-card__thumb" />',
                    f'<span class="video-media-card__badge">{badge_prefix}{badge_html}</span>',
                    lang_pill,
                ])
                if dur_html:
                    p_lines.append(dur_html)
                p_lines.extend([
                    f'<span class="video-media-card__play" aria-hidden="true">{play_sym}</span>',
                    '</a>',
                    '<div class="video-media-card__body">',
                    f'<div class="video-media-card__title"><a href="{card_href}"{link_attrs}>{html_title}</a></div>',
                    f'<div class="video-media-card__meta">{meta_html}</div>',
                    '</div>',
                    '</div>',
                ])
            p_lines.append('</div>')
            if extra_cnt > 0:
                p_lines.append(
                    f'<label for="{toggle_id}" class="video-shorts-showmore video-media-showmore">'
                    f'<span class="video-shorts-showmore__more">▼ Show {extra_cnt} more {item_noun_plural}</span>'
                    f'<span class="video-shorts-showmore__less">▲ Show fewer {item_noun_plural}</span>'
                    f'</label>'
                )
            p_lines.append('</div>')
            return p_lines

        pod_count = len(podcasts_selected)
        deep_count = len(deep_dives_selected)
        pod_checked = " checked" if podcasts_selected else ""
        deep_checked = " checked" if (deep_dives_selected and not podcasts_selected) else ""

        lines.append('<div class="video-media-tabs">')
        if podcasts_selected:
            lines.append(f'<input type="radio" name="nubenetes-media-tab" id="media-tab-podcasts" class="video-media-tabs__radio"{pod_checked} />')
        if deep_dives_selected:
            lines.append(f'<input type="radio" name="nubenetes-media-tab" id="media-tab-deepdives" class="video-media-tabs__radio"{deep_checked} />')
        lines.extend([
            '<div class="video-media-tabs__bar">',
            '<div class="video-media-tabs__pills">',
        ])
        if podcasts_selected:
            lines.append(
                f'<label for="media-tab-podcasts" class="video-media-tabs__pill video-media-tabs__pill--podcasts">🎙️ Nubenetes Podcasts <span class="video-media-tabs__count">{pod_count}</span></label>'
            )
        if deep_dives_selected:
            lines.append(
                f'<label for="media-tab-deepdives" class="video-media-tabs__pill video-media-tabs__pill--deepdives">🎬 Nubenetes Deep Dives <span class="video-media-tabs__count">{deep_count}</span></label>'
            )
        lines.extend([
            '</div>',
            '<div class="video-media-tabs__actions">',
            '<a href="https://www.youtube.com/playlist?list=PLBMAtCXWYfZA" target="_blank" rel="noopener noreferrer" class="video-media-tabs__action video-media-tabs__action--podcasts">🎧 EN Playlist (32) ↗</a>',
            '<a href="https://www.youtube.com/playlist?list=PLB-3xSV3dAoU" target="_blank" rel="noopener noreferrer" class="video-media-tabs__action video-media-tabs__action--podcasts">🇪🇸 ES Playlist (34) ↗</a>',
            '<a href="/videos/" class="video-media-tabs__action video-media-tabs__action--deepdives">🎥 All Video Tracks →</a>',
            '</div>',
            '</div>',
        ])
        if podcasts_selected:
            lines.extend(_render_media_panel(
                "video-media-panel--podcasts",
                "podcasts-expand-more",
                podcasts_selected,
                visible_podcasts,
                "Podcasts",
                is_podcast_panel=True,
            ))
        if deep_dives_selected:
            lines.extend(_render_media_panel(
                "video-media-panel--deepdives",
                "deepdives-expand-more",
                deep_dives_selected,
                visible_deep_dives,
                "Deep Dives",
                is_podcast_panel=False,
            ))
        lines.append('</div>')

    lines.append("</div>")
    lines.append("")

    lines.append('<div class="video-ranked-drawers" markdown="1">')
    lines.append("")
    for drawer_key, title_tpl, drawer_items, empty_msg in ranked_drawers:
        count = len(drawer_items)
        summary_label = title_tpl.format(n=count) if count > 0 else title_tpl.replace("Top {n} ", "")
        lines.append(
            f'<details class="devops-stack-details video-recent-details" data-video-drawer="{drawer_key}" markdown="1">'
        )
        lines.append(
            f'<summary class="devops-stack-summary video-recent-summary">{summary_label} · Click to expand</summary>'
        )
        lines.append("")
        if not drawer_items:
            lines.append(f"*{empty_msg}*")
        else:
            for rank, (url, entry) in enumerate(drawer_items, start=1):
                _, theme_title, hub_href, watch_href = _resolve_video_links(url, entry)
                safe_title = _sanitize_link_title(entry.get("title", "YouTube Video"))
                raw_summary = entry.get("ai_summary") or entry.get("description") or ""
                is_sp = is_spanish(entry.get("title", ""), raw_summary, entry.get("language", ""))
                date_str = _format_video_date(entry)
                dur_str = _format_video_duration(entry)
                fresh_tag = "🆕 " if _is_fresh_video(entry, ref_ts) else ""
                meta_tokens = [theme_title]
                if date_str:
                    meta_tokens.append(date_str)
                if dur_str:
                    meta_tokens.append(dur_str)
                v_cnt = max(int(entry.get("yt_views") or 0), 0)
                l_cnt = max(int(entry.get("yt_likes") or 0), 0)
                c_cnt = max(int(entry.get("yt_comments") or 0), 0)
                if v_cnt + l_cnt + c_cnt > 0:
                    stats_bits = [f"{_format_compact_count(v_cnt)} views"]
                    if l_cnt > 0:
                        stats_bits.append(f"{_format_compact_count(l_cnt)} likes")
                    if c_cnt > 0:
                        stats_bits.append(f"{_format_compact_count(c_cnt)} comments")
                    meta_tokens.append(" · ".join(stats_bits))
                meta_block = " · ".join(meta_tokens)
                lang_part = " `[SPANISH CONTENT]`" if is_sp else ""
                takeaway = _one_line_takeaway(raw_summary)
                takeaway_part = f" — {takeaway}" if takeaway else ""
                lines.append(
                    f"{rank}. {fresh_tag}**[{safe_title}]({hub_href})** (`{meta_block}`){lang_part}{takeaway_part} · [YouTube]({watch_href})"
                )
        lines.append("")
        lines.append("</details>")
        lines.append("")
    lines.append("</div>")
    lines.append("")

    lines.append('<div class="video-spotlight-footer">')
    lines.append(
        '<span class="video-spotlight-note">📌 Pinned talks, Shorts &amp; Podcasts managed in <code>data/pinned_videos.yaml</code> · ⚡ Dynamic picks ranked by recency &amp; YouTube engagement</span>'
    )
    lines.append(
        f'<a href="/videos/" class="video-spotlight-hub-btn">🎬 Explore all {total_videos} Curated Talks in Video Hub →</a>'
    )
    lines.append("</div>")
    lines.append("")
    jsonld_entries = (
        list(pinned_selected)
        + [(u, e) for u, e, _ in shorts_selected]
        + [(u, e) for u, e, _ in podcasts_selected[:visible_podcasts]]
        + [(u, e) for u, e, _ in deep_dives_selected[:visible_deep_dives]]
    )
    jsonld_tag = build_video_jsonld_script(jsonld_entries, list_name="Nubenetes Featured Cloud Native and AI Videos")
    if jsonld_tag:
        lines.append(jsonld_tag)
        lines.append("")
    lines.append(VIDEO_SPOTLIGHT_END)
    return "\n".join(lines)


def _duration_to_iso8601(dur_str: str) -> str:
    s = str(dur_str or "").strip()
    if not s:
        return ""
    if s.upper().startswith("PT"):
        return s.upper()
    parts = s.split(":")
    if not all(p.isdigit() for p in parts):
        return ""
    if len(parts) == 2:
        m, sec = int(parts[0]), int(parts[1])
        return f"PT{m}M{sec}S" if m > 0 else f"PT{sec}S"
    if len(parts) == 3:
        h, m, sec = int(parts[0]), int(parts[1]), int(parts[2])
        return f"PT{h}H{m}M{sec}S"
    return ""


def build_video_jsonld_script(
    video_entries: list[tuple[str, dict]],
    list_name: str = "Nubenetes Featured Cloud Native and AI Videos",
) -> str:
    """Emit a compact Schema.org ItemList of VideoObject JSON-LD entries for SEO."""
    items = []
    seen_ids = set()
    for url, entry in video_entries:
        if not isinstance(entry, dict):
            continue
        vid = extract_youtube_id(to_embed_url(url))
        if not vid or vid in seen_ids:
            continue
        seen_ids.add(vid)
        title = _sanitize_link_title(entry.get("title", "YouTube Video"))
        desc = _one_line_takeaway(entry.get("ai_summary") or entry.get("description") or title, max_len=240)
        date_str = _format_video_date(entry)
        upload_date = (
            str(entry.get("yt_published_at") or "").strip()
            or (f"{date_str}T00:00:00Z" if len(date_str) == 10 else "")
        )
        content_url = (
            f"https://www.youtube.com/shorts/{vid}"
            if is_short_video(url, entry)
            else f"https://www.youtube.com/watch?v={vid}"
        )
        video_obj = {
            "@type": "VideoObject",
            "name": title,
            "description": desc,
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
            "embedUrl": f"https://www.youtube.com/embed/{vid}",
            "contentUrl": content_url,
        }
        if upload_date:
            video_obj["uploadDate"] = upload_date
        iso_dur = _duration_to_iso8601(_format_video_duration(entry))
        if iso_dur:
            video_obj["duration"] = iso_dur
        views = max(int(entry.get("yt_views") or 0), 0)
        if views > 0:
            video_obj["interactionStatistic"] = {
                "@type": "InteractionCounter",
                "interactionType": {"@type": "WatchAction"},
                "userInteractionCount": views,
            }
        items.append({
            "@type": "ListItem",
            "position": len(items) + 1,
            "item": video_obj,
        })
    if not items:
        return ""
    payload = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": list_name,
        "numberOfItems": len(items),
        "itemListElement": items,
    }
    safe_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{safe_json}</script>'


def build_ranked_video_drawers_md(
    inventory: dict,
    max_items: int = 15,
    pinned_videos_path: str | None = PINNED_VIDEOS_PATH,
) -> tuple[str, list[tuple[str, dict]]]:
    """Build the 5 folded engagement-ranked Top-15 drawers (reusable on homepage & /videos/)."""
    if not isinstance(inventory, dict):
        return "", []
    effective_inv = merge_pinned_videos_into_inventory(inventory, pinned_videos_path=pinned_videos_path)
    raw_videos = [
        (u, e)
        for u, e in effective_inv.items()
        if isinstance(e, dict)
        and e.get("is_featured_video")
        and str(e.get("status") or "online").lower() != "dead"
    ]
    if not raw_videos:
        return "", []

    ref_ts = max((_parse_discovered_ts(e.get("discovered_at")) for _, e in raw_videos), default=0.0)

    def _rank(candidates: list[tuple[str, dict]], limit: int) -> list[tuple[str, dict]]:
        candidates.sort(
            key=lambda item: (
                -_engagement_total(item[1]),
                -int(item[1].get("yt_views") or 0),
                -int(item[1].get("yt_likes") or 0),
                -int(item[1].get("yt_comments") or 0),
                -compute_video_impact_score(item[1], ref_ts),
                -_parse_discovered_ts(item[1].get("discovered_at")),
                item[1].get("video_order", 999),
                item[0],
            )
        )
        picked, local_seen = [], set()
        for u, e in candidates:
            if len(picked) >= limit:
                break
            vid = extract_youtube_id(to_embed_url(u))
            if not vid or vid in local_seen:
                continue
            local_seen.add(vid)
            picked.append((u, e))
        return picked

    nub_en_sh, nub_en_lg, nub_es_sh, nub_es_lg, nub_pods, ext_all = [], [], [], [], [], []
    for u, e in raw_videos:
        if not extract_youtube_id(to_embed_url(u)):
            continue
        raw_sum = e.get("ai_summary") or e.get("description") or ""
        sp = is_spanish(e.get("title", ""), raw_sum, e.get("language", ""))
        sh = is_short_video(u, e)
        pod = is_podcast_video(u, e)
        if not is_nubenetes_video(u, e):
            if is_technical_engineering_video(u, e):
                ext_all.append((u, e))
        elif pod:
            nub_pods.append((u, e))
        elif sp and sh:
            nub_es_sh.append((u, e))
        elif sp and not sh:
            nub_es_lg.append((u, e))
        elif not sp and sh:
            nub_en_sh.append((u, e))
        else:
            nub_en_lg.append((u, e))

    limit = max(min(max_items, 15), 1)
    drawers = [
        ("nubenetes-en-shorts", "⚡ Top {n} Nubenetes Shorts (English · Views + Likes + Comments)", _rank(nub_en_sh, limit), "No English Nubenetes Shorts indexed yet."),
        ("nubenetes-en-long", "🎬 Top {n} Nubenetes Deep Dives (English · Views + Likes + Comments)", _rank(nub_en_lg, limit), "No English Nubenetes long-form talks indexed yet."),
        ("nubenetes-es-shorts", "⚡ Top {n} Nubenetes Shorts (Spanish · Views + Likes + Comments)", _rank(nub_es_sh, limit), "No Spanish Nubenetes Shorts indexed yet."),
        ("nubenetes-es-long", "🎬 Top {n} Nubenetes Deep Dives (Spanish · Views + Likes + Comments)", _rank(nub_es_lg, limit), "No Spanish Nubenetes long-form talks indexed yet."),
        ("nubenetes-podcasts", "🎙️ Top {n} Nubenetes Podcasts (English & Spanish · Views + Likes + Comments)", _rank(nub_pods, limit), "No Nubenetes Podcasts indexed yet."),
        ("external-curated", "🌍 Top {n} Community & External Videos in Nubenetes (Non-NotebookLM · Views + Likes + Comments)", _rank(ext_all, limit), "No external curated videos indexed yet."),
    ]

    out = ['<div class="video-ranked-drawers" markdown="1">', ""]
    top_sample = []
    for drawer_key, title_tpl, drawer_items, empty_msg in drawers:
        top_sample.extend(drawer_items[:3])
        count = len(drawer_items)
        summary_label = title_tpl.format(n=count) if count > 0 else title_tpl.replace("Top {n} ", "")
        out.append(f'<details class="devops-stack-details video-recent-details" data-video-drawer="{drawer_key}" markdown="1">')
        out.append(f'<summary class="devops-stack-summary video-recent-summary">{summary_label} · Click to expand</summary>')
        out.append("")
        if not drawer_items:
            out.append(f"*{empty_msg}*")
        else:
            for rank, (url, entry) in enumerate(drawer_items, start=1):
                vid = extract_youtube_id(to_embed_url(url)) or ""
                filename, theme_title = get_target_file(entry.get("category", "General"), entry.get("technology", "Cloud Native"))
                hub_slug = filename[:-3] if filename.endswith(".md") else filename
                hub_href = f"/videos/{hub_slug}/#video-{vid}"
                watch_href = f"https://www.youtube.com/watch?v={vid}" if vid else url
                safe_title = _sanitize_link_title(entry.get("title", "YouTube Video"))
                raw_summary = entry.get("ai_summary") or entry.get("description") or ""
                is_sp = is_spanish(entry.get("title", ""), raw_summary, entry.get("language", ""))
                date_str = _format_video_date(entry)
                dur_str = _format_video_duration(entry)
                fresh_tag = "🆕 " if _is_fresh_video(entry, ref_ts) else ""
                meta_tokens = [theme_title]
                if date_str:
                    meta_tokens.append(date_str)
                if dur_str:
                    meta_tokens.append(dur_str)
                v_cnt = max(int(entry.get("yt_views") or 0), 0)
                l_cnt = max(int(entry.get("yt_likes") or 0), 0)
                c_cnt = max(int(entry.get("yt_comments") or 0), 0)
                if v_cnt + l_cnt + c_cnt > 0:
                    stats_bits = [f"{_format_compact_count(v_cnt)} views"]
                    if l_cnt > 0:
                        stats_bits.append(f"{_format_compact_count(l_cnt)} likes")
                    if c_cnt > 0:
                        stats_bits.append(f"{_format_compact_count(c_cnt)} comments")
                    meta_tokens.append(" · ".join(stats_bits))
                meta_block = " · ".join(meta_tokens)
                lang_part = " `[SPANISH CONTENT]`" if is_sp else ""
                takeaway = _one_line_takeaway(raw_summary)
                takeaway_part = f" — {takeaway}" if takeaway else ""
                out.append(
                    f"{rank}. {fresh_tag}**[{safe_title}]({hub_href})** (`{meta_block}`){lang_part}{takeaway_part} · [YouTube]({watch_href})"
                )
        out.append("")
        out.append("</details>")
        out.append("")
    out.append("</div>")
    return "\n".join(out), top_sample


def refresh_index_video_spotlight(
    inventory: dict,
    index_path: str = "v2-docs/index.md",
    pinned_videos_path: str | None = PINNED_VIDEOS_PATH,
) -> bool:
    if not os.path.exists(index_path):
        return False
    spotlight_md = build_video_spotlight_md(inventory, pinned_videos_path=pinned_videos_path)
    if not spotlight_md:
        return False
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            content = f.read()
        if VIDEO_SPOTLIGHT_START in content and VIDEO_SPOTLIGHT_END in content:
            before, rest = content.split(VIDEO_SPOTLIGHT_START, 1)
            _, after = rest.split(VIDEO_SPOTLIGHT_END, 1)
            updated = f"{before}{spotlight_md}{after}"
            if updated != content:
                with open(index_path, "w", encoding="utf-8") as f:
                    f.write(updated)
            return True
    except Exception as e:
        log_event(f"[WARN] refresh video spotlight in {index_path}: {str(e)[:100]}")
    return False


def _resolve_playlist_thumbnail(plist_id: str | None, v_item: dict, all_videos: list[dict]) -> str:
    """Resolve a real YouTube thumbnail URL deterministically for a playlist poster card."""
    explicit_thumb = str(v_item.get("thumb_video_id") or "").strip()
    if explicit_thumb:
        return f"https://img.youtube.com/vi/{explicit_thumb}/hqdefault.jpg"

    episodes = []
    for ep in all_videos:
        evid = extract_youtube_id(ep.get("url", ""))
        if evid:
            episodes.append((evid, ep))
    if not episodes:
        return ""

    if plist_id:
        for evid, ep in episodes:
            if f"list={plist_id}" in str(ep.get("raw_url") or "") or str(ep.get("podcast_playlist_id") or "").strip() == plist_id:
                return f"https://img.youtube.com/vi/{evid}/hqdefault.jpg"

    target_is_nub = is_nubenetes_video(v_item.get("raw_url", ""), v_item)
    target_tech = (clean_header(v_item.get("technology") or "") or "").lower()
    generic_techs = {"cloud native", "kubernetes", "general", "devops", ""}
    if target_tech not in generic_techs:
        for evid, ep in episodes:
            if is_nubenetes_video(ep.get("raw_url", ""), ep) != target_is_nub:
                continue
            ep_tech = (clean_header(ep.get("technology") or "") or "").lower()
            if ep_tech == target_tech:
                return f"https://img.youtube.com/vi/{evid}/hqdefault.jpg"

    stop_words = {
        "nubenetes", "guide", "architecture", "architectural", "series", "playlist",
        "cloud", "native", "enterprise", "complete", "production", "2026", "2025",
        "part", "with", "from", "deep", "dive",
    }

    def _sig_tokens(text: str) -> set[str]:
        return {
            w for w in re.findall(r"[a-z0-9]{4,}", str(text or "").lower())
            if w not in stop_words
        }

    target_tokens = _sig_tokens(f"{v_item.get('title', '')} {v_item.get('technology', '')}")
    best_vid = ""
    best_score = 0
    if len(target_tokens) >= 2:
        for evid, ep in episodes:
            if is_nubenetes_video(ep.get("raw_url", ""), ep) != target_is_nub:
                continue
            ep_tokens = _sig_tokens(f"{ep.get('title', '')} {ep.get('technology', '')}")
            score = len(target_tokens & ep_tokens)
            if score > best_score:
                best_score = score
                best_vid = evid
    if best_score >= 2 and best_vid:
        return f"https://img.youtube.com/vi/{best_vid}/hqdefault.jpg"
    return ""


def generate_v2_videos():
    from src.inventory_manager import load_inventory
    inventory = merge_pinned_videos_into_inventory(load_inventory())

    featured_videos = []
    for url, entry in inventory.items():
        if entry.get("is_featured_video"):
            featured_videos.append({
                "url": to_embed_url(url),
                "raw_url": url,
                "title": entry.get("title", "YouTube Video"),
                "category": entry.get("category", "General"),
                "technology": entry.get("technology", "Cloud Native"),
                "summary": entry.get("ai_summary", entry.get("description", "")),
                "video_order": entry.get("video_order", 999),
                "year": entry.get("year", "N/A"),
                "highlight_on_index": bool(entry.get("highlight_on_index")),
                "discovered_at": entry.get("discovered_at", ""),
                "stars": entry.get("stars") or 0,
                "language": entry.get("language", ""),
                "company": entry.get("company", ""),
                "source_provenance": entry.get("source_provenance", ""),
                "is_nubenetes": bool(entry.get("is_nubenetes")),
                "thumb_video_id": entry.get("thumb_video_id", ""),
                "yt_duration": entry.get("yt_duration", ""),
                "is_short": bool(entry.get("is_short")) or bool(entry.get("highlight_short")),
                "is_podcast": bool(entry.get("is_podcast")) or bool(entry.get("highlight_podcast")),
                "podcast_playlist_id": entry.get("podcast_playlist_id", ""),
            })

    if not featured_videos:
        print("No featured videos found in inventory.")
        return

    # Supplement missing /videos/ hub playlists so all 76 tracks exist in Learning Dimensions
    # without mutating data/inventory.yaml.
    existing_plist_ids = set()
    for fv in featured_videos:
        pid = extract_playlist_id(fv["url"]) or extract_playlist_id(fv["raw_url"])
        if pid:
            existing_plist_ids.add(pid)
    for sup in HUB_PLAYLIST_SUPPLEMENT:
        sup_pid = extract_playlist_id(sup["raw_url"])
        if sup_pid and sup_pid in existing_plist_ids:
            continue
        featured_videos.append({
            "url": to_embed_url(sup["raw_url"]),
            "raw_url": sup["raw_url"],
            "title": sup["title"],
            "category": sup["category"],
            "technology": sup["technology"],
            "summary": sup["summary"],
            "video_order": sup.get("video_order", 20),
            "year": sup.get("year", "2026"),
            "highlight_on_index": False,
            "discovered_at": "",
            "stars": sup.get("stars", 5),
            "language": sup.get("language", "English"),
            "company": sup.get("company", ""),
            "source_provenance": sup.get("source_provenance", ""),
            "is_nubenetes": bool(sup.get("is_nubenetes")),
            "thumb_video_id": sup.get("thumb_video_id", ""),
            "yt_duration": "",
            "is_short": False,
            "is_podcast": False,
            "podcast_playlist_id": "",
        })
        if sup_pid:
            existing_plist_ids.add(sup_pid)

    # Delete old videos.md if it exists
    old_videos_file = "v2-docs/videos.md"
    if os.path.exists(old_videos_file):
        os.remove(old_videos_file)
        print(f"Removed legacy {old_videos_file}")

    os.makedirs(VIDEOS_DIR, exist_ok=True)

    # Group videos by target Learning Dimension file and track playlist -> dimension mapping
    dim_meta = [
        ("ai-agents.md", "ai-agents", "AI Agents and MCP", "AI Agents & MCP", "🤖", "purple", "Agentic architectures, AI SRE & autonomous ops, GraphRAG, and MCP security."),
        ("devops-iac.md", "devops-iac", "DevOps, IaC, and SRE", "DevOps, IaC & SRE", "🛠️", "cyan", "Terraform & Bicep IaC, GitOps CI/CD, supply chain security, FinOps, and eBPF observability."),
        ("cloud-native.md", "cloud-native", "Cloud Native Core", "Cloud Native Core", "☁️", "teal", "AKS, EKS, GKE, OpenShift 5, bare-metal GPU clouds, Service Mesh, and Kafka 4.x."),
        ("fundamentals.md", "fundamentals", "Fundamentals", "Fundamentals", "🏁", "pink", "Bilingual podcasts, tech career strategy, cloud-native foundations, and leadership."),
    ]
    themed_videos: dict[str, dict] = {}
    playlist_to_dim: dict[str, tuple[str, str]] = {}
    for v in featured_videos:
        filename, title = get_target_file(v["category"], v["technology"])
        if filename not in themed_videos:
            themed_videos[filename] = {"title": title, "videos": []}
        themed_videos[filename]["videos"].append(v)
        vid = extract_youtube_id(v["url"])
        pid = extract_playlist_id(v["url"]) if not vid else None
        if pid and pid not in playlist_to_dim:
            dim_slug = filename[:-3] if filename.endswith(".md") else filename
            dim_short = next((dm[3] for dm in dim_meta if dm[0] == filename), title)
            playlist_to_dim[pid] = (dim_slug, dim_short)

    # Pre-compute stats and normalized chapters per dimension for cross-dimension nav & cards
    dim_stats: dict[str, dict] = {}
    dim_chapters: dict[str, dict[str, list[dict]]] = {}
    for filename, theme_info in themed_videos.items():
        st = {
            "total": len(theme_info["videos"]),
            "nubenetes": 0,
            "vendor": 0,
            "community": 0,
            "playlist": 0,
            "podcast": 0,
            "deep-dive": 0,
            "short": 0,
            "spanish": 0,
            "chapters": [],
        }
        grouped: dict[str, list[dict]] = {}
        for v in theme_info["videos"]:
            raw_sum = str(v.get("summary") or "")
            is_sp = is_spanish(v["title"], raw_sum, v.get("language", ""))
            video_id = extract_youtube_id(v["url"])
            plist_id = extract_playlist_id(v["url"]) if not video_id else None
            prov_key, _ = classify_video_provenance(v["raw_url"], v)
            if not video_id and plist_id:
                fmt_key = "playlist"
            elif is_podcast_video(v["raw_url"], v):
                fmt_key = "podcast"
            elif is_short_video(v["raw_url"], v):
                fmt_key = "short"
            else:
                fmt_key = "deep-dive"
            st[prov_key] = st.get(prov_key, 0) + 1
            st[fmt_key] = st.get(fmt_key, 0) + 1
            if is_sp:
                st["spanish"] += 1
            chapter = normalize_dimension_chapter(filename, v)
            grouped.setdefault(chapter, []).append(v)

        # Canonical chapter ordering preserving required first H2s
        preferred = DIMENSION_CHAPTER_ORDER.get(filename, [])
        ordered_chapters = sorted(
            grouped.keys(),
            key=lambda ch: (preferred.index(ch) if ch in preferred else 999, ch),
        )
        fmt_rank = {"playlist": 0, "podcast": 1, "deep-dive": 2, "short": 3}
        for ch in ordered_chapters:
            grouped[ch].sort(
                key=lambda x: (
                    0 if x.get("highlight_on_index") else 1,
                    fmt_rank.get(
                        "playlist" if (not extract_youtube_id(x["url"]) and extract_playlist_id(x["url"]))
                        else ("podcast" if is_podcast_video(x["raw_url"], x)
                              else ("short" if is_short_video(x["raw_url"], x) else "deep-dive")),
                        2,
                    ),
                    x.get("video_order", 999),
                    -_parse_year_int(x.get("year")),
                    -_parse_discovered_ts(x.get("discovered_at")),
                    -(_duration_to_seconds(_format_video_duration(x))),
                    -(x.get("stars") or 0),
                    x.get("url", ""),
                )
            )
        st["chapters"] = ordered_chapters
        st["chapter_counts"] = [(ch, len(grouped[ch])) for ch in ordered_chapters]
        dim_stats[filename] = st
        dim_chapters[filename] = grouped

    # Generate each themed MD file
    for filename, theme_info in themed_videos.items():
        theme_title = theme_info["title"]
        videos = theme_info["videos"]
        cur_st = dim_stats[filename]

        # Build cross-dimension navigation tabs & clickable intelligence stats bar
        nav_tabs = ['    <a class="nb-viddim-tab" href="/videos/">🎥 Video Hub</a>']
        for d_file, d_slug, _, d_short, d_icon, _, _ in dim_meta:
            d_cnt = dim_stats.get(d_file, {}).get("total", 0)
            active_cls = " nb-viddim-tab--active" if d_file == filename else ""
            aria_cur = ' aria-current="page"' if d_file == filename else ""
            nav_tabs.append(
                f'    <a class="nb-viddim-tab{active_cls}" href="/videos/{d_slug}/"{aria_cur}>{d_icon} {html.escape(d_short)} <span class="nb-viddim-tab__n">{d_cnt}</span></a>'
            )

        stat_chips = [
            f'    <a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>{cur_st["total"]}</strong> Total</a>',
        ]
        for f_key, label, cls_mod, cnt in (
            ("NUBENETES", "@nubenetes", "v2-intel-chip--dim", cur_st["nubenetes"]),
            ("VENDOR", "Vendor", "", cur_st["vendor"]),
            ("PLAYLIST", "Playlists", "v2-intel-chip--fresh", cur_st["playlist"]),
            ("PODCAST", "Podcasts", "", cur_st["podcast"]),
            ("DEEP-DIVE", "Deep Dives", "", cur_st["deep-dive"]),
            ("SHORT", "Shorts", "", cur_st["short"]),
            ("SPANISH", "Spanish", "v2-intel-chip--cncf", cur_st["spanish"]),
        ):
            if cnt > 0:
                extra_cls = f" {cls_mod}" if cls_mod else ""
                stat_chips.append(
                    f'    <a class="v2-intel-chip{extra_cls}" href="?f={f_key}#curated-resources" data-intel-filter="{f_key}"><strong>{cnt}</strong> {label}</a>'
                )
        stat_chips.append(
            f'    <a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Search &amp; Filter {cur_st["total"]} ↓</a>'
        )
        stat_chips.append('    <a class="v2-intel-v1" href="/blueprints/">📐 Blueprints →</a>')

        content = [
            f"# 🎥 {theme_title}",
            "",
            '<div class="v2-cat-intel nb-viddim-intel" markdown="0">',
            '  <nav class="nb-viddim-tabs" aria-label="Video Learning Dimensions">',
            *nav_tabs,
            '  </nav>',
            '  <div class="v2-cat-intel__stats">',
            *stat_chips,
            '  </div>',
            '</div>',
            "",
            '<div id="curated-resources" class="v2-resources-start"></div>',
            "",
        ]

        grouped_by_tech = dim_chapters[filename]
        for clean_tech in cur_st["chapters"]:
            content.append(f"## {clean_tech}")
            content.append("")

            for v in grouped_by_tech[clean_tech]:
                summary = v.get("summary", "").strip()
                if not summary:
                    summary = f"Curated {v.get('technology') or v.get('category') or 'Cloud Native'} architectural video resource: {v['title']}."
                # Replace bullet points starting with '* ' with '- ' to avoid markdownlint MD037 errors
                lines_sum = []
                for line in summary.splitlines():
                    line = re.sub(r'^(\s*)\*\s+', r'\1- ', line)
                    lines_sum.append(line)
                summary = "\n".join(lines_sum)
                indented_summary = summary.replace("\n", "\n        ")
                is_sp = is_spanish(v['title'], summary, v.get("language", ""))
                lang_suffix = " [SPANISH CONTENT]" if is_sp else ""
                video_id = extract_youtube_id(v["url"])
                plist_id = extract_playlist_id(v["url"]) if not video_id else None
                prov_key, prov_label = classify_video_provenance(v["raw_url"], v)
                if not video_id and plist_id:
                    fmt_key = "playlist"
                elif is_podcast_video(v["raw_url"], v):
                    fmt_key = "podcast"
                elif is_short_video(v["raw_url"], v):
                    fmt_key = "short"
                else:
                    fmt_key = "deep-dive"
                dur_str = _format_video_duration(v)
                dur_sec = _duration_to_seconds(dur_str)
                dur_suffix = f" ({dur_str})" if (dur_str and f"({dur_str})" not in v["title"]) else ""
                title_lower = v["title"].lower()
                if prov_key == "nubenetes" and "nubenetes" not in title_lower:
                    prov_prefix = "⭐ @nubenetes · "
                elif prov_key == "vendor" and prov_label.lower() not in title_lower:
                    prov_prefix = f"🎓 {prov_label} · "
                else:
                    prov_prefix = ""

                clean_watch_url = normalize_watch_url(
                    v["raw_url"],
                    video_id=video_id,
                    plist_id=plist_id,
                    is_short=(fmt_key == "short"),
                )
                esc_title = html.escape(v["title"], quote=True)
                esc_raw_url = html.escape(clean_watch_url, quote=True)
                year_val = str(_parse_year_int(v.get("year")) or "")
                takeaway = _one_line_takeaway(summary, max_len=165)
                esc_takeaway = html.escape(takeaway, quote=True)
                tags, (hub_url, hub_label) = compute_video_tags_and_hub(v, prov_key, fmt_key, is_sp)
                tag_keys_attr = "|".join(k for k, _ in tags)
                esc_hub_label = html.escape(hub_label, quote=True)
                tags_html = "".join(
                    f'<span class="md-tag" data-vtag="{html.escape(k, quote=True)}">[{html.escape(lbl)}]</span>'
                    for k, lbl in tags
                )

                if video_id:
                    anchor_id = f"video-{video_id}"
                    embed_url = f"https://www.youtube-nocookie.com/embed/{video_id}"
                    thumb_url = f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg"
                else:
                    anchor_id = f"playlist-{plist_id}" if plist_id else "embed-lazy"
                    embed_url = (
                        f"https://www.youtube-nocookie.com/embed/videoseries?list={plist_id}"
                        if plist_id
                        else v["url"].replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/")
                    )
                    thumb_url = _resolve_playlist_thumbnail(plist_id, v, featured_videos)
                esc_thumb = html.escape(thumb_url, quote=True)
                esc_embed = html.escape(embed_url, quote=True)

                watch_cta = (
                    "▶ Play Playlist" if fmt_key == "playlist"
                    else ("🎙️ Play Podcast" if fmt_key == "podcast"
                          else ("▶ Watch Short" if fmt_key == "short" else "▶ Watch in Theatre"))
                )

                if video_id:
                    content.append(f'<div id="video-{video_id}" class="v2-video-anchor"></div>')
                    content.append("")
                elif plist_id:
                    content.append(f'<div id="playlist-{plist_id}" class="v2-video-anchor"></div>')
                    content.append("")

                safe_summary_title = v["title"].replace('"', "'")
                content.append(f'??? note "🎬 {prov_prefix}{safe_summary_title}{dur_suffix}{lang_suffix}"')
                content.append('    !!! info "Architectural Summary"')
                content.append(f"        {indented_summary}")
                content.append("")
                content.append('    <center markdown="1">')
                content.append('')
                if video_id:
                    content.append(f'    <div class="video-lazy-container" role="button" tabindex="0" data-video-id="{video_id}" data-video-url="{esc_embed}" data-watch-url="{esc_raw_url}" data-thumb="{esc_thumb}" data-channel="{prov_key}" data-format="{fmt_key}" data-duration-sec="{dur_sec}" data-year="{year_val}" data-tags="{tag_keys_attr}" data-hub-url="{hub_url}" data-hub-label="{esc_hub_label}" data-takeaway="{esc_takeaway}" style="position: relative; width: 720px; max-width: 100%; aspect-ratio: 16/9; background: #000; border-radius: 8px; overflow: hidden; cursor: pointer; border: 1px solid var(--md-typeset-table-color);">')
                    content.append(f'      <img src="https://img.youtube.com/vi/{video_id}/hqdefault.jpg" alt="{esc_title}" width="720" height="405" loading="lazy" decoding="async" class="video-lazy-thumbnail" style="width: 100%; height: 100%; object-fit: cover; opacity: 0.8; transition: opacity 0.3s, transform 0.3s;">')
                    content.append('      <div class="video-lazy-play-btn" style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 68px; height: 48px; background: rgba(0, 0, 0, 0.7); border-radius: 12px; display: flex; align-items: center; justify-content: center; transition: all 0.3s ease;">')
                    content.append('        <svg viewBox="0 0 24 24" style="width: 30px; height: 30px; fill: #fff; transition: fill 0.3s;"><path d="M8 5v14l11-7z"/></svg>')
                    content.append('      </div>')
                    content.append('    </div>')
                else:
                    poster_id = f"playlist-{plist_id}" if plist_id else "embed-lazy"
                    is_nub = prov_key == "nubenetes"
                    playlist_badge = "@nubenetes · Curated Architectural Playlist" if is_nub else f"{v.get('company') or 'Official Vendor'} · Official Vendor Video Playlist"
                    content.append(f'    <div class="video-lazy-container" role="button" tabindex="0" data-video-id="{poster_id}" data-video-url="{esc_embed}" data-watch-url="{esc_raw_url}" data-thumb="{esc_thumb}" data-channel="{prov_key}" data-format="{fmt_key}" data-duration-sec="{dur_sec}" data-year="{year_val}" data-tags="{tag_keys_attr}" data-hub-url="{hub_url}" data-hub-label="{esc_hub_label}" data-takeaway="{esc_takeaway}" style="position: relative; width: 720px; max-width: 100%; aspect-ratio: 16/9; background: #090e1a; border-radius: 8px; overflow: hidden; cursor: pointer; border: 1px solid var(--md-typeset-table-color);">')
                    if thumb_url:
                        content.append(f'      <img src="{esc_thumb}" alt="{esc_title}" width="720" height="405" loading="lazy" decoding="async" class="video-lazy-playlist-bg" />')
                    content.append('      <div class="video-lazy-playlist-poster">')
                    content.append(f'        <span class="video-lazy-playlist-badge">{html.escape(playlist_badge)}</span>')
                    content.append(f'        <div class="video-lazy-playlist-title">{html.escape(v["title"])}</div>')
                    content.append('        <span class="video-lazy-playlist-hint">Click to load interactive player (youtube-nocookie.com)</span>')
                    content.append('      </div>')
                    content.append('      <div class="video-lazy-play-btn" style="position: absolute; top: 50%; right: 24px; transform: translateY(-50%); width: 68px; height: 48px; background: rgba(0, 0, 0, 0.78); border-radius: 12px; display: flex; align-items: center; justify-content: center; transition: all 0.3s ease; z-index: 2;">')
                    content.append('        <svg viewBox="0 0 24 24" style="width: 30px; height: 30px; fill: #fff; transition: fill 0.3s;"><path d="M8 5v14l11-7z"/></svg>')
                    content.append('      </div>')
                    content.append('    </div>')
                content.append('')
                content.append('    </center>')
                content.append('')
                copy_btn = f'<button type="button" class="v2-video-copy-btn" data-copy-anchor="#{anchor_id}">🔗 Copy Link</button>' if anchor_id != "embed-lazy" else ""
                short_flag = "1" if fmt_key == "short" else "0"
                content.append(
                    f'    <div class="v2-video-card-footer">'
                    f'<div class="v2-video-card-tags">{tags_html}</div>'
                    f'<div class="v2-video-card-actions">'
                    f'<button type="button" class="v2-inline-watch" data-yt-embed="{esc_embed}" data-yt-raw="{esc_raw_url}" data-yt-title="{esc_title}" data-yt-short="{short_flag}">{watch_cta}</button>'
                    f'{copy_btn}'
                    f'<a href="{hub_url}" class="v2-video-hub-link">📂 {esc_hub_label} →</a>'
                    f'<a href="{esc_raw_url}" target="_blank" rel="noopener noreferrer">YouTube ↗</a>'
                    f'</div></div>'
                )
                content.append("")

        filepath = os.path.join(VIDEOS_DIR, filename)
        with open(filepath, "w") as f:
            f.write("\n".join(content))
        print(f"Generated {filepath} with {len(videos)} videos.")

    # Build upgraded 4-card Learning Dimensions grid with live stats & format quick-links
    total_all_videos = sum(dim_stats.get(d[0], {}).get("total", 0) for d in dim_meta)
    dim_cards_html = ['<div class="nb-vid-dim-grid" markdown="0">']
    for d_file, d_slug, d_full, _, d_icon, d_accent, d_desc in dim_meta:
        st = dim_stats.get(d_file, {"total": 0, "playlist": 0, "deep-dive": 0, "podcast": 0, "short": 0, "spanish": 0, "chapter_counts": []})
        quick_links = []
        for f_key, q_lbl, q_cnt in (
            ("PLAYLIST", "Playlists", st["playlist"]),
            ("DEEP-DIVE", "Deep Dives", st["deep-dive"]),
            ("PODCAST", "Podcasts", st["podcast"]),
            ("SHORT", "Shorts", st["short"]),
            ("SPANISH", "ES", st["spanish"]),
        ):
            if q_cnt > 0:
                quick_links.append(
                    f'<a class="nb-vid-dim-card__chip" href="./{d_slug}/?f={f_key}">{q_lbl} <span>{q_cnt}</span></a>'
                )
        top_ch = [ch for ch, _ in st.get("chapter_counts", [])[:2]]
        ch_line = " · ".join(html.escape(c) for c in top_ch)
        dim_cards_html.extend([
            f'  <article class="nb-vid-dim-card hero-badge-card hero-badge-card--{d_accent}">',
            '    <div class="nb-vid-dim-card__head">',
            f'      <span class="nb-vid-dim-card__icon" aria-hidden="true">{d_icon}</span>',
            f'      <span class="nb-vid-dim-card__total">{st["total"]} items</span>',
            '    </div>',
            f'    <h3 class="nb-vid-dim-card__title"><a class="nb-vid-dim-card__link" href="./{d_slug}/">{html.escape(d_full)}</a></h3>',
            f'    <p class="nb-vid-dim-card__desc">{html.escape(d_desc)}</p>',
            f'    <p class="nb-vid-dim-card__chapters">{ch_line}</p>',
            f'    <div class="nb-vid-dim-card__chips">{"".join(quick_links)}</div>',
            '  </article>',
        ])
    dim_cards_html.append('</div>')

    # Generate Overview page
    overview_content = [
        "# Agentic Video Hub",
        "",
        "!!! tip \"Nubenetes V2 Elite Portal\"",
        f"    You are browsing the AI-Curated V2 Elite Edition (**{total_all_videos}** videos and playlists across **4** Learning Dimensions & **76** curated playlist tracks). Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/).",
        "",
        "Welcome to the **Nubenetes Elite Video Hub**. Discover highly-curated architectural video resources organized into logical learning paths:",
        "",
        "## Learning Dimensions",
        "",
        *dim_cards_html,
        "",
        "## Top Ranked Videos by Format and Language",
        "",
    ]
    hub_drawers_md, hub_jsonld_sample = build_ranked_video_drawers_md(inventory, max_items=15)
    if hub_drawers_md:
        overview_content.append(hub_drawers_md)
        overview_content.append("")
    overview_content.extend([
        '<div class="nb-vidhub-controls" markdown="0">',
        '  <div class="nb-vidhub-controls__top">',
        '    <div class="v2-search-wrapper">',
        '      <label for="nb-vidhub-search" class="visually-hidden">Search playlists and video courses</label>',
        '      <input type="search" id="nb-vidhub-search" class="nb-vidhub-search v2-search-input" placeholder="Search 76 playlists &amp; courses (AKS, EKS, GKE, SRE Agent, MCP, Kafka, eBPF, FinOps, OpenShift)..." aria-label="Search playlists and video courses" autocomplete="off" />',
        '      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>',
        '      <button type="button" id="nb-vidhub-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>',
        '    </div>',
        '    <label for="nb-vidhub-domain" class="visually-hidden">Filter by engineering domain</label>',
        '    <select id="nb-vidhub-domain" class="nb-bp-select nb-vidhub-select" aria-label="Filter playlists by engineering domain">',
        '      <option value="all">All Engineering Domains (76)</option>',
        '    </select>',
        '    <span class="nb-vidhub-status" role="status" aria-live="polite">Showing <strong id="nb-vidhub-visible">76</strong> of <strong id="nb-vidhub-total">76</strong> playlist tracks</span>',
        '    <button type="button" id="nb-vidhub-reset" class="v2-reset-btn" hidden>Reset</button>',
        '  </div>',
        '  <div class="nb-vidhub-pill-row" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter playlist tracks">',
        '    <button type="button" class="nb-vidhub-pill active" data-vh-filter="all" aria-pressed="true"><span class="v2-pill-label">All Tracks</span><span class="v2-pill-count">76</span></button>',
        '    <button type="button" class="nb-vidhub-pill" data-vh-filter="nubenetes" aria-pressed="false"><span class="v2-pill-label">⭐ @nubenetes</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill" data-vh-filter="vendor" aria-pressed="false"><span class="v2-pill-label">🎓 Official Vendor</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill" data-vh-filter="podcast" aria-pressed="false"><span class="v2-pill-label">🎙️ Podcasts</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill" data-vh-filter="spanish" aria-pressed="false"><span class="v2-pill-label">🇪🇸 Spanish</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill" data-vh-filter="blueprint" aria-pressed="false"><span class="v2-pill-label">📐 With Blueprint</span><span class="v2-pill-count">0</span></button>',
        '  </div>',
        '  <div class="nb-vidhub-pill-row nb-vidhub-cloud-row" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter playlists by cloud or technology">',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud active" data-vh-cloud="all" aria-pressed="true"><span class="v2-pill-label">All Clouds &amp; Stacks</span><span class="v2-pill-count">76</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="azure" aria-pressed="false"><span class="v2-pill-label">☁️ Azure</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="aws" aria-pressed="false"><span class="v2-pill-label">🟧 AWS</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="gcp" aria-pressed="false"><span class="v2-pill-label">🟦 Google Cloud</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="openshift" aria-pressed="false"><span class="v2-pill-label">🎩 OpenShift</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="kubernetes" aria-pressed="false"><span class="v2-pill-label">☸️ Kubernetes</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="ai-mcp" aria-pressed="false"><span class="v2-pill-label">🤖 AI &amp; MCP</span><span class="v2-pill-count">0</span></button>',
        '    <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="ebpf-otel" aria-pressed="false"><span class="v2-pill-label">📡 eBPF &amp; OTel</span><span class="v2-pill-count">0</span></button>',
        '  </div>',
        '</div>',
        '',
        '<div id="nb-vidhub-empty" class="nb-hub-empty" hidden markdown="0">',
        '  <p>No video playlists or courses match the active search or filter.</p>',
        '  <button type="button" id="nb-vidhub-empty-reset" class="v2-reset-btn">Reset filters</button>',
        '</div>',
        "",
        "## Official Cloud Vendor Video Courses and Learning Playlists",
        "",
        '!!! info "2-Tier Vendor Guide — Start with the 3 Recommended Flagships (Strictly Separate from @nubenetes NotebookLM Tracks)"',
        '    First-party official video courses and engineering series from **Microsoft Azure**, **AWS**, and **Google Cloud** (strictly isolated from `@nubenetes` NotebookLM tracks, Shorts, and Podcasts). All **3 Primary Recommended Tracks** (`★` one per cloud) come from YouTube-verified corporate channels: **`@MicrosoftLearn`** ✓ (*AKS for IT Admins*), **`@AWSEventsChannel`** ✓ (*AWS re:Invent 2025 - Serverless & Containers*, Dec 2025), and **`@googlecloudtech`** ✓ (*Sessions Google Cloud Next 2026*, Jun 2026). Use the **Complementary Tracks** below for 100%-EKS re:Invent 2024 sessions, Day-0 AWS lightboard explainers, **Google Cloud Security Showcase** (Jun 2026), **AI Builder Essentials** (Nov 2026), and rolling demo/release streams.',
        "",
        "### 🏆 Primary Recommended Tracks (Start Here — 1 per Cloud)",
        "",
        "| Cloud & Priority | Official Course / Series Playlist | Format & Freshness | Why Start Here & Companion Blueprints |",
        "| :--- | :--- | :---: | :--- |",
        "| **Microsoft Azure** · `Microsoft Learn` · `★ #1 FULL COURSE` | [**AKS for IT Admins — Introduction to AKS for IT/Ops Admins**](https://www.youtube.com/playlist?list=PLfdgU1_-HAx8) *(by Principal Cloud Advocate Vinicius Apolinario)* | `36 Episodes · 7 Modules (~10.5 Hours) · Nov 2026` | **Best end-to-end linear course on YouTube:** maps VMs, networking, storage, identity, monitoring, **AKS Automatic**, **Azure Copilot**, **Azure SRE Agent**, and defense-in-depth security onto containers and **AKS** via hands-on demos. [Play in Cloud Native Core](/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins) · Companions: [`Shared Multi-Tenant AKS Blueprint`](/azure/#architectural-blueprint-enterprise-shared-kubernetes-platforms-on-azure-aks) · [`VMs & Docker to Kubernetes FinOps`](/managed-kubernetes-in-public-cloud/#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes) · [`Kubernetes Security in 9 Layers`](/kubernetes-security/#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth) · [`Monitoring & Observability`](/monitoring/) |",
        "| **AWS** · `AWS Events (Verified)` · `★ TOP PICK · OFFICIAL AWS 2025` | [**AWS re:Invent 2025 - Serverless & Containers — Official AWS Sessions**](https://www.youtube.com/playlist?list=PL2yQDdvlhXf-Gzj7psv0r9d1u9_yYAGus) *(verified `@AWSEventsChannel`)* | `38 Sessions · Dec 2025 · Official AWS Events` | **Most recent verified official AWS containers track:** Dec 2025 stage sessions covering stateful **Amazon EKS** backups (`CNS209`), **MCP on ECS and EKS**, **ECS Express Mode**, multi-tenant isolation, and serverless-to-Kubernetes architecture patterns. [Play in Cloud Native Core](/videos/cloud-native/#amazon-eks-and-kubernetes-on-aws) · Companions: [`VMs & Docker to Kubernetes FinOps`](/managed-kubernetes-in-public-cloud/#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes) · [`Kubernetes Security in 9 Layers`](/kubernetes-security/#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth) · [`AWS Ops Agent Blueprint`](/monitoring/#architectural-blueprint-aws-ops-agent-for-autonomous-cloud-operations-and-governed-incident-response) · [`Monitoring & Observability`](/monitoring/) |",
        "| **Google Cloud** · `Google Cloud Tech (Verified)` · `★ TOP PICK · OFFICIAL GCP 2026` | [**Sessions Google Cloud Next 2026 — Official Google Cloud Sessions**](https://www.youtube.com/playlist?list=PLIivdWyY5sqLZY4WH03ns4Pt2B8VzE1fq) *(verified `@googlecloudtech`)* | `47 Sessions · Jun 2026 · Official Google Cloud Tech` | **Most recent verified official Google Cloud engineering track:** Jun 2026 Next '26 technical sessions featuring *Engineering the future of Kubernetes for AI at scale*, *What's new in Cloud Run*, *Agent context engineering for production*, and *Build production-ready agents with Google's MCP servers*. [Play in Cloud Native Core](/videos/cloud-native/#google-kubernetes-engine-gke-on-google-cloud) · Companions: [`VMs & Docker to Kubernetes FinOps`](/managed-kubernetes-in-public-cloud/#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes) · [`GCP Gemini Cloud Assist Blueprint`](/monitoring/#architectural-blueprint-google-cloud-gemini-cloud-assist-for-multi-agent-sre-and-proactive-operations) · [`Google Cloud Hub`](/GoogleCloudPlatform/) · [`Monitoring & Observability`](/monitoring/) |",
        "",
        "### 📚 Complementary Vendor Tracks (Official Conference Sessions, Live Demos & Updates)",
        "",
        "| Cloud & Priority | Complementary Official Playlist | Format & Freshness | When to Use It |",
        "| :--- | :--- | :---: | :--- |",
        "| **AWS** · `Containers from the Couch (AWS DevRel)` · `COMPLEMENTARY · DAY-0 LIGHTBOARD` | [**Learn Kubernetes and EKS**](https://www.youtube.com/playlist?list=PLehXSATXjcQHdGTNwl0f_JZqQT_tkA0ca) | `15 Episodes · Hosted by Sai Vennam · Updated Dec 2024` | Structured lightboard ramp from containers and Pods/Deployments through **EKS Auto Mode**, **Karpenter**, **Pod Identity vs. IRSA**, **Kro**, GitOps, Terraform Blueprints, Crossplane, ACK, and ROSA. |",
        "| **AWS** · `AWS Events (Verified)` · `COMPLEMENTARY · RE:INVENT 2024 EKS` | [**AWS re:Invent 2024 - Kubernetes**](https://www.youtube.com/playlist?list=PL2yQDdvlhXf9A21fHF45j_sciYhGuuWXb) | `13 Sessions · Dec 2024` | 100% dedicated Amazon EKS stage sessions: *Future of Kubernetes on AWS* (`KUB201`), **EKS Auto Mode** (`KUB204`), **Karpenter** (`KUB312`), Networking (`KUB406`), Security (`KUB315`), Observability (`KUB323`), and Hybrid Nodes. |",
        "| **AWS** · `AWS · Containers from the Couch` · `COMPLEMENTARY · LIVE DEMOS 2026` | [**EKS/Kubernetes — Rolling Live Demos**](https://www.youtube.com/playlist?list=PLehXSATXjcQF7HOXqizHlrT8D9y0fY3V1) | `182 Videos · Active through Feb 2026` | Ongoing live demo stream with rotating global AWS SAs covering **EKS Capabilities** (ACK + Argo CD), **EKS MCP Server + Kiro**, Amazon FSx, and GenAI/GPUs. |",
        "| **Google Cloud** · `Google Cloud (Verified)` · `COMPLEMENTARY · SECURITY & GKE 2026` | [**Google Cloud Security Showcase**](https://www.youtube.com/playlist?list=PLBgogxgQVM9tEGqcLF7DL_Q0sst5RvPLn) | `79 Videos · Active through Jun 2026` | Enterprise GCP security and cluster hardening including *Kubernetes security: how to secure GKE clusters with CIS GKE Benchmark* (Jun 2026), **VPC Service Controls** (Day Two / IAM / Audit), and **Privileged Access Management**. |",
        "| **Google Cloud** · `Google Cloud Tech (Verified)` · `COMPLEMENTARY · AI ENGINEERING 2026` | [**AI Builder Essentials**](https://www.youtube.com/playlist?list=PLUtwsPnFtFfU) | `21 Videos · Jun – Nov 2026` | Studio-produced 2026 Google Cloud engineering series covering *Security skills for AI agents (From Google security engineers)*, agentic system design, custom evaluations, and AI harness architecture. |",
        "| **Google Cloud** · `Google Cloud Tech (Verified)` · `COMPLEMENTARY · GKE UPDATES 2025` | [**Container Bytes — Monthly GKE Updates**](https://www.youtube.com/playlist?list=PLIivdWyY5sqJ6sJ1CtBPjczMOae4TFQk3) | `19 Videos · Nov 2024 – Oct 2025` | Short monthly GKE release recaps (*This Month in GKE*, **Autopilot Compute Platform**, **GKE Inference Reference Architecture**, GenAI/ComfyUI) for focused 2025 GKE feature updates. |",
        "",
        "## Official Nubenetes NotebookLM Video Playlists",
        "",
        '!!! info "71 Curated Architectural Tracks · Verified through December 2026"',
        '    Explore our modular, AI-synthesized architectural masterclasses and deep dives on the official [**@nubenetes YouTube Channel**](https://www.youtube.com/@nubenetes/playlists). Organized across ten focused engineering domains, each track is continuously updated to reflect 2026 enterprise standards.',
        "",
        "### 🏛️ Cloud Data Platforms, Open Lakehouse & Analytics",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        '| **Cloud Data & Open Lakehouse (Iceberg, Airflow 3 & K8s)** | [Nubenetes Cloud Data & Open Lakehouse: Iceberg, ClickHouse, Trino, Airflow 3 & K8s](https://www.youtube.com/playlist?list=PLDUUxWPCUnQs) | `Dec 2026` | 21-part progressive masterclass (7 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 12 Technical Shorts) companion to [Blueprint #98 — Cloud Data Platforms & Open Lakehouse](/lakehouse-data-platforms/#architectural-blueprint-cloud-data-platforms-and-open-lakehouse-for-devops-sre-kubernetes-and-ai-architects): DevOps/SRE analogies, Apache Iceberg v3, Delta UniForm, Apache Hudi, Unity Catalog vs. Apache Polaris, 8-platform comparison, sovereign air-gapped Kubernetes & Red Hat OpenShift 5, Apache Airflow 3 vs. Dagster/Lakeflow/Dynamic Tables, Multi-IaC & Multi-CI/CD, governed MCP semantic layers, EU Data Act (Jan 2027), and EUR (`€`) FinOps. Companion podcasts: [EN (`Y91GdY-Zpfo`)](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA) · [ES (`7RjNxZyYCis`)](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU). |',
        '| **Databricks Enterprise (Unity Catalog, DABs & Mosaic AI)** | [Nubenetes Databricks Architecture: Unity Catalog, Terraform, DABs, K8s & Mosaic AI](https://www.youtube.com/playlist?list=PLSiV_fcUcoHc) | `Dec 2026` | 18-part progressive masterclass (6 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 10 Technical Shorts) companion to [Blueprint #99 — Databricks Enterprise Reference Architecture](/databricks/#architectural-blueprint-databricks-enterprise-reference-architecture-control-vs-compute-planes-unity-catalog-terraform-dabs-and-mosaic-ai): split Control vs. Compute Planes across AWS, Azure Databricks, and GCP, Delta Lake Liquid Clustering & UniForm Iceberg, Unity Catalog & Metric Views MCP, 2-stage Terraform/OpenTofu/Bicep/Pulumi + DABs (`databricks.yml`), keyless OIDC CI/CD, Airflow 3, AKS/EKS/GKE/OpenShift 5, Mosaic AI, MLflow 3, and DBU FinOps in Euros (`€`). Companion podcasts: [EN (`7FbsjfilPmg`)](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA) · [ES (`ZeWbAaVnEUo`)](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU). |',
        '| **Snowflake Enterprise (Warehouses, Iceberg, SPCS K8s & Cortex AI)** | [Nubenetes Snowflake Architecture: Warehouses, Iceberg, SPCS Kubernetes, IaC & Cortex AI](https://www.youtube.com/playlist?list=PLWWYjsdvUwVE) | `Dec 2026` | 18-part progressive masterclass (6 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 10 Technical Shorts) companion to [Blueprint #100 — Snowflake AI Data Cloud Reference Architecture](/snowflake/#architectural-blueprint-snowflake-enterprise-reference-architecture-shared-data-warehouses-iceberg-snowpark-container-services-terraform-and-cortex-ai): 3-layer shared-data SaaS architecture, native Apache Iceberg tables & Apache Polaris REST Catalog, Snowpark Container Services (SPCS) managed Kubernetes vs. AKS/EKS/GKE/OpenShift 5, zero-`ACCOUNTADMIN` Multi-IaC (Terraform, OpenTofu, Pulumi), `snow` CLI, Schemachange, `dbt` Slim CI, Zero-Copy Clone PR pipelines, Snowflake Native Git, Apache Airflow 3 vs. Dynamic Tables, Cortex AI & MCP, and Credit FinOps in Euros (`€`). Companion podcasts: [EN (`oxq3T-_cDXA`)](https://www.youtube.com/watch?v=oxq3T-_cDXA&list=PLBMAtCXWYfZA) · [ES (`xq0R3D11G4g`)](https://www.youtube.com/watch?v=xq0R3D11G4g&list=PLB-3xSV3dAoU). |',
        "",
        "### 🤖 Enterprise AI, Agents & Agentic SRE",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        '| **Forward Deployed Engineering (FDE): Multi-Cloud, K8s & AI Agents** | [Nubenetes Forward Deployed Engineering (FDE): Multi-Cloud, Kubernetes & AI Agents](https://www.youtube.com/playlist?list=PLYLndwQDYq9I) | `Dec 2026` | 32-part progressive masterclass (10 Long Deep Dives + 2 Deep Dive Podcasts EN/ES + 20 Technical Shorts) companion to [Blueprint #82 — Forward Deployed Engineering (FDE)](/forward-deployed-engineering/#architectural-blueprint-forward-deployed-engineering-fde-and-ai-assisted-field-architecture-workflows): Palantir (~2009) origins to 2026 AI labs, the 4-stage embedded-to-upstream loop, FDE vs. Core SWE / AI Engineer / Solutions Architect, MCP + `SKILL.md` + Context Engineering + 12-Factor Agents, hyperscaler & Kubernetes deep dives across **Microsoft Azure & AKS** (Foundry, Foundry IQ, AGC & MIT pilot `roie9876/azure-fde`), **AWS & Amazon EKS** (Bedrock AgentCore, EKS Auto Mode & AI-DLC), **Google Cloud & GKE** (Vertex AI Agent Engine, ADK & VPC-SC), and **Red Hat OpenShift 5.x** (HyperShift, OVN-Kubernetes, OpenShift AI & Sovereign Air-Gapped K8s), plus zero-trust identity, Promptfoo evals, Arize Phoenix, OpenTelemetry GenAI, GitOps IaC handover, and EUR (`€`) FinOps. |',
        '| **AI Engineering, History, SWE vs. AI Engineer & DevOps/SRE** | [Nubenetes AI Engineering: History, SWE vs. AI Engineer, DevOps/SRE & Evals](https://www.youtube.com/playlist?list=PLelL9hvj6Tfo) | `Dec 2026` | 18-part masterclass (6 Classic deep dives + 2 Deep Dive Podcasts EN/ES + 10 Technical Shorts) companion to [Blueprint #76 — SWE vs. AI Engineer & DevOps/SRE](/ai-engineering/#architectural-blueprint-software-engineer-vs-ai-engineer-deterministic-code-vs-probabilistic-systems): 76 years from Turing & the 8 Transformer authors to Agentic AI, 75% shared SWE core, DevOps/SRE AI Platform & AgentOps, +6% Entry → +19% Staff pay (USD & €), Promptfoo/DeepEval golden evals, OWASP/NIST/NeMo guardrails, no PhD required, and when deterministic code beats LLMs. Companion historical watch: [Built From Nothing (16m)](https://www.youtube.com/watch?v=YovHdlRN7VM). |',
        '| **Azure SRE Agent: Enterprise Operations, Security & FinOps** | [Nubenetes Azure SRE Agent: Enterprise Operations, Security & FinOps](https://www.youtube.com/playlist?list=PLRghby2v9o6Q) | `Dec 2026` | 30-part masterclass (8 deep dives + 4 Deep Dive Podcasts EN/ES + 18 Technical Shorts) companion to [Azure SRE Agent Blueprint](/monitoring/#architectural-blueprint-microsoft-azure-sre-agent-for-autonomous-cloud-operations-and-governed-incident-response) & [`/ai-agents-mcp/`](/ai-agents-mcp/) covering Azure SRE Agent from executive ROI and junior on-call workflows to Staff/CISO architecture and EUR FinOps: 3 operational patterns, Review vs. Autonomous run modes, Retained Operational Memory, 4 defense-in-depth security pillars (per-agent micro-VM sandbox, Identity Sidecar, Entra Agent ID, VNet injection, Allow/Ask/Deny), 5 extensibility primitives (Private Plugins Marketplace, YAML subagents, Python Code Interpreter, MCP connectors with 60s self-healing heartbeats, Stop/PostToolUse hooks), Bicep IaC, GitHub Enterprise, Microsoft Teams `@mentions`, AWS/GCP preview connectors, A2A collaboration, the Azure SRE Agent FinOps Plugin (18-section live Dashboard, weekly Decision Briefing, 7 slash commands including `/finops-rightsizing-advisor`, ARM MCP connector, Managed/Subscription/Tenant scopes, read-only script guardrails, 5-step setup, Alpha limits), and AAU pricing in Euros (`€`). |',
        '| **AWS Ops Agent: Enterprise Operations, Security & FinOps** | [Nubenetes AWS Ops Agent: Enterprise Operations, Security & FinOps](https://www.youtube.com/playlist?list=PLBr9Mb1r_dWM) | `Dec 2026` | 30-part masterclass (8 deep dives + 4 Deep Dive Podcasts EN/ES + 18 Technical Shorts) companion to [AWS Ops Agent Blueprint](/monitoring/#architectural-blueprint-aws-ops-agent-for-autonomous-cloud-operations-and-governed-incident-response) & [`/ai-agents-mcp/`](/ai-agents-mcp/) covering **AWS Ops Agent** (formerly AWS DevOps Agent, GA Mar 31, 2026; renamed & expanded at AWS re:Invent 2026, Dec 2, 2026) from executive ROI and junior on-call workflows to Staff/CISO architecture and EUR FinOps: Agent Spaces & Constellations, Mitigation Plans with rollback, Critical Paths topology, Managed/Custom Memories, GA Code Change Risk Analysis (free until Feb 2, 2027), Tag-Based IAM, IAM Identity Center, AWS PrivateLink, CMK encryption, Prompt Injection Protection, GovCloud (US-West), Ops Agent Skills (`-73%` Aurora MTTR), Domain Specialists (Networking, FinOps preview in `us-east-1`, Well-Architected, AI Workload Ops), Custom Agents, Remote MCP (Kiro & Claude Code) & A2A servers, Terraform/CDK/CloudFormation IaC, Azure multi-cloud connectors, Cloud Intelligence Dashboards (OASIS), and pay-as-you-go EUR (`€`) pricing (`€0.0076/s` active, `€0.00` idle, `30%/75%/100%` AWS Support credits). |',
        '| **GCP Gemini Cloud Assist: Enterprise Operations, Security & FinOps** | [Nubenetes GCP Gemini Cloud Assist: Enterprise Operations, Security & FinOps](https://www.youtube.com/playlist?list=PLfkep3Pg5NfA) | `Dec 2026` | 30-part masterclass (8 deep dives + 4 Deep Dive Podcasts EN/ES + 18 Technical Shorts) companion to [GCP Gemini Cloud Assist Blueprint](/monitoring/#architectural-blueprint-google-cloud-gemini-cloud-assist-for-multi-agent-sre-and-proactive-operations) & [`/ai-agents-mcp/`](/ai-agents-mcp/) covering **Google Cloud Gemini Cloud Assist** (`geminicloudassist.googleapis.com` + `cloudaicompanion`) from executive ROI and junior on-call workflows to Staff SRE / CISO architecture and EUR FinOps: Investigations with ranked source-linked Observations and Support handoffs, Proactive Alert & Cost Optimization Agents (Private Preview for Premium Support), Two-Mode Identity (End-User IAM vs. dedicated Agent Identity service account), VPC Service Controls (Aug 4, 2026), Cloud Audit Logs, MCP Agents-as-Tools (`ask_cloud_assist`, `design_infra`, `investigate_issue` for Antigravity, Gemini CLI & Cursor), Application Design Center (`ADC → Terraform`), Cloud Hub Optimization, Eventarc → Cloud Run functions automation, and seat-based Enterprise EUR (`€`) pricing (`€41.40–€49.68/user/mo` + Premium Support gating). |',
        '| **AI Software Factories (GitHub, Azure DevOps, FinOps & Air-Gapped)** | [Nubenetes AI Software Factories: GitHub, Azure DevOps, FinOps & Air-Gapped](https://www.youtube.com/playlist?list=PLdo13p7J73n4) | `Dec 2026` | 25-part architectural masterclass (8 deep dives + 1 Deep Dive Podcast + 16 Technical Shorts) companion to [`/project-management-methodology/`](/project-management-methodology/): 5-level maturity ladder to Lights-Off Dark Factories, Javier Garzás\'s 8-step loop & Post-Scrum (SWE/DevOps/SRE/IaC), GitHub Actions & Copilot Coding Agent (`AGENTS.md`/`SKILL.md`/Rulesets/`CODEOWNERS`), Azure DevOps Pipelines + Microsoft Foundry/AKS, GitLab Duo, AWS AI-DLC, OpenGitOps/Argo CD, Step 5 PR review bottleneck & Promptfoo/Langfuse evals, gVisor/OIDC Zero-Trust security, Public vs On-Prem `vLLM` vs Air-Gapped Sovereign topologies, Euro (`€`) FinOps, and 2027 AI-PM Product Discovery. |',
        '| **The 48-Concept AI Atlas (AI-Agnostic & Cloud Native)** | [Nubenetes The 48-Concept AI Atlas: AI-Agnostic & Cloud Native](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw) | `Dec 2026` | 27-part vendor-neutral masterclass (1 Deep Dive Podcast + 6 deep dives + 20 Technical Shorts) companion to [`/ai/`](/ai/#architectural-blueprint-the-48-concept-ai-atlas-ai-agnostic-map-from-foundations-to-production) and inspired by *Mapa de la IA (`#orq`)*: 8 domains and 48 concepts from ML Foundations, Frontier vs Open-Weight Models, Context Engineering & Hybrid BM25 RAG/Contextual Retrieval, through MCP, Skills (`SKILL.md`/`AGENTS.md`) & `#orq` Multi-Agent Orchestration (splitting by context boundary rather than task type), to Evals, OWASP/EU AI Act Governance, Prompt Caching (90% savings), Batch APIs, Serverless Containers (`ACA`/`Cloud Run`/`Fargate`) & Kubernetes (`AKS`/`EKS`/`GKE`/`OpenShift AI` + `vLLM`). |',
        '| **2026 AI Knowledge Stack: RAG, OKF & Agent Memory** | [Nubenetes 2026 AI Knowledge Stack: RAG, OKF, GraphRAG, CAG & Agent Memory](https://www.youtube.com/playlist?list=PLb6TCKk2t0DE) | `Dec 2026` | 8-part architectural series (1 deep dive + 7 Technical Shorts) companion to [`/ai-rag-okf/`](/ai-rag-okf/): the 5-layer 2026 Hybrid Knowledge Stack beyond naive vector RAG, Google Cloud Open Knowledge Format (OKF v0.1–v0.3) & LLM Wikis, Cache-Augmented Generation (CAG) vs Vectorless Tree Search (PageIndex), LightRAG vs GraphRAG token economics, Persistent Agent Memory (Mem0, Zep Graphiti, Letta), Zero-Trust RAG security trimming (Microsoft Foundry IQ + Azure AI Search + Entra ID OBO), and LLM-as-a-Judge CI/CD evaluation (RAGAS). |',
        '| **Microsoft Foundry on AKS** | [Nubenetes Microsoft Foundry on AKS: Hosted Agents, AI Manager & Hybrid AI](https://www.youtube.com/playlist?list=PLTnJqweOdjPU) | `Nov 2026` | 10-part engineering series (4 architectural deep dives + 6 Technical Shorts) on Microsoft Ignite 2026\'s AKS AI Manager & customer-owned AKS hosting for Microsoft Foundry Hosted Agents: managed vs. BYOC AKS hosting, lightweight VM pod sandboxing (Agent Sandbox extension), Memory Snapshots for sub-second cold starts, private VNet/Entra Workload Identity governance, image & model streaming, AKS Flex Nodes for hybrid AI, shared responsibility boundaries, Responses API/MCP/A2A protocols, and agent economics. |',
        '| **Azure AI Gateway (`ai.gateway.azure.com`)** | [Nubenetes Azure AI Gateway: Foundry, Federated MCP, FinOps & Security](https://www.youtube.com/playlist?list=PLTWdjaOFYLCg) | `Nov 2026` | 12-part engineering series (6 deep dives + 6 Shorts) on Azure AI Gateway (`Microsoft.ApiManagement/aigateways`) and Microsoft Foundry: centralized AI control plane, stable model aliases, dynamic routing & failover, Federated MCP tool governance, FinOps token budgets & rate limits, OpenTelemetry end-to-end tracing, Entra ID / Private Link, and Azure AI Content Safety Prompt Shields. |',
        '| **FinOps for Agentic AI Architectures** | [Nubenetes FinOps for Agentic AI Architectures: Azure TCO, Foundry, AKS & Serverless](https://www.youtube.com/playlist?list=PLLvKIaVqVF78) | `Dec 2026` | 12-part FinOps engineering series (5 architectural deep dives + 7 Shorts) companion to [`/enterprise-ai-platforms/`](/enterprise-ai-platforms/) and [`nubenetes/finops-agentic-ai-architectures`](https://github.com/nubenetes/finops-agentic-ai-architectures): compares Pure Serverless (Functions Flex + Durable), Microsoft Foundry (Agent Service, Model Router, Evaluations, Guardrails), AKS Automatic (Gateway API + Kafka), Container Apps + Service Bus Premium + APIM, and per-seat SaaS across P1–P3 security profiles and 16 EU/US regions (Spain Central baseline), covering the 9-step deterministic guardrail pattern, Low-Volume Pilot Paradox (97–99% fixed cost), 3-agent Foundry crossover, AKS 191k/2.0M/275k tipping points, Model Routing + Semantic Caching (45–65% AI savings), and DEV/PRE/PRO Private Link parity with AVM. |',
        "| **AI SRE & Agentic Operations** | [Nubenetes AI SRE & Agentic Operations: Trust Ladder, Magentic Pattern & Self-Healing](https://www.youtube.com/playlist?list=PLckcDbnSNdbE) | `Dec 2026` | 14-part engineering series covering AI Site Reliability Engineering (AI SRE), autonomous cloud operations, Google SRE agentic principles, the 4-level SRE Trust Ladder for progressive autonomy, Magentic multi-agent orchestration (Task and Progress Ledgers), human-in-the-loop (HITL) execution guardrails, and closed-loop self-healing pipelines. |",
        "| **MCP SRE Agents & Security** | [Nubenetes MCP SRE Agents & Security: Kubernetes, Ghostjacking & Defense in Depth](https://www.youtube.com/playlist?list=PLa99gsQrC--U) | `Dec 2026` | 13-part deep-dive and Shorts series on Model Context Protocol (MCP) infrastructure agents, replacing N-by-M API glue with stdio/HTTP transports, scoped Kubernetes RBAC, Myth vs Reality of production AI SRE failures, Over-Privileged Trojan Horse risks, Ghostjacking indirect prompt injection via poisoned logs/telemetry, and layered Zero-Trust Defense in Depth. |",
        "| **NVIDIA SkillEvaluator & Agent Security** | [Nubenetes NVIDIA SkillEvaluator: AI Agent Skills Evaluation & Security Guide](https://www.youtube.com/playlist?list=PLGtiisOtFk3s) | `Nov 2026` | Comprehensive architectural guide and production engineering reference on NVIDIA SkillEvaluator (arXiv:2608.20614) for evaluating, securing, and benchmarking AI coding agent skills across Codex, Claude Code, and OpenCode: Tier 1 AST lint and security scanning (SkillSpector, Gitleaks, Semgrep, PII, prompt injection), Tier 2 semantic deduplication, and Tier 3 live Harbor sandboxed benchmarking (Skill Lift, pass@k, token/latency cost). |",
        "| **Microsoft Foundry Architecture and Migration** | [Nubenetes Microsoft Foundry: Enterprise AI Architecture and Migration Guide](https://www.youtube.com/playlist?list=PLIHPlQVunY48) | `Dec 2026` | Comprehensive architectural guide, technical reference, and migration blueprint for Microsoft Foundry (companion to [`Foundry IQ Zero-Trust RAG`](/ai-rag-okf/#architectural-blueprint-permission-aware-enterprise-rag-foundry-iq) & [`/enterprise-ai-platforms/`](/enterprise-ai-platforms/)): consolidated resource architecture (Microsoft.CognitiveServices/accounts), project workspace isolation, azure-ai-projects SDK (AIProjectClient), Foundry Agent Service, Responses API, Zero-Trust RAG (Foundry IQ + Entra OBO), automated quality/safety evaluations, and FinOps governance. |",
        "| **Microsoft Foundry (Español)** | [Nubenetes Microsoft Foundry: Arquitectura y Migración Empresarial de IA](https://www.youtube.com/playlist?list=PLCvH88mzNLo8) | `Nov 2026` | Guía arquitectónica completa y metodología de migración empresarial para Microsoft Foundry en Microsoft Azure (Español): unificación del plano de control bajo Microsoft.CognitiveServices/accounts, proyectos aislados, SDK azure-ai-projects, evaluación de modelos y seguridad con Azure Private Link. [SPANISH CONTENT] |",
        "| **Enterprise AI Platforms** | [Nubenetes Enterprise AI Platforms: Cloud AI Control Planes vs Kubernetes](https://www.youtube.com/playlist?list=PLBZl7QsgYjrw) | `Dec 2026` | Architectural reference comparison matrix and production engineering deep-dive companion to [`/enterprise-ai-platforms/`](/enterprise-ai-platforms/): Managed Cloud AI Control Planes (Azure AI Foundry, Bedrock AgentCore, Vertex AI) vs Turnkey Kubernetes (Red Hat OpenShift AI, watsonx, llm-d, vLLM, Kueue, KAITO), zero-trust Agent IAM (Entra Agent ID), and the 2026 Hybrid Reference Architecture. |",
        "| **AI Graph Architecture and Swarms** | [Nubenetes Andrej Karpathy: AI Graph Architecture, GraphRAG & Swarms Guide](https://www.youtube.com/playlist?list=PLE9XanQNEMZs) | `Dec 2026` | Comprehensive architectural guide, technical deep dives, and production reference on AI Graph Architecture, GraphRAG, LightRAG, Open Knowledge Format (OKF), and Multi-Agent Swarms synthesized from Andrej Karpathy's thesis (\"Delete everything, keep Graph\"): 5-layer AI architecture stack, compiled knowledge wikis solving AI amnesia, Graphify deterministic Tree-sitter AST parsing (71.5x token reduction), Dual Graphs (Commit DAG vs Knowledge Graph) for multi-agent coordination, GraphRAG vs LightRAG vs Vector RAG trade-offs, and Cognition's golden rule. |",
        "",
        "### ☸️ Kubernetes Platforms & Container Strategy",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        '| **VMs & Docker to Kubernetes (FinOps & Migration)** | [Nubenetes VMs & Docker to Kubernetes: FinOps, Serverless & Migration](https://www.youtube.com/playlist?list=PLfL-UbeVCZqs) | `Dec 2026` | 28-part masterclass (1 Deep Dive Podcast + 6 deep dives + 21 Technical Shorts) companion to [`/managed-kubernetes-in-public-cloud/`](/managed-kubernetes-in-public-cloud/): when to stay on 1–2 VMs with Docker Engine / Podman and per-repo Bitbucket Pipelines, when to use Serverless Containers (ACA, Cloud Run, Fargate), and when to graduate to Managed Kubernetes (AKS, EKS, GKE, OpenShift, K3s & Talos Linux)—covering EUR FinOps crossover math, Cross-AZ/NAT taxes, blind CPU limits, stateful CDC/MirrorMaker 2 cutovers, OIDC/Cosign/Kyverno DevSecOps, AI GPUs, and the 10-point CTO Scorecard. |',
        '| **Azure Red Hat OpenShift (ARO HCP)** | [Nubenetes Azure Red Hat OpenShift (ARO) with Hosted Control Planes (HCP)](https://www.youtube.com/playlist?list=PLU_tovQ-veEc) | `Nov 2026` | 12-part engineering series (5 deep dives + 7 Shorts) on Azure Red Hat OpenShift (ARO) with Hosted Control Planes (HCP) GA: decoupled control-plane architecture, FinOps cost savings, workload isolation & governance, ARO vs AKS vs Container Apps, Isovalent eBPF/Cilium networking, and MCP AI integration. |',
        "| **NVIDIA Kubernetes Engine (NVKE)** | [Nubenetes NVIDIA Kubernetes Engine (NVKE): Bare-Metal GPU Cloud Guide](https://www.youtube.com/playlist?list=PLPVDu1Q58BQM) | `Nov 2026` | Architectural deep dives and production engineering guide on NVIDIA Kubernetes Engine (NVKE) for self-hosted bare-metal GPU clouds: nvkectl kind-to-management-to-tenant cluster factory on Kubernetes 1.36.3 & Ubuntu 26.04/24.04 LTS, 13-module Go 1.27.4 workspace, PostgreSQL workflow_outbox + Temporal, CAPI v1.13.6 + CAPNICo v0.1.0, nvke-agent gRPC port 15005, TPM + SPIFFE/SPIRE 1.14.1, OVN-Kubernetes 2.4.2, and NVKR/AICR/CRE/NVSentinel DSX OS. |",
        "| **Red Hat OpenShift 5** | [Nubenetes Red Hat OpenShift 5: Architecture, AI & Virtualization Guide](https://www.youtube.com/playlist?list=PLXDBfnEd7RX8) | `Dec 2026` | Comprehensive architectural guide, technical deep dives, and production reference companion to [`/ocp5/`](/ocp5/): Kubernetes 1.36 and CRI-O 1.36 core, non-disruptive in-place updates from 4.22, 3-year release lifecycle, OpenShift Lightspeed autonomous AI triage, Model Context Protocol (MCP) server & gateway GA, OpenShift Virtualization 5 with QEMU Change Block Tracking (CBT) backups, Confidential Containers (CoCo) with hardware TEEs, and O-Cloud Manager edge deployments. |",
        "| **Kubernetes Autoscaling Strategy** | [Nubenetes Kubernetes Autoscaling: HPA, VPA, KEDA, Knative & Karpenter Guide](https://www.youtube.com/playlist?list=PLF-sI1t2ehbs) | `Dec 2026` | Comprehensive architectural guide, decision matrix, and production engineering reference companion to [`/kubernetes-autoscaling/`](/kubernetes-autoscaling/): Layer 1 (Workload: HPA, VPA in-place resizing, KEDA, Knative KPA, predictive ML) and Layer 2 (Infrastructure: Cluster Autoscaler, Karpenter group-less provisioning, active consolidation, and PDB anti-conflict rules). |",
        "| **Azure Container Strategy** | [Nubenetes Azure Container Strategy: ACI, Container Apps and AKS Architecture](https://www.youtube.com/playlist?list=PLUlxI33bzjWQ) | `Dec 2026` | Architectural decision guide and engineering deep dive on Azure Container Strategy: Azure Container Instances (ACI), Azure Container Apps (ACA), and Azure Kubernetes Service (AKS Standard and AKS Automatic). Covers the 5 decision dimensions (Control, Operations, Scale, Networking, Portability), KEDA queue scaling, Karpenter NAP, Envoy ingress, subnet delegation, persistent volumes, and FinOps idle-compute economics. |",
        "| **Enterprise Kubernetes Platforms** | [Nubenetes Enterprise Kubernetes Platforms: AKS, OpenShift, Tanzu and Rancher](https://www.youtube.com/playlist?list=PLAs2nHm8nh2A) | `Dec 2026` | Strategic evaluation and multi-distribution matrix companion to [`/managed-kubernetes-in-public-cloud/`](/managed-kubernetes-in-public-cloud/) across cloud, hybrid on-premises, edge, and private data centers: AKS Standard/Automatic, AKS Local (Azure Arc / Azure Stack HCI), Red Hat OpenShift (ARO), VMware Tanzu (VKS), and SUSE Rancher (RKE2 fleet management). |",
        "| **Red Hat OpenShift 4.20** | [Nubenetes OpenShift 4.20 Installation (Day 0 to Day 2)](https://www.youtube.com/playlist?list=PLDbL5Dh24a5g) | `Oct 2026` | End-to-end OpenShift 4.20 lifecycle across bare metal, VMware, Nutanix, and Hyper-V: ABI/IPI/UPI installers, SNO, HyperShift (HCP), ZTP, air-gapped mirroring, Day 1 hardening, etcd recovery, and OADP. |",
        "| **OpenShift Modernization** | [Nubenetes OpenShift Legacy Java and Air-Gapped Migration](https://www.youtube.com/playlist?list=PLOb7y_S6Kcd8) | `Sep 2026` | Air-gapped OpenShift architectures, legacy J2EE lift-and-shift container modernization, and zero-trust database routing in disconnected environments. |",
        "| **Multi-Distro Kubernetes** | [Nubenetes Multi-Distro Kubernetes and Portable Ingress](https://www.youtube.com/playlist?list=PLcgcGU_pGpv8) | `Sep 2026` | Portable Helm architecture across OpenShift, RKE2, K3s, kubeadm, and Tanzu with air-gapped ingress, MetalLB/Cilium networking, and HashiCorp Vault External Secrets. |",
        "| **Google Cloud and GKE** | [Nubenetes Google Cloud (GCP) and GKE Architecture](https://www.youtube.com/playlist?list=PLNtKxnT9mK7g) | `Sep 2026` | Enterprise Google Cloud Platform (GCP) and Google Kubernetes Engine (GKE) architecture, Golden Path blueprints, Workload Identity Federation, and automated deployments. |",
        "",
        "### 📡 Service Mesh, Networking, eBPF & Observability",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        "| **Service Mesh and Gateway API** | [Nubenetes Istio Ambient Mesh and Gateway API on OpenShift](https://www.youtube.com/playlist?list=PLWGYAgXdQh44) | `Oct 2026` | Red Hat OpenShift Service Mesh 3.0 (OSSM 3), Istio Ambient Mesh sidecarless zero-trust networking with Rust ztunnel (HBONE mTLS), L7 Waypoint proxies, and Kubernetes Gateway API across 12 enterprise scenarios (companion to [`/istio/`](/istio/)). |",
        "| **Gateway API & Traefik Ingress Mesh** | [Nubenetes Gateway API & Traefik Ingress Mesh](https://www.youtube.com/playlist?list=PLMgCx_Yg_x48) | `Sep 2026` | Cloud-native ingress routing, east-west and split-horizon FQDN management on AWS, Kubernetes Gateway API migration from legacy Ingress/Routes, L7 interception, and Keycloak SSO integration on OpenShift 4.20. |",
        "| **eBPF and Service Mesh** | [Nubenetes Service Mesh vs. Kernel eBPF (OBI)](https://www.youtube.com/playlist?list=PLI0K_-6LrXgM) | `Oct 2026` | Architectural comparison and production synergies between Service Meshes (Istio Ambient, Envoy, Cilium Mesh) and Kernel-level eBPF Instrumentation (OpenTelemetry OBI) for zero-code trace-log correlation. |",
        "| **eBPF and Observability** | [Nubenetes Kubernetes and Multi-Cloud Observability with OpenTelemetry eBPF (OBI)](https://www.youtube.com/playlist?list=PLRTV86SuuRbk) | `Oct 2026` | Multi-cloud Kubernetes observability blueprints with OpenTelemetry eBPF (OBI), multi-backend Collector routing, tail-based sampling (80%-95% cost reduction), and Grafana LGTM stack integration (companion to [`/monitoring/`](/monitoring/)). |",
        "| **eBPF Kernel Telemetry** | [Nubenetes eBPF Metrics and Telemetry: Kernel Maps, OBI and Prometheus](https://www.youtube.com/playlist?list=PLZhOsH66dFmw) | `Oct 2026` | Zero-code RED metrics (Golden Signals), Linux kernel socket probes (`sockops`/`tcp_recvmsg`), eBPF map capacity monitoring, and Prometheus/Mimir Exemplars using OpenTelemetry eBPF (OBI). |",
        "| **eBPF Trace-Log Correlation** | [Nubenetes OpenTelemetry eBPF (OBI) Zero-Code Trace-Log Correlation](https://www.youtube.com/playlist?list=PLYmAuttxFYjA) | `Oct 2026` | Linux kernel internals and incident triage workflows for zero-code trace-log correlation with OpenTelemetry eBPF (OBI), `write`/`writev` syscall tracing, and Fluent Bit/Vector/Collector pipelines. |",
        "| **Full-Stack eBPF** | [Nubenetes Browser to Kernel: Full-Stack eBPF Observability (OBI)](https://www.youtube.com/playlist?list=PLIDgJtbMXQ6s) | `Oct 2026` | End-to-end zero-code observability from React/Angular SPAs and Next.js/Node.js SSR down to Linux kernel eBPF log enrichment via W3C Trace Context (`traceparent`) propagation. |",
        "| **SRE and SLO Governance** | [Nubenetes SLAs and SLOs Observability](https://www.youtube.com/playlist?list=PLBUzSeBwfM7M) | `Oct 2026` | Engineering guide to SLAs, SLOs, SLIs, Error Budgets, and P99 tail latency: Linux CFS CPU quota throttling, PromQL percentile math, canary SLO gates, and tail-based distributed tracing. |",
        "| **Observability Platforms** | [Nubenetes Enterprise Observability and Monitoring Platforms](https://www.youtube.com/playlist?list=PLcUy0RRCT9fg) | `Oct 2026` | Comparative architecture, high-load stress testing, TCO modeling, and air-gapped monitoring strategies across 12 enterprise observability platforms. |",
        "| **Grafana & Alloy on OpenShift** | [Nubenetes Grafana & Alloy Observability on OpenShift](https://www.youtube.com/playlist?list=PLKhyB4rhIIjw) | `Sep 2026` | Deploying Grafana Operator and Grafana Alloy telemetry collectors on Red Hat OpenShift, configuring Security Context Constraints (SCCs), resolving Thanos RBAC/403 issues, and building OpenTelemetry/eBPF pipelines. |",
        "| **Datadog on OpenShift** | [Nubenetes Datadog on OpenShift](https://www.youtube.com/playlist?list=PLR6nHneHUvqU) | `Sep 2026` | Deploying, tuning, and scaling the Datadog Agent and Operator on Red Hat OpenShift with Security Context Constraints (SCCs), edge log filtering, and FinOps ingestion cost control. |",
        "",
        "### 🔐 Zero-Trust Security, IAM & Software Supply Chain",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        '| **Azure Cross-Tenant Identity (Secretless UAMI & WIF)** | [Nubenetes Azure Cross-Tenant Identity: Secretless Managed Identity & Workload Federation](https://www.youtube.com/playlist?list=PLXtR-bPJqsng) | `Dec 2026` | 13-part progressive masterclass (5 Long Deep Dives + 2 Two-Host Podcasts EN/ES + 6 Technical Shorts) companion to [Blueprint #102 — Secretless Cross-Tenant Authentication on Azure](/azure/#architectural-blueprint-secretless-cross-tenant-authentication-on-azure-managed-identities-multitenant-app-registrations-workload-identity-federation-and-azure-container-apps): User-Assigned Managed Identities (UAMI), Multitenant App Registrations (`AzureADMultipleOrgs`), Entra Workload Identity Federation (`api://AzureADTokenExchange`), Azure Container Apps, Functions, Automation Accounts & AKS, Python/.NET `ClientAssertionCredential`, 5 enterprise scenarios (ISV SaaS, M&A, SOC/FinOps & AI Agents), Azure Lighthouse vs. Entra B2B decision rules, `AADSTS` fixes, and `€0.00` token-exchange FinOps. Companion podcasts: [EN (`mAe2wUp4dUE`)](https://www.youtube.com/watch?v=mAe2wUp4dUE&list=PLBMAtCXWYfZA) · [ES (`cFwPqIiMjBA`)](https://www.youtube.com/watch?v=cFwPqIiMjBA&list=PLB-3xSV3dAoU). |',
        "| **Microsoft Entra Resource Policy & Terraform** | [Nubenetes Microsoft Entra Resource Policy: Policies as Code & Terraform](https://www.youtube.com/playlist?list=PLIft90MRSSsI) | `Nov 2026` | 5-part engineering series (2 deep dives + 3 Shorts) on Microsoft Entra Resource Policy and Policies as Code with Terraform (`azuread`, `msgraph`, `azapi`): preventative identity guardrails, stopping misconfigurations and rogue admins, declarative CI/CD workflows, and safe policy rollouts. |",
        "| **NVIDIA NVKR: Supply Chain, SBOM & Release Factory** | [Nubenetes NVIDIA Kubernetes Recipes (NVKR): Supply Chain, SBOM & Release Guide](https://www.youtube.com/playlist?list=PLc06IRjYpC80) | `Nov 2026` | Architectural deep dive and Shorts on NVIDIA Kubernetes Recipes (`dsx-ai-factory/nvkr`): Go 1.27.4 `Definition → Run → Release` pipeline for NVKE and AICR, dependency DAG Plan inspection (`bin/nvkr run plan`/`graph`), Packer KVM QCOW2 node images, catalog-pinned Syft CycloneDX 1.5 offline SBOMs, Sigstore Cosign attestations, and `bin/nvkr release verify` policy enforcement. |",
        "| **Storage Compliance and IaC** | [Nubenetes Azure Storage WORM and ERP Compliance (Spain Central)](https://www.youtube.com/playlist?list=PLc2WtEw1pojo) | `Oct 2026` | Immutable WORM storage architecture on Azure Blob Storage (Terraform, Bicep, Ansible) in Spain Central for Commercial Code Art. 30, Anti-Fraud Law 11/2021, and VeriFactu compliance with 75%+ FinOps lifecycle savings. [SPANISH CONTENT] |",
        "| **Zero-Trust IAM and OIDC** | [Nubenetes OAuth2, OIDC and Entra ID Identity on Azure](https://www.youtube.com/playlist?list=PLcCUAwooFb6s) | `Dec 2026` | OAuth 2.0, OpenID Connect (OIDC), Microsoft Entra ID App Registrations, On-Behalf-Of (OBO) token exchange, Workload Identity Federation, and secretless zero-trust governance with Terraform. |",
        "| **Keycloak and Enterprise IAM** | [Nubenetes Keycloak and RHBK Enterprise IAM on OpenShift](https://www.youtube.com/playlist?list=PLUt4PJvFTysY) | `Sep 2026` | Enterprise identity architecture, Red Hat Build of Keycloak (RHBK), OAuth 2.1, OIDC federation, and multi-region high-availability replication on OpenShift. |",
        "",
        "### 🏗️ Cloud Architecture, IaC & FinOps Governance",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        "| **Azure Naming Tool & CAF Governance** | [Nubenetes Azure Naming Tool v5: CAF Governance, Terraform & Bicep](https://www.youtube.com/playlist?list=PLC-ZWbf-4aBg) | `Nov 2026` | Complete governance walkthrough, .NET 10 architectural teardown, and IaC automation guide for Microsoft's open-source `Azure/AzureNamingTool` v5: Cloud Adoption Framework (CAF) component rules, Blazor Server + SignalR UI, versioned REST APIs (v1/v2 `ApiResponse` envelope, Swagger UI), dual storage (`FileSystem` JSON vs Entity Framework Core 10 SQLite `azurenamingtool.db`), real-time Azure Tenant Name Validation (`Azure.ResourceManager.ResourceGraph`, `NotifyOnly`/`AutoIncrement`/`Fail`/`SuffixRandom`), Terraform `data \"http\"` and Azure DevOps integration, and Bicep App Service deployment (`solution.bicep`). |",
        "| **AWS Emulator, Terraform & CI/CD** | [Nubenetes AWS Emulator: Local AWS APIs, Terraform & CI/CD Guide](https://www.youtube.com/playlist?list=PLZOsodxc3GIM) | `Nov 2026` | End-to-end engineering walkthrough and survival guide for Amazon's open-source `aws/aws-emulator` (CC0-1.0, 436 Smithy/Rust service crates backed by `InMemoryEngine`): standalone execution (`127.0.0.1:9297` + `/__admin/health`), SDK/CLI routing (`AWS_ENDPOINT_URL` & `ca.pem`), Terraform & Atmos validation workflows (`501 Not Implemented` gaps vs LocalStack), ephemeral CI/CD sandboxing, `aws-emulator-embedded` in-process Rust tests, AI agent skill setup (`aws agent-toolkit add-skill`), release fidelity tracking (`v1.0.345`), 100+ GB build management, and telemetry opt-out. |",
        "| **IaC and Terraform (AVM Labs)** | [Nubenetes Azure Verified Modules (AVM) Terraform Labs](https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM) | `Oct 2026` | Hands-on Terraform AVM implementation labs companion to [`AVM & Managed DevOps Pools Blueprint`](/terraform/#architectural-blueprint-avm-terraform-and-github-actions-for-azure): VS Code/Azure CLI toolchain, Log Analytics sinks, Key Vault secrets, Storage CMK encryption, Private Endpoints, Azure Bastion zero-public-IP access, and Managed Identity RBAC. |",
        "| **Cloud Architecture (ALZ 2026)** | [Nubenetes Azure Landing Zones 2026: Enterprise CAF and Architecture Blueprint](https://www.youtube.com/playlist?list=PLCgDGrDt3kNU) | `Oct 2026` | Enterprise CAF reference architecture companion to [`/azure/`](/azure/): retiring the legacy CAF monolith in favor of AVM and ALZ Library (2026.10.0), Management Groups, Hub-Spoke vs. Virtual WAN, Private Endpoints, and zero-secret OIDC CI/CD. |",
        "| **Terraform & Azure DevOps** | [Nubenetes Terraform & Azure DevOps Automation](https://www.youtube.com/playlist?list=PLVaF5eQPP4Uc) | `Dec 2026` | 26-part architectural video & podcast series (EN/ES) companion to [`Dual-Repo Azure Terraform & Simulated Stacks Blueprint`](/terraform/#architectural-blueprint-multi-region-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization), [`nubenetes/terraform-azure-devops`](https://github.com/nubenetes/terraform-azure-devops) (`v1.8.14` live baseline), and [`nubenetes/terraform-azure-devops-agentic`](https://github.com/nubenetes/terraform-azure-devops-agentic) (`v2.5.0-agentic` CAF/WAF Dec 2026 & 5 Master Lifecycle Pipelines). |",
        "| **FinOps and Cloud Cost** | [Nubenetes Azure Hybrid IaaS FinOps Framework](https://www.youtube.com/playlist?list=PLaNxiRbEBYJ8) | `Oct 2026` | Mathematical break-even decision models and continuous automation for Azure IaaS: Azure Hybrid Benefit (AHUB), Constrained vCPUs, Premium SSD v2 decoupling, and AMA/DCR edge log filtering. |",
        "| **FinOps and Kubernetes** | [Nubenetes Kubernetes Rightsizing and FinOps](https://www.youtube.com/playlist?list=PLZ-bpd1sEISs) | `Sep 2026` | Pod failure analysis, container CPU/memory resource optimization, VPA/Goldilocks strategies, and AI-driven workload rightsizing for Kubernetes clusters. |",
        "",
        "### 🌐 Modern Web Engineering & Browser AI",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        '| **Modern Web Guidance (`GoogleChrome`)** | [Nubenetes Modern Web Guidance (GoogleChrome): INP, Built-in AI, Passkeys & CSS](https://www.youtube.com/playlist?list=PLGAd0E0sFnHo) | `Nov 2026` | 5-part focused series based on `GoogleChrome/modern-web-guidance`: fixing AI-generated web code with Baseline APIs, `scheduler.yield()` for INP responsiveness, Browser Built-in AI & WebGPU local inference, WebAuthn Passkeys, and CSS Anchor Positioning. |',
        "",
        "### 🚀 CI/CD, GitOps & Event Streaming",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        "| **Apache Kafka 4.x & Event Streaming** | [Nubenetes Apache Kafka 4.x: KRaft, Tiered/Diskless Storage, Schema Registry & SRE Guide](https://www.youtube.com/playlist?list=PLLNGug_lQ4z8) | `Nov 2026` | 14-part engineering track (7 architectural deep dives + 7 Shorts) companion to [`/message-queue/`](/message-queue/) covering Apache Kafka 4.0–4.4 internals: post-ZooKeeper KRaft `@metadata` consensus & Strimzi `KafkaNodePool` isolation, KIP-848 incremental consumer rebalancing & KIP-932 Share Groups (KIP-1222 lease renewal, KIP-1191 DLQs), Tiered Storage (KIP-405, KIP-1023, KIP-1241 delayed upload) to Diskless Kafka (KIP-1150, KIP-1163, AutoMQ, WarpStream, Redpanda Cloud Topics, Aiven Inkless), 5-byte Schema Registry wire contracts (Confluent, Karapace, Apicurio, AxonOps Go + MCP), MirrorMaker 2 multi-region DR & offset translation vs Cluster Linking, JMX P1 alerting (KIP-1291, KIP-714, Strimzi Drain Cleaner), and SRE broker benchmarks (Kafka vs Redpanda vs Pulsar vs RabbitMQ vs NATS JetStream). |",
        "| **GitOps CI/CD (Jenkins, ArgoCD & Backstage)** | [Nubenetes GitOps CI/CD (Jenkins & ArgoCD)](https://www.youtube.com/playlist?list=PLPVp_aWNumcM) | `Sep 2026` | End-to-end declarative GitOps pipelines companion to [`GKE Reference Platform (jenkins-2026)`](/jenkins/) & [`nubenetes/jenkins-2026`](https://github.com/nubenetes/jenkins-2026): combining Jenkins, ArgoCD, Backstage Internal Developer Portals, Golden Path templates on GKE/OpenShift, and parameterized k6 load-testing validation gates. |",
        "| **GitOps and ArgoCD** | [Nubenetes ArgoCD and GitOps Automation](https://www.youtube.com/playlist?list=PLYbmzkhLGOtI) | `Dec 2026` | Declarative GitOps deployments, ArgoCD ApplicationSets, sync waves, multi-cluster architectures, and progressive delivery on Kubernetes and OpenShift (companion to [`/argo/`](/argo/) & [`/gitops/`](/gitops/)). |",
        "| **Jenkins Pure GitOps** | [Nubenetes Jenkins Pure GitOps (Without Git Parameter)](https://www.youtube.com/playlist?list=PLMiMCcgzkPpw) | `Sep 2026` | Declarative pull-based GitOps architectures, multi-cluster delivery with ArgoCD, and automated canary rollouts eliminating manual Jenkins UI Git Parameter dropdowns. |",
        "| **Jenkins CI/CD Automation** | [Nubenetes Jenkins Git Parameter Automation](https://www.youtube.com/playlist?list=PLaqfcvWjZHso) | `Sep 2026` | Enterprise immutable promotion, SCM tagging, release validation, and CI/CD pipelines using the Jenkins Git Parameter plugin and GitOps delivery patterns. |",
        "| **Enterprise Modernization** | [Nubenetes TIBCO BWCE Modernization and GitOps](https://www.youtube.com/playlist?list=PLRz_DgUi73hc) | `Sep 2026` | Enterprise containerization, canary rollouts, Linux CFS CPU throttling tuning, and GitOps delivery pipelines for TIBCO BusinessWorks Container Edition (BWCE) on Kubernetes. |",
        "",
        "### 🏥 Applied & Healthcare AI Strategy",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        "| **Medical Imaging AI Ecosystem (2026)** | [Nubenetes Medical Imaging AI: Clinical Ecosystem & Strategy (2026)](https://www.youtube.com/playlist?list=PLEy77ddIvsH4) | `Nov 2026` | Strategic and architectural analysis of the 2026 medical imaging AI ecosystem following the post-hype clinical correction: hospital radiology AI orchestration gateways (Incepto Medical), quantitative biomarkers and radiomics (Quibim), non-contrast CT stroke triage (Methinks AI), dermatology screening (Legit.Health), post-market model drift (\"algorithm zombies\"), EU MDR, EU AI Act, and EUCAIM. |",
        "| **IA en Imagen Médica (Español)** | [Nubenetes IA en Imagen Médica: Ecosistema Clínico y Estrategia (Español)](https://www.youtube.com/playlist?list=PLPshE-mkC590) | `Nov 2026` | Análisis estratégicos en español sobre el ecosistema de la inteligencia artificial en imagen médica tras la corrección clínica de 2026 (crecimiento anual del 34,2% en España): orquestación radiológica (Incepto Medical), biomarcadores (Quibim), triaje de ictus (Methinks AI), dermatología (Legit.Health), algoritmos zombis, contratación pública y regulación CE/FDA/EU AI Act. [SPANISH CONTENT] |",
        "",
        "### 🎙️ Podcasts, Cloud Native Radar & Strategy",
        "",
        "| Dimension | Curated Playlist | Updated | Focus Area |",
        "| :--- | :--- | :---: | :--- |",
        "| **Podcasts (English)** | [Cloud Native Podcasts (English)](https://www.youtube.com/playlist?list=PLBMAtCXWYfZA) | `Dec 2026` | Curated deep-dive audio/video masterclasses covering Azure Cross-Tenant Identity (Secretless UAMI & WIF), Snowflake Enterprise, Cloud Data & Open Lakehouse, Databricks Enterprise, Forward Deployed Engineering (FDE), Software Engineer vs. AI Engineer & DevOps/SRE, Azure SRE Agent, AWS Ops Agent (AWS SRE Agent), GCP Gemini Cloud Assist, AI Software Factories, the 48-Concept AI Atlas, VMs & Docker to Kubernetes FinOps, AI SRE, NVIDIA NVKR, Apache Kafka 4.x, Microsoft Foundry, Kubernetes platforms, OpenShift 4.20/5, P99 latency, eBPF (OBI), Gateway API, and GKE. |",
        "| **Podcasts (Español)** | [Podcasts (Español)](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) | `Dec 2026` | Masterclasses y análisis arquitectónicos en español: Autenticación Cross-Tenant Sin Secretos en Azure, Snowflake Empresarial, Plataformas de Datos Cloud y Open Lakehouse, Databricks Empresarial, Ingeniería Forward Deployed (FDE), Ingeniero de Software vs. IA y DevOps/SRE, Azure SRE Agent, AWS Ops Agent (AWS SRE Agent), GCP Gemini Cloud Assist, Fábricas de Software con IA, Microsoft Foundry, observabilidad eBPF, OpenShift 4.20 y arquitecturas cloud native enterprise. [SPANISH CONTENT] |",
        "| **Awesome Kubernetes & Radar Guide** | [Nubenetes Awesome Kubernetes and Cloud Native Guide](https://www.youtube.com/playlist?list=PLH1sVn4CEfPY) | `Sep 2026` | Curated cloud-native architectural guides, 2026 Nubenetes V2 technology radars, Model Context Protocol (MCP) workflows, and production Kubernetes blueprints. |",
        "| **Cloud Native Tutorials** | [Nubenetes Cloud Native Architecture and Tutorials](https://www.youtube.com/playlist?list=PLQAXmE_Qq4bU) | `Sep 2026` | Foundational cloud-native architectures, split-brain DNS & FQDN routing, Jenkins/Traefik modernization tutorials, and platform engineering blueprints. |",
        "| **SRE Decision Architecture** | [Nubenetes JevOps and System 1 Decision Models](https://www.youtube.com/playlist?list=PLWwVdOapXzDc) | `Sep 2026` | Reflexive System 1 decision models for cloud-native infrastructure, submillisecond log filtering, John Rood's Law for safe AI failure modes, and production deployment patterns. |",
        "| **Global Engineering Teams** | [Nubenetes Employer of Record (EOR) and Native Teams](https://www.youtube.com/playlist?list=PLY9afYE9hx70) | `Sep 2026` | Global remote employment, Employer of Record (EOR) architectures, Native Teams guides, payroll compliance, and international engineering hiring without freelance bureaucracy. |",
    ])

    # Dynamically append any newly discovered @nubenetes playlists from inventory
    known_playlist_ids = {
        "PLXtR-bPJqsng",
        "PLWWYjsdvUwVE",
        "PLSiV_fcUcoHc",
        "PLDUUxWPCUnQs",
        "PLYLndwQDYq9I",
        "PLfkep3Pg5NfA",
        "PLBr9Mb1r_dWM",
        "PLelL9hvj6Tfo",
        "PLRghby2v9o6Q",
        "PLdo13p7J73n4",
        "PLaeTtfcGN1dw",
        "PLfL-UbeVCZqs",
        "PLb6TCKk2t0DE",
        "PLIft90MRSSsI",
        "PLTnJqweOdjPU",
        "PLTWdjaOFYLCg",
        "PLU_tovQ-veEc",
        "PLGAd0E0sFnHo",
        "PLLvKIaVqVF78",
        "PLc06IRjYpC80",
        "PLa99gsQrC--U",
        "PLckcDbnSNdbE",
        "PLLNGug_lQ4z8",
        "PLC-ZWbf-4aBg",
        "PLZOsodxc3GIM",
        "PLGtiisOtFk3s",
        "PLPVDu1Q58BQM",
        "PLEy77ddIvsH4",
        "PLPshE-mkC590",
        "PLE9XanQNEMZs",
        "PLXDBfnEd7RX8",
        "PLF-sI1t2ehbs",
        "PLIHPlQVunY48", "PLCvH88mzNLo8",
        "PLUlxI33bzjWQ", "PLAs2nHm8nh2A",
        "PLBZl7QsgYjrw", "PLNKD2Ya-t0zM", "PLCgDGrDt3kNU", "PLaNxiRbEBYJ8", "PLZ-bpd1sEISs",
        "PLc2WtEw1pojo", "PLcCUAwooFb6s", "PLUt4PJvFTysY", "PLDbL5Dh24a5g",
        "PLOb7y_S6Kcd8", "PLWGYAgXdQh44", "PLI0K_-6LrXgM", "PLRTV86SuuRbk",
        "PLZhOsH66dFmw", "PLYmAuttxFYjA", "PLIDgJtbMXQ6s", "PLBUzSeBwfM7M",
        "PLcUy0RRCT9fg", "PLR6nHneHUvqU", "PLYbmzkhLGOtI", "PLMiMCcgzkPpw",
        "PLaqfcvWjZHso", "PLcgcGU_pGpv8", "PLNtKxnT9mK7g", "PLRz_DgUi73hc",
        "PLWwVdOapXzDc", "PLH1sVn4CEfPY", "PLQAXmE_Qq4bU", "PLY9afYE9hx70",
        "PLKhyB4rhIIjw", "PLMgCx_Yg_x48", "PLVaF5eQPP4Uc", "PLPVp_aWNumcM",
        "PLBMAtCXWYfZA", "PLB-3xSV3dAoU",
    }
    discovered_rows = []
    for url, entry in inventory.items():
        if not isinstance(entry, dict):
            continue
        if "playlist?list=" in url and (entry.get("company") == "Nubenetes" or entry.get("source_provenance") == "Official @nubenetes YouTube Channel"):
            m_pl = re.search(r"[?&]list=([^&#]+)", url)
            pl_id = m_pl.group(1) if m_pl else ""
            if pl_id and pl_id not in known_playlist_ids:
                known_playlist_ids.add(pl_id)
                dim_label = clean_header(str(entry.get("technology") or entry.get("category") or "Cloud Native"))
                pl_title = str(entry.get("title") or "Nubenetes Playlist").replace("(Playlist)", "").replace("|", "-").strip()
                pl_summary = str(entry.get("ai_summary") or entry.get("description") or "").splitlines()[0].replace("|", "-").strip()
                updated_date = PLAYLIST_DATES.get(pl_id, "2026")
                discovered_rows.append(f"| **{dim_label}** | [{pl_title}]({url}) | `{updated_date}` | {pl_summary} |")

    if discovered_rows:
        overview_content.append("### 🌐 Additional Curated Tracks")
        overview_content.append("")
        overview_content.append("| Dimension | Curated Playlist | Updated | Focus Area |")
        overview_content.append("| :--- | :--- | :---: | :--- |")
        overview_content.extend(discovered_rows)
        overview_content.append("")

    hub_jsonld_tag = build_video_jsonld_script(hub_jsonld_sample, list_name="Nubenetes Agentic Video Hub Top Ranked Videos")
    if hub_jsonld_tag:
        overview_content.append("")
        overview_content.append(hub_jsonld_tag)
        overview_content.append("")

    # Enrich playlist table rows on /videos/ with direct Learning Dimension deep links (#playlist-<PID>)
    enriched_overview = []
    for ln in overview_content:
        if ln.startswith("| ") and "youtube.com/playlist?list=" in ln and "/videos/" not in ln and ln.endswith("|"):
            m_pid = re.search(r"youtube\.com/playlist\?list=([A-Za-z0-9_-]+)", ln)
            if m_pid:
                pid = m_pid.group(1)
                dim_info = playlist_to_dim.get(pid)
                if dim_info:
                    dim_slug, dim_short = dim_info
                    dim_link = f"[Play in {dim_short}](/videos/{dim_slug}/#playlist-{pid})"
                    if ln.endswith(" [SPANISH CONTENT] |"):
                        ln = ln[: -len(" [SPANISH CONTENT] |")] + f" · {dim_link} [SPANISH CONTENT] |"
                    else:
                        ln = ln[: -len(" |")] + f" · {dim_link} |"
        enriched_overview.append(ln)

    enriched_overview.append("")
    with open(os.path.join(VIDEOS_DIR, "index.md"), "w") as f:
        f.write("\n".join(enriched_overview))
    print(f"Generated {VIDEOS_DIR}/index.md")

    # Update MkDocs Nav
    update_mkdocs_nav()
    refresh_index_video_spotlight(inventory)
    from src.official_video_radar import refresh_index_official_radar
    refresh_index_official_radar()

def update_mkdocs_nav():
    mkdocs_path = "v2-mkdocs.yml"
    if not os.path.exists(mkdocs_path):
        return
    with open(mkdocs_path, "r") as f:
        content = f.read()

    # Match exact entry and replace with nested list
    old_entry = '- "Agentic Video Hub": videos.md'
    new_entry = """- "Agentic Video Hub":
      - "Overview": videos/index.md
      - "AI Agents and MCP": videos/ai-agents.md
      - "DevOps, IaC, and SRE": videos/devops-iac.md
      - "Cloud Native Core": videos/cloud-native.md
      - "Fundamentals": videos/fundamentals.md"""

    if old_entry in content:
        content = content.replace(old_entry, new_entry)
        with open(mkdocs_path, "w") as f:
            f.write(content)
        print("Updated v2-mkdocs.yml navigation.")
    else:
        print("v2-mkdocs.yml navigation is already updated or entry not found.")

def get_category_video_tracks() -> dict:
    """Return curated companion @nubenetes / official video series per V2 category slug.

    Pure helper safe to import without network calls or side effects. Prefers internal
    Video Hub anchors where available and caps each category at 3 tracks.
    """
    return {
        "sre": [
            {"title": "Azure SRE Agent (30-Part Masterclass)", "url": "/videos/#enterprise-ai-agents-agentic-sre", "updated": "Dec 2026"},
            {"title": "AI SRE & Agentic Operations", "url": "https://www.youtube.com/playlist?list=PLckcDbnSNdbE", "updated": "Dec 2026"},
            {"title": "SLAs, SLOs & Error Budgets", "url": "https://www.youtube.com/playlist?list=PLBUzSeBwfM7M", "updated": "Oct 2026"},
        ],
        "monitoring": [
            {"title": "Azure SRE Agent (30-Part Masterclass)", "url": "/videos/#enterprise-ai-agents-agentic-sre", "updated": "Dec 2026"},
            {"title": "OpenTelemetry eBPF (OBI)", "url": "https://www.youtube.com/playlist?list=PLRTV86SuuRbk", "updated": "Oct 2026"},
            {"title": "Enterprise Observability Platforms", "url": "https://www.youtube.com/playlist?list=PLcUy0RRCT9fg", "updated": "Oct 2026"},
        ],
        "grafana": [
            {"title": "Grafana & Alloy on OpenShift", "url": "https://www.youtube.com/playlist?list=PLKhyB4rhIIjw", "updated": "Sep 2026"},
            {"title": "OpenTelemetry eBPF (OBI)", "url": "https://www.youtube.com/playlist?list=PLRTV86SuuRbk", "updated": "Oct 2026"},
        ],
        "prometheus": [
            {"title": "eBPF Kernel Telemetry & Prometheus", "url": "https://www.youtube.com/playlist?list=PLZhOsH66dFmw", "updated": "Oct 2026"},
            {"title": "SLAs, SLOs & Error Budgets", "url": "https://www.youtube.com/playlist?list=PLBUzSeBwfM7M", "updated": "Oct 2026"},
        ],
        "ai-agents-mcp": [
            {"title": "Azure SRE Agent (30-Part Masterclass)", "url": "/videos/#enterprise-ai-agents-agentic-sre", "updated": "Dec 2026"},
            {"title": "MCP SRE Agents & Security", "url": "https://www.youtube.com/playlist?list=PLa99gsQrC--U", "updated": "Dec 2026"},
            {"title": "AI Software Factories (25-Part)", "url": "https://www.youtube.com/playlist?list=PLdo13p7J73n4", "updated": "Dec 2026"},
        ],
        "ai": [
            {"title": "The 48-Concept AI Atlas (27-Part)", "url": "https://www.youtube.com/playlist?list=PLaeTtfcGN1dw", "updated": "Dec 2026"},
            {"title": "AI Graph Architecture & Swarms", "url": "https://www.youtube.com/playlist?list=PLE9XanQNEMZs", "updated": "Dec 2026"},
            {"title": "NVIDIA SkillEvaluator & Security", "url": "https://www.youtube.com/playlist?list=PLGtiisOtFk3s", "updated": "Nov 2026"},
        ],
        "ai-engineering": [
            {"title": "The 48-Concept AI Atlas (27-Part)", "url": "https://www.youtube.com/playlist?list=PLaeTtfcGN1dw", "updated": "Dec 2026"},
            {"title": "AI Software Factories (25-Part)", "url": "https://www.youtube.com/playlist?list=PLdo13p7J73n4", "updated": "Dec 2026"},
        ],
        "ai-rag-okf": [
            {"title": "2026 AI Knowledge Stack: RAG & OKF", "url": "https://www.youtube.com/playlist?list=PLb6TCKk2t0DE", "updated": "Dec 2026"},
            {"title": "AI Graph Architecture & GraphRAG", "url": "https://www.youtube.com/playlist?list=PLE9XanQNEMZs", "updated": "Dec 2026"},
            {"title": "Microsoft Foundry Architecture", "url": "https://www.youtube.com/playlist?list=PLIHPlQVunY48", "updated": "Dec 2026"},
        ],
        "enterprise-ai-platforms": [
            {"title": "Enterprise AI Platforms vs K8s", "url": "https://www.youtube.com/playlist?list=PLBZl7QsgYjrw", "updated": "Dec 2026"},
            {"title": "FinOps for Agentic AI Architectures", "url": "https://www.youtube.com/playlist?list=PLLvKIaVqVF78", "updated": "Dec 2026"},
            {"title": "Microsoft Foundry on AKS", "url": "https://www.youtube.com/playlist?list=PLTnJqweOdjPU", "updated": "Nov 2026"},
        ],
        "azure": [
            {"title": "Azure Cross-Tenant Identity (WIF)", "url": "https://www.youtube.com/playlist?list=PLXtR-bPJqsng", "updated": "Dec 2026"},
            {"title": "AKS for IT Admins (36 Eps · MS Learn)", "url": "/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins", "updated": "Nov 2026"},
            {"title": "Azure SRE Agent (30-Part Masterclass)", "url": "/videos/#enterprise-ai-agents-agentic-sre", "updated": "Dec 2026"},
            {"title": "Azure Landing Zones 2026 (ALZ)", "url": "https://www.youtube.com/playlist?list=PLCgDGrDt3kNU", "updated": "Oct 2026"},
        ],
        "aws": [
            {"title": "AWS Emulator & Terraform CI/CD", "url": "https://www.youtube.com/playlist?list=PLZOsodxc3GIM", "updated": "Nov 2026"},
            {"title": "VMs & Docker to K8s FinOps", "url": "https://www.youtube.com/playlist?list=PLfL-UbeVCZqs", "updated": "Dec 2026"},
        ],
        "GoogleCloudPlatform": [
            {"title": "Google Cloud (GCP) & GKE Architecture", "url": "https://www.youtube.com/playlist?list=PLNtKxnT9mK7g", "updated": "Sep 2026"},
            {"title": "GitOps CI/CD on GKE (jenkins-2026)", "url": "https://www.youtube.com/playlist?list=PLPVp_aWNumcM", "updated": "Sep 2026"},
        ],
        "terraform": [
            {"title": "Terraform & Azure DevOps (26-Part)", "url": "https://www.youtube.com/playlist?list=PLVaF5eQPP4Uc", "updated": "Dec 2026"},
            {"title": "Azure Verified Modules (AVM) Labs", "url": "https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM", "updated": "Oct 2026"},
            {"title": "Azure Naming Tool v5 & CAF", "url": "https://www.youtube.com/playlist?list=PLC-ZWbf-4aBg", "updated": "Nov 2026"},
        ],
        "iac": [
            {"title": "Terraform & Azure DevOps (26-Part)", "url": "https://www.youtube.com/playlist?list=PLVaF5eQPP4Uc", "updated": "Dec 2026"},
            {"title": "Azure Verified Modules (AVM) Labs", "url": "https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM", "updated": "Oct 2026"},
            {"title": "Entra Resource Policy & Terraform", "url": "https://www.youtube.com/playlist?list=PLIft90MRSSsI", "updated": "Nov 2026"},
        ],
        "securityascode": [
            {"title": "Entra Resource Policy & Terraform", "url": "https://www.youtube.com/playlist?list=PLIft90MRSSsI", "updated": "Nov 2026"},
            {"title": "OAuth2, OIDC & Entra ID Zero-Trust", "url": "https://www.youtube.com/playlist?list=PLcCUAwooFb6s", "updated": "Dec 2026"},
            {"title": "Keycloak & RHBK Enterprise IAM", "url": "https://www.youtube.com/playlist?list=PLUt4PJvFTysY", "updated": "Sep 2026"},
        ],
        "devsecops": [
            {"title": "NVIDIA NVKR: SBOM & Cosign Factory", "url": "https://www.youtube.com/playlist?list=PLc06IRjYpC80", "updated": "Nov 2026"},
            {"title": "MCP SRE Agents & Security", "url": "https://www.youtube.com/playlist?list=PLa99gsQrC--U", "updated": "Dec 2026"},
        ],
        "kubernetes-security": [
            {"title": "NVIDIA NVKR: SBOM & Supply Chain", "url": "https://www.youtube.com/playlist?list=PLc06IRjYpC80", "updated": "Nov 2026"},
            {"title": "MCP SRE Agents & Security", "url": "https://www.youtube.com/playlist?list=PLa99gsQrC--U", "updated": "Dec 2026"},
            {"title": "OAuth2, OIDC & Zero-Trust IAM", "url": "https://www.youtube.com/playlist?list=PLcCUAwooFb6s", "updated": "Dec 2026"},
        ],
        "kubernetes-autoscaling": [
            {"title": "Kubernetes Autoscaling (HPA/KEDA/Karpenter)", "url": "https://www.youtube.com/playlist?list=PLF-sI1t2ehbs", "updated": "Dec 2026"},
            {"title": "Kubernetes Rightsizing & FinOps", "url": "https://www.youtube.com/playlist?list=PLZ-bpd1sEISs", "updated": "Sep 2026"},
        ],
        "managed-kubernetes-in-public-cloud": [
            {"title": "VMs & Docker to K8s FinOps (28-Part)", "url": "https://www.youtube.com/playlist?list=PLfL-UbeVCZqs", "updated": "Dec 2026"},
            {"title": "Enterprise K8s Platforms (AKS/OCP/Rancher)", "url": "https://www.youtube.com/playlist?list=PLAs2nHm8nh2A", "updated": "Dec 2026"},
            {"title": "AKS for IT Admins (36 Eps · MS Learn)", "url": "/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins", "updated": "Nov 2026"},
        ],
        "kubernetes": [
            {"title": "AKS for IT Admins (36 Eps · MS Learn)", "url": "/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins", "updated": "Nov 2026"},
            {"title": "VMs & Docker to K8s FinOps (28-Part)", "url": "https://www.youtube.com/playlist?list=PLfL-UbeVCZqs", "updated": "Dec 2026"},
            {"title": "Multi-Distro Kubernetes & Ingress", "url": "https://www.youtube.com/playlist?list=PLcgcGU_pGpv8", "updated": "Sep 2026"},
        ],
        "docker": [
            {"title": "VMs & Docker to K8s FinOps (28-Part)", "url": "https://www.youtube.com/playlist?list=PLfL-UbeVCZqs", "updated": "Dec 2026"},
            {"title": "AKS for IT Admins (36 Eps · MS Learn)", "url": "/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins", "updated": "Nov 2026"},
        ],
        "ocp5": [
            {"title": "Red Hat OpenShift 5 Guide", "url": "https://www.youtube.com/playlist?list=PLXDBfnEd7RX8", "updated": "Dec 2026"},
            {"title": "ARO with Hosted Control Planes (HCP)", "url": "https://www.youtube.com/playlist?list=PLU_tovQ-veEc", "updated": "Nov 2026"},
        ],
        "ocp4": [
            {"title": "OpenShift 4.20 (Day 0 to Day 2)", "url": "https://www.youtube.com/playlist?list=PLDbL5Dh24a5g", "updated": "Oct 2026"},
            {"title": "OpenShift Legacy & Air-Gapped", "url": "https://www.youtube.com/playlist?list=PLOb7y_S6Kcd8", "updated": "Sep 2026"},
        ],
        "openshift": [
            {"title": "Red Hat OpenShift 5 Guide", "url": "https://www.youtube.com/playlist?list=PLXDBfnEd7RX8", "updated": "Dec 2026"},
            {"title": "ARO with Hosted Control Planes (HCP)", "url": "https://www.youtube.com/playlist?list=PLU_tovQ-veEc", "updated": "Nov 2026"},
            {"title": "OpenShift 4.20 (Day 0 to Day 2)", "url": "https://www.youtube.com/playlist?list=PLDbL5Dh24a5g", "updated": "Oct 2026"},
        ],
        "istio": [
            {"title": "Istio Ambient Mesh & Gateway API", "url": "https://www.youtube.com/playlist?list=PLWGYAgXdQh44", "updated": "Oct 2026"},
            {"title": "Service Mesh vs Kernel eBPF (OBI)", "url": "https://www.youtube.com/playlist?list=PLI0K_-6LrXgM", "updated": "Oct 2026"},
        ],
        "servicemesh": [
            {"title": "Istio Ambient Mesh & Gateway API", "url": "https://www.youtube.com/playlist?list=PLWGYAgXdQh44", "updated": "Oct 2026"},
            {"title": "Service Mesh vs Kernel eBPF (OBI)", "url": "https://www.youtube.com/playlist?list=PLI0K_-6LrXgM", "updated": "Oct 2026"},
        ],
        "kubernetes-networking": [
            {"title": "Gateway API & Traefik Ingress Mesh", "url": "https://www.youtube.com/playlist?list=PLMgCx_Yg_x48", "updated": "Sep 2026"},
            {"title": "Istio Ambient Mesh & Gateway API", "url": "https://www.youtube.com/playlist?list=PLWGYAgXdQh44", "updated": "Oct 2026"},
        ],
        "finops": [
            {"title": "FinOps for Agentic AI Architectures", "url": "https://www.youtube.com/playlist?list=PLLvKIaVqVF78", "updated": "Dec 2026"},
            {"title": "Azure Hybrid IaaS FinOps Framework", "url": "https://www.youtube.com/playlist?list=PLaNxiRbEBYJ8", "updated": "Oct 2026"},
            {"title": "Kubernetes Rightsizing & FinOps", "url": "https://www.youtube.com/playlist?list=PLZ-bpd1sEISs", "updated": "Sep 2026"},
        ],
        "message-queue": [
            {"title": "Apache Kafka 4.x: KRaft & Tiered Storage", "url": "https://www.youtube.com/playlist?list=PLLNGug_lQ4z8", "updated": "Nov 2026"},
        ],
        "jenkins": [
            {"title": "GitOps CI/CD (Jenkins & ArgoCD)", "url": "https://www.youtube.com/playlist?list=PLPVp_aWNumcM", "updated": "Sep 2026"},
            {"title": "Jenkins Pure GitOps", "url": "https://www.youtube.com/playlist?list=PLMiMCcgzkPpw", "updated": "Sep 2026"},
            {"title": "Jenkins Git Parameter Automation", "url": "https://www.youtube.com/playlist?list=PLaqfcvWjZHso", "updated": "Sep 2026"},
        ],
        "argo": [
            {"title": "ArgoCD & GitOps Automation", "url": "https://www.youtube.com/playlist?list=PLYbmzkhLGOtI", "updated": "Dec 2026"},
            {"title": "GitOps CI/CD (Jenkins & ArgoCD)", "url": "https://www.youtube.com/playlist?list=PLPVp_aWNumcM", "updated": "Sep 2026"},
        ],
        "gitops": [
            {"title": "ArgoCD & GitOps Automation", "url": "https://www.youtube.com/playlist?list=PLYbmzkhLGOtI", "updated": "Dec 2026"},
            {"title": "Jenkins Pure GitOps", "url": "https://www.youtube.com/playlist?list=PLMiMCcgzkPpw", "updated": "Sep 2026"},
        ],
        "cicd": [
            {"title": "AI Software Factories (25-Part)", "url": "https://www.youtube.com/playlist?list=PLdo13p7J73n4", "updated": "Dec 2026"},
            {"title": "GitOps CI/CD (Jenkins & ArgoCD)", "url": "https://www.youtube.com/playlist?list=PLPVp_aWNumcM", "updated": "Sep 2026"},
        ],
        "project-management-methodology": [
            {"title": "AI Software Factories (25-Part)", "url": "https://www.youtube.com/playlist?list=PLdo13p7J73n4", "updated": "Dec 2026"},
            {"title": "Employer of Record (EOR) & Global Teams", "url": "https://www.youtube.com/playlist?list=PLY9afYE9hx70", "updated": "Sep 2026"},
        ],
    }


if __name__ == "__main__":
    generate_v2_videos()
