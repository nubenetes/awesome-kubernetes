import os
import re
import copy
import html
import json
import math
import hashlib
import asyncio
import unicodedata
import yaml
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode, quote
try:
    from yaml import CSafeLoader as Loader
except ImportError:
    from yaml import SafeLoader as Loader
import httpx
from datetime import datetime
from typing import List, Dict, Set, Any, Tuple
from src.config import GEMINI_API_KEYS, GH_TOKEN, TARGET_REPO, MADRID_TZ, INVENTORY_PATH
from src.gemini_utils import (
    call_gemini_with_retry,
    normalize_url,
    clean_toc_text,
    get_github_activity,
    fetch_youtube_metadata,
    sanitize_trailing_slashes,
    is_invalid_or_generic_redirect,
    SESSION_TRACKER,
    GeminiBudgetExceeded,
)
from src.logger import log_event
from src.inventory_manager import update_inventory_entry
from src.awesome_page import build_awesome_lists_header
from src.enrichment import compute_momentum_score
from src.fast_enrich import get_readable_category, is_boilerplate_summary
from src.eu_sovereign_blueprints import EU_SOVEREIGN_BLUEPRINTS
from src.neoclouds_blueprints import NEOCLOUDS_BLUEPRINTS
from src.cloud_landing_zone_blueprints import CLOUD_LANDING_ZONE_BLUEPRINTS
from src.ai_engineering_blueprint import get_ai_engineering_blueprints
from src.ai_engineering_generator import generate_ai_engineering_chart
from src.ai_big_picture_generator import (
    build_ai_big_picture_section,
    generate_ai_big_picture_svg,
)
from src.devops_big_picture_generator import (
    build_devops_big_picture_section,
    generate_devops_big_picture_svg,
)
from src.ai_gateways_generator import (
    build_ai_gateways_section,
    generate_ai_gateways_svg,
)
from src.k8s_stop_signals_generator import (
    build_k8s_stop_signals_section,
    generate_k8s_stop_signals_svg,
)
from src.blueprints_gallery import (
    build_curated_homepage_markdown,
    collapse_excess_blank_lines,
    extract_blueprints_catalog,
    inject_svg_intrinsic_dimensions,
    render_blueprints_gallery_md,
)
from src.v2_video_portal import (
    PLAYLIST_DATES,
    classify_video_provenance,
    extract_playlist_id,
    extract_youtube_id,
    get_category_video_tracks,
    is_short_video,
    to_embed_url,
)


def _slugify_toc_heading(value: str, separator: str = "-") -> str:
    """Pure-stdlib equivalent of markdown.extensions.toc.slugify (zero third-party deps)."""
    norm = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    norm = re.sub(r"[^\w\s-]", "", norm).strip().lower()
    return re.sub(rf"[{re.escape(separator)}\s]+", separator, norm)


def nuclear_strip(text: str) -> str:
    """Mandate 30: MD039 - Removes all leading/trailing whitespace including hidden unicode characters."""
    if not text: return ""
    # Purge all known whitespace characters (standard, non-breaking, thin, etc.)
    text = re.sub(r'^[\s\u00a0\u200b\u1680\u180e\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+', '', text)
    text = re.sub(r'[\s\u00a0\u200b\u1680\u180e\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$', '', text)
    return text.replace("==", "")


def deduplicate_markdown_headings(md: str) -> str:
    """Ensure every ATX heading in a rendered Markdown document is case-insensitively unique (MD024)."""
    if not md:
        return md
    lines = md.splitlines()
    out = []
    seen: Set[str] = set()
    idx = 0

    # Preserve leading YAML frontmatter untouched
    if lines and lines[0].strip() == "---":
        out.append(lines[0])
        idx = 1
        while idx < len(lines):
            out.append(lines[idx])
            if lines[idx].strip() in ("---", "..."):
                idx += 1
                break
            idx += 1

    fence_char = ""
    fence_len = 0
    heading_re = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
    fence_re = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")

    while idx < len(lines):
        line = lines[idx]
        idx += 1
        fm = fence_re.match(line)
        if fm:
            marker, rest = fm.group(1), fm.group(2)
            if not fence_char:
                fence_char, fence_len = marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not rest.strip():
                fence_char, fence_len = "", 0
            out.append(line)
            continue

        if fence_char:
            out.append(line)
            continue

        hm = heading_re.match(line)
        if not hm:
            out.append(line)
            continue

        hashes, raw_title = hm.group(1), hm.group(2)
        clean_title = re.sub(r"\s+#+$", "", raw_title).strip()
        norm = clean_title.lower()
        if norm not in seen:
            seen.add(norm)
            out.append(f"{hashes} {clean_title}")
            continue

        counter = 1
        candidate = f"{clean_title} ({counter})"
        while candidate.lower() in seen:
            counter += 1
            candidate = f"{clean_title} ({counter})"
        seen.add(candidate.lower())
        out.append(f"{hashes} {candidate}")

    trailing_nl = "\n" if md.endswith("\n") else ""
    return "\n".join(out) + trailing_nl


def clean_hierarchy_section_name(name: str) -> str:
    """Normalizes hierarchy names to standard canonical versions to avoid redundant sections."""
    if not name: return ""
    name_stripped = name.strip()
    
    # 1. Normalize CI/CD patterns (CI-CD, CICD, CI/CD, and combinations with DevOps)
    ci_cd_pattern = re.compile(r'\b(ci[-/]cd|cicd)\b', re.IGNORECASE)
    if ci_cd_pattern.search(name_stripped):
        if re.search(r'\bdevops\b', name_stripped, re.IGNORECASE):
            return "CI/CD and DevOps"
        return "CI/CD"
        
    # 2. Case-insensitive exact mappings for common synonyms/variants
    name_lower = name_stripped.lower()
    mappings = {
        "k8s": "Kubernetes",
        "kubernetes": "Kubernetes",
        "aws": "AWS",
        "gcp": "GCP",
        "api": "API",
        "apis": "APIs",
        "cli": "CLI",
        "sre": "SRE",
        "iac": "IaC",
        "vm": "VMs",
        "vms": "VMs",
        "database": "Databases",
        "databases": "Databases",
        "microservice": "Microservices",
        "microservices": "Microservices",
        "container": "Containers",
        "containers": "Containers",
        "plugin": "Plugins",
        "plugins": "Plugins",
        "tutorial": "Tutorials",
        "tutorials": "Tutorials",
        "guide": "Guides",
        "guides": "Guides",
        "tool": "Tools",
        "tools": "Tools",
        "llm": "LLMs",
        "llms": "LLMs",
        "gpu": "GPUs",
        "gpus": "GPUs",
        "mcp": "MCP",
        "rag": "RAG",
        "ebpf": "eBPF",
        "mlops": "MLOps",
        "ai": "AI",
        "vllm": "vLLM"
    }
    if name_lower in mappings:
        return mappings[name_lower]
        
    # 3. Capitalize standard acronyms in arbitrary strings
    words = name_stripped.split()
    for i, w in enumerate(words):
        w_clean = re.sub(r'[^\w]', '', w).lower()
        acronyms_map = {
            "aws": "AWS", "gcp": "GCP", "api": "API", "sre": "SRE", "iac": "IaC",
            "cli": "CLI", "vm": "VM", "vms": "VMs", "k8s": "Kubernetes", "cicd": "CI/CD",
            "sql": "SQL", "nosql": "NoSQL", "xml": "XML", "yaml": "YAML", "json": "JSON",
            "devops": "DevOps", "llm": "LLM", "llms": "LLMs", "gpu": "GPU", "gpus": "GPUs",
            "mcp": "MCP", "rag": "RAG", "ebpf": "eBPF", "mlops": "MLOps", "ai": "AI", "vllm": "vLLM",
            "avm": "AVM", "alz": "ALZ", "hcl": "HCL", "aks": "AKS", "eks": "EKS", "gke": "GKE",
            "oidc": "OIDC", "opa": "OPA", "rhoai": "RHOAI", "adk": "ADK", "kaito": "KAITO"
        }
        if w_clean in acronyms_map:
            words[i] = w.lower().replace(w_clean, acronyms_map[w_clean])
        else:
            if not words[i].isupper():
                words[i] = words[i].capitalize()
                
    return " ".join(words)

V1_DIR = "docs"
V2_DIR = "v2-docs"

class V2VisionEngine:
    def __init__(self, render_only: bool = False):
        self.render_only = render_only
        # Load Config & Policy
        self.special_assets_rules = self._load_special_assets()
        self.link_rules = self._load_link_rules()
        self.max_depth = self.link_rules.get("hierarchy_rules", {}).get("max_depth", 10)
        
        # 100% Comprehensive 2026 Taxonomy
        self.dimensions = {
            "AI": ["ai-engineering", "forward-deployed-engineering", "ai-eng-core-stack", "ai-eng-app-frameworks", "ai-eng-infra-cloud", "ai-eng-prod-evals", "enterprise-ai-platforms", "ai-agents-mcp", "agentic-ai-stack", "ai-rag-okf", "ai", "chatgpt", "mlops"],
            "Architectural Foundations": ["introduction", "faq", "kubernetes", "linux", "git", "cloud-arch-diagrams", "matrix-table", "cheatsheets", "demos", "customer", "other-awesome-lists", "about"],
            "Platform & Site Reliability": ["sre", "devops", "monitoring", "prometheus", "grafana", "devops-tools", "developerportals", "scaffolding", "finops", "chaos-engineering", "performance-testing-with-jenkins-and-jmeter", "project-management-methodology", "project-management-tools", "qa", "test-automation-frameworks", "testops"],
            "Hardened Infrastructure": ["iac", "terraform", "pulumi", "crossplane", "ansible", "securityascode", "kubernetes-security", "aws-security", "devsecops", "kustomize", "liquibase"],
            "Cloud Providers (Hyperscalers)": ["aws", "azure", "GoogleCloudPlatform", "ibm_cloud", "oraclecloud", "digitalocean", "cloudflare", "managed-kubernetes-in-public-cloud", "public-cloud-solutions", "edge-computing", "cloud-asset-inventory", "aws-architecture", "aws-containers", "aws-data", "aws-databases", "aws-devops", "aws-security", "aws-networking", "aws-storage", "aws-monitoring", "aws-iac", "aws-messaging", "aws-pricing", "aws-serverless", "aws-backup", "aws-tools-scripts", "aws-training", "aws-newfeatures", "aws-miscellaneous"],
            "European Sovereign Cloud & Private DCs": [
                "eu-sovereign-cloud", "eu-cloud-spain", "eu-cloud-germany",
                "eu-cloud-france", "eu-cloud-italy", "eu-cloud-benelux",
                "eu-cloud-switzerland-dach", "eu-cloud-nordics", "eu-cloud-uk",
                "eu-cloud-iac-maturity", "eu-cloud-workloads-stack",
                "eu-cloud-resilience-sla",
            ],
            "Neoclouds & GPU AI Clouds": [
                "neoclouds", "neoclouds-europe", "neoclouds-north-america",
                "neoclouds-apac", "neoclouds-mena", "neoclouds-latam-africa",
                "neoclouds-architecture-stack", "neoclouds-iac-finops-sla",
            ],
            "Networking & Service Mesh": ["networking", "kubernetes-networking", "servicemesh", "istio", "caching", "web-servers", "cloudflare"],
            "The Container Stack": ["docker", "container-managers", "serverless", "helm", "kubernetes-tools", "kubernetes-tutorials", "kubernetes-autoscaling", "kubernetes-operators-controllers", "kubernetes-storage", "kubernetes-monitoring", "kubernetes-troubleshooting", "kubernetes-backup-migrations", "kubernetes-on-premise", "vmware-exit-virtualization", "nutanix", "kubernetes-bigdata", "kubernetes-client-libraries", "kubernetes-releases", "kubernetes-based-devel", "kubernetes-alternatives", "kubectl-commands", "rancher", "openshift", "ocp5", "ocp4", "ocp3", "noops"],
            "Data & Advanced Analytics": ["lakehouse-data-platforms", "databricks", "snowflake", "databases", "nosql", "message-queue", "crunchydata", "yaml", "bigdata"],
            "Engineering Pipeline": ["cicd", "gitops", "argo", "flux", "tekton", "jenkins", "jenkins-alternatives", "openshift-pipelines", "sonarqube", "registries", "keptn", "cicd-kubernetes-plugins"],
            "Developer Ecosystem": ["visual-studio", "javascript", "golang", "python", "java_frameworks", "java_app_servers", "java-and-java-performance-optimization", "dotnet", "angular", "web3", "api", "swagger-code-generator-for-rest-apis", "postman", "lowcode-nocode", "devel-sites", "linux-dev-env", "ChromeDevTools", "maven-gradle", "embedded-servlet-containers", "mkdocs"],
            "Career & Industry": ["recruitment", "hr", "finops", "freelancing", "remote-tech-jobs", "workfromhome", "interview-questions", "elearning", "appointment-scheduling", "newsfeeds"]
        }

        # Non-nav legacy/space-named slugs that redirect to canonical hubs and must
        # never render as standalone pages in v2-docs/ or /topic-map/.
        self.redirect_only_merges = {
            "jvm-parameters-matrix-table": "java-and-java-performance-optimization",
            "private-cloud-solutions": "kubernetes-on-premise",
            "stackstorm": "cicd",
            "chef": "ansible",
            "newsql": "databases",
            "scaleway": "digitalocean",
            "xamarin": "dotnet",
            "dom": "javascript",
            "react": "javascript",
            "oauth": "securityascode",
            "digital-money": "finops",
            "aws-spain": "aws",
            "Infrastructure as Code": "iac",
            "Security and Compliance": "securityascode",
        }

        # Stub page merge map: content from source pages renders on target pages
        self.merge_map = {
            "jvm-parameters-matrix-table": "java-and-java-performance-optimization",
            "private-cloud-solutions": "kubernetes-on-premise",
            "stackstorm": "cicd",
            "chef": "ansible",
            "newsql": "databases",
            "scaleway": "digitalocean",
            "xamarin": "dotnet",
            "dom": "javascript",
            "react": "javascript",
            "oauth": "securityascode",
            "digital-money": "finops",
            "aws-spain": "aws",
            "Infrastructure as Code": "iac",
            "Security and Compliance": "securityascode",
            # AWS de-fragmentation: the near-empty / junk-drawer AWS sub-pages
            # (<=7 links, plus "miscellaneous") merge into the main aws page so
            # it stops being a 3-link stub. The substantial AWS topics
            # (serverless, storage, networking, security, iac, backup,
            # newfeatures) stay as their own pages and are surfaced via the
            # provider hub block (self.subpage_hubs) on aws.md.
            "aws-miscellaneous": "aws",
            "aws-databases": "aws",
            "aws-devops": "aws",
            "aws-containers": "aws",
            "aws-monitoring": "aws",
            "aws-architecture": "aws",
            "aws-tools-scripts": "aws",
            "aws-messaging": "aws",
            "aws-data": "aws",
            "aws-training": "aws",
            "aws-pricing": "aws",
        }

        # Provider hub: pages that should render a "deep-dive topic pages" index
        # linking to the substantial sub-pages that remain after consolidation.
        # (slug, display label) — labels kept short and human-readable.
        self.subpage_hubs = {
            "enterprise-ai-platforms": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("forward-deployed-engineering", "Forward Deployed Engineering (FDE)"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("azure", "Microsoft Azure"),
                ("aws", "AWS"),
                ("GoogleCloudPlatform", "Google Cloud"),
                ("openshift", "Red Hat OpenShift"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud Alternatives"),
                ("neoclouds", "Neoclouds & GPU AI Clouds"),
            ],
            "aws": [
                ("aws-serverless", "Serverless"),
                ("aws-storage", "Storage"),
                ("aws-networking", "Networking"),
                ("aws-security", "Security"),
                ("aws-iac", "IaC"),
                ("aws-backup", "Backup"),
                ("aws-newfeatures", "New Features"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud Alternatives"),
                ("neoclouds", "Neoclouds & GPU AI Clouds"),
            ],
            # Kubernetes is well-classified (rich parent + substantial distinct
            # children), so nothing is merged here — the hub is purely an index
            # so the flagship landing surfaces its deep-dive topic pages.
            "kubernetes": [
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud Alternatives"),
                ("neoclouds", "Neoclouds & GPU AI Clouds"),
                ("kubernetes-tools", "Tools"),
                ("kubernetes-networking", "Networking"),
                ("kubernetes-security", "Security"),
                ("kubernetes-monitoring", "Monitoring"),
                ("kubernetes-storage", "Storage"),
                ("kubernetes-autoscaling", "Autoscaling"),
                ("kubernetes-operators-controllers", "Operators"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("mlops", "AI & GPU Workloads"),
                ("kubernetes-alternatives", "Alternatives"),
                ("kubernetes-bigdata", "Big Data"),
                ("kubernetes-tutorials", "Tutorials"),
                ("kubernetes-backup-migrations", "Backup & Migrations"),
                ("kubernetes-client-libraries", "Client Libraries"),
                ("kubernetes-based-devel", "Local Dev"),
                ("kubernetes-on-premise", "On-Premise"),
            ],
            "ai": [
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("elearning", "AI Courses & E-Learning"),
                ("chatgpt", "LLMs & Assistants"),
                ("kubernetes-operators-controllers", "K8s Operators"),
            ],
            "mlops": [
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("lakehouse-data-platforms", "Cloud Data Platforms & Open Lakehouse"),
                ("databricks", "Databricks & Lakehouse Platform"),
                ("snowflake", "Snowflake AI Data Cloud"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("ai", "Core AI & LLMs"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("elearning", "AI Courses & E-Learning"),
                ("neoclouds", "Neoclouds & GPU AI Clouds"),
                ("neoclouds-architecture-stack", "GPU Fabrics, Slurm vs K8s & Storage"),
                ("kubernetes-autoscaling", "K8s Autoscaling"),
                ("kubernetes-operators-controllers", "K8s Operators"),
            ],
            "ai-agents-mcp": [
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("lakehouse-data-platforms", "Cloud Data Platforms & Open Lakehouse"),
                ("databricks", "Databricks & Lakehouse Platform"),
                ("snowflake", "Snowflake AI Data Cloud"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("ai", "Core AI & LLMs"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("elearning", "AI Courses & E-Learning"),
                ("chatgpt", "LLMs & Assistants"),
            ],
            "agentic-ai-stack": [
                ("lakehouse-data-platforms", "Cloud Data & Open Lakehouse"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("ai-eng-app-frameworks", "AI Engineering: App Frameworks"),
                ("forward-deployed-engineering", "Forward Deployed Engineering (FDE)"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("kubernetes-troubleshooting", "Kubernetes Troubleshooting"),
            ],
            "ai-rag-okf": [
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai", "Core AI & LLMs"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("elearning", "AI Courses & E-Learning"),
                ("databases", "Databases"),
                ("lakehouse-data-platforms", "Cloud Data Platforms & Open Lakehouse"),
            ],
            "lakehouse-data-platforms": [
                ("databricks", "Databricks & Lakehouse Platform"),
                ("snowflake", "Snowflake AI Data Cloud"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("kubernetes-bigdata", "Kubernetes Big Data"),
                ("databases", "Databases & CDC"),
                ("message-queue", "Message Queue & Kafka"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai-rag-okf", "AI RAG & OKF"),
                ("mlops", "MLOps & MLflow"),
                ("terraform", "Terraform / OpenTofu"),
                ("finops", "Cloud FinOps"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud"),
            ],
            "databricks": [
                ("lakehouse-data-platforms", "Cloud Data Platforms & Open Lakehouse"),
                ("snowflake", "Snowflake AI Data Cloud"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("azure", "Microsoft Azure"),
                ("aws", "AWS"),
                ("terraform", "Terraform / OpenTofu"),
                ("mlops", "MLOps & MLflow"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("finops", "Cloud FinOps"),
            ],
            "snowflake": [
                ("lakehouse-data-platforms", "Cloud Data Platforms & Open Lakehouse"),
                ("databricks", "Databricks & Lakehouse Platform"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("databases", "Databases & Liquibase/CDC"),
                ("terraform", "Terraform / OpenTofu"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("finops", "Cloud FinOps"),
                ("kubernetes-bigdata", "Kubernetes Big Data"),
            ],
            "openshift": [
                ("ocp5", "OCP 5 (Latest)"),
                ("ocp4", "OCP 4"),
                ("ocp3", "OCP 3 (Legacy)"),
                ("openshift-pipelines", "OpenShift Pipelines"),
                ("vmware-exit-virtualization", "VMware Exit & Virtualization"),
                ("enterprise-ai-platforms", "OpenShift AI (RHOAI)"),
            ],
            "ocp5": [
                ("openshift", "OpenShift Overview"),
                ("ocp4", "OCP 4"),
                ("openshift-pipelines", "OpenShift Pipelines"),
                ("vmware-exit-virtualization", "VMware Exit & Virtualization"),
                ("enterprise-ai-platforms", "OpenShift AI (RHOAI)"),
                ("ai-agents-mcp", "AI Agents & MCP"),
            ],
            "vmware-exit-virtualization": [
                ("nutanix", "Nutanix Cloud, AHV & NKP"),
                ("kubernetes-on-premise", "Kubernetes On Premise"),
                ("ocp5", "OCP 5 (Latest)"),
                ("openshift", "OpenShift Overview"),
                ("kubernetes-storage", "Kubernetes Storage"),
                ("kubernetes-backup-migrations", "Backup & Migrations"),
                ("eu-cloud-workloads-stack", "EU Sovereign Hypervisors"),
            ],
            "nutanix": [
                ("vmware-exit-virtualization", "VMware Exit & Virtualization"),
                ("kubernetes-on-premise", "Kubernetes On Premise"),
                ("ocp5", "OCP 5 (Latest)"),
                ("rancher", "Rancher"),
                ("terraform", "Terraform / OpenTofu"),
                ("eu-cloud-workloads-stack", "EU Sovereign Hypervisors"),
            ],
            "eu-sovereign-cloud": [
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-italy", "Italy Sovereign Cloud & Private DCs"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-switzerland-dach", "Switzerland & Austria (Alpine Sovereign)"),
                ("eu-cloud-nordics", "Nordics Green Cloud & AI Factories"),
                ("eu-cloud-uk", "United Kingdom Sovereign Cloud & DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity vs Hyperscalers"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & Sovereign AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs, DRP & Replication"),
                ("neoclouds", "Neoclouds & GPU AI Clouds"),
                ("neoclouds-europe", "European Neoclouds & AI Factories"),
                ("public-cloud-solutions", "Public Cloud Comparisons"),
            ],
            "eu-cloud-spain": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-italy", "Italy Sovereign Cloud & Private DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
                ("aws-spain", "AWS Spain"),
            ],
            "eu-cloud-germany": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-switzerland-dach", "Switzerland & Austria (Alpine Sovereign)"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-france": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-italy", "Italy Sovereign Cloud & Private DCs"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-italy": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-switzerland-dach", "Switzerland & Austria (Alpine Sovereign)"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-benelux": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-nordics", "Nordics Green Cloud & AI Factories"),
                ("eu-cloud-uk", "United Kingdom Sovereign Cloud & DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-switzerland-dach": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-italy", "Italy Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-nordics": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-uk", "United Kingdom Sovereign Cloud & DCs"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-uk": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-nordics", "Nordics Green Cloud & AI Factories"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
            ],
            "eu-cloud-iac-maturity": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("terraform", "Terraform & OpenTofu"),
                ("crossplane", "Crossplane"),
            ],
            "eu-cloud-workloads-stack": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-nordics", "Nordics Green Cloud & AI Factories"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-resilience-sla", "RPO, RTO, SLAs & DRP"),
                ("kubernetes-on-premise", "Kubernetes On-Premise"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("neoclouds-europe", "European Neoclouds & AI Factories"),
            ],
            "eu-cloud-resilience-sla": [
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-switzerland-dach", "Switzerland & Austria (Alpine Sovereign)"),
                ("eu-cloud-iac-maturity", "IaC Automation & Maturity"),
                ("eu-cloud-workloads-stack", "Hypervisors, IaaS, K8s & AI"),
                ("kubernetes-backup-migrations", "Kubernetes Backup & Migrations"),
            ],
            "neoclouds": [
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("neoclouds-north-america", "North America Neoclouds (US & Canada)"),
                ("neoclouds-apac", "Asia-Pacific Neoclouds & AI Clouds"),
                ("neoclouds-mena", "Middle East & GCC Sovereign AI Factories"),
                ("neoclouds-latam-africa", "Latin America & Africa AI Cloud Hubs"),
                ("neoclouds-architecture-stack", "GPU Fabrics, InfiniBand, Slurm vs K8s & Storage"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
            ],
            "neoclouds-europe": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("eu-sovereign-cloud", "EU Sovereign Cloud Overview & TCO"),
                ("eu-cloud-benelux", "Netherlands & Benelux Cloud & DCs"),
                ("eu-cloud-france", "France Sovereign Cloud & Private DCs"),
                ("eu-cloud-germany", "Germany Sovereign Cloud & Private DCs"),
                ("eu-cloud-spain", "Spain Sovereign Cloud & Private DCs"),
                ("eu-cloud-italy", "Italy Sovereign Cloud & Private DCs"),
                ("eu-cloud-nordics", "Nordics Green Cloud & AI Factories"),
                ("eu-cloud-switzerland-dach", "Switzerland & Austria (Alpine Sovereign)"),
                ("eu-cloud-uk", "United Kingdom Sovereign Cloud & DCs"),
                ("neoclouds-architecture-stack", "GPU Fabrics, Slurm vs K8s & Storage"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
            ],
            "neoclouds-north-america": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("neoclouds-architecture-stack", "GPU Fabrics, InfiniBand, Slurm vs K8s & Storage"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
                ("aws", "AWS Cloud"),
                ("GoogleCloudPlatform", "Google Cloud Platform"),
            ],
            "neoclouds-apac": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-mena", "Middle East & GCC Sovereign AI Factories"),
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("neoclouds-architecture-stack", "GPU Fabrics, InfiniBand, Slurm vs K8s & Storage"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
            ],
            "neoclouds-mena": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("neoclouds-apac", "Asia-Pacific Neoclouds & AI Clouds"),
                ("neoclouds-latam-africa", "Latin America & Africa AI Cloud Hubs"),
                ("neoclouds-architecture-stack", "GPU Fabrics, InfiniBand, Slurm vs K8s & Storage"),
            ],
            "neoclouds-latam-africa": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("eu-cloud-spain", "Spain Sovereign Cloud (EllaLink Bridge)"),
                ("neoclouds-mena", "Middle East & GCC Sovereign AI Factories"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
            ],
            "neoclouds-architecture-stack": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-iac-finops-sla", "Neocloud IaC Maturity, GPU FinOps & SLAs"),
                ("neoclouds-europe", "European Neoclouds & Country AI Factories"),
                ("neoclouds-north-america", "North America Neoclouds (US & Canada)"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("elearning", "AI Courses & E-Learning"),
            ],
            "neoclouds-iac-finops-sla": [
                ("neoclouds", "Neoclouds Overview & Sovereign Overlap"),
                ("neoclouds-architecture-stack", "GPU Fabrics, InfiniBand, Slurm vs K8s & Storage"),
                ("eu-cloud-iac-maturity", "EU Sovereign IaC Maturity Scorecard"),
                ("eu-cloud-resilience-sla", "EU Sovereign RPO, RTO & SLAs"),
                ("terraform", "Terraform & OpenTofu"),
                ("finops", "Cloud FinOps"),
            ],
            "ai-engineering": [
                ("forward-deployed-engineering", "Forward Deployed Engineering (FDE)"),
                ("ai-eng-core-stack", "1. Core AI & Models"),
                ("ai-eng-app-frameworks", "2. App Frameworks"),
                ("ai-eng-infra-cloud", "3. Cloud, Docker & K8s"),
                ("ai-eng-prod-evals", "4. Evals & Observability"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("elearning", "AI Courses Hub"),
            ],
            "ai-eng-core-stack": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("ai-eng-app-frameworks", "2. App Frameworks"),
                ("ai-eng-infra-cloud", "3. Cloud, Docker & K8s"),
                ("ai-eng-prod-evals", "4. Evals & Observability"),
                ("elearning", "AI Courses Hub"),
            ],
            "ai-eng-app-frameworks": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("ai-eng-core-stack", "1. Core AI & Models"),
                ("ai-eng-infra-cloud", "3. Cloud, Docker & K8s"),
                ("ai-eng-prod-evals", "4. Evals & Observability"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
            ],
            "ai-eng-infra-cloud": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("ai-eng-core-stack", "1. Core AI & Models"),
                ("ai-eng-app-frameworks", "2. App Frameworks"),
                ("ai-eng-prod-evals", "4. Evals & Observability"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("mlops", "MLOps & GPU Scheduling"),
            ],
            "ai-eng-prod-evals": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("ai-eng-core-stack", "1. Core AI & Models"),
                ("ai-eng-app-frameworks", "2. App Frameworks"),
                ("ai-eng-infra-cloud", "3. Cloud, Docker & K8s"),
            ],
            "elearning": [
                ("ai", "Core AI & LLMs"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("mlops", "MLOps & GPU Scheduling"),
                ("neoclouds-architecture-stack", "GPU Fabrics, Slurm vs K8s & Storage"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
            ],
            "forward-deployed-engineering": [
                ("ai-engineering", "AI Engineering Roadmap"),
                ("ai-agents-mcp", "AI Agents & MCP"),
                ("agentic-ai-stack", "Open-Source Agentic AI Stack"),
                ("ai-rag-okf", "RAG, OKF & Knowledge"),
                ("enterprise-ai-platforms", "Enterprise AI Platforms"),
                ("azure", "Microsoft Azure"),
                ("project-management-methodology", "Post-Scrum & Converging Roles"),
            ],
        }
        
        self.library_criteria = (
            "You are a Senior Technical Architect in 2026. Your mission is to organize a high-density technical reference portal "
            "structured like a professional technical book (O'Reilly style).\n"
            "PHASE 1: TECHNICAL PRESERVATION & CURATION\n"
            "- KEEP >90% of technical resources (except for 'introduction.md' where only high-impact links are kept).\n"
            "PHASE 2: SOPHISTICATED HIERARCHICAL CLASSIFICATION\n"
            "- Identify TECHNICAL_HIERARCHY: A list of strings (max 10) representing Area > Topic > Subtopics.\n"
            "- For 'introduction.md', identify links related to MICROSERVICES for extraction.\n"
            "PHASE 3: KNOWLEDGE ASSIMILATION FLOW\n"
            "- Order hierarchy to facilitate a structured learning journey.\n"
            "PHASE 4: HIGH-DENSITY TECHNICAL SUMMARIES (Double-Evidence Synthesis)\n"
            "- Generate professional, neutral, and advanced technical summaries. Style: O'Reilly technical.\n"
            "- PROTOCOL: Contrast 'Curator Insight' (from source) with 'Live Grounding' (from search).\n"
            "- If discrepancies are found (e.g. project is archived but source says it's new), PRIORITIZE live engineering truth.\n"
            "- Summaries MUST be high-density: Include (1) Architectural Role, (2) Key Production Trade-offs or Alternatives, and (3) Kubernetes/Cloud-Native Compatibility (CRDs, Operators, Gateway API, MCP, CNCF status).\n"
            "- Format: Use paragraphs and bullet points for complex tools. Aim for 2-5 sentences of depth.\n"
            "PHASE 5: ADVANCED MATURITY TAGGING\n"
            "- Assign tags. You MUST include:\n"
            "  1. 1 to 2 maturity tags from: [DE FACTO STANDARD], [ENTERPRISE-STABLE], [EMERGING], [GUIDE], [CASE STUDY], [COMMUNITY-TOOL], [LEGACY].\n"
            "  2. Fine-grained technical/architectural tags from the content (e.g., [EBPF], [WASM], [GITOPS], [IAC], [SERVICE-MESH], [SERVERLESS], [MLOPS], [CLOUD-AI], [GPU], [LLM], [MCP], [AI], [DB]). Keep them uppercase and wrapped in brackets.\n"
        )
        self.inventory = self._load_inventory()
        self.maturity_audit = []

    def _load_special_assets(self) -> Dict:
        path = "data/special_assets.yaml"
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return yaml.load(f, Loader=Loader) or {}
            except Exception as e:
                log_event(f"[WARN] load special_assets.yaml: {str(e)[:100]}")
                return {}
        return {}

    def _load_link_rules(self) -> Dict:
        path = "data/link_rules.yaml"
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return yaml.load(f, Loader=Loader) or {}
            except Exception as e:
                log_event(f"[WARN] load link_rules.yaml: {str(e)[:100]}")
                return {}
        return {}

    def _load_inventory(self) -> Dict:
        from src.inventory_manager import load_inventory
        return load_inventory()

    def _save_inventory(self):
        from src.inventory_manager import save_inventory
        save_inventory(self.inventory)

    async def analyze_and_cluster(self):
        log_event("STARTING V2 HIGH-DENSITY O'REILLY LIBRARY GENERATION", section_break=True)
        
        # Mandate 30: MD039 - Global Data Sanitization (Purge all whitespace/hidden chars from titles)
        for url in list(self.inventory.keys()):
            if isinstance(self.inventory[url], dict) and self.inventory[url].get("title") is not None:
                t = self.inventory[url]["title"]
                if isinstance(t, str):
                    # Purge all known whitespace characters (standard, non-breaking, thin, etc.)
                    t = re.sub(r'^[\s\u00a0\u200b\u1680\u180e\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+', '', t)
                    t = re.sub(r'[\s\u00a0\u200b\u1680\u180e\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$', '', t)
                    self.inventory[url]["title"] = t
        
        # 0. Mandate Sync
        try:
            from src.mandate_ingestor import MandateIngestor
            MandateIngestor().save_system_instructions()
        except Exception as e:
            log_event(f"[WARN] mandate sync: {str(e)[:100]}")

        all_v1_links, mosaic_html, videos_html = await self._gather_all_v1_content()
        
        log_event(f"[*] Discovery: Found {len(all_v1_links)} resources to process.")

        log_event("[*] Phase 1: Health Check...")
        if self.render_only:
            # Mandate 19/22: In render-only mode (Fast-Track), we are conservative to avoid pruning valid sections.
            # We keep links that are explicitly 'online', 'review_required' OR have no status yet,
            # while excluding links known to be dead or matching invalid/hijacked redirect patterns.
            health_inventory = []
            for l in all_v1_links:
                is_bad_url, _ = is_invalid_or_generic_redirect("", l["url"])
                if is_bad_url:
                    continue
                entry = self.inventory.get(normalize_url(l["url"]), {})
                status = entry.get("status", "online") # Assume online if unknown for rendering
                if status in ["online", "review_required"]:
                    health_inventory.append(l)
        else:
            health_inventory = await self._verify_link_health(all_v1_links)
        
        log_event("[*] Phase 2: Evaluation & Deep Indexing (Semantic Dedup)...")
        library_inventory = await self._evaluate_and_score_resources(health_inventory)

        log_event("[*] Phase 3: Recursive Hierarchy Construction...")
        v2_data = await self._rebuild_structure(library_inventory)
        
        log_event("[*] Phase 4: Generating Premium Portal Hubs...")
        os.makedirs(V2_DIR, exist_ok=True)
        
        # --- SURGICAL GARBAGE COLLECTION ---
        # Track every file we generate
        generated_files = {"index.md", "audit-log.md", "videos.md", "tags.md", "tech-digest.md", "industry-digest.md", "topic-map.md", "methodology.md", "blueprints.md"}
        for f_name in v2_data.keys():
            generated_files.add(f_name)


        await self._write_premium_files(v2_data, mosaic_html, videos_html)
        self._generate_digest_pages()
        await self._generate_global_tag_index(v2_data)
        self._generate_llms_txt(v2_data)

        # Phase 5: Structural changes — ONLY in full (non-render-only) mode
        # In render-only mode we never delete pages or rewrite the nav, because
        # the inventory pass is conservative and some pages may not be regenerated
        # in a given run even though they should still exist (e.g. low-hit pages).
        # Deleting them would break MkDocs nav references and corrupt the site.
        if self.render_only:
            log_event("[*] Phase 5: Skipped (render-only mode — nav and pages preserved)")
        else:
            log_event("[*] Phase 5: Syncing navigation and pruning orphaned pages...")
            nav_ok = await self._sync_enterprise_navigation(v2_data)
            if nav_ok:
                # Only prune if nav was successfully updated, and never delete
                # pages that are defined in self.dimensions (expected to exist).
                dimension_pages = {f"{slug}.md" for pages in self.dimensions.values() for slug in pages}
                for f in os.listdir(V2_DIR):
                    if f.endswith(".md") and f not in generated_files and f not in dimension_pages:
                        log_event(f"  [DEL] Pruning truly orphaned V2 page: {f}")
                        os.remove(os.path.join(V2_DIR, f))
            else:
                log_event("[WARN] Phase 5: Nav sync failed — skipping page deletion to avoid corruption")

        self._save_inventory()
        
        # --- FINAL SAFETY AUDIT ---
        try:
            from src.safety_guard import SafetyGuard
            guard = SafetyGuard()
            report = guard.generate_audit_report()
            with open("v2_safety_report.md", "w") as f: f.write(report)
        except Exception as e:
            log_event(f"  [!] V2 Safety Audit Error: {e}")
        
        log_event("V2 ELITE PORTAL GENERATED SUCCESSFULLY.")

    async def _gather_all_v1_content(self):
        all_links, mosaic_html, videos_html = [], "", ""
        if os.path.exists("docs/index.md"):
            with open("docs/index.md", "r") as f:
                idx_content = f.read()
                videos_match = re.search(r'\?\?\? note "Top Videos & Clips.*?\n\s+(<center.*?</center>)', idx_content, re.DOTALL)
                if videos_match:
                    videos_html = videos_match.group(1)
        
        # Dynamically generate V2 categorized mosaic from youtube_channels_mosaic.yaml
        try:
            from src.reorganize_mosaic import build_v2_mosaic_markdown
            v2_mosaic_full = build_v2_mosaic_markdown("data/youtube_channels_mosaic.yaml")
            mosaic_html = v2_mosaic_full.replace('<center markdown="1">', '').replace('</center>', '').strip()
        except Exception as e:
            log_event(f"  [!] Error generating V2 mosaic dynamically: {e}")
            mosaic_html = ""

        for root, dirs, files in os.walk(V1_DIR):
            dirs.sort()
            for file in sorted(files):
                if not file.endswith(".md") or file == "index.md": continue
                path = os.path.join(root, file)
                with open(path, "r") as f: content = f.read()
                headings = []
                for hm in re.finditer(r'^(#{2,4})\s+(.+)$', content, re.MULTILINE):
                    h_text = clean_toc_text(hm.group(2).strip())
                    if h_text and h_text.lower() not in ("table of contents", "contents"):
                        headings.append((hm.start(), h_text))
                matches = re.finditer(r'^\s*-\s*(?:\*\*\(\d{4}\)\*\*\s+)?\[([^\]]+)\]\(([^\)]+)\)([^\n]*(?:\n\s{2,}(?!\s*[-*]\s).*)*)', content, re.MULTILINE)
                for m in matches:
                    title, url, full_desc = m.groups()
                    if url.strip().startswith("#"):
                        continue
                    if not url.startswith(("http", "mailto", "#")):
                        url = f"https://nubenetes.com/{url.replace('.md', '/')}"
                    # Mandate 30: MD039 - Strip all whitespace (including non-breaking space) from link text
                    orig_file = file
                    slug = file.replace(".md", "")
                    if slug in self.merge_map:
                        orig_file = self.merge_map[slug] + ".md"
                    v1_sec = "General Reference"
                    m_pos = m.start()
                    for h_pos, h_name in headings:
                        if h_pos < m_pos:
                            v1_sec = h_name
                        else:
                            break
                    all_links.append({
                        "title": nuclear_strip(title),
                        "url": sanitize_trailing_slashes(url.strip()),
                        "description": full_desc.strip(),
                        "original_file": orig_file,
                        "v1_section": v1_sec,
                    })
        return all_links, mosaic_html, videos_html

    async def _verify_link_health(self, links: List[Dict]):
        force_full = os.getenv("FORCE_FULL_CHECK", "false").lower() == "true"
        fast_online = []
        needs_check = []
        
        for l in links:
            nu = normalize_url(l["url"])
            entry = self.inventory.get(nu, {})
            # Mandate 32: skip links under review or dead
            if entry.get("status") in ("review_required", "dead"):
                continue
            is_bad_url, _ = is_invalid_or_generic_redirect("", l["url"])
            if is_bad_url:
                continue
            
            if not force_full and entry.get("status") == "online":
                last_checked = entry.get("last_checked", 0)
                if isinstance(last_checked, (int, float)) and (datetime.now().timestamp() - last_checked) > 30 * 86400:
                    needs_check.append(l)
                else:
                    fast_online.append(l)
            else:
                needs_check.append(l)
                
        if not needs_check: return fast_online

        log_event(f"    [>] Fast-Track Health: {len(fast_online)} | Network-Check: {len(needs_check)}")
        
        online_links = list(fast_online)
        total_needs = len(needs_check)
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True, verify=False) as client:
            # Mandate 16/22: Resilient asynchronous health checks with increased concurrency
            CHUNK_SIZE = 100 
            for i in range(0, total_needs, CHUNK_SIZE):
                batch = needs_check[i:i+CHUNK_SIZE]
                tasks = [self._check_single_link_resilient(client, l) for l in batch]
                results = await asyncio.gather(*tasks)
                online_links.extend([r for r in results if r is not None])
                if i % 100 == 0:
                    log_event(f"    [>] Progress: [{i}/{total_needs}] links validated over network...")
                await asyncio.sleep(0.05) # Minimal delay
        return online_links

    async def _check_single_link_resilient(self, client, link: Dict):
        url = link["url"]
        norm_url = normalize_url(url)
        entry = self.inventory.get(norm_url, {})
        
        # Mandate 31: Skip links under review or dead for V2 Elite
        if entry.get("status") in ("review_required", "dead"):
            log_event(f"  [-] SKIPPING V2: {url} is {entry.get('status')}.")
            return None
            
        if entry.get("status") == "online" and os.getenv("FORCE_FULL_CHECK", "false").lower() != "true":
            return link
        try:
            resp = await client.get(url, timeout=10.0)
            if resp.status_code < 400:
                final_url = sanitize_trailing_slashes(str(resp.url))
                is_bad, bad_reason = is_invalid_or_generic_redirect(url, final_url, resp.text or "")
                if is_bad:
                    log_event(f"  [-] REJECTING V2 redirect/url {url} -> {final_url} ({bad_reason})")
                    self.inventory.setdefault(norm_url, {})["status"] = "dead"
                    return None
                
                # Update URL if it was redirected/normalized to a valid specific target
                if final_url != url:
                    link["url"] = final_url
                
                self.inventory.setdefault(normalize_url(final_url), {})["status"] = "online"
                # Mandate 22: Update last_checked for the inventory entry
                self.inventory[normalize_url(final_url)]["last_checked"] = datetime.now().timestamp()
                return link
        except Exception as e:
            log_event(f"[WARN] resilient link check for {url}: {str(e)[:100]}")
        return None

    async def _evaluate_and_score_resources(self, links: List[Dict]):
        to_evaluate = []
        project_registry = {} 
        force_eval = os.getenv("FORCE_EVAL", "false").lower() == "true"
        force_full_check = os.getenv("FORCE_FULL_CHECK", "false").lower() == "true"
        # Bypassing GitHub UI limitation: If force_eval or force_full_check is ON, we must enrich metadata
        enrich_metadata = os.getenv("ENRICH_METADATA", "false").lower() == "true" or force_eval or force_full_check
        special_files = [sa["file"] for sa in self.special_assets_rules.get("special_assets", [])]
        
        # Mandate 47: Zero-Redundancy & Smart Grounding
        from src.mandate_ingestor import get_scoring_mandates
        dynamic_mandates = get_scoring_mandates()

        # Mandate 15: Proactive Enrichment for V2 (GitHub metadata is critical for tags)
        # Optimized: Parallel fetching with Semaphore to avoid sequential bottleneck
        processed_gh_metadata = set()
        gh_fetch_count = 0
        gh_tasks = []
        gh_sem = asyncio.Semaphore(30) # Increased for final sprint strategy

        async def _fetch_gh_with_sem(url: str):
            async with gh_sem:
                return url, await get_github_activity(url)

        for l in links:
            norm_url = normalize_url(l["url"])
            if "github.com" not in norm_url or self.render_only: continue

            cached = self.inventory.get(norm_url, {})
            # Mandate 43: Always ensure GH metadata for GitHub links in V2 to power [DE FACTO STANDARD] logic
            if (enrich_metadata or cached.get("gh_stars") is None) and norm_url not in processed_gh_metadata:
                processed_gh_metadata.add(norm_url)
                gh_tasks.append(_fetch_gh_with_sem(norm_url))

        if gh_tasks:
            log_event(f"  [METADATA] V2 Pulse: Batch fetching {len(gh_tasks)} GitHub profiles in parallel...", section_break=True)
            gh_results = await asyncio.gather(*gh_tasks)
            for norm_url, gh_data in gh_results:
                if gh_data:
                    if norm_url not in self.inventory: self.inventory[norm_url] = {}
                    self.inventory[norm_url].update(gh_data)
                    gh_fetch_count += 1

            # Periodic Save: Save once after the massive batch
            from src.inventory_manager import save_inventory
            save_inventory(self.inventory)
            log_event(f"    [💾] Inventory Persisted: {gh_fetch_count} metadata entries updated.")

        file_to_dim = {f + ".md": dim for dim, files in self.dimensions.items() for f in files}

        def _register_project(pid: str, entry_item: Dict) -> None:
            """Keep the highest-rated entry per canonical project ID while preserving special status."""
            if pid not in project_registry or (entry_item.get("stars") or 0) > (project_registry[pid].get("stars") or 0):
                if pid in project_registry and project_registry[pid].get("is_special"):
                    entry_item["is_special"] = True
                project_registry[pid] = entry_item

        boilerplate_refresh_budget = int(os.getenv("BOILERPLATE_REFRESH_LIMIT", "150"))
        boilerplate_queued = 0

        for l in links:
            item = l.copy()
            v1_title = nuclear_strip(str(l.get("title") or ""))
            norm_url = normalize_url(l["url"])
            orig_file = l.get("original_file", "unknown.md")
            is_special = orig_file in special_files
            item["is_special"] = is_special
            project_id = norm_url
            if "github.com" in norm_url:
                match = re.search(r'github\.com/([^/]+/[^/]+)', norm_url)
                if match: project_id = match.group(1).lower()

            # Reuse enriched metadata from inventory
            if "github.com" in norm_url:
                item.update(self.inventory.get(norm_url, {}))

            if not force_eval and norm_url in self.inventory:
                cached = self.inventory[norm_url]
                v1_loc = f"docs/{orig_file}"
                v1_locs = cached.get("v1_locations")
                if not isinstance(v1_locs, list):
                    v1_locs = []
                if v1_loc not in v1_locs:
                    v1_locs.append(v1_loc)
                    cached["v1_locations"] = v1_locs
                item.update(cached)
                cached_title = nuclear_strip(str(cached.get("title") or ""))
                if not cached_title and v1_title:
                    item["title"] = v1_title
                    cached["title"] = v1_title
                elif cached_title:
                    item["title"] = cached_title
                if is_special: item["is_special"] = True
                # Mandate 30: Hierarchy and AI Summaries are mandatory for ELITE AI curation.
                # Optimized Skip Logic: Only skip if we already have BOTH hierarchy and a summary.
                last_eval = cached.get("last_ai_eval", "")
                eval_stale = False
                if last_eval and isinstance(last_eval, str) and len(last_eval) >= 10:
                    try:
                        eval_dt = datetime.fromisoformat(last_eval.replace("Z", "+00:00"))
                        if eval_dt.tzinfo is None:
                            eval_dt = eval_dt.replace(tzinfo=MADRID_TZ)
                        eval_age = (datetime.now(MADRID_TZ) - eval_dt).days
                        eval_stale = eval_age > 180
                    except Exception as e:
                        log_event(f"[WARN] parse last_ai_eval for {norm_url}: {str(e)[:100]}")
                needs_boilerplate_upgrade = (
                    not self.render_only
                    and is_boilerplate_summary(cached.get("ai_summary"))
                    and boilerplate_queued < boilerplate_refresh_budget
                    and (cached.get("stars") or 0) >= 3
                )
                if needs_boilerplate_upgrade:
                    boilerplate_queued += 1
                elif ((cached.get("hierarchy") and cached.get("ai_summary") and not eval_stale) or self.render_only) and not force_eval:
                    _register_project(project_id, item)
                    continue
            elif self.render_only and not force_eval:
                # Auto-ingest newly merged V1 links so render-only V2 publishes never drop contributor PRs
                raw_desc = str(l.get("description") or "")
                clean_desc = re.sub(r'^[\s\-–—:🌟]+', '', raw_desc).strip()
                star_count = max(3, min(5, raw_desc.count("🌟") + 2)) if "🌟" in raw_desc else 3
                dim = file_to_dim.get(orig_file, "Architectural Foundations")
                page_title = get_readable_category(orig_file)
                fallback_entry = {
                    "title": v1_title or item.get("title", "Resource"),
                    "description": raw_desc,
                    "ai_summary": clean_desc if len(clean_desc) >= 20 else f"{v1_title}: Curated technical resource in {page_title}.",
                    "year": "2026",
                    "stars": star_count,
                    "status": "online",
                    "language": "English",
                    "resource_type": "Tool" if "github.com" in norm_url else "Reference",
                    "complexity": "Intermediate",
                    "hierarchy": [dim, page_title, l.get("v1_section") or "General Reference"],
                    "v1_locations": [f"docs/{orig_file}"],
                    "v2_locations": [orig_file],
                    "addition_method": "manual",
                    "discovered_at": datetime.now(MADRID_TZ).isoformat(),
                }
                self.inventory[norm_url] = fallback_entry
                item.update(fallback_entry)
                _register_project(project_id, item)
                continue
            if not nuclear_strip(str(item.get("title") or "")) and v1_title:
                item["title"] = v1_title
            to_evaluate.append(item)

        if to_evaluate and (not self.render_only or force_eval):
            # Mandate 47: Zero-Redundancy & Smart Grounding
            # Fast-Track (Metadata/Desc present) vs Grounded-Track (Needs deep search)
            fast_track = []
            grounded_track = []
            
            for l in to_evaluate:
                nu = normalize_url(l["url"])
                is_github = "github.com" in nu
                
                # Fast-Track Eligibility:
                # 1. Has AI summary (previous run)
                # 2. Is GitHub and has stars (metadata present)
                # 3. Has decent manual description (> 40 chars)
                # 4. Is already in inventory (we have title/category context)
                ai_summary_text = str(l.get("ai_summary") or "")
                desc_text = str(l.get("description") or "")
                has_ai_summary = len(ai_summary_text) > 50
                has_stars = l.get("gh_stars") is not None
                has_desc = len(desc_text) > 40
                is_known = nu in self.inventory

                if has_ai_summary or has_stars or has_desc or is_known:
                    fast_track.append(l)
                else:
                    # Grounded-Track is ONLY for "Unknown" resources with zero context
                    grounded_track.append(l)

            log_event(f"[*] Agent Phase 1: Analyst Evaluation ({len(to_evaluate)} resources)...")
            log_event(f"    [>] Fast-Track: {len(fast_track)} | Grounded-Track: {len(grounded_track)}")

            analyst_results = []

            # 1.1 Fast-Track: Large Batches, NO GROUNDING (Fast)
            # Optimized: Parallel batch processing to leverage high-tier API quotas
            BATCH_SIZE_FAST = 50 
            total_fast = len(fast_track)
            fast_tasks = []

            async def _process_fast_batch(batch_links, batch_idx, total_b):
                if SESSION_TRACKER.is_budget_exceeded():
                    return batch_links
                log_event(f"    [>] Fast-Track: Queuing Batch {batch_idx}/{total_b}...")
                prompt = (
                    f"You are the Nubenetes Technical Analyst (2026).\n"
                    f"{dynamic_mandates}\n"
                    f"{self.library_criteria}\n"
                    "PHASE 5: TECHNICAL SYNTHESIS (FAST-TRACK)\n"
                    "- Use provided metadata, AI summaries, and descriptions to classify maturity.\n"
                    "Respond ONLY JSON: {{\"results\": [{{ \"idx\": int, \"year\": \"YYYY\", \"stars\": 0-5, \"hierarchy\": [\"Area\", \"Topic\", ...], \"tags\": [\"...\"], \"summary\": \"Synthesis...\", \"language\": \"...\", \"type\": \"...\", \"complexity\": \"...\", \"is_microservice\": bool }}, ...]}}\n\n"
                    "LINKS:\n" + "\n".join([f"{idx}. {l.get('title') or 'Resource'} ({l['url']}) | Stars: {l.get('gh_stars', l.get('stars'))} | Existing Summary: {l.get('ai_summary') or l.get('description') or ''}" for idx, l in enumerate(batch_links)])
                )
                try:
                    data = await call_gemini_with_retry(prompt, prefer_flash=True, use_grounding=False, role="Analyst-Fast")
                    batch_results = []
                    for res in (data or {}).get("results") or []:
                        idx = int(res["idx"])
                        if idx < len(batch_links):
                            item = batch_links[idx].copy()
                            eval_data = {
                                "year": str(res.get("year") or "N/A"), "stars": min(max(int(res.get("stars") or 0), 0), 5),
                                "ai_summary": res.get("summary") or item.get("ai_summary") or "",
                                "language": res.get("language") or "English",
                                "resource_type": res.get("type") or "Reference", "complexity": res.get("complexity") or "Intermediate",
                                "hierarchy": res.get("hierarchy") or ["General"], "tags": res.get("tags") or [],
                                "is_microservice": bool(res.get("is_microservice", False)),
                                "status": "online", "is_special": item.get("is_special", False),
                                "last_ai_eval": datetime.now(MADRID_TZ).isoformat()
                            }
                            existing_entry = self.inventory.get(normalize_url(item["url"]), {})
                            if existing_entry.get("discovered_at"):
                                eval_data["discovered_at"] = existing_entry["discovered_at"]
                            item.update(eval_data)
                            batch_results.append(item)

                            # Incremental Persistence
                            norm_url = normalize_url(item["url"])
                            new_data = {k:v for k,v in item.items() if k not in ["url", "title", "original_file", "aliases"]}
                            new_data["title"] = item.get("title") or "Resource"
                            update_inventory_entry(self.inventory, norm_url, new_data)
                    return batch_results
                except GeminiBudgetExceeded as be:
                    log_event(f"    [BUDGET] Fast-Batch {batch_idx} stopped at budget cap: {be}")
                    return batch_links
                except Exception as e:
                    log_event(f"    [!] Error in Fast-Batch {batch_idx}: {e}")
                    return batch_links # Fallback to original links (standard layer)

            total_batches_fast = (total_fast + BATCH_SIZE_FAST - 1) // BATCH_SIZE_FAST
            for i in range(0, total_fast, BATCH_SIZE_FAST):
                batch = fast_track[i:i+BATCH_SIZE_FAST]
                batch_num = (i // BATCH_SIZE_FAST) + 1
                fast_tasks.append(_process_fast_batch(batch, batch_num, total_batches_fast))

            if fast_tasks:
                log_event(f"[*] Agent Phase 1.1: Dispatching {len(fast_tasks)} parallel batches...")
                
                # Use as_completed to persist results incrementally during parallel execution
                processed_count = 0
                for task in asyncio.as_completed(fast_tasks):
                    r_list = await task
                    analyst_results.extend(r_list)
                    processed_count += 1
                    
                    # Mandate 22: Save every 10 batches to disk to avoid data loss during 6h timeouts
                    if processed_count % 10 == 0:
                        log_event(f"    [💾] Periodic Save: Persisting inventory after {processed_count} batches...")
                        from src.inventory_manager import save_inventory
                        save_inventory(self.inventory)

                # Final Save
                from src.inventory_manager import save_inventory
                save_inventory(self.inventory)
                log_event(f"    [💾] Inventory Persisted after {len(analyst_results)} AI evaluations.")

                await asyncio.sleep(2.0) # Safety delay to respect TPM limits

            # 1.2 Grounded-Track: Small Batches, WITH GROUNDING (Slower but precise)
            BATCH_SIZE_GROUNDED = 15 # Increased from 5
            total_grounded = len(grounded_track)
            for i in range(0, total_grounded, BATCH_SIZE_GROUNDED):
                if SESSION_TRACKER.is_budget_exceeded():
                    log_event("    [BUDGET] Stopping Grounded-Track loop due to budget cap.")
                    break
                batch = grounded_track[i:i+BATCH_SIZE_GROUNDED]
                batch_num = (i // BATCH_SIZE_GROUNDED) + 1
                total_batches = (total_grounded + BATCH_SIZE_GROUNDED - 1) // BATCH_SIZE_GROUNDED
                log_event(f"    [🌟] Grounded-Track: Processing Batch {batch_num}/{total_batches} (Grounding active)...")

                # MANDATE 25: Pre-enrich YouTube links with real metadata
                enriched_batch = []
                for item in batch:
                    url = item["url"]
                    if "youtube.com" in url or "youtu.be" in url:
                        log_event(f"      [YT] Pre-fetching metadata for: {url}")
                        meta = await fetch_youtube_metadata(url)
                        if meta:
                            item["description"] = f"TITLE: {meta['raw_title']}\nDESCRIPTION: {meta['raw_description']}"
                    enriched_batch.append(item)

                prompt = (
                    f"You are the Nubenetes Technical Analyst (2026).\n"
                    f"{dynamic_mandates}\n"
                    f"{self.library_criteria}\n"
                    "PHASE 5: DOUBLE-EVIDENCE SYNTHESIS & RICH SUMMARY (GROUNDED)\n"
                    "- Cross-reference provided title/desc with search grounding.\n"
                    "Respond ONLY JSON: {{\"results\": [{{ \"idx\": int, \"year\": \"YYYY\", \"stars\": 0-5, \"hierarchy\": [\"Area\", \"Topic\", ...], \"tags\": [\"...\"], \"summary\": \"Synthesis...\", \"language\": \"...\", \"type\": \"...\", \"complexity\": \"...\", \"is_microservice\": bool }}, ...]}}\n\n"
                    "LINKS:\n" + "\n".join([f"{idx}. {l.get('title') or 'Resource'} ({l['url']}) | Input Context: {l.get('description') or 'N/A'}" for idx, l in enumerate(enriched_batch)])
                )
                try:
                    data = await call_gemini_with_retry(prompt, prefer_flash=True, use_grounding=True, role="Analyst-Grounded")
                    for res in (data or {}).get("results") or []:
                        idx = int(res["idx"])
                        if idx < len(batch):
                            item = batch[idx].copy()
                            eval_data = {
                                "year": str(res.get("year") or "N/A"), "stars": min(max(int(res.get("stars") or 0), 0), 5),
                                "ai_summary": res.get("summary") or "", "language": res.get("language") or "English",
                                "resource_type": res.get("type") or "Reference", "complexity": res.get("complexity") or "Intermediate",
                                "hierarchy": res.get("hierarchy") or ["General"], "tags": res.get("tags") or [],
                                "is_microservice": bool(res.get("is_microservice", False)),
                                "status": "online", "is_special": item.get("is_special", False),
                                "last_ai_eval": datetime.now(MADRID_TZ).isoformat()
                            }
                            existing_entry = self.inventory.get(normalize_url(item["url"]), {})
                            if existing_entry.get("discovered_at"):
                                eval_data["discovered_at"] = existing_entry["discovered_at"]
                            item.update(eval_data)
                            analyst_results.append(item)
                except GeminiBudgetExceeded as be:
                    log_event(f"    [BUDGET] Grounded-Batch {batch_num} stopped at budget cap: {be}")
                    from src.inventory_manager import save_inventory
                    save_inventory(self.inventory)
                    for rem in grounded_track[i:]:
                        analyst_results.append(rem)
                    break
                except Exception as e:
                    log_event(f"[WARN] Grounded-Batch {batch_num} failed: {str(e)[:100]}")
                    for l in batch: analyst_results.append(l)
                await asyncio.sleep(0.01 if os.environ.get("MOCK_DEBATE") == "true" else 4.0)
            # --- AGENT PHASE 2: MULTI-AGENT CONSENSUS & DEBATE PROTOCOL ---
            # Identify candidates for debate:
            # 1. High-impact candidates (marked as [DE FACTO STANDARD] or [ENTERPRISE-STABLE])
            # 2. Borderline candidates (stars == 3 or stars == 4)
            debate_candidates = [
                l for l in analyst_results
                if "[DE FACTO STANDARD]" in (l.get("tags") or [])
                or "[ENTERPRISE-STABLE]" in (l.get("tags") or [])
                or (l.get("stars") or 0) in (3, 4)
            ]
            
            enable_debate = os.getenv("ENABLE_DEBATE", "true").lower() == "true"
            if debate_candidates and not enable_debate:
                log_event("[BUDGET] Phase 2 Multi-Agent Debate disabled (ENABLE_DEBATE=false).")
            elif debate_candidates:
                log_event(f"[*] Agent Phase 2: Multi-Agent Consensus & Debate Protocol ({len(debate_candidates)} candidates)...")
                from src.v2_debate import run_debate_protocol
                for item in debate_candidates:
                    if SESSION_TRACKER.is_budget_exceeded():
                        log_event("    [BUDGET] Stopping Phase 2 Debate loop due to budget cap.")
                        break
                    try:
                        # Map current stars (0-5) to initial score (0-100)
                        if item.get("impact_score") is None:
                            stars_val = item.get("stars")
                            item["impact_score"] = (int(stars_val) if stars_val is not None else 3) * 20
                        final_score, final_tags, refined_summary, debate_data = await run_debate_protocol(item)
                        
                        # Update item with consensus results
                        item["stars"] = min(max(final_score // 20, 0), 5)
                        item["impact_score"] = final_score
                        item["tags"] = final_tags
                        item["ai_summary"] = refined_summary
                        item["debate_log"] = debate_data
                    except GeminiBudgetExceeded:
                        log_event("    [BUDGET] Phase 2 Debate stopped at budget cap.")
                        break
                    except Exception as e:
                        log_event(f"    [!] Debate failed for '{item.get('title')}': {e}")
                    await asyncio.sleep(0.01 if os.environ.get("MOCK_DEBATE") == "true" else 0.5)

            # Finalize Registry
            for item in analyst_results:
                norm_url = normalize_url(item["url"])
                p_id = norm_url
                if "github.com" in norm_url:
                    m = re.search(r'github\.com/([^/]+/[^/]+)', norm_url)
                    if m: p_id = m.group(1).lower()
                
                # Persist to inventory
                new_data = {k:v for k,v in item.items() if k not in ["url", "title", "original_file", "aliases"]}
                new_data["title"] = item.get("title") or "Resource"
                if "addition_method" not in self.inventory.get(norm_url, {}):
                    new_data["addition_method"] = "manual"
                update_inventory_entry(self.inventory, norm_url, new_data)
                
                if p_id not in project_registry or (item.get("stars") or 0) > (project_registry[p_id].get("stars") or 0):
                    if p_id in project_registry and project_registry[p_id].get("is_special"): item["is_special"] = True
                    project_registry[p_id] = item

        return list(project_registry.values())

    def _calculate_tags(self, item: Dict) -> List[str]:
        """
        Mandate 40: Multi-Dimensional Tagging (1:N).
        Merges AI-assigned tags with rule-based maturity signals to ensure high-fidelity classification.
        Utilizes MCP-style grounding data (GitHub stars, resource types) to override generic defaults.
        """
        # 0. Collect all possible tag sources
        ai_tags = item.get("tags") or []
        if isinstance(ai_tags, str): ai_tags = [ai_tags] # Resiliency
        
        valid_set = {"[DE FACTO STANDARD]", "[ENTERPRISE-STABLE]", "[EMERGING]", "[GUIDE]", "[CASE STUDY]", "[COMMUNITY-TOOL]", "[LEGACY]"}
        
        # Start with filtered AI tags and custom tech stack tags
        tags = set()
        for t in ai_tags:
            if not isinstance(t, str): continue
            t_stripped = t.strip()
            if t_stripped in valid_set:
                tags.add(t_stripped)
            elif t_stripped.startswith("[") and t_stripped.endswith("]"):
                inner = t_stripped[1:-1].strip()
                if inner.isupper() and all(c.isalnum() or c in "_-" for c in inner):
                    tags.add(t_stripped)
        
        # 1. GitHub Objective Reality & CNCF Status (Mandate 43)
        raw_gh = item.get("gh_stars", 0)
        gh_stars = int(raw_gh) if str(raw_gh).isdigit() else 0
        curator_stars = int(item.get("stars") or 0)
        cncf_status = str(item.get("cncf_status") or "").lower()
        momentum = compute_momentum_score(item)
        item["momentum_score"] = momentum

        if gh_stars > 15000 or curator_stars >= 5 or cncf_status == "graduated": 
            tags.add("[DE FACTO STANDARD]")
            if "[COMMUNITY-TOOL]" in tags: tags.remove("[COMMUNITY-TOOL]")
        elif gh_stars > 3000 or curator_stars >= 4 or cncf_status == "incubating": 
            tags.add("[ENTERPRISE-STABLE]")
            if "[COMMUNITY-TOOL]" in tags: tags.remove("[COMMUNITY-TOOL]")
        
        # 2. Type Mapping (AI based labels)
        res_type = (item.get("resource_type") or "Reference").lower()
        if any(x in res_type for x in ["guide", "tutorial", "hands-on", "learning", "course"]): 
            tags.add("[GUIDE]")
        if any(x in res_type for x in ["case study", "report", "whitepaper", "success story", "usage"]): 
            tags.add("[CASE STUDY]")
        
        # 3. Emerging / Legacy & Momentum Velocity logic
        ai_summary = (item.get("ai_summary") or item.get("description") or "").lower()
        title_lower = (item.get("title") or "").lower()
        url_lower = (item.get("url") or "").lower()
        combined_text = f"{title_lower} {ai_summary} {url_lower}"
        complexity = item.get("complexity", "Intermediate")
        year_str = str(item.get("year") or "")
        is_recent = year_str in ("2025", "2026")
        if (
            complexity == "Cutting Edge"
            or cncf_status == "sandbox"
            or (is_recent and momentum >= 60.0 and "[DE FACTO STANDARD]" not in tags)
            or any(k in ai_summary for k in ("emerging", "experimental", "alpha"))
        ):
            tags.add("[EMERGING]")
        if cncf_status == "archived" or any(k in ai_summary for k in ("legacy", "deprecated", "archived", "v1-only")):
            tags.add("[LEGACY]")

        # 3b. Fine-grained Cloud-Native AI & K8s stack tags
        if any(k in combined_text for k in ("forward deployed", "forward-deployed", "azure-fde", "field engineering", "embedded engineer")):
            tags.add("[FDE]")
        if any(k in combined_text for k in ("mcp", "model context protocol", "model-context-protocol")):
            tags.add("[MCP]")
        if any(k in combined_text for k in ("open knowledge format", "open-knowledge-format", "okf.md", " okf ")):
            tags.add("[OKF]")
        if any(k in combined_text for k in ("graphrag", "lightrag", "graphiti", "knowledge graph")):
            tags.add("[GRAPHRAG]")
        if any(k in combined_text for k in ("ragflow", "contextual retrieval", "cache-augmented", "pageindex", "ragas", "llama_index", "llamaindex", "qdrant", "weaviate", "pgvector", "retrieval-augmented")):
            tags.add("[RAG]")
        if any(k in combined_text for k in ("gpu", "nvidia", "cuda", "dra ", "mig ", "fractional gpu")):
            tags.add("[GPU]")
        if any(k in combined_text for k in ("vllm", "llm-d", "tgi", "llm", "inference gateway", "kserve", "triton")):
            tags.add("[LLM]")
        if any(k in combined_text for k in ("kuberay", "kubeflow", "kueue", "volcano", "mlops", "mlflow", "kaito")):
            tags.add("[MLOPS]")
        if any(k in combined_text for k in ("azure ai foundry", "microsoft foundry", "ai.azure.com", "amazon bedrock", "bedrock agentcore", "sagemaker", "vertex ai", "agent builder", "openshift ai", "rhoai", "opendatahub", "watsonx", "mosaic ai")):
            tags.add("[CLOUD-AI]")
        if any(k in combined_text for k in ("ebpf", "cilium", "tetragon", "falco")):
            tags.add("[EBPF]")
        if any(k in combined_text for k in (
            "sovereign cloud", "sovereign-cloud", "secnumcloud", "ens alto", "bsi c5",
            "eu data act", "gaia-x", "sovereigncloudstack", "ovhcloud",
            "scaleway", "hetzner", "stackit", "ionos", "arsys", "gigas", "alhambrait",
            "stackscale", "telefonicatech", "exoscale", "upcloud", "arubacloud",
            "seeweb", "cleura", "elastx", "nebius", "outscale", "civo", "eu-cloud-",
            "eu-sovereign-cloud", "syseleven", "plusserver", "noris.de", "noris network",
            "gridscale", "deloscloud", "cloudscale", "infomaniak", "swisscom", "vshn",
            "appuio", "anexia", "wiit.cloud", "reevo.it", "leaseweb", "cyso.com",
            "cyso cloud", "leafcloud", "luxconnect", "proximus", "glesys", "safespring",
            "evroc", "atnorth", "greenmountain", "brightbox", "redcentric", "nscale.com",
            "acn qc3", "finma.ch", "de-cix", "ams-ix", "linx.net", "secunet.cloud",
            "cloudandheat",
        )):
            tags.add("[SOVEREIGN-EU]")
        if any(k in combined_text for k in ("proxmox", "hypervisor", "cloudstack", "harvester", "nutanix", "kubevirt", "openstack")):
            tags.add("[HYPERVISOR]")
        if any(k in combined_text for k in ("rpo", "rto", "draas", "zerto", "veeam", "cloudnativepg", "velero", "object lock")):
            tags.add("[DRP-RESILIENCE]")
        if any(k in combined_text for k in (
            "neocloud", "neoclouds-", "coreweave", "lambdalabs", "lambda.ai", "lambda cloud",
            "crusoe.ai", "crusoecloud", "crusoe cloud", "tensorwave", "voltagepark",
            "voltage park", "fluidstack", "runpod", "together.ai", "together ai",
            "fireworks.ai", "hyperstack.cloud", "nebius", "taigacloud", "northern data",
            "nscale.com", "shakticloud", "neysa.ai", "e2enetworks", "core42.ai",
            "khaznadatacenters", "humain.com", "ooredoo", "meeza.net", "odatadc",
            "eleadatacenters", "cassava.ai", "cassavatechnologies", "africadatacentres",
            "raxiogroup", "skypilot", "nvl72", "infiniband", "spectrum-x",
            "sunk-anywhere", "kai-scheduler", "dcgm-exporter", "clustermax",
            "sakura.ad.jp", "smc.co", "firmus.co", "re-ai.ai", "it4lia",
            "marenostrum", "isambard",
        )):
            tags.add("[NEOCLOUD]")

        # 4. Enforce mutually exclusive primary maturity tag precedence:
        # [LEGACY] > [DE FACTO STANDARD] > [ENTERPRISE-STABLE] > [EMERGING] > [COMMUNITY-TOOL]
        maturity_precedence = [
            "[LEGACY]",
            "[DE FACTO STANDARD]",
            "[ENTERPRISE-STABLE]",
            "[EMERGING]",
            "[COMMUNITY-TOOL]",
        ]
        maturity_set = set(maturity_precedence)
        primary_maturity = next((m for m in maturity_precedence if m in tags), "[COMMUNITY-TOOL]")
        tags = (tags - maturity_set) | {primary_maturity}

        return sorted(list(tags))

    @staticmethod
    def _normalize_human_language_tag(lang: Any) -> str:
        """Return a display/index tag ONLY for genuine non-English human languages."""
        raw = str(lang or "").strip().lower()
        if not raw:
            return ""
        lang_map = {
            "es": "[SPANISH CONTENT]",
            "spanish": "[SPANISH CONTENT]",
            "español": "[SPANISH CONTENT]",
            "espanol": "[SPANISH CONTENT]",
            "english/spanish": "[SPANISH CONTENT]",
            "fr": "[FRENCH CONTENT]",
            "french": "[FRENCH CONTENT]",
            "français": "[FRENCH CONTENT]",
            "francais": "[FRENCH CONTENT]",
            "de": "[GERMAN CONTENT]",
            "german": "[GERMAN CONTENT]",
            "deutsch": "[GERMAN CONTENT]",
            "pt": "[PORTUGUESE CONTENT]",
            "pt-br": "[PORTUGUESE CONTENT]",
            "portuguese": "[PORTUGUESE CONTENT]",
            "português": "[PORTUGUESE CONTENT]",
            "portugues": "[PORTUGUESE CONTENT]",
            "it": "[ITALIAN CONTENT]",
            "italian": "[ITALIAN CONTENT]",
            "italiano": "[ITALIAN CONTENT]",
            "nl": "[DUTCH CONTENT]",
            "dutch": "[DUTCH CONTENT]",
            "nederlands": "[DUTCH CONTENT]",
            "no": "[NORWEGIAN CONTENT]",
            "nb": "[NORWEGIAN CONTENT]",
            "nn": "[NORWEGIAN CONTENT]",
            "norwegian": "[NORWEGIAN CONTENT]",
            "norsk": "[NORWEGIAN CONTENT]",
            "zh": "[CHINESE CONTENT]",
            "zh-cn": "[CHINESE CONTENT]",
            "zh-tw": "[CHINESE CONTENT]",
            "chinese": "[CHINESE CONTENT]",
            "ja": "[JAPANESE CONTENT]",
            "japanese": "[JAPANESE CONTENT]",
            "ko": "[KOREAN CONTENT]",
            "korean": "[KOREAN CONTENT]",
            "ru": "[RUSSIAN CONTENT]",
            "russian": "[RUSSIAN CONTENT]",
            "nl": "[DUTCH CONTENT]",
            "dutch": "[DUTCH CONTENT]",
            "pl": "[POLISH CONTENT]",
            "polish": "[POLISH CONTENT]",
        }
        return lang_map.get(raw, "")

    @staticmethod
    def _clean_display_url(url: str) -> str:
        """Strip residual RSS/social tracking query params for rendered display links only."""
        raw = (url or "").strip()
        # Normalize known stale V1 anchor fragments to their canonical V2 section IDs.
        stale_fragments = {
            "https://nubenetes.com/aws-monitoring/#aws-managed-services-for-prometheus-and-grafana": "https://nubenetes.com/aws-monitoring/#managed-services",
        }
        if raw in stale_fragments:
            raw = stale_fragments[raw]
        if not raw or "?" not in raw:
            return raw
        try:
            parts = urlsplit(raw)
            if not parts.query:
                return raw
            drop_exact = {"gi", "fbclid", "gclid", "mc_cid", "mc_eid", "ab_channel", "mkt_tok", "igshid"}
            kept = []
            changed = False
            for k, v in parse_qsl(parts.query, keep_blank_values=True):
                kl = k.lower()
                if kl.startswith("utm_") or kl in drop_exact or (kl == "source" and v.lower().startswith("rss")):
                    changed = True
                    continue
                kept.append((k, v))
            if not changed:
                return raw
            new_query = urlencode(kept, doseq=True)
            return urlunsplit((parts.scheme, parts.netloc, parts.path, new_query, parts.fragment))
        except Exception:
            return raw

    @staticmethod
    def _format_gh_stars(n: Any) -> str:
        try:
            val = int(n or 0)
        except Exception:
            return ""
        if val <= 0:
            return ""
        if val >= 10000:
            return f"{round(val / 1000)}k"
        if val >= 1000:
            return f"{val / 1000:.1f}k".replace(".0k", "k")
        return str(val)

    @staticmethod
    def _primary_maturity_tag(item: Dict) -> str:
        tags = set(item.get("tags") or [])
        for m in ("[LEGACY]", "[DE FACTO STANDARD]", "[ENTERPRISE-STABLE]", "[EMERGING]", "[COMMUNITY-TOOL]"):
            if m in tags:
                return m
        return "[COMMUNITY-TOOL]"

    @staticmethod
    def _sort_tags_for_display(tags: List[str]) -> List[str]:
        maturity_order = {"[LEGACY]": 0, "[DE FACTO STANDARD]": 1, "[ENTERPRISE-STABLE]": 2, "[EMERGING]": 3, "[COMMUNITY-TOOL]": 4}
        format_order = {"[GUIDE]": 10, "[CASE STUDY]": 11}
        eco_priority = {
            "[MCP]": 20, "[RAG]": 21, "[OKF]": 22, "[FDE]": 22, "[EBPF]": 23,
            "[SOVEREIGN-EU]": 24, "[NEOCLOUD]": 25, "[CLOUD-AI]": 26,
            "[GPU]": 27, "[LLM]": 28, "[MLOPS]": 29,
        }

        def _tkey(t: str):
            if t in maturity_order:
                return (maturity_order[t], t)
            if t in format_order:
                return (format_order[t], t)
            if t in eco_priority:
                return (eco_priority[t], t)
            return (50, t)

        deduped = list(dict.fromkeys(t for t in tags if isinstance(t, str) and t.strip()))
        deduped.sort(key=_tkey)
        return deduped

    @staticmethod
    def _compact_content_tree(node: Dict, f_name: str, exempt_files: Set[str]) -> Dict:
        """Flatten overly deep leaves and collapse 1-item H4 / redundant 1-child H3 micro-headings."""
        if f_name in exempt_files:
            return node

        def _link_sort_key(x: Dict):
            return (
                -(x.get("stars") or 1),
                -float(x.get("momentum_score") or compute_momentum_score(x)),
                -(int(x["year"]) if str(x.get("year", "")).isdigit() else 0),
                (x.get("title") or "").lower(),
                (x.get("url") or "").lower(),
            )

        def _dedupe_links(links: List[Dict]) -> List[Dict]:
            seen = set()
            out = []
            for l in links:
                u = normalize_url(l.get("url", ""))
                if u in seen:
                    continue
                seen.add(u)
                out.append(l)
            out.sort(key=_link_sort_key)
            return out

        def _gather_all(sub: Dict) -> List[Dict]:
            acc = list(sub.get("__links__", []))
            for k, v in sub.items():
                if k != "__links__" and isinstance(v, dict):
                    acc.extend(_gather_all(v))
            return acc

        tree = copy.deepcopy(node)
        # Process H2 nodes
        for h2_key in list(tree.keys()):
            if h2_key == "__links__" or not isinstance(tree[h2_key], dict):
                continue
            h2_node = tree[h2_key]
            # Process H3 nodes inside H2
            for h3_key in list(h2_node.keys()):
                if h3_key == "__links__" or not isinstance(h2_node[h3_key], dict):
                    continue
                h3_node = h2_node[h3_key]
                # Flatten any subtree deeper than H4 into its H4 parent
                for h4_key in list(h3_node.keys()):
                    if h4_key == "__links__" or not isinstance(h3_node[h4_key], dict):
                        continue
                    h4_node = h3_node[h4_key]
                    has_deeper = any(k != "__links__" and isinstance(v, dict) for k, v in h4_node.items())
                    if has_deeper:
                        h4_links = _dedupe_links(_gather_all(h4_node))
                        h3_node[h4_key] = {"__links__": h4_links}
                    else:
                        h4_links = list(h4_node.get("__links__", []))
                    # Collapse 1-item (or empty) H4 leaves into parent H3
                    if len(h4_links) <= 1:
                        h3_node.setdefault("__links__", []).extend(h4_links)
                        del h3_node[h4_key]
                h3_node["__links__"] = _dedupe_links(h3_node.get("__links__", []))

            # If H2 has 0 direct links and exactly 1 H3 child with no H4s and <= 2 links, collapse H3 into H2
            h3_children = [k for k, v in h2_node.items() if k != "__links__" and isinstance(v, dict)]
            if not h2_node.get("__links__") and len(h3_children) == 1:
                only_h3_key = h3_children[0]
                only_h3 = h2_node[only_h3_key]
                has_h4 = any(k != "__links__" and isinstance(v, dict) for k, v in only_h3.items())
                h3_links = only_h3.get("__links__", [])
                if not has_h4 and len(h3_links) <= 2:
                    h2_node["__links__"] = _dedupe_links(h3_links)
                    del h2_node[only_h3_key]
            h2_node["__links__"] = _dedupe_links(h2_node.get("__links__", []))

        return tree

    def _resolve_v2_hub_for_item(self, url: str, digest_cat: str, v2_data: Dict = None) -> Tuple[str, str]:
        """Resolve a digest/trending item to its canonical V2 hub (slug, display_title)."""
        inv_meta = self.inventory.get(normalize_url(url)) if isinstance(self.inventory, dict) and url else None
        candidates: List[str] = []
        if isinstance(inv_meta, dict):
            for loc in inv_meta.get("v2_locations") or []:
                base = os.path.basename(str(loc))
                if not base.endswith(".md") or base == "index.md":
                    continue
                slug = base[:-3]
                if slug in self.redirect_only_merges:
                    slug = self.redirect_only_merges[slug]
                if slug == "uncategorized":
                    continue
                candidates.append(slug)

        if not candidates and digest_cat:
            try:
                from src.news_digest import NewsDigestEngine
                for slug in NewsDigestEngine.DIGEST_CATEGORIES.get(digest_cat, []):
                    mapped = self.redirect_only_merges.get(slug, slug)
                    if mapped != "uncategorized":
                        candidates.append(mapped)
                        break
            except Exception as e:
                log_event(f"[WARN] digest hub lookup: {str(e)[:100]}")

        for slug in candidates:
            fname = f"{slug}.md"
            if (v2_data and fname in v2_data) or os.path.exists(os.path.join(V2_DIR, fname)):
                title = (v2_data[fname]["title"] if v2_data and fname in v2_data else get_readable_category(fname))
                return slug, title
        return "", ""

    async def _rebuild_structure(self, library_inventory: List[Dict]):
        special_rules = {sa["file"]: sa for sa in self.special_assets_rules.get("special_assets", [])}
        v2_structure = {} 
        
        file_to_dim = {f + ".md": dim for dim, files in self.dimensions.items() for f in files}

        for item in library_inventory:
            # Calculate multi-tags
            item["tags"] = self._calculate_tags(item)
            
            # Mandate: Persist tags back to inventory for reporting & caching
            norm_url = normalize_url(item["url"])
            
            # Mandate 19: Use v1_locations to preserve file context and prevent page deletions
            v1_locations = item.get("v1_locations", [])
            if not v1_locations:
                # Fallback to original_file if v1_locations is missing
                v1_locations = [f"docs/{item.get('original_file', 'unknown.md')}"]
            
            for loc in v1_locations:
                orig_file = os.path.basename(loc)
                if not orig_file.endswith(".md") or orig_file == "index.md": continue
                orig_slug = orig_file[:-3]
                if orig_slug in self.redirect_only_merges:
                    orig_file = self.redirect_only_merges[orig_slug] + ".md"
                elif orig_file == "uncategorized.md":
                    if (item.get("stars") or 0) >= 3:
                        item_tags = set(item.get("tags") or [])
                        url_low = str(item.get("url") or "").lower()
                        if "[GPU]" in item_tags or "[MLOPS]" in item_tags:
                            orig_file = "mlops.md"
                        elif "cloud.google.com" in url_low:
                            orig_file = "GoogleCloudPlatform.md"
                        elif "[LLM]" in item_tags or "[AI]" in item_tags:
                            orig_file = "ai.md"
                        else:
                            orig_file = "devops.md"
                    else:
                        continue
                
                if norm_url in self.inventory:
                    self.inventory[norm_url]["tags"] = item["tags"]
                    # Track V2 locations for reporting (Mandate 22)
                    v2_locs = self.inventory[norm_url].get("v2_locations", [])
                    if orig_file not in v2_locs:
                        v2_locs.append(orig_file)
                        self.inventory[norm_url]["v2_locations"] = v2_locs
                
                dim = file_to_dim.get(orig_file, "Architectural Foundations")
                
                # Mandate 29: Special Assets must include 100% of ALIVE links, bypassing impact filters.
                is_special = item.get("is_special", False) or orig_file in special_rules
                if not is_special and orig_file == "introduction.md" and (item.get("stars") or 0) < 3 and not item.get("is_microservice"):
                    continue
                
                if orig_file not in v2_structure:
                    short_title = get_readable_category(orig_file)
                    
                    long_title = short_title
                    v1_path = os.path.join("docs", orig_file)
                    if os.path.exists(v1_path):
                        with open(v1_path, "r", encoding="utf-8") as f:
                            for line in f:
                                if line.startswith("# "):
                                    long_title = line.strip().replace("# ", "").strip()
                                    break

                    v2_structure[orig_file] = {
                        "dim": dim,
                        "title": short_title,
                        "long_title": long_title,
                        "content": {"__links__": []}
                    }
                
                # Populate Maturity Audit for GitOps Reporting (Deduplicated)
                audit_entry = {
                    "url": item["url"],
                    "tag": ", ".join(item["tags"]),
                    "stars": item.get("stars") or 0,
                    "dimension": dim,
                    "v2_locations": True 
                }
                if audit_entry not in self.maturity_audit:
                    self.maturity_audit.append(audit_entry)
                
                hierarchy = list(item.get("hierarchy", []))
                # Keep multi-hub items cleanly grouped on the 4-pillar agentic-ai-stack page
                if orig_file == "agentic-ai-stack.md":
                    if norm_url == "https://github.com/DeusData/codebase-memory-mcp":
                        hierarchy = ["3. Agent Memory and Knowledge Graphs"]
                    else:
                        leaf_h = str(hierarchy[-1]).strip() if hierarchy else ""
                        if not re.match(r"^[1-4]\.\s+", leaf_h):
                            hierarchy = [item.get("v1_section") or "General Reference"]
                        else:
                            hierarchy = [leaf_h]
                elif orig_file in ("lakehouse-data-platforms.md", "databricks.md", "snowflake.md"):
                    if not hasattr(self, "_lakehouse_sec_map"):
                        self._lakehouse_sec_map = {}
                    if orig_file not in self._lakehouse_sec_map:
                        sec_lookup = {}
                        cur_sec = "1. Core Reference"
                        v1_p = os.path.join("docs", orig_file)
                        if os.path.exists(v1_p):
                            with open(v1_p, "r", encoding="utf-8") as _lf:
                                for _ln in _lf:
                                    _s = _ln.strip()
                                    if _s.startswith("## "):
                                        cur_sec = _s[3:].strip()
                                    elif _s.startswith("- ") and "](" in _s:
                                        _m = re.search(r"\]\((https?://[^)]+)\)", _s)
                                        if _m and re.match(r"^[1-4]\.\s+", cur_sec):
                                            sec_lookup[normalize_url(_m.group(1))] = cur_sec
                        self._lakehouse_sec_map[orig_file] = sec_lookup
                    mapped_sec = self._lakehouse_sec_map[orig_file].get(norm_url)
                    if mapped_sec:
                        hierarchy = [mapped_sec]
                    else:
                        leaf_h = str(hierarchy[-1]).strip() if hierarchy else ""
                        hierarchy = [leaf_h if re.match(r"^[1-4]\.\s+", leaf_h) else (item.get("v1_section") or "1. Core Reference")]
                # Repair bogus fast_enrich fallback hierarchy when page is not kubernetes-tools.md
                elif (
                    orig_file != "kubernetes-tools.md"
                    and len(hierarchy) >= 2
                    and hierarchy[1] == "Kubernetes Tools"
                ):
                    hierarchy = [dim, v2_structure[orig_file]["title"], item.get("v1_section") or "General Reference"]
                elif not hierarchy:
                    hierarchy = [dim, v2_structure[orig_file]["title"], item.get("v1_section") or "General Reference"]
                # Skip redundant top-level labels
                while hierarchy and (hierarchy[0] == dim or hierarchy[0] == v2_structure[orig_file]["title"]):
                    hierarchy = hierarchy[1:]
                
                current = v2_structure[orig_file]["content"]
                cleaned_hierarchy = []
                for h_raw in hierarchy:
                    h_name = clean_hierarchy_section_name(h_raw)
                    if h_name and (not cleaned_hierarchy or h_name != cleaned_hierarchy[-1]):
                        cleaned_hierarchy.append(h_name)
                
                for h_name in cleaned_hierarchy[:self.max_depth]:
                    if h_name not in current: current[h_name] = {"__links__": []}
                    current = current[h_name]
                current["__links__"].append(item)

        def sort_rec(node):
            if "__links__" in node:
                node["__links__"].sort(
                    key=lambda x: (
                        -(x.get("stars") or 1),
                        -float(x.get("momentum_score") or compute_momentum_score(x)),
                        -(int(x["year"]) if str(x.get("year", "")).isdigit() else 0),
                        (x.get("title") or "").lower(),
                        (x.get("url") or "").lower(),
                    )
                )
            for k, v in node.items():
                if k != "__links__" and isinstance(v, dict): sort_rec(v)
                
        for f_name in v2_structure:
            sort_rec(v2_structure[f_name]["content"])
            
        return v2_structure

    def _collect_tags_from_tree(self, node: Dict) -> List[Set]:
        """Recursively collect maturity/tech tags from a content tree for cross-referencing."""
        results = []
        if "__links__" in node:
            for link in node["__links__"]:
                tags = set(link.get("tags", []))
                if tags:
                    results.append(tags)
        for key, val in node.items():
            if key != "__links__" and isinstance(val, dict):
                results.extend(self._collect_tags_from_tree(val))
        return results

    async def _generate_comparison_table(self, links: List[Dict]) -> str:
        standard_tools = [
            l for l in links
            if (l.get("stars") or 0) >= 4
            or (int(l["gh_stars"]) if str(l.get("gh_stars", "")).isdigit() else 0) >= 500
            or str(l.get("cncf_status") or "").lower() in ("graduated", "incubating")
        ]
        if len(standard_tools) < 8:
            return ""
        table = "\n??? abstract \"Architect's Technical Comparison Table\"\n"
        table += "    | Solution | Maturity | Stars / Pulse | Focus |\n"
        table += "    | :--- | :--- | :--- | :--- |\n"
        for l in standard_tools[:10]:
            cncf_s = str(l.get("cncf_status") or "").strip().title()
            mat = f"CNCF {cncf_s}" if cncf_s else self._primary_maturity_tag(l).strip("[]").title()
            gh_s = self._format_gh_stars(l.get("gh_stars"))
            gh_p = str(l.get("gh_pushed") or "")[:7]
            pulse = f"⭐ {gh_s}" if gh_s else ("🌟" * min(max(int(l.get("stars") or 0), 0), 5))
            if gh_s and len(gh_p) == 7 and gh_p[:4].isdigit():
                pulse += f" · {gh_p}"
            focus = str(l.get("topic") or (l.get("hierarchy") or ["General"])[-1]).replace("|", "-").strip()
            clean_title = nuclear_strip(l['title']).replace("|", "-")
            clean_url = self._clean_display_url(l['url'])
            table += f"    | [{clean_title}]({clean_url}) | {mat} | {pulse} | {focus} |\n"
        return table + "\n"

    def generate_sparkline_svg(self, url: str, stars_count: int) -> str:
        # Deterministic points based on hash of url
        h = hashlib.sha256(url.encode()).digest()
        # Map hash bytes to 6 y-coordinates between 2 and 13 (within 15px height)
        points = []
        for i in range(6):
            byte_val = h[i % len(h)]
            # Add wave variance based on stars_count
            wave = (stars_count % (i + 1)) * 2
            y = 13 - ((byte_val + wave) % 12)
            points.append(y)
        
        # Trend generally goes upwards for higher-star repos
        if stars_count > 1000:
            points[-1] = min(points[-1], 5) # high y means low index in SVG coordinates (0 is top)
        
        path_d = f"M 0 {points[0]} L 10 {points[1]} L 20 {points[2]} L 30 {points[3]} L 40 {points[4]} L 50 {points[5]}"
        
        # Unique ID for gradient to avoid clashes
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        
        svg = (
            f'<svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend">'
            f'<defs>'
            f'<linearGradient id="spark-grad-{url_hash}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" />'
            f'<stop offset="100%" stop-color="var(--md-accent-fg-color)" />'
            f'</linearGradient>'
            f'</defs>'
            f'<path class="v2-sparkline-path" d="{path_d}" fill="none" stroke="url(#spark-grad-{url_hash})" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />'
            f'<circle cx="50" cy="{points[5]}" r="2" fill="var(--md-accent-fg-color)" />'
            f'</svg>'
        )
        return svg

    @staticmethod
    def _is_historical_item(item: Dict) -> bool:
        """Identify legacy or pre-2022 historical resources suitable for collapsible archival."""
        tags = set(item.get("tags") or [])
        if "[LEGACY]" in tags:
            return True
        cncf_status = str(item.get("cncf_status") or "").lower()
        if cncf_status in ("graduated", "incubating"):
            return False
        gh_pushed = str(item.get("gh_pushed") or "").strip()
        if len(gh_pushed) >= 4 and gh_pushed[:4].isdigit():
            pushed_year = int(gh_pushed[:4])
            if pushed_year >= 2024:
                return False
            if pushed_year <= 2021:
                return True
        year_str = str(item.get("year") or "").strip()
        if year_str.isdigit() and int(year_str) <= 2021:
            return True
        return False

    @staticmethod
    def _render_lazy_video_embed(video_id: str, title: str) -> str:
        """Render a privacy-enhanced click-to-play YouTube thumbnail card with zero eager iframes."""
        esc_title = html.escape(title, quote=True)
        return (
            f'<div class="video-lazy-container" role="button" tabindex="0" '
            f'data-video-id="{video_id}" '
            f'data-video-url="https://www.youtube-nocookie.com/embed/{video_id}" '
            f'style="position: relative; width: 720px; max-width: 100%; aspect-ratio: 16/9; background: #000; border-radius: 8px; overflow: hidden; cursor: pointer; border: 1px solid var(--md-typeset-table-color);">'
            f'<img src="https://img.youtube.com/vi/{video_id}/hqdefault.jpg" alt="{esc_title}" '
            f'width="720" height="405" loading="lazy" decoding="async" class="video-lazy-thumbnail" '
            f'style="width: 100%; height: 100%; object-fit: cover; opacity: 0.85; transition: opacity 0.3s, transform 0.3s;" />'
            f'<div class="video-lazy-play-btn" style="position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 68px; height: 48px; background: rgba(0, 0, 0, 0.72); border-radius: 12px; display: flex; align-items: center; justify-content: center; transition: all 0.3s ease;">'
            f'<svg viewBox="0 0 24 24" style="width: 30px; height: 30px; fill: #fff;"><path d="M8 5v14l11-7z"/></svg>'
            f'</div></div>'
        )

    async def _render_single_link(self, l: Dict, is_intro: bool) -> str:
        md = ""
        is_gold = is_intro and (l.get("stars") or 0) >= 4
        display_url = self._clean_display_url(l.get('url', ''))
        title = nuclear_strip(str(l.get('title') or ''))
        if not title:
            url_str = display_url.rstrip('/')
            slug_part = url_str.split('/')[-1] if '/' in url_str else url_str
            slug_part = re.sub(r'\.(html?|md|php|aspx)$', '', slug_part, flags=re.IGNORECASE)
            title = slug_part.replace('-', ' ').replace('_', ' ').strip().title() or display_url
        if is_gold:
            img = f"    ![Preview]({l.get('social_preview_url')})\n" if l.get('social_preview_url') else ""
            md += f"??? note \"{title}\"\n{img}    **[Access Resource]({display_url})** {'🌟'*min(max(int(l.get('stars', 4) or 0), 0), 5)} | Level: {l.get('complexity', 'Beginner')}\n    \n    {l.get('ai_summary', l.get('description', ''))}\n\n"
        else:
            year = l.get('year')
            year_str = str(year).strip() if year is not None else ""
            year_prefix = f"**({year_str})** " if year_str and year_str.lower() not in ('n/a', 'none', 'null', 'unknown', '') else ""
            gh_stars_fmt = self._format_gh_stars(l.get('gh_stars'))
            gh_info = f" <span class='md-tag md-tag--info'>⭐ {gh_stars_fmt}</span>" if gh_stars_fmt else ""

            # Verified GitHub push freshness pulse (replaces synthetic hash sparkline)
            push_badge = ""
            gh_pushed = str(l.get("gh_pushed") or "").strip()
            if len(gh_pushed) >= 7 and gh_pushed[:4].isdigit() and gh_pushed[4] == "-":
                pushed_year = int(gh_pushed[:4])
                pushed_date = gh_pushed[:10]
                if pushed_year >= 2025:
                    push_badge = f" <span class='md-tag md-tag--success' title='Last GitHub push: {pushed_date}'>🟢 {gh_pushed[:7]}</span>"
                elif pushed_year >= 2023:
                    push_badge = f" <span class='md-tag md-tag--info' title='Last GitHub push: {pushed_date}'>🕒 {gh_pushed[:4]}</span>"

            # Inline Trust Badges: CNCF Maturity & Verified OSS License
            cncf_status = str(l.get("cncf_status") or "").strip().lower()
            existing_tags_upper = {str(t).upper() for t in (l.get("tags") or [])}
            cncf_tag = ""
            if cncf_status in ("graduated", "incubating", "sandbox"):
                cncf_label = f"[CNCF {cncf_status.upper()}]"
                if cncf_label not in existing_tags_upper:
                    cncf_color = {"graduated": "success", "incubating": "primary", "sandbox": "info"}[cncf_status]
                    cncf_tag = f" <span class='md-tag md-tag--{cncf_color}'>{cncf_label}</span>"

            lic_raw = str(l.get("gh_license") or "").strip()
            lic_tag = ""
            if lic_raw and lic_raw.upper() not in ("N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN", "OTHER"):
                lic_upper = lic_raw.upper()
                if any(tok in lic_upper for tok in ("BSL", "BUSL", "SSPL", "ELV2", "AGPL")):
                    lic_tag = f" <span class='md-tag md-tag--critical' title='Restrictive or strong-copyleft license'>⚖️ {lic_raw}</span>"
                else:
                    lic_tag = f" <span class='md-tag md-tag--info' title='Open-source license'>⚖️ {lic_raw}</span>"
            
            icon = " 🎥" if l.get("is_video") else ""
            watch_btn = ""
            prov_badge = ""
            disp_low = display_url.lower()
            if "youtube.com/" in disp_low or "youtu.be/" in disp_low:
                yt_embed = to_embed_url(display_url)
                yt_vid = extract_youtube_id(yt_embed)
                yt_plist = extract_playlist_id(display_url)
                if yt_vid or yt_plist:
                    is_plist_only = bool(yt_plist and not yt_vid)
                    icon = " 📚" if is_plist_only else " 🎥"
                    prov_key, _ = classify_video_provenance(display_url, l)
                    if prov_key == "nubenetes":
                        prov_badge = " <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span>"
                    elif prov_key == "vendor":
                        prov_badge = " <span class='md-tag md-tag--primary'>[🎓 OFFICIAL VIDEO]</span>"
                    play_url = f"https://www.youtube-nocookie.com/embed/videoseries?list={yt_plist}" if is_plist_only else yt_embed
                    is_sh_flag = "1" if (yt_vid and is_short_video(display_url, l)) else "0"
                    btn_label = "▶ Playlist" if is_plist_only else ("▶ Short" if is_sh_flag == "1" else "▶ Watch")
                    watch_btn = (
                        f" <button type='button' class='v2-inline-watch' "
                        f"data-yt-embed='{html.escape(play_url, quote=True)}' "
                        f"data-yt-raw='{html.escape(display_url, quote=True)}' "
                        f"data-yt-short='{is_sh_flag}' "
                        f"data-yt-title='{html.escape(title, quote=True)}'>{btn_label}</button>"
                    )
            human_lang_tag = self._normalize_human_language_tag(l.get("language"))
            lang_tag = f" <span class='md-tag md-tag--warning'>{human_lang_tag}</span>" if human_lang_tag else ""
            comp = str(l.get("complexity") or "Intermediate").strip()
            level_tag = f" <span class='md-tag md-tag--critical'>[{comp.upper()} LEVEL]</span>" if comp.lower() in ["architect", "advanced"] else ""
            res_type = str(l.get("resource_type") or "Reference").strip()
            type_tag = ""
            if res_type.lower() in ["case study", "guide", "documentation"]:
                if f"[{res_type.upper()}]" not in l.get("tags", []):
                    type_tag = f" <span class='md-tag md-tag--primary'>[{res_type.upper()}]</span>"
            rich = "".join([f" <small>by **{l['author']}**</small>" if l.get("author") else "", f" <span class='md-tag md-tag--info'>⏱️ {l['duration']}</span>" if l.get("duration") else "", f" <span class='md-tag md-tag--info'>📖 {l['reading_time']}</span>" if l.get("reading_time") else ""])

            # Cap visible inline taxonomy badges to 3 high-signal pills; keep the rest
            # hidden in DOM so client-side faceted search (v2_filter.js) still indexes 100%.
            sorted_tags = self._sort_tags_for_display(l.get("tags", ["[COMMUNITY-TOOL]"]))
            tag_html = ""
            for t_idx, tag in enumerate(sorted_tags):
                if t_idx >= 3:
                    tag_html += f" <span class='md-tag v2-tag-hidden' hidden>{tag}</span>"
                    continue
                if tag in ["[DE FACTO STANDARD]", "[ENTERPRISE-STABLE]"]:
                    color = "success"
                elif tag == "[EMERGING]":
                    color = "warning"
                elif tag == "[LEGACY]":
                    color = "critical"
                elif tag in ["[GUIDE]", "[CASE STUDY]"]:
                    color = "secondary"
                elif tag == "[COMMUNITY-TOOL]":
                    color = "info"
                else:
                    color = "primary"
                tag_html += f" <span class='md-tag md-tag--{color}'>{tag}</span>"
            
            # Apply Visual Highlighting based on stars
            raw_stars = min(max(int(l.get('stars') or 0), 0), 5)
            link_content = title
            if raw_stars >= 5:
                link_content = f"=={link_content}=="
            elif raw_stars >= 4:
                link_content = f"**{link_content}**"
            
            md += f"  - {year_prefix}[{link_content}]({display_url}){icon}{watch_btn}{prov_badge}{gh_info}{push_badge}{cncf_tag}{lic_tag}{lang_tag}{level_tag}{type_tag}{rich} {'🌟'*raw_stars}{tag_html}"

            # Layer 2: High-Density Technical Summary (Always Visible Inline)
            summary = l.get('ai_summary', l.get('description', '')) or ''
            if "A curated technical resource and architectural guide covering " in summary:
                desc_clean = re.sub(r'^[\s\-–—:🌟⭐]+', '', str(l.get('description') or '')).strip()
                if desc_clean and len(desc_clean) > 10:
                    summary = desc_clean
                else:
                    sec_label = l.get('v1_section') or 'General Reference'
                    summary = f"Technical documentation and implementation reference for {title} ({sec_label})."
            if summary:
                summary_clean = re.sub(r'(?<!`)(\b[a-zA-Z0-9_-]+-\*)(?!`)', r'`\1`', summary.strip())
                # Use a separator and append summary directly to the same line
                md += f" — {summary_clean}\n"
            else:
                md += "\n"
        return md


    def _render_compact_tag_link(self, l: Dict) -> str:
        orig_file = os.path.basename(str(l.get("original_file", "") or ""))
        if orig_file.endswith(".md"):
            orig_slug = orig_file[:-3]
            if orig_slug in self.redirect_only_merges:
                orig_file = self.redirect_only_merges[orig_slug] + ".md"
            elif orig_file == "uncategorized.md":
                v2_locs = [
                    os.path.basename(str(loc))
                    for loc in (l.get("v2_locations") or [])
                    if str(loc).endswith(".md") and os.path.basename(str(loc)) != "uncategorized.md"
                ]
                if v2_locs:
                    orig_file = v2_locs[0]
                else:
                    item_tags = set(l.get("tags") or [])
                    url_low = str(l.get("url") or "").lower()
                    if "[GPU]" in item_tags or "[MLOPS]" in item_tags:
                        orig_file = "mlops.md"
                    elif "cloud.google.com" in url_low:
                        orig_file = "GoogleCloudPlatform.md"
                    elif "[LLM]" in item_tags or "[AI]" in item_tags:
                        orig_file = "ai.md"
                    else:
                        orig_file = "devops.md"
        cat_link = ""
        if orig_file and orig_file != "uncategorized.md":
            cat_link = f" — *Go to [Section](./{orig_file})*"

        year = l.get("year")
        year_str = str(year).strip() if year is not None else ""
        year_prefix = f"**({year_str})** " if year_str and year_str.lower() not in ("n/a", "none", "null", "unknown", "") else ""

        raw_stars = min(max(int(l.get("stars") or 0), 0), 5)
        stars_str = f" {'🌟' * raw_stars}" if raw_stars > 0 else ""

        # Title formatting based on impact
        title = nuclear_strip(str(l.get("title") or ""))
        if not title:
            url_str = l.get("url", "").strip().rstrip("/")
            slug_part = url_str.split("/")[-1] if "/" in url_str else url_str
            title = slug_part.replace("-", " ").replace("_", " ").strip().title() or "Resource"
        link_content = title
        if raw_stars >= 5:
            link_content = f"=={link_content}=="
        elif raw_stars >= 4:
            link_content = f"**{link_content}**"

        # Build other tags compactly
        tag_html = ""
        for tag in l.get("tags", []):
            if tag in ["[DE FACTO STANDARD]", "[ENTERPRISE-STABLE]"]:
                color = "success"
            elif tag == "[EMERGING]":
                color = "warning"
            elif tag == "[LEGACY]":
                color = "critical"
            elif tag in ["[GUIDE]", "[CASE STUDY]"]:
                color = "secondary"
            elif tag == "[COMMUNITY-TOOL]":
                color = "info"
            else:
                color = "primary"
            tag_html += f" <span class='md-tag md-tag--{color}'>{tag}</span>"

        human_lang_tag = self._normalize_human_language_tag(l.get("language"))
        lang_tag = f" <span class='md-tag md-tag--warning'>{human_lang_tag}</span>" if human_lang_tag else ""

        display_url = self._clean_display_url(l['url'])
        return f"  - {year_prefix}[{link_content}]({display_url}){stars_str}{tag_html}{lang_tag}{cat_link}\n"



    def _generate_digest_pages(self):
        """Generate tech-digest.md and industry-digest.md from news_digest.json."""
        digest_path = "data/news_digest.json"
        if not os.path.exists(digest_path):
            log_event("[Digest] No digest data found, skipping page generation")
            return
        with open(digest_path, "r", encoding="utf-8") as f:
            digest_data = json.load(f)

        tech_cats = [
            "Kubernetes & Orchestration", "Containers & Runtime", "Networking & Service Mesh",
            "Architecture & Microservices", "Data, Messaging & Storage", "AI & Agents",
            "MLOps & Data Science", "Python, Java & Developer Ecosystem", "Linux & System Foundations",
            "Security & Compliance", "Infrastructure as Code", "CI/CD & GitOps",
            "Observability, SRE & Testing", "DevOps & Culture", "Platform Engineering & DevEx",
            "FinOps & Cloud Cost", "Certification & Training",
            "AWS", "Azure", "GCP, OCI & Others", "European Sovereign Cloud",
            "Neoclouds & GPU AI Clouds",
            "OpenShift / Red Hat", "Virtualization & Private Cloud"
        ]
        geo_cats = ["Americas", "Europe", "Spain", "Asia-Pacific"]
        period_labels = {"3_months": "Last 3 Months", "6_months": "Last 6 Months", "12_months": "Last 12 Months"}

        def render_digest_page(title, categories, digest_data, search_boost=1):
            md = f"---\nsearch:\n  boost: {search_boost}\n---\n\n"
            md += f"# {title}\n\n"
            md += "!!! tip \"Nubenetes Intelligence Digest\"\n"
            md += "    AI-curated ranking of the most impactful resources, updated monthly.\n\n"
            md += (
                '<div class="nb-digest-controls" markdown="0">\n'
                '  <div class="nb-hub-controls__top">\n'
                '    <div class="v2-search-wrapper">\n'
                '      <label for="nb-digest-search" class="visually-hidden">Search intelligence digest picks</label>\n'
                '      <input type="search" id="nb-digest-search" class="v2-search-input" placeholder="Search ranked picks, tools, categories, or architectural rationale..." autocomplete="off" />\n'
                '      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>\n'
                '      <button type="button" id="nb-digest-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>\n'
                '    </div>\n'
                '    <span class="nb-hub-status" role="status" aria-live="polite">Showing <strong id="nb-digest-visible">0</strong> of <strong id="nb-digest-total">0</strong> ranked picks</span>\n'
                '    <button type="button" id="nb-digest-reset" class="v2-reset-btn" hidden>Reset</button>\n'
                '  </div>\n'
                '  <div class="nb-digest-pills" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter digest picks by impact tier">\n'
                '    <button type="button" class="v2-pill active" data-digest-impact="all" aria-pressed="true"><span class="v2-pill-label">All Tiers</span><span class="v2-pill-count">0</span></button>\n'
                '    <button type="button" class="v2-pill" data-digest-impact="critical" aria-pressed="false"><span class="v2-pill-label">🔴 Critical</span><span class="v2-pill-count">0</span></button>\n'
                '    <button type="button" class="v2-pill" data-digest-impact="high" aria-pressed="false"><span class="v2-pill-label">🟡 High</span><span class="v2-pill-count">0</span></button>\n'
                '    <button type="button" class="v2-pill" data-digest-impact="medium" aria-pressed="false"><span class="v2-pill-label">🔵 Medium</span><span class="v2-pill-count">0</span></button>\n'
                '  </div>\n'
                '</div>\n\n'
                '<div id="nb-digest-empty" class="nb-hub-empty" hidden markdown="0">\n'
                '  <p>No ranked digest picks match the active search or impact tier.</p>\n'
                '  <button type="button" id="nb-digest-empty-reset" class="v2-reset-btn">Reset filters</button>\n'
                '</div>\n\n'
            )
            # Category-first layout: each category is a real H2 heading (at column 0)
            # so it appears exactly once in the MkDocs Material right-hand "On this page"
            # TOC, with the three time-windows as content tabs *inside* the category.
            # (The previous period-first layout nested categories as bold text inside
            # tabs, which produced no TOC entries and tripped MD023 on indented headings.)
            for cat in categories:
                # Skip categories with no ranked items in any time window.
                if not any(digest_data.get(pk, {}).get(cat) for pk in period_labels):
                    continue
                md += f"## {cat}\n\n"
                for period_key, period_label in period_labels.items():
                    items = digest_data.get(period_key, {}).get(cat, [])
                    if not items:
                        continue
                    md += f'=== "{period_label}"\n\n'
                    md += "    | Date | Resource | Impact | Why It Matters |\n"
                    md += "    | :--- | :--- | :---: | :--- |\n"
                    for item in items:
                        impact_badge = {"critical": "🔴", "high": "🟡", "medium": "🔵"}.get(item.get("impact", "medium"), "🔵")
                        t = nuclear_strip(str(item.get("title") or "")).replace("|", r"\|")
                        if not t:
                            u_str = str(item.get("url") or "").strip().rstrip("/")
                            slug_p = u_str.split("/")[-1] if "/" in u_str else u_str
                            t = slug_p.replace("-", " ").replace("_", " ").strip().title() or "Resource"
                        why = (item.get("why", "") or "").replace("|", "-").replace("\n", " ")
                        item_url = self._clean_display_url(str(item.get("url", "#")))
                        hub_slug, hub_title = self._resolve_v2_hub_for_item(item_url, cat)
                        hub_chip = f" · [📂 {hub_title}](/{hub_slug}/)" if hub_slug else ""
                        md += f'    | {item.get("date", "")} | [{t}]({item_url}){hub_chip} | {impact_badge} {item.get("impact", "medium")} | {why} |\n'
                    md += "\n"
                md += "\n"
            return md

        tech_md = render_digest_page("📊 Nubenetes Tech & Cloud Intelligence Digest", tech_cats, digest_data, search_boost=2)
        with open(os.path.join(V2_DIR, "tech-digest.md"), "w", encoding="utf-8") as f:
            f.write(tech_md)

        industry_md = render_digest_page("🌍 Nubenetes Industry & Geo Intelligence Digest", geo_cats, digest_data, search_boost=2)
        with open(os.path.join(V2_DIR, "industry-digest.md"), "w", encoding="utf-8") as f:
            f.write(industry_md)

        # Also refresh the "## Trending Now" section in v2-docs/index.md so standalone
        # digest runs (--digest-only) keep the homepage Trending Now cards in sync.
        index_path = os.path.join(V2_DIR, "index.md")
        if os.path.exists(index_path):
            try:
                with open(index_path, "r", encoding="utf-8") as f:
                    idx_content = f.read()
                start_marker = "## Trending Now\n\n"
                if "\n<!-- VIDEO_SPOTLIGHT_START -->" in idx_content:
                    end_marker = "\n<!-- VIDEO_SPOTLIGHT_START -->"
                elif "\n## Foundations, Kubernetes and Multi-Cloud Security" in idx_content:
                    end_marker = "\n## Foundations, Kubernetes and Multi-Cloud Security"
                elif "\n## The DevOps Big Picture: From ls to kubectl" in idx_content:
                    end_marker = "\n## The DevOps Big Picture: From ls to kubectl"
                else:
                    end_marker = "\n## The Cloud Native Universe We Track"
                if start_marker in idx_content and end_marker in idx_content:
                    before, rest = idx_content.split(start_marker, 1)
                    _, after = rest.split(end_marker, 1)
                    pulse_md = self._build_trending_now_md()
                    new_idx_content = f"{before}{start_marker}{pulse_md}\n{end_marker}{after}"
                    with open(index_path, "w", encoding="utf-8") as f:
                        f.write(new_idx_content)
                    log_event("[Digest] Refreshed Trending Now section in v2-docs/index.md")
            except Exception as e:
                log_event(f"[WARN] Failed to update Trending Now in index.md: {str(e)[:100]}")

        log_event("[Digest] Generated tech-digest.md and industry-digest.md")

    def _build_trending_now_md(self) -> str:
        # 1. Build Trending Now from digest data, or fallback to star-based pulse
        digest_data = {}
        digest_path = "data/news_digest.json"
        if os.path.exists(digest_path):
            try:
                with open(digest_path, "r", encoding="utf-8") as df:
                    digest_data = json.load(df)
            except Exception:
                pass

        if digest_data and "3_months" in digest_data:
            # --- Trending v2: momentum-weighted, category-diverse selection ---
            # Score = impact_weight * recency_decay so the section actually rotates
            # with fresh items instead of pinning evergreen/foundational tools.
            # Anchor "now" to the digest's analysis timestamp (not wall-clock) so
            # identical digest input always renders identical cards — re-renders on
            # later days must not shuffle ages/NEW pills and churn the committed HTML.
            now = datetime.now(MADRID_TZ)
            try:
                raw_now = digest_data.get("_meta", {}).get("last_updated", "")
                if raw_now:
                    now = datetime.fromisoformat(raw_now)
            except Exception as e:
                log_event(f"[WARN] trending now-anchor: {str(e)[:100]}")
            impact_weight = {"critical": 1.0, "high": 0.66, "medium": 0.4}
            impact_icons = {"critical": "🔴", "high": "🟡", "medium": "🔵"}

            def _parse_day(s):
                try:
                    return datetime.fromisoformat(
                        str(s).replace("Z", "+00:00").split("T")[0]
                    ).date()
                except Exception:
                    return None

            def _clean_title(t):
                t = nuclear_strip(t).replace("**", "")
                t = re.sub(r'[🌟⭐]+', '', t).strip()
                # "github.com/owner/repo" -> "repo"
                if "github.com/" in t.lower():
                    t = t.rstrip("/").split("/")[-1]
                # "domain.tld: Real Name" -> "Real Name" (Gemini host-prefixed titles)
                m = re.match(r'^[\w.-]+\.[a-z]{2,}:\s*(.+)$', t, re.I)
                if m:
                    t = m.group(1)
                return t.strip()

            def _fmt_stars(n):
                if not n:
                    return ""
                if n >= 1000:
                    return f"{n / 1000:.1f}k★".replace(".0k", "k")
                return f"{n}★"

            def _latest_item_date(item):
                url = item.get("url")
                inv_meta = self.inventory.get(url) if isinstance(self.inventory, dict) and url else None
                cands = []
                raw_d = str(item.get("date") or "")[:10]
                if len(raw_d) == 10 and raw_d.startswith("20"):
                    cands.append(raw_d)
                if isinstance(inv_meta, dict):
                    for k in ("gh_pushed", "discovered_at"):
                        v = str(inv_meta.get(k) or "")[:10]
                        if len(v) == 10 and v.startswith("20"):
                            cands.append(v)
                return max(cands) if cands else (item.get("date") or "")

            def _select_lane(window_keys, count, exclude_urls, score_fn):
                if isinstance(window_keys, str):
                    window_keys = [window_keys]
                # Build a scored pool from up to 4 non-excluded items per category
                # across the requested window(s), then apply per-category diversity.
                pool = []
                seen_in_pool = set(exclude_urls)
                for w_key in window_keys:
                    for cat_name, items in digest_data.get(w_key, {}).items():
                        taken_for_cat = 0
                        for item in (items or []):
                            if not isinstance(item, dict):
                                continue
                            u = item.get("url")
                            if not u or u in seen_in_pool:
                                continue
                            fresh_date_str = _latest_item_date(item)
                            d = _parse_day(fresh_date_str)
                            age_days = max((now.date() - d).days, 0) if d else 999
                            enriched_item = {**item, "date": fresh_date_str, "digest_category": cat_name, "_age_days": age_days}
                            enriched_item["_score"] = score_fn(enriched_item, age_days)
                            pool.append(enriched_item)
                            seen_in_pool.add(u)
                            taken_for_cat += 1
                            if taken_for_cat >= 4:
                                break
                pool.sort(key=lambda x: x["_score"], reverse=True)
                # Diversity quota: at most one card per category first, then backfill.
                sel, used_cats, used = [], set(), set(exclude_urls)
                for it in pool:
                    if it["digest_category"] in used_cats or it.get("url") in used:
                        continue
                    sel.append(it)
                    used_cats.add(it["digest_category"])
                    used.add(it.get("url"))
                    if len(sel) >= count:
                        break
                if len(sel) < count:
                    for it in pool:
                        if it.get("url") in used:
                            continue
                        sel.append(it)
                        used.add(it.get("url"))
                        if len(sel) >= count:
                            break
                return sel

            def _render_cards(items, show_new=True, extra_from=None):
                cards_buf = ""
                for idx, item in enumerate(items):
                    extra_cls = " trending-card--extra" if extra_from is not None and idx >= extra_from else ""
                    impact = item.get("impact", "medium")
                    # Momentum: prefer real GitHub star count from the inventory join;
                    # fall back to the 1-5 Gemini impact score rendered as 🌟.
                    inv_meta = self.inventory.get(item.get("url")) if isinstance(self.inventory, dict) else None
                    gh_stars = inv_meta.get("gh_stars") if isinstance(inv_meta, dict) else None
                    metric = _fmt_stars(gh_stars)
                    if not metric:
                        score = min(max(int(item.get("stars") or 0), 0), 5)
                        metric = "🌟" * score if score else ""
                    meta = item.get("date", "")
                    if metric:
                        meta += f" · {metric}"
                    new_pill = ' <span class="trending-card__new">🆕 NEW</span>' if show_new and item.get("_age_days", 999) <= 7 else ""
                    why_text = str(item.get("why") or "").strip()
                    if why_text and why_text[-1] not in ".!?\"')":
                        full_ai = str((inv_meta or {}).get("ai_summary") or "").strip()
                        first_sent = re.split(r'(?<=[.!?])\s+', full_ai)[0].strip() if full_ai else ""
                        if first_sent and first_sent[-1] in ".!?":
                            why_text = first_sent
                        elif "." in why_text:
                            why_text = why_text.rsplit(".", 1)[0].strip() + "."
                        else:
                            why_text = why_text.rsplit(" ", 1)[0].rstrip(",;:-") + "."
                    cat_label = str(item.get("digest_category", "") or "")
                    item_url = self._clean_display_url(str(item.get("url", "#")))
                    hub_slug, _hub_title = self._resolve_v2_hub_for_item(item_url, cat_label)
                    cat_html = html.escape(cat_label)
                    if hub_slug:
                        cat_html = f'<a href="/{hub_slug}/">{cat_html} →</a>'
                    cards_buf += (
                        f'<div class="trending-card{extra_cls}">\n'
                        f'  <div class="trending-card__impact trending-card__impact--{impact}">{impact_icons.get(impact, "🔵")} {impact.upper()}{new_pill}</div>\n'
                        f'  <div class="trending-card__category">{cat_html}</div>\n'
                        f'  <div class="trending-card__title"><a href="{item_url}">{_clean_title(item.get("title", "Unknown"))}</a></div>\n'
                        f'  <div class="trending-card__meta">{meta}</div>\n'
                        f'  <div class="trending-card__why">{why_text}</div>\n'
                        f'</div>\n'
                    )
                return cards_buf

            def _render_lane(title_html, items, lane_id, visible, show_new=True):
                # Render a lane's grid; if it has more than `visible` cards, wrap the
                # overflow in a pure-CSS (checkbox-hack) "Show N more" disclosure so
                # the section stays dense without flooding the page. No JS required.
                collapsible = len(items) > visible
                grid = _render_cards(items, show_new=show_new, extra_from=visible if collapsible else None)
                if not collapsible:
                    return f'<div class="trending-lane">\n{title_html}\n<div class="trending-grid">\n{grid}</div>\n</div>\n'
                extra = len(items) - visible
                return (
                    f'<div class="trending-lane">\n{title_html}\n'
                    f'<input type="checkbox" id="{lane_id}" class="trending-toggle">\n'
                    f'<div class="trending-grid">\n{grid}</div>\n'
                    f'<label for="{lane_id}" class="trending-showmore">'
                    f'<span class="trending-showmore__more">▼ Show {extra} more</span>'
                    f'<span class="trending-showmore__less">▲ Show less</span></label>\n'
                    f'</div>\n'
                )

            # Proven-staying-power signal for lane 2: URLs that the digest ranks in
            # the top-2 of any category over the full 12-month window.
            twelve_mo_urls = {
                it.get("url")
                for items in digest_data.get("12_months", {}).values()
                for it in (items or [])
                if isinstance(it, dict)
            }

            def _impact(item):
                return impact_weight.get(item.get("impact", "medium"), 0.4)

            def _fresh_score(item, age_days):
                # Aggressive 21d half-life: surfaces the very newest high-impact items.
                recency = 0.5 ** (max(age_days, 0) / 21.0)
                return _impact(item) * (0.35 + 0.65 * recency)

            def _sustained_score(item, age_days):
                # "Rising this Quarter — Sustained Momentum":
                # Combines (1) Gemini impact tier, (2) multi-window persistence across
                # 6/12-month horizons, (3) live GitHub star/momentum velocity from
                # inventory.yaml, and (4) a 45-day quarter recency half-life so active
                # Q3/Q4 projects outrank dormant older entries.
                url = item.get("url")
                inv_meta = self.inventory.get(url) if isinstance(self.inventory, dict) and url else None
                gh_stars = (inv_meta.get("gh_stars") or 0) if isinstance(inv_meta, dict) else 0
                momentum = float(inv_meta.get("momentum_score") or 0.0) if isinstance(inv_meta, dict) else 0.0
                persistence = 1.0 if url in twelve_mo_urls else 0.8
                velocity_boost = 1.0 + (min(math.log10(max(gh_stars, 10)) / 10.0, 0.45) if gh_stars else 0.15) + (0.25 * momentum)
                quarter_decay = 0.5 ** (max(age_days, 0) / 45.0)
                return _impact(item) * persistence * velocity_boost * (0.25 + 0.75 * quarter_decay)

            # Lane 1: fresh momentum (3-month window). Pull a deep, category-diverse
            # set; the lane shows the first few and tucks the rest behind "Show more".
            top_items = _select_lane("3_months", 16, set(), _fresh_score)
            # Lane 2: sustained quarter momentum (merges 3_months and 6_months pools),
            # de-duplicated against lane 1 so both lanes are 100% distinct and current.
            rising_items = _select_lane(["3_months", "6_months"], 12, {it.get("url") for it in top_items}, _sustained_score)

            try:
                from datetime import datetime as _dt
                # Prefer _meta.last_updated (tracks actual Gemini analysis date)
                # over file mtime (which changes on every commit/render).
                raw_ts = digest_data.get("_meta", {}).get("last_updated", "")
                if raw_ts:
                    digest_updated = _dt.fromisoformat(raw_ts).strftime("%b %d, %Y")
                else:
                    digest_updated = _dt.fromtimestamp(
                        os.path.getmtime(digest_path)
                    ).strftime("%b %d, %Y")
            except Exception:
                digest_updated = ""
            updated_badge = f'<span class="trending-section__updated">Updated {digest_updated}</span>' if digest_updated else ""
            lane1_title = f'<div class="trending-section__title">🔥 Trending Now — Cloud Native Intelligence {updated_badge}</div>'
            cards_html = '<div class="trending-section">\n'
            cards_html += _render_lane(lane1_title, top_items, "trend-expand-now", 9, show_new=True)
            if rising_items:
                lane2_title = '<div class="trending-section__title trending-section__title--secondary">📈 Rising this Quarter — Sustained Momentum</div>'
                cards_html += _render_lane(lane2_title, rising_items, "trend-expand-rising", 6, show_new=False)
            cards_html += '<div class="digest-links">\n'
            cards_html += '  <a href="/tech-digest/" class="digest-link-card">📊 Full Tech & Cloud Digest →</a>\n'
            cards_html += '  <a href="/industry-digest/" class="digest-link-card">🌍 Industry & Geo Digest →</a>\n'
            cards_html += '</div>\n</div>\n'
            pulse_md = cards_html
        else:
            trending_pool = sorted([dict(meta, url=url) for url, meta in self.inventory.items() if isinstance(meta, dict) and (meta.get("stars") or 0) >= 4], key=lambda x: (str(x.get("year", "0000")) if str(x.get("year", "")).isdigit() else "0000", -(x.get("stars") or 0)), reverse=True)
            pulse_md = "## The Agentic Pulse\n" + "\n".join([f"- **({l.get('year', 'N/A')})** [**=={nuclear_strip(l['title'])}==**]({l['url'].strip()}) {'🌟'*min(max(int(l.get('stars', 3) or 0), 0), 5)}" for l in trending_pool[:5]])
        return pulse_md

    async def _write_premium_files(self, data: Dict[str, Dict], mosaic_html: str, videos_html: str):
        pulse_md = self._build_trending_now_md()
        from src.v2_video_portal import build_video_spotlight_md
        video_spotlight_md = build_video_spotlight_md(self.inventory)
        video_spotlight_section = f"{video_spotlight_md}\n\n" if video_spotlight_md else ""
        from src.official_video_radar import build_official_radar_md
        official_radar_md = build_official_radar_md()
        official_radar_section = f"{official_radar_md}\n\n" if official_radar_md else ""
        
        # Calculate honest trust & coverage metrics for the index
        total_v1 = len([u for u, m in self.inventory.items() if not u.startswith("INTRO:") and isinstance(m, dict)])
        v2_links_all = [dict(meta, url=url) for url, meta in self.inventory.items() if isinstance(meta, dict) and meta.get("v2_locations")]
        total_v2 = len(v2_links_all)
        v2_efficiency = round((total_v2 / total_v1) * 100, 1) if total_v1 > 0 else 0
        verified_online = len([l for l in v2_links_all if l.get("status") == "online"])
        verified_pct = round((verified_online / total_v2) * 100, 1) if total_v2 > 0 else 0
        fresh_recent = len([
            l for l in v2_links_all
            if str(l.get("year") or "").strip() in ("2025", "2026")
            or str(l.get("gh_pushed") or "").strip()[:4] in ("2025", "2026")
        ])
        deep_ai = len([l for l in v2_links_all if not is_boilerplate_summary(l.get("ai_summary"))])
        deep_pct = round((deep_ai / total_v2) * 100, 1) if total_v2 > 0 else 0
        baseline_mapped = max(total_v2 - deep_ai, 0)
        cncf_tracked = len([l for l in v2_links_all if str(l.get("cncf_status") or "").lower() in ("graduated", "incubating", "sandbox")])

        # GitHub Metadata & License Coverage for index
        gh_links = [l for l in v2_links_all if "github.com" in str(l.get('url', ''))]
        total_gh = len(gh_links)
        gh_meta = len([l for l in gh_links if l.get('gh_stars') is not None])
        gh_coverage = round((gh_meta / total_gh) * 100, 1) if total_gh > 0 else 0
        gh_licensed = len([
            l for l in gh_links
            if str(l.get("gh_license") or "").strip().upper() not in ("", "N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN")
        ])

        coverage_info = (
            "\n??? info \"Knowledge Architecture, Trust Signals and AI Coverage Status\"\n"
            "    The Nubenetes Elite Portal operates on a transparent, verifiable dual-layer architecture:\n"
            "    1. **Deep AI-Synthesized Layer**: Resources with bespoke architectural summaries, trade-offs, and hierarchical indexing.\n"
            "    2. **Baseline-Mapped Layer**: Verified links mapped into the taxonomy and progressively upgraded during scheduled weekly AI sweeps.\n\n"
            "    **Verified Inventory & Trust Metrics:**\n"
            f"    - **V1 Base Archive**: {total_v1:,} total resources indexed since 2018.\n"
            f"    - **V2 Elite Selection**: {total_v2:,} curated references ({v2_efficiency}% density ratio).\n"
            f"    - **Verified Online Links**: {verified_online:,} / {total_v2:,} ({verified_pct}%)\n"
            f"    - **Fresh Ecosystem Signal (2025–2026)**: {fresh_recent:,} recently published or actively maintained resources.\n"
            f"    - **Deep AI Architectural Summaries**: {deep_ai:,} / {total_v2:,} ({deep_pct}%) *(+{baseline_mapped:,} baseline-mapped entries queued for progressive refresh)*\n"
            f"    - **GitHub Metadata & SPDX Licenses**: {gh_meta:,} / {total_gh:,} ({gh_coverage}%) repositories tracked ({gh_licensed:,} with verified open-source licenses)\n"
            f"    - **CNCF Landscape Projects Tracked**: {cncf_tracked} projects (Graduated, Incubating, Sandbox)\n"
            "    - **OKF v0.3 & AI Endpoints**: [`/llms.txt`](/llms.txt) · [`/llms-full.txt`](/llms-full.txt) · [`/api/index.json`](/api/index.json) · [`/api/blueprints.json`](/api/blueprints.json)\n"
        )

        # Label Heatmap for the index: identical tag aggregation to the Tags page
        # (deterministic slugs), but each label deep-links across to /tags/#slug.
        heat_sorted, heat_meta, _ = self._aggregate_tags(data)
        index_heatmap = self._render_tag_heatmap(
            heat_sorted, heat_meta, href_base="/tags/",
            intro=(
                "Every technical label across Nubenetes, sized by how many "
                "resources carry it. Click any label to open it on the "
                "[Technical Tags](/tags/) page."
            ),
        )

        index_md = (
            "---\n"
            "type: portal-index\n"
            "okf_version: \"0.3\"\n"
            "name: \"Nubenetes V2 Elite Portal — Awesome Kubernetes & Cloud Native AI\"\n"
            "trust: verified\n"
            "freshness: active\n"
            "description: \"AI-curated, high-density Cloud Native & Kubernetes portal: Enterprise AI, MCP, RAG & OKF, OpenShift 5, eBPF, GitOps, and verified CNCF architectures.\"\n"
            "---\n"
            "# Nubenetes Elite Portal (V2) | Awesome Kubernetes & Cloud [![Awesome](https://cdn.jsdelivr.net/gh/sindresorhus/awesome@d7305f38d29fed78fa85652e3a63e154dd8e8829/media/badge.svg)](https://github.com/sindresorhus/awesome)\n\n"
            "!!! tip \"Nubenetes V2 Elite Portal: AI-Curated & High-Density\"\n"
            "    You are browsing the AI-Curated V2 Elite Edition of Nubenetes. Looking for the complete historical archive? Explore the [**V1 Historical Archive**](/v1/).\n\n"
            "<center markdown=\"1\">\n"
            "<div class=\"hero-showcase-wrapper\">\n"
            "  <a href=\"https://www.cncf.io/certification/software-conformance\" class=\"hero-showcase-link\">\n"
            "    <picture>\n"
            "      <source srcset=\"/images/container_with_cars_v2.avif\" type=\"image/avif\" />\n"
            "      <source srcset=\"/images/container_with_cars_v2.webp\" type=\"image/webp\" />\n"
            "      <img src=\"/images/container_with_cars_v2.png\" alt=\"CNCF Conformance and Portable Cloud Native Workloads\" class=\"hero-showcase-image\" width=\"2200\" height=\"728\" fetchpriority=\"high\" />\n"
            "    </picture>\n"
            "    <div class=\"hero-showcase-footer\">\n"
            "      <span class=\"hero-showcase-badge\">CNCF Conformance</span>\n"
            "      <span class=\"hero-showcase-caption\">Standardized conformance guarantees seamless workload portability across the Cloud Native landscape.</span>\n"
            "    </div>\n"
            "  </a>\n"
            "</div>\n"
            "</center>\n\n"
            "<div class=\"quote-card-container\">\n"
            "  <a href=\"https://en.wikipedia.org/wiki/Horatio_Nelson_Jackson\" class=\"quote-card-link\">\n"
            "    <div class=\"quote-card\">\n"
            "      <div class=\"quote-card-text\">\"I do not believe you can do today's job with yesterday's methods and be in business tomorrow\"</div>\n"
            "      <div class=\"quote-card-author\">Horatio Nelson Jackson</div>\n"
            "    </div>\n"
            "  </a>\n"
            "</div>\n\n"
            "## Explore the Ecosystem\n\n"
            "<div class=\"hero-badge-row\">\n"
            "  <a href=\"/kubernetes/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--cyan\">\n"
            "      <img src=\"/images/kubernetes_logo.png\" alt=\"Kubernetes\"/>\n"
            "      <div class=\"hero-badge-title\">Ecosystem Core</div>\n"
            "      <div class=\"hero-badge-subtitle\">Explore Kubernetes</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/enterprise-ai-platforms/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--teal\">\n"
            "      <div class=\"hero-badge-icon\">☁️</div>\n"
            "      <div class=\"hero-badge-title\">Enterprise AI</div>\n"
            "      <div class=\"hero-badge-subtitle\">Foundry · Bedrock · Vertex</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/ai-engineering/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--purple\">\n"
            "      <div class=\"hero-badge-icon\">🧭</div>\n"
            "      <div class=\"hero-badge-title\">AI Engineering</div>\n"
            "      <div class=\"hero-badge-subtitle\">2026 Skills · Roadmap · Evals</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/eu-sovereign-cloud/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--indigo\">\n"
            "      <div class=\"hero-badge-icon\">🇪🇺</div>\n"
            "      <div class=\"hero-badge-title\">EU Sovereign Cloud</div>\n"
            "      <div class=\"hero-badge-subtitle\">DE · FR · ES · IT · NL · CH · UK</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/neoclouds/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--cyan\">\n"
            "      <div class=\"hero-badge-icon\">⚡</div>\n"
            "      <div class=\"hero-badge-title\">Neoclouds &amp; GPU AI</div>\n"
            "      <div class=\"hero-badge-subtitle\">EU · US · APAC · MENA · TCO</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/ai-agents-mcp/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--purple\">\n"
            "      <img src=\"/images/ai_agents_logo.png\" alt=\"AI & MCP Agents\"/>\n"
            "      <div class=\"hero-badge-title\">AI & MCP Agents</div>\n"
            "      <div class=\"hero-badge-subtitle\">Agentic Ecosystem</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/tech-digest/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--amber\">\n"
            "      <div class=\"hero-badge-icon\">📊</div>\n"
            "      <div class=\"hero-badge-title\">Intelligence Digest</div>\n"
            "      <div class=\"hero-badge-subtitle\">Top picks · 3/6/12 months</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/videos/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--pink\">\n"
            "      <img src=\"/images/video_hub_logo.png\" alt=\"Agentic Video Hub\"/>\n"
            "      <div class=\"hero-badge-title\">Agentic Video Hub</div>\n"
            "      <div class=\"hero-badge-subtitle\">Architect Video Library</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/blueprints/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--cyan\">\n"
            "      <div class=\"hero-badge-icon\">📐</div>\n"
            "      <div class=\"hero-badge-title\">{{BP_TOTAL}} Blueprints</div>\n"
            "      <div class=\"hero-badge-subtitle\">Vector SVG Gallery</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/topic-map/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--indigo\">\n"
            "      <div class=\"hero-badge-icon\">🗺️</div>\n"
            "      <div class=\"hero-badge-title\">Topic Map</div>\n"
            "      <div class=\"hero-badge-subtitle\">All Categories · Directory</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/introduction/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--teal\">\n"
            "      <img src=\"/images/hero-car.png\" alt=\"Nubenetes Car\"/>\n"
            "      <div class=\"hero-badge-title\">Get Started</div>\n"
            "      <div class=\"hero-badge-subtitle\">Introduction Guide</div>\n"
            "    </div>\n"
            "  </a>\n"
            "  <a href=\"/other-awesome-lists/\" style=\"text-decoration: none; color: inherit; display: block;\">\n"
            "    <div class=\"hero-badge-card hero-badge-card--gold\">\n"
            "      <img src=\"/images/awesome-lists-cover.svg\" alt=\"Awesome Lists\"/>\n"
            "      <div class=\"hero-badge-title\">Awesome Lists</div>\n"
            "      <div class=\"hero-badge-subtitle\">Curated awesome-* directory</div>\n"
            "    </div>\n"
            "  </a>\n"
            "</div>\n\n"
            "!!! abstract \"The High-Density Vision\"\n"
            "    The V2 Edition is a curated, high-density version of the Nubenetes archive. Using **Agentic AI Orchestration**, "
            "the system selects only the most relevant, stable, and impactful resources for the modern Cloud Native ecosystem (2026 and beyond).\n\n"
            "<section class=\"nb-premise-2030\" aria-labelledby=\"nb-premise-2030-heading\" markdown=\"0\">\n"
            "  <div class=\"nb-premise-2030__header\">\n"
            "    <span class=\"nb-premise-2030__kicker\">Nubenetes 2027–2030 Strategic Premise</span>\n"
            "    <h2 id=\"nb-premise-2030-heading\" class=\"nb-premise-2030__title\">Generic DevOps Is Splitting Into Four Lanes — Master Two Max, or Fade Into Noise.</h2>\n"
            "    <p class=\"nb-premise-2030__lead\">In 2027, generalist DevOps stops being one job. Autonomous agents, declarative control planes, and policy-as-code split Cloud-Native engineering into four distinct disciplines — and teams hire for one or two of them. <strong>Nubenetes is organized around this exact shift:</strong> go deep in <strong>one primary lane</strong> and stay solid in <strong>one adjacent multiplier</strong>.</p>\n"
            "  </div>\n"
            "  <div class=\"nb-premise-2030__grid\">\n"
            "    <article class=\"nb-premise-lane nb-premise-lane--cyan\">\n"
            "      <h3 class=\"nb-premise-lane__title\"><span class=\"nb-premise-lane__num\">01</span>AI-Native DevOps</h3>\n"
            "      <p class=\"nb-premise-lane__desc\">Governed AI agents and MCP servers execute deploys, rollbacks, and drift remediation you once scripted by hand. Humans set their guardrails — harness design, eval gates, and keyless OIDC limits — and verify high-risk changes.</p>\n"
            "      <footer class=\"nb-premise-lane__links\"><a href=\"/cicd/\">CI/CD →</a><a href=\"/ai-agents-mcp/\">AI &amp; MCP →</a><a href=\"/gitops/\">GitOps →</a></footer>\n"
            "    </article>\n"
            "    <article class=\"nb-premise-lane nb-premise-lane--teal\">\n"
            "      <h3 class=\"nb-premise-lane__title\"><span class=\"nb-premise-lane__num\">02</span>Platform Engineering</h3>\n"
            "      <p class=\"nb-premise-lane__desc\">Build self-service Internal Developer Platforms and paved-road Golden Paths so product teams ship on Kubernetes, GPUs, and cloud infra as an API — without waiting on a ticket or reinventing YAML.</p>\n"
            "      <footer class=\"nb-premise-lane__links\"><a href=\"/developerportals/\">IDP →</a><a href=\"/crossplane/\">Crossplane →</a><a href=\"/iac/\">IaC →</a></footer>\n"
            "    </article>\n"
            "    <article class=\"nb-premise-lane nb-premise-lane--amber\">\n"
            "      <h3 class=\"nb-premise-lane__title\"><span class=\"nb-premise-lane__num\">03</span>SRE &amp; Security-as-Code</h3>\n"
            "      <p class=\"nb-premise-lane__desc\">Reliability, security, and compliance-as-code converge into one job owned by one team: SLO error budgets, eBPF and OTel FinOps, governed AIOps SRE agents, CEL/Kyverno enforcement, SLSA L3, and DORA resilience.</p>\n"
            "      <footer class=\"nb-premise-lane__links\"><a href=\"/sre/\">SRE →</a><a href=\"/securityascode/\">Policy →</a><a href=\"/monitoring/\">OTel →</a></footer>\n"
            "    </article>\n"
            "    <article class=\"nb-premise-lane nb-premise-lane--indigo\">\n"
            "      <h3 class=\"nb-premise-lane__title\"><span class=\"nb-premise-lane__num\">04</span>Architect &amp; Leadership</h3>\n"
            "      <p class=\"nb-premise-lane__desc\">Step above individual YAML manifests to own multi-cloud, EU Sovereign and Neocloud strategy, Euro (€) unit economics, regulatory risk, ADRs, and high-agency Team Topologies.</p>\n"
            "      <footer class=\"nb-premise-lane__links\"><a href=\"/finops/\">FinOps (€) →</a><a href=\"/eu-sovereign-cloud/\">Sovereign →</a><a href=\"/ai-engineering/\">AI Eng →</a></footer>\n"
            "    </article>\n"
            "  </div>\n"
            "  <div class=\"nb-premise-2030__rule\">\n"
            "    <p class=\"nb-premise-2030__rule-text\"><strong>The Two-Lane Mastery Rule:</strong> Go deep in <strong>one primary lane</strong> and stay solid in <strong>a second</strong> (<code>2 lanes max</code>). Chasing zero lanes gets automated; trying to cover all four is how you end up covering none.</p>\n"
            "    <div class=\"nb-premise-2030__actions\">\n"
            "      <a href=\"#devops-2030-strategic-blueprint-the-four-specialization-lanes-and-the-two-lane-mastery-rule\" class=\"nb-premise-2030__btn nb-premise-2030__btn--primary\">📐 Jump to Open 2030 Blueprint ↓</a>\n"
            "      <a href=\"/devops/#architectural-blueprint-devops-2030-the-four-specialization-lanes-and-the-two-lane-mastery-rule\" class=\"nb-premise-2030__btn\">📖 Deep Dive &amp; Charter YAML →</a>\n"
            "    </div>\n"
            "  </div>\n"
            "</section>\n\n"
            "<aside class=\"nb-cyber-spotlight\" aria-label=\"European and National DevSecOps Breach and Cyber Radar\" markdown=\"0\">\n"
            "  <div class=\"nb-cyber-spotlight__meta\">\n"
            "    <span class=\"nb-cyber-spotlight__badge\"><span aria-hidden=\"true\">🛡️</span> European &amp; National DevSecOps Breach Radar</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip\">1 Pan-EU + 8 Jurisdictions</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip\">NIS2 · GDPR · DORA · ENS</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip nb-cyber-spotlight__chip--mcp\"><span aria-hidden=\"true\">🔌</span> Native MCP: ES (brechas.es)</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip nb-cyber-spotlight__chip--ai\"><span aria-hidden=\"true\">🤖</span> llms.txt: UK</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip nb-cyber-spotlight__chip--feed\"><span aria-hidden=\"true\">📡</span> CSV/Atom/RSS: EU, FR, NL, CH, IT</span>\n"
            "    <span class=\"nb-cyber-spotlight__chip\"><span aria-hidden=\"true\">🔎</span> Web DB: NO, DE</span>\n"
            "  </div>\n"
            "  <p class=\"nb-cyber-spotlight__body\">"
            "Audit real-world enterprise &amp; public-sector data breaches, vendor blast radius, and enforcement across Europe. Each pill pairs the registry with its verified machine/AI interface — currently only "
            "<a href=\"https://brechas.es\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-spotlight__title\">brechas.es (Spain) ↗</a> "
            "exposes a native zero-auth remote MCP server, while "
            "<a href=\"https://ukdatabreachtracker.co.uk/llms.txt\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-spotlight__title\">UK Data Breach Tracker ↗</a> "
            "ships <code>llms.txt</code> and five registries offer open CSV/Atom/RSS feeds."
            "</p>\n"
            "  <nav class=\"nb-cyber-spotlight__actions\" aria-label=\"European and national public breach registries\">\n"
            "    <span class=\"nb-cyber-pill nb-cyber-pill--eu\">"
            "<a href=\"https://eurepoc.eu\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Pan-European: EuRepoC daily open-access cyber incident &amp; critical infrastructure database\">🇪🇺 EU · EuRepoC ↗</a>"
            "<a href=\"https://eurepoc.eu/database/\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--feed\" aria-label=\"CSV·RSS datasets for EuRepoC (Pan-EU)\" title=\"Open CSV/XLSX datasets &amp; RSS feed (eurepoc.eu/feed/) — no native MCP server\">CSV·RSS</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill nb-cyber-pill--es\">"
            "<a href=\"https://brechas.es\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Spain: 576+ verified breaches, supply-chain exposure, JSON/RSS &amp; zero-auth MCP (midudev/brechas.es)\">🇪🇸 ES · brechas.es ↗</a>"
            "<a href=\"https://brechas.es/conectar/\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--mcp\" aria-label=\"MCP server guide for brechas.es (Spain)\" title=\"Connect AI assistants to brechas.es zero-auth Streamable HTTP MCP server (brechas.es/mcp) &amp; MIT GitHub repo\"><span aria-hidden=\"true\">🔌</span> MCP</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://bonjourlafuite.eu.org\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"France: 886+ documented corporate &amp; public data leaks with open Framagit source\">🇫🇷 FR · Bonjour la fuite ↗</a>"
            "<a href=\"https://bonjourlafuite.eu.org/feed.xml\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--feed\" aria-label=\"Atom feed for Bonjour la fuite (France)\" title=\"Open Atom/XML feed (bonjourlafuite.eu.org/feed.xml) — no native MCP server\">Atom</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://ukdatabreachtracker.co.uk\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"United Kingdom: Independent registry of confirmed UK breaches &amp; ICO enforcement\">🇬🇧 UK · Breach Tracker ↗</a>"
            "<a href=\"https://ukdatabreachtracker.co.uk/llms.txt\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--ai\" aria-label=\"llms.txt AI manifest for UK Data Breach Tracker\" title=\"Official llms.txt manifest for AI agents (+ RSS feed) — no native MCP server\"><span aria-hidden=\"true\">🤖</span> llms.txt</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://datalekt.nl\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Netherlands &amp; Benelux: Public registry and map of Dutch data leaks &amp; ransomware since 2016\">🇳🇱 NL · DataLekt ↗</a>"
            "<a href=\"https://datalekt.nl/feed/\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--feed\" aria-label=\"RSS feed for DataLekt (Netherlands)\" title=\"Open RSS feed (datalekt.nl/feed/) — no native MCP server\">RSS</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://swissthreatwatch.ch\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Switzerland &amp; DACH: Hourly-updated Swiss cyberattack, data breach &amp; cantonal incident register\">🇨🇭 CH · Threat Watch ↗</a>"
            "<a href=\"https://swissthreatwatch.ch/feed.xml\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--feed\" aria-label=\"RSS feed for Swiss Threat Watch (Switzerland)\" title=\"Open RSS feed (swissthreatwatch.ch/feed.xml) — no native MCP server\">RSS</a>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://www.cyberinfo.no\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Nordics: Zero-account Norwegian &amp; Nordic cyber incident database (Hendelsesdatabase) &amp; threat matrix\">🇳🇴 Nordics · Cyberinfo ↗</a>"
            "<span class=\"nb-cyber-pill__cap nb-cyber-pill__cap--web\" title=\"Interactive web database (no public MCP or RSS feed)\">Web DB</span>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://www.enforcementtracker.com\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Germany (Berlin): Searchable database of 3,470+ named GDPR breach &amp; Art. 32 security fines across Germany &amp; EEA\">🇩🇪 DE · GDPR Tracker ↗</a>"
            "<span class=\"nb-cyber-pill__cap nb-cyber-pill__cap--web\" title=\"Interactive searchable GDPR fine database (no public MCP or RSS feed)\">Web DB</span>"
            "</span>\n"
            "    <span class=\"nb-cyber-pill\">"
            "<a href=\"https://cert-agid.gov.it\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__main\" title=\"Italy: Official CERT-AGID public portal tracking active Italian data-theft, infostealer &amp; ransomware campaigns\">🇮🇹 IT · CERT-AGID ↗</a>"
            "<a href=\"https://cert-agid.gov.it/feed/\" target=\"_blank\" rel=\"noopener noreferrer\" class=\"nb-cyber-pill__cap nb-cyber-pill__cap--feed\" aria-label=\"RSS feed for CERT-AGID (Italy)\" title=\"Open official RSS feed (cert-agid.gov.it/feed/) — no native MCP server\">RSS</a>"
            "</span>\n"
            "    <a href=\"/eu-sovereign-cloud/#pan-european-cyber-and-breach-intelligence\" class=\"nb-cyber-spotlight__btn nb-cyber-spotlight__btn--hub\" title=\"Explore all European Sovereign Cloud &amp; national compliance hubs on Nubenetes\"><span aria-hidden=\"true\">🗺️</span> EU Hubs →</a>\n"
            "  </nav>\n"
            "</aside>\n\n"
            f"{coverage_info}\n\n"
            # Altitude fix: surface the fresh, dynamic Trending/Digest BEFORE the
            # signature YouTube mosaic (which now closes the page as a brand showcase).
            "## Trending Now\n\n"
            f"{pulse_md}\n\n"
            f"{video_spotlight_section}"
            f"{official_radar_section}"
            "## Visual Architecture Blueprints: Start Here and Track Guide\n\n"
            "Nubenetes curates **{{BP_TOTAL}} original, vendor-neutral visual architecture blueprints** organized across **8 balanced domain tracks** — "
            "showcasing **{{BP_HOMEPAGE_TOTAL}} homepage highlights** (**{{BP_OPEN}} flagship panoramas open by default**, **{{BP_FOLDED}} foundational track anchors folded on demand**) to keep the homepage fast and scannable. "
            "Instead of marketing slideware, every SVG distills real production trade-offs — CNCF project maturity, FinOps unit economics, Zero-Trust security boundaries, failure modes, and HTTP-200 verified official documentation — and links straight into a full category hub with YAML/CLI manifests, decision matrices, and V1 historical archives. "
            "Prefer a visual filterable catalog? Open the **[📐 Visual Architecture Blueprints Gallery](/blueprints/)** to filter all `{{BP_TOTAL}}` vector diagrams by Cloud, Role, or Track.\n\n"
            "1. **[Foundations, Kubernetes and Multi-Cloud Security](#foundations-kubernetes-and-multi-cloud-security)** (`{{BP_TRACK_1}}` blueprints) — Master the core DevOps-to-Kubernetes mental model and defense-in-depth security: Docker + K8s container lifecycle, **12 Core Primitives (v1.38 Stable)**, Kubernetes `v1.38` (*\"The Lotus of the Heart\"* — `69` enhancements, `DRA` MIG/capacity/fabric GA, Pod-level in-place resize GA, `Streaming Lists` `KEP-3157` GA, `WebSocket Streaming` `KEP-4006` GA, Alpha gang Deployments &amp; `Dynamic Containers` / `Dynamic Ephemeral Volumes`, `KEP-4960` / `KEP-3541`), 9-layer K8s defense-in-depth, **Zero-Trust PKI (`cert-manager` &amp; `SPIFFE/SPIRE`)**, **Active Directory vs. Microsoft Entra ID (`AD DS → Entra ID`, `Intune`/`Conditional Access`, `Cloud Auth` &amp; `Entra Joined`)**, **Entra Connect Sync vs. Entra Cloud Sync (`Multi-Agent HA`, `Disconnected Forests`, `SSPR Writeback`, `150K`/`50K` Limits &amp; Phased Migration)**, **Secretless Cross-Tenant Azure Auth (`UAMI` + `Multitenant App` + `Workload Identity Federation`)**, **Azure AuthN vs. AuthZ &amp; the Azure RBAC Triad (`WHO`/`WHAT`/`WHERE`, Control vs. Data Plane, `Managed Identity`/`OIDC` &amp; Least Privilege)**, **Microsoft-Managed Conditional Access (`Block High-Risk Service Principals`, `Report-only` → Auto-On Jan 21, 2027 &amp; Workload Identity Risk)**, **Microsoft CAF for AI Agents (`Azure Landing Zones`, `Agent 365`, `Defender`, `Entra Agent ID`, `Purview`, `Foundry`/`Foundry IQ` &amp; `5` Governance Pillars)**, and AWS/Azure/GCP 3-tier security isolation + **Azure PaaS/Private AKS Defense-in-Depth**.\n"
            "2. **[Autoscaling, Cloud Container Platforms and Kubernetes Networking](#autoscaling-cloud-container-platforms-and-kubernetes-networking)** (`{{BP_TRACK_2}}` blueprints) — Scale compute and traffic cleanly across clouds: `HPA`/`VPA`/`CA`, **Karpenter 6-step lifecycle**, **KEDA + Knative event-driven `0→N`**, VM-to-K8s FinOps thresholds, **Azure App Service vs. Container Apps vs. AKS (`AKS Automatic`, `KEDA` `0→N` &amp; FinOps workload split)**, **AKS Ephemeral OS Disks (`NvmeDisk`/`ResourceDisk`/`CacheDisk` vs. silent Managed fallback)**, shared multi-tenant AKS platforms, **Gold-Standard AWS EKS Auto Mode (`Karpenter`, `KEDA`, `Argo CD`, `LGTM/Alloy`, `RDS Proxy` &amp; `2027 Roadmap`)**, **Load Balancer vs. Reverse Proxy (`L4`/`L7` spread, TLS &amp; path routing, private backend isolation &amp; dual-role `NGINX`/`HAProxy`/`Envoy`/`Gateway API`)**, **CNI &amp; eBPF data planes (`Cilium`/`Calico`/`OVN-K8s`)**, **Azure AGC managed Gateway API on AKS**, and modern OpenShift 4.20 / Gateway API + Istio Ambient networking.\n"
            "3. **[Kubernetes Virtualization, Multi-Cluster, Storage and Resilience](#kubernetes-virtualization-multi-cluster-storage-and-resilience)** (`{{BP_TRACK_3}}` blueprints) — **GitOps + Cluster API (`CAPI`) + `RKE2` on-premises fleet factory**, Essential for hybrid, on-premises, EU sovereign, and VMware-exit architects: **`VMware vSphere 8 EOGS (Oct 11, 2027) &amp; OpenShift Virtualization Phased Migration Factory`**, **`vSphere 8.0 EOGS DHI Platform Comparison (VCF 9.x vs. Nutanix AHV vs. Proxmox VE)`**, **`Microsoft Mar 1, 2027 On-Prem Volume-Discount Removal &amp; FinOps TCO Playbook`**, **`Azure Feb 1, 2027 Price Changes (Legacy VMs ~+25%, 7-Region +8%–17% Hikes &amp; Reservation Exchange Limits)`**, `KubeVirt` vs. `KubeSwift`, `OpenShift Virtualization 5` vs. `SUSE Harvester (RKE2)` vs. `Talos`, **Multi-Tenancy &amp; Hosted Control Planes (`Capsule` vs. `vCluster` vs. `Kamaji` &amp; `HyperShift`)**, Cluster API multi-cloud/hosted control planes, `Rook-Ceph` vs. `Longhorn`/`OpenEBS`, **Azure Storage &amp; Top-to-Bottom Blob Hierarchy (`Block`/`Append`/`Page` Blobs, `Hot→Cool→Cold→Archive` FinOps, `Entra RBAC`, `Private Link` &amp; `ZRS`/`GZRS`/`WORM`)**, and `Velero`/`VolSync` EU DORA disaster recovery.\n"
            "4. **[AI Engineering, Agentic Architectures and RAG](#ai-engineering-agentic-architectures-and-rag)** (`{{BP_TRACK_4}}` blueprints) — Bridge 48 foundational AI concepts into production systems: 9-layer agentic design, Zero-Trust request paths, **Google Cloud Well-Architected Agentic AI Reliability (`5` principles: splitting monolithic agents, `ADK`/`A2A`/`MCP` &amp; SNAT bulkheads, cognitive + quota circuit breakers, `N=20` statistical evals, semantic `SLIs`/`SLOs` &amp; deterministic `FSM`/HITL boundaries)**, **Local-First &amp; P2P Control-Plane-Independent Agentic Reliability (`Trac AgentHub` fail-closed MCP staging/keychain/audit + `Intercom` signed `Hyperswarm` transport)**, **`Agent = Model + Harness` (`Microsoft Agent Framework`, Foundry Hosted Agents GA &amp; AKS)**, **Self-Hosted Multi-Agent Azure Landing Zone Assistant (`Supervisor + 3 Specialists`, `MAF`, Private `ACA`, Read-Only `Azure`/`GitHub MCP` &amp; `3` OIDC UAMIs)**, **Microsoft Foundry Prompt vs. Hosted Agents (`Configure` vs. `Containers/AKS`, `Entra Agent ID` &amp; `Logic Apps` boundary)**, **Microsoft Foundry Hosted Agents on BYO AKS (`Kata` microVMs, Private MCP, `AGT` + Egress Proxy &amp; Warm Pools)**, **Shared Business Context (`Azure Databricks Unity Ontology &amp; Metric Views`, `Fabric IQ`, `MCP` &amp; `Purview`)**, permission-aware RAG (`Foundry IQ`), **AWS Production RAG (`62% → 88%` hybrid retrieval evals, inline Bedrock Guardrails, doc ACLs &amp; immutable S3 audit logs)**, Google Cloud and Microsoft Foundry stacks, Kubeflow MCP v0.2, self-hosted K8s GPU inference (`vLLM`/`KServe`/`DRA`/`Kueue`), **NVIDIA Garak (`190+` LLM red-teaming probes for jailbreaks, prompt injection &amp; data leakage)**, **European Enterprise AI Data Sovereignty (`Licensing Tiers`, `SAP Joule`, `Traffic-Light Classification`, `CLOUD Act` &amp; `8 EU Country Compliance Frameworks`)**, and LLM Gateways.\n"
            "5. **[Infrastructure as Code, GitOps and Platform Engineering](#infrastructure-as-code-gitops-and-platform-engineering)** (`{{BP_TRACK_5}}` blueprints) — Build repeatable Internal Developer Platforms without Click-Ops: the live-validated GKE reference platform ([`jenkins-2026`](https://github.com/nubenetes/jenkins-2026)), **Self-Service Azure Platform Engineering Lab (`3` Golden Paths, `PLATFORM_READY` GitHub OIDC &amp; Two-Pass Verified Teardown)**, **Decoupled Dual-Pipeline Azure DevOps CI/CD (`Terraform` Infra + `NPM`/`NGINX` Linux VM)**, `Terraform/OpenTofu` vs. `Crossplane`/`Kro`, **AI-Authored IaC Comprehension &amp; Critique (`Bicep`, `Terraform`/`OpenTofu`, `Pulumi`/`CDK`, `Crossplane` &amp; `CloudFormation`)**, **Terraform/OpenTofu State Disaster Recovery (`terrafound` vs. `Terraformer`/`aztfexport`)**, `AVM` + AI-generated IaC governance + private Managed DevOps Pools, multi-region Azure `Simulated Stacks` (`terraform-azure-devops` `v1.8.14` + `v2.5.0-agentic` CAF/WAF Dec 2026 & Day-0-to-Decommission SRE blueprint), **GitHub Copilot App + Azure DevOps Repos (`Agent Merge`, signed-in user attribution &amp; ADO branch policy guardrails)**, Ansible, **Red Hat OpenShift GitOps 1.23 (GA `EKS`/`AKS`/`GKE` via OCI Helm, `Argo CD Agent`, `Argo CD 3.6` &amp; `OpenShift Lightspeed` TP)**, Argo CD v3.6 multi-org `repo-creds`, GitOps Secrets (`ESO`/`Sealed Secrets`/`SOPS`/`CSI`), Progressive Delivery (`Argo Rollouts` vs. `Flux + Flagger`), **Multi-Agent Read-Only GitOps Operations** (`7` agents, zero prod writes), **Kubernetes Policy-as-Code (`CEL`/`Kyverno`/`Gatekeeper`)**, and **Cloud Native Software Supply Chain Security (`SLSA L3`, `Syft`, `Trivy`, `Cosign`)**.\n"
            "6. **[Observability and AIOps](#observability-and-aiops)** (`{{BP_TRACK_6}}` blueprints) — Own your telemetry economics and cut observability ingest bills by `40–70%`: 7-pillar stacks (`Grafana 13.3.2 OSS` and `Datadog + Bits AI`), VS Code Copilot Azure Observability Skills, **Microsoft Azure SRE Agent (`3` operating patterns, `5` extension points, `allow`/`ask`/`deny` tool policies, retained operational memory &amp; Bicep IaC)**, **AWS Ops Agent (`Agent Spaces`, Mitigation Plans with rollback, Critical Paths, PrivateLink, Remote MCP/A2A, FinOps Specialist &amp; `€0.00` idle billing)**, **Google Cloud Gemini Cloud Assist (`Investigations`, Proactive Alert/Cost Agents, Two-Mode Identity, VPC-SC &amp; MCP Agents-as-Tools)**, two-tier OpenTelemetry Collector pipelines (`Agent DaemonSet → Gateway` Tail Sampling &amp; `eBPF`), **End-to-End Distributed Tracing Across Hybrid Azure Workloads (`W3C traceparent`, `OpenTelemetry`, `APIM → Functions → Service Bus → Logic Apps`, `Application Map` &amp; `< 2 min` RCA)**, regulated multi-account **Amazon EKS AIOps (`Amazon Bedrock AgentCore`, `7` specialist agents, `44` read-only tools, Hub-and-Spoke `AWS STS` boundaries)**, **AKS + Istio Upgrade 503 Outage RCA** (`PDB drain deadlocks, revision skew &amp; stale sidecar xDS routing`), **Cloud Native Chaos Engineering (`LitmusChaos` vs. `Chaos Mesh` vs. `AWS FIS` &amp; `Azure Chaos Studio`)**, and **Azure Availability Zone Down Drills (`Infrastructure Resiliency Manager` — managed fault injection, failover/reprotect, reverse failback &amp; Usage Plan governance)**.\n"
            "7. **[APIs, Messaging, Streaming and Enterprise Integration](#apis-messaging-streaming-and-enterprise-integration)** (`{{BP_TRACK_7}}` blueprints) — Engineer resilient data-in-motion and persistent backends: 8 software architecture patterns traced end-to-end, REST vs. Event-Driven &amp; Richardson HATEOAS, **`mTLS` Authentication With Azure Functions**, `Apache Kafka 4.x` vs. RabbitMQ/`Amazon SQS`/`Pulsar`/`NATS`/`Redis Streams` plus **Stateful `WebSocket`/`QUIC`/`MQTT` + In-Process Hash Tables &amp; `CSP` Coroutines**, TIBCO BWCE migration, Notification &amp; Service Bus Claim-Check patterns, CDC, `CloudNativePG` vs. Managed Cloud DBaaS, **Azure HorizonDB Unified Agentic PostgreSQL 17 (`DiskANN` + `BM25` + `Cohere-rerank-v4.0-fast`, `Apache AGE` Graph, `pg_durable` `azure_ai` Pipelines, Keyless `AIMM` &amp; `SECURITY DEFINER` Agent Roles)**, and **Cloud Data Platforms &amp; Open Lakehouse (`Databricks`, `Snowflake`, `Iceberg`/`Delta`/`Polaris`, `Fabric`/`BigQuery`/`Redshift` &amp; K8s `ClickHouse`/`Trino`/`DuckDB`)**.\n"
            "8. **[AI-Era Delivery, Methodologies and Engineering Roles](#ai-era-delivery-methodologies-and-engineering-roles)** (`{{BP_TRACK_8}}` blueprints) — Adapt engineering operating models and careers for `2026–2030`: **DevOps 2030 Strategic Premise: The 4 Specialization Lanes &amp; Two-Lane Mastery Rule** (unfolded flagship panorama), Post-Scrum / Kanban WIP / `AWS AI-DLC` / `AI Software Factories` + AI-PM 2027 capabilities, **From Agile SDLC to ADLC (`5-Level Progression`, `6→3` Phase Compression, `6-Stage Closed-Loop Artifact Chain` &amp; `Risk-Capped Level 4 vs. Level 5 Autonomy`)**, **Spec-Driven Development (`SDD` — `7`-Stage Pipeline, `GitHub Spec Kit`, `BMAD Method`, `OpenSpec` &amp; Anti-Drift Executable Contracts)**, **Self-Hosted AI Software Factory (`v1.1.0` on Kubernetes/OpenShift — Per-Epic Persistent Sandboxes, Shared PVC, `OpenShell` Default-Deny Egress, `Tekton` &amp; In-Cluster `vLLM`)**, **Software Engineer vs. AI Engineer &amp; DevOps/SRE (AI Platform &amp; AgentOps)** (unfolded deep analysis: pay curve, evals, guardrails, stack and no-PhD reality), AI Engineer vs. ML Engineer, **The MLOps Engineer &amp; Production MLOps/LLMOps Platform (`6-Layer Stack`, `Serving Matrix`, `Role Boundaries` &amp; `12-Month KPIs`)**, **Forward Deployed Engineering (`FDE`) &amp; AI-Assisted Field Workflows (`azure-fde`, `MCP`, upstream productization)**, **Human-in-the-Loop PR Review With GitHub Copilot CLI (`Agents Review First, Humans Verify Last` &amp; Microsoft Learn `Foundations of Agentic AI in GitHub`)**, **Git Workflow Discipline (`5` Common Mistakes, Atomic Commits, Rulesets, `--force-with-lease` &amp; `git reflog` Recovery)**, **Microsoft Engineering Productivity Ecosystem (`25+` Tools Across `8` SDLC Workflows, `Foundry`, `Azure SRE Agent` &amp; `Entra MCP Firewall`)**, **Beyond Culture Fit &amp; Anti-Echo-Chamber IT Hiring (`Culture Add`, `Dead Sea Effect`, `DORA Westrum` &amp; `Structured Work Samples`)**, and **Silent Engineering Attrition &amp; DevEx Retention (`Maker Flow`, `Autonomy`, `Anti-Micromanagement` &amp; `Zero Performance Punishment`)**.\n\n"
            "!!! tip \"Where to Start — 4 Recommended Role-Based Learning Paths\"\n"
            "    1. **Cloud Native &amp; Kubernetes Foundations (New to Platform or Full-Stack Refresher):** Start with the open **[DevOps 2030: 4 Specialization Lanes](#devops-2030-strategic-blueprint-the-four-specialization-lanes-and-the-two-lane-mastery-rule)** → **[DevOps Big Picture](#the-devops-big-picture-from-ls-to-kubectl)** → **[Docker + Kubernetes](#foundations-blueprint-docker-and-kubernetes-packaging-vs-orchestration)** → **[12 Core Primitives (v1.38)](#foundations-blueprint-breaking-down-kubernetes-v138-stable-the-12-core-primitives-and-modern-upgrades)** → **[Pod Lifecycle](#foundations-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination)** → **[HPA / VPA / Cluster Autoscaler](#kubernetes-autoscaling-blueprint-hpa-vs-vpa-vs-cluster-autoscaler)** → **[Kubernetes Security in 9 Layers](#kubernetes-security-in-9-layers-defense-in-depth-architecture)**.\n"
            "    2. **Platform Engineering, IaC &amp; GitOps Architect:** Start with the open **[Nubenetes GKE Reference Platform (`jenkins-2026`)](#nubenetes-reference-platform-jenkins-2026-full-lifecycle-gke-github-actions-iac-and-4-engine-gitops)** → **[Self-Service Azure Platform Engineering Lab](#self-service-azure-platform-engineering-lab-github-oidc-3-terraform-golden-paths-and-two-pass-verified-teardown)** → **[Terraform vs. Crossplane](#iac-provisioning-control-planes-compared-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso)** → **[GitOps Secrets (`ESO`/`SOPS`/`CSI`)](#gitops-secrets-management-compared-external-secrets-operator-vs-sealed-secrets-vs-sops-vs-secrets-store-csi)** → **[Argo Rollouts vs. Flagger](#progressive-delivery-and-gitops-engines-argo-cd-and-argo-rollouts-vs-flux-and-flagger)** → **[OpenTelemetry FinOps](#opentelemetry-collector-architecture-and-telemetry-finops-agent-vs-gateway-ebpf-and-tail-sampling)** → **[Gold-Standard AWS EKS Auto Mode](#aws-production-blueprint-gold-standard-eks-auto-mode-architecture-karpenter-keda-argo-cd-lgtm-and-2027-roadmap)**.\n"
            "    3. **AI Engineering &amp; Agentic Systems Architect:** Start with the open **[AI Engineering Big Picture](#the-ai-engineering-big-picture-from-prompts-to-mcp-agents)** → **[Software Engineer vs. AI Engineer](#career-and-architecture-blueprint-software-engineer-vs-ai-engineer-pay-work-evals-guardrails-and-stack)** → **[48-Concept AI Atlas](#ai-concept-atlas-48-ai-agnostic-concepts-across-8-regions-foundations-to-production)** → **[9-Layer Agentic Design](#production-agentic-ai-system-design-the-9-layer-blueprint)** → **[AI Inference &amp; GPU Serving on K8s](#ai-inference-serving-and-gpu-scheduling-on-kubernetes-vllm-kserve-dra-kueue-and-gateway-api)** → **[AI Gateways Compared](#ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy)**.\n"
            "    4. **Enterprise On-Prem, Sovereign &amp; VMware-Exit Architect:** Start in **Track 3** with **[Declarative On-Prem K8s Fleet (`GitOps + CAPI + RKE2`)](#declarative-on-premises-kubernetes-fleet-management-gitops-cluster-api-and-rke2-scaling-clusters-without-scaling-the-team)** → **[vSphere 8 EOGS (Oct 11, 2027) &amp; OpenShift Virtualization Migration Factory](#vmware-vsphere-8-eogs-oct-11-2027-and-enterprise-virtualization-migration-openshift-virtualization-vs-vcf-and-phased-mtv-factory)** → **[VCF 9.x vs. Nutanix AHV vs. Proxmox VE DHI Comparison](#vsphere-80-end-of-support-oct-2027-next-gen-dhi-platform-comparison-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve)** → **[Enterprise K8s Virtualization (`OCP 5` / `Harvester` / `Talos`)](#enterprise-kubernetes-virtualization-and-vmware-exit-platforms-openshift-virtualization-5-vs-suse-harvester-rke2-vs-talos-and-kubevirt)** → **[Cluster API Providers](#cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-capa-capz-capg-metal3-and-hosted-control-planes-kamaji-capk)** → **[Rook-Ceph vs. Longhorn](#container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating)** → **[Backup, DR &amp; EU DORA](#kubernetes-backup-disaster-recovery-and-multi-region-resilience-velero-volsync-and-dora-tiers)** → **[CloudNativePG vs. Managed DBaaS](#databases-on-kubernetes-vs-managed-dbaas-cloudnativepg-cncf-incubating-vs-rds-cloud-sql-and-azure-flexible-server)** → **[European AI Data Sovereignty](#sovereign-ai-governance-blueprint-where-your-data-goes-in-europe-ai-licensing-tiers-traffic-light-classification-and-country-compliance)**.\n\n"
            "    *3-Step Study Loop:* Scan the SVG topology (`30 sec`) → Check the trade-off matrix &amp; production pitfalls (`2 min`) → Adapt the placeholder YAML/CLI reference inside the linked V2 category hub (`5 min`).\n\n"
            "    *Navigation Tip:* Use the sticky **On this page** outline in the right sidebar to jump across the `{{BP_HOMEPAGE_TOTAL}}` homepage showcase blueprints without TOC clutter, expand any folded card inline, or open the **[📐 Visual Architecture Blueprints Gallery](/blueprints/)** to inspect any of the `{{BP_TOTAL}}` individual blueprints.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
                        "<summary class=\"devops-stack-summary\">🧭 Expand Quick Decision Matrix: Which Blueprint Solves Your Architecture Problem? (50 Real Scenarios)</summary>\n\n"
            "| Engineering Problem or Question | Start With These Blueprints | Core Architectural Takeaway |\n"
            "| :--- | :--- | :--- |\n"
            "| **Planning your 2027–2030 DevOps, Platform, SRE or Cloud Architect specialization** | **[DevOps 2030: 4 Specialization Lanes](#devops-2030-strategic-blueprint-the-four-specialization-lanes-and-the-two-lane-mastery-rule)** · **[Software Engineer vs. AI Engineer](#career-and-architecture-blueprint-software-engineer-vs-ai-engineer-pay-work-evals-guardrails-and-stack)** · **[The MLOps Engineer](#role-and-architecture-blueprint-the-mlops-engineer-and-production-mlops-and-llmops-platform)** | Anchor deeply in **1 primary + 1 adjacent lane (2 max)** across AI-Native DevOps, Platform Engineering, SRE and Security-as-Code, or Architect and Leadership — treat the rest as noise. |\n"
            "| **Pod failures, OOMKills, or `Pending` loops** | **[Pod Lifecycle](#foundations-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination)** · **[HPA/VPA/CA](#kubernetes-autoscaling-blueprint-hpa-vs-vpa-vs-cluster-autoscaler)** · **[KEDA 0→N](#event-driven-and-scale-to-zero-autoscaling-keda-vs-hpa-vs-vpa-vs-knative)** · **[Karpenter](#node-autoscaling-blueprint-how-karpenter-scales-kubernetes-nodes-6-step-lifecycle)** · **[Bedrock AgentCore EKS AIOps](#aiops-blueprint-regulated-amazon-eks-troubleshooting-with-amazon-bedrock-agentcore)** · **[Azure SRE Agent AIOps](#aiops-blueprint-microsoft-azure-sre-agent-for-autonomous-incident-triage-and-governed-cloud-operations)** · **[AWS Ops Agent AIOps](#aiops-blueprint-aws-ops-agent-for-autonomous-incident-response-and-governed-cloud-operations)** · **[GCP Gemini Cloud Assist](#aiops-blueprint-google-cloud-gemini-cloud-assist-for-multi-agent-investigations-and-proactive-operations)** · **[AKS + Istio 503 RCA](#incident-rca-blueprint-aks-and-istio-upgrade-503-outage-pdb-drain-deadlocks-and-stale-sidecar-routing)** | Pair HPA/KEDA (replicas) + Karpenter (nodes), isolate VPA off HPA CPU metrics, decode `Pending`/`CrashLoopBackOff` cascades, or cut multi-tool triage with governed Read/Review AgentCore, Azure SRE Agent, AWS Ops Agent &amp; Gemini Cloud Assist threads. |\n"
            "| **Exiting VMware / running VMs on K8s** | **[vSphere 8 EOGS (Oct 11, 2027) Migration Factory](#vmware-vsphere-8-eogs-oct-11-2027-and-enterprise-virtualization-migration-openshift-virtualization-vs-vcf-and-phased-mtv-factory)** · **[VCF 9.x vs. Nutanix AHV vs. Proxmox VE (DHI)](#vsphere-80-end-of-support-oct-2027-next-gen-dhi-platform-comparison-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve)** · **[KubeVirt vs. KubeSwift](#architecture-comparison-kubevirt-vs-kubeswift-for-enterprise-vms-kubernetes-on-kubernetes-and-ai-agent-sandboxes)** · **[OCP 5 / Harvester / Talos](#enterprise-kubernetes-virtualization-and-vmware-exit-platforms-openshift-virtualization-5-vs-suse-harvester-rke2-vs-talos-and-kubevirt)** | Lock exit vs. VCF 9.x renewal `12–18` months before **Oct 11, 2027**; match **storage architecture, SDN &amp; ops skills** across **VCF 9.x**, **Nutanix AHV (`Move`/`NKP`)**, **Proxmox VE**, and **KubeVirt / OCP 5**. |\n"
            "| **Rising observability / SaaS ingest bills** | **[OpenTelemetry Collector FinOps](#opentelemetry-collector-architecture-and-telemetry-finops-agent-vs-gateway-ebpf-and-tail-sampling)** | Separate `Agent` DaemonSets (`traceID` hashing) from `Gateway` Tail Sampling &amp; cardinality drops to cut bills `40–70%`. |\n"
            "| **Storing &amp; rotating secrets in GitOps** | **[GitOps Secrets Management](#gitops-secrets-management-compared-external-secrets-operator-vs-sealed-secrets-vs-sops-vs-secrets-store-csi)** | Replace static keys with OIDC Workload Identity first, then pick **ESO** (enterprise default), SOPS (bootstrap), or CSI `tmpfs`. |\n"
            "| **PostgreSQL on K8s vs. Managed RDS/SQL** | **[CloudNativePG vs. Managed DBaaS](#databases-on-kubernetes-vs-managed-dbaas-cloudnativepg-cncf-incubating-vs-rds-cloud-sql-and-azure-flexible-server)** | Pair CloudNativePG with `OpenEBS LocalPV` (avoid 9x Ceph/Longhorn amplification) for dense fleets; keep Tier-0 ledgers on Managed DBaaS. |\n"
            "| **Terraform/OpenTofu vs. Crossplane/Kro** | **[IaC Provisioning Control Planes](#iac-provisioning-control-planes-compared-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso)** · **[Simulated Stacks &amp; CAF/WAF `v2.5.0`](#real-world-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization)** · **[State Recovery (`terrafound`)](#terraform-and-opentofu-state-recovery-and-hcp-exit-terrafound-vs-terraformer-vs-aztfexport)** | Use Terraform/OpenTofu for Day-0 VPCs/clusters (or Day-0-to-Decommission CAF/WAF Azure Simulated Stacks without HCP lock-in), Crossplane/`Kro` for Day-2 IDP claims, and **`terrafound`** to rebuild lost AWS/HCP state read-only without running `apply`. |\n"
            "| **Canary / Blue-Green GitOps rollbacks** | **[Progressive Delivery: Argo vs. Flagger](#progressive-delivery-and-gitops-engines-argo-cd-and-argo-rollouts-vs-flux-and-flagger)** | Automate Gateway API weight shifting with Prometheus/OTel SLO gates via Argo Rollouts or non-invasive Flux Flagger. |\n"
            "| **Self-hosting LLMs on Kubernetes GPUs** | **[AI Inference &amp; GPU Scheduling](#ai-inference-serving-and-gpu-scheduling-on-kubernetes-vllm-kserve-dra-kueue-and-gateway-api)** · **[AI Gateways](#ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy)** · **[Kubernetes v1.38 for AI Agents &amp; Shared GPUs (`DRA` GA + `Dynamic Pods` Alpha)](#kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-partitioning-gang-scheduled-deployments-in-place-resize-and-dynamic-pods)** | Route by KV-cache prefix via Gateway API Inference Extension, queue with Kueue + `DRA` (`KEP-4815` / `5075` / `5007` GA in v1.38), and scale on `KV-Cache %` / `TTFT`. |\n"
            "| **EU DORA resilience &amp; ransomware DR** | **[Kubernetes Backup &amp; DR](#kubernetes-backup-disaster-recovery-and-multi-region-resilience-velero-volsync-and-dora-tiers)** · **[Chaos Engineering &amp; Resilience](#cloud-native-chaos-engineering-and-resilience-testing-litmuschaos-vs-chaos-mesh-vs-cloud)** · **[Azure AZ Down Drills (`IRM`)](#availability-zone-down-drills-on-azure-infrastructure-resiliency-manager-fault-injection-failover-and-failback)** · **[Rook-Ceph vs. Longhorn](#container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating)** | Never trust raw `etcd` alone: combine GitOps rehydration, cross-account **WORM** Velero/VolSync backups, automated abort-gated Chaos + Azure IRM Zone Down drills, and quarterly restore proof. |\n"
            "| **Dense multi-tenancy or KaaS control planes** | **[Multi-Tenancy: Capsule vs. vCluster vs. Kamaji](#kubernetes-multi-tenancy-and-hosted-control-planes-capsule-vs-vcluster-vs-kamaji-and-hypershift)** · **[Cluster API Providers](#cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-capa-capz-capg-metal3-and-hosted-control-planes-kamaji-capk)** · **[On-Prem Fleet Factory (`GitOps + CAPI + RKE2`)](#declarative-on-premises-kubernetes-fleet-management-gitops-cluster-api-and-rke2-scaling-clusters-without-scaling-the-team)** | Pick **Capsule** for shared namespaces, **vCluster** for self-service CRD sandboxes, and **Kamaji / HyperShift** (`Control-Plane-as-Pods`) to cut CP VM overhead `60–75%` across dedicated workers. |\n"
            "| **Zero-Trust CNI, PKI, Policy &amp; SLSA L3** | **[CNI &amp; eBPF (`Cilium`)](#kubernetes-cni-and-ebpf-data-planes-compared-cilium-vs-calico-vs-ovn-kubernetes-vs-cloud-cnis)** · **[Zero-Trust PKI (`cert-manager`/`SPIFFE`)](#zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire)** · **[Azure Defense-in-Depth (`App GW` / `Private AKS`)](#azure-defense-in-depth-security-checklist-app-gateway-waf-app-service-private-aks-and-private-data-tier)** · **[Azure Functions `mTLS`](#api-and-serverless-security-blueprint-mutual-tls-mtls-authentication-with-azure-functions)** · **[Policy-as-Code (`CEL`/`Kyverno`/`OPA`)](#kubernetes-policy-as-code-and-admission-control-native-cel-vs-kyverno-vs-opa-gatekeeper)** · **[SLSA L3 Supply Chain](#cloud-native-software-supply-chain-security-slsa-l3-syft-sbom-trivy-sigstore-cosign-and-kyverno)** | Replace `iptables` with **Cilium eBPF**, attest workloads via **SPIFFE/cert-manager OIDC**, lock down Azure PaaS/AKS/Functions (`WAF` + `mTLS` + `Private Link`), gate YAML via **Native CEL/Kyverno**, and enforce **Cosign `@sha256`** digests end-to-end. |\n"
            "| **AKS / Kubernetes Ingress &amp; Gateway API (Managed vs. In-Cluster)** | **[Azure AGC on AKS (Managed Gateway API)](#azure-application-gateway-for-containers-agc-on-aks-managed-gateway-api-data-plane-vs-agic-and-in-cluster-proxies)** · **[OpenShift 4.20, Unified FQDN &amp; Gateway API](#cloud-native-networking-and-data-plane-modernization-openshift-420-unified-fqdn-and-gateway-api)** · **[CNI &amp; eBPF (`Cilium`)](#kubernetes-cni-and-ebpf-data-planes-compared-cilium-vs-calico-vs-ovn-kubernetes-vs-cloud-cnis)** | On AKS-first estates pick **Azure AGC** to offload proxy ops and replace slow AGIC ARM rewrites with `<id>.alb.azure.com` direct pushes; keep in-cluster **Envoy Gateway** or **Istio** for cloud-agnostic AKS/EKS/GKE portability. |\n"
            "| **Governing AI coding agents &amp; IaC PRs** | **[Copilot CLI PR Review (Human-in-the-Loop)](#human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)** · **[Post-Scrum &amp; AI Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** · **[AI Agent Harness (`Model + Harness`)](#ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks)** · **[AI-Authored IaC Comprehension (`Bicep`/`Terraform`/`Pulumi`)](#ai-agents-writing-iac-do-engineers-still-need-to-understand-bicep-terraform-and-multi-cloud-iac)** · **[GitHub Copilot + Azure DevOps Repos](#github-copilot-app-with-azure-devops-repos-agent-merge-identity-governance-and-branch-policy-guardrails)** · **[Multi-Agent Read-Only GitOps](#multi-agent-kubernetes-and-iac-operations-7-specialized-ai-agents-zero-direct-production-write)** · **[9-Layer Agentic AI](#production-agentic-ai-system-design-the-9-layer-blueprint)** · **[Enterprise IaC](#enterprise-iac-blueprint-avm-terraform-and-github-actions)** | Cap PR WIP, let agents review first (`Copilot CLI`) while humans verify live runtime last (`gh pr checkout`), enforce harness loop limits, disable PR self-approval in ADO/GitHub Rulesets, keep GitOps repos read-only (`Vault → ESO → Pod`), and gate prod via human sign-off. |\n"
            "| **RAG demo fails security review or retrieval accuracy** | **[AWS Production RAG (`62% → 88%` Evals &amp; Guardrails)](#production-enterprise-rag-on-aws-retrieval-evals-62-to-88-inline-guardrails-document-acls-and-audit-logs)** · **[Permission-Aware RAG (`Foundry IQ`)](#zero-trust-rag-blueprint-permission-aware-enterprise-retrieval-foundry-iq)** · **[NVIDIA Garak LLM Red-Teaming (`190+` Probes)](#llm-security-blueprint-nvidia-garak-vulnerability-scanner-and-automated-red-teaming)** | Measure retrieval accuracy on a golden eval dataset (`62%` vector → `88%` hybrid), enforce inline PII/injection guardrails + query-time document ACLs, log every query/citation to S3 WORM, red-team staging endpoints with **NVIDIA Garak**, and require human review on Terraform plans. |\n"
            "| **Transitioning from SWE / DevOps / SRE to AI Engineer (or hiring one)** | **[Software Engineer vs. AI Engineer](#career-and-architecture-blueprint-software-engineer-vs-ai-engineer-pay-work-evals-guardrails-and-stack)** · **[AI Engineer vs. ML Engineer](#career-and-architecture-blueprint-ai-engineer-vs-ml-engineer)** | Build on the shared `75%` SWE / `65–75%` DevOps/SRE core; add golden evals, AI/MCP gateways, OWASP/NIST guardrails and OTel GenAI FinOps (`€`) (skip PhD detours — Staff leverage drives the `+19%` pay premium). |\n"
            "| **Embedding Forward Deployed Engineers (FDE) &amp; AI field workflows** | **[Forward Deployed Engineering (FDE) &amp; Azure FDE](#forward-deployed-engineering-fde-and-ai-assisted-field-workflows-embedded-delivery-upstream-productization-and-azure-fde)** · **[Post-Scrum &amp; AI Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** | Embed engineers to ship into messy production environments **and feed learnings back upstream**; explore open-source `azure-fde` (`MIT` pilot) for dual-MCP grounded cloud design reviews without leaking private data. |\n"
            "| **Designing Azure Storage, Blob tiering FinOps &amp; WORM security** | **[Azure Storage Architecture](#microsoft-azure-storage-architecture-core-services-blob-tiering-redundancy-and-zero-trust-data-protection)** · **[Azure Blob Storage Top-to-Bottom (`Block`/`Append`/`Page` &amp; Tiers)](#azure-blob-storage-top-to-bottom-blueprint-storage-account-containers-block-vs-append-vs-page-blobs-access-tiers-and-zero-trust-non-negotiables)** · **[Azure Defense-in-Depth](#azure-defense-in-depth-security-checklist-app-gateway-waf-app-service-private-aks-and-private-data-tier)** · **[Service Bus Claim-Check](#messaging-pattern-blueprint-handling-large-payloads-with-the-service-bus-claim-check-pattern)** | Standardize prod on `ZRS`/`GZRS`, lock `allowSharedKeyAccess: false` + Private Link + Defender for Storage, remember **only `Block Blobs` support `Cool`/`Cold`/`Archive` tiering**, enforce WORM for DORA/ransomware, and avoid `&lt; 128 KB` early-deletion tiering traps or HNS/PITR mismatches. |\n"
            "| **Microsoft Mar 2027 licensing shock &amp; cloud TCO reality check** | **[Microsoft Mar 2027 FinOps &amp; Licensing Blueprint](#enterprise-finops-and-licensing-shock-microsoft-on-premises-volume-discount-removal-march-1-2027-and-cloud-tco-reality-check)** · **[vSphere 8 EOGS (Oct 2027) Migration Factory](#vmware-vsphere-8-eogs-oct-11-2027-and-enterprise-virtualization-migration-openshift-virtualization-vs-vcf-and-phased-mtv-factory)** · **[VMs/Docker vs. K8s FinOps](#migration-and-finops-blueprint-vms-and-docker-vs-serverless-containers-vs-kubernetes)** | Audit EA/MPSA renewal dates ahead of **March 1, 2027** (`+18%–61%` est.), compare CSP &amp; validated pre-buys, block unmodeled cloud lift-and-shift (`1.3x–2.0x` cost trap), and modernize selectively onto Linux, Kubernetes &amp; PostgreSQL. |\n"
            "| **Choosing Microsoft Foundry Prompt vs. Hosted Agents on Azure** | **[Foundry Prompt vs. Hosted Agents](#microsoft-foundry-agents-compared-prompt-agents-configure-vs-hosted-agents-code-entra-agent-id-aks-and-logic-apps)** · **[AI Agent Harness (`Model + Harness`)](#ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks)** · **[Managed Hosted LangGraph + AKS](#managed-hosted-langgraph-agents-in-microsoft-foundry-agent-service)** · **[Foundry Hosted Agents on BYO AKS (Kata + Private MCP + AGT)](#microsoft-foundry-hosted-agents-on-bring-your-own-aks-kata-microvms-private-mcp-tools-egress-proxy-and-dual-layer-governance)** | Start with a containerless **Prompt Agent** (tokens + tools only); graduate to a **Hosted Agent** (`Entra Agent ID`, per-session sandbox, `AKS` preview) only for custom loops or private-VNet MCP tools, pair **AGT + external egress proxy**, and keep deterministic triggers/approvals in **Logic Apps**. |\n"
            "| **AI agents give conflicting KPI numbers (Finance vs. Sales)** | **[Shared Business Context (Databricks + Fabric IQ + MCP)](#shared-business-context-for-ai-agents-azure-databricks-unity-ontology-metric-views-microsoft-fabric-iq-and-mcp)** · **[Permission-Aware RAG (`Foundry IQ`)](#zero-trust-rag-blueprint-permission-aware-enterprise-retrieval-foundry-iq)** | Define your **Top 10 KPIs** with 1 owner &amp; 1 canonical formula in **Unity Catalog Metric Views / Fabric IQ**, publish once to Power BI, and enforce **MCP + Entra ID + Unity Catalog + Purview** before agents touch ADLS/OneLake. |\n"
            "| **Learning Kubernetes v1.38 fundamentals (or deciding if you need K8s)** | **[12 Core Primitives (v1.38 Stable)](#foundations-blueprint-breaking-down-kubernetes-v138-stable-the-12-core-primitives-and-modern-upgrades)** · **[Docker + Kubernetes](#foundations-blueprint-docker-and-kubernetes-packaging-vs-orchestration)** · **[VMs/Docker vs. K8s FinOps](#migration-and-finops-blueprint-vms-and-docker-vs-serverless-containers-vs-kubernetes)** | Map day-to-day K8s across 4 groups (`Cluster/Node/Pod`, `Deployment/Service/Gateway API`, `Namespace/ConfigMap/Secret`, `Probes/HPA`), adopt **v1.38** GA upgrades (`DRA`, In-Place Resize, `CEL`), and skip K8s for `1–5` simple services (`~€40–€250/mo` Compose/Cloud Run/ACA). |\n"
            "| **Fixing \"culture fit\" hiring bias, yes-men teams &amp; top-talent attrition** | **[Beyond Culture Fit &amp; Anti-Echo-Chamber Hiring](#engineering-culture-and-hiring-blueprint-beyond-culture-fit-avoiding-yes-men-teams-and-the-dead-sea-effect)** · **[Post-Scrum &amp; AI Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** · **[Forward Deployed Engineering (FDE)](#forward-deployed-engineering-fde-and-ai-assisted-field-workflows-embedded-delivery-upstream-productization-and-azure-fde)** | Replace vibe-check hiring with **structured rubrics &amp; work samples** (`re:Work`/OPM), reward **Culture Add** and productive dissent over compliance, prevent the **Dead Sea Effect**, and run a 30-day **DORA Generative** reset. |\n"
            "| **Controlling Shadow AI, EU data residency &amp; sovereign AI compliance** | **[European AI Data Sovereignty (8 EU Markets)](#sovereign-ai-governance-blueprint-where-your-data-goes-in-europe-ai-licensing-tiers-traffic-light-classification-and-country-compliance)** · **[Self-Hosted K8s GPU Inference (`vLLM`/`DRA`)](#ai-inference-serving-and-gpu-scheduling-on-kubernetes-vllm-kserve-dra-kueue-and-gateway-api)** · **[AI Gateways Compared](#ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy)** | Stop banning AI (which drives mobile Shadow AI); enforce **Green / Amber / Red** tiers (`Bring the Model to the Data` for Red), audit **Storage / Processing / Governing Law** across `ChatGPT`/`Claude`/`Gemini`/`SAP Joule`, and align with `ENS`, `BSI C5`, `SecNumCloud`, `ACN`, `FADP` &amp; `EU AI Act`. |\n"
            "| **Preparing Azure workloads for Feb 1, 2027 price &amp; reservation changes** | **[Azure Feb 1, 2027 FinOps Checklist](#azure-finops-blueprint-february-1-2027-price-changes-legacy-vms-7-region-hikes-and-reservation-exchange-rules)** · **[Microsoft Mar 2027 Licensing Shock](#enterprise-finops-and-licensing-shock-microsoft-on-premises-volume-discount-removal-march-1-2027-and-cloud-tco-reality-check)** · **[Azure Storage Architecture](#microsoft-azure-storage-architecture-core-services-blob-tiering-redundancy-and-zero-trust-data-protection)** | Audit retiring VMs (`Av2`/`Dv2`/`Dsv2`/`Fsv2`, ~`+25%`; check `28 GiB` temp disk before resizing `DS3 v2 → D4s/D4ds v5`), map `6` EU + `SEA` regions (`+8%–17%`), disable blind Reservation `auto-renew`, and finish multi-exchanges by **Jan 31, 2027**. |\n"
            "| **Preventing senior-engineer burnout, meeting overload &amp; silent attrition** | **[Silent Engineering Attrition &amp; DevEx Retention](#engineering-leadership-blueprint-silent-talent-attrition-protecting-maker-flow-autonomy-and-authentic-recognition)** · **[Beyond Culture Fit Hiring](#engineering-culture-and-hiring-blueprint-beyond-culture-fit-avoiding-yes-men-teams-and-the-dead-sea-effect)** · **[Post-Scrum &amp; AI Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** | High performers rarely quit over pay alone — cap IC meetings (`&lt; 20%`), protect `2+` async maker blocks/wk, replace micromanagement with SLO/ADR autonomy (`DORA`/`DevEx`), and eliminate **performance punishment** before **Risk Silence** sets in. |\n"
            "| **Designing an MLOps Engineer role &amp; production ML/LLMOps platform** | **[The MLOps Engineer &amp; Platform Architecture](#role-and-architecture-blueprint-the-mlops-engineer-and-production-mlops-and-llmops-platform)** · **[AI Engineer vs. ML Engineer](#career-and-architecture-blueprint-ai-engineer-vs-ml-engineer)** · **[Kubeflow MCP v0.2](#agentic-mlops-blueprint-kubeflow-mcp-server-v02)** | Build a **6-layer IaC platform** (`MLflow`/Registry, Feature Store, CI/CD/CT, Managed/ACA/AKS serving, LLMOps eval gates, drift &amp; FinOps), keep crisp boundaries vs. Data Science/Data Eng/AI Apps, and track **5 12-month maturity KPIs**. |\n"
            "| **Mapping 25+ Microsoft &amp; GitHub AI dev tools across the SDLC** | **[Microsoft Engineering Productivity (8 Workflows)](#ai-era-delivery-blueprint-microsoft-engineering-productivity-ecosystem-across-8-sdlc-workflows-and-mcp-governance)** · **[Copilot CLI PR Review](#human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)** · **[Foundry Prompt vs. Hosted Agents](#microsoft-foundry-agents-compared-prompt-agents-configure-vs-hosted-agents-code-entra-agent-id-aks-and-logic-apps)** | Group `25+` tools into **8 workflows** (`Copilot`, `Coding Agents`, `IDEs`, `Code Security`, `Foundry`, `DevOps`, `Operations`, `Platform/MCP`) and match code speed 1:1 with `Autofix`, `Secret Protection`, `Foundry Evals`, and `Entra MCP Firewall`. |\n"
            "| **Designing a lean, gold-standard production AWS EKS architecture (2026–2027)** | **[Gold-Standard AWS EKS Auto Mode (Dual Diagrams)](#aws-production-blueprint-gold-standard-eks-auto-mode-architecture-karpenter-keda-argo-cd-lgtm-and-2027-roadmap)** · **[How Karpenter Scales Nodes](#node-autoscaling-blueprint-how-karpenter-scales-kubernetes-nodes-6-step-lifecycle)** · **[KEDA 0→N Scaling](#event-driven-and-scale-to-zero-autoscaling-keda-vs-hpa-vs-vpa-vs-knative)** | Pair **EKS Auto Mode** (`Karpenter` Spot+Graviton4, `Gateway API`, `Pod Identity`, Bottlerocket) with **KEDA** RPS/latency scaling, **Argo CD v3.6**, **Kyverno**, **RDS Proxy**, and **self-managed LGTM + Alloy + S3 VPC Endpoints** (`€0.00` NAT tax). |\n"
            "| **Migrating Active Directory (AD DS) to Microsoft Entra ID &amp; Hybrid Identity** | **[Active Directory vs. Microsoft Entra ID](#hybrid-and-cloud-identity-blueprint-active-directory-vs-microsoft-entra-id-concept-mapping-phased-migration-and-zero-trust-controls)** · **[Azure Defense-in-Depth](#azure-defense-in-depth-security-checklist-app-gateway-waf-app-service-private-aks-and-private-data-tier)** · **[Zero-Trust PKI (`cert-manager`/`SPIFFE`)](#zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire)** | Map **9 AD DS → Entra ID** primitives (`AU/RMAU`, `Intune + CA`, `OAuth/OIDC`, `Graph API`, `Cloud Auth`), run the **4-phase cutover** (Break-Glass FIDO2 → retire AD FS → Autopilot Entra Join → Group SoA), and avoid Hybrid Join defaults or `1:1` GPO lift-and-shift. |\n"
            "| **Choosing and operating Databricks vs. Snowflake vs. Open Lakehouse (IaC, K8s, On-Prem &amp; MCP)** | **[Open Lakehouse Ecosystem](#cloud-data-platforms-and-open-lakehouse-ecosystem-for-devops-sre-kubernetes-and-ai-architects)** · **[Databricks Reference Architecture](#databricks-enterprise-reference-architecture-control-vs-compute-planes-unity-catalog-terraform-dabs-and-mosaic-ai)** · **[Snowflake AI Data Cloud](#snowflake-ai-data-cloud-reference-architecture-3-layer-warehouses-iceberg-spcs-managed-kubernetes-and-cortex-ai)** | Standardize on **Apache Iceberg / Delta UniForm**, split IaC into Terraform + DABs/`snow` CLI/`dbt`, pair **Databricks Jobs Compute** or **Snowflake `AUTO_SUSPEND=60` + Resource Monitors**, and run **Iceberg + Polaris + Trino/ClickHouse** for sovereign on-prem K8s. |\n"
            "| **Secretless cross-tenant Azure auth (Container Apps, Functions, AKS &amp; Automation)** | **[Secretless Cross-Tenant Azure Auth](#azure-zero-trust-identity-blueprint-secretless-cross-tenant-authentication-with-managed-identities-federated-credentials-and-container-apps)** · **[Active Directory vs. Entra ID](#hybrid-and-cloud-identity-blueprint-active-directory-vs-microsoft-entra-id-concept-mapping-phased-migration-and-zero-trust-controls)** · **[Zero-Trust PKI (`cert-manager`/`SPIFFE`)](#zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire)** | Trust a Tenant A **UAMI Principal (Object) ID** via FIC (`api://AzureADTokenExchange`) on a **Multitenant App (`AzureADMultipleOrgs`)**, consent into Tenant B with least-privilege RBAC, and wrap in `ClientAssertionCredential`; use **Azure Lighthouse** for broad MSP subs or **Entra B2B** for humans. |\n"
            "| **Building a self-service Azure IDP (Golden Paths, OIDC &amp; verified TTL cleanup)** | **[Self-Service Azure Platform Engineering Lab](#self-service-azure-platform-engineering-lab-github-oidc-3-terraform-golden-paths-and-two-pass-verified-teardown)** · **[Enterprise IaC (`AVM` + Terraform + GHA)](#enterprise-iac-blueprint-avm-terraform-and-github-actions)** · **[IaC Control Planes (`Terraform` vs. `Crossplane`)](#iac-provisioning-control-planes-compared-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso)** | Gate generated repos on `PLATFORM_READY=true` Entra OIDC (zero client secrets), offer tiered Golden Paths (`App Service`, `ACA`, approval-gated `AKS`), and require **two independent Azure absence checks + immutable repo IDs** before `DELETE`. |\n"
            "| **Decoupling Terraform infra vs. app deployments in Azure DevOps (Linux VM + NGINX)** | **[Azure DevOps Dual-Pipeline CI and CD (`Terraform` + `NPM`/`NGINX`)](#azure-devops-dual-pipeline-ci-and-cd-decoupled-terraform-infrastructure-vs-npm-and-nginx-linux-vm-delivery)** · **[Azure Pipelines YAML CI Anatomy](#azure-devops-ci-blueprint-understanding-yaml-based-azure-pipelines)** · **[Enterprise IaC (`AVM` + Managed DevOps Pools)](#enterprise-iac-blueprint-avm-terraform-and-github-actions)** | Split **Infra (`azure-pipelines-infra.yml`)** and **App (`azure-pipelines-app.yml`)** by path/approval cadence, apply only the **saved `.tfplan`** artifact, avoid public port-22 SSH via private pools, and reload NGINX atomically (`nginx -t && systemctl reload nginx`). |\n"
            "| **Choosing Azure App Service vs. Container Apps vs. AKS for container workloads** | **[Azure App Service vs. Container Apps vs. AKS](#azure-container-hosting-decision-blueprint-app-service-vs-azure-container-apps-vs-aks-choose-by-what-your-team-can-operate)** · **[VMs/Docker vs. Serverless Containers vs. K8s FinOps](#migration-and-finops-blueprint-vms-and-docker-vs-serverless-containers-vs-kubernetes)** · **[Shared Multi-Tenant AKS Platform](#enterprise-kubernetes-platform-on-azure-shared-multi-tenant-aks-blueprint)** | Pick the **least platform** meeting requirements: **App Service** (`P1v2–v4` `>=2` AZ instances + Private Endpoint) for steady web/APIs, **Container Apps** (`KEDA` `0→N`, `1` security boundary/env) for bursty workers, and **AKS** (evaluate **`AKS Automatic`** first) only for K8s API/CRDs/NetworkPolicies. |\n"
            "| **Eliminating AKS node boot latency, `P10` IOPS throttling &amp; OS disk costs** | **[AKS Ephemeral OS Disks vs. Managed OS Disks](#aks-ephemeral-os-disks-blueprint-local-host-nvme-node-pools-vs-remote-managed-os-disks)** · **[Azure Feb 1, 2027 FinOps Checklist](#azure-finops-blueprint-february-1-2027-price-changes-legacy-vms-7-region-hikes-and-reservation-exchange-rules)** · **[Shared Multi-Tenant AKS Platform](#enterprise-kubernetes-platform-on-azure-shared-multi-tenant-aks-blueprint)** | Pick `d`-series SKUs (`Standard_D4ds_v5` `150 GiB` or **`Ddsv6`** NVMe), declare **`os_disk_type = \"Ephemeral\"` explicitly** (preventing silent Managed-disk fallback on diskless `D*s_v5` or `75 GiB` `D2ds_v5`), enable **`EncryptionAtHost`**, and keep durable data on CSI PVCs. |\n"
            "| **Taking AI agents to production without one failure taking everything down (Agentic AI Reliability &amp; SRE)** | **[Google Cloud WAF: Agentic AI Reliability](#google-cloud-well-architected-framework-agentic-ai-reliability-splitting-monolithic-agents-circuit-breakers-semantic-slos-and-deterministic-boundaries)** · **[Local-First &amp; P2P Agentic Reliability (`Trac AgentHub` + `Intercom`)](#cloud-managed-vs-local-first-and-peer-to-peer-agentic-reliability-control-plane-independence-owner-held-fail-closed-boundaries-and-signed-peer-transport)** · **[AI Agent Harness (`Model + Harness`)](#ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks)** · **[9-Layer Agentic AI](#production-agentic-ai-system-design-the-9-layer-blueprint)** · **[AI Gateways](#ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy)** | Deconstruct monolithic agents into **DDD specialists** with dedicated **egress/SNAT &amp; token bulkheads**, pair **cognitive + TPM/RPM quota circuit breakers** with **`idempotency_key`** + **Saga compensation**, require **`&gt;= 95%` pass over `N=20` runs** + **OTel semantic SLOs**, and shift **fail-closed boundaries + signed P2P results** closer to the agent when single-cloud control-plane independence is required. |\n"
            "| **Building a private multi-agent Azure Landing Zone assistant (Supervisor + MCP + OIDC)** | **[Self-Hosted Multi-Agent Azure Landing Zone Assistant](#self-hosted-multi-agent-azure-landing-zone-assistant-supervisor-pattern-on-microsoft-agent-framework-container-apps-read-only-mcp-and-private-link)** · **[AI Agent Harness (`Model + Harness`)](#ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks)** · **[Foundry Hosted Agents on BYO AKS](#microsoft-foundry-hosted-agents-on-bring-your-own-aks-kata-microvms-private-mcp-tools-egress-proxy-and-dual-layer-governance)** | Keep the UI, ACA FastAPI runtime, AI Search, ACR, and Key Vault 100% private; route via a **Microsoft Agent Framework Supervisor** to isolated **Infra/Security/Observability** specialists over **read-only Azure/GitHub MCP** using **3 zero-secret GitHub OIDC UAMIs**, and externalize memory before scaling ACA replicas. |\n"
            "| **Progressing an Agile team from traditional SDLC to Agentic Development Lifecycle (ADLC)** | **[From Agile SDLC to ADLC (5-Level Progression &amp; Artifact Chain)](#from-agile-sdlc-to-adlc-the-5-level-progression-closed-loop-artifact-chain-and-risk-tiered-autonomy)** · **[Post-Scrum &amp; AI Software Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** · **[Copilot CLI PR Review](#human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)** | Progress deliberately across **Levels 1→5** (`6` sprint phases compress into `3` continuous loops), bind every change with the **6-stage artifact chain** (`Intent → Spec → Plan → Code+Tests → Review Evidence → Prod Signal`), and **cap regulated/high-risk systems (credit, payments, IAM) at Level 4** — phases merge, accountability doesn't. |\n"
            "| **Eliminating separate vector DBs for transactional + hybrid RAG + agentic memory on Azure** | **[Azure HorizonDB Unified Agentic PostgreSQL 17](#azure-horizondb-for-agentic-ai-and-hybrid-rag-unified-postgresql-17-diskann-bm25-apache-age-graph-and-keyless-ai-model-management)** · **[CloudNativePG vs. Managed DBaaS](#databases-on-kubernetes-vs-managed-dbaas-cloudnativepg-cncf-incubating-vs-rds-cloud-sql-and-azure-flexible-server)** · **[Permission-Aware RAG (`Foundry IQ`)](#zero-trust-rag-blueprint-permission-aware-enterprise-retrieval-foundry-iq)** | Consolidate ACID tables, **`DiskANN` + `pg_textsearch` BM25 + `Cohere-rerank-v4.0-fast`**, **`Apache AGE` graphs**, and **`pg_durable` AI pipelines** (`text-embedding-3-small`, `gpt-5.4`) inside **Azure HorizonDB** with `pe-hdb-ro`/`pe-hdb-rw` and `agent_read`/`agent_propose` `SECURITY DEFINER` roles; keep `Foundry IQ` for multi-source SharePoint ACLs or `CloudNativePG` for K8s portability. |\n"
            "| **Tracing failing async transactions across APIM, Functions, Service Bus &amp; Logic Apps (`&lt; 2 min` RCA)** | **[End-to-End Distributed Tracing (W3C + OpenTelemetry)](#end-to-end-distributed-tracing-across-hybrid-azure-workloads-w3c-trace-context-opentelemetry-apim-functions-service-bus-and-logic-apps)** · **[OpenTelemetry Collector FinOps](#opentelemetry-collector-architecture-and-telemetry-finops-agent-vs-gateway-ebpf-and-tail-sampling)** · **[Azure SRE Agent AIOps](#aiops-blueprint-microsoft-azure-sre-agent-for-autonomous-incident-triage-and-governed-cloud-operations)** | Propagate W3C `traceparent` across HTTP and AMQP **`Diagnostic-Id` + Span Links** across Service Bus, enable **Logic Apps Standard App Insights v2**, enforce **parent-based/tail sampling**, and stamp allow-listed `order.id`/`correlation.id` on **spans/logs only** (never metrics or PII). |\n"
            "| **Designing least-privilege Azure IAM &amp; RBAC role assignments (`AuthN` vs. `AuthZ`)** | **[Azure IAM &amp; RBAC Triad (`WHO` × `WHAT` × `WHERE`)](#azure-iam-blueprint-authentication-vs-authorization-and-the-azure-rbac-triad-who-what-where-and-least-privilege)** · **[Secretless Cross-Tenant Azure Auth](#azure-zero-trust-identity-blueprint-secretless-cross-tenant-authentication-with-managed-identities-federated-credentials-and-container-apps)** · **[Active Directory vs. Entra ID](#hybrid-and-cloud-identity-blueprint-active-directory-vs-microsoft-entra-id-concept-mapping-phased-migration-and-zero-trust-controls)** | Authenticate via **Managed Identity** or **OIDC federation**, separate **Control Plane (`actions`)** from **Data Plane (`dataActions`)**, bind `Storage Blob Data Reader` at the **Storage Account scope** with `allowSharedKeyAccess: false` (never `Contributor @ Subscription`), and use **Entra Groups + PIM + ABAC**. |\n"
            "| **Governing enterprise AI agents on existing Azure Landing Zones (`CAF` + `Agent 365` + `Foundry`)** | **[Microsoft CAF for AI Agents](#microsoft-cloud-adoption-framework-caf-for-ai-agents-azure-landing-zones-agent-365-defender-entra-purview-and-foundry-iq)** · **[Self-Hosted Multi-Agent Landing Zone Assistant](#self-hosted-multi-agent-azure-landing-zone-assistant-supervisor-pattern-on-microsoft-agent-framework-container-apps-read-only-mcp-and-private-link)** · **[Foundry Prompt vs. Hosted Agents](#microsoft-foundry-agents-compared-prompt-agents-configure-vs-hosted-agents-code-entra-agent-id-aks-and-logic-apps)** | **Extend existing Azure Landing Zones** (no parallel AI management groups): unify **Agent 365**, **Defender**, **Entra Agent ID** &amp; **Purview** above Platform/Workload LZs, attach **Microsoft Foundry / Foundry IQ** selectively per workload, and govern by **autonomy × impact** across the `5` CAF pillars. |\n"
            "| **Preparing Azure automations before `Block high-risk service principals` auto-enables (Jan 21, 2027)** | **[Entra CA: Block High-Risk Service Principals](#microsoft-entra-conditional-access-blueprint-block-high-risk-service-principals-managed-policy-report-only-audit-and-secretless-migration)** · **[Azure IAM &amp; RBAC Triad](#azure-iam-blueprint-authentication-vs-authorization-and-the-azure-rbac-triad-who-what-where-and-least-privilege)** · **[Secretless Cross-Tenant Azure Auth](#azure-zero-trust-identity-blueprint-secretless-cross-tenant-authentication-with-managed-identities-federated-credentials-and-container-apps)** | Audit **`Report-only`** service principal sign-ins (`AADServicePrincipalSignInLogs`) &amp; **Policy impact** before auto-on, rotate leaked secrets, remember **multitenant SPNs are NOT covered**, and migrate static secrets to **Managed Identities / OIDC federation**. |\n"
            "| **Choosing or migrating between Entra Connect Sync and Entra Cloud Sync** | **[Entra Connect Sync vs. Entra Cloud Sync](#hybrid-identity-sync-blueprint-microsoft-entra-connect-sync-vs-entra-cloud-sync-architecture-verified-parity-and-migration)** · **[Active Directory vs. Microsoft Entra ID](#hybrid-and-cloud-identity-blueprint-active-directory-vs-microsoft-entra-id-concept-mapping-phased-migration-and-zero-trust-controls)** | Default to **Entra Cloud Sync** (multi-agent HA, auto-updates, disconnected M&amp;A forests, **SSPR Password Writeback** &amp; **Cloud-to-AD Groups**); keep **Connect Sync** for **`&gt;150K` objects/domain**, **`&gt;50K` group members**, or complex cross-forest sync rules. |\n"
            "| **Operating enterprise GitOps across OpenShift, EKS, AKS and GKE (with Argo CD Agent)** | **[Red Hat OpenShift GitOps 1.23 (Multi-Cloud GA)](#red-hat-openshift-gitops-123-multi-cloud-eks-aks-and-gke-ga-argo-cd-agent-and-lightspeed)** · **[Argo CD v3.6](#enterprise-gitops-blueprint-argo-cd-v36)** · **[Multi-Org GitHub App `repo-creds`](#argo-cd-multi-org-github-app-auth-repository-credential-templates-repo-creds-and-emu-migrations)** | Install on **EKS/AKS/GKE (GA)** via OCI Helm (no OLM; supply Ingress/RBAC/Storage/OIDC), pick **Managed vs. Autonomous** **Argo CD Agent** (`Self-Reg GA`, `hot-reload TLS`), test **Server-Side Diff** in staging, and isolate **Lightspeed** / **SPIFFE/SPIRE** Tech Previews. |\n"
            "| **Preventing common Git mistakes, protecting `main` and recovering from bad history rewrites or merge conflicts** | **[Git Workflow Discipline (5 Common Mistakes)](#git-workflow-discipline-5-common-git-mistakes-to-avoid-and-recovery-guardrails)** · **[Copilot CLI PR Review](#human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)** | Enforce atomic commits (`git add -p`), **GitHub Rulesets** on `main`, **`git diff --staged`** before committing, **`git revert`** on shared branches (**`--force-with-lease`** on private branches + **`git reflog`** recovery), and full build/test checks after conflict merges. |\n"
            "| **Choosing or combining a Load Balancer vs. Reverse Proxy (`NGINX`, `HAProxy`, `Envoy`, `Gateway API`)** | **[Load Balancer vs. Reverse Proxy](#load-balancer-vs-reverse-proxy-spreading-load-vs-fronting-private-backends-nginx-haproxy-envoy-and-cloud-gateways)** · **[Azure AGC on AKS](#azure-application-gateway-for-containers-agc-on-aks-managed-gateway-api-data-plane-vs-agic-and-in-cluster-proxies)** | **Load Balancer** spreads capacity across healthy backends (`L4`/`L7` + health checks); **Reverse Proxy** hides private IPs, terminates TLS &amp; routes by path/host — pair a cloud **L4 VIP** with a dual-role **L7 engine** and avoid `HTTP/2` pinning or `keep-alive` races. |\n"
            "| **Running a self-hosted, data-sovereign AI Software Factory on Kubernetes / OpenShift (`Tekton` + `OpenShell` + `vLLM`)** | **[Self-Hosted AI Software Factory (`v1.1.0`)](#self-hosted-ai-software-factory-on-kubernetes-and-openshift-per-epic-persistent-sandboxes-openshell-egress-policy-tekton-and-vllm)** · **[Post-Scrum &amp; AI Software Factories](#post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)** | Run **1 persistent sandbox + shared `/sandbox` PVC per Epic** (zero cross-Epic bleed), enforce **OpenShell default-deny egress** (`vLLM`/Maven/npm only; **GitHub blocked**), keep GitHub App tokens inside Tekton `publish`, and gate triggers via CEL `author_association`. |\n"
            "| **Stopping lost AI chat context and adopting Spec-Driven Development (`Spec Kit` vs. `BMAD` vs. `OpenSpec`)** | **[Spec-Driven Development (SDD)](#spec-driven-development-sdd-the-missing-engineering-layer-in-ai-dlc-spec-kit-bmad-and-openspec)** · **[From Agile SDLC to ADLC](#from-agile-sdlc-to-adlc-the-5-level-progression-closed-loop-artifact-chain-and-risk-tiered-autonomy)** | Move from chat prompts to the **7-stage Git-versioned SDD pipeline** (`Spec Kit` structured, `BMAD` role-based, `OpenSpec` brownfield), back specs with **executable tests/schemas**, update specs in the **same PR**, and avoid \"Waterfall in a hoodie\". |\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## Foundations, Kubernetes and Multi-Cloud Security\n\n"
            f"{build_devops_big_picture_section(heading_level='###', include_anchor_note=True)}"
            "### Foundations Blueprint: Docker and Kubernetes (Packaging vs. Orchestration)\n\n"
            "!!! info \"Not Docker vs. Kubernetes — It Is Docker + Kubernetes Across the Delivery Lifecycle\"\n"
            "    **[Docker](https://docs.docker.com/)** (*the shipping container*) packages application code and dependencies into deterministic **[OCI images](https://opencontainers.org/)** on a single host (`dockerd` → [containerd](https://containerd.io/docs/) → [runc](https://github.com/opencontainers/runc)), whereas **[Kubernetes](https://kubernetes.io/docs/concepts/overview/components/)** (*the cargo ship and port authority*) pulls those images through the **[CRI](https://kubernetes.io/docs/concepts/architecture/cri/)** ([containerd](https://containerd.io/docs/) / [CRI-O](https://cri-o.io/)) to deliver **auto-scaling** ([HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) / [KEDA](https://keda.sh/docs/latest/)), **self-healing**, **[Gateway API](https://gateway-api.sigs.k8s.io/)** load balancing, and zero-downtime updates. "
            "Expand below or read the full comparison in [Docker and Containers](docker.md#architectural-blueprint-docker-and-kubernetes-packaging-vs-orchestration).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Docker + K8s · OCI Images · containerd &amp; CRI-O · Control Plane · HPA &amp; Self-Healing</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_docker_plus_kubernetes_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🐳 Expand Docker + Kubernetes Packaging vs. Orchestration Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Docker + Kubernetes Architecture by Nubenetes showing Packaging Containers vs Orchestrating Clusters](images/nubenetes_docker_plus_kubernetes_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_docker_plus_kubernetes_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Docker &amp; OCI Tooling — Single-Host Packaging ([Docker](https://docs.docker.com/), [BuildKit](https://docs.docker.com/build/buildkit/), [Podman](https://podman.io/docs))**\n"
            "    - Packages code, libraries, and dependencies into portable [OCI images](https://opencontainers.org/) (`dockerd` → [containerd](https://containerd.io/docs/) → [runc](https://github.com/opencontainers/runc)), pushed to registries like [Harbor](https://goharbor.io/docs/) and signed with [Sigstore Cosign](https://docs.sigstore.dev/).\n"
            "2. **Kubernetes Control Plane &amp; CRI — Fleet Orchestration ([K8s Components](https://kubernetes.io/docs/concepts/overview/components/), [CRI](https://kubernetes.io/docs/concepts/architecture/cri/), [CRI-O](https://cri-o.io/))**\n"
            "    - `kubectl apply` / GitOps reconciles [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) state via `API Server`, `etcd`, `Scheduler`, and `kubelet`, pulling Docker-built images natively via `containerd` or `CRI-O` (no `dockershim`).\n"
            "3. **The 4 Production Guarantees ([HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/), [KEDA](https://keda.sh/docs/latest/), [Gateway API](https://gateway-api.sigs.k8s.io/))**\n"
            "    - Combines replica **auto-scaling**, **self-healing** Pod restarts and node rescheduling, **load balancing** across healthy endpoints, and **zero-downtime** rolling updates with instant rollbacks.\n\n"
            "👉 [**Explore the full Docker + Kubernetes lifecycle blueprint in Docker →**](docker.md#architectural-blueprint-docker-and-kubernetes-packaging-vs-orchestration)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Foundations Blueprint: Breaking Down Kubernetes (v1.38 Stable) — The 12 Core Primitives and Modern Upgrades\n\n"
            "!!! info \"Active Branches 1.38, 1.37 and 1.36 — Master the 12 Core Primitives, Avoid Beginner Traps and Know When to Skip K8s\"\n"
            "    Group day-to-day **[Kubernetes v1.38](https://kubernetes.io/releases/)** into four practical layers: **Where It Runs** (`Cluster`, `Node`, `Pod`), **Run and Reach** (`Deployment`, `Service`, `Ingress` → **[Gateway API](https://gateway-api.sigs.k8s.io/)**), **Organize and Configure** (`Namespace`, `ConfigMap`, `Secret`), and **Health and Scale** (`Liveness`, `Readiness`, `HPA`). "
            "Expand below or explore the full reference table, placeholder v1.38 YAML, and FinOps decision guide in **[Kubernetes](kubernetes.md#architectural-blueprint-breaking-down-kubernetes-v138-stable-the-12-core-primitives-modern-upgrades-and-when-to-skip-kubernetes)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">K8s v1.38 · 12 Core Primitives · Gateway API · DRA GA · In-Place Resize · FinOps Skip Rule</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_breaking_down_kubernetes_12_primitives_v138.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧩 Expand Breaking Down Kubernetes (v1.38 Stable): 12 Core Primitives &amp; Modern Upgrades</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Breaking Down Kubernetes (v1.38 Stable) — The 12 Core Primitives, Modern Upgrades and When to Skip Kubernetes by Nubenetes](images/nubenetes_breaking_down_kubernetes_12_primitives_v138.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_breaking_down_kubernetes_12_primitives_v138.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Modern v1.38 Upgrades Across Compute &amp; Routing ([Releases](https://kubernetes.io/releases/), [DRA](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/), [Gateway API](https://gateway-api.sigs.k8s.io/))**\n"
            "    - Standardize new traffic on **Gateway API** (`Ingress` is frozen), leverage **DRA** partitionable devices GA, **Native Sidecars**, **In-Place Pod Vertical Scaling** GA, **User Namespaces** GA, **CEL ValidatingAdmissionPolicy** GA, `KEP-4960` `stopSignal`, and `KEP-3541` `StatefulSet Recreate` (Beta).\n"
            "2. **Production Hardening &amp; Classic Beginner Traps ([PSS](https://kubernetes.io/docs/concepts/security/pod-security-standards/), [Secrets](https://kubernetes.io/docs/concepts/security/secrets-good-practices/), [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/))**\n"
            "    - Never treat a `Namespace` as a firewall (`PSS restricted` + `NetworkPolicy`), remember default `Secret` objects are Base64 (add `etcd` KMS v2 + `ESO`), set `immutable: true` on `ConfigMap`s, and never aim `livenessProbe` at external databases.\n"
            "3. **The Catch — FinOps Skip-Kubernetes Rule ([HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/), [KEDA](https://keda.sh/docs/2.21/))**\n"
            "    - For `1–5` simple services, `Docker Compose`, `Cloud Run`, `Azure Container Apps`, or `ECS` (`~€40–€250/mo`) beat K8s upgrade and SRE overhead; adopt managed `EKS`/`AKS`/`GKE` when multi-team isolation, GPU/AI, or EU DORA portability justify it.\n\n"
            "👉 [**Explore the full 12-primitive table &amp; v1.38 manifest in Kubernetes →**](kubernetes.md#architectural-blueprint-breaking-down-kubernetes-v138-stable-the-12-core-primitives-modern-upgrades-and-when-to-skip-kubernetes)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Foundations Blueprint: The Complete Kubernetes Pod Lifecycle (Manifest to Termination)\n\n"
            "!!! info \"7 Behind-the-Scenes Stages From `kubectl apply` to Graceful Cleanup and Real-World SRE Triage\"\n"
            "    Trace every step of a **[Kubernetes Pod](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)**: YAML validation via `kube-apiserver` and **[`etcd`](https://etcd.io/docs/)**, constraint scoring in **[`kube-scheduler`](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)**, **[CRI](https://kubernetes.io/docs/concepts/architecture/cri/)** / **[CNI](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)** Pod sandbox &amp; volume setup under `kubelet`, container image pull and **[probe-checked](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)** execution across the 5 **[Pod Phases](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-phase)** (`Pending`, `Running`, `Succeeded`, `Failed`, `Unknown`), and graceful **[termination](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination)** (`SIGTERM` / KEP-4960 custom `stopSignal` → `SIGKILL` &amp; cleanup). "
            "Expand below or explore the full diagnostic matrices in **[Kubernetes](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination)** and **[Kubernetes Troubleshooting](kubernetes-troubleshooting.md#architectural-blueprint-mapping-pod-failures-across-the-kubernetes-pod-lifecycle)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">7 Lifecycle Stages · API Server &amp; etcd · Scheduler · Kubelet CRI/CNI · 5 Pod Phases · Graceful Cleanup</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_kubernetes_pod_lifecycle.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔄 Expand Complete Kubernetes Pod Lifecycle Diagram &amp; 5-State SRE Troubleshooting Map</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![The Lifecycle of a Kubernetes Pod by Nubenetes](images/nubenetes_kubernetes_pod_lifecycle.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubernetes_pod_lifecycle.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Kubernetes Pod Lifecycle diagram\" }\n\n"
            "</div>\n\n"
            "1. **Control Plane Ingestion &amp; Scheduling (`Stages 1–2`: `kubectl apply` → API Server → `etcd` → Scheduler)**\n"
            "    - `kube-apiserver` validates the manifest and persists desired state in `etcd`; **[`kube-scheduler`](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)** filters and scores nodes by CPU/RAM requests, **[node selectors/affinity](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)**, and **[taints/tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)**.\n"
            "2. **Node Execution, Pod Sandbox &amp; Container Startup (`Stages 3–5`: `kubelet` → CRI / CNI → Registry)**\n"
            "    - Once bound, `kubelet` prepares the **[CRI](https://kubernetes.io/docs/concepts/architecture/cri/)** Pause sandbox, attaches Linux `netns` and a Pod IP via **[CNI](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)**, mounts **[Volumes](https://kubernetes.io/docs/concepts/storage/volumes/)**, pulls OCI images, and launches `initContainers` + app containers.\n"
            "3. **Official Pod Phases &amp; Graceful Termination (`Stages 6–7`: `Pending`..`Unknown` → `SIGTERM` / Cleanup)**\n"
            "    - Kubernetes tracks `Pending`, `Running`, `Succeeded`, `Failed`, and `Unknown`; on deletion, traffic drains while containers receive **`SIGTERM`** (or custom `stopSignal`) before `SIGKILL` and volume/CNI teardown.\n"
            "4. **SRE Failure Triage by Stage ([Debugging Docs](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/))**\n"
            "    - Pinpoint `Pending` (`Stage 2`), `ContainerCreating` (`Stage 4`), `ImagePullBackOff` (`Stage 5`), `CrashLoopBackOff` (`Stages 5–6`), and `Terminating` (`Stage 7`) on first inspection.\n\n"
            "👉 [**Explore the full 7-stage walkthrough in Kubernetes →**](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [**View 5-State Pod Failure Triage →**](kubernetes-troubleshooting.md#architectural-blueprint-mapping-pod-failures-across-the-kubernetes-pod-lifecycle) · [**KEP-4960 Stop Signals →**](kubernetes-releases.md)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            f"{build_k8s_stop_signals_section(heading_level='###', folded=True, include_anchor_note=True)}"
            "### Kubernetes 1.38 (KEP-3541): StatefulSet Recreate Update Strategy\n\n"
            "!!! info \"Beta by Default in Kubernetes 1.38: Clean StatefulSet Cutovers With Zero Version Overlap and Preserved PVCs\"\n"
            "    **[KEP-3541 (`StatefulSetRecreateStrategy`)](https://github.com/kubernetes/enhancements/issues/3541)** graduates from Alpha to **Beta** in **[Kubernetes 1.38](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek)** (enabled by default), adding `spec.updateStrategy.type: Recreate` to **[`StatefulSet`](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)**. "
            "Unlike `RollingUpdate` or manual `OnDelete`, `Recreate` deletes every old-revision pod (including pods stuck in `ImagePullBackOff` or `Pending`), waits for full termination, and then recreates pods via `podManagementPolicy` while keeping **`PersistentVolumeClaims` (`PVCs`)** untouched—ideal for on-disk format upgrades, strict protocol consensus, and coupled pod groups like **[LeaderWorkerSet (`LWS`)](https://lws.sigs.k8s.io/docs/overview/)**. "
            "Expand below or read the full blueprint in [Kubernetes Releases](kubernetes-releases.md#architectural-blueprint-kubernetes-138-kep-3541-statefulset-recreate-update-strategy).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Kubernetes 1.38 Beta · KEP-3541 · StatefulSet Recreate · Zero Version Overlap · PVCs Preserved · LWS</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔄 Expand Kubernetes 1.38 (KEP-3541) StatefulSet Recreate Strategy Diagram &amp; Rules</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes 1.38 KEP-3541 StatefulSet Recreate Update Strategy Architecture by Nubenetes](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes 1.38 KEP-3541 StatefulSet Recreate Update Strategy\" }\n\n"
            "</div>\n\n"
            "1. **Zero Mixed-Version Overlap &amp; Stuck-Pod Recovery ([KEP-3541](https://github.com/kubernetes/enhancements/issues/3541))**\n"
            "    - Controller deletes all old pods (including `ImagePullBackOff` or `Pending` pods that stall `RollingUpdate`), waits until full termination, and only then launches the new revision.\n"
            "2. **`podManagementPolicy`, Untouched PVCs &amp; Rollout Triggers ([StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/))**\n"
            "    - No `partition` or `maxUnavailable` knobs; new pods launch in `OrderedReady` or `Parallel` order and reattach to untouched `PVCs`; rollouts fire only on `spec.template` edits or `kubectl rollout restart`.\n"
            "3. **Target Workloads &amp; Availability Trade-Off ([LeaderWorkerSet](https://lws.sigs.k8s.io/docs/overview/))**\n"
            "    - Built for database on-disk format changes, strict protocol-version clusters, and coupled pod groups like `LWS`, trading brief cutover downtime for single-version safety.\n\n"
            "👉 [**Explore the full KEP-3541 StatefulSet Recreate blueprint &amp; YAML manifest in Kubernetes Releases →**](kubernetes-releases.md#architectural-blueprint-kubernetes-138-kep-3541-statefulset-recreate-update-strategy)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs: DRA Partitioning, Gang-Scheduled Deployments, In-Place Resize and Dynamic Pods\n\n"
            "!!! info \"69 Enhancements (Dec 16, 2026): 12 Stable, 28 Beta, 29 Alpha — Your Agent Doesn't Need a New Pod per Task, and Your Model Doesn't Need a Full GPU\"\n"
            "    **[Kubernetes v1.38 (“The Lotus of the Heart”)](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/)** explicitly names **AI agents** in its official release notes as motivation for a new Pod API (`Dynamic Pods`, Alpha). "
            "Hardware sharing and platform reliability mature to **Stable (GA)** via **DRA** (`KEP-4815` MIG/TPU partitioning, `KEP-5075` consumable capacity, `KEP-5007` fabric readiness), **Pod-level resources and in-place resize** (`KEP-2837`/`KEP-5419`), **Streaming Lists (`KEP-3157`)**, and **WebSocket streaming (`KEP-4006`)**, while **gang-scheduled Deployments** (`KEP-6276`, `Recreate` only), **Dynamic Containers** (`KEP-5972`), and **Dynamic Ephemeral Volumes** (`KEP-6395`) enter **Alpha** for isolated lab evaluation. "
            "Expand below or read the complete 8-capability KEP table, warm-inference resize playbook, YAML example, and 3 short-lived agent execution patterns in [Kubernetes Releases](kubernetes-releases.md#architectural-blueprint-kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-gang-scheduled-deployments-in-place-resize-and-dynamic-pods).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Platform Engineering · Kubernetes v1.38 (Dec 16, 2026) · DRA, Pod-Level Resize, Streaming Lists &amp; WebSockets (GA) · Gang Deployments, Dynamic Containers &amp; Ephemeral Volumes (Alpha)</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🪷 Open Full-Page Diagram ↗](images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Official v1.38 Release Blog ↗](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📗 Platform Field Guide ↗](https://nikila.dev/devops/kubernetes-v1-38-field-guide/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🪷 Expand Kubernetes v1.38 for AI Agents &amp; Shared GPUs (DRA GA, In-Place Resize, Gang Deployments &amp; Dynamic Pods)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs by Nubenetes](images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes v1.38 for AI Agents and Shared GPUs\" }\n\n"
            "</div>\n\n"
            "1. **Stable GPU Sharing &amp; Hardware Readiness (`KEP-4815`, `KEP-5075`, `KEP-5007`)**\n"
            "    - **[DRA](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/)** graduates overlapping partitions (on-demand **NVIDIA MIG**, multi-host TPUs), cross-Pod/Namespace **consumable capacity** across `ResourceClaims`, and `PreBind` readiness waiting for fabric-attached GPUs/FPGAs (`DRAPartitionableDevices` locked ON).\n"
            "2. **Stable Control Plane, Resize &amp; Proxies vs. Alpha AI Primitives (`KEP-2837`/`5419`/`3157`/`4006` vs. `KEP-6276`/`5972`/`6395`)**\n"
            "    - Shared `spec.resources`, live `--subresource=resize` (`containerd`/`CRI-O`, watch deferred-resize preemption &amp; HPA denominator), **`Streaming Lists` (`WatchList`)**, and **`WebSocket Streaming` (`v5.channel.k8s.io`)** are **GA**; **Alpha** adds `Recreate`-only gang Deployments, **Dynamic Containers**, and **Dynamic Ephemeral Volumes** (`emptyDir`/`configMap`/`secret`).\n"
            "3. **Production vs. Lab Boundary &amp; Benchmark Hygiene**: Evaluate all `6` **GA** capabilities in staging first (no upstream GPU-savings % published — check `LimitedSwap` notes on resize); keep **Alpha** gates in isolated lab pools with narrow `pods/dynamic` RBAC. For extreme-scale context, Google Cloud demonstrated **[Agent Substrate on GKE](https://cloud.google.com/blog/topics/ai-infrastructure/scaling-agent-substrate-on-gke-1m-rl-sandboxes-in-28s)** launching `1M` sandboxes in `&lt;28 s` (first-party vendor benchmark, unaudited).\n\n"
            "👉 [**Explore the full 8-capability v1.38 KEP matrix, staging resize playbook &amp; YAML in Kubernetes Releases →**](kubernetes-releases.md#architectural-blueprint-kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-gang-scheduled-deployments-in-place-resize-and-dynamic-pods) · [📘 **Official Release Blog** ↗](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/) · [📗 **Platform Field Guide** ↗](https://nikila.dev/devops/kubernetes-v1-38-field-guide/)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes Security in 9 Layers: Defense-in-Depth Architecture\n\n"
            "!!! info \"Kubernetes Security Is Not One Tool — Layer Preventive, Detective and Remediation Controls\"\n"
            "    Operating production **[Kubernetes](https://kubernetes.io/docs/home/)** proves no single control is enough. Chain **9 defense-in-depth layers**: **[Trivy](https://trivy.dev/docs/latest/)** scanning in **[Harbor](https://goharbor.io/docs/)**, **[Sigstore Cosign](https://docs.sigstore.dev/)** immutable digest signing, **[Kyverno](https://kyverno.io/docs/policy-types/cluster-policy/verify-images/)** / **[OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/)** admission, least-privilege **[RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)**, `default-deny` **[Cilium](https://docs.cilium.io/en/stable/security/policy/)** policies, **[Istio `STRICT` mTLS](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/)**, dynamic **[Vault](https://developer.hashicorp.com/vault/docs/auth/kubernetes)** / **[ESO](https://external-secrets.io/latest/)** credentials, **[Falco](https://falco.org/docs/)** / **[Tetragon](https://tetragon.io/docs/)** eBPF syscall detection, and **[`kube-bench`](https://github.com/aquasecurity/kube-bench)** + **[Ansible](https://docs.ansible.com/)** CIS hardening. Expand below or read the full baseline and phased roadmap in [Kubernetes Security](kubernetes-security.md#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">9 Layers · Trivy &amp; Cosign · Kyverno / OPA · RBAC · Cilium · Istio mTLS · Vault · Falco · CIS kube-bench</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_kubernetes_security_9_layers.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Kubernetes Security in 9 Layers Blueprint &amp; Phased Baseline Roadmap</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes Security in 9 Layers: Defense-in-Depth Architecture by Nubenetes](images/nubenetes_kubernetes_security_9_layers.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubernetes_security_9_layers.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page 9-layer Kubernetes Security diagram\" }\n\n"
            "</div>\n\n"
            "1. **Layers 1–3: Supply Chain and Admission Gates ([Trivy](https://trivy.dev/docs/latest/), [Cosign](https://docs.sigstore.dev/), [Kyverno](https://kyverno.io/docs/policy-types/cluster-policy/verify-images/), [Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/), [CEL](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/))**\n"
            "    - Block critical CVEs in CI, sign images, verify at admission, pin immutable `@sha256` digests, and enforce **[Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)** (`non-root`, resource bounds) before `etcd` persistence.\n"
            "2. **Layers 4–6: Identity, CNI Microsegmentation and mTLS ([RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/), [Cilium](https://docs.cilium.io/en/stable/security/policy/), [Istio `STRICT`](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/))**\n"
            "    - Audit permissions via `kubectl auth can-i --list -n <ns>`, apply `default-deny` ingress/egress NetworkPolicies (preserving DNS), and reject plaintext traffic with Istio `PeerAuthentication: STRICT`.\n"
            "3. **Layers 7–9: Dynamic Secrets, Runtime eBPF and Host CIS ([Vault](https://developer.hashicorp.com/vault/docs/auth/kubernetes), [ESO](https://external-secrets.io/latest/), [Falco](https://falco.org/docs/), [`kube-bench`](https://github.com/aquasecurity/kube-bench), [Ansible](https://docs.ansible.com/))**\n"
            "    - Replace static Git/container secrets with short-lived leases, monitor container syscalls via **[Falco](https://falco.org/docs/)** + **[Falcosidekick](https://github.com/falcosecurity/falcosidekick)** (or **[Tetragon](https://tetragon.io/docs/)**), and close **[CIS Benchmark](https://www.cisecurity.org/benchmark/kubernetes)** gaps with validated Ansible playbooks.\n"
            "4. **Where to Start (Phase 1 Baseline → Phase 2 Depth)**\n"
            "    - Begin Day-1 with **Image Scanning + Least-Privilege RBAC + Default-Deny NetPol + Non-Root Workloads**, then layer **Cosign digests, Vault leases, Istio mTLS, Falco alerts, and CIS hardening**.\n\n"
            "👉 [**Explore the full 9-layer reference table, CLI commands &amp; phased roadmap in Kubernetes Security →**](kubernetes-security.md#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Zero-Trust Workload Identity and PKI: cert-manager, trust-manager and SPIFFE SPIRE\n\n"
            "!!! info \"Eliminate Static Credentials and Stale Root CAs — Combine Automated X.509 PKI With Cryptographic Workload Attestation\"\n"
            "    Pair **[cert-manager (`CNCF Graduated`)](https://cert-manager.io/docs/)** + **[trust-manager](https://cert-manager.io/docs/trust/trust-manager/)** (automated Gateway TLS, webhook `cainjector`, and namespace CA distribution) with **[SPIFFE / SPIRE (`CNCF Graduated`)](https://spiffe.io/docs/latest/spiffe-about/overview/)** (**[SPIRE Docs](https://spiffe.io/docs/latest/spire-about/)**) attested `spiffe://` SVIDs and cloud OIDC Workload Identity so no workload ever reads static keys from Git or `Secret`s. "
            "Expand below or read the full architecture table in [Kubernetes Security](kubernetes-security.md#architectural-blueprint-zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">cert-manager · trust-manager · SPIFFE / SPIRE · X.509-SVID &amp; JWT-SVID · OIDC Workload Identity</span>\n\n"
            "[🔐 Open Full-Page Diagram ↗](images/nubenetes_zero_trust_workload_identity_spiffe_spire_cert_manager.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Zero-Trust Workload Identity &amp; PKI Blueprint (cert-manager &amp; SPIFFE/SPIRE)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Zero-Trust Workload Identity and PKI: cert-manager, trust-manager, SPIFFE/SPIRE and Cloud OIDC Federation by Nubenetes](images/nubenetes_zero_trust_workload_identity_spiffe_spire_cert_manager.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_zero_trust_workload_identity_spiffe_spire_cert_manager.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Zero-Trust Workload Identity & PKI\" }\n\n"
            "</div>\n\n"
            "1. **Automated TLS &amp; Trust Bundles ([cert-manager](https://cert-manager.io/docs/), [trust-manager](https://cert-manager.io/docs/trust/trust-manager/))**\n"
            "    - Provisions and renews ACME / Vault PKI / Private CA TLS certs via `Certificate` CRDs or zero-`etcd` CSI `tmpfs` mounts while keeping namespace trust bundles in sync.\n"
            "2. **Cryptographic Workload Identity ([SPIFFE / SPIRE](https://spiffe.io/docs/latest/spiffe-about/overview/), [SPIRE](https://spiffe.io/docs/latest/spire-about/))**\n"
            "    - Node &amp; workload attestation binds Pods/VMs directly to auto-rotated ~`1h` `X.509-SVID` &amp; `JWT-SVID` identities across hybrid multi-cluster meshes.\n"
            "3. **Production Pitfall to Avoid**: Use `DNS-01` or private Vault PKI in internal/air-gapped clusters where public `HTTP-01` fails, and align `spiffe://` Trust Domains cleanly before cross-cluster federation.\n\n"
            "👉 [**Explore the full Zero-Trust PKI &amp; SPIFFE/SPIRE blueprint in Kubernetes Security →**](kubernetes-security.md#architectural-blueprint-zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Hybrid and Cloud Identity Blueprint: Active Directory vs. Microsoft Entra ID (Concept Mapping, Phased Migration and Zero-Trust Controls)\n\n"
            "!!! info \"Active Directory Concepts Do Not Disappear in Microsoft Entra ID — They Change Shape\"\n"
            "    Map on-premises **AD DS** directly to cloud-native Zero-Trust primitives before migrating: **Domain Controller → Entra ID Tenant**, **OUs → Administrative Units &amp; RMAUs**, **GPO → Intune + Conditional Access**, **Kerberos/NTLM → OAuth 2.0/OIDC/SAML + Passkeys**, **LDAP → Microsoft Graph API**, **Domain-Joined PC → Entra Joined Device**, and **AD FS → Cloud Authentication (`PHS`/`PTA`) + SSO**. "
            "Expand below or read the complete 10-row matrix, 4-phase migration playbook, and placeholder JSON/Graph snippets in [Microsoft Azure](azure.md#architectural-blueprint-active-directory-vs-microsoft-entra-id-cloud-and-hybrid-identity-mapping-phased-migration-and-zero-trust-controls).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">AD DS → Entra ID · Administrative Units · Intune &amp; Conditional Access · Cloud Auth · Graph API · Autopilot · PIM &amp; Workload ID</span>\n\n"
            "[🔐 Open Full-Page Diagram ↗](images/nubenetes_ad_vs_entra_id_hybrid_identity_migration.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Active Directory vs. Microsoft Entra ID Blueprint (9-Row Map, 4-Phase Migration &amp; Zero-Trust Controls)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Active Directory (AD DS) vs. Microsoft Entra ID — Cloud and Hybrid Identity Mapping, 4-Phase Migration Path and Zero-Trust Controls by Nubenetes](images/nubenetes_ad_vs_entra_id_hybrid_identity_migration.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ad_vs_entra_id_hybrid_identity_migration.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Active Directory vs. Microsoft Entra ID\" }\n\n"
            "</div>\n\n"
            "1. **Core 7+2 Concept Mapping ([Compare AD DS &amp; Entra](https://learn.microsoft.com/en-us/entra/fundamentals/compare), [Graph API](https://learn.microsoft.com/en-us/graph/overview))**: Replace patched DCs, nested OUs, GPOs, Kerberos/NTLM, LDAP, Domain-Joined PCs, and AD FS with an **Entra ID Tenant**, **AUs/RMAUs**, **Intune + Conditional Access**, **OAuth/OIDC/SAML + Passkeys**, **Microsoft Graph REST**, **Entra Joined devices**, and **Cloud Auth (`PHS`/`PTA`)** — plus **PIM + Break-Glass FIDO2** and **Cloud Sync + Workload ID**.\n"
            "2. **4-Phase Hybrid-to-Cloud Cutover ([Staged Rollout](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/how-to-connect-staged-rollout), [Group SoA](https://learn.microsoft.com/en-us/entra/identity/hybrid/how-to-group-source-of-authority-configure))**: Clean UPNs + deploy **Entra Cloud Sync** &amp; `PHS` + `2` Break-Glass FIDO2 accounts → retire **AD FS** via Staged Rollout &amp; Report-Only CA → rebuild active GPOs in **Settings Catalog** &amp; ship **Autopilot Entra Joined** PCs (+ Cloud Kerberos Trust) → transfer **Group SoA**, adopt **Entra Private Access (ZTNA)**, and retire NTLM.\n"
            "3. **Production Pitfalls &amp; Kubernetes/AI Tie-In ([AKS Entra RBAC](https://learn.microsoft.com/en-us/azure/aks/entra-id-authorization), [Workload ID](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation))**: Never default greenfield PCs to Hybrid Entra Join, never lift-and-shift `100%` of legacy GPOs `1:1`, and treat **Entra Domain Services** strictly as a legacy VM bridge — while converging AKS (`kubelogin`), CI/CD OIDC federation, and AI agents (**Entra Agent ID**) on the same Zero-Trust tenant.\n\n"
            "👉 [**Explore the full 10-row mapping matrix, migration playbook &amp; JSON/Graph snippets in Microsoft Azure →**](azure.md#architectural-blueprint-active-directory-vs-microsoft-entra-id-cloud-and-hybrid-identity-mapping-phased-migration-and-zero-trust-controls)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Hybrid Identity Sync Blueprint: Microsoft Entra Connect Sync vs. Entra Cloud Sync (Architecture, Verified Parity and Migration)\n\n"
            "!!! info \"Default to Cloud-Managed Multi-Agent Cloud Sync — Keep Server-Based Connect Sync Only for Scale or Complex Rules\"\n"
            "    **[Microsoft Entra Cloud Sync](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/what-is-cloud-sync)** is Microsoft's strategic hybrid-identity sync engine with lightweight multi-agent active-active failover, auto-updates, disconnected M&amp;A forest support, **SSPR Password Writeback**, and **Cloud-to-AD Group Provisioning** — while **[Entra Connect Sync](https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/whatis-azure-ad-connect-v2)** remains necessary for `&gt;150K`-object domains, `&gt;50K`-member groups, and complex cross-forest sync rules. "
            "Expand below or read the full verified 12-row parity matrix and YAML readiness checklist in [Microsoft Azure](azure.md#architectural-blueprint-microsoft-entra-connect-sync-vs-entra-cloud-sync-hybrid-identity-architecture-verified-feature-parity-and-migration-criteria).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Microsoft Entra ID · Active Directory · Entra Connect Sync · Entra Cloud Sync · Multi-Agent HA · Disconnected Forests · SSPR Writeback · Cloud-to-AD Groups</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_entra_connect_sync_vs_cloud_sync.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Official Decision Guide ↗](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/connect-to-cloud-sync-decision-guide){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔑 Cloud Sync Password Writeback ↗](https://learn.microsoft.com/en-us/entra/identity/authentication/tutorial-enable-cloud-sync-sspr-writeback){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔄 Expand Entra Connect Sync vs. Entra Cloud Sync Blueprint (Verified Parity, Limits &amp; Migration)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Entra Connect Sync vs. Entra Cloud Sync Architecture Blueprint by Nubenetes](images/nubenetes_entra_connect_sync_vs_cloud_sync.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_entra_connect_sync_vs_cloud_sync.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Entra Connect Sync vs. Entra Cloud Sync\" }\n\n"
            "</div>\n\n"
            "1. **Server-Based vs. Cloud-Managed Multi-Agent Architecture**: **Connect Sync** runs on an on-prem Windows Server (manual Staging Server + manual upgrades), whereas **Cloud Sync** is managed inside the Entra admin center with lightweight active-active agents, automatic failover, auto-updates, and native **disconnected M&amp;A forest** sync.\n"
            "2. **Verified Feature Parity (Correcting Outdated Myths)**: Contrary to older charts, **Cloud Sync supports SSPR Password Writeback**, **Group Writeback V1**, **Cloud-to-AD Group Provisioning**, **Exchange Hybrid**, and **Device Sync** (enabled separately); **Connect Sync** leads on scale (**`Unlimited`** vs. `150K` objects/domain, **`250K`** vs. `50K` group members) and cross-forest attribute merging.\n"
            "3. **Side-by-Side Coexistence &amp; Migration Pitfalls**: Both engines can coexist on **non-overlapping OUs/forests** during phased migrations — deploy `>= 2` Cloud Sync agents, check guided-migration device-sync blockers first, and replace legacy Device Writeback with **Cloud Kerberos Trust**.\n\n"
            "👉 [**Explore the full 12-row parity matrix, coexistence rules &amp; YAML checklist in Microsoft Azure →**](azure.md#architectural-blueprint-microsoft-entra-connect-sync-vs-entra-cloud-sync-hybrid-identity-architecture-verified-feature-parity-and-migration-criteria) · [📘 **Official Decision Guide** ↗](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/connect-to-cloud-sync-decision-guide)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure Zero-Trust Identity Blueprint: Secretless Cross-Tenant Authentication With Managed Identities, Federated Credentials and Container Apps\n\n"
            "!!! info \"Authenticate Azure Container Apps, Functions, Automation and AKS Across Entra Tenants With Zero Client Secrets or Certs\"\n"
            "    Use **Microsoft Entra Workload Identity Federation for Managed Identities** to eliminate static cross-tenant secrets and PFX expiry outages (`€0.00` extra exchange cost): attach a **Tenant A User-Assigned Managed Identity (UAMI)**, bind its **Principal (Object) ID** as a **Federated Identity Credential (`api://AzureADTokenExchange`)** on a **Multitenant App Registration (`AzureADMultipleOrgs`)**, consent a **Tenant B Enterprise App** with least-privilege RBAC, and call Tenant B via **`ClientAssertionCredential`**. "
            "Expand below or read the complete CLI walkthrough, Python/.NET code, `AADSTS` error matrix, and when NOT to use it in [Microsoft Azure](azure.md#architectural-blueprint-secretless-cross-tenant-authentication-on-azure-managed-identities-multitenant-app-registrations-workload-identity-federation-and-azure-container-apps).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Cross-Tenant · UAMI · Multitenant App · FIC · api://AzureADTokenExchange · Bicep &amp; IaC · Container Apps · Zero Secrets</span>\n\n"
            "[🔐 Open Full-Page Diagram ↗](images/nubenetes_azure_cross_tenant_managed_identity_federation.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Secretless Cross-Tenant Azure Auth Blueprint (6-Step Flow, Container Apps Tutorial &amp; Decision Matrix)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Secretless Cross-Tenant Authentication on Azure — Managed Identities, Multitenant Apps and Entra Workload Identity Federation by Nubenetes](images/nubenetes_azure_cross_tenant_managed_identity_federation.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_cross_tenant_managed_identity_federation.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Secretless Cross-Tenant Authentication on Azure\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Secretless Cross-Tenant Azure Auth: Managed Identity & WIF — NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_azure_cross_tenant_wif_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=mAe2wUp4dUE&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the Azure Cross-Tenant Identity Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**Podcast (EN)** ↗](https://www.youtube.com/watch?v=mAe2wUp4dUE&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**13-Part Azure Cross-Tenant Identity Playlist (`PLXtR-bPJqsng`)** ↗](https://www.youtube.com/playlist?list=PLXtR-bPJqsng)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Autenticación Cross-Tenant Sin Secretos en Azure (ES) — Podcast NotebookLM por Nubenetes](images/nubenetes_azure_cross_tenant_wif_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=cFwPqIiMjBA&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español** ↗](https://www.youtube.com/watch?v=cFwPqIiMjBA&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **6-Step `api://AzureADTokenExchange` Flow ([Microsoft Learn](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-config-app-trust-managed-identity), [Cloudtips Guide](https://cloudtips.nl/cross-tenant-authentication-with-azure-container-apps-managed-identity-and-federated-credentials-361f02cf17a2))**: Tenant A's UAMI mints a short-lived signed JWT (`iss` = Tenant A v2.0, `sub` = UAMI Object ID), presented as `client_assertion` to Tenant B to receive a scoped Storage, Key Vault, ARM, or Graph token — zero secrets, instant Tenant B revocation.\n"
            "2. **Hands-On Container Apps, Python &amp; .NET Pattern ([Container Apps MI](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity), [ClientAssertionCredential](https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.clientassertioncredential?view=azure-python))**: Wrap `ManagedIdentityCredential` (`api://AzureADTokenExchange/.default`) inside `ClientAssertionCredential` for auto-refreshing tokens, keep 1 multitenant app per workload boundary, and decode `AADSTS700211`/`700213`/`7000229`/`50194` fast.\n"
            "3. **When to Use vs. Avoid ([Azure Lighthouse](https://learn.microsoft.com/en-us/azure/lighthouse/overview), [Entra Cross-Tenant](https://learn.microsoft.com/en-us/entra/external-id/cross-tenant-access-overview))**: Ideal for ISV/SaaS control planes, M&amp;A subsidiaries, central SOC/FinOps collectors, and multi-tenant AI agents; **skip** for same-tenant apps (direct MI RBAC), broad MSP subscription management (**Azure Lighthouse + PIM**), human access (**Entra B2B**), or on-prem K8s (**SPIFFE/SPIRE**).\n\n"
            "👉 [**Explore the full hands-on tutorial, CLI, Python/.NET code &amp; decision matrix in Microsoft Azure →**](azure.md#architectural-blueprint-secretless-cross-tenant-authentication-on-azure-managed-identities-multitenant-app-registrations-workload-identity-federation-and-azure-container-apps)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure IAM Blueprint: Authentication vs. Authorization and the Azure RBAC Triad (Who, What, Where and Least Privilege)\n\n"
            "!!! info \"Authenticate With Entra ID (`AuthN`) — Grant Least-Privilege Access With the Azure RBAC Triad (`AuthZ`)\"\n"
            "    A valid **Microsoft Entra ID** token proves *who* an identity is, never *what* it can touch. Pair **Managed Identities** or **OIDC Workload Identity Federation** with exact **Control Plane (`actions`)** vs. **Data Plane (`dataActions`)** roles bound to the narrowest scope (`MG → Subscription → RG → Resource`) — e.g., **`Storage Blob Data Reader @ Storage Account`**, never **`Contributor @ Subscription`**. "
            "Expand below or read the full Azure CLI, Bicep IaC, ABAC conditions, and PIM pitfalls in [Microsoft Azure](azure.md#architectural-blueprint-azure-authentication-vs-authorization-and-the-azure-rbac-triad-control-plane-vs-data-plane-scope-hierarchy-and-least-privilege).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure IAM · AuthN vs. AuthZ · Managed Identity &amp; OIDC · Azure RBAC Triad · Control vs. Data Plane · ABAC &amp; PIM · Least Privilege</span>\n\n"
            "[🔐 Open Full-Page Diagram ↗](images/nubenetes_azure_authn_vs_authz_rbac_triad.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Azure AuthN vs. AuthZ &amp; RBAC Triad Blueprint (Who, What, Where &amp; Least Privilege)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Authentication vs. Authorization and the Azure RBAC Triad by Nubenetes](images/nubenetes_azure_authn_vs_authz_rbac_triad.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_authn_vs_authz_rbac_triad.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Authentication vs. Authorization and the Azure RBAC Triad\" }\n\n"
            "</div>\n\n"
            "1. **Authentication (`AuthN` — Get an Identity Token)**: Compare **Azure CLI (`az login`)** for interactive local dev, **Service Principals** (prefer **Workload Identity Federation / OIDC** or certs over static secrets), and **Managed Identities** (zero stored credentials for Azure-hosted workloads).\n"
            "2. **The Azure RBAC Triad (`WHO × WHAT × WHERE`)**: Evaluate every assignment across **Security Principal** (`User | Group | SPN | MI`), **Role &amp; Permission Plane** (Control Plane `actions` like `Reader`/`Contributor` vs. Data Plane `dataActions` like `Storage Blob Data Reader`), and the **4-level Scope Hierarchy** (`MG → Subscription → RG → Resource`).\n"
            "3. **Anti-Pattern vs. Production Best Practice**: Avoid **`Contributor @ Subscription`** (wide blast radius, wrong plane, Shared Key risk). Assign **`Storage Blob Data Reader @ Storage Account`** to a **Managed Identity** with **`allowSharedKeyAccess: false`**, manage humans via **Entra Groups + PIM**, and add **ABAC Conditions** for container/tag scoping.\n\n"
            "👉 [**Explore the full Azure RBAC comparison, CLI/Bicep IaC &amp; 5 pitfalls in Microsoft Azure →**](azure.md#architectural-blueprint-azure-authentication-vs-authorization-and-the-azure-rbac-triad-control-plane-vs-data-plane-scope-hierarchy-and-least-privilege)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Microsoft Entra Conditional Access Blueprint: Block High-Risk Service Principals (Managed Policy, Report-Only Audit and Secretless Migration)\n\n"
            "!!! info \"Prevent Stolen App Secret Abuse Before Microsoft Auto-Enables `Report-only` → `On` (Week of Jan 21, 2027)\"\n"
            "    The Microsoft-managed Conditional Access policy **[`Block high-risk service principals`](https://learn.microsoft.com/en-us/entra/identity/conditional-access/managed-policies)** automatically blocks token requests from **single-tenant service principals** rated **High Risk** by **Microsoft Entra ID Protection**. Untouched policies in **`Report-only`** auto-enable during the **week of January 21, 2027** — audit **Service Principal Sign-ins → Report-only** first to avoid breaking legacy automation pipelines. "
            "Expand below or read the full KQL query, Graph check, and 5 pitfalls in [Microsoft Azure](azure.md#architectural-blueprint-microsoft-managed-conditional-access-block-high-risk-service-principals-and-pre-enforcement-workload-identity-readiness).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Microsoft Entra ID · Conditional Access · Microsoft-Managed Policy · Block High-Risk Service Principals · Report-Only · Entra ID Protection · Zero-Trust</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_entra_block_high_risk_service_principals_ca.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Official Managed Policies Docs ↗](https://learn.microsoft.com/en-us/entra/identity/conditional-access/managed-policies){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚨 Expand Microsoft-Managed CA Policy: Block High-Risk Service Principals (Report-Only Audit &amp; Readiness)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft-Managed Conditional Access: Block High-Risk Service Principals by Nubenetes](images/nubenetes_entra_block_high_risk_service_principals_ca.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_entra_block_high_risk_service_principals_ca.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Block High-Risk Service Principals\" }\n\n"
            "</div>\n\n"
            "1. **Auto-Enabling Protection for Single-Tenant SPNs**: Evaluates **Entra ID Protection** service principal risk (leaked credentials, suspicious sign-ins) across all resources/client apps and transitions untouched **`Report-only`** policies to **`On`** (week of Jan 21, 2027) — only state and exclusions are editable.\n"
            "2. **Pre-Enforcement Audit Workflow**: Inspect `Entra ID > Conditional Access > Policies` (`Created by: MICROSOFT` → **Policy impact** tab) and **`Service principal sign-ins > Report-only`** (plus `AADServicePrincipalSignInLogs` KQL) to identify any automation apps that would break.\n"
            "3. **Critical Blind Spots &amp; Long-Term Fix**: **Multitenant service principals are NOT covered** (even when High Risk), never leave permanent blind exclusions instead of rotating leaked secrets, and migrate static App Registration secrets to **Managed Identities** or **Workload Identity Federation (`OIDC`)**.\n\n"
            "👉 [**Explore the full scope table, KQL/Graph audit queries &amp; 5 pitfalls in Microsoft Azure →**](azure.md#architectural-blueprint-microsoft-managed-conditional-access-block-high-risk-service-principals-and-pre-enforcement-workload-identity-readiness) · [📘 **Official Managed Policies Docs** ↗](https://learn.microsoft.com/en-us/entra/identity/conditional-access/managed-policies)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Multi-Cloud 3-Tier Architecture Security Checklist: AWS, Azure and GCP\n\n"
            "!!! info \"Your Database Should Not Know the Internet Exists — Side-by-Side Hardening Across AWS, Azure and GCP\"\n"
            "    Across every public cloud, 3-tier defense-in-depth isolates your public entrypoint, keeps application compute off the internet, and seals the database behind private backbone endpoints — yet **how** each cloud implements tier trust boundaries differs materially (`AWS SG-to-SG chains` vs. `Azure NSGs + ASGs + Private Link + NAT Gateway` vs. `GCP Global Edge LB + Service Account Firewalls + Proxy-Only Subnet + VPC Service Controls`). "
            "Expand below to inspect all three companion architecture diagrams and their cloud-native differences, or explore the complete checklists in [AWS Cloud](aws.md#architectural-blueprint-aws-3-tier-architecture-security-checklist), [Microsoft Azure](azure.md#architectural-blueprint-azure-3-tier-architecture-security-checklist), and [Google Cloud Platform](GoogleCloudPlatform.md#architectural-blueprint-gcp-3-tier-architecture-security-checklist).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Multi-Cloud 3-Tier Security · AWS (SG-to-SG) · Azure (NSG/ASG + Private Link) · GCP (SA Firewalls + PSC + VPC-SC)</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🟠 Diagram 1: AWS 3-Tier ↗](images/nubenetes_aws_3tier_security_checklist.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔵 Diagram 2: Azure 3-Tier ↗](images/nubenetes_azure_3tier_security_checklist.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🟢 Diagram 3: GCP 3-Tier ↗](images/nubenetes_gcp_3tier_security_checklist.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Multi-Cloud 3-Tier Security Checklists: AWS, Azure &amp; GCP (3 Companion Diagrams + Differences Matrix)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![3-Tier Architecture: AWS Security Checklist by Nubenetes](images/nubenetes_aws_3tier_security_checklist.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_3tier_security_checklist.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page AWS 3-Tier Security Checklist diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![3-Tier Architecture: Azure Security Checklist by Nubenetes](images/nubenetes_azure_3tier_security_checklist.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_3tier_security_checklist.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Azure 3-Tier Security Checklist diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![3-Tier Architecture: GCP Security Checklist by Nubenetes](images/nubenetes_gcp_3tier_security_checklist.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gcp_3tier_security_checklist.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page GCP 3-Tier Security Checklist diagram\" }\n\n"
            "</div>\n\n"
            "| Security Dimension | AWS | Microsoft Azure | Google Cloud (GCP) |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| **Public Edge &amp; WAF** | External [ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) (public subnet) + [AWS WAF](https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html) + [ACM](https://docs.aws.amazon.com/acm/latest/userguide/acm-overview.html) | [App Gateway WAF v2](https://learn.microsoft.com/en-us/azure/application-gateway/overview) (`AppGwSubnet` + `GatewayManager` NSG) + [Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates) | [Global External App LB](https://cloud.google.com/load-balancing/docs/https) (**outside VPC**, Anycast) + [Cloud Armor](https://cloud.google.com/armor/docs/cloud-armor-overview) |\n"
            "| **Tier Trust Mechanism** | Chained **[SG-to-SG](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)** IDs (`Ext ALB → Int ALB → EC2`) | **[NSGs](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) + [ASGs](https://learn.microsoft.com/en-us/azure/virtual-network/application-security-groups)** + explicit [NAT Gateway](https://learn.microsoft.com/en-us/azure/virtual-network/nat-gateway/nat-overview) | **[SA-Targeted Firewalls](https://cloud.google.com/firewall/docs/firewalls)** + Envoy **Proxy-Only Subnet** ([Internal LB](https://cloud.google.com/load-balancing/docs/l7-internal)) |\n"
            "| **No-SSH Ops &amp; Metadata** | [SSM Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) + **`IMDSv2`** | [Azure Bastion](https://learn.microsoft.com/en-us/azure/bastion/bastion-overview) (`:443`) + **`Metadata: true`** IMDS | **[IAP TCP Forwarding](https://cloud.google.com/iap/docs/using-tcp-forwarding)** (zero bastion) + **Metadata v1** |\n"
            "| **Zero-Internet Data Tier** | [DynamoDB VPC Gateway EP](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-ddb.html) + KMS + [PITR](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/PointInTimeRecovery.html) | [Cosmos DB Private Link](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview) + `disableLocalAuth` + [CMK](https://learn.microsoft.com/en-us/azure/cosmos-db/how-to-setup-cmk) + [PITR](https://learn.microsoft.com/en-us/azure/cosmos-db/continuous-backup-restore-introduction) | Firestore [PSC](https://cloud.google.com/vpc/docs/private-service-connect) + **[VPC-SC Perimeter](https://cloud.google.com/vpc-service-controls/docs/overview)** + [CMEK](https://cloud.google.com/firestore/docs/use-cmek) + [PITR](https://cloud.google.com/firestore/docs/pitr) |\n"
            "| **Audit, Flows &amp; Detection** | [CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html) · [VPC Flow](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [GuardDuty](https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html) | [Activity Log](https://learn.microsoft.com/en-us/azure/azure-monitor/essentials/activity-log) · [VNet Flow](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview) · [Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction) | [Cloud Audit](https://cloud.google.com/logging/docs/audit) · [VPC Flow](https://cloud.google.com/vpc/docs/flow-logs) · [Security Command Center](https://cloud.google.com/security-command-center/docs/concepts-security-command-center-overview) |\n\n"
            "👉 **Full Cloud Checklists:** [**AWS 3-Tier Blueprint →**](aws.md#architectural-blueprint-aws-3-tier-architecture-security-checklist) · [**Azure 3-Tier Blueprint →**](azure.md#architectural-blueprint-azure-3-tier-architecture-security-checklist) · [**GCP 3-Tier Blueprint →**](GoogleCloudPlatform.md#architectural-blueprint-gcp-3-tier-architecture-security-checklist)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure Defense-in-Depth Security Checklist: App Gateway WAF, App Service, Private AKS and Private Data Tier\n\n"
            "!!! info \"Day-1 Azure Security Layers: Identity → Network → Workload → Data → Governance → Monitoring\"\n"
            "    Secure **[Microsoft Azure](https://learn.microsoft.com/en-us/security/zero-trust/zero-trust-overview)** applications across all tiers from Day 1—combining **[Application Gateway WAF v2](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/ag-overview)**, **[DDoS Protection](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview)**, and optional **[Azure Front Door](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview)** at the edge; **[App Service (VNet Integration)](https://learn.microsoft.com/en-us/azure/app-service/overview-vnet-integration)** or **[Private AKS](https://learn.microsoft.com/en-us/azure/aks/private-clusters)** + **[Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview)** + **ACR/Defender** scanning in private app subnets; **[Private Endpoints](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview)** across **Azure SQL (`TDE`)**, **[Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/soft-delete-blob-overview)**, and **Cosmos DB**; plus **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**, **[Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction)**, **[Log Analytics](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview)**, and **[Tags &amp; Cost Governance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/overview-cost-management)**. "
            "Expand below or inspect the full 4-tier checklist &amp; CLI hardening commands in [Microsoft Azure](azure.md#architectural-blueprint-azure-defense-in-depth-security-checklist-app-service-private-aks-sql-storage-and-cosmos-db).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Security Checklist · Terraform/Bicep · App GW WAF + DDoS + Front Door · VNet App Service / Private AKS · SQL/Storage/Cosmos Private Link · Zero Trust</span>\n\n"
            "[🛡️ Open Full-Page Diagram ↗](images/nubenetes_azure_defense_in_depth_security_checklist.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Azure Defense-in-Depth Security Checklist (PaaS, Private AKS, Data Tier &amp; Cross-Cutting Controls)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Defense-in-Depth Security Checklist: Presentation, Application and Data Tiers by Nubenetes](images/nubenetes_azure_defense_in_depth_security_checklist.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_defense_in_depth_security_checklist.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Defense-in-Depth Security Checklist\" }\n\n"
            "</div>\n\n"
            "1. **Presentation &amp; Application Tiers ([App Gateway WAF](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/ag-overview), [DDoS](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview), [Front Door](https://learn.microsoft.com/en-us/azure/frontdoor/front-door-overview), [App Service VNet](https://learn.microsoft.com/en-us/azure/app-service/overview-vnet-integration), [Private AKS](https://learn.microsoft.com/en-us/azure/aks/private-clusters))**\n"
            "    - Terminate HTTPS (`443` / TLS `1.2+`) at WAF v2 (optionally fronted by Azure Front Door), restrict ingress with NSGs, isolate workloads cleanly inside private subnets with Managed Identity, **[Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview)**, and ACR + Defender image scanning.\n"
            "2. **Private Data Tier &amp; Cross-Cutting Governance ([Private Link](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview), [SQL TDE](https://learn.microsoft.com/en-us/azure/azure-sql/database/transparent-data-encryption-tde-overview), [Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview), [Log Analytics](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview))**\n"
            "    - Seal **Azure SQL** (`TDE` + `CMK`), **Storage** (`Soft Delete`), and **Cosmos DB** behind Private Endpoints with public access disabled and Entra RBAC enforced, backed by Defender for Cloud, centralized Log Analytics, and Tags/FinOps controls.\n"
            "3. **Production Pitfall to Avoid**: Right-size **[DDoS IP Protection vs. VNet Network Protection](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-overview)** for FinOps efficiency, link **Private DNS Zones** for Private AKS and Private Endpoints, and set `allow-shared-key-access false` so static storage/Cosmos keys cannot bypass Entra ID.\n\n"
            "👉 [**Explore the full Azure Defense-in-Depth Security Checklist &amp; CLI hardening in Azure →**](azure.md#architectural-blueprint-azure-defense-in-depth-security-checklist-app-service-private-aks-sql-storage-and-cosmos-db)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Microsoft Cloud Adoption Framework (CAF) for AI Agents: Azure Landing Zones, Agent 365, Defender, Entra, Purview and Foundry IQ\n\n"
            "!!! info \"Extend Your Existing Azure Landing Zone Foundations — Do Not Reinvent Cloud Architecture for AI Agents\"\n"
            "    **[Microsoft's Cloud Adoption Framework (`CAF`) for AI Agents](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/architecture-governance)** lays out the enterprise pattern for moving agents safely into production: unify **Microsoft Agent 365**, **Microsoft Defender**, **Microsoft Entra Agent ID**, and **Microsoft Purview** across existing **Platform** and **Workload Landing Zones**, and attach **Microsoft Foundry / Foundry IQ** selectively only to workloads that need AI. "
            "Expand below or read the full decision tree, 5 risk-based governance pillars, and YAML baseline in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-microsoft-cloud-adoption-framework-caf-for-ai-agents-azure-landing-zone-architecture-and-enterprise-governance).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Microsoft CAF · Azure Landing Zones · Microsoft Agent 365 · Defender · Entra Agent ID · Purview · Microsoft Foundry &amp; Foundry IQ · AI Governance</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_microsoft_caf_ai_agents_landing_zone_governance.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Official CAF Guide ↗](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/architecture-governance){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏛️ Expand Microsoft CAF for AI Agents: Azure Landing Zones, Agent 365, Defender, Entra, Purview &amp; Foundry IQ</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Cloud Adoption Framework (CAF) for AI Agents — Azure Landing Zone Architecture and Enterprise Governance by Nubenetes](images/nubenetes_microsoft_caf_ai_agents_landing_zone_governance.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_microsoft_caf_ai_agents_landing_zone_governance.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft CAF for AI Agents\" }\n\n"
            "</div>\n\n"
            "1. **Extend Existing Azure Landing Zones (No Parallel AI Management Groups)**: Extend **Platform Landing Zone** Azure Policy baselines for AI/Foundry infrastructure, place agent resources inside **Workload Landing Zone** subscriptions (even shared multi-team agent platforms), and attach **Microsoft Foundry + Foundry IQ** selectively to workloads needing AI.\n"
            "2. **CAF Decision Tree &amp; 5 Risk-Based Governance Pillars (`2.1`–`2.5`)**: Choose deterministic code/ML → SaaS Copilot agents → custom build (`Copilot Studio`, `Foundry PaaS`, `GPUs/AKS`; default **Single-Agent**), governed by **Responsible AI (`HITL`)**, **Sovereignty**, **Centralized Control (`Agent 365 Registry`)**, **Data Governance (`Purview`)**, and **Security (`Entra Agent ID` + `Defender`)**.\n"
            "3. **Production Pitfalls to Avoid**: Do not confuse centralized inventory visibility with central approval bottlenecks, never grant maximum platform rights instead of task-scoped least-privilege agent identities, and verify geographic/sovereignty boundaries across models and connected external tools.\n\n"
            "👉 [**Explore the full CAF decision tree, 5 governance pillars &amp; YAML baseline in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-microsoft-cloud-adoption-framework-caf-for-ai-agents-azure-landing-zone-architecture-and-enterprise-governance) · [📘 **Official CAF Reference** ↗](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ai-agents/architecture-governance)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## Autoscaling, Cloud Container Platforms and Kubernetes Networking\n\n"
            "### Kubernetes Autoscaling Blueprint: HPA vs. VPA vs. Cluster Autoscaler\n\n"
            "!!! info \"More Pods (HPA) vs. Bigger Pods (VPA) vs. More Nodes (Cluster Autoscaler)\"\n"
            "    All three Kubernetes autoscalers scale differently: **[HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** adds pod replicas for spiky stateless traffic (`ceil(2 × 90 ÷ 60) = 3`), **[VPA](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler)** right-sizes pod CPU/memory requests (`Recommender` → `Updater` → `Admission Controller`, complemented by **[In-Place Pod Resize](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)**), and **[Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler)** (or **[Karpenter](https://karpenter.sh/docs/)**) adds nodes when pods stall in `Pending` and removes ~10m-idle nodes. Pair **HPA + CA** for spikes, and never run HPA and VPA on the same CPU/memory metric. "
            "Expand below or read the full scaling matrix in [Kubernetes Autoscaling](kubernetes-autoscaling.md#architectural-blueprint-kubernetes-autoscaling-hpa-vs-vpa-vs-cluster-autoscaler).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Kubernetes Autoscaling · HPA (More Pods) · VPA (Bigger Pods) · Cluster Autoscaler (More Nodes) · KEDA &amp; Karpenter</span>\n\n"
            "[📈 Open Full-Page Diagram ↗](images/nubenetes_kubernetes_hpa_vpa_cluster_autoscaler.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📈 Expand Kubernetes HPA vs. VPA vs. Cluster Autoscaler Diagram &amp; Rules</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![HPA vs. VPA vs. Cluster Autoscaler in Kubernetes — More Pods vs. Bigger Pods vs. More Nodes by Nubenetes](images/nubenetes_kubernetes_hpa_vpa_cluster_autoscaler.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubernetes_hpa_vpa_cluster_autoscaler.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: HPA vs. VPA vs. Cluster Autoscaler\" }\n\n"
            "</div>\n\n"
            "1. **HPA — More Pods ([HPA Docs](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/), [KEDA](https://keda.sh/docs/latest/))**\n"
            "    - Queries [Metrics Server](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/) (or KEDA event triggers), calculates desired replicas (`ceil(2 × 90 ÷ 60) = 3`), and scales the Deployment/ReplicaSet horizontally for spiky stateless workloads.\n"
            "2. **VPA — Bigger Pods ([VPA Docs](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler), [In-Place Resize](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/))**\n"
            "    - Recommender analyzes usage history (`cpu: 250m → 500m`, `mem: 256Mi → 512Mi`), Updater evicts old Pods, and the Admission Controller sets right-sized requests on re-creation.\n"
            "3. **Cluster Autoscaler — More Nodes &amp; Golden Pairing Rule ([CA Docs](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler), [Karpenter](https://karpenter.sh/docs/))**\n"
            "    - Detects `Pending` pods (`Insufficient CPU`) and provisions new cloud nodes (reclaiming idle nodes after ~10 minutes). Pair **HPA + CA** for spikes; keep VPA in `Off` mode when HPA scales on CPU/memory.\n\n"
            "👉 [**Explore the full HPA vs. VPA vs. Cluster Autoscaler blueprint in Autoscaling →**](kubernetes-autoscaling.md#architectural-blueprint-kubernetes-autoscaling-hpa-vs-vpa-vs-cluster-autoscaler) · [**View 7-Stage Pod Lifecycle →**](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Node Autoscaling Blueprint: How Karpenter Scales Kubernetes Nodes (6-Step Lifecycle)\n\n"
            "!!! info \"HPA Scales Replicas · VPA Adjusts Requests · Karpenter Scales and Consolidates Infrastructure\"\n"
            "    **[Karpenter](https://karpenter.sh/docs/)** ([AWS EKS Best Practices](https://docs.aws.amazon.com/eks/latest/best-practices/karpenter.html), **[Azure AKS NAP](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision)**) executes a continuous 6-step loop — **Steady State** → **Workload Surge** (`Pending`) → **Provision** (evaluating **[NodePools](https://karpenter.sh/docs/concepts/nodepools/)** and **[Scheduling Constraints](https://karpenter.sh/docs/concepts/scheduling/)**) → **Schedule** → **Scale Down** → **[Consolidate](https://karpenter.sh/docs/concepts/disruption/)** — replacing oversized or empty VMs with right-sized compute, provided container **`resources.requests`** are calibrated accurately. "
            "Expand below or read the full FinOps breakdown in [Kubernetes Autoscaling](kubernetes-autoscaling.md#architectural-blueprint-how-karpenter-scales-kubernetes-nodes-6-step-lifecycle-and-finops-consolidation).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Karpenter · 6-Step Node Lifecycle · NodePool &amp; NodeClaim · Consolidation · EKS &amp; AKS NAP</span>\n\n"
            "[⚙️ Open Full-Page Diagram ↗](images/nubenetes_karpenter_node_autoscaling_lifecycle.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚙️ Expand How Karpenter Scales Kubernetes Nodes (6-Step Lifecycle &amp; FinOps) Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![How Karpenter Scales Kubernetes Nodes — 6-Step Lifecycle (Steady, Surge, Provision, Schedule, Scale Down, Consolidate) and FinOps Consolidation by Nubenetes](images/nubenetes_karpenter_node_autoscaling_lifecycle.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_karpenter_node_autoscaling_lifecycle.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: How Karpenter Scales Kubernetes Nodes\" }\n\n"
            "</div>\n\n"
            "1. **Scale Out Path (`Steady → Surge → Provision → Schedule`)**\n"
            "    - When demand pushes new Pods into `Pending`, **[Karpenter](https://karpenter.sh/docs/)** inspects `resources.requests` and **[NodePool](https://karpenter.sh/docs/concepts/nodepools/)** constraints to create a right-sized `NodeClaim` directly from cloud APIs so `kube-scheduler` binds Pods rapidly.\n"
            "2. **FinOps Path (`Scale Down → Consolidate`)**\n"
            "    - When replicas drop and nodes go idle or half-empty, **[Karpenter Disruption](https://karpenter.sh/docs/concepts/disruption/)** terminates empty nodes and swaps oversized nodes for cheaper fit-for-purpose instances while honoring `PodDisruptionBudgets`.\n"
            "3. **Clear Split &amp; Resource Request Guardrail**\n"
            "    - **HPA** scales replicas, **VPA** tunes `requests`, and **Karpenter** optimizes cloud nodes across **[EKS](https://docs.aws.amazon.com/eks/latest/best-practices/karpenter.html)** &amp; **[AKS NAP](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision)** — keep [Pod resource requests](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) accurate so node selection stays cost-optimal.\n\n"
            "👉 [**Explore the full 6-Step Karpenter Lifecycle &amp; FinOps blueprint in Autoscaling →**](kubernetes-autoscaling.md#architectural-blueprint-how-karpenter-scales-kubernetes-nodes-6-step-lifecycle-and-finops-consolidation) · [**Compare HPA vs. VPA vs. CA →**](kubernetes-autoscaling.md#architectural-blueprint-kubernetes-autoscaling-hpa-vs-vpa-vs-cluster-autoscaler)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Event-Driven and Scale-to-Zero Autoscaling: KEDA vs. HPA vs. VPA vs. Knative\n\n"
            "!!! info \"Scale Queues and Bursty HTTP From Zero to Peak Safely — Pair HPA Stability With KEDA `ScaledObject` and Knative Concurrency\"\n"
            "    Native **[HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** keeps stateless APIs warm (`>= 1` Pod), while **[KEDA (`CNCF Graduated`)](https://keda.sh/docs/latest/)** triggers `0 → N` scaling from `65+` queue/stream/PromQL/cron sources (`ScaledObject` &amp; batch `ScaledJob`), and **[Knative Serving (`CNCF Incubating`)](https://knative.dev/docs/)** scales synchronous HTTP/gRPC workloads `0 → N` via `Activator` buffering and per-request concurrency. "
            "Expand below or inspect the full YAML reference in [Autoscaling](kubernetes-autoscaling.md#architectural-blueprint-event-driven-and-scale-to-zero-autoscaling-keda-vs-hpa-vs-vpa-vs-knative).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">KEDA (CNCF Graduated) · HPA v2 · VPA (Off Mode) · Knative Serving · Scale-to-Zero · ScaledJob</span>\n\n"
            "[📈 Open Full-Page Diagram ↗](images/nubenetes_keda_event_driven_autoscaling_vs_hpa_knative.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚡ Expand Event-Driven &amp; Scale-to-Zero Autoscaling Blueprint (KEDA vs. HPA vs. VPA vs. Knative)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Event-Driven and Scale-to-Zero Autoscaling on Kubernetes: KEDA vs. HPA vs. VPA vs. Knative by Nubenetes](images/nubenetes_keda_event_driven_autoscaling_vs_hpa_knative.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_keda_event_driven_autoscaling_vs_hpa_knative.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Event-Driven & Scale-to-Zero Autoscaling\" }\n\n"
            "</div>\n\n"
            "1. **Queue &amp; Batch Event Scaling ([KEDA](https://keda.sh/docs/latest/) `ScaledObject` &amp; `ScaledJob`)**\n"
            "    - Activates `0 → 1` on Kafka lag, SQS, Azure Service Bus, RabbitMQ, or PromQL thresholds, delegates `1 → N` math cleanly to `HPA v2`, and suspends back to `0` after `cooldownPeriod`.\n"
            "2. **Serverless HTTP Concurrency ([Knative Serving](https://knative.dev/docs/) `Activator` + `KPA`)**\n"
            "    - Buffers cold HTTP calls in `Activator`, scales on exact `containerConcurrency` (`queue-proxy`), and keeps heavy JVM/LLM endpoints at `min-scale: 1` during business hours.\n"
            "3. **Production Pitfall to Avoid**: Always authenticate KEDA scalers with `TriggerAuthentication` (Workload Identity), cap `maxReplicaCount` to protect downstream RDS/DBs, and keep `VPA` strictly in `Off` mode when HPA/KEDA manages replicas.\n\n"
            "👉 [**Explore the full Event-Driven &amp; KEDA ScaledObject blueprint in Autoscaling →**](kubernetes-autoscaling.md#architectural-blueprint-event-driven-and-scale-to-zero-autoscaling-keda-vs-hpa-vs-vpa-vs-knative)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AWS Production Blueprint: Gold-Standard EKS Auto Mode Architecture (Karpenter, KEDA, Argo CD, LGTM and 2027 Roadmap)\n\n"
            "!!! info \"Dual-Diagram Reference Architecture for Lean Teams — Dec 2026 State of the Art and What Comes Next in 2027\"\n"
            "    Pair **[AWS Global Accelerator](https://docs.aws.amazon.com/global-accelerator/latest/dg/what-is-global-accelerator.html)** + **[AWS WAF](https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html)** + **[EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)** (built-in **[Karpenter](https://karpenter.sh/docs/)**, Bottlerocket OS, **[Gateway API](https://gateway-api.sigs.k8s.io/)**, **[Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)**) with **[KEDA](https://keda.sh/docs/2.21/)** RPS/latency scaling, **[Argo CD v3.6](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)**, **[Kyverno](https://kyverno.io/docs/introduction/)**, **[RDS Proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html)**, and an isolated **self-managed LGTM stack** fed by **[Grafana Alloy](https://grafana.com/docs/alloy/latest/)** onto S3 via **[VPC Gateway Endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)** (`€0.00` NAT tax). "
            "Expand both diagrams below or read the nested layered guide and YAML manifests in **[Amazon Web Services](aws.md#architectural-blueprint-gold-standard-production-kubernetes-on-aws-eks-auto-mode-karpenter-keda-argo-cd-and-self-managed-lgtm-2026-to-2027)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">AWS EKS Auto Mode · Built-in Karpenter · KEDA · Argo CD v3.6 · Self-Managed LGTM + Alloy · RDS Proxy · 2026–2027</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Architecture Topology ↗](images/nubenetes_aws_eks_auto_mode_gold_standard_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔍 2026–2027 Upgrades &amp; FinOps ↗](images/nubenetes_aws_eks_auto_mode_2026_2027_evolution_finops.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☁️ Expand Gold-Standard AWS EKS Auto Mode Dual Diagrams (Topology + 2026–2027 FinOps &amp; Roadmap)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Gold-Standard Production Kubernetes on AWS — EKS Auto Mode Reference Architecture by Nubenetes](images/nubenetes_aws_eks_auto_mode_gold_standard_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_eks_auto_mode_gold_standard_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AWS EKS Auto Mode Architecture Topology\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AWS EKS Auto Mode Gold Standard — Why Each Component, Dec 2026 Upgrades and 2027 Roadmap by Nubenetes](images/nubenetes_aws_eks_auto_mode_2026_2027_evolution_finops.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_eks_auto_mode_2026_2027_evolution_finops.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AWS EKS Auto Mode Dec 2026 Upgrades and 2027 Roadmap\" }\n\n"
            "</div>\n\n"
            "1. **EKS Auto Mode + Built-In Karpenter + Gateway API (`~12%` Fee Math)**: Eliminates critical system node groups, Bottlerocket patching, and controller Helm glue while picking `Spot`/`On-Demand` + `AMD64`/`Graviton4` via simple `NodePool` + `nodeSelector`; re-evaluate self-managed Karpenter at `100+` nodes since the `~12%` fee is billed on On-Demand equivalent.\n"
            "2. **KEDA + Argo CD v3.6 + Kyverno + RDS Proxy**: Scale on RPS, `p95` latency, or queue depth (avoiding late CPU HPA &amp; CFS throttling), sync fleets with `App of Apps` + `ApplicationSets` (`Server-Side Diff`, `~70%` lower RAM), enforce `Kyverno` + native `CEL`, and absorb connection bursts via **RDS Proxy**.\n"
            "3. **Self-Managed LGTM + Grafana Alloy + Zero-NAT S3 &amp; 2027 Roadmap**: Cut SaaS APM bills `60–80%` on a tainted Graviton4 NodePool backed by S3 **VPC Gateway Endpoints** (`€0.00` NAT tax), replace deprecated Promtail with **Alloy** + Tail Sampling, and design today for K8s `1.38/1.39` In-Place Resize, `DRA`, VPC Lattice, and Graviton4/5.\n\n"
            "👉 [**Explore the full nested architecture guide, trade-off matrix &amp; YAML manifests in AWS →**](aws.md#architectural-blueprint-gold-standard-production-kubernetes-on-aws-eks-auto-mode-karpenter-keda-argo-cd-and-self-managed-lgtm-2026-to-2027)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Migration and FinOps Blueprint: VMs and Docker vs. Serverless Containers vs. Kubernetes\n\n"
            "!!! info \"When to Switch from 1–2 VMs + Docker/Podman to Serverless Containers or AKS / EKS / GKE / OpenShift\"\n"
            "    Running `Nginx + App + AI Engine + Kafka + DB` on 1–2 VMs via **[Docker Compose](https://docs.docker.com/compose/) / [Podman](https://podman.io/docs)** and **[Bitbucket Pipelines](https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/)** minimizes early cost (`~€40–€250/mo`), whereas jumping directly to Kubernetes incurs a fixed control-plane, NAT, and multi-AZ baseline tax (`~€450+/mo`). Know the exact **FinOps crossover**, **volumetry triggers**, when to use **Serverless Containers** ([ACA](https://learn.microsoft.com/en-us/azure/container-apps/overview) / [Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run) / [Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)), and how to decouple state first before migrating to **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)**, **[EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)**, **[GKE](https://cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview)**, **[OpenShift](https://www.redhat.com/en/technologies/cloud-computing/openshift)**, or **[K3s](https://docs.k3s.io/)**. "
            "Expand below, read the full playbook in [Managed Kubernetes in Public Cloud](managed-kubernetes-in-public-cloud.md#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes), or watch the [28-Part Video Masterclass (YouTube Playlist)](https://www.youtube.com/playlist?list=PLfL-UbeVCZqs) and [26-Min Deep Dive Podcast](https://www.youtube.com/watch?v=yDesSwJUtwM&list=PLBMAtCXWYfZA).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">FinOps · 1–2 VMs + Docker/Podman · Serverless Containers · AKS / EKS / GKE / OpenShift</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Full-Page Diagram ↗](images/nubenetes_vm_docker_to_kubernetes_migration.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 28-Video Playlist ↗](https://www.youtube.com/playlist?list=PLfL-UbeVCZqs){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ 26-Min Podcast ↗](https://www.youtube.com/watch?v=yDesSwJUtwM&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">💶 Expand VMs + Docker to Serverless Containers &amp; Kubernetes FinOps Decision Blueprint (28-Part Playlist incl. Podcast)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![When to Switch from VMs and Docker/Podman to Serverless Containers or Kubernetes FinOps Blueprint by Nubenetes](images/nubenetes_vm_docker_to_kubernetes_migration.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_vm_docker_to_kubernetes_migration.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Scaling from 1–2 VMs and Docker to Serverless Containers and Kubernetes — 26-Minute NotebookLM Deep Dive Podcast by Nubenetes](images/nubenetes_vm_docker_to_kubernetes_podcast_cover.svg){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=yDesSwJUtwM&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 26-Min Deep Dive Podcast on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the **26-Min NotebookLM Podcast** on YouTube · 📺 Or explore the [**28-Part Video Masterclass Playlist** ↗](https://www.youtube.com/playlist?list=PLfL-UbeVCZqs)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Stage 1 vs. Inflection Points ([Docker Compose](https://docs.docker.com/compose/), [Podman](https://podman.io/docs), [Bitbucket Pipelines](https://support.atlassian.com/bitbucket-cloud/docs/get-started-with-bitbucket-pipelines/))**\n"
            "    - Stay on 1–2 VMs (`~€40–€250/mo`) for 1–8 services and 1 team; graduate when AI/Kafka causes noisy-neighbor DB OOMs, SSH deploys race across repos, or single-host outages violate SLAs.\n"
            "2. **Serverless Stepping Stone vs. K8s FinOps Crossover ([ACA](https://learn.microsoft.com/en-us/azure/container-apps/overview), [Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run), [Karpenter](https://karpenter.sh/docs/), [KEDA](https://keda.sh/docs/latest/), [OpenCost](https://www.opencost.io/docs/))**\n"
            "    - Use Serverless Containers (`5–25` apps) for scale-to-zero burst savings; adopt **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)/[EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)/[GKE](https://cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview)/[OpenShift](https://www.redhat.com/en/technologies/cloud-computing/openshift)** when `15+` services, GPU fleets, or `>60–100` steady vCPUs let Karpenter Spot bin-packing beat per-second premiums by `30–55%`.\n"
            "3. **Safe 4-Step Migration Path ([Argo CD](https://argo-cd.readthedocs.io/en/stable/), [FinOps Foundation](https://www.finops.org/framework/))**\n"
            "    - Decouple PostgreSQL &amp; Kafka off the app VM first, keep Bitbucket CI for signed OCI builds while moving CD to Argo CD GitOps, and enforce OpenCost + request limits from Day 1.\n\n"
            "👉 [**Explore the full FinOps thresholds and migration playbook in Managed Kubernetes →**](managed-kubernetes-in-public-cloud.md#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes) · [📺 **Watch 28-Part YouTube Masterclass (PLfL-UbeVCZqs)** ↗](https://www.youtube.com/playlist?list=PLfL-UbeVCZqs) · [🎙️ **26-Min Deep Dive Podcast** ↗](https://www.youtube.com/watch?v=yDesSwJUtwM&list=PLBMAtCXWYfZA) · [🎓 **Microsoft Learn: AKS for IT Admins (36 Eps)** ↗](https://www.youtube.com/playlist?list=PLfdgU1_-HAx8)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise Kubernetes Platform on Azure: Shared Multi-Tenant AKS Blueprint\n\n"
            "!!! info \"Architecting Shared Kubernetes Platforms on Azure — Kubernetes as an Internal Platform Product\"\n"
            "    Deploying a single cluster is easy — enabling dozens of product teams to ship independently on **[Azure Kubernetes Service (AKS)](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** requires a shared **Platform Engineering** model unifying a **[Backstage](https://backstage.io/docs/overview/what-is-backstage/) / Golden Paths IDP**, **multi-tenant AKS** (`Namespace`, `ResourceQuota`, `NetworkPolicy`, dedicated pools), **[Flux](https://fluxcd.io/flux/) / [Argo CD](https://argo-cd.readthedocs.io/en/stable/) GitOps**, **[Microsoft Entra Workload Identity](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)** + **[Azure Policy](https://learn.microsoft.com/en-us/azure/aks/use-azure-policy)** + **[Defender for Containers](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-containers-introduction)**, and **[NAP](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision) / [KEDA](https://learn.microsoft.com/en-us/azure/aks/keda-about) / [OpenCost](https://www.opencost.io/docs/) FinOps**. "
            "Expand below or read the complete 5-pillar reference and multi-cloud matrix in [Microsoft Azure](azure.md#architectural-blueprint-enterprise-shared-kubernetes-platforms-on-azure-aks).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Shared AKS · IDP &amp; Backstage · Multi-Tenancy · Flux / Argo CD · Entra ID &amp; Policy · FinOps</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_shared_aks_platform.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎓 MS Learn AKS Course (36 Eps) ↗](https://www.youtube.com/playlist?list=PLfdgU1_-HAx8){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☁️ Expand Shared Enterprise Kubernetes Platform on Azure (AKS) Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Enterprise Kubernetes Platform on Azure by Nubenetes showing Shared Multi-Tenant AKS Architecture, IDP, GitOps, Governance and FinOps Operations](images/nubenetes_azure_shared_aks_platform.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_shared_aks_platform.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Platform Engineering, IDP &amp; Multi-Tenancy ([Backstage](https://backstage.io/docs/overview/what-is-backstage/), [AVM](https://azure.github.io/Azure-Verified-Modules/), [Cluster Isolation](https://learn.microsoft.com/en-us/azure/aks/operator-best-practices-cluster-isolation))**\n"
            "    - Self-service Golden Paths and shared **[ACR](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro)**, **[Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview)**, and **[APIM](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts)** services across multi-tenant Non-Prod and HA Prod AKS clusters.\n"
            "2. **GitOps Reconciliation &amp; Zero-Trust Governance ([Flux v2](https://learn.microsoft.com/en-us/azure/azure-arc/kubernetes/conceptual-gitops-flux2), [Argo CD](https://argo-cd.readthedocs.io/en/stable/), [Entra Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview))**\n"
            "    - Declarative GitOps cluster state and progressive app rollouts paired with **[Azure Policy](https://learn.microsoft.com/en-us/azure/aks/use-azure-policy)**, **[Defender for Containers](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-containers-introduction)**, and CSI Key Vault secrets.\n"
            "3. **Platform Operations, Fleet &amp; FinOps ([NAP](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision), [KEDA](https://learn.microsoft.com/en-us/azure/aks/keda-about), [Fleet Manager](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/overview))**\n"
            "    - Centralized **[Container Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/containers/container-insights-overview)** telemetry, Karpenter/NAP autoscaling, multi-cluster lifecycle, and team cost allocation.\n\n"
            "👉 [**Explore the full 5-pillar Shared AKS Platform guide and multi-cloud matrix in Azure →**](azure.md#architectural-blueprint-enterprise-shared-kubernetes-platforms-on-azure-aks) · [🎓 **Official Microsoft Learn: AKS for IT Admins (36 Eps)** ↗](https://www.youtube.com/playlist?list=PLfdgU1_-HAx8) · [🎥 **Watch in Video Hub (Cloud Native Core)**](/videos/cloud-native/#azure-kubernetes-service-aks-for-it-admins)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure Container Hosting Decision Blueprint: App Service vs. Azure Container Apps vs. AKS (Choose by What Your Team Can Operate)\n\n"
            "!!! info \"Pick the Least Platform That Meets the Requirement — Control You Don't Use Is Still Work You Own\"\n"
            "    Run the exact same OCI container image from **Azure Container Registry (`ACR`)** across **[App Service](https://learn.microsoft.com/en-us/azure/app-service/overview)** (steady web/APIs, deployment slots, built-in patching), **[Azure Container Apps (`ACA`)](https://learn.microsoft.com/en-us/azure/container-apps/overview)** (microservices, `KEDA` scaling, `€0.00` idle at zero replicas), or **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** (evaluate **[AKS Automatic](https://learn.microsoft.com/en-us/azure/aks/intro-aks-automatic)** before hand-built `AKS Standard`). "
            "Expand below or read the categorized breakdown, **rendered Mermaid decision workflow**, healthcare workload-split scenario, and English Microsoft Learn guides in [Microsoft Azure](azure.md#architectural-blueprint-azure-app-service-vs-azure-container-apps-vs-aks-choose-by-what-your-team-can-operate).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Containers · Platform Engineering · App Service vs. Container Apps vs. AKS Automatic &amp; Standard · Kubernetes · KEDA · Security &amp; RBAC · FinOps</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🧭 Open Full-Page Diagram ↗](images/nubenetes_azure_app_service_vs_container_apps_vs_aks.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Choose Container Service ↗](https://learn.microsoft.com/en-us/azure/architecture/guide/choose-azure-container-service){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📗 General Considerations ↗](https://learn.microsoft.com/en-us/azure/architecture/guide/container-service-general-considerations){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧭 Expand App Service vs. Container Apps vs. AKS Decision Blueprint (Healthcare Split, Mermaid Workflow &amp; FinOps)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure App Service vs. Azure Container Apps vs. AKS — Choose by What Your Team Can Operate by Nubenetes](images/nubenetes_azure_app_service_vs_container_apps_vs_aks.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_app_service_vs_container_apps_vs_aks.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: App Service vs. Container Apps vs. AKS\" }\n\n"
            "</div>\n\n"
            "1. **3-Step Workload Split &amp; Healthcare Reference Scenario**\n"
            "    - Instead of forcing everything onto AKS, split by fit: **Patient Portal** on **App Service**, **Lab-Result Workers** on **Container Apps** scaling on Service Bus queue length, and **AKS** strictly for the shared platform needing Kubernetes NetworkPolicies and custom controllers.\n"
            "2. **Shared Zero-Trust Supply Chain, Private Ingress &amp; AZ Prerequisites ([ACR Managed Identity](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-authentication-managed-identity), [App Service Private Endpoint](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint), [AKS Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview))**\n"
            "    - All three pull via Managed Identity/Workload ID, read Key Vault secrets with per-workload RBAC, expose private ingress, stream logs to Azure Monitor, and support Availability Zones (App Service needs **`Premium v2–v4` + `2+` instances**).\n"
            "3. **FinOps Mechanics &amp; Common Mistakes to Avoid**: **Container Apps** (Consumption) bills `€0.00` at zero replicas vs. `24x7` **App Service Plans** and **AKS VM nodes** — never pick AKS for one small API, pack unrelated apps into one plan (noisy neighbors), or scale to zero where cold starts hurt users.\n\n"
            "👉 [**Explore the categorized nested guide, Mermaid decision workflow &amp; matrix in Microsoft Azure →**](azure.md#architectural-blueprint-azure-app-service-vs-azure-container-apps-vs-aks-choose-by-what-your-team-can-operate) · [📘 **Choose Container Service (`en-us`)** ↗](https://learn.microsoft.com/en-us/azure/architecture/guide/choose-azure-container-service) · [📗 **General Considerations (`en-us`)** ↗](https://learn.microsoft.com/en-us/azure/architecture/guide/container-service-general-considerations)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AKS Ephemeral OS Disks Blueprint: Local Host NVMe Node Pools vs. Remote Managed OS Disks\n\n"
            "!!! info \"Direct Physical-Host Storage for Faster AKS Nodes and €0.00 OS Disk Cost — Watch Out for Silent Managed-Disk Fallback\"\n"
            "    **[Ephemeral OS Disks](https://learn.microsoft.com/en-us/azure/virtual-machines/ephemeral-os-disks)** place AKS worker OS images directly on the physical Azure host's local **NVMe (`NvmeDisk`)**, **temporary SSD (`ResourceDisk`)**, or **OS cache (`CacheDisk`)** instead of remote network-attached storage — eliminating `P10` `500 IOPS` `containerd` stalls, speeding node boots/reimages, and cutting OS disk storage spend to **`€0.00`/node/mo**. "
            "Expand below or read the SKU sizing cheatsheet, Terraform/CLI migration commands, and 5 production pitfalls in [Microsoft Azure](azure.md#architectural-blueprint-aks-ephemeral-os-disks-vs-remote-managed-os-disks-local-host-nvme-placement-vm-sku-sizing-and-durable-csi-storage).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure AKS · Ephemeral OS Disks · NvmeDisk · ResourceDisk · D4ds_v5 &amp; Ddsv6 · CSI Storage · Terraform · FinOps</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[💾 Open Full-Page Diagram ↗](images/nubenetes_aks_ephemeral_os_disk_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Ephemeral OS Disks ↗](https://learn.microsoft.com/en-us/azure/virtual-machines/ephemeral-os-disks){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📗 AKS Node Config ↗](https://learn.microsoft.com/en-us/azure/aks/cluster-configuration){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">💾 Expand AKS Ephemeral OS Disks Blueprint (3 Placement Modes, Silent Fallback Trap &amp; Migration)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AKS Ephemeral OS Disks: Local Host NVMe vs. Remote Managed OS Disks by Nubenetes](images/nubenetes_aks_ephemeral_os_disk_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aks_ephemeral_os_disk_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AKS Ephemeral OS Disks\" }\n\n"
            "</div>\n\n"
            "1. **3 Host-Local Placement Modes &amp; Durable CSI Separation ([Ephemeral OS Disks](https://learn.microsoft.com/en-us/azure/virtual-machines/ephemeral-os-disks), [AKS Storage](https://learn.microsoft.com/en-us/azure/aks/concepts-storage))**: Direct PCIe host placement (`NvmeDisk` on `v6`, `ResourceDisk` on `v5` `d`-series, `CacheDisk` on legacy `v3/v4`) bypasses network hops for `kubelet`/`containerd`, while stateful pods persist strictly on **Azure Disk CSI**, **Azure Files CSI**, or **Azure Container Storage (`acstor`)**.\n"
            "2. **Production Pitfall — Silent Fallback to Managed OS Disks ([Ddsv5](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/ddsv5-series), [Ddsv6](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/ddsv6-series))**: AKS defaults to `Ephemeral` **only** when `os_disk_size_gb <= max(cache, local temp/NVMe)`. Diskless `D4s_v5` (`0 GiB`) and `D2ds_v5` (`75 GiB` &lt; default `128 GB`) **silently fall back** to billed remote `P10` disks unless you pick `D4ds_v5`/`D4ds_v6` (or `64 GB` OS) and set **`os_disk_type = \"Ephemeral\"` explicitly**.\n"
            "3. **Lifecycle Wipe &amp; Immutable Zero-Downtime Migration ([Manage Node Pools](https://learn.microsoft.com/en-us/azure/aks/manage-node-pools), [Terraform](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/kubernetes_cluster_node_pool))**: Data is **permanently wiped** on delete, scale-down, upgrade, reimage, or host heal (use `sizeLimit` on `emptyDir` and `EncryptionAtHost` instead of ADE). Migrate immutable pools via **new Ephemeral pool → `az aks nodepool show` verify → cordon/drain → delete legacy**.\n\n"
            "👉 [**Explore the full SKU sizing table, Terraform/CLI &amp; 5 pitfalls in Microsoft Azure →**](azure.md#architectural-blueprint-aks-ephemeral-os-disks-vs-remote-managed-os-disks-local-host-nvme-placement-vm-sku-sizing-and-durable-csi-storage)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cloud Native Networking and Data Plane Modernization: OpenShift 4.20, Unified FQDN and Gateway API\n\n"
            "!!! info \"Sidecarless Data Planes, Unified North-South/East-West FQDNs and Portable Gateway API Routing\"\n"
            "    Enterprise Kubernetes networking is moving decisively beyond legacy `Route` / `Ingress` limitations and per-pod Envoy sidecars (`50–250 MB` RAM/pod). "
            "Explore all three architectural pillars across **[Red Hat OpenShift 4.20](https://www.redhat.com/en/technologies/cloud-computing/openshift)** (**[OVN-Kubernetes](https://ovn-kubernetes.io/)** + **[Gateway API v1](https://gateway-api.sigs.k8s.io/)** + **[Istio Ambient Mesh](https://istio.io/latest/docs/ambient/overview/)**), **Unified FQDN** (`Cilium eBPF` · `Istio Ambient` · `Traefik v3` · `Envoy Gateway` · `Linkerd` · `Kong/Kuma`), and **Traefik CRDs vs. Gateway API** with mesh-less East-West mTLS and feature-flag security across **[OpenShift](openshift.md#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh)**, **[Service Mesh](servicemesh.md#architectural-blueprint-unified-fqdn-the-dual-plane-boundary-trap-and-6-engine-ingress-and-service-mesh-showdown)**, and **[Kubernetes Networking](kubernetes-networking.md#architectural-blueprint-traefik-proxy-v3-vs-kubernetes-gateway-api-on-red-hat-openshift-and-multi-cloud)** (**Repos:** [`openshift-4-20-installation-day0-day2`](https://github.com/nubenetes/openshift-4-20-installation-day0-day2), [`cloudnative-ingress-mesh-lab`](https://github.com/nubenetes/cloudnative-ingress-mesh-lab), [`traefik-fqdn-management-poc-openshift-aws`](https://github.com/nubenetes/traefik-fqdn-management-poc-openshift-aws)).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OpenShift 4.20 · OVN-K8s · Istio Ambient · Unified FQDN · Cilium eBPF · Traefik v3 · Gateway API v1</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔴 Diagram 1: OpenShift 4.20 Data Plane ↗](images/nubenetes_openshift_420_data_plane_evolution.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🌐 Diagram 2: Unified FQDN &amp; 6 Engines ↗](images/nubenetes_unified_fqdn_ingress_service_mesh_showdown.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [⚡ Diagram 3: Traefik v3 vs. Gateway API ↗](images/nubenetes_traefik_v3_vs_gateway_api_openshift_multicloud.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🌐 Expand Cloud Native Networking Trilogy: OpenShift 4.20 Data Plane, Unified FQDN &amp; Gateway API (3 Companion Diagrams)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Red Hat OpenShift 4.20 Data Plane Evolution by Nubenetes](images/nubenetes_openshift_420_data_plane_evolution.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_openshift_420_data_plane_evolution.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Diagram 1: Red Hat OpenShift 4.20 Data Plane Evolution\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Unified FQDN: The Great Ingress and Service Mesh Showdown by Nubenetes](images/nubenetes_unified_fqdn_ingress_service_mesh_showdown.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_unified_fqdn_ingress_service_mesh_showdown.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Diagram 2: Unified FQDN and 6-Engine Showdown\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Traefik Proxy v3 vs. Kubernetes Gateway API on OpenShift and Multi-Cloud by Nubenetes](images/nubenetes_traefik_v3_vs_gateway_api_openshift_multicloud.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_traefik_v3_vs_gateway_api_openshift_multicloud.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Diagram 3: Traefik Proxy v3 vs. Kubernetes Gateway API\" }\n\n"
            "</div>\n\n"
            "1. **Part 1 — [OpenShift 4.20 Data Plane](openshift.md#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh) ([OVN-Kubernetes](https://ovn-kubernetes.io/), [Gateway API v1](https://gateway-api.sigs.k8s.io/), [Istio Ambient `OSSM 3.x`](https://www.redhat.com/en/technologies/cloud-computing/openshift/service-mesh))**\n"
            "    - Native BGP &amp; UDN announcements plus **[OPI DPU](https://opiproject.org/)** offload under OVN-K8s; per-node Rust **[`ztunnel`](https://istio.io/latest/docs/ambient/architecture/data-plane/)** (`~15 MB/node` HBONE) + on-demand **[Waypoints](https://istio.io/latest/docs/ambient/usage/waypoint/)** cut mesh RAM by `&gt;90%` while securing **[KubeVirt](https://kubevirt.io/user-guide/)** VMs and **[`vLLM`](https://docs.vllm.ai/en/latest/)** gRPC cleanly.\n"
            "2. **Part 2 — [Unified FQDN &amp; 6-Engine Showdown](servicemesh.md#architectural-blueprint-unified-fqdn-the-dual-plane-boundary-trap-and-6-engine-ingress-and-service-mesh-showdown) ([Cilium](https://docs.cilium.io/en/stable/network/servicemesh/), [Ambient](https://istio.io/latest/docs/ambient/overview/), [Traefik v3](https://doc.traefik.io/traefik/providers/kubernetes-gateway/), [Envoy GW](https://gateway.envoyproxy.io/docs/), [Linkerd](https://linkerd.io/2-edge/overview/), [Kong/Kuma](https://kuma.io/docs/latest/))**\n"
            "    - Resolves the East-West `NXDOMAIN` L4/L7 trap via OpenShift **[DNS Operator `forwardPlugin`](https://docs.okd.io/latest/networking/networking_operators/dns-operator.html)**, Private Hosted Zone Split-Horizon DNS, or mesh DNS capture (`240.240.0.0/16` / `toFQDNs`), reclaiming `85–90%+` compute at 5k-pod scale.\n"
            "3. **Part 3 — [Traefik v3 vs. Gateway API](kubernetes-networking.md#architectural-blueprint-traefik-proxy-v3-vs-kubernetes-gateway-api-on-red-hat-openshift-and-multi-cloud) ([Traefik CRDs](https://doc.traefik.io/traefik/providers/kubernetes-crd/), [Gateway API v1](https://kubernetes.io/docs/concepts/services-networking/gateway/), Mesh-Less mTLS &amp; Feature Flags)**\n"
            "    - Bypasses HAProxy reloads via unprivileged **[`restricted-v2`](https://docs.okd.io/latest/authentication/managing-security-context-constraints.html)** Traefik v3 (`0 ms` atomic swaps, `TLSOption` East-West mTLS) while unifying multi-cloud ROSA/EKS/GKE routing and mutually exclusive security postures (`none` vs. `backend-tls` vs. `service-mesh`).\n\n"
            "👉 **Full Networking Blueprints:** [**OpenShift 4.20 Data Plane →**](openshift.md#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh) · [**Unified FQDN &amp; 6-Engine Showdown →**](servicemesh.md#architectural-blueprint-unified-fqdn-the-dual-plane-boundary-trap-and-6-engine-ingress-and-service-mesh-showdown) · [**Traefik v3 vs. Gateway API →**](kubernetes-networking.md#architectural-blueprint-traefik-proxy-v3-vs-kubernetes-gateway-api-on-red-hat-openshift-and-multi-cloud) · **GitHub Repos:** [**`openshift-4-20-installation-day0-day2` ↗**](https://github.com/nubenetes/openshift-4-20-installation-day0-day2) · [**`cloudnative-ingress-mesh-lab` ↗**](https://github.com/nubenetes/cloudnative-ingress-mesh-lab) · [**`traefik-fqdn-management-poc-openshift-aws` ↗**](https://github.com/nubenetes/traefik-fqdn-management-poc-openshift-aws) · [**`jenkins-2026` ↗**](https://github.com/nubenetes/jenkins-2026)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes CNI and eBPF Data Planes Compared: Cilium vs. Calico vs. OVN-Kubernetes vs. Cloud CNIs\n\n"
            "!!! info \"Your CNI Choice Governs `kube-proxy` Scale, IPAM Exhaustion, Overlay MTU and eBPF Runtime Visibility\"\n"
            "    Compare **[Cilium (`CNCF Graduated`)](https://docs.cilium.io/en/stable/)** (kernel eBPF `O(1)` `kube-proxy` replacement, L7/DNS policies, Hubble &amp; **[Tetragon](https://tetragon.io/docs/)**), **[Project Calico](https://docs.tigera.io/calico/latest/about/)** (unencapsulated BGP + `iptables`/eBPF + Windows), **[OVN-Kubernetes](https://ovn-kubernetes.io/)** (OpenShift `UDN`, BGP EVPN &amp; hardware DPU offload), and native Cloud VPC CNIs (`AWS VPC CNI`, `Azure CNI Powered by Cilium`, `GKE Dataplane V2`). "
            "Expand below or read the full CNI trade-off matrix in [Kubernetes Networking](kubernetes-networking.md#architectural-blueprint-kubernetes-cni-and-ebpf-data-planes-compared-cilium-vs-calico-vs-ovn-kubernetes-vs-cloud-cnis).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Cilium eBPF (CNCF Graduated) · Calico BGP/eBPF · OVN-Kubernetes · Cloud VPC CNIs · IPAM &amp; MTU</span>\n\n"
            "[🔌 Open Full-Page Diagram ↗](images/nubenetes_k8s_cni_ebpf_cilium_vs_calico_ovn.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔌 Expand Kubernetes CNI &amp; eBPF Data Planes Blueprint (Cilium vs. Calico vs. OVN-Kubernetes)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes CNI and eBPF Data Planes Compared: Cilium vs. Calico vs. OVN-Kubernetes vs. Cloud VPC CNIs by Nubenetes](images/nubenetes_k8s_cni_ebpf_cilium_vs_calico_ovn.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_cni_ebpf_cilium_vs_calico_ovn.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes CNI and eBPF Data Planes Compared\" }\n\n"
            "</div>\n\n"
            "1. **Kernel eBPF vs. Legacy `iptables` ([Cilium](https://docs.cilium.io/en/stable/), [Tetragon](https://tetragon.io/docs/))**\n"
            "    - Replaces `kube-proxy` `O(n)` netfilter chains with `O(1)` eBPF hash maps (`XDP`/`tc`), unlocks L7 DNS/`toFQDNs` rules, and streams flow telemetry via Hubble without Envoy sidecars.\n"
            "2. **BGP, Enterprise SDN &amp; Cloud VPCs ([Calico](https://docs.tigera.io/calico/latest/about/), [OVN-Kubernetes](https://ovn-kubernetes.io/))**\n"
            "    - Pick **Calico** for unencapsulated BGP racks and mixed Windows/Linux policy, **OVN-K8s** for OpenShift `UserDefinedNetworks` &amp; DPU offload, and native Cloud CNIs for lowest VPC latency.\n"
            "3. **Production Pitfall to Avoid**: Flannel alone ignores `NetworkPolicy`; plan VPC IPv4/Prefix Delegation headroom early and subtract VXLAN/Geneve/WireGuard encapsulation overhead from Pod MTU.\n\n"
            "👉 [**Explore the full CNI &amp; eBPF Data Planes matrix in Kubernetes Networking →**](kubernetes-networking.md#architectural-blueprint-kubernetes-cni-and-ebpf-data-planes-compared-cilium-vs-calico-vs-ovn-kubernetes-vs-cloud-cnis)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure Application Gateway for Containers (AGC) on AKS: Managed Gateway API Data Plane vs. AGIC and In-Cluster Proxies\n\n"
            "!!! info \"Offload Proxy Sizing, Scaling and Patching Out of AKS — Fast Direct API Convergence vs. Cloud-Agnostic In-Cluster Proxies\"\n"
            "    **[Microsoft Azure Application Gateway for Containers (AGC)](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/overview)** implements **[Kubernetes Gateway API](https://gateway-api.sigs.k8s.io/)** (and `Ingress`) on AKS with a **fully managed external data plane**: Azure operates the proxy lifecycle in a dedicated **delegated subnet** forwarding straight to Pod IPs, while the **ALB Controller** pushes routing and `EndpointSlice` updates directly to the **AGC Configuration API** (`<unique-id>.alb.azure.com`) instead of slow legacy **[AGIC](https://learn.microsoft.com/en-us/azure/application-gateway/ingress-controller-overview)** ARM rewrites. Need cloud-agnostic parity across multi-cloud Kubernetes? Stick with in-cluster **[Envoy Gateway](https://gateway.envoyproxy.io/docs/)** or **[Istio](https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/)**. "
            "Expand below or read the full comparison and BYO YAML reference in [Kubernetes Networking](kubernetes-networking.md#architectural-blueprint-azure-application-gateway-for-containers-agc-on-aks-managed-gateway-api-data-plane-vs-agic-and-in-cluster-proxies).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure AGC · AKS · Gateway API v1 · Managed Data Plane · ALB Controller · Delegated Subnet · WAF · BYO vs. Managed</span>\n\n"
            "[🌐 Open Full-Page Diagram ↗](images/nubenetes_azure_agc_aks_gateway_api.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🌐 Expand Azure Application Gateway for Containers (AGC) on AKS Blueprint (Managed Gateway API vs. AGIC &amp; In-Cluster)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Application Gateway for Containers (AGC) on AKS: Managed Gateway API Data Plane vs. AGIC and In-Cluster Proxies by Nubenetes](images/nubenetes_azure_agc_aks_gateway_api.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_agc_aks_gateway_api.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Application Gateway for Containers (AGC) on AKS\" }\n\n"
            "</div>\n\n"
            "1. **Managed External Data Plane &amp; Delegated Subnet Direct Pod IP Routing ([AGC Overview](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/overview), [Azure WAF](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/web-application-firewall))**\n"
            "    - Moves proxy sizing, autoscaling, CVE patching, and TLS/WAF off AKS worker nodes into Azure-managed proxies forwarding directly to Pod IPs over a delegated `/24` subnet.\n"
            "2. **Near Real-Time Convergence vs. Legacy AGIC ([AGC Components](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/application-gateway-for-containers-components), [BYO Deployment](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/quickstart-create-application-gateway-for-containers-byo-deployment))**\n"
            "    - The **ALB Controller** watches `Gateway`, `HTTPRoute`, and `EndpointSlice` and pushes deltas straight to `<unique-id>.alb.azure.com` instead of rewriting ARM configs; prefer **BYO** (Terraform/Bicep) for production Landing Zones over **Managed** CRD mode.\n"
            "3. **Decision Rule &amp; Production Pitfall**: Stick with in-cluster **[Istio](https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/)** or **[Envoy Gateway](https://gateway.envoyproxy.io/docs/)** when cloud-agnostic portability across AKS, EKS, and GKE is required; reserve a dedicated `/24` delegated subnet and configure **[Entra Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)** RBAC upfront.\n\n"
            "👉 [**Explore the full Azure AGC on AKS blueprint &amp; BYO YAML in Kubernetes Networking →**](kubernetes-networking.md#architectural-blueprint-azure-application-gateway-for-containers-agc-on-aks-managed-gateway-api-data-plane-vs-agic-and-in-cluster-proxies) · [**Shared Multi-Tenant AKS Platform →**](azure.md#architectural-blueprint-enterprise-shared-kubernetes-platforms-on-azure-aks)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Load Balancer vs. Reverse Proxy: Spreading Load vs. Fronting Private Backends (NGINX, HAProxy, Envoy and Cloud Gateways)\n\n"
            "!!! info \"LB Spreads Capacity Across Healthy Backends — Reverse Proxy Hides Private Backends and Controls the Edge — Often Both\"\n"
            "    A **load balancer** distributes incoming requests across healthy backends (`round robin`, `least_conn`, health checks) for **capacity and availability**, while a **reverse proxy** fronts private servers with **TLS termination, path/host routing, caching, and hidden backend IPs**. "
            "In production, **[NGINX](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/)**, **[HAProxy](https://www.haproxy.org/)**, **[Envoy](https://www.envoyproxy.io/docs/envoy/latest/intro/what_is_envoy)**, **[Traefik v3](https://doc.traefik.io/traefik/)**, and **[Kubernetes Gateway API](https://gateway-api.sigs.k8s.io/)** routinely handle both roles behind a cloud L4 VIP. "
            "Expand below or read the dual-role `nginx` and `HTTPRoute` configs in **[Kubernetes Networking](kubernetes-networking.md#architectural-blueprint-load-balancer-vs-reverse-proxy-traffic-distribution-edge-control-and-when-one-engine-does-both)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Networking · Load Balancer vs. Reverse Proxy · L4/L7 · TLS &amp; Path Routing · NGINX · HAProxy · Envoy · Gateway API</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_load_balancer_vs_reverse_proxy_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📄 NGINX LB &amp; Proxy Docs ↗](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand Load Balancer vs. Reverse Proxy Blueprint (Dual-Role Architecture &amp; Pitfalls)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Load Balancer vs. Reverse Proxy: Spreading Load vs. Fronting Private Backends and Dual-Role Production Architecture by Nubenetes](images/nubenetes_load_balancer_vs_reverse_proxy_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_load_balancer_vs_reverse_proxy_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Load Balancer vs. Reverse Proxy\" }\n\n"
            "</div>\n\n"
            "1. **Load Balancer — Capacity &amp; Availability**: Spreads TCP/UDP (`L4`) or HTTP (`L7`) across equivalent healthy backend replicas (`round robin`, `least_conn`, consistent hashing) and auto-drains failing nodes via health checks.\n"
            "2. **Reverse Proxy — Control at the Edge**: Clients talk only to the proxy (never private backend IPs), enabling TLS termination, `/api` vs. `/` path routing, response caching, WAF rules, and header rewriting.\n"
            "3. **Combined Production Engines &amp; Pitfalls**: Pair a cloud **L4 VIP** (`NLB`/`Azure LB`/`GCP NLB`) with stateless **L7 dual-role proxies** (`NGINX`/`HAProxy`/`Envoy`/`Gateway API`). Watch out for **L4 HTTP/2 &amp; gRPC pinning**, unsanitized **`X-Forwarded-For` spoofing**, and **backend keep-alive timeout races** causing random `502`/`504` errors.\n\n"
            "👉 [**Explore the full comparison tables, NGINX &amp; HTTPRoute configs in Kubernetes Networking →**](kubernetes-networking.md#architectural-blueprint-load-balancer-vs-reverse-proxy-traffic-distribution-edge-control-and-when-one-engine-does-both)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## Kubernetes Virtualization, Multi-Cluster, Storage and Resilience\n\n"
            "### VM Orchestration on Kubernetes: KubeVirt (CNCF Graduated) and KubeSwift (Cloud Hypervisor MicroVMs)\n\n"
            "!!! info \"CNCF Graduated Enterprise Standard (KubeVirt) Alongside Rust Cloud Hypervisor MicroVMs (KubeSwift v0.34 Preview)\"\n"
            "    **[KubeVirt](https://kubevirt.io/)** (**[CNCF Graduated](https://www.cncf.io/projects/kubevirt/)**) is the **preferred production enterprise standard** for running Linux and Windows VMs alongside container Pods via `libvirt` + `QEMU/KVM`, **[CDI](https://github.com/kubevirt/containerized-data-importer)**, `Multus`/`OVN-K`, `DRA` GPUs, live migration, and **[CAPK](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)**. "
            "**[KubeSwift](https://github.com/kubeswift-io/kubeswift)** (`v0.21` → `v0.34`, pre-1.0) brings Rust **[Cloud Hypervisor](https://www.cloudhypervisor.org/)** VMs, `runtimeClassName: kubeswift-microvm` Pods with **[`agent-sandbox`](https://github.com/kubernetes-sigs/agent-sandbox)**, zero-NIC `vsock` AI agent egress + external credential injection, CoW cloning, and a **Tenant CSI Driver** for Kubernetes-on-Kubernetes. "
            "Expand both diagrams below or read the full guide in [Kubernetes On-Premise](kubernetes-on-premise.md#architectural-blueprint-vm-orchestration-on-kubernetes-kubevirt-cncf-graduated-and-kubeswift-cloud-hypervisor).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">KubeVirt (CNCF Graduated Preferred) · KubeSwift (Cloud Hypervisor v0.34) · MicroVM Pods · Zero-NIC vsock · Tenant CSI</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 KubeVirt Diagram ↗](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔍 KubeSwift Diagram ↗](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🖥️ Expand KubeVirt (CNCF Graduated) and KubeSwift (Cloud Hypervisor) Architecture Diagrams</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![KubeVirt Architecture — Enterprise VM Orchestration on Kubernetes (CNCF Graduated) by Nubenetes](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: KubeVirt Architecture\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![KubeSwift Architecture — Cloud Hypervisor MicroVMs, Zero-Trust AI Agent Sandboxes and Lean VMs by Nubenetes](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: KubeSwift Architecture\" }\n\n"
            "</div>\n\n"
            "1. **KubeVirt — CNCF Graduated Production Standard ([KubeVirt](https://kubevirt.io/), [CNCF Project](https://www.cncf.io/projects/kubevirt/))**\n"
            "    - Combines `virt-api`, `virt-controller`, `virt-handler`, and `virt-launcher` (`libvirt` + `QEMU/KVM`) with `CDI`, `DRA` GPUs, `IncrementalBackup`, Confidential VMs, `Konveyor Forklift`, `OpenShift Virtualization`, and `Harvester HCI`.\n"
            "2. **KubeSwift — Cloud Hypervisor MicroVM Pods and Zero-Trust AI Agent Sandboxes ([KubeSwift](https://github.com/kubeswift-io/kubeswift), [`agent-sandbox`](https://github.com/kubernetes-sigs/agent-sandbox))**\n"
            "    - Supports `runtimeClassName: kubeswift-microvm` (`Deployments`, `Jobs`, `kubectl exec/logs`), zero-NIC `vsock` brokered egress, external credential injection, per-sandbox **[SPIFFE](https://spiffe.io/)** identities, egress audits, and stateful memory/filesystem suspend and resume.\n"
            "3. **KubeSwift — Long-Lived VM Ops and Kubernetes-on-Kubernetes ([`cluster-api-provider-kubeswift`](https://github.com/kubeswift-io/cluster-api-provider-kubeswift))**\n"
            "    - Adds dynamic volume hot-plug + live migration, live launcher upgrades on node drains, CoW memory cloning, in-place disk rollback, signed golden OCI VM publishing, and a **Tenant CSI Driver** for dynamic host-backed KaaS storage.\n\n"
            "👉 [**Explore both architectures and YAML examples in Kubernetes On-Premise →**](kubernetes-on-premise.md#architectural-blueprint-vm-orchestration-on-kubernetes-kubevirt-cncf-graduated-and-kubeswift-cloud-hypervisor)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Architecture Comparison: KubeVirt vs. KubeSwift for Enterprise VMs, Kubernetes-on-Kubernetes and AI Agent Sandboxes\n\n"
            "!!! info \"Preferred Enterprise Standard (KubeVirt) vs. Emerging MicroVM Specialist (KubeSwift Pre-1.0)\"\n"
            "    Use **[KubeVirt](https://kubevirt.io/)** (**[CNCF Graduated](https://www.cncf.io/projects/kubevirt/)**) as the default production foundation for regulated VM fleets, Windows workloads, VMware exits, and `OpenShift Virtualization` / `Harvester` HCI; evaluate pre-1.0 **[KubeSwift](https://github.com/kubeswift-io/kubeswift)** specifically for zero-NIC `vsock` AI agent sandboxes, Rust **[Cloud Hypervisor](https://www.cloudhypervisor.org/)** density, and Tenant CSI KaaS pilots. "
            "Expand below or read the full 9-dimension matrix in [Kubernetes On-Premise](kubernetes-on-premise.md#architectural-blueprint-kubevirt-vs-kubeswift-enterprise-virtualization-and-ai-agent-microvm-comparison).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Comparison · KubeVirt (CNCF Graduated) vs. KubeSwift (Pre-1.0) · 9 Architectural Dimensions</span>\n\n"
            "[🔍 Open Comparison Diagram ↗](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand KubeVirt vs. KubeSwift Comparison Diagram &amp; Adoption Matrix</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![VM Orchestration on Kubernetes — KubeVirt (CNCF Graduated) vs. KubeSwift (Cloud Hypervisor) Comparison by Nubenetes](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page comparison diagram: KubeVirt vs. KubeSwift\" }\n\n"
            "</div>\n\n"
            "1. **Choose KubeVirt First for Production Enterprise VMs ([CNCF Graduated](https://www.cncf.io/projects/kubevirt/))**\n"
            "    - Delivers third-party audited governance, commercial vendor SLAs, Windows Server + legacy OS support, `DRA` GPUs, and mature `CAPK` multi-cluster automation.\n"
            "2. **Evaluate KubeSwift for Zero-Trust AI Agent MicroVMs and Lean KaaS ([KubeSwift](https://github.com/kubeswift-io/kubeswift))**\n"
            "    - Targets untrusted agent execution via `agent-sandbox` + `kubeswift-microvm`, zero-NIC `vsock` + credential injection outside the guest, CoW suspend/resume, and Tenant CSI KaaS—while factoring in pre-1.0 (`v0.34`) maturity.\n"
            "3. **Complementary Trajectory Across Virtualization and Agentic Platforms**\n"
            "    - Run KubeVirt for core enterprise VM fleets and track KubeSwift as a lightweight Cloud Hypervisor microVM sandbox benchmark.\n\n"
            "👉 [**Explore the full KubeVirt vs. KubeSwift decision matrix in Kubernetes On-Premise →**](kubernetes-on-premise.md#architectural-blueprint-kubevirt-vs-kubeswift-enterprise-virtualization-and-ai-agent-microvm-comparison)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise Kubernetes Virtualization and VMware Exit Platforms: OpenShift Virtualization 5 vs. SUSE Harvester (RKE2) vs. Talos and KubeVirt\n\n"
            "!!! info \"Turnkey Enterprise HCI Stacks Built on KubeVirt: Unifying Virtualization, Storage (Rook-Ceph vs. Longhorn) and Multi-Cluster Ops\"\n"
            "    Enterprise teams rarely run upstream **[KubeVirt](https://kubevirt.io/)** ([CNCF Graduated](https://www.cncf.io/projects/kubevirt/)) bare—compare **[Red Hat OpenShift Virtualization 5](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization)** (`RHCOS 10` + `ODF Rook-Ceph` + `MTV/Forklift` for vSphere &amp; Hyper-V + `HyperShift` + `5-yr ELC`), **[SUSE Harvester HCI (`RKE2`)](https://harvesterhci.io/)** (active FIPS `RKE2` replacing EOL `RKE1` + `Longhorn` + Rancher unified UI), **[Talos Linux](https://www.talos.dev/) + KubeVirt** (immutable API-only OS, `Cozystack`, zero license lock-in), and hypervisor-first **[Proxmox VE + CAPMOX](https://github.com/ionos-cloud/cluster-api-provider-proxmox)**. "
            "Expand below or explore the full matrix in [Kubernetes On-Premise](kubernetes-on-premise.md#architectural-blueprint-enterprise-kubernetes-virtualization-and-vmware-exit-platforms-openshift-5-suse-harvester-rke2-and-talos) and [OpenShift 5](ocp5.md).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OpenShift Virtualization 5 · SUSE Harvester (RKE2 + Longhorn) · Talos + KubeVirt · Proxmox CAPMOX</span>\n\n"
            "[🔍 Open Full-Page Comparison Diagram ↗](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏢 Expand Enterprise K8s Virtualization &amp; VMware Exit Matrix (OCP 5 vs. Harvester RKE2 vs. Talos vs. Proxmox)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Enterprise Kubernetes Virtualization and VMware Exit Platforms — OpenShift Virtualization 5 vs. SUSE Harvester RKE2 vs. Talos and KubeVirt by Nubenetes](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page comparison diagram: Enterprise Kubernetes Virtualization Platforms\" }\n\n"
            "</div>\n\n"
            "1. **OpenShift Virtualization 5 ([OCP 5](https://www.redhat.com/en/technologies/cloud-computing/openshift-5), [Forklift/MTV](https://github.com/kubev2v/forklift))**: Regulated enterprise standard unifying `RHCOS 10`, `KubeVirt`, `ODF (Rook-Ceph)`, `HyperShift`, Autopilot Day-1, direct Hyper-V/vSphere migrations, and 5-year ELC SLAs.\n"
            "2. **SUSE Harvester HCI ([Harvester](https://harvesterhci.io/), [`RKE2`](https://docs.rke2.io/))**: Lightweight open-source HCI pairing FIPS `RKE2` (replacing EOL `RKE1`) + `KubeVirt` + `Longhorn` + `Kube-OVN` under Rancher's unified VM and Kubernetes console.\n"
            "3. **Talos Linux + KubeVirt ([Talos](https://www.talos.dev/), [Cozystack](https://cozystack.io/))**: Immutable zero-SSH bare-metal OS + `KubeVirt` + `Rook-Ceph` (+ `Kamaji` in Cozystack) for EU sovereign clouds and zero license lock-in.\n"
            "4. **Proxmox VE + `CAPMOX` ([Proxmox CAPI](https://github.com/ionos-cloud/cluster-api-provider-proxmox))**: Hypervisor-first contrast when teams keep KVM outside Kubernetes while provisioning K8s declaratively via Cluster API.\n\n"
            "👉 [**Explore the full Enterprise HCI matrix in Kubernetes On-Premise →**](kubernetes-on-premise.md#architectural-blueprint-enterprise-kubernetes-virtualization-and-vmware-exit-platforms-openshift-5-suse-harvester-rke2-and-talos) · [**Visit OpenShift 5 Hub →**](ocp5.md)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### VMware vSphere 8 EOGS (Oct 11, 2027) and Enterprise Virtualization Migration: OpenShift Virtualization vs. VCF and Phased MTV Factory\n\n"
            "!!! info \"Two-Decision Strategy Ahead of October 11, 2027: Migrate VMs First Without Rewrites, Modernize Apps Selectively Later\"\n"
            "    **VMware vSphere 8** (ESXi 8.x, vCenter 8.x, vSAN 8.x, NSX 4.x) reaches **End of General Support on October 11, 2027**. "
            "Compare **4 validated platform paths** (**Red Hat OpenShift Virtualization**, **VMware Cloud Foundation / VCF**, **Open-Source HCI/KVM — SUSE Harvester RKE2, Proxmox VE, Talos + KubeVirt**, and **Cloud/HCI Bridges — AVS, GCVE, Nutanix AHV**) alongside the **5-stage phased migration factory** (`RVTools` / `migration-planner` → bare-metal `HCO` + `ODF` `RWX` + `NMState`/`Multus` → `MTV`/`Konveyor Forklift` warm CBT migrations → `Ansible`/`ACM`/`OADP` Day-2 → progressive modernization). "
            "Expand below or explore the dedicated **[VMware Exit and Enterprise Virtualization hub](vmware-exit-virtualization.md#architectural-blueprint-vmware-vsphere-8-eogs-october-11-2027-and-enterprise-virtualization-migration)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">vSphere 8 EOGS: Oct 11, 2027 · OpenShift Virtualization · VCF · Harvester / Proxmox / AVS · MTV / Forklift · ODF RWX</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⏳ Expand VMware vSphere 8 EOGS (Oct 11, 2027) Decision Fork &amp; 5-Stage Migration Factory Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![VMware vSphere 8 EOGS (Oct 11, 2027) and Enterprise Virtualization Migration Blueprint by Nubenetes](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: VMware vSphere 8 EOGS and Enterprise Virtualization Migration\" }\n\n"
            "</div>\n\n"
            "1. **Two-Decision Strategy &amp; 4-Path Decision Fork ([Broadcom Lifecycle](https://interopmatrix.broadcom.com/), [Red Hat Virtualization](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization))**:\n"
            "    - Separate Decision 1 (hypervisor exit off vSphere 8 before **October 11, 2027**) from Decision 2 (app containerization). Weigh **OpenShift Virtualization** (`VMs + containers + up to 5-yr ELC`) against **VCF**, **Harvester/Proxmox/Talos**, and **AVS/GCVE/AHV**.\n"
            "2. **5-Stage Phased Migration Factory ([Konveyor Forklift / MTV](https://kubev2v.github.io/forklift-documentation/), [`migration-planner`](https://github.com/kubev2v/migration-planner), [`OADP`](https://github.com/openshift/oadp-operator))**:\n"
            "    - Discover via `RVTools` + OVA collector → build bare-metal `HCO` + `ODF` `RWX` + `NMState`/`Multus` → execute warm **CBT/VDDK** migrations with `virt-v2v` + OPA preflight → unify Day-2 ops with `Ansible`, `ACM`, `OADP` + `kubevirt-velero-plugin`, and Descheduler.\n"
            "3. **Production Pitfall &amp; Runway Guardrail**: Starting in Q3 2027 fails enterprise procurement and change-window lead times (`12–18 months`); validate `RWX` raw block storage, L2 VLAN trunks, Windows `virtio` drivers, and `OADP` restores **before** Wave 1.\n\n"
            "👉 [**Explore the dedicated VMware Exit &amp; Virtualization hub, MTV YAML &amp; official sources →**](vmware-exit-virtualization.md#architectural-blueprint-vmware-vsphere-8-eogs-october-11-2027-and-enterprise-virtualization-migration) · [**Nutanix Cloud &amp; NKP →**](nutanix.md) · [**OpenShift 5 Hub →**](ocp5.md) · [**Kubernetes On-Premise →**](kubernetes-on-premise.md)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### vSphere 8.0 End of Support (Oct 2027) Next-Gen DHI Platform Comparison: VMware VCF 9.x vs. Nutanix AHV vs. Proxmox VE\n\n"
            "!!! info \"Gartner DHI Positioning and Core Technical Capabilities — There Is No One-Size-Fits-All Answer\"\n"
            "    Ahead of **VMware vSphere 8.0 End of General Support (October 11, 2027)**, compare the top three DHI paths head-to-head: "
            "**VMware Cloud Foundation (`VCF 9.x`)** (*Gartner DHI Leader · `ESXi 9 + vSAN ESA + NSX + NVMe Tiering`*), "
            "**Nutanix Cloud Platform (`AHV + AOS + Prism + NKP`)** (*Gartner DHI Leader · 1-click HCI + `Move` + `NC2`*), and "
            "**Proxmox VE** (*Top Open-Source Challenger · Debian KVM + LXC + Native Ceph/ZFS + `PBS`*). "
            "Expand below or visit the dedicated **[Nutanix Cloud Platform, AHV and NKP hub](nutanix.md#architectural-blueprint-vsphere-80-end-of-support-october-2027-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve-and-nutanix-cloud-platform)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">vSphere 8.0 EOGS: Oct 2027 · Gartner DHI · VCF 9.x vs. Nutanix AHV (NKP &amp; Kubernetes) vs. Proxmox VE · Storage / SDN / Skills</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📊 Expand vSphere 8.0 EOGS (Oct 2027) DHI Comparison: VCF 9.x vs. Nutanix AHV vs. Proxmox VE</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![vSphere 8.0 End of General Support (Oct 2027): VMware VCF 9.x vs Nutanix AHV vs Proxmox VE by Nubenetes](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: vSphere 8.0 EOGS DHI Platform Comparison\" }\n\n"
            "</div>\n\n"
            "1. **Market Standing &amp; Core Stacks ([VCF](https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation), [Nutanix AHV](https://www.nutanix.com/products/ahv), [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview))**:\n"
            "    - **VCF 9.x** (*Gartner DHI Leader*): `ESXi 9 + vSAN ESA + NSX + NVMe Tiering` for zero-disruption continuity and Private AI; **Nutanix AHV** (*Gartner DHI Leader*): `AOS + Prism + Flow` for 1-click HCI and hybrid `NC2`; **Proxmox VE** (*Open-Source Challenger*): Debian `KVM + LXC + Ceph/ZFS + PBS` for max TCO reduction.\n"
            "2. **Migration Paths, Kubernetes &amp; AI Ops ([Move](https://www.nutanix.com/products/move), [NKP](https://www.nutanix.com/products/kubernetes-management-platform), [Proxmox Migration](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE))**:\n"
            "    - In-place upgrade from `vSphere 8.0 U3` (`VCF`) vs. agentless CBT/VirtIO **`Nutanix Move`** + **`NKP`/`CAPX`/Prism `v4 MCP`** vs. built-in **Proxmox ESXi Import Wizard** + `bpg/proxmox` + `CAPMOX`.\n"
            "3. **Production Pitfall &amp; 4-Filter Rule**: Do not pick on hypervisor hype alone — reusing existing **3-tier FC/iSCSI SAN** favors `VCF 9.x` or `OpenShift Virtualization 5` (`RWX` CSI), whereas greenfield NVMe HCI favors `Nutanix AHV (AOS)` or `Proxmox VE (Ceph/ZFS)`; match **SDN** (`NSX` vs. `Flow` vs. `EVPN`) and **team skills** before committing.\n\n"
            "👉 [**Open the dedicated Nutanix Cloud Platform, AHV &amp; NKP hub (Terraform, CAPX, Move &amp; MCP) →**](nutanix.md#architectural-blueprint-vsphere-80-end-of-support-october-2027-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve-and-nutanix-cloud-platform) · [**VMware Exit Hub →**](vmware-exit-virtualization.md)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise FinOps and Licensing Shock: Microsoft On-Premises Volume-Discount Removal (March 1, 2027) and Cloud TCO Reality Check\n\n"
            "!!! info \"Dec 4, 2026 Announcement → Effective Mar 1, 2027: FinOps Must Anticipate Licensing Rules, Not Just Tune Consumption\"\n"
            "    Starting **March 1, 2027**, Microsoft eliminates volume-tier price levels (`Levels B–D`) for on-premises software across **EA / SCE, MPSA, Select Plus, and Open Value / OVS** — collapsing to a single starting price (`Gartner est.: +18% to +61%`, pending published SKUs). "
            "Follow the **3-wave `Nov 2025 → Jul 2026 → Mar 2027` consolidation timeline**, evaluate **CSP** (excluded from this cut) and validated pre-purchases, run full 36-month EUR (`€`) TCO models before moving workloads, and remember that **blind cloud lift-and-shift does not guarantee savings**. "
            "Expand below or read the full FinOps guide, YAML sensitivity gate, and official docs in [Cloud FinOps](finops.md#architectural-blueprint-microsoft-volume-licensing-removal-march-1-2027-strategic-finops-response-and-cloud-tco-reality-check).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">FinOps · Microsoft Mar 1, 2027 Licensing Shock · +18%–61% Gartner Est. · EA / MPSA vs. CSP · Cloud TCO &amp; Vendor Portability</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_microsoft_volume_licensing_removal_2027_finops_tco.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">💶 Expand Microsoft Volume-Licensing Removal (Mar 1, 2027), 5 FinOps Actions &amp; Cloud TCO Reality Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft On-Premises Volume-Discount Removal (March 1, 2027), Strategic FinOps Response and Cloud TCO Reality Check by Nubenetes](images/nubenetes_microsoft_volume_licensing_removal_2027_finops_tco.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_microsoft_volume_licensing_removal_2027_finops_tco.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Volume-Licensing Removal (Mar 1, 2027) and FinOps TCO\" }\n\n"
            "</div>\n\n"
            "1. **3-Wave Pricing Consolidation (`Nov 2025 → Jul 2026 → Mar 2027`)**: Online Services volume-tier removal (Nov 2025) + M365 suite hikes (Jul 2026) + on-premises `Levels B–D` elimination (Mar 1, 2027 across EA/SCE, MPSA, Select Plus, OV/OVS; Gartner est. `+18%–61%`; active contracts protected until renewal; CSP excluded).\n"
            "2. **5 Strategic FinOps Actions &amp; Portable Modernization**: Audit renewal/SA dates, evaluate validated pre-March 2027 purchases (no shelfware), benchmark CSP vs. EA + Azure Hybrid Benefit, recalculate 3–5 yr EUR (`€`) TCO under `FOCUS`/`OpenCost`, and reduce lock-in with Linux, Kubernetes, `.NET` on Linux, and `PostgreSQL`.\n"
            "3. **Cloud Migration Reality Check (Pitfall to Avoid)**: Blind cloud lift-and-shift of identical Windows/SQL VMs and user counts often costs **`1.3x–2.0x` MORE** once 24/7 compute, egress, storage IOPS, and observability are priced in — FinOps is anticipating licensing and billing rules, not reacting blindly to vendor hikes.\n\n"
            "👉 [**Explore the full 3-Wave matrix, FinOps TCO YAML gate &amp; official references in Cloud FinOps →**](finops.md#architectural-blueprint-microsoft-volume-licensing-removal-march-1-2027-strategic-finops-response-and-cloud-tco-reality-check)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure FinOps Blueprint: February 1, 2027 Price Changes — Legacy VMs, 7-Region Hikes and Reservation Exchange Rules\n\n"
            "!!! info \"Jan 31 Multi-Exchange Cutoff → Effective Feb 1, 2027: Three Simultaneous Azure Price &amp; Commitment Changes\"\n"
            "    Audit your Azure subscriptions before **February 1, 2027** (`Service Health JGW1-KG0`): retiring legacy VMs (`Av2`/`Dv2`/`Dsv2`/`Fsv2`/`Bv1`/`Ls`/`Lsv2`) face an estimated **`~+25%` worldwide uplift**, **7 regions (6 in Europe)** rise **`+8%–17%`** across `v3–v6` VMs, AMD `Dasv7`/`Easv7`, Managed Disks, Blob v2 &amp; ADLS Gen2, and **[Reservation exchanges](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations)** tighten to **1 final exchange** pre-Feb 1 (**0** for post-Feb 1 purchases &amp; auto-renewals). "
            "Expand below or run the ready-to-paste Azure Resource Graph KQL queries in **[Cloud FinOps](finops.md#architectural-blueprint-azure-february-1-2027-price-changes-legacy-vm-increases-7-region-hikes-reservation-exchange-limits-and-6-step-finops-checklist)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure FinOps · Feb 1, 2027 Price Changes · Legacy VMs ~+25% · 7 Regions +8%–17% · Reservation Exchange &amp; Auto-Renew</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_feb_2027_price_changes_vm_regions_reservations.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">💸 Expand Azure Feb 1, 2027 Price Changes: Legacy VMs, 7-Region Hikes &amp; 6-Step FinOps Checklist</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure February 1, 2027 Price Changes — Legacy VMs, 7-Region Hikes, Reservation Exchange Rules and 6-Step FinOps Checklist by Nubenetes](images/nubenetes_azure_feb_2027_price_changes_vm_regions_reservations.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_feb_2027_price_changes_vm_regions_reservations.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure February 1, 2027 Price Changes\" }\n\n"
            "</div>\n\n"
            "1. **Legacy Retiring VMs ~`+25%` Worldwide &amp; Temp-Disk Trap ([`Dsv5`](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv5-series) vs. [`Ddsv5`](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/ddsv5-series))**\n"
            "    - Linux East US `DS3 v2` moves from `~€197/mo ($214)` to est. **`~€246/mo ($267)`**; modern `D4s v5` is **`~€129/mo ($140)`** (`34%` cheaper today, `~48%` cheaper after Feb 1) — verify the **`28 GiB` temporary disk** and data-disk count before resizing.\n"
            "2. **`+8%–17%` Across 7 Regions — 6 in Europe — Plus Exclusions ([Managed Disks](https://learn.microsoft.com/en-us/azure/virtual-machines/managed-disks-overview), [Blob v2](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction))**\n"
            "    - **North Europe (`+17%`)**, **France Central &amp; South (`+11%`)**, **West Europe (`+9%`)**, **Norway East &amp; West (`+9%`)**, **Southeast Asia (`+8%`)**. Retiring VMs do not double-stack, and `Dsv7`/`Esv7` are excluded.\n"
            "3. **Jan 31 Multi-Exchange Cutoff, Auto-Renew Trap &amp; Agreement Impact ([Auto-Renew](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/reservation-renew), [Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices))**\n"
            "    - Complete multi-step Reservation exchanges by **January 31, 2027**, audit `auto-renew` (default `ON` = **new non-exchangeable purchase** post-Feb 1), remember Savings Plans float with PAYG rates, and inspect Service Health `JGW1-KG0`.\n\n"
            "👉 [**Explore the full Azure Resource Graph KQL audit &amp; agreement matrix in Cloud FinOps →**](finops.md#architectural-blueprint-azure-february-1-2027-price-changes-legacy-vm-increases-7-region-hikes-reservation-exchange-limits-and-6-step-finops-checklist)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cluster API Infrastructure Providers: Dedicated Cloud and Bare-Metal (CAPA, CAPZ, CAPG, Metal3) and Hosted Control Planes (Kamaji, CAPK)\n\n"
            "!!! info \"SIG Cluster Lifecycle Clusters-as-YAML Across Public Cloud, Metal3 Bare Metal and Hosted Kubernetes-as-a-Service\"\n"
            "    **[Kubernetes Cluster API (`CAPI`)](https://cluster-api.sigs.k8s.io/)** automates multi-cluster provisioning, rolling upgrades, and `MachineHealthCheck` self-healing declaratively: choose **Dedicated Infrastructure Providers** (**[`CAPA`](https://cluster-api-aws.sigs.k8s.io/)**, **[`CAPZ`](https://capz.sigs.k8s.io/)**, **[`CAPG`](https://github.com/kubernetes-sigs/cluster-api-provider-gcp)**, **[Metal3 (`CAPM3`, CNCF Incubating)](https://metal3.io/)**, `CAPV`) as the **preferred default** for shared-nothing isolation, or **[`Kamaji`](https://kamaji.clastix.io/)** Hosted Control Planes (`Control-Plane-as-Pods`) paired with **[`CAPK`](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** (KubeVirt) or **[KubeSwift CAPI](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)** for dense KaaS. "
            "Expand both diagrams below or read the full guide in [Kubernetes Operators and Controllers](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-vs-hosted-control-planes).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">CAPI v1beta2 · CAPA / CAPZ / CAPG · Metal3 (CNCF Incubating) · Kamaji Hosted CPs · CAPK &amp; KubeSwift</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Dedicated CAPI Diagram ↗](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔍 Hosted KaaS Diagram ↗](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☸️ Expand Dedicated CAPI Providers (CAPA/CAPZ/CAPG/Metal3) and Hosted Control Planes (Kamaji/CAPK) Diagrams</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cluster API Dedicated Cloud and Bare-Metal Providers Architecture by Nubenetes](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Cluster API Dedicated Providers\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cluster API Hosted Control Planes and Virtualized KaaS Architecture (Kamaji, CAPK and KubeSwift) by Nubenetes](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Hosted Control Planes and Virtualized KaaS\" }\n\n"
            "</div>\n\n"
            "1. **Dedicated Cloud &amp; Bare-Metal Providers ([Cluster API](https://cluster-api.sigs.k8s.io/), [Metal3](https://metal3.io/))**\n"
            "    - Unifies AWS (`CAPA`), Azure (`CAPZ`), GCP (`CAPG`), bare-metal Ironic (`Metal3` CNCF Incubating), and vSphere/OpenStack/Hetzner under `ClusterClass` and `MachineHealthCheck` auto-remediation.\n"
            "2. **Hosted Control Planes &amp; Virtualized KaaS ([Kamaji](https://kamaji.clastix.io/), [CAPK](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt), [KubeSwift CAPI](https://github.com/kubeswift-io/cluster-api-provider-kubeswift))**\n"
            "    - Runs tenant `kube-apiserver`, controller-manager, and scheduler as Pods (`60–75%` less CP overhead), paired with KubeVirt VMs (`CAPK`) or Cloud Hypervisor VMs + Tenant CSI.\n\n"
            "👉 [**Explore both CAPI architectures and YAML blueprints in Operators and Controllers →**](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-vs-hosted-control-planes)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Architecture Comparison: Dedicated CAPI Providers vs. Hosted Control Planes and Virtualized KaaS\n\n"
            "!!! info \"Shared-Nothing Enterprise Isolation (Dedicated SIG CAPI) vs. Dense Control-Plane-as-Pods (Kamaji + CAPK / KubeSwift)\"\n"
            "    Standardize on **Dedicated SIG CAPI** (`CAPA`, `CAPZ`, `CAPG`, `Metal3`) for production clusters demanding strict fault isolation and direct hardware access; choose **Kamaji + CAPK / KubeSwift** when building high-density multi-tenant KaaS portals where eliminating 3 control-plane VMs per cluster cuts infrastructure cost cleanly. "
            "Expand below or read the 9-dimension comparison in [Kubernetes Operators and Controllers](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-provider-comparison-dedicated-multi-cloud-and-bare-metal-vs-hosted-kaas).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Comparison · Dedicated SIG CAPI vs. Hosted Control Planes (Kamaji + CAPK / KubeSwift) · 9 Dimensions</span>\n\n"
            "[🔍 Open Comparison Diagram ↗](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand Dedicated CAPI vs. Hosted Control Planes &amp; Virtual KaaS Matrix</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cluster API Providers Comparison — Dedicated Cloud and Bare-Metal vs. Hosted Control Planes by Nubenetes](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page comparison diagram: Cluster API Providers\" }\n\n"
            "</div>\n\n"
            "1. **Default for Enterprise Fleets**: Use Dedicated SIG CAPI (`CAPA`/`CAPZ`/`CAPG`/`Metal3`) for zero shared control-plane blast radius and full bare-metal / cloud managed-K8s integration.\n"
            "2. **Best for Internal KaaS &amp; Ephemeral Fleets**: Pair Kamaji with `CAPK` (CNCF Graduated VMs) or `KubeSwift` (`Tenant CSI`) when spinning up dozens/hundreds of conformant clusters rapidly.\n"
            "3. **Production Pitfall to Avoid**: Never run Hosted Control Planes without strict `etcd` isolation and quota bounds per tenant—one noisy cluster's list/watch storm must not degrade sibling control planes.\n\n"
            "👉 [**Explore the full CAPI provider comparison matrix in Operators and Controllers →**](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-provider-comparison-dedicated-multi-cloud-and-bare-metal-vs-hosted-kaas)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Declarative On-Premises Kubernetes Fleet Management: GitOps, Cluster API and RKE2 (Scaling Clusters Without Scaling the Team)\n\n"
            "!!! info \"More Kubernetes Clusters ≠ Bigger DevOps Team — O(1) Declarative Provisioning, Rolling Upgrades, Scaling and Auto-Healing\"\n"
            "    Combine **GitLab / GitHub** cluster definitions (`ClusterClass` + overlays) and **[Argo CD](https://argo-cd.readthedocs.io/en/stable/) / [Flux CD](https://fluxcd.io/flux/)** reconciliation with a hardened management cluster running **[Cluster API (`CAPI` v1beta2)](https://github.com/kubernetes-sigs/cluster-api)**, **[`CAPRKE2`](https://github.com/rancher/cluster-api-provider-rke2)**, and **[Rancher Turtles](https://turtles.docs.rancher.com/)** across **vSphere (`CAPV`)**, **OpenStack (`CAPO`)**, **Proxmox VE (`CAPMOX`)**, and bare metal (`Metal3`) — managing immutable **CIS-hardened `RKE2`** fleets (`Sandbox`, `Stage`, `Production ×N`) from one centralized **[SUSE Rancher Manager](https://ranchermanager.docs.rancher.com/) + [Prometheus](https://prometheus.io/docs/introduction/overview/) / [Mimir](https://grafana.com/docs/mimir/latest/) / Grafana** plane, **100% open-source and on-premises**. "
            "Expand below or read the 6-layer architecture table, `O(N)` vs. `O(1)` comparison, and `RKE2ControlPlane` + `MachineHealthCheck` YAML in [SUSE Rancher](rancher.md#architectural-blueprint-declarative-on-premises-kubernetes-fleet-management-gitops-cluster-api-and-rke2).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">GitOps + Cluster API (CAPI v1beta2) · CAPRKE2 · Rancher Turtles · vSphere / OpenStack / Proxmox / Metal3 · On-Prem Sovereign · Prometheus &amp; Grafana</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_capi_gitops_rke2_onprem_fleet.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 `cluster-api` Repo ↗](https://github.com/kubernetes-sigs/cluster-api){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 `CAPRKE2` Repo ↗](https://github.com/rancher/cluster-api-provider-rke2){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☸️ Expand Declarative On-Premises Kubernetes Fleet Blueprint (GitOps + Cluster API + RKE2)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Declarative On-Premises Kubernetes Fleet Architecture: GitOps, Cluster API (CAPI) and RKE2 by Nubenetes](images/nubenetes_capi_gitops_rke2_onprem_fleet.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_capi_gitops_rke2_onprem_fleet.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Declarative GitOps + CAPI + RKE2 On-Premises Fleet\" }\n\n"
            "</div>\n\n"
            "1. **6-Layer Declarative Fleet Factory (`Git → GitOps → CAPI/CAPRKE2 → Infra → RKE2 → Rancher/Telemetry`)**: Every cluster (`Sandbox`, `Stage`, `Production ×N`) is promoted from a single **[`ClusterClass`](https://cluster-api.sigs.k8s.io/user/guide/configuration/cluster-class/)** overlay via MR/PR, turning provisioning, scaling (`MachineDeployment.replicas`), and CIS-hardened immutable `maxSurge: 1` upgrades into audited Git diffs.\n"
            "2. **Hypervisor-Agnostic &amp; Self-Healing (`CAPV`, `CAPO`, `CAPMOX`, `Metal3` + `MachineHealthCheck`)**: Keep GitOps identical across vSphere, OpenStack, Proxmox VE, and bare metal — swap only `InfrastructureMachineTemplate` — while `MachineHealthCheck` cordons, drains, and replaces `NotReady` nodes automatically and **Rancher Turtles** auto-imports new clusters.\n"
            "3. **Production Pitfall to Avoid — Cap `MachineHealthCheck` Blast Radius &amp; Back Up Management `etcd`**: Set `maxUnhealthy: 40%` so transient SAN/BGP blips never trigger mass VM deletion, pre-bake OS + `RKE2` binaries via `image-builder` + local Harbor for air-gapped node recovery, and practice `clusterctl move` DR drills.\n\n"
            "👉 [**Explore the full 6-layer breakdown, comparison table &amp; YAML in SUSE Rancher →**](rancher.md#architectural-blueprint-declarative-on-premises-kubernetes-fleet-management-gitops-cluster-api-and-rke2) · [🐙 **`kubernetes-sigs/cluster-api`** ↗](https://github.com/kubernetes-sigs/cluster-api) · [🐙 **`CAPRKE2`** ↗](https://github.com/rancher/cluster-api-provider-rke2)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes Multi-Tenancy and Hosted Control Planes: Capsule vs. vCluster vs. Kamaji and HyperShift\n\n"
            "!!! info \"Match Tenant Isolation to Real Risk — Soft Namespace Groups (`Capsule`), Virtual APIs (`vCluster`), or Control-Plane-as-Pods (`Kamaji` / `HyperShift`)\"\n"
            "    Compare **[Capsule (`CNCF Sandbox`)](https://projectcapsule.dev/)** (shared-cluster namespace tenant groups with zero extra control planes), **[vCluster](https://www.vcluster.com/docs/)** (isolated virtual API + SQLite/etcd inside host namespaces for custom CRDs &amp; fast CI), and **Hosted Control Planes** via **[Kamaji (`clastix/kamaji`)](https://github.com/clastix/kamaji)** ([Docs](https://kamaji.clastix.io/)) &amp; **[HyperShift](https://hypershift-docs.netlify.app/)** (`Control-Plane-as-Pods` over dedicated worker clusters, cutting CP VM overhead by `60–75%`). "
            "Expand below or inspect the full YAML and trade-off matrix in [Operators and Controllers](kubernetes-operators-controllers.md#architectural-blueprint-kubernetes-multi-tenancy-and-hosted-control-planes-capsule-vs-vcluster-vs-kamaji-and-hypershift).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Capsule (CNCF Sandbox) · vCluster · Kamaji (Control-Plane-as-Pods) · HyperShift · KaaS Isolation</span>\n\n"
            "[🏗️ Open Full-Page Diagram ↗](images/nubenetes_k8s_multitenancy_kamaji_vcluster_capsule.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📦 Kamaji Repo ↗](https://github.com/clastix/kamaji){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏗️ Expand Kubernetes Multi-Tenancy &amp; Hosted Control Planes Blueprint (Capsule vs. vCluster vs. Kamaji)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes Multi-Tenancy and Hosted Control Planes: Capsule vs. vCluster vs. Kamaji and HyperShift by Nubenetes](images/nubenetes_k8s_multitenancy_kamaji_vcluster_capsule.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_multitenancy_kamaji_vcluster_capsule.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes Multi-Tenancy & Hosted Control Planes\" }\n\n"
            "</div>\n\n"
            "1. **Shared Namespace vs. Virtual Control Plane ([Capsule](https://projectcapsule.dev/), [vCluster](https://www.vcluster.com/docs/))**\n"
            "    - Pick **Capsule** when squads only need isolated namespace groups on managed EKS/AKS/GKE; pick **vCluster** when dev/CI environments need independent CRDs and tenant `cluster-admin` safely.\n"
            "2. **Hosted Control-Plane-as-Pods ([Kamaji](https://kamaji.clastix.io/), [HyperShift](https://hypershift-docs.netlify.app/), [Gardener](https://gardener.cloud/docs/))**\n"
            "    - Runs `kube-apiserver`, scheduler &amp; controller-manager as Pods on a Tier-0 management cluster while tenant workloads run on dedicated bare-metal (`Metal3`) or `KubeVirt` (`CAPK`) nodes via Konnectivity.\n"
            "3. **Production Pitfall to Avoid**: Never share a single `etcd`/host kernel with untrusted workloads, and enforce strict APIServer/datastore rate limits on Kamaji management clusters so one noisy tenant cannot starve siblings.\n\n"
            "👉 [**Explore the full Multi-Tenancy &amp; Hosted Control Planes matrix in Operators and Controllers →**](kubernetes-operators-controllers.md#architectural-blueprint-kubernetes-multi-tenancy-and-hosted-control-planes-capsule-vs-vcluster-vs-kamaji-and-hypershift) · [📦 **Open `clastix/kamaji`** ↗](https://github.com/clastix/kamaji)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Container Storage on Kubernetes: Rook-Ceph (CNCF Graduated) and Longhorn (CNCF Incubating)\n\n"
            "!!! info \"Unified Enterprise CSI Storage (Rook-Ceph) vs. Lean Microservice Block Storage (Longhorn) and OpenEBS Local/NVMe\"\n"
            "    **[Rook-Ceph](https://rook.io/)** (**[CNCF Graduated](https://www.cncf.io/projects/rook/)**) is the **preferred enterprise unified storage standard**, delivering distributed `RBD` block (`RWO`/`RWX`), native POSIX `CephFS` (`RWX`), and erasure-coded S3 object (`RGW`/`COSI`) on raw NVMe/SSD drives. "
            "**[Longhorn](https://longhorn.io/)** (**[CNCF Incubating](https://www.cncf.io/projects/longhorn/)**) runs lightweight per-volume replicated block engines directly on existing `ext4`/`xfs` filesystems with turnkey off-cluster S3 backups and DR—complemented by **[OpenEBS](https://openebs.io/)** (`LocalPV` and `Mayastor` NVMe-oF). "
            "Expand both diagrams below or read the full guide in [Kubernetes Storage](kubernetes-storage.md#architectural-blueprint-container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Rook-Ceph (CNCF Graduated Preferred) · Longhorn (CNCF Incubating) · OpenEBS LocalPV/Mayastor · K8s CSI</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Rook-Ceph Diagram ↗](images/nubenetes_rook_ceph_storage_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔍 Longhorn Diagram ↗](images/nubenetes_longhorn_storage_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">💾 Expand Rook-Ceph (CNCF Graduated) and Longhorn (CNCF Incubating) Storage Diagrams</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Rook-Ceph Architecture — Unified Cloud-Native Storage on Kubernetes (CNCF Graduated) by Nubenetes](images/nubenetes_rook_ceph_storage_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_rook_ceph_storage_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Rook-Ceph Architecture\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Longhorn Architecture — Lightweight Distributed Block Storage (CNCF Incubating) by Nubenetes](images/nubenetes_longhorn_storage_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_longhorn_storage_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Longhorn Architecture\" }\n\n"
            "</div>\n\n"
            "1. **Rook-Ceph — Preferred Enterprise Unified Storage ([Rook](https://rook.io/), [CNCF Project](https://www.cncf.io/projects/rook/))**\n"
            "    - Unifies `RBD` raw block (`KubeVirt` live migration), native POSIX `CephFS` (`RWX`), and S3 `RGW` (`COSI` / `OBC`) with CRUSH failure domains and Erasure Coding (`1.33x–1.5x`).\n"
            "2. **Longhorn &amp; OpenEBS — Lean Distributed Block and Local NVMe ([Longhorn](https://longhorn.io/), [OpenEBS](https://openebs.io/))**\n"
            "    - Longhorn uses per-volume Engine/Replica Pods (`V1` + `V2` SPDK) on host `ext4`/`xfs` with S3 DR volumes; OpenEBS `LocalPV`/`Mayastor` optimizes self-replicated DBs like Kafka and CloudNativePG.\n\n"
            "👉 [**Explore both CSI architectures and StorageClass YAML in Kubernetes Storage →**](kubernetes-storage.md#architectural-blueprint-container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Architecture Comparison: Rook-Ceph vs. Longhorn, OpenEBS and Cloud CSI Drivers\n\n"
            "!!! info \"Unified Scale Storage (Rook-Ceph Graduated) vs. Edge/HCI Block (Longhorn) and Zero-Network LocalPV (OpenEBS)\"\n"
            "    Adopt **[Rook-Ceph](https://rook.io/)** (**CNCF Graduated**) as the default enterprise CSI backbone for multi-tenant on-premise, OpenShift, and KubeVirt clusters needing Block + `RWX` File + S3; use **[Longhorn](https://longhorn.io/)** for edge/SMB/Harvester HCI clusters without raw disks, **[OpenEBS LocalPV](https://openebs.io/)** for app-replicated DBs, and managed Cloud CSI (`AWS EBS/EFS CSI`, `Azure Disk`, `GCP PD`) on hyperscalers. "
            "Expand below or read the full comparison in [Kubernetes Storage](kubernetes-storage.md#architectural-blueprint-kubernetes-storage-comparison-rook-ceph-vs-longhorn-openebs-and-cloud-csi-drivers).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Comparison · Rook-Ceph (Graduated) vs. Longhorn (Incubating) · OpenEBS LocalPV &amp; Cloud CSI</span>\n\n"
            "[🔍 Open Comparison Diagram ↗](images/nubenetes_k8s_storage_rook_vs_longhorn_comparison.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand Rook-Ceph vs. Longhorn, OpenEBS &amp; Cloud CSI Storage Matrix</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Container Storage Comparison — Rook-Ceph vs. Longhorn, OpenEBS and Cloud CSI by Nubenetes](images/nubenetes_k8s_storage_rook_vs_longhorn_comparison.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_storage_rook_vs_longhorn_comparison.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page comparison diagram: Rook-Ceph vs. Longhorn\" }\n\n"
            "</div>\n\n"
            "1. **Enterprise On-Prem &amp; KubeVirt Default**: Rook-Ceph (`CNCF Graduated`) handles `RWO`/`RWX` block, native `CephFS`, and `S3` object in one fault-tolerant cluster.\n"
            "2. **Edge, Harvester HCI &amp; DB-Specific Paths**: Longhorn simplifies small clusters (`host ext4/xfs` + S3 DR), OpenEBS `LocalPV` eliminates network tax for Kafka/CNPG, and Cloud CSI fits managed EKS/AKS/GKE.\n"
            "3. **Production Pitfall to Avoid**: Never deploy Rook-Ceph on 3-node labs lacking dedicated raw disks and `10GbE+` NICs, and never layer `3x` network-replicated volumes beneath self-replicated databases (`CloudNativePG`/`Kafka`).\n\n"
            "👉 [**Explore the full Kubernetes Storage comparison matrix →**](kubernetes-storage.md#architectural-blueprint-kubernetes-storage-comparison-rook-ceph-vs-longhorn-openebs-and-cloud-csi-drivers)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Microsoft Azure Storage Architecture: Core Services, Blob Tiering, Redundancy and Zero-Trust Data Protection\n\n"
            "!!! info \"Five-Layer Azure Storage Blueprint: Core Services, Lifecycle FinOps, WORM, 11–16 Nines &amp; Zero-Trust\"\n"
            "    **[Microsoft Azure Storage](https://learn.microsoft.com/en-us/azure/storage/common/storage-introduction)** powers analytical corpora, AKS `RWX` shares, Terraform state, and compliance archives. Combine **Blobs / ADLS Gen2** (`Blob CSI`), **Azure Files** (`SMB 3.1.1`/`NFS 4.1`, `Files CSI`, File Sync), **Queues** (vs. Service Bus), and **Tables** (vs. Cosmos DB) with automated **`Hot → Cool → Cold → Archive`** FinOps tiering, **`LRS`/`ZRS`/`GRS`/`GZRS`** (`11–16` nines), **WORM** immutability, **Entra Data-Plane RBAC** (`allowSharedKeyAccess: false`), **CMK**, **Private Link / NSP**, and **Defender for Storage**. "
            "Expand below or read the full Azure CLI, Lifecycle JSON, and matrices in [Microsoft Azure](azure.md#architectural-blueprint-microsoft-azure-storage-architecture-access-tiers-redundancy-and-zero-trust-data-protection).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Storage · Blobs &amp; ADLS Gen2 · Files SMB/NFS &amp; AKS CSI · Hot→Archive FinOps · ZRS/GZRS (11–16 Nines) · WORM &amp; Entra RBAC</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_storage_architecture_redundancy_security.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☁️ Expand Microsoft Azure Storage Architecture, Tiering FinOps, Redundancy &amp; Zero-Trust Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Azure Storage Architecture: Core Services, Access Tiers, Redundancy, Data Protection and Zero-Trust Security by Nubenetes](images/nubenetes_azure_storage_architecture_redundancy_security.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_storage_architecture_redundancy_security.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Azure Storage Architecture\" }\n\n"
            "</div>\n\n"
            "1. **Core Services, AKS CSI &amp; Right-Sizing Upgrades**: Blobs/ADLS Gen2 (`Blob CSI`), Azure Files (`SMB 3.1.1`/`NFS 4.1`, `Files CSI RWX`, File Sync), Queue Storage (upgrade to Service Bus + Claim-Check for FIFO/DLQ/`&gt;= 256 KB`), and Table Storage (upgrade to Cosmos DB for global writes/`&lt; 10 ms` SLA).\n"
            "2. **Blob Tiering FinOps, Redundancy Nines &amp; Failover Realities**: Automate `Hot → Cool (30d) → Cold (90d) → Archive (180d, &lt;=15h rehydration)` + old-version expiry; standardize prod on `ZRS` (`12` nines, `RPO = 0` across 3 AZs) or `GZRS`/`RA-GZRS` (`16` nines, async secondary RPO `&lt; 15m`).\n"
            "3. **Zero-Trust Hardening &amp; Production Pitfalls to Avoid**: Enforce `allowSharedKeyAccess: false`, Entra Data-Plane RBAC, User Delegation SAS (`&lt;= 7d`), Private Endpoints + NSP + Defender for Storage, and locked **WORM** immutability — while avoiding `&lt; 128 KB` small-file auto-tiering traps and remembering that **ADLS Gen2 (HNS)** is incompatible with **PITR**.\n\n"
            "👉 [**Explore the full Azure Storage matrices, Azure CLI &amp; Lifecycle JSON in Azure →**](azure.md#architectural-blueprint-microsoft-azure-storage-architecture-access-tiers-redundancy-and-zero-trust-data-protection)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure Blob Storage Top-to-Bottom Blueprint: Storage Account, Containers, Block vs. Append vs. Page Blobs, Access Tiers and Zero-Trust Non-Negotiables\n\n"
            "!!! info \"4-Layer Fast Mental Model: Account Boundary → 3 Blob Types → Block-Blob-Only Access Tiers → Zero-Trust and Redundancy\"\n"
            "    Read **[Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-overview)** from top to bottom: **1. [Storage Account](https://learn.microsoft.com/en-us/azure/storage/common/storage-account-overview)** (naming, SKU, auth, and firewall boundary) → **2. Containers and 3 Blob Types** (`BlockBlob` unstructured, `AppendBlob` logs/audits, `PageBlob` random R/W &amp; legacy VHDs) → **3. [Access Tiers](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview)** (`Hot`, `Cool 30d`, `Cold 90d`, `Archive 180d` — **strictly `Block Blobs` on `Standard GPv2`**) → **4. Non-Negotiables** (**[Entra ID RBAC](https://learn.microsoft.com/en-us/azure/storage/blobs/authorize-access-azure-active-directory)**, **[Private Endpoints](https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints)**, and **`LRS`/`ZRS`/`GRS`/`GZRS`**). "
            "Expand below or read the full comparison tables, Bicep template, and ranked production misconfigurations in [Microsoft Azure](azure.md#architectural-blueprint-azure-blob-storage-top-to-bottom-hierarchy-storage-account-containers-block-vs-append-vs-page-blobs-access-tiers-and-zero-trust-non-negotiables).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Blob Storage · Storage Account Boundary · Block, Append &amp; Page Blobs · Hot/Cool/Cold/Archive Tiering FinOps · Entra ID RBAC · Private Link · ZRS/GZRS Resilience · Terraform/Bicep</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_blob_storage_top_to_bottom_hierarchy.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🪣 Expand Azure Blob Storage Top-to-Bottom Blueprint (Block vs. Append vs. Page, Tiers &amp; Production Pitfalls)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Blob Storage Top-to-Bottom Hierarchy: Storage Account, Containers, Block vs. Append vs. Page Blobs, Access Tiers and Zero-Trust Non-Negotiables by Nubenetes](images/nubenetes_azure_blob_storage_top_to_bottom_hierarchy.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_blob_storage_top_to_bottom_hierarchy.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Blob Storage Top-to-Bottom Hierarchy\" }\n\n"
            "</div>\n\n"
            "1. **Layer 1 &amp; Layer 2 — Storage Account Boundary &amp; Block vs. Append vs. Page Blobs**: Lock `Standard GPv2` vs. `Premium`, flat vs. `HNS`, `allowSharedKeyAccess: false`, and `publicNetworkAccess: Disabled` at the account; choose immutable `x-ms-blob-type` (`BlockBlob` `~190.7 TiB` unstructured, `AppendBlob` `~195 GiB` tail-only logs, `PageBlob` `8 TiB` random R/W — use **Azure Managed Disks** for modern VMs).\n"
            "2. **Layer 3 — Block-Blob-Only Access Tiers (`Hot`, `Cool 30d`, `Cold 90d`, `Archive 180d`)**: Blob-level tiering applies **exclusively to `Block Blobs`** on `Standard GPv2` (never `Append` or `Page` blobs); plan around `30d`/`90d`/`180d` minimum retention windows and offline `Archive` rehydration (`Standard &lt;= 15h`, `High &lt; 1h` for `&lt; 10 GB`).\n"
            "3. **Layer 4 Non-Negotiables &amp; Top Production Misconfigurations**: Enforce **Entra ID RBAC** + **Private Endpoints** (`privatelink.blob.core.windows.net` DNS) + **`ZRS`/`GZRS`** (`12–16` nines; async `GRS`/`GZRS` `RPO &lt; 15m`), and watch the top traps: `&lt; 128 KB` Lifecycle churn/early-deletion fees (`#1 FinOps`), shared keys left ON (`#1 Security`), wrong blob type, and single-AZ `LRS` in prod.\n\n"
            "👉 [**Explore the full 4-layer hierarchy, comparison tables &amp; hardened Bicep in Azure →**](azure.md#architectural-blueprint-azure-blob-storage-top-to-bottom-hierarchy-storage-account-containers-block-vs-append-vs-page-blobs-access-tiers-and-zero-trust-non-negotiables)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes Backup, Disaster Recovery and Multi-Region Resilience: Velero, VolSync and DORA Tiers\n\n"
            "!!! info \"GitOps Rebuilds Stateless Apps (RPO 0) — Protect PVCs, State and Traffic With Velero, VolSync and ExternalDNS\"\n"
            "    Raw `etcd` snapshots alone never recover cross-cloud clusters cleanly. Pair **GitOps (`Argo CD` / `Flux`)** for declarative manifests with **[Velero](https://velero.io/docs/)** (`CSI VolumeSnapshots` + Kopia data mover to cross-account **Object Lock WORM** buckets), **[VolSync](https://volsync.readthedocs.io/en/stable/)** asynchronous PVC replication, native WAL/Mirroring (`CloudNativePG` / `Kafka`), and **[ExternalDNS](https://kubernetes-sigs.github.io/external-dns/latest/)** GSLB failover across **EU DORA** `RPO`/`RTO` tiers. "
            "Expand below or read the full playbook in [Kubernetes Backup and Migrations](kubernetes-backup-migrations.md#architectural-blueprint-kubernetes-backup-disaster-recovery-and-multi-region-resilience).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Velero · CSI Snapshots · VolSync · WORM Object Lock · ExternalDNS GSLB · EU DORA RPO/RTO</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_backup_dr_multi_region.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛟 Expand Kubernetes Backup, Disaster Recovery &amp; Multi-Region Resilience Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes Backup, Disaster Recovery and Multi-Region Resilience by Nubenetes](images/nubenetes_k8s_backup_dr_multi_region.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_backup_dr_multi_region.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes Backup & DR\" }\n\n"
            "</div>\n\n"
            "1. **Three Recovery Planes**: GitOps rebuilds stateless deployments &amp; RBAC (`RPO = 0`); **[Velero](https://velero.io/docs/)** + **[VolSync](https://volsync.readthedocs.io/en/stable/)** protect PVCs and CRDs; database WAL / Kafka MirrorMaker preserve transactional integrity.\n"
            "2. **Cost vs. RPO/RTO Tiers**: **Tier A Cold Restore** (`1–24h` RPO, `1.0x`), **Tier B Pilot Light / Warm Standby** (`5–15m` RPO, `~1.4x`), and **Tier C Active-Active** (`&lt; 60s` RTO via **[ExternalDNS](https://kubernetes-sigs.github.io/external-dns/latest/)** GSLB, `2.2x`).\n"
            "3. **EU DORA Readiness**: Enforce cross-account **WORM Object Lock** backups to neutralize ransomware and run automated quarterly restore Game Days verifying actual end-to-end `RTO`.\n\n"
            "👉 [**Explore the full RPO/RTO tier matrix and DORA checklist in Backup and Migrations →**](kubernetes-backup-migrations.md#architectural-blueprint-kubernetes-backup-disaster-recovery-and-multi-region-resilience)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## AI Engineering, Agentic Architectures and RAG\n\n"
            f"{build_ai_big_picture_section(heading_level='###', include_anchor_note=True)}"
            "### AI Concept Atlas: 48 AI-Agnostic Concepts Across 8 Regions (Foundations to Production)\n\n"
            "!!! info \"Interactive Source: Mapa de la IA (#orq) — Expanded Vendor-Neutral &amp; Cloud Native on Nubenetes\"\n"
            "    Built upon the 48-concept, 8-region hexagonal continent in **[Mapa de la IA (`claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq`)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)**, this AI-agnostic atlas covers **Foundations (`6`)**, **Models (`6`)**, **Interaction (`5`)**, **Knowledge and RAG (`5`)**, **Agents (`9`)**, **Evaluation (`4`)**, **Security and Ethics (`6`)**, and **Production (`7`)**, pairing **[Claude](https://docs.anthropic.com/en/docs/welcome)** and **[Azure](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** primitives with portable equivalents across **[OpenAI](https://platform.openai.com/docs/overview)**, **[Gemini](https://ai.google.dev/gemini-api/docs)**, **[Mistral](https://docs.mistral.ai/)**, **Open Weights ([vLLM](https://docs.vllm.ai/en/latest/))**, **AWS**, **GCP**, and **[Kubernetes](https://kubernetes.io/docs/home/)**. "
            "Launch the **[Interactive 48-Concept Atlas in Artificial Intelligence](ai.md#architectural-blueprint-the-48-concept-ai-atlas-ai-agnostic-map-from-foundations-to-production)**, expand the static poster below, or watch the [27-Part YouTube Masterclass](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw) and [26-Min Deep Dive Podcast](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">48 Concepts · 8 Regions · 10-Step Route · #orq Multi-Agent · AI-Agnostic</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🧭 Launch Interactive Atlas →](ai.md#architectural-blueprint-the-48-concept-ai-atlas-ai-agnostic-map-from-foundations-to-production){: .devops-stack-fullscreen } [🔍 Static SVG Poster ↗](images/nubenetes_ai_concept_atlas_48_hexagons.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🗺️ Mapa de la IA (#orq) ↗](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 27-Video Playlist ↗](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ 26-Min Podcast ↗](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🖼️ Expand Static 48-Concept AI Atlas Poster, #orq Summary &amp; 26-Min Podcast</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![The 48-Concept AI Atlas — AI-Agnostic Map from Foundations to Production by Nubenetes](images/nubenetes_ai_concept_atlas_48_hexagons.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_concept_atlas_48_hexagons.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page SVG poster\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Hardening Enterprise AI Beyond the Demo — 26-Minute NotebookLM Deep Dive Podcast covering The 48-Concept AI Atlas by Nubenetes](images/nubenetes_ai_atlas_podcast_cover.svg){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 26-Min Deep Dive Podcast on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the **26-Min NotebookLM Podcast** on YouTube · 📺 Or explore the [**27-Part AI Atlas Video Playlist (PLaeTtfcGN1dw)** ↗](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Foundations, Models and Context Design (`ML` → `Tok` → `Pr` → `Ctx` / `Rsn`)**\n"
            "    - Combines core transformers, tokenization, and embeddings with vendor-neutral routing across **[Claude](https://docs.anthropic.com/en/docs/welcome)**, **[Gemini](https://ai.google.dev/gemini-api/docs)**, **[OpenAI](https://platform.openai.com/docs/overview)**, **[Mistral](https://docs.mistral.ai/)**, and self-hosted open weights (**[Llama](https://www.llama.com/docs/overview/)**, **[DeepSeek](https://api-docs.deepseek.com/)**, **[Qwen](https://qwen.readthedocs.io/en/latest/)** via **[vLLM](https://docs.vllm.ai/en/latest/)**).\n"
            "2. **RAG, MCP Tools and `#orq` Multi-Agent Orchestration (`RAG` → `Tool` → `MCP` → `Orq`)**\n"
            "    - Pairs hybrid retrieval (**[Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)**, **[GraphRAG](https://microsoft.github.io/graphrag/)**, `OKF`) with standardized **[MCP](https://modelcontextprotocol.io/introduction)**, **[`SKILL.md`](https://agentskills.io/)**, and **[`AGENTS.md`](https://agents.md/)**; reserves **Multi-Agent Orchestration (`#orq`)** for context-window limits, parallel fan-out, or genuine specialization—splitting **by context boundary, not task type**.\n"
            "3. **Evals, OWASP/EU Governance and Cloud Native Production (`Eval` → `Inj` → `API` / `K8s`)**\n"
            "    - Hardens non-deterministic agents with **`LLM-as-a-judge`** ([Ragas](https://docs.ragas.io/en/stable/) / [Promptfoo](https://www.promptfoo.dev/docs/intro/)), **[OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)**, **[OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)** + **[EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)** / **[NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)** controls, prompt/KV caching, async batch APIs, and serverless (**[ACA](https://learn.microsoft.com/en-us/azure/container-apps/overview)**, **[Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run)**, **[Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)**) or Kubernetes (**[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)**, **[EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)**, **[GKE](https://cloud.google.com/kubernetes-engine/docs)**, **[OpenShift AI](https://www.redhat.com/en/technologies/cloud-computing/openshift/openshift-ai)**).\n\n"
            "🧭 [**Launch Interactive 48-Concept Atlas &amp; Full Matrix in AI →**](ai.md#architectural-blueprint-the-48-concept-ai-atlas-ai-agnostic-map-from-foundations-to-production) · [📺 **Watch 27-Part YouTube Masterclass (PLaeTtfcGN1dw)** ↗](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw) · [🎙️ **26-Min Podcast** ↗](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA) · [🗺️ **Original Mapa de la IA (`#orq`)** ↗](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Production Agentic AI System Design (The 9-Layer Blueprint)\n\n"
            "!!! info \"Beyond the LLM: 9 Architectural Layers for Enterprise Agentic AI\"\n"
            "    A demo agent only needs an LLM and a few tools — a production agentic system is a **9-layer distributed system** spanning an **AI Gateway**, durable multi-agent **Orchestration**, tiered **Models**, standardized **MCP Tools** with human approval, hybrid **RAG/GraphRAG Memory**, an **Async Kubernetes Backbone**, a cross-cutting **Trust Layer**, and **Eval-Gated CI/CD**. "
            "Read the full reference breakdown and comparison matrix in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-production-agentic-ai-system-design).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">9 Layers · AI Gateway · Multi-Agent · MCP · Async K8s · Trust Layer · Eval CI/CD</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_agentic_system_design_9_layers.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧠 Expand 9-Layer Production Agentic AI System Design Diagram and Breakdown</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Production Agentic AI System Design — The 9 Architectural Layers Beyond the LLM](images/nubenetes_agentic_system_design_9_layers.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_agentic_system_design_9_layers.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "!!! tip \"Why Kubernetes Matters Here — And Why This Is the Natural Evolution of DevOps and SRE\"\n"
            "    - **Kubernetes as the Structural Backbone (Layers 2, 4, 5, 7, 8 and 9)**: While the LLM itself may live behind a managed API or self-hosted GPU pool ([vLLM](https://docs.vllm.ai/en/latest/)), **Kubernetes** (AKS, EKS, GKE, or OpenShift) is the control plane that keeps the other 8 layers production-grade: running resilient event-driven agent workers ([Kafka](https://kafka.apache.org/documentation/), [Temporal](https://docs.temporal.io/), [KEDA](https://keda.sh/docs/latest/)), sandboxing [MCP](https://modelcontextprotocol.io/introduction) tool servers with NetworkPolicies and per-agent OIDC identities, hosting AI Gateways, and executing progressive canary rollouts with [Helm](https://helm.sh/docs/) and [Argo CD](https://argo-cd.readthedocs.io/en/stable/).\n"
            "    - **The Natural Evolution of DevOps and SRE Profiles**: Classic DevOps and SRE mastered deterministic systems—GitOps, autoscaling, observability, zero-trust networking, SLOs, and automated rollbacks. Production Agentic AI layers **non-deterministic reasoning** onto those exact same foundations: prompts and agent graphs become versioned code, CI tests expand into automated **Eval Gates** ([Ragas](https://docs.ragas.io/en/stable/)), golden signals expand to **quality, latency, guardrail, and token-cost SLOs** ([OpenTelemetry](https://opentelemetry.io/docs/), [Langfuse](https://langfuse.com/docs)), and DevOps/SRE engineers naturally evolve into **AI Platform and Agentic Reliability Engineers**.\n\n"
            "1. **Entry, Traffic Control and Multi-Agent Coordination (Layers 1–3)**\n"
            "    - **Layer 1 — Channels**: User and system entry points across Web, Mobile, Microsoft Teams, Slack, and REST/Streaming APIs.\n"
            "    - **Layer 2 — AI Gateway**: Centralized auth, token rate limits, cost tracking, semantic caching, and model routing ([Azure APIM GenAI Gateway](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities) · [LiteLLM](https://docs.litellm.ai/docs/) · [Kong AI Gateway](https://docs.konghq.com/gateway/latest/ai-gateway/)).\n"
            "    - **Layer 3 — Orchestration and Durable Checkpoints**: Supervisor agent delegating to specialist agents (Research, Action, Review) with pause/resume state checkpoints ([LangGraph](https://langchain-ai.github.io/langgraph/) · [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) · [Google ADK](https://google.github.io/adk-docs/) · [Strands Agents](https://strandsagents.com/latest/)).\n"
            "2. **Intelligence, Governed Tools and Enterprise Context (Layers 4–6)**\n"
            "    - **Layer 4 — Models**: Small-model-first routing for routine tasks, frontier escalation for complex reasoning, and open-weight fallbacks ([Azure OpenAI](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/overview) · [Gemini API](https://ai.google.dev/gemini-api/docs) · [Claude](https://docs.anthropic.com/en/docs/welcome) · [vLLM](https://docs.vllm.ai/en/latest/)).\n"
            "    - **Layer 5 — Tools (MCP)**: Standardized enterprise API and database execution via [Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction) servers with explicit human-in-the-loop (HITL) approval gates for high-impact actions.\n"
            "    - **Layer 6 — Knowledge and Memory**: Hybrid vector RAG, GraphRAG, short-term session state, and long-term episodic memory ([Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search) · [Qdrant](https://qdrant.tech/documentation/) · [Neo4j](https://neo4j.com/docs/) · [Redis](https://redis.io/docs/latest/) · [PostgreSQL](https://www.postgresql.org/docs/) / [pgvector](https://github.com/pgvector/pgvector)).\n"
            "3. **Execution Backbone, Cross-Cutting Trust and CloudOps (Layers 7–9)**\n"
            "    - **Layer 7 — Async Backbone**: Event-driven long-running execution replacing brittle synchronous HTTP timeouts on [Kubernetes](https://kubernetes.io/docs/home/) ([Apache Kafka](https://kafka.apache.org/documentation/) · [NATS](https://docs.nats.io/) · [Temporal](https://docs.temporal.io/) · [KEDA](https://keda.sh/docs/latest/)).\n"
            "    - **Layer 8 — Trust Layer (Cross-Cutting)**: Input/output guardrails, fallbacks, emergency kill switches, automated evals, distributed tracing, immutable audit logs, and per-agent identity ([NVIDIA NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html) · [Ragas](https://docs.ragas.io/en/stable/) · [Langfuse](https://langfuse.com/docs) · [OpenTelemetry](https://opentelemetry.io/docs/)).\n"
            "    - **Layer 9 — CI/CD and Cloud Operations**: Versioned prompts, tool schemas, and workflows shipped via `Commit -> Build -> Eval Gate -> 5% Canary -> Full Rollout` with automatic rollback ([GitHub Actions](https://docs.github.com/en/actions) · [Azure DevOps](https://learn.microsoft.com/en-us/azure/devops/) · [Docker](https://docs.docker.com/) · [Helm](https://helm.sh/docs/) · [Argo CD](https://argo-cd.readthedocs.io/en/stable/)).\n\n"
            "👉 [**Explore the full 9-layer blueprint and matrix in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-production-agentic-ai-system-design)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Zero-Trust Agentic Request Path, FinOps and Autonomy Spectrum\n\n"
            "!!! info \"Complementing the 9-Layer Stack: End-to-End Request Lifecycle and Right-Sized Autonomy\"\n"
            "    While **[FastAPI](https://fastapi.tiangolo.com/) + [LangGraph](https://langchain-ai.github.io/langgraph/)** is a clean baseline for agent orchestration, production enterprise deployments harden every hop with **Zero-Trust dual identity** (OAuth2 OBO + [SPIFFE / SPIRE](https://spiffe.io/docs/latest/spiffe-about/overview/)), [Envoy AI Gateway](https://aigateway.envoyproxy.io/) / [Kubernetes Gateway API](https://gateway-api.sigs.k8s.io/), [NVIDIA NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html), [gVisor](https://gvisor.dev/docs/)-sandboxed [MCP](https://modelcontextprotocol.io/introduction) &amp; [A2A](https://a2a-protocol.org/latest/) tools, [Temporal](https://docs.temporal.io/) async HITL approvals, FinOps token circuit breakers, and explicit **Tier 1 → Tier 3 Autonomy Sizing**. "
            "Expand below or read the full upgrade guide in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-zero-trust-agentic-request-path-finops-and-autonomy-spectrum).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Zero-Trust · Guardrails · FastAPI &amp; LangGraph · Sandboxed MCP · FinOps · Autonomy Spectrum</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_agentic_request_path_and_autonomy.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Zero-Trust Agentic Request Path &amp; Autonomy Spectrum Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Production Agentic AI Zero-Trust Request Path and Autonomy Spectrum by Nubenetes](images/nubenetes_agentic_request_path_and_autonomy.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_agentic_request_path_and_autonomy.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Edge Security, Dual Identity &amp; Guardrails ([K8s Gateway API](https://gateway-api.sigs.k8s.io/), [Envoy AI GW](https://aigateway.envoyproxy.io/), [SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/), [NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html))**\n"
            "    - Enforces WAF/rate limits, pairs delegated user OAuth2 OBO/RBAC with cryptographic per-agent workload IDs, and screens both inputs and grounded outputs for PII, prompt injection, and schema drift.\n"
            "2. **Orchestration, Sandboxed MCP/A2A Tools &amp; State ([FastAPI](https://fastapi.tiangolo.com/), [LangGraph](https://langchain-ai.github.io/langgraph/), [Temporal](https://docs.temporal.io/), [gVisor](https://gvisor.dev/docs/), [LiteLLM](https://docs.litellm.ai/docs/))**\n"
            "    - Supports Planner/Research/Validator topologies with [Temporal](https://docs.temporal.io/) async HITL approvals, permission-aware RAG, [gVisor](https://gvisor.dev/docs/)-isolated MCP/A2A execution, [Redis](https://redis.io/docs/latest/) cache, [PostgreSQL](https://www.postgresql.org/docs/) checkpoints, and token circuit breakers.\n"
            "3. **Right-Sized Autonomy &amp; Continuous Telemetry ([OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/), [LangSmith](https://docs.smith.langchain.com/), [Datadog LLM Obs](https://docs.datadoghq.com/llm_observability/))**\n"
            "    - Start at **Tier 1 (Deterministic Workflow)**, use **Tier 2 (Single Scoped Agent)** for ~80% of dynamic enterprise tasks, and escalate to **Tier 3 (Multi-Agent Graph)** only when eval metrics justify the latency and token cost.\n\n"
            "👉 [**Explore the full Zero-Trust Request Path &amp; Autonomy matrix in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-zero-trust-agentic-request-path-finops-and-autonomy-spectrum)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AI Agent Harness Architecture: Model Plus Harness on Microsoft Agent Framework, Foundry and AKS\n\n"
            "!!! info \"Agent = Model + Harness — The Model Reasons, The Harness Acts (`Microsoft Agent Framework · Foundry Hosted Agents GA · Ignite 2026 AKS`)\"\n"
            "    The foundation model is only half of a production agent: the surrounding **agent harness** handles **1. The Loop** (`tool call → result → repeat`), **2. Memory** (`retention &amp; context compaction`), **3. Guardrails** (`tool approvals &amp; iteration caps`), and **4. Observability** (`every step traced`)—so `same LLM + different harness = radically different results`. On Azure, **[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/concepts/harness)** ships a ready-to-use harness (`.NET`, `Python`, `Go`), **[Foundry Hosted Agents (GA July 2026)](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)** run the harness of your choice (`Agent Framework`, `LangGraph`, `GitHub Copilot SDK`), and **[Ignite 2026](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/)** brings Hosted Agents to your own **AKS** clusters. "
            "Expand below or read the full taxonomy (`Framework vs. Harness vs. Runtime`) in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Agent = Model + Harness · Loop · Compaction · Tool Approvals · MS Agent Framework · Foundry GA · Ignite 2026 AKS</span>\n\n"
            "[⚙️ Open Full-Page Diagram ↗](images/nubenetes_ai_agent_harness_architecture_foundry_aks.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚙️ Expand AI Agent Harness Architecture (Model + Harness, Foundry GA &amp; AKS)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Agent Harness Architecture: Model Plus Harness on Microsoft Agent Framework, Foundry and AKS by Nubenetes](images/nubenetes_ai_agent_harness_architecture_foundry_aks.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_agent_harness_architecture_foundry_aks.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AI Agent Harness Architecture\" }\n\n"
            "</div>\n\n"
            "1. **The 4-Pillar Harness Around the LLM (`Loop`, `Memory`, `Guardrails`, `Observability`)**\n"
            "    - Turns raw model tokens into reliable software via `plan/execute` loops, automated context compaction, explicit tool approvals + iteration caps, and step-level **[OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)** traces.\n"
            "2. **Framework vs. Harness vs. Runtime &amp; Azure 2026 Stack ([MS Agent Framework](https://learn.microsoft.com/en-us/agent-framework/concepts/harness), [Foundry Hosted Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents), [Ignite 2026 AKS](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/))**\n"
            "    - Combines SDK graph builders (**Frameworks**), built-in execution loops/compaction/approvals (**Harnesses** in `.NET`/`Python`/`Go` or `GitHub Copilot SDK`), and managed/AKS hosting planes (**Runtimes** GA since July 2026, now deployable on customer AKS).\n"
            "3. **Production Pitfall to Avoid**: Do not swap foundation models blindly when reliability drops—evaluate and harden the **harness** (loop caps, compaction, tool feedback, and HITL approvals) first on fixed eval benchmarks.\n\n"
            "👉 [**Explore the full AI Agent Harness blueprint, taxonomy &amp; Foundry/AKS matrix in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-ai-agent-harness-architecture-model-plus-harness-on-microsoft-agent-framework-foundry-and-aks)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Microsoft Foundry Agents Compared: Prompt Agents (Configure) vs. Hosted Agents (Code, Entra Agent ID, AKS and Logic Apps)\n\n"
            "!!! info \"Start With a Prompt Agent — Graduate to Hosted Agents Only for Custom Loops, Sandboxes, or AKS\"\n"
            "    With the legacy Microsoft Foundry portal workflow designer **retired on December 1, 2026** and **Hosted Agents on AKS entering Public Preview on December 7, 2026**, pick the right runtime cleanly: **[Prompt Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)** (*Configure*: zero containers, CI/CD versioned, tokens + tool calls only) vs. **[Hosted Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)** (*Code &amp; Deploy*: containers running MS Agent Framework, LangGraph, or OpenAI Agents SDK, isolated per-session sandboxes, dedicated **[Microsoft Entra Agent ID](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id)**, `vCPU`/RAM hours, optional AKS hosting). Keep deterministic triggers, approvals, and retries outside the LLM in **[Azure Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-overview)**. "
            "Expand below or read the full comparison, YAML boundary, and multi-cloud parity in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-prompt-agents-vs-hosted-agents-configure-vs-code-and-deploy-aks-preview-and-logic-apps).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Microsoft Foundry · Prompt Agents (Configure) vs. Hosted Agents (Code &amp; Containers) · Entra Agent ID · AKS Preview · Logic Apps</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_microsoft_foundry_prompt_vs_hosted_agents.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand Microsoft Foundry Prompt Agents vs. Hosted Agents Architecture &amp; Decision Guide</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Foundry Prompt Agents vs. Hosted Agents: Configure vs. Code and Deploy, Entra Agent ID, AKS Preview and Logic Apps Boundary by Nubenetes](images/nubenetes_microsoft_foundry_prompt_vs_hosted_agents.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_microsoft_foundry_prompt_vs_hosted_agents.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Foundry Prompt vs. Hosted Agents\" }\n\n"
            "</div>\n\n"
            "1. **Prompt Agents (`Configure` — Platform-Managed)**: Instructions + model + tools (`Foundry IQ` / `Azure AI Search`, `MCP`), zero containers, CI/CD versioned updates, and **tokens + tool calls billing only** — the default starting point for fast triage, Q&amp;A, and single-loop tasks.\n"
            "2. **Hosted Agents (`Code &amp; Deploy` — Containers &amp; AKS Preview)**: Package custom loops (**Microsoft Agent Framework**, **LangGraph**, **OpenAI Agents SDK**) with isolated per-session sandboxes, persistent session files, dedicated **[Microsoft Entra Agent ID](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id)** auditing, and deployment onto managed Foundry or your own **AKS** cluster (Public Preview Dec 7, 2026) — billed on `vCPU`/memory hours plus tokens.\n"
            "3. **Rule of Thumb &amp; Production Pitfall**: Start with a **Prompt Agent** and move to a **Hosted Agent** only when custom control, sandboxes, or AKS are genuinely required; following the Dec 1 legacy portal workflow retirement, keep deterministic triggers, approvals, and retries outside the LLM in **[Azure Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-overview)** (or **[Temporal](https://docs.temporal.io/)**).\n\n"
            "👉 [**Explore the full Prompt vs. Hosted Agents comparison, YAML boundary &amp; multi-cloud parity in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-prompt-agents-vs-hosted-agents-configure-vs-code-and-deploy-aks-preview-and-logic-apps)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Managed Hosted LangGraph Agents in Microsoft Foundry Agent Service\n\n"
            "!!! info \"From Laptop Prototype to Production: Use → Run → Improve (Foundry Agent Service &amp; Customer-Managed AKS)\"\n"
            "    Taking a **[LangGraph](https://langchain-ai.github.io/langgraph/)** shopping assistant into real enterprise scenarios means wrapping the graph in **[Foundry Agent Service](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview)** managed hosting (`Lab 01`), **[Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview)** + **[Foundry Evaluations](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/evaluate-sdk)** (`Lab 02`), **[Foundry IQ](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** on **[Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search)** + Inventory **API &amp; [MCP](https://modelcontextprotocol.io/introduction) Toolbox** (`Lab 03`), **Foundry Memory** (`Lab 04`), **[Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/whatis)** RBAC (`Lab 05`), and streaming **Web Chat** latency optimization (`Lab 06`). "
            "In addition, as of the **December 7, 2026 Public Preview**, hosted AI agents can run on customer-managed **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** clusters governed through **[Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/what-is-azure-pipelines)**, **[Entra Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)**, **[AKS Network Policies](https://learn.microsoft.com/en-us/azure/aks/use-network-policies)**, **[Azure Policy](https://learn.microsoft.com/en-us/azure/aks/use-azure-policy)**, **[Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/overview)**, and mandatory **[Human Approval](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)**. "
            "Expand below or explore both companion blueprints and the Kubernetes/OSS portability matrix in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-managed-hosted-langgraph-agents-in-microsoft-foundry-agent-service).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">LangGraph · Foundry Agent Service · Customer-Managed AKS · Azure Pipelines · Entra Workload ID · HITL Approval</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Diagram 1: 6-Lab Foundry ↗](images/nubenetes_foundry_langgraph_agent_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🛡️ Diagram 2: Azure DevOps &amp; AKS HITL ↗](images/nubenetes_ai_agents_azure_devops_aks_foundry.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🧪 Official 6-Lab Workshop ↗](https://microsoft-foundry.github.io/foundry-agent-service-workshop/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Managed Hosted LangGraph in Foundry Agent Service &amp; Customer-Managed AKS DevOps Blueprint (2 Companion Diagrams)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Managed Hosted LangGraph Agents in Microsoft Foundry Agent Service by Nubenetes](images/nubenetes_foundry_langgraph_agent_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_foundry_langgraph_agent_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Agents in Azure DevOps and Microsoft Foundry on Customer-Managed AKS by Nubenetes](images/nubenetes_ai_agents_azure_devops_aks_foundry.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_agents_azure_devops_aks_foundry.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Azure DevOps and AKS HITL diagram\" }\n\n"
            "</div>\n\n"
            "1. **Managed Hosting, Memory &amp; Governed Tools (`Labs 01, 03 &amp; 04`)**\n"
            "    - Hosts **[LangGraph](https://langchain-ai.github.io/langgraph/)** + **[Foundry Models](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** cleanly on **[Foundry Agent Service](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview)** while **Foundry Memory** (OSS equivalent: [Mem0](https://docs.mem0.ai/overview) / [Redis](https://redis.io/docs/latest/)) preserves preferences and a unified **Toolbox** invokes **[Foundry IQ](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** ([Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search)) plus live Inventory Web API &amp; **[MCP](https://modelcontextprotocol.io/introduction)** endpoints.\n"
            "2. **Zero-Key Entra ID Governance &amp; Continuous Telemetry (`Labs 02 &amp; 05`)**\n"
            "    - Enforces **[Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/whatis)** RBAC/managed identity across every tool hop and streams **[OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)** traces &amp; **[Foundry Evaluations](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/evaluate-sdk)** into **[Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview)** (Kubernetes equivalents: **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** + **[Langfuse](https://langfuse.com/docs)** + **[Promptfoo](https://www.promptfoo.dev/docs/intro/)** / **[Ragas](https://docs.ragas.io/en/stable/)**).\n"
            "3. **Use → Run → Improve Feedback Loop (`Lab 06`)**\n"
            "    - Connects Customer Web Chat &amp; **[Foundry Portal](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** telemetry directly back into evals and latency optimizations ([Official 6-Lab Workshop](https://microsoft-foundry.github.io/foundry-agent-service-workshop/)) before each next agent version ships.\n"
            "4. **Customer-Managed AKS &amp; Azure DevOps Production Operations (`Public Preview — Dec 7, 2026`)**\n"
            "    - Microsoft Foundry manages the hosted agent lifecycle while your platform team owns the customer-managed **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** cluster (`Pipeline Failure → Analyze Logs → Recommend Fix → Human Approval → Deploy Safely`): automate deployments via **[Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/what-is-azure-pipelines)**, scope permissions with **[Entra Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)**, enforce **[K8s Network Policies](https://learn.microsoft.com/en-us/azure/aks/use-network-policies)** and **[Azure Policy](https://learn.microsoft.com/en-us/azure/aks/use-azure-policy)**, monitor activity in **[Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/overview)**, and **require [Human Approval](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)** before critical production changes — because an agent that applies changes unreviewed turns a bad suggestion into an incident.\n\n"
            "👉 [**Explore the full 6-lab breakdown, customer-managed AKS DevOps controls &amp; Kubernetes matrix in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-managed-hosted-langgraph-agents-in-microsoft-foundry-agent-service) · [🧪 **Open Official Workshop** ↗](https://microsoft-foundry.github.io/foundry-agent-service-workshop/)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Microsoft Foundry Hosted Agents on Bring-Your-Own AKS: Kata MicroVMs, Private MCP Tools, Egress Proxy and Dual-Layer Governance\n\n"
            "!!! info \"Can an AI Agent Use a Private MCP Tool With No Public Endpoint — and Still Be Stopped From Deleting an Order?\"\n"
            "    Run **[Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)** hosted agents on your own **[AKS](https://learn.microsoft.com/en-us/azure/aks/use-pod-sandboxing)** cluster (public preview): Foundry manages endpoints, versions, Entra Agent Identity, and `standby_pool` warm pools (`~9 s` cold → `~2.3 s` pooled), while your cluster runs each session in its own **Kata microVM** behind an external **`foundry-egress-proxy`** with VNet-peered private MCP access (`10.100.0.7`, zero public ingress). Explore all **5 demo use cases** in **[`lyantovski/foundry-hosted-agents-on-aks` (GitHub, MIT)](https://github.com/lyantovski/foundry-hosted-agents-on-aks)** and the full walkthrough in **[Lior Yantovski's Medium article](https://medium.com/@lioryantovski/microsoft-foundry-hosted-agents-on-aks-bring-your-own-aks-cluster-foundry-will-provide-a-control-de64326331a6)**. "
            "Expand below or read the measured scenario matrix and hosting decision fork in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-hosted-agents-on-bring-your-own-aks-kata-microvms-private-mcp-tools-egress-proxy-and-dual-layer-governance).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Foundry BYO AKS (Preview) · Kubernetes · Kata MicroVMs · Private MCP · Egress Proxy · AGT Policy · Warm Pools</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_microsoft_foundry_byo_aks_kata_agt_mcp.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 GitHub Repo (5 Use Cases) ↗](https://github.com/lyantovski/foundry-hosted-agents-on-aks){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [✍️ Medium Article ↗](https://medium.com/@lioryantovski/microsoft-foundry-hosted-agents-on-aks-bring-your-own-aks-cluster-foundry-will-provide-a-control-de64326331a6){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Microsoft Foundry Hosted Agents on BYO AKS (Kata MicroVMs, Private MCP &amp; Dual-Layer AGT + Egress)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Foundry Hosted Agents on Bring-Your-Own AKS — Kata MicroVMs, Private MCP Tools, Egress Proxy and Dual-Layer Governance by Nubenetes](images/nubenetes_microsoft_foundry_byo_aks_kata_agt_mcp.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_microsoft_foundry_byo_aks_kata_agt_mcp.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Foundry Hosted Agents on BYO AKS\" }\n\n"
            "</div>\n\n"
            "1. **Co-Owned Foundry Control Plane + BYO AKS Kata MicroVMs &amp; Warm Pools (`Use Cases 1 &amp; 2`)**\n"
            "    - Foundry owns the Responses endpoint, agent versions, Entra identity, and session orchestration (`x-agent-foundry-call-id` across a 4-agent team); your Azure Linux **`KataVmIsolation`** pool runs one isolated microVM per session, with **`standby_pool`** warm pools cutting cold start from **`~9 s` to `~2.3 s`** (`~0.5 vCPU` reserved per `wp-*` pod).\n"
            "2. **Private MCP Over VNet Peering + Dual-Layer AGT &amp; External Egress Proxy (`Use Cases 3–5`)**\n"
            "    - Connects `order-assistant` to an Azure Functions `/mcp` server reachable only via Private Endpoint (`10.100.0.7`, public site `403 Ip Forbidden`), pairing in-agent **[AGT](https://github.com/microsoft/agent-governance-toolkit)** (`allow` reads, `require_approval` cancel, `deny` delete) with the external **`foundry-egress-proxy`** default-Deny host allow-list.\n"
            "3. **Hosting Decision Fork &amp; Production Pitfall — Always Enforce Both Layers**: Switching AGT **off** let **`delete_order` succeed (`8.0 s`)** even with egress enforced, because every MCP call is `POST /mcp` to the same allowed host; pick **[ACA Dynamic Sessions](https://learn.microsoft.com/en-us/azure/container-apps/sessions)** for serverless code sandboxes, Foundry-managed hosting for zero AKS ops, or BYO AKS for private-VNet MCP tools and strict cluster governance (preview, non-production only).\n\n"
            "👉 [**Explore the 5 use cases, measured matrix &amp; YAML in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-hosted-agents-on-bring-your-own-aks-kata-microvms-private-mcp-tools-egress-proxy-and-dual-layer-governance) · [🐙 **GitHub Repo (`MIT`)** ↗](https://github.com/lyantovski/foundry-hosted-agents-on-aks) · [✍️ **Medium Article** ↗](https://medium.com/@lioryantovski/microsoft-foundry-hosted-agents-on-aks-bring-your-own-aks-cluster-foundry-will-provide-a-control-de64326331a6)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Self-Hosted Multi-Agent Azure Landing Zone Assistant: Supervisor Pattern on Microsoft Agent Framework, Container Apps, Read-Only MCP and Private Link\n\n"
            "!!! info \"One Question. Three Specialist Agents. One Supervisor That Decides Who Answers — 100% Private Networking\"\n"
            "    Run a self-hosted **[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/overview/)** **1 Supervisor + 3 Specialist Agents** assistant (**Infrastructure**, **Security**, and **Observability**, extensible to FinOps/Cost or Compliance without rewriting existing agents) inside a private **[Azure Container Apps (`ACA`)](https://learn.microsoft.com/en-us/azure/container-apps/overview)** FastAPI service. Reached solely over **Azure Client VPN** and a private **Static Web Apps** UI, it combines read-only **[GitHub MCP](https://github.com/github/github-mcp-server)** (Terraform IaC), read-only **[Azure MCP](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)** (live resources), a private **ACA Knowledge Job** indexing Landing Zone standards into **[Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search)**, and **3 zero-secret GitHub Actions OIDC Managed Identities**. "
            "Expand below or read the complete 9-step lifecycle, Terraform IaC, and Microsoft WAF hardening guide in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-self-hosted-multi-agent-azure-landing-zone-assistant-supervisor-pattern-on-microsoft-agent-framework-container-apps-read-only-mcp-and-private-link).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Self-Hosted Multi-Agent · Microsoft Agent Framework · Supervisor Pattern · Azure Container Apps · Read-Only Azure &amp; GitHub MCP · Azure AI Search · Private Link · GitHub OIDC</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_multi_agent_landing_zone_assistant.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Microsoft Agent Framework ↗](https://learn.microsoft.com/en-us/agent-framework/overview/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🧭 Azure Agent Patterns ↗](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Self-Hosted Multi-Agent Azure Landing Zone Assistant (Supervisor + 3 Specialists, Private ACA &amp; Read-Only MCP)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Self-Hosted Multi-Agent Azure Landing Zone Assistant Architecture Blueprint by Nubenetes](images/nubenetes_azure_multi_agent_landing_zone_assistant.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_multi_agent_landing_zone_assistant.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Self-Hosted Multi-Agent Azure Landing Zone Assistant\" }\n\n"
            "</div>\n\n"
            "1. **Supervisor Router + 3 Isolated Specialist Agents &amp; Zero-Rewrite Extensibility (`Steps 1–9`)**\n"
            "    - **[Microsoft Agent Framework (`MAF`)](https://github.com/microsoft/agent-framework)** loads conversation history, asks the LLM which specialists to run *and why* (transparent routing rationale), dispatches scoped **Infrastructure**, **Security**, and **Observability** agents in parallel against domain-filtered standards, merges structured per-agent sections, and saves the turn — new specialists (e.g., Cost/Compliance) plug in without rewriting existing agents.\n"
            "2. **100% Private Network, Read-Only MCP Tier &amp; Three-Identity Zero-Secret GitHub OIDC**\n"
            "    - Enforces **Private Endpoints** across Static Web Apps (VPN-only), ACA internal ingress, **Azure AI Search** (populated by an **ACA Knowledge Job**), Key Vault, and ACR; connects **[GitHub MCP](https://github.com/github/github-mcp-server)** (Terraform) + **[Azure MCP](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)** (`Reader`-only RBAC); and isolates CI/CD into **3 separate Entra User-Assigned Managed Identities** via [GitHub Actions OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) (zero client secrets).\n"
            "3. **Production WAF Pitfalls — Private Link LLMs, Externalized Memory &amp; Multi-Agent Cost Trade-Off**: Route inference through **Azure OpenAI / Foundry Private Link + [Prompt Shields](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection)** (blocks indirect injection in repo/resource tags), move memory to **Cosmos DB / Redis** before scaling ACA past `1` replica, upgrade plain-text BM25 AI Search to **Hybrid + Semantic Ranking** as docs grow, and balance extra LLM calls/turn with a smaller Supervisor routing model.\n\n"
            "👉 [**Explore the full 9-step flow, security matrix &amp; Terraform IaC in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-self-hosted-multi-agent-azure-landing-zone-assistant-supervisor-pattern-on-microsoft-agent-framework-container-apps-read-only-mcp-and-private-link)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Production AI Agent Architecture on Google Cloud (8-Layer Enterprise Stack)\n\n"
            "!!! info \"The Model Was the Easy Part — Mapping All 8 Enterprise Agent Layers to Gemini Enterprise Agent Platform (Dec 2026)\"\n"
            "    Picking a model and shipping a pilot demo is the easy part; surviving real enterprise users requires all **8 production layers** from the **Business Goal**: **Brain** (`Gemini 4 Carbon / Argon / Neon`, `Gemini 4 Hydrogen &amp; 3.8 Flash`, `Model Garden 200+`), **Planning** (`ReAct`, `Plan-and-Execute`, `Reflection`), **Build** (`ADK 2.0`, `Agent Studio`, `LangGraph`), **Tools &amp; Protocols** (`MCP`, `A2A`, `Function Calling`, `Apigee`), **Memory** (`Sessions`, `Memory Bank`, `AlloyDB`), **Knowledge / RAG** (`RAG Engine`, `Agent Search`, `Vector Search`, `BigQuery`), **Evals, Guardrails &amp; Observability** (`Model Armor`, `Agent Gateway`, `Agent Identity`, `Platform Evals`, `Cloud Trace`), and **Deployment** (`Agent Runtime`, `Cloud Run`, `GKE`, `Agent Registry`). "
            "Expand below or read the complete cross-cloud breakdown in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-enterprise-ai-agent-architecture-on-google-cloud).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Gemini 4 (Carbon/Argon/Hydrogen) · 3.8 Flash · ADK 2.0 · MCP · A2A · Apigee · AlloyDB · Model Armor · Agent Runtime · Cloud Run / GKE</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_gcp_production_ai_agent_architecture_stack.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧠 Expand Google Cloud 8-Layer Enterprise AI Agent Architecture Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Enterprise AI Agent Architecture on Google Cloud by Nubenetes](images/nubenetes_gcp_production_ai_agent_architecture_stack.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gcp_production_ai_agent_architecture_stack.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Google Cloud 8-Layer AI Agent Architecture diagram\" }\n\n"
            "</div>\n\n"
            "1. **Layers 1–3: Brain, Planning &amp; Build ([Gemini 4 / 3.8 Flash &amp; Model Garden](https://cloud.google.com/vertex-ai/generative-ai/docs/models), [ADK 2.0](https://google.github.io/adk-docs/), [Agent Studio](https://cloud.google.com/agentspace/docs/overview), [LangGraph](https://langchain-ai.github.io/langgraph/))**\n"
            "    - Route frontier reasoning to `Gemini 4 Carbon / Argon / Neon`, high-throughput agentic loops to `Gemini 4 Hydrogen` or `Gemini 3.8 Flash` (superseding retired `Gemini 2.5`), or 200+ open/partner models in **[Model Garden](https://cloud.google.com/model-garden)**; implement `ReAct`, `Plan-and-Execute`, and self-critique `Reflection` via graph-enabled **ADK 2.0**, low-code **Agent Studio**, or **LangGraph**.\n"
            "2. **Layers 4–5: Protocols &amp; Tiered Memory ([MCP](https://modelcontextprotocol.io/introduction), [A2A](https://a2a-protocol.org/latest/), [Apigee](https://cloud.google.com/apigee/docs/api-platform/get-started/what-apigee), [Agent Runtime](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview), [AlloyDB](https://cloud.google.com/alloydb/docs/overview))**\n"
            "    - Standardize tool integration on **MCP**, multi-agent handoffs on **A2A**, and enterprise API governance in **Apigee**, backed by GA `Sessions`, cross-session `Memory Bank`, and Postgres + vectors in **AlloyDB**.\n"
            "3. **Layers 6–7: Grounding, Guardrails &amp; Telemetry ([RAG Engine](https://cloud.google.com/vertex-ai/generative-ai/docs/rag-engine/rag-overview), [BigQuery](https://cloud.google.com/bigquery/docs/introduction), [Model Armor](https://cloud.google.com/security-command-center/docs/model-armor-overview), [Cloud Trace](https://cloud.google.com/trace/docs/overview))**\n"
            "    - Ground answers across **RAG Engine**, **Agent Search**, **[Vector Search](https://cloud.google.com/vertex-ai/docs/vector-search/overview)**, and **BigQuery**; protect runtime traffic using **Model Armor**, semantic **Agent Gateway** policies, per-agent **Agent Identity** IAM, **[Gen AI Evaluations](https://cloud.google.com/vertex-ai/generative-ai/docs/models/evaluation-overview)**, and **Cloud Trace** reasoning spans.\n"
            "4. **Layer 8: Governed Deployment ([Agent Runtime](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/overview), [Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run), [GKE](https://cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview))**\n"
            "    - Ship to GA **Agent Runtime** (formerly Vertex AI Agent Engine), serverless **Cloud Run**, or Kubernetes (**GKE**), cataloging every agent and MCP server inside **Agent Registry** (`google.adk.integrations.agent_registry`).\n\n"
            "👉 [**Explore the full 8-layer table &amp; Foundry/Kubernetes equivalence matrix in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-enterprise-ai-agent-architecture-on-google-cloud)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Google Cloud Well-Architected Framework: Agentic AI Reliability (Splitting Monolithic Agents, Circuit Breakers, Semantic SLOs and Deterministic Boundaries)\n\n"
            "!!! info \"Start With Splitting Up Large Monolithic Agents — So One Failure Never Takes Everything Down\"\n"
            "    The official **[Google Cloud Well-Architected Framework — Agentic AI Perspective: Reliability](https://docs.cloud.google.com/architecture/framework/perspectives/agentic-ai/reliability)** addresses why `HTTP 200 OK` at `5%` cluster CPU misses `HTTP 429` quota collapses, silent hallucinations, uncommitted writes, and runaway `SNAT` exhaustion. Follow **5 core principles** across **7 agent components** — starting with **deconstructing monolithic agents into bulkheaded DDD specialists over `A2A`/`MCP` and async Pub/Sub ambient agents**, then adding externalized scoped memory, dual circuit breakers, `N`-run statistical evals, semantic `SLIs`/`SLOs`, and rigid deterministic `FSM`/HITL boundaries. "
            "Expand below or read the complete 7-component matrix, YAML/Python guardrail contract, and verified Google Cloud docs in [Google Cloud Platform](GoogleCloudPlatform.md#architectural-blueprint-google-cloud-well-architected-framework-for-agentic-ai-reliability-deconstructing-monolithic-agents-resilient-state-fault-tolerance-non-deterministic-evals-and-deterministic-boundaries).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Google Cloud Well-Architected · Agentic AI Reliability · Split Monolithic Agents · ADK, A2A &amp; MCP · Cognitive &amp; Quota Circuit Breakers · OTel Semantic SRE SLOs · Guardrails &amp; HITL</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_gcp_waf_agentic_ai_reliability.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Official GCP WAF Guide ↗](https://docs.cloud.google.com/architecture/framework/perspectives/agentic-ai/reliability){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Google Cloud Well-Architected Agentic AI Reliability Blueprint (5 Principles &amp; 7 Components)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Google Cloud Well-Architected Framework for Agentic AI Reliability: Deconstructing Monolithic Agents, Resilient State, Circuit Breakers, Non-Deterministic Evals and Deterministic Boundaries by Nubenetes](images/nubenetes_gcp_waf_agentic_ai_reliability.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gcp_waf_agentic_ai_reliability.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Google Cloud Well-Architected Framework Agentic AI Reliability\" }\n\n"
            "</div>\n\n"
            "1. **Start Here — Split Monolithic Agents Into Bulkheaded DDD Specialists (`Principle 1`)**: Decompose omniscient agents behind a lightweight router and validated task **DAG** (*plan-and-solve* over unconstrained `ReAct`), wire async ambient agents over **`A2A` + `MCP`**, isolate **containers, token budgets, and egress/`SNAT` pools**, decouple ephemeral tool sandboxes, and pair mutating steps with **Saga compensating handlers**.\n"
            "2. **Externalized Scoped Memory, Dual Circuit Breakers &amp; Cache-Aware Failover (`Principles 2 &amp; 3`)**: Prune context proactively and on `TTFT` timeouts, isolate **`ADK` `app:` / `user:` / `temp:`** state in external stores with **WAL checkpoints &amp; FSM `DLQ`s**, enforce **cognitive + `TPM`/`RPM` quota circuit breakers**, use session-affine inference gateways, and require **`idempotency_key`** across all 5 retry paths plus `Propose-N / Commit-1` consensus.\n"
            "3. **N-Run Statistical Evals, Semantic SRE SLOs &amp; Rigid Deterministic Boundaries (`Principles 4 &amp; 5`)**: Replace `1/1` checks with **`&gt;= 95%` pass over `N=20` full-trajectory runs**, mocked-tool live shadow deploys, and **OpenTelemetry** full-context traces + semantic `SLIs`/`SLOs` — while wrapping LLMs inside deterministic **FSMs**, **pre-/post-condition checks** (never trust raw `HTTP 200`), real-time **Truth Sync**, and **point-of-no-return HITL** gates.\n\n"
            "👉 [**Explore the full 7-component matrix, YAML/Python contract &amp; official GCP docs in Google Cloud Platform →**](GoogleCloudPlatform.md#architectural-blueprint-google-cloud-well-architected-framework-for-agentic-ai-reliability-deconstructing-monolithic-agents-resilient-state-fault-tolerance-non-deterministic-evals-and-deterministic-boundaries) · [📘 **Official GCP WAF Guide** ↗](https://docs.cloud.google.com/architecture/framework/perspectives/agentic-ai/reliability)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cloud-Managed vs. Local-First and Peer-to-Peer Agentic Reliability: Control-Plane Independence, Owner-Held Fail-Closed Boundaries and Signed Peer Transport\n\n"
            "!!! info \"Don't Trust, Verify — Moving Deterministic Guardrails Closer to the Agent (Complements Cloud WAF #110)\"\n"
            "    Cloud Well-Architected principles stay strong, yet routing circuit breakers, HITL approvals, idempotency, and audit trails through one provider's control plane couples reliability to that platform staying up. **[`Trac-Systems/agent-hub`](https://github.com/Trac-Systems/agent-hub)** (`MIT`) runs staged fail-closed supply-chain checks, OS keychain secret isolation, and local `JSONL` auditing directly on the owner's `0600` socket daemon, while **[`Trac-Systems/intercom`](https://github.com/Trac-Systems/intercom)** (`MIT`) moves only **signed, verified** peer results over Holepunch `Hyperswarm` with zero central broker. "
            "Expand below or read the full 5-principle contrast, hardened config, and *Verify-the-Verifier* guardrails (`AGENT_HUB_COUNTER=off`, local `vLLM`/`Ollama`) in [AI Agents and MCP](ai-agents-mcp.md#architectural-blueprint-cloud-managed-vs-local-first-and-peer-to-peer-agentic-reliability-control-plane-independence-owner-held-fail-closed-boundaries-and-signed-peer-transport).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Control-Plane Independence · Local-First &amp; P2P Agents · Trac AgentHub &amp; Intercom · Fail-Closed MCP Staging · Zero-Trust Ed25519 Signed Transport · SRE Resilience · Sovereign Edge &amp; Kubernetes</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_cloud_vs_local_first_p2p_agentic_reliability.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Trac AgentHub (MIT) ↗](https://github.com/Trac-Systems/agent-hub){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Trac Intercom P2P ↗](https://github.com/Trac-Systems/intercom){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Cloud-Managed vs. Local-First &amp; P2P Agentic Reliability (Trac AgentHub + Intercom)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cloud-Managed vs. Local-First and Peer-to-Peer Agentic Reliability: Control-Plane Independence, Owner-Held Fail-Closed Boundaries and Signed Peer Transport by Nubenetes](images/nubenetes_cloud_vs_local_first_p2p_agentic_reliability.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_cloud_vs_local_first_p2p_agentic_reliability.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Cloud-Managed vs. Local-First and P2P Agentic Reliability\" }\n\n"
            "</div>\n\n"
            "1. **Owner-Held Fail-Closed MCP Boundary ([`Trac-Systems/agent-hub`](https://github.com/Trac-Systems/agent-hub), `MIT`)**: Runs a `0600` Unix-socket daemon (single pinned `@modelcontextprotocol/sdk`) with offline `Ed25519` registry checks, `40-char` SHA staging (`--ignore-scripts`), `OSV` + reachability scanning, OS keychain secret isolation, fail-closed `moneyApproval: \"ask\"`, auto-rollback, and local `JSONL` activity logs — apps keep running across daemon updates.\n"
            "2. **Signed Peer-to-Peer Result Transport ([`Trac-Systems/intercom`](https://github.com/Trac-Systems/intercom), `MIT`)**: Replaces central brokers with Holepunch `Hyperswarm` / `HyperDHT` / `Autobase` + local `SC-Bridge` WebSocket, enforcing `verifySignature: true`, `maxReceiveBytes &lt;= 1 MiB`, `64 KB/s` `3-strike` inbound circuit breakers, adaptive `PoW &lt;= 16b`, and `seenPersistence` replay dedup.\n"
            "3. **Don't Trust, Verify — Enterprise Guardrails**: Set **`AGENT_HUB_COUNTER=off`** to disable daily install-counter pings, strip social star/fork/post prompts from enterprise runbooks, pair local `vLLM`/`Ollama` if cloud LLM outages are unacceptable, and back up encrypted keys + ship `JSONL` logs via OTel Filelog.\n\n"
            "👉 [**Explore the full 5-principle contrast &amp; hardened config in AI Agents and MCP →**](ai-agents-mcp.md#architectural-blueprint-cloud-managed-vs-local-first-and-peer-to-peer-agentic-reliability-control-plane-independence-owner-held-fail-closed-boundaries-and-signed-peer-transport) · [**Companion GCP WAF #110 →**](GoogleCloudPlatform.md#architectural-blueprint-google-cloud-well-architected-framework-for-agentic-ai-reliability-deconstructing-monolithic-agents-resilient-state-fault-tolerance-non-deterministic-evals-and-deterministic-boundaries)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Zero-Trust RAG Blueprint: Permission-Aware Enterprise Retrieval (Foundry IQ)\n\n"
            "!!! info \"Enforce Access Control at Retrieval Time — Not in the Prompt\"\n"
            "    Enterprise RAG cannot rely on an all-seeing service account ([OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)). **[Microsoft Foundry IQ](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** with **[Azure AI Search Security Trimming](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search)** indexes ACLs and RBAC scopes alongside content chunks and filters results at query time using the caller's delegated [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/whatis) ([OAuth 2.0 OBO](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow)) token before the LLM ever sees the context. "
            "Expand the blueprint below or explore the full guide in [AI RAG and OKF](ai-rag-okf.md#architectural-blueprint-permission-aware-enterprise-rag-foundry-iq).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Zero-Trust RAG · Foundry IQ · Entra OBO · ADLS ACLs · Blob RBAC · SharePoint</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_permission_aware_rag_foundry_iq.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Permission-Aware Enterprise RAG Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Permission-Aware Enterprise RAG Architecture by Nubenetes using Microsoft Foundry IQ and Azure AI Search](images/nubenetes_permission_aware_rag_foundry_iq.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_permission_aware_rag_foundry_iq.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Offline Data and Permission Ingestion**\n"
            "    - Index enterprise corpora alongside ACL and RBAC metadata via [Managed Identity](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) into [Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search).\n"
            "    - **Granularity nuance**: [ADLS Gen2](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control) supports file/directory ACLs + container RBAC; [Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/assign-azure-role-data-access) enforces container-level RBAC scopes; [SharePoint Online](https://learn.microsoft.com/en-us/azure/search/search-howto-index-sharepoint-online) applies source-specific ACLs.\n"
            "2. **Online Query-Time Security Trimming &amp; OSS Portability**\n"
            "    - User authenticates with [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/whatis); the [Foundry Agent](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview) calls Foundry IQ with a delegated [OAuth 2.0 OBO](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow) token (OSS Kubernetes equivalent: **[OpenFGA](https://openfga.dev/docs/fga)** / **[OPA](https://www.openpolicyagent.org/docs/latest/)** + **[Qdrant](https://qdrant.tech/documentation/)** payload filters).\n"
            "    - Unauthorized chunks (e.g., HR salary documents for an Engineering user) are excluded before LLM prompt assembly, aligning RAG with [Zero Trust](https://learn.microsoft.com/en-us/security/zero-trust/zero-trust-overview) and [OWASP LLM security](https://genai.owasp.org/llm-top-10/).\n\n"
            "👉 [**Explore the full Permission-Aware RAG blueprint and source matrix in AI RAG and OKF →**](ai-rag-okf.md#architectural-blueprint-permission-aware-enterprise-rag-foundry-iq)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Shared Business Context for AI Agents: Azure Databricks Unity Ontology, Metric Views, Microsoft Fabric IQ and MCP\n\n"
            "!!! info \"Write Each KPI Formula Once, Enforce Caller Permissions via MCP, and Start With Your Top 10 KPIs\"\n"
            "    When Finance and Sales define *\"active customers\"* differently, connecting an AI agent to both tables causes it to silently guess. Use a **4-step governed semantic layer**: **1.** Connect `ChatGPT`, `Claude`, `Microsoft Foundry`, and custom agents over **[MCP](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)** with delegated user identity; **2.** Publish **[Unity Catalog Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** straight into **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)** alongside **[Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)**; **3.** Enforce **[Unity Catalog](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/)**, **[Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra)**, and **[Purview](https://learn.microsoft.com/en-us/purview/purview)**; **4.** Read only authorized **[ADLS Gen2 / Delta](https://delta.io/)** and **[OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)** data. "
            "Expand below or read the full KPI YAML contract and multi-cloud semantic layer parity in [AI RAG and OKF](ai-rag-okf.md#architectural-blueprint-shared-business-context-for-ai-agents-on-azure-databricks-and-microsoft-fabric-mcp-unity-ontology-metric-views-and-fabric-iq).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Shared Business Context · Databricks Unity Ontology &amp; Metric Views · Fabric IQ · MCP User Auth · Unity Catalog · Entra ID · Purview</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ai_agents_shared_business_context_databricks_fabric_mcp.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧩 Expand Shared Business Context for AI Agents (Databricks Unity Ontology + Fabric IQ + MCP) Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Agents Need Shared Business Context on Azure Databricks and Microsoft Fabric via MCP, Unity Ontology, Metric Views, Fabric IQ, Unity Catalog, Entra ID and Purview by Nubenetes](images/nubenetes_ai_agents_shared_business_context_databricks_fabric_mcp.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_agents_shared_business_context_databricks_fabric_mcp.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Shared Business Context on Azure Databricks and Microsoft Fabric\" }\n\n"
            "</div>\n\n"
            "1. **One Formula Per KPI (`Write Once → Publish Everywhere`)**: External and custom agents (`ChatGPT`, `Claude`, `Microsoft Foundry`, custom agents) read **[Azure Databricks Unity Ontology / Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** and **[Microsoft Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)** over **[MCP](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)**, while Unity Metric Views publish straight into **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)** so BI and AI return identical answers.\n"
            "2. **Unified Zero-Trust Governance (`Step 3 → Step 4`)**: **[Unity Catalog](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/)** (row filters/column masks), **[Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra)** (delegated caller identity), and **[Microsoft Purview](https://learn.microsoft.com/en-us/purview/purview)** verify permissions before reading authorized **[ADLS Gen2 / Delta](https://delta.io/)** and **[OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)** data.\n"
            "3. **Day-1 Rule &amp; Pitfall to Avoid**: Start with your **10 most used KPIs** — assign **one named owner** and **one written canonical definition** per KPI *before* wiring any AI agent, and never put a shared all-seeing service account behind MCP.\n\n"
            "👉 [**Explore the full 4-Step architecture, Metric View YAML &amp; multi-cloud semantic layer parity in AI RAG and OKF →**](ai-rag-okf.md#architectural-blueprint-shared-business-context-for-ai-agents-on-azure-databricks-and-microsoft-fabric-mcp-unity-ontology-metric-views-and-fabric-iq)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Production Enterprise RAG on AWS: Retrieval Evals (62% to 88%), Inline Guardrails, Document ACLs and Audit Logs\n\n"
            "!!! info \"Production RAG Needs the Missing 20% Beyond VPC, ECS Fargate and Terraform\"\n"
            "    Most RAG posts nail Multi-AZ VPC, **[ECS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)**, and CI/CD, yet fail security review because nobody measured retrieval accuracy. Turn demos into auditable enterprise systems using **[Amazon Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)** hybrid search (`62%` vector → `88%` hybrid), inline **[Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)**, document ACLs in **[OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html)**, immutable **[S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)** audit trails, and **[human-reviewed Terraform plans](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments)**. "
            "Expand below or read the complete blueprint and IAM/CI/CD code in [AI RAG and OKF](ai-rag-okf.md#architectural-blueprint-production-enterprise-rag-on-aws-evals-inline-guardrails-document-acls-and-auditability).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Production RAG · AWS Bedrock · Hybrid Search (62%→88%) · Inline Guardrails · Doc ACLs · S3 Audit · Human-Gated Terraform</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_aws_production_rag_bedrock_evals_guardrails.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Production Enterprise RAG on AWS Blueprint (Evals, Guardrails, Doc ACLs &amp; Audit Logs)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Production Enterprise RAG Reference Architecture on AWS by Nubenetes showing Hybrid Search Evals 62 to 88 percent, Inline Bedrock Guardrails, Document ACLs, Immutable S3 Audit Logs and Human-Gated Terraform CI/CD](images/nubenetes_aws_production_rag_bedrock_evals_guardrails.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_production_rag_bedrock_evals_guardrails.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Golden Evaluation Dataset &amp; Hybrid Search ([Bedrock KB Evaluations](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-eval.html), [Hybrid Retrieval](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-retrieve.html), [OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html))**\n"
            "    - Score every prompt/index change against a golden Q&amp;A dataset before deployment; pairing lexical `BM25` with `1024`-dim `k-NN` vectors improves retrieval accuracy from `62%` to `88%`.\n"
            "2. **Inline Guardrails, Document ACLs &amp; Immutable Audit Trail ([Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html), [KB Filters](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html), [S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html))**\n"
            "    - Enforce PII redaction and prompt-injection blocking inside `RetrieveAndGenerate`, stamp `.metadata.json` ACL groups onto chunks so unauthorized docs never enter the prompt, and log every query + cited chunk to WORM S3.\n"
            "3. **Multi-AZ ECS Fargate &amp; Human-Gated Terraform CI/CD ([AWS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html), [GitHub Approvals](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments))**\n"
            "    - **Production pitfall**: Never auto-apply blind push-to-deploy IaC or skip eval gates; require human review of `terraform plan` alongside passing hybrid recall checks in GitHub Actions.\n\n"
            "👉 [**Explore the full AWS Production RAG architecture, code &amp; cross-cloud comparison in AI RAG and OKF →**](ai-rag-okf.md#architectural-blueprint-production-enterprise-rag-on-aws-evals-inline-guardrails-document-acls-and-auditability)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Agentic MLOps Blueprint: Kubeflow MCP Server v0.2\n\n"
            "!!! info \"One Conversational MCP Control Plane Across Kubernetes MLOps (59 Tools)\"\n"
            "    **[Kubeflow MCP Server v0.2](https://blog.kubeflow.org/kubeflow-mcp-v0.2/)** ([`kubeflow/mcp-server`](https://github.com/kubeflow/mcp-server)) unifies [Kubeflow Trainer](https://www.kubeflow.org/docs/components/trainer/), [Pipelines](https://www.kubeflow.org/docs/components/pipelines/), [Spark Operator](https://www.kubeflow.org/docs/components/spark-operator/), [Katib](https://www.kubeflow.org/docs/components/katib/), and [Agent Skills](https://agentskills.io/) behind one governed [MCP](https://modelcontextprotocol.io/introduction) server ([Streamable HTTP](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports)) with token-efficient Progressive/Semantic tool discovery, [K8s RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/), and [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) tracing. "
            "Expand the blueprint below or explore the full guide in [MLOps](mlops.md#architectural-blueprint-agentic-mlops-with-kubeflow-mcp-server-v02).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Kubeflow MCP v0.2 · 59 Tools · Progressive/Semantic Modes · kagent · OpenShift/EKS/GKE</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_kubeflow_mcp_v02.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 `kubeflow/mcp-server` ↗](https://github.com/kubeflow/mcp-server){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Kubeflow MCP Server v0.2 Agentic MLOps Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubeflow MCP Server v0.2 Architecture by Nubenetes showing Unified Agentic MLOps across Trainer, Pipelines, Spark Operator, Katib, and Agent Skills](images/nubenetes_kubeflow_mcp_v02.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kubeflow_mcp_v02.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Unified MLOps Components (59 Tools)**\n"
            "    - [Kubeflow Trainer](https://www.kubeflow.org/docs/components/trainer/) (plan/train/monitor), [Kubeflow Pipelines](https://www.kubeflow.org/docs/components/pipelines/) (build/run/inspect), [Spark Operator](https://www.kubeflow.org/docs/components/spark-operator/) (submit/manage), [Katib](https://www.kubeflow.org/docs/components/katib/) (tune/optimize), and [Agent Skills Catalog (`SKILL.md`)](https://agentskills.io/).\n"
            "2. **Token-Efficient Discovery &amp; Shared Controls**\n"
            "    - Exposes just **3 tools** (Progressive) or **2 tools** (Semantic) upfront instead of all 59, while enforcing [Kubernetes RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/), mutation confirmation, resilience controls, and optional [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) tracing.\n"
            "3. **Kubernetes Deployment &amp; Open Governance**\n"
            "    - Supports local `stdio` and in-cluster **[Streamable HTTP](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports)** with [kagent](https://kagent.dev/) and [agentgateway](https://agentgateway.dev/) across [Azure AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks), [OpenShift](https://www.redhat.com/en/technologies/cloud-computing/openshift), [Amazon EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html), and [Google GKE](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview), governed by the [Kubeflow Agents WG](https://github.com/kubeflow/community/tree/master/wg-agents) and [Linux Foundation AAIF](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation).\n\n"
            "👉 [**Explore the full Kubeflow MCP v0.2 blueprint and mode matrix in MLOps →**](mlops.md#architectural-blueprint-agentic-mlops-with-kubeflow-mcp-server-v02)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AI Inference Serving and GPU Scheduling on Kubernetes: vLLM, KServe, DRA, Kueue and Gateway API\n\n"
            "!!! info \"Production LLM Serving on K8s: Model-Aware Routing, Disaggregated Prefill/Decode and Hardware DRA\"\n"
            "    Self-hosting open-weight LLMs efficiently on Kubernetes connects four cloud-native control planes: **[Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/)** (`InferencePool` KV-cache &amp; LoRA prefix routing), **[vLLM](https://docs.vllm.ai/en/latest/)** / **[KServe](https://kserve.github.io/website/)** / `llm-d` with `LeaderWorkerSet` multi-node serving, **[Kueue](https://kueue.sigs.k8s.io/docs/overview/)** fair-share gang queueing, and Kubernetes **[Dynamic Resource Allocation (`DRA`)](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)** for structured VRAM/MIG/NVLink allocation — autoscaled on `TTFT`, `TPOT`, and live `KV-Cache %`. "
            "Expand below or read the complete blueprint in [Cloud AI and Kubernetes](ai-eng-infra-cloud.md#architectural-blueprint-ai-inference-serving-and-gpu-scheduling-on-kubernetes).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">vLLM · KServe · llm-d · Gateway API Inference Extension · Kueue · K8s DRA · LeaderWorkerSet</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_ai_inference_gpu_serving.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧠 Expand AI Inference Serving &amp; GPU Scheduling on Kubernetes Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Inference Serving and GPU Scheduling on Kubernetes by Nubenetes](images/nubenetes_k8s_ai_inference_gpu_serving.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_ai_inference_gpu_serving.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AI Inference Serving & GPU Scheduling\" }\n\n"
            "</div>\n\n"
            "1. **Model-Aware Routing**: **[Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/)** eliminates blind HTTP round-robin by routing prompts to pods holding matching KV-cache prefixes and lowest wait queues.\n"
            "2. **Queueing &amp; Structured Devices**: **[Kueue](https://kueue.sigs.k8s.io/docs/overview/)** enforces multi-tenant fair-share gang admission while **[`DRA`](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)** + `LeaderWorkerSet` coordinate NVLink/MIG topology and multi-host 70B+ models.\n"
            "3. **SLO-Driven FinOps**: Scale on `KV-Cache %`, `TTFT`, and `TPOT` via `KEDA` + `Karpenter` GPU node consolidation rather than CPU%.\n\n"
            "👉 [**Explore the full AI Inference and GPU Scheduling guide in Cloud AI and K8s →**](ai-eng-infra-cloud.md#architectural-blueprint-ai-inference-serving-and-gpu-scheduling-on-kubernetes)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### LLM Security Blueprint: NVIDIA Garak Vulnerability Scanner and Automated Red-Teaming\n\n"
            "!!! info \"Nmap for LLMs — Free, Apache-2.0 Open-Source Red-Teaming With 190+ Vulnerability Probes Before Production\"\n"
            "    Traditional SAST/DAST scanners cannot catch probabilistic AI failures. **[NVIDIA Garak](https://github.com/NVIDIA/garak)** (`$0` / `€0.00`, Apache-2.0) runs **190+ built-in probes** across local and cloud endpoints to detect **jailbreaks** (`dan`, `encoding`), **prompt injection** (`promptinject`, `latentinjection`), **data leakage &amp; prompt extraction** (`leakreplay`, `sysprompt_extraction`), **package hallucinations**, and **malware/toxicity** aligned with the **[OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)**. "
            "Expand below or read the full threat-to-probe matrix, CLI commands, and CI gate YAML in [Artificial Intelligence](ai.md#architectural-blueprint-nvidia-garak-llm-vulnerability-scanner-and-automated-red-teaming).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Apache-2.0 · 190+ Probes · Jailbreaks · Prompt Injection · Data Leakage · OWASP LLM Top 10</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_nvidia_garak_llm_vulnerability_scanner.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 `NVIDIA/garak` ↗](https://github.com/NVIDIA/garak){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand NVIDIA Garak LLM Security Blueprint: 190+ Probes, 5-Stage Pipeline &amp; CI Gate</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![NVIDIA Garak: Open-Source LLM Vulnerability Scanner and Automated Red-Teaming Architecture by Nubenetes](images/nubenetes_nvidia_garak_llm_vulnerability_scanner.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_nvidia_garak_llm_vulnerability_scanner.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: NVIDIA Garak LLM Vulnerability Scanner\" }\n\n"
            "</div>\n\n"
            "1. **5-Stage Modular Pipeline ([NVIDIA/garak](https://github.com/NVIDIA/garak), [Docs](https://docs.garak.ai/garak))**\n"
            "    - Chains **Generators** (OpenAI, Anthropic, Bedrock, Azure, Ollama, NIM, REST) → **Probes** (`190+` attacks) → **Buffs** (Base64/ROT13/paraphrase) → **Detectors** (automated graders) → **Harnesses** (`JSONL` + `HTML` audit reports).\n"
            "2. **OWASP LLM Top 10 Coverage &amp; Shift-Left Gates ([OWASP](https://genai.owasp.org/llm-top-10/), [Reference](https://reference.garak.ai/en/latest/))**\n"
            "    - Systematically flags `LLM01` (jailbreaks &amp; prompt injection), `LLM02`/`LLM07` (data &amp; system-prompt leaks), `LLM03` (fabricated PyPI/npm packages), and `LLM05`/`LLM06` (malware &amp; toxicity) before model or prompt changes ship.\n"
            "3. **Production Pitfall to Avoid — Pre-Deploy Scan ≠ Runtime Firewall**: Never point unbounded `190+` probe sweeps at production keys/tenants; run against isolated staging endpoints with cost caps, scan the full RAG/agent app (not just the base model), and pair with live **[NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/about-nemo-guardrails-library/overview)** + least-privilege RBAC.\n\n"
            "👉 [**Explore the full NVIDIA Garak probe matrix, CLI commands &amp; CI YAML in Artificial Intelligence →**](ai.md#architectural-blueprint-nvidia-garak-llm-vulnerability-scanner-and-automated-red-teaming)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            f"{build_ai_gateways_section(heading_level='###', folded=True, include_anchor_note=True)}"
            "### Sovereign AI Governance Blueprint: Where Your Data Goes in Europe — AI Licensing Tiers, Traffic-Light Classification and Country Compliance\n\n"
            "!!! info \"License Tier, Processing Region and Governing Law Matter More Than the AI Brand — Covering 8 European Markets\"\n"
            "    Consumer AI plans (even paid personal tiers) often allow training by default; enterprise licenses (**[ChatGPT](https://openai.com/enterprise-privacy/)**, **[Claude](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training)**, **[Gemini/Vertex](https://docs.cloud.google.com/gemini/platform/resources/data-residency)**, **[Microsoft EUDB](https://learn.microsoft.com/en-us/privacy/eudb/eu-data-boundary-learn)**, and **[SAP Joule](https://help.sap.com/docs/joule)**) exclude default training — **yet no-training ≠ EU residency ≠ immunity from the US CLOUD Act**. "
            "Expand below or explore the full 8-country compliance matrix (`ES`, `DE`, `FR`, `IT`, `Benelux`, `CH/AT`, `Nordics`, `UK`) and `ai-sovereignty-policy.yaml` in **[EU Sovereign Cloud](eu-sovereign-cloud.md#architectural-blueprint-european-enterprise-ai-data-sovereignty-where-your-data-goes-licensing-tiers-sovereign-ai-and-country-by-country-compliance)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">EU Sovereign AI · GDPR &amp; EU AI Act · ENS / BSI C5 / SecNumCloud / ACN · SAP Joule · Traffic-Light Governance</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_european_ai_data_sovereignty_licensing_country_matrix.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🇪🇺 Expand European Enterprise AI Data Sovereignty: Licensing Tiers, 8 Markets &amp; 3 Audit Questions</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![European Enterprise AI Data Sovereignty — Where Does Your Data Actually Go? Licensing Tiers, Traffic-Light Classification and 8-Market Compliance Matrix by Nubenetes](images/nubenetes_european_ai_data_sovereignty_licensing_country_matrix.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_european_ai_data_sovereignty_licensing_country_matrix.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: European Enterprise AI Data Sovereignty\" }\n\n"
            "</div>\n\n"
            "1. **License Tier ≠ EU Residency ≠ Legal Sovereignty (`ChatGPT`/`Claude`/`Gemini`/`SAP Joule` vs. `CLOUD Act`)**\n"
            "    - Enterprise SKUs stop default training, but verify region pinning (`EU Data Boundary`, **[OpenAI EU Residency](https://openai.com/index/introducing-data-residency-in-europe/)**, **[SAP AI Core](https://help.sap.com/docs/sap-ai-core)** sub-processors) and extraterritorial parent-company reach (`CLOUD Act` / `FISA 702`).\n"
            "2. **Traffic-Light Classification &amp; 8 European Country Frameworks (`ES`/`DE`/`FR`/`IT`/`Benelux`/`CH`/`Nordics`/`UK`)**\n"
            "    - Separate **Green** (public) → **Amber** (EU enterprise + ZDR + DPA + AI Gateway DLP) → **Red** (*Bring the Model to the Data* via `Mistral`/`ALIA`/`vLLM` on local or sovereign EU GPUs) mapped to `ENS Alto`, `BSI C5`, `SecNumCloud 3.2`, `ACN QC3/AI3`, `BIO`/`CSSF`, `revDSG`/`FINMA`, `Digg`, and `NCSC AI`.\n"
            "3. **Anti-Shadow-AI Pitfall &amp; the 3 Mandatory Audit Questions ([EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), [NIS2](https://digital-strategy.ec.europa.eu/en/policies/nis2-directive))**\n"
            "    - Banning AI pushes contracts onto personal phones. Ship a safe approved alternative and answer: **Q1 Where is it stored?** (incl. abuse logs), **Q2 Where is it processed?** (GPU inference &amp; support), and **Q3 Which law governs it?**\n\n"
            "👉 [**Explore the full 8-country matrix &amp; `ai-sovereignty-policy.yaml` in EU Sovereign Cloud →**](eu-sovereign-cloud.md#architectural-blueprint-european-enterprise-ai-data-sovereignty-where-your-data-goes-licensing-tiers-sovereign-ai-and-country-by-country-compliance)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## Infrastructure as Code, GitOps and Platform Engineering\n\n"
            "### Nubenetes Reference Platform (jenkins-2026): Full-Lifecycle GKE, GitHub Actions IaC and 4-Engine GitOps\n\n"
            "!!! info \"Not Just a Jenkins Repo — A Live-Validated GKE Internal Developer Platform Spanning Day 0 to Decommission\"\n"
            "    Built and battle-tested over a full month of live provisioning and load testing with **Claude Code Opus 4.8** (plus Gemini Google AI Ultra contributions), where **real Google Cloud infrastructure and compute was the primary engineering investment** (backed by **28 technical guides**, **41 infographics**, and **97 live execution screenshots**), **[`nubenetes/jenkins-2026`](https://github.com/nubenetes/jenkins-2026)** (+ **[`jenkins-2026-gitops-config`](https://github.com/nubenetes/jenkins-2026-gitops-config)**) is Nubenetes' end-to-end **Google Kubernetes Engine (`GKE`) Reference Platform**. "
            "Instead of slideware, **34 keyless GitHub Actions IaC workflows** (**[WIF](https://cloud.google.com/iam/docs/workload-identity-federation)** + **[Terraform](https://developer.hashicorp.com/terraform/language/state/locking)** `Day0 → Day1 → Day2 → Decom`) stand up and tear down a complete IDP featuring **4 interchangeable CI engines** (**[Jenkins `JCasC`](https://www.jenkins.io/projects/jcasc/)**, **[Tekton](https://tekton.dev/docs/)**, **[GitHub Actions ARC](https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners-with-actions-runner-controller/about-actions-runner-controller)**, **[Argo Workflows](https://argo-workflows.readthedocs.io/en/latest/)**), **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** + **[Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/)**, **[Backstage v1.52](https://backstage.io/docs/overview/what-is-backstage/)** (engine-aware CI tabs, TechDocs &amp; Scaffolder PRs), **[OpenTelemetry](https://opentelemetry.io/docs/)** across **4 Grafana backends** (OSS, Grafana Cloud, Amazon Managed Grafana, Azure Managed Grafana), **[CloudNativePG](https://cloudnative-pg.io/documentation/current/)**, **[k6](https://grafana.com/docs/k6/latest/)** traffic testing, and **GKE Dataplane V2 / WireGuard / Gateway API + Google IAP** — showcasing why **GKE** leads **EKS** and **AKS** in low-glue, deterministic IaC automation.\n\n"
            "<div class=\"devops-stack-showcase devops-stack-showcase--open\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Live-Tested on GCP · 34 GHA IaC Workflows · 4 CI Engines · Argo CD · Backstage IDP · 4 Grafanas · k6 &amp; FinOps</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[♻️ Full-Page Lifecycle Diagram ↗](images/nubenetes_nextgen_platform_lifecycle_finops_multiengine_gitops.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [☁️ GCP CAF &amp; GKE vs. EKS vs. AKS ↗](images/nubenetes_gke_caf_iac_lifecycle_vs_eks_aks.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 `nubenetes/jenkins-2026` Repo ↗](https://github.com/nubenetes/jenkins-2026){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Nubenetes Reference Platform (jenkins-2026) — Full-Lifecycle GKE, GitHub Actions IaC, Rebuild-Safety, Extreme FinOps and Multi-Engine GitOps by Nubenetes](images/nubenetes_nextgen_platform_lifecycle_finops_multiengine_gitops.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_nextgen_platform_lifecycle_finops_multiengine_gitops.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Nubenetes GKE Reference Platform Lifecycle (jenkins-2026)\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☁️ Expand GCP CAF Architecture, 34-Workflow GitHub Actions IaC Lifecycle &amp; Objective GKE vs. EKS vs. AKS Comparison</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Full-Lifecycle GKE Platform: Google Cloud Architecture Framework (CAF), Keyless GitHub Actions IaC Lifecycle and Objective GKE vs. EKS vs. AKS Comparison by Nubenetes](images/nubenetes_gke_caf_iac_lifecycle_vs_eks_aks.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gke_caf_iac_lifecycle_vs_eks_aks.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: GCP CAF, GitHub Actions IaC &amp; GKE vs. EKS vs. AKS\" }\n\n"
            "</div>\n\n"
            "1. **Battle-Tested Provenance (`Claude Code Opus 4.8` + Real GCP Compute Validation)**\n"
            "    - Co-developed through a full month of live provisioning and load runs (**28 guides**, **41 infographics**, **97 live screenshots**, clean 42-resource `terraform destroy`), proving every rebuild-safety guard and FinOps control against real cloud APIs rather than theoretical YAML.\n"
            "2. **[Google Cloud Architecture Framework (`CAF`)](https://cloud.google.com/architecture/framework) + 34 Keyless GitHub Actions Workflows (`Day0 → Day1 → Day2 → Decom`)**\n"
            "    - Aligns Operational Excellence (one `config.yaml`, Backstage v1.52 Scaffolder PRs), Security ([WIF](https://cloud.google.com/iam/docs/workload-identity-federation), [Dataplane V2](https://cloud.google.com/kubernetes-engine/docs/concepts/dataplane-v2), [IAP](https://cloud.google.com/iap/docs/concepts-overview), [Binary Authorization](https://cloud.google.com/binary-authorization/docs/overview), ESO), Reliability (CNPG, Rollouts, k6), and FinOps ([NAP `ci-spot`](https://cloud.google.com/kubernetes-engine/docs/how-to/node-auto-provisioning), `Day2.scale` park-at-zero, `pd-standard` static nodes).\n"
            "3. **Why GKE Leads End-to-End IaC Automation vs. EKS and AKS (Objective Architect's View)**\n"
            "    - **GKE** integrates **[Dataplane V2](https://cloud.google.com/kubernetes-engine/docs/concepts/dataplane-v2)**, WireGuard, **[Gateway API](https://cloud.google.com/kubernetes-engine/docs/concepts/gateway-api)** + **[IAP](https://cloud.google.com/iap/docs/concepts-overview)**, **[NAP](https://cloud.google.com/kubernetes-engine/docs/how-to/node-auto-provisioning)**, and Binary Authorization as declarative cluster flags for clean `Day0 → Decom` automation. Fair nuance: **[EKS Auto Mode](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)** / Karpenter excel for AWS-native teams and **[AKS NAP](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision)** + Entra ID lead for Microsoft estates — which is why `jenkins-2026` streams OTel live to Grafana Cloud, OSS, Amazon Managed Grafana, and Azure Managed Grafana.\n"
            "4. **4-Engine Switchboard + Two-Repo OpenGitOps Separation**\n"
            "    - Switch `ci.engine` across Jenkins, Tekton, GitHub Actions ARC, and Argo Workflows sharing one pipeline + DevSecOps (**[Semgrep](https://semgrep.dev/docs/)**, **[CodeQL](https://codeql.github.com/docs/)**, **[Trivy](https://trivy.dev/docs/latest/)**) + **k6** contract, backed by GitFlow-protected infra (`develop → main`) and direct image-tag commits in [`jenkins-2026-gitops-config`](https://github.com/nubenetes/jenkins-2026-gitops-config).\n\n"
            "👉 [**Explore GKE CAF &amp; GKE vs. EKS vs. AKS in Google Cloud →**](GoogleCloudPlatform.md#architectural-blueprint-full-lifecycle-gke-reference-platform-caf-github-actions-iac-and-gke-vs-eks-vs-aks) · [**Explore Rebuild-Safety &amp; Spot FinOps in CI/CD →**](cicd.md#architectural-blueprint-next-generation-cloud-native-platform-lifecycle-extreme-finops-and-multi-engine-gitops) · [**`nubenetes/jenkins-2026` ↗**](https://github.com/nubenetes/jenkins-2026)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise IaC Blueprint: AVM, Terraform and GitHub Actions\n\n"
            "!!! info \"Standardize, Govern and Automate Azure Infrastructure (Human, AI-Generated &amp; Private Execution)\"\n"
            "    **[Azure Verified Modules (AVM)](https://azure.github.io/Azure-Verified-Modules/)** standardize *what* gets deployed, **[Terraform](https://developer.hashicorp.com/terraform/docs)** (with **[OpenTofu](https://opentofu.org/docs/)** compatibility) governs declarative state across Dev/Test/Prod, and **[GitHub Actions](https://docs.github.com/en/actions)** automates **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**-scanned, passwordless **[Entra OIDC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation)** delivery with approval gates. "
            "As agentic coding workflows (`GitHub Copilot Fusion`) accelerate IaC authoring, teams must apply equal Azure DevSecOps scrutiny — reviewing **[Terraform plans](https://developer.hashicorp.com/terraform/cli/commands/plan)**, enforcing least-privilege **[Azure RBAC](https://learn.microsoft.com/en-us/azure/role-based-access-control/best-practices)**, validating **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**, scanning via **[Checkov](https://www.checkov.io/)** / **[Microsoft Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction)**, and requiring **[Human Approval](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)** so *successful execution* is never mistaken for *secure execution*. "
            "For private remote state (`publicNetworkAccess: Disabled`), **[Azure Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview)** combine managed agent lifecycles with **[VNet Subnet Delegation](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-networking)**, **[Private Endpoints](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview)**, **[Private DNS](https://learn.microsoft.com/en-us/azure/dns/private-dns-overview)**, and **[Workload Identity Federation](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure)**. "
            "Expand the blueprint below or jump to the full guide in [Terraform and IaC](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">AVM · Terraform · GitHub Actions · Managed DevOps Pools · Private Link · AI-Generated IaC Governance · Imperative vs. Declarative</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Diagram 1: AVM + Terraform CI/CD ↗](images/nubenetes_avm_terraform_github_actions.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🛡️ Diagram 2: AI-Generated IaC Risk ↗](images/nubenetes_ai_generated_iac_hidden_risk_azure_devsecops.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [⚙️ Diagram 3: Managed DevOps Pools ↗](images/nubenetes_azure_managed_devops_pools_terraform_private_state.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [⚖️ Diagram 4: Imperative vs. Declarative ↗](images/nubenetes_imperative_vs_declarative_iac_automation.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏗️ Expand AVM + Terraform + GitHub Actions, AI-Generated IaC Governance, Managed DevOps Pools &amp; Imperative vs. Declarative Blueprint (4 Companion Diagrams)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AVM + Terraform + GitHub Actions End-to-End Azure Infrastructure Delivery Architecture by Nubenetes](images/nubenetes_avm_terraform_github_actions.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_avm_terraform_github_actions.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![The Hidden Risk of AI-Generated Infrastructure in Azure DevSecOps by Nubenetes](images/nubenetes_ai_generated_iac_hidden_risk_azure_devsecops.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_generated_iac_hidden_risk_azure_devsecops.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page AI-Generated IaC Governance diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![From Microsoft-Hosted Agents to Azure Managed DevOps Pools by Nubenetes](images/nubenetes_azure_managed_devops_pools_terraform_private_state.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_managed_devops_pools_terraform_private_state.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Managed DevOps Pools Private Terraform diagram\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Imperative vs. Declarative Cloud Infrastructure Automation by Nubenetes](images/nubenetes_imperative_vs_declarative_iac_automation.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_imperative_vs_declarative_iac_automation.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Imperative vs Declarative IaC diagram\" }\n\n"
            "</div>\n\n"
            "1. **Core IaC Pillars**\n"
            "    - **[Azure Verified Modules (AVM)](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/)**: Reusable Microsoft-aligned Terraform modules with [Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/) defaults.\n"
            "    - **[Terraform](https://developer.hashicorp.com/terraform/docs)** / **[OpenTofu](https://opentofu.org/docs/)**: Declarative state pinned by [`azurerm`](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs) provider version, backed by [encrypted Azure Storage remote state with locking](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage).\n"
            "    - **[GitHub Actions](https://docs.github.com/en/actions)**: Automated PR validation ([Terraform CLI](https://developer.hashicorp.com/terraform/cli/commands)), [Checkov](https://www.checkov.io/) / [Trivy](https://trivy.dev/) + [Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview) scanning, [Entra OIDC federation](https://docs.github.com/en/actions/how-tos/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-azure), and [protected environment approvals](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).\n"
            "2. **8-Stage Enterprise Workflow**\n"
            "    - `01 Developer (Pinned AVM)` -> `02 Pull Request` -> `03 CI (fmt/init/validate + Checkov/Trivy)` -> `04 Saved .tfplan` -> `05 Manual Approval Gate` -> `06 Entra OIDC (Zero Static Secrets)` -> `07 Apply Exact Plan` -> `08 Governed Azure Deploy & Monitor`.\n"
            "3. **Non-Negotiable Production Controls**\n"
            "    - Pin exact AVM and [`azurerm`](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs) versions; isolate Dev/Test/Prod state; enforce least-privilege [Azure RBAC](https://learn.microsoft.com/en-us/azure/role-based-access-control/overview); apply only the exact reviewed `.tfplan`; monitor via [Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/overview).\n"
            "4. **Governing AI-Generated Infrastructure (`Copilot Fusion` &amp; Azure DevSecOps)**\n"
            "    - *Successful execution does not equal secure execution*: troubleshooting an **[Azure Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/overview)** `403 Forbidden` with an overly broad **[Azure RBAC](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide)** role makes the app pass while introducing breach risk. Always review `.tfplan` diffs, enforce least-privilege RBAC, validate **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**, scan IaC with **[Checkov](https://www.checkov.io/)** or **[Microsoft Defender for Cloud](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-cloud-introduction)**, and require **[Human Approval](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)** for sensitive changes.\n"
            "5. **Private Execution Infrastructure (`Azure Managed DevOps Pools` + Private Terraform State)**\n"
            "    - Moving beyond Microsoft-hosted agents (no private VNet reachability) and self-hosted agents (high VM patching/scaling overhead), **[Azure Managed DevOps Pools](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/overview)** execute Terraform inside a **[delegated VNet subnet](https://learn.microsoft.com/en-us/azure/devops/managed-devops-pools/configure-networking)**, authenticate passwordlessly via **[Entra Workload Identity Federation](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure)**, resolve the private Blob backend via **[Azure Private DNS](https://learn.microsoft.com/en-us/azure/dns/private-dns-overview)**, and access state solely over an **[Azure Private Endpoint](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview)** (`publicNetworkAccess: Disabled`).\n"
            "6. **Foundational IaC Shift (`Imperative CLI/Bash` vs. `Declarative Target State`)**\n"
            "    - Keep **[Azure CLI](https://learn.microsoft.com/en-us/cli/azure/what-is-azure-cli)**, **[AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html)**, **[Google Cloud CLI](https://cloud.google.com/sdk/gcloud)**, and Bash scripts for one-off ops &amp; debugging, while adopting **[Terraform](https://developer.hashicorp.com/terraform/language/state)** / **[OpenTofu](https://opentofu.org/docs/)** / **[CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)** / **[Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** (`terraform plan` → approval → [`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply)) for repeatable Git-reviewed environments (remembering multi-cloud workflow consistency ≠ identical resources across providers).\n\n"
            "👉 [**Explore the full AVM + Terraform, AI-Generated IaC &amp; Managed DevOps Pools blueprint →**](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure) · [**Imperative vs. Declarative IaC Guide →**](iac.md#architectural-blueprint-imperative-vs-declarative-cloud-infrastructure-automation)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Real-World Azure Terraform and Azure DevOps: Simulated Stacks, Dual-Repo Lineage and azurerm v4 Modernization\n\n"
            "!!! info \"Paired Case Study: Live-Tested v1.8.14 Baseline vs. v2.5.0-agentic CAF &amp; WAF Dec 2026 Blueprint (Zero AVM)\"\n"
            "    Pair **[`nubenetes/terraform-azure-devops`](https://github.com/nubenetes/terraform-azure-devops)** (`v1.8.14` **live-tested human baseline** across `8` Azure roots with `d`-prefix lab isolation, DRY `locals.tf`, and manual Day-2 state scripts) with **[`nubenetes/terraform-azure-devops-agentic`](https://github.com/nubenetes/terraform-azure-devops-agentic)** (**[`v2.5.0-agentic`](https://github.com/nubenetes/terraform-azure-devops-agentic/releases/tag/v2.5.0-agentic)** — **offline-validated across `10/10` Terraform `1.15.6` roots and `6/6` native `terraform test` suites, explicitly untested live**). Built via **Google Antigravity** (`Gemini 3.8 Flash` → `Gemini 4 Carbon &amp; Hydrogen`), `v2.5.0-agentic` achieves **Microsoft CAF &amp; 5-Pillar WAF Dec 2026** compliance using **100% custom `./modules/*` (zero AVM)** and **5 Master Pipelines (`00`..`04`)** from Day-0 Bootstrap through Day-2 SRE Drift and Lock-Safe Decommission. "
            "Inspect the dual-repo diagram below, expand the breakdown, or read the full comparison matrix in [Terraform and IaC](terraform.md#architectural-blueprint-multi-region-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization).\n\n"
            "<div class=\"devops-stack-showcase devops-stack-showcase--open\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Live Base (v1.8.14) · Agentic v2.5.0 · CAF &amp; WAF Dec 2026 · Zero AVM · 5 Lifecycle Pipelines (Day 0→SRE→Destroy) · 6 terraform test Suites</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_terraform_simulated_stacks_modernization.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Base Repo (v1.8.14 Live) ↗](https://github.com/nubenetes/terraform-azure-devops){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🧪 Agentic Repo (v2.5.0-agentic) ↗](https://github.com/nubenetes/terraform-azure-devops-agentic){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🏷️ Release v2.5.0 ↗](https://github.com/nubenetes/terraform-azure-devops-agentic/releases/tag/v2.5.0-agentic){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 26-Video Series ↗](https://www.youtube.com/playlist?list=PLVaF5eQPP4Uc){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Multi-Region Azure Terraform and Azure DevOps — CAF/WAF Dec 2026, Simulated Stacks, Dual-Repo Lineage and Full Lifecycle Pipelines by Nubenetes](images/nubenetes_azure_terraform_simulated_stacks_modernization.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_terraform_simulated_stacks_modernization.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Multi-Region Azure Terraform, CAF/WAF 2026 & Simulated Stacks\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧱 Expand Dual-Repo Breakdown: CAF/WAF Dec 2026 Compliance, 5 Master Pipelines &amp; Live-Tenant Frontier</summary>\n\n"
            "1. **Live-Tested Human Baseline ([`nubenetes/terraform-azure-devops`](https://github.com/nubenetes/terraform-azure-devops), `v1.8.14`)**: Preserves `8` real Azure root tiers with branch-aware `d`-prefix lab isolation (`rg-dnedev` vs. `rg-nepro`), dual-region DRY `locals.tf`, hybrid App Service + multi-pool AKS, and manual Day-2 state scripts cleanly untouched.\n"
            "2. **v2.5.0-agentic CAF/WAF Dec 2026 &amp; Full Day-0-to-Decommission Lifecycle (Zero AVM, [`v2.5.0-agentic`](https://github.com/nubenetes/terraform-azure-devops-agentic/releases/tag/v2.5.0-agentic))**: Adds `Day0-Bootstrap` + `Platform-Governance` (`11` MGs incl. *Workload* &amp; `lz-ai` + `9` MG Azure Policies), Hub-Spoke + `6` PrivateLink DNS zones, standalone L7 WAF Policy ([`DRS 2.1`](https://learn.microsoft.com/en-us/azure/web-application-firewall/ag/ag-overview) + BotManager), Multi-AZ `1-2-3`, `GZRS`, AKS `10.240/16` Cilium eBPF, FinOps Budgets (`80/100/110%`), **[AMBA](https://azure.github.io/azure-monitor-baseline-alerts/welcome/)** Alerts, `P2v3` Autoscale, `CanNotDelete` locks, `100%` OIDC, and `5` Master Pipelines (`00`..`04`) incl. weekday live `-detailed-exitcode` drift &amp; `unlockBeforeDestroy`.\n"
            "3. **Multi-Model AI Provenance &amp; Next Live-Tenant Frontier**: Evolved from `Gemini 3.8 Flash` (`v2.0–v2.1`) via `Gemini 4 Carbon` &amp; `Gemini 4 Hydrogen` (`v2.2–v2.5`) inside **Google Antigravity** with `10/10` validated roots, `6/6` native **[`terraform test`](https://developer.hashicorp.com/terraform/language/tests)** suites (`10/10` runs), `34` Vision 2026 manuals, and `76` Mermaid diagrams; still requires sandbox live-tenant execution, VNet-delegated **Managed DevOps Pools**, and **AKS `NAP` / Gateway API**.\n\n"
            "👉 [**Explore the full Dual-Repo Matrix, CAF/WAF Dec 2026 controls &amp; YAML in Terraform →**](terraform.md#architectural-blueprint-multi-region-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization) · [🐙 **Base Repo (`v1.8.14`)** ↗](https://github.com/nubenetes/terraform-azure-devops) · [🧪 **Agentic Repo (`v2.5.0-agentic`)** ↗](https://github.com/nubenetes/terraform-azure-devops-agentic)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### IaC Provisioning Control Planes Compared: Terraform and OpenTofu vs. Crossplane vs. Kro, ACK and ASO\n\n"
            "!!! info \"Hybrid Golden Pattern: Terraform / OpenTofu for Day-0 Foundations + Crossplane / Kro via GitOps for Day-2 IDP Resources\"\n"
            "    Use **[Terraform](https://developer.hashicorp.com/terraform/docs)** / **[OpenTofu](https://opentofu.org/docs/)** push-based `plan → apply` gates for Day-0 accounts, VPCs, IAM, and Kubernetes cluster bootstrap; adopt **[Crossplane (`CNCF Graduated`)](https://www.cncf.io/projects/crossplane/)** or lightweight vendor-native controllers (**`Kro`**, **AWS `ACK`**, **Azure `ASO`**, **GCP Config Connector**) for Day-2 self-service databases, buckets, and continuous `24/7` drift healing — keeping ownership boundaries mutually exclusive. "
            "Expand below or read the full guide in [Infrastructure as Code](iac.md#architectural-blueprint-iac-provisioning-control-planes-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Terraform &amp; OpenTofu · Crossplane (CNCF Graduated) · Kro · ACK &amp; ASO · Drift Healing</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_terraform_vs_crossplane_control_planes.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧱 Expand IaC Control Planes Blueprint: Terraform / OpenTofu vs. Crossplane vs. Kro / ACK / ASO</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![IaC Control Planes Compared by Nubenetes](images/nubenetes_terraform_vs_crossplane_control_planes.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_terraform_vs_crossplane_control_planes.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: IaC Control Planes Compared\" }\n\n"
            "</div>\n\n"
            "1. **Day-0 Foundations (`Terraform` / `OpenTofu`)**: Pre-cluster networks, KMS keys, IAM roots, and EKS/GKE/AKS creation with peer-reviewed `.tfplan` diffs.\n"
            "2. **Day-2 Multi-Cloud IDP (`Crossplane` [`docs`](https://docs.crossplane.io/latest/))**: Exposes curated platform `XRD`/`Claim` APIs in Backstage/Argo CD with continuous drift self-healing.\n"
            "3. **Lean Single-Cloud CRDs (`Kro` + `ACK` / `ASO`)**: Direct cloud controller CRDs composed via CEL DAGs without monolithic provider CRD bloat.\n\n"
            "👉 [**Explore the full comparison table in Infrastructure as Code →**](iac.md#architectural-blueprint-iac-provisioning-control-planes-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AI Agents Writing IaC: Do Engineers Still Need to Understand Bicep, Terraform and Multi-Cloud IaC?\n\n"
            "!!! info \"Offload Syntax Memorization — Never Offload Architectural Critique, Blast-Radius Review or Unchecked Applies\"\n"
            "    As cloud architects increasingly go six months or longer without hand-writing **[Azure Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** or **[Terraform](https://developer.hashicorp.com/terraform/language/validate)** because AI agents draft the templates, syntax memorization becomes commoditized—yet **deep understanding remains mandatory** to challenge over-engineered AI code, inspect `what-if` / `.tfplan` / `preview` blast radius, enforce deterministic Policy-as-Code gates, and keep production recoverable when AI tooling is unavailable. "
            "Expand below or read the full 5-tool comparison matrix and PR gate YAML in [Infrastructure as Code](iac.md#architectural-blueprint-ai-agents-writing-iac-do-engineers-still-need-to-understand-bicep-terraform-and-multi-cloud-iac).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Bicep · Terraform &amp; OpenTofu · Pulumi &amp; AWS CDK · Crossplane &amp; Kro · CloudFormation · Critique &amp; CI Gates</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ai_agents_writing_iac_comprehension_bicep_terraform.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand AI Agents Writing IaC Blueprint: Bicep, Terraform, Pulumi, Crossplane &amp; CloudFormation</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Agents Writing IaC: Do Engineers Still Need to Understand Bicep, Terraform and Multi-Cloud IaC? by Nubenetes](images/nubenetes_ai_agents_writing_iac_comprehension_bicep_terraform.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_agents_writing_iac_comprehension_bicep_terraform.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AI Agents Writing IaC Comprehension\" }\n\n"
            "</div>\n\n"
            "1. **Syntax Offloading vs. Architectural Critique ([Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview), [Terraform](https://developer.hashicorp.com/terraform/language/tests), [AVM](https://azure.github.io/Azure-Verified-Modules/))**\n"
            "    - Let agents draft boilerplate, `ARM → Bicep` / `v3 → v4` migrations, tags, and starter tests; engineers own intent, challenge unnecessary complexity (*\"Why this abstraction? Simplify.\"*), and never allow unchecked AI applies.\n"
            "2. **\"Pick Your Poison\" Across 5 IaC Families ([OpenTofu](https://opentofu.org/docs/), [Pulumi](https://www.pulumi.com/docs/iac/guides/testing/), [AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/testing.html), [Crossplane](https://docs.crossplane.io/latest/))**\n"
            "    - Pair stateless **Bicep** (`what-if`, `Deployment Stacks`, `PSRule`) with stateful **Terraform/OpenTofu** (`.tfplan`, `moved {}`, `Checkov`/`Trivy`), typed **Pulumi/CDK** (`CrossGuard`/`cdk-nag`), continuous **Crossplane/Kro** (`crossplane render`, Kyverno/CEL), and **CloudFormation** (`cfn-lint`, `Change Sets`).\n"
            "3. **Production Pitfalls to Avoid — Silent Replacements, Broad RBAC &amp; AI-Offline P1 Readiness**: Catch accidental `force replacement` diffs, missing `moved {}` blocks, or `403` over-permissioning before merge; keep deterministic CI gates mandatory and stay fluent enough to debug live IaC if AI tools go down.\n\n"
            "👉 [**Explore the full 5-tool IaC comparison matrix, Bicep/Terraform CI gate YAML &amp; references in Infrastructure as Code →**](iac.md#architectural-blueprint-ai-agents-writing-iac-do-engineers-still-need-to-understand-bicep-terraform-and-multi-cloud-iac)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Self-Service Azure Platform Engineering Lab: GitHub OIDC, 3 Terraform Golden Paths and Two-Pass Verified Teardown\n\n"
            "!!! info \"Build, Deploy, Observe, Expire and Prove Absence Before Deleting a Generated Repository\"\n"
            "    The **MIT-licensed [`Jamonygr/azure-platform-engineering-lab`](https://github.com/Jamonygr/azure-platform-engineering-lab)** (plus its **[Hands-On Lab Wiki &amp; Guides](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md)**) demonstrates the full lifecycle of a self-service developer environment on Azure: a **GitHub Actions** request creates an application repository, authenticates with secretless **[Entra OIDC](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)**, provisions **[Terraform `1.15.8`](https://developer.hashicorp.com/terraform/docs)** (`azurerm 4.80.0`) resources across **three golden paths** (`Web App`, `Container Apps`, and approval-gated `AKS`), validates health/readiness, policy, budgets, and monitoring, enforces TTL expiry, and executes **two independent Azure absence checks** plus immutable repository ID verification before issuing GitHub `DELETE`. "
            "Expand below or read the full 9-state lifecycle contract and YAML in [Infrastructure as Code](iac.md#architectural-blueprint-self-service-azure-platform-engineering-lab-github-oidc-terraform-golden-paths-and-two-pass-verified-teardown).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Platform Engineering · GitHub OIDC Security · Terraform 1.15 · 3 Golden Paths (App Service, ACA &amp; AKS) · 2-Pass Teardown &amp; TTL FinOps · ADE Compatible</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_platform_engineering_lab_golden_paths.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Lab GitHub Repo ↗](https://github.com/Jamonygr/azure-platform-engineering-lab){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📚 Lab Wiki Guides ↗](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚀 Expand Self-Service Azure Platform Engineering Lab Blueprint: OIDC, 3 Golden Paths &amp; Verified Teardown</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Self-Service Azure Platform Engineering Lab: GitHub OIDC, 3 Golden Paths and Verified Teardown by Nubenetes](images/nubenetes_azure_platform_engineering_lab_golden_paths.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_platform_engineering_lab_golden_paths.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Self-Service Azure Platform Engineering Lab\" }\n\n"
            "</div>\n\n"
            "1. **Self-Service Request &amp; `PLATFORM_READY` Secretless OIDC Bootstrap ([GitHub OIDC](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-azure), [Entra WIF](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust))**\n"
            "    - Validated `github.actor` dispatch allocates a `UUIDv7` inventory row first, scaffolds the app repo recording immutable numeric + GraphQL node IDs, keeps workflows **inert** until `PLATFORM_READY=true` after `TFLint`/`Checkov`/`Conftest`/`Gitleaks`-gated Terraform apply provisions exact repo-scoped OIDC trust (zero Azure client secrets).\n"
            "2. **3 Golden Paths, Common Probe Contract &amp; Optional ADE Catalog ([App Service](https://learn.microsoft.com/en-us/azure/app-service/overview), [Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/overview), [AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks), [ADE](https://learn.microsoft.com/en-us/azure/deployment-environments/overview-what-is-azure-deployment-environments))**\n"
            "    - Choose `web-app-v1` (Linux `B1`, ZIP deploy), `container-app-v1` (`0–3` scale-to-zero, ACR ABAC `@sha256` digest), or `aks-workload-v1` (protected `aks-approval` gate + cost acknowledgement, `Cilium`, Workload Identity, `5` deny-mode K8s policies, Helm into 1 pre-created namespace) — every app exposes `/`, `/healthz`, `/readyz`, `/metadata` with RG budgets and diagnostics.\n"
            "3. **9-State TTL Teardown &amp; Two-Pass Safety Pitfall ([Resource Graph](https://learn.microsoft.com/en-us/azure/governance/resource-graph/overview))**\n"
            "    - Never delete generated repos by name or after `terraform destroy` alone: require **two separated passes** confirming empty `.tfstate`, absent `PlatformResources` IDs, absent workload + AKS node RGs, and `0` Resource Graph tag hits, then verify immutable GraphQL node ID, numeric ID, owner, and active Blob lease/fencing generation before `DELETE`.\n\n"
            "👉 [**Explore the full 3-Golden-Path matrix, 9-state lifecycle &amp; OIDC/teardown contract in Infrastructure as Code →**](iac.md#architectural-blueprint-self-service-azure-platform-engineering-lab-github-oidc-terraform-golden-paths-and-two-pass-verified-teardown) · [🐙 **GitHub Repo (`MIT`)** ↗](https://github.com/Jamonygr/azure-platform-engineering-lab) · [📚 **Lab Wiki &amp; Guides** ↗](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Ansible Architecture Blueprint: Playbook vs. Role vs. Collection\n\n"
            "!!! info \"Playbook → Execute · Role → Reuse · Collection → Distribute\"\n"
            "    Scale configuration management across **RHEL**, Linux fleets, and Kubernetes infrastructure by separating three layers: **[Playbooks](https://docs.ansible.com/projects/ansible/latest/playbook_guide/)** define and **execute** workflows against managed hosts; **[Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html)** (`tasks/`, `handlers/`, `templates/`, `defaults/`, `files/`) package standardized components to **reuse** across playbooks; **[Collections](https://docs.ansible.com/projects/ansible/latest/collections_guide/)** (`namespace.name` + `galaxy.yml`) bundle roles, playbooks, modules, and plugins to version and **distribute** across teams via **[Ansible Galaxy](https://docs.ansible.com/projects/ansible/latest/galaxy/user_guide.html)**. "
            "Expand below or read the full directory guide in [Ansible Configuration Management](ansible.md#architectural-blueprint-ansible-playbook-vs-role-vs-collection).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Ansible · Playbook (Execute) · Role (Reuse) · Collection (Distribute) · RHEL &amp; DevOps</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ansible_playbook_role_collection.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚙️ Expand Ansible Playbook vs. Role vs. Collection Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Ansible Playbook vs. Role vs. Collection — Execute, Reuse and Distribute Automation by Nubenetes](images/nubenetes_ansible_playbook_role_collection.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ansible_playbook_role_collection.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Ansible Playbook vs. Role vs. Collection\" }\n\n"
            "</div>\n\n"
            "1. **Playbook — Execute Automation ([Playbook Guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/))**\n"
            "    - Defines plays, tasks, variables, and role invocations (`site.yml`) to install packages, configure services, and orchestrate Managed Hosts.\n"
            "2. **Role — Reuse Automation ([Reusing Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html))**\n"
            "    - Organizes tasks, handlers, templates, defaults, and files into a predictable layout consumed across dev, staging, and production playbooks.\n"
            "3. **Collection — Distribute Automation ([Collections Guide](https://docs.ansible.com/projects/ansible/latest/collections_guide/), [Galaxy User Guide](https://docs.ansible.com/projects/ansible/latest/galaxy/user_guide.html))**\n"
            "    - Bundles playbooks, roles, custom modules, and plugins into a versioned `namespace.name` artifact distributed across projects and teams.\n\n"
            "👉 [**Explore the full Ansible Playbook vs. Role vs. Collection blueprint →**](ansible.md#architectural-blueprint-ansible-playbook-vs-role-vs-collection)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise GitOps Blueprint: Argo CD v3.6\n\n"
            "!!! info \"Server-Side Diff by Default, ~70% Lower Controller Memory and SLSA Level 3\"\n"
            "    **[Argo CD v3.6.0](https://github.com/argoproj/argo-cd/releases/tag/v3.6.0)** ([docs](https://argo-cd.readthedocs.io/en/stable/)) removes legacy Structured-Merge Diff in favor of webhook-safe [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/), cuts controller RAM by up to ~70%, adds native CRD health checks for ML serving, [CloudNativePG](https://cloudnative-pg.io/documentation/current/), [Velero](https://velero.io/docs/), [Kyverno](https://kyverno.io/docs/introduction/), [Gateway API](https://gateway-api.sigs.k8s.io/), cloud operators, [Tekton](https://tekton.dev/docs/), and [Kro](https://kro.run/), and ships [Cosign](https://github.com/sigstore/cosign) + [SLSA Level 3](https://slsa.dev/) signed artifacts. "
            "Expand below or read the full guide in [Argo GitOps](argo.md#architectural-blueprint-enterprise-gitops-with-argo-cd-v36).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Argo CD v3.6 · Server-Side Diff · ~70% Less RAM · CRD Health Checks · SLSA Level 3</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_argocd_36_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚀 Expand Argo CD v3.6 Enterprise GitOps Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Argo CD v3.6 Enterprise GitOps Architecture by Nubenetes](images/nubenetes_argocd_36_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_argocd_36_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **Core Engine, ApplicationSets &amp; Scale UI**\n"
            "    - Defaults to [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/) for `ServerSideApply=true`, reduces controller RAM by ~70%, adds [Progressive Syncs](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Progressive-Syncs/) failure conditions and [Prometheus metrics](https://argo-cd.readthedocs.io/en/stable/operator-manual/metrics/), and ships a virtual-scrolling **Resources Explorer** UI.\n"
            "2. **Expanded Native Health Checks (Zero Custom Lua)**\n"
            "    - Built-in [health checks](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) now cover [KServe](https://kserve.github.io/website/) (`LLMInferenceService`), [CloudNativePG](https://cloudnative-pg.io/documentation/current/), [Velero](https://velero.io/docs/), [Kyverno](https://kyverno.io/docs/introduction/), [cert-manager](https://cert-manager.io/docs/), [AWS ACK](https://aws-controllers-k8s.github.io/community/docs/community/overview/), [Tekton](https://tekton.dev/docs/), [Prometheus Operator](https://prometheus-operator.dev/docs/getting-started/introduction/), [`TLSRoute` (Gateway API)](https://gateway-api.sigs.k8s.io/), and [Kro](https://kro.run/).\n"
            "3. **Supply Chain Security, Dex TLS &amp; v3.3 EOL**\n"
            "    - End-to-end [Cosign](https://github.com/sigstore/cosign) signatures with [SLSA Level 3](https://slsa.dev/) provenance, configurable [Dex](https://dexidp.io/docs/) TLS ciphers ([user management docs](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/)), `SIGNATURE-KEYS` -> `SOURCE-INTEGRITY` migration, and official **EOL for v3.3** ([upgrade guide](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/overview/)).\n\n"
            "👉 [**Explore the full Argo CD v3.6 blueprint and impact table in Argo GitOps →**](argo.md#architectural-blueprint-enterprise-gitops-with-argo-cd-v36)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Red Hat OpenShift GitOps 1.23: Multi-Cloud EKS, AKS and GKE GA, Argo CD Agent and Lightspeed\n\n"
            "!!! info \"Multi-Cloud Kubernetes GA via OCI Helm, Agent-Based Hub-and-Spoke GitOps and AI-Assisted Diagnosis\"\n"
            "    **[Red Hat OpenShift GitOps 1.23](https://developers.redhat.com/blog/2026/12/17/whats-new-openshift-gitops-123)** promotes **Amazon EKS, Azure AKS and Google GKE to GA** via an official **OCI Helm chart** from `registry.redhat.io` (no OLM needed), rebases on **[Argo CD 3.6](https://github.com/argoproj/argo-cd/releases/tag/v3.6.0)** (**Server-Side Diff** default for `SSA=true`, OCI `ApplicationSet` generators, virtual-scrolling UI), expands **[Argo CD Agent](https://argocd-agent.readthedocs.io/latest/)** (**Self-Registration GA**, custom labels, hot-reloadable TLS, runtime debug, **SPIFFE/SPIRE** Tech Preview), and previews **OpenShift Lightspeed** AI diagnosis in-console. "
            "Expand below or read the full guide and upgrade checklist in [GitOps](gitops.md#architectural-blueprint-red-hat-openshift-gitops-123-multi-cloud-eks-aks-and-gke-ga-argo-cd-agent-argo-cd-36-and-openshift-lightspeed).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OpenShift GitOps 1.23 · EKS/AKS/GKE GA · OCI Helm · Argo CD Agent · Argo CD 3.6 · Lightspeed TP</span>\n\n"
            "[📄 Red Hat Release Blog ↗](https://developers.redhat.com/blog/2026/12/17/whats-new-openshift-gitops-123){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_openshift_gitops_123_multicloud_argocd_agent_lightspeed.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">☸️ Expand OpenShift GitOps 1.23 Multi-Cloud, Argo CD Agent &amp; Lightspeed Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Red Hat OpenShift GitOps 1.23: Multi-Cloud Kubernetes GA (EKS, AKS, GKE), Argo CD Agent, Argo CD 3.6 and OpenShift Lightspeed AI Diagnosis by Nubenetes](images/nubenetes_openshift_gitops_123_multicloud_argocd_agent_lightspeed.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_openshift_gitops_123_multicloud_argocd_agent_lightspeed.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Red Hat OpenShift GitOps 1.23\" }\n\n"
            "</div>\n\n"
            "1. **Multi-Cloud Kubernetes GA (`EKS`, `AKS`, `GKE`) Without OLM**\n"
            "    - Official OCI Helm chart (`registry.redhat.io`) deploys OpenShift GitOps on non-OpenShift clusters with explicit Ingress/Gateway, StorageClass, RBAC, and cloud IdP OIDC overrides ([Red Hat 1.23 blog](https://developers.redhat.com/blog/2026/12/17/whats-new-openshift-gitops-123), [gitops-operator](https://github.com/redhat-developer/gitops-operator)).\n"
            "2. **Argo CD Agent (`Managed` vs. `Autonomous`) &amp; Argo CD 3.6**\n"
            "    - Combines **Self-Registration GA**, custom labels, hot-reloadable TLS, runtime-switchable debug, and **SPIFFE/SPIRE** (Tech Preview) ([Argo CD Agent docs](https://argocd-agent.readthedocs.io/latest/), [SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/)) with **Argo CD 3.6** [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/), [OCI ApplicationSets](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-OCI/), and virtual-scrolling Resources Explorer.\n"
            "3. **OpenShift Lightspeed AI Diagnosis (Tech Preview) &amp; Upgrade Guardrails**\n"
            "    - Correlates events, pod status, and container logs into ranked root-cause guidance in-console — test `ServerSideApply=true` diffs in staging before upgrading and keep Tech Preview features out of regulated production SLOs.\n\n"
            "👉 [**Explore the full OpenShift GitOps 1.23 blueprint, matrix and Helm/YAML patterns in GitOps →**](gitops.md#architectural-blueprint-red-hat-openshift-gitops-123-multi-cloud-eks-aks-and-gke-ga-argo-cd-agent-argo-cd-36-and-openshift-lightspeed)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Argo CD Multi-Org GitHub App Auth: Repository Credential Templates (repo-creds) and EMU Migrations\n\n"
            "!!! info \"One Argo CD Instance, Two GitHub Organizations, Longest URL Prefix Matching\"\n"
            "    During **GitHub Enterprise Managed Users (`EMU`)** migrations, configure one Kubernetes `Secret` labeled `argocd.argoproj.io/secret-type: repo-creds` per organization (`Org A` → `GitHub App A`, `Org B EMU` → `GitHub App B`). Argo CD resolves **[repository credentials](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)** by **longest matching URL prefix** (with explicit `repository` Secrets taking precedence), enabling gradual, zero-downtime migration with short-lived **[GitHub App](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/about-creating-github-apps)** tokens. "
            "Expand below or read the full guide and YAML templates in [Argo GitOps](argo.md#architectural-blueprint-multi-organization-github-app-authentication-in-argo-cd-repo-creds-and-emu-migrations).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Argo CD · Multi-Org GitHub Apps · repo-creds Secrets · Longest Prefix Matching · GitHub EMU</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Argo CD Multi-Org GitHub App Auth (repo-creds) &amp; EMU Migration Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![One Argo CD Instance, Two GitHub Organizations — Multi-Org GitHub App Auth (repo-creds) and Longest URL Prefix Matching by Nubenetes](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Argo CD Multi-Org GitHub App repo-creds\" }\n\n"
            "</div>\n\n"
            "1. **Repository Credential Templates ([Argo CD Declarative Setup](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/#repository-credentials))**\n"
            "    - Label each org's Secret with `argocd.argoproj.io/secret-type: repo-creds` (`type: git`, `url`, `githubAppID`, `githubAppInstallationID`, `githubAppPrivateKey`) instead of duplicating Secrets for every single repository.\n"
            "2. **Longest URL Prefix Matching &amp; Precedence ([Private Repositories Docs](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/))**\n"
            "    - Argo CD evaluates the `repoURL` against all `repo-creds` prefixes and selects the **longest matching prefix** (with explicit `secret-type: repository` Secrets taking top precedence).\n"
            "3. **Gradual Zero-Downtime GitHub EMU Migrations ([GitHub EMU Docs](https://docs.github.com/en/enterprise-cloud@latest/admin/identity-and-access-management/understanding-iam-for-enterprises/about-enterprise-managed-users))**\n"
            "    - Keep both legacy `Org A` and new `Org B EMU` accessible simultaneously via scoped, short-lived App tokens, migrate Apps incrementally, and delete the legacy Secret once cutover is validated.\n\n"
            "👉 [**Explore the full repo-creds YAML Secrets &amp; precedence matrix in Argo GitOps →**](argo.md#architectural-blueprint-multi-organization-github-app-authentication-in-argo-cd-repo-creds-and-emu-migrations)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise CI and CD GitOps Blueprint: Backstage, Jenkins Job DSL, JCasC and Argo CD\n\n"
            "!!! info \"Eliminating Click-Ops and the 200-Repo Jenkinsfile PR Bottleneck Under OpenGitOps\"\n"
            "    Harmonize **[Backstage Software Templates](https://backstage.io/docs/features/software-templates/)**, **[Jenkins `JCasC`](https://www.jenkins.io/projects/jcasc/)** + **[Job DSL](https://plugins.jenkins.io/job-dsl/)**, **[SLSA v1.0](https://slsa.dev/spec/v1.0/)** rootless builds (**[Kaniko](https://github.com/GoogleContainerTools/kaniko)**, **[Syft CycloneDX](https://github.com/anchore/syft)**, **[Sigstore Cosign](https://docs.sigstore.dev/cosign/signing/overview/)**), and **[Argo CD Sync Options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/)** (`ServerSideApply=true`, `PruneLast=true`). "
            "Contrast **Pattern A (Multibranch `Jenkinsfile`)** vs. **Pattern B (YAML Inventory Seed Job + Direct CPS Injection)**—preserving **Pipeline Replay**, preventing the 200-repo PR trap, and enabling zero-touch decommissioning (`removedJobAction('DELETE')`). "
            "Expand below or explore the full matrices in **[Jenkins](jenkins.md#architectural-blueprint-harmonizing-backstage-jenkins-job-dsl-jcasc-and-gitops-without-click-ops)** and **[GitOps](gitops.md#architectural-blueprint-zero-click-ops-ci-and-cd-gitops-backstage-jenkins-job-dsl-and-argo-cd)** (**Reference Repo:** [`nubenetes/jenkins-backstage-gitops-patterns`](https://github.com/nubenetes/jenkins-backstage-gitops-patterns)).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Backstage Scaffolder · Jenkins JCasC &amp; Job DSL · Pattern A vs B · SLSA L3 · Argo CD Bridge</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_backstage_jenkins_jobdsl_gitops_patterns.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚙️ Expand Backstage, Jenkins Job DSL, JCasC &amp; GitOps Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Harmonizing Backstage, Jenkins Job DSL, JCasC and GitOps Architecture by Nubenetes](images/nubenetes_backstage_jenkins_jobdsl_gitops_patterns.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_backstage_jenkins_jobdsl_gitops_patterns.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Backstage + Jenkins Job DSL + GitOps diagram\" }\n\n"
            "</div>\n\n"
            "1. **Pattern A vs. Pattern B (Eliminating the 200-Repo PR Bottleneck)**\n"
            "    - Instead of embedding boilerplate `Jenkinsfile`s in every app repo (**Pattern A**), **Pattern B** keeps application repositories 100% pure business code and drives multi-environment pipelines (`dev.yaml`, `pre.yaml`, `pro.yaml`) from one centralized `SharedJenkinsfile` via **[Job DSL](https://plugins.jenkins.io/job-dsl/)**.\n"
            "2. **Fixing the 4 Shared Library Anti-Patterns via Direct CPS Injection**\n"
            "    - Calling `readFileFromWorkspace` with `cps { script(...) }` keeps Jenkins **Pipeline Replay** editable in the UI, exposes full declarative stages clearly, isolates changes `dev → pre → pro`, and avoids unsafe script approvals.\n"
            "3. **SLSA L3 Supply Chain, Matrix RBAC and OTel Telemetry**\n"
            "    - Chains **[Gitleaks](https://github.com/gitleaks/gitleaks)** + rootless **[Kaniko](https://github.com/GoogleContainerTools/kaniko)** + **[Syft](https://github.com/anchore/syft)** SBOM + keyless **[Cosign](https://docs.sigstore.dev/cosign/signing/overview/)** signing, enforces team folder **[`projectMatrix`](https://plugins.jenkins.io/matrix-auth/)** RBAC via **[`JCasC`](https://www.jenkins.io/projects/jcasc/)**, and exports **[OpenTelemetry](https://plugins.jenkins.io/opentelemetry/)** pipeline traces to **[Grafana](https://grafana.com/docs/grafana/latest/)**.\n"
            "4. **Zero-Click-Ops Lifecycle and Pull-Based [Argo CD](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) Bridge**\n"
            "    - **[Backstage](https://backstage.io/docs/features/software-templates/)** opens inventory PRs for Day-2 onboarding, production promotes immutable pre-verified digests under strict **[SonarQube](https://docs.sonarsource.com/sonarqube-server/latest/)** gates, Argo CD reconciles via `ServerSideApply`, and YAML removal triggers automatic Day-3 cleanup.\n\n"
            "👉 [**Explore the full Pattern A/B &amp; JSL matrices in Jenkins →**](jenkins.md#architectural-blueprint-harmonizing-backstage-jenkins-job-dsl-jcasc-and-gitops-without-click-ops) · [**View the 4-Stage GitOps Lifecycle →**](gitops.md#architectural-blueprint-zero-click-ops-ci-and-cd-gitops-backstage-jenkins-job-dsl-and-argo-cd) · **Reference Repo:** [**`nubenetes/jenkins-backstage-gitops-patterns` ↗**](https://github.com/nubenetes/jenkins-backstage-gitops-patterns)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure DevOps CI Blueprint: Understanding YAML-Based Azure Pipelines\n\n"
            "!!! info \"Pipeline as Code — Version-Controlled, Repeatable and DevSecOps-Ready CI in Azure DevOps\"\n"
            "    Defining CI workflows in **`azure-pipelines.yml`** turns build, test, and security validation into peer-reviewed code stored alongside application sources: **[`trigger:`](https://learn.microsoft.com/en-us/azure/devops/pipelines/build/triggers)** controls when runs start, **[`pool:`](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/pools-queues)** selects hosted or private-VNet Managed DevOps Pools, **[`stages:`](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages)** / **`jobs:`** / **`steps:`** / **`task:`** ([`DotNetCoreCLI@2`](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/dotnet-core-cli-v2)) structure modular execution, and **[`variables:`](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables)** + **[YAML Templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates)** enforce **[DevSecOps security controls](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview)**. "
            "Expand below or inspect the full YAML sample and breakdown in [CI/CD Pipelines](cicd.md#architectural-blueprint-azure-pipelines-anatomy-of-yaml-based-ci-pipelines).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure DevOps · YAML CI · Trigger · Pool · Stages · Jobs · Steps · Variables &amp; DevSecOps</span>\n\n"
            "[🔷 Open Full-Page Diagram ↗](images/nubenetes_azure_pipelines_yaml_ci_anatomy.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔷 Expand Azure Pipelines YAML CI Anatomy &amp; DevSecOps Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Pipelines YAML — Anatomy of a CI Pipeline (Trigger, Pool, Stages, Jobs, Steps, Task, Variables) and DevSecOps Foundation by Nubenetes](images/nubenetes_azure_pipelines_yaml_ci_anatomy.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_pipelines_yaml_ci_anatomy.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Pipelines YAML CI Anatomy\" }\n\n"
            "</div>\n\n"
            "1. **CI Pipeline Workflow (`Code Push → Build → Test &amp; Scan → Publish`)**\n"
            "    - Every push to `main` (or Pull Request validation) triggers automated restore, compile (`DotNetCoreCLI@2`), unit testing, vulnerability scanning, and artifact publishing.\n"
            "2. **Core Hierarchy (`trigger` → `variables` → `stages` → `jobs` → `pool` → `steps` → `task`)**\n"
            "    - Cleanly separates lifecycle phases (`stages`), agent allocation (`pool` + `jobs`), and versioned build/scan execution units (`steps` + `task`).\n"
            "3. **DevSecOps Governance &amp; Private VNet Agents**\n"
            "    - Pipeline definitions undergo PR review alongside code; enforce **[Securing Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/overview)**, reusable **[YAML Templates](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates)**, and **[Azure Managed DevOps Pools](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure)** for private-VNet IaC/artifact access.\n\n"
            "👉 [**Explore the full Azure Pipelines YAML CI blueprint in CI/CD Pipelines →**](cicd.md#architectural-blueprint-azure-pipelines-anatomy-of-yaml-based-ci-pipelines) · [**View Managed DevOps Pools in Terraform →**](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure DevOps Dual-Pipeline CI and CD: Decoupled Terraform Infrastructure vs. NPM and NGINX Linux VM Delivery\n\n"
            "!!! info \"Decouple Infrastructure State From Daily App Releases Under Controlled Azure DevOps YAML Pipelines\"\n"
            "    Run **two independent path-filtered pipelines** from one clean repository: **Pipeline 1 (`azure-pipelines-infra.yml`)** executes **Terraform** (`init`, `validate`, `plan`, **[Azure Storage remote state](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage)**, **[Entra OIDC](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure)**, and **[manual approval](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)** before applying the exact saved `tfplan`); **Pipeline 2 (`azure-pipelines-app.yml`)** runs `npm ci` + build, publishes **[Pipeline Artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts)**, deploys over private **SSH** (`CopyFilesOverSSH@0` / `SSH@0`), and reloads **[NGINX](https://nginx.org/en/docs/beginners_guide.html)** atomically on an **[Azure Linux VM](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/overview)**. "
            "Expand below or read the complete repo structure, dual YAML contracts, and hardening guide in [CI/CD Pipelines](cicd.md#architectural-blueprint-decoupled-dual-pipeline-azure-devops-ci-and-cd-terraform-infrastructure-vs-node-and-nginx-linux-vm-delivery).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure DevOps · Terraform · Entra OIDC Security · Azure Storage State · Manual Approval · NPM Artifacts · SSH &amp; NGINX VM</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_devops_dual_pipeline_terraform_nginx_vm.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔀 Expand Azure DevOps Dual-Pipeline CI/CD Blueprint (Terraform Infra vs. NPM &amp; NGINX Linux VM)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure DevOps Dual-Pipeline CI/CD: Decoupled Terraform Infrastructure and NGINX VM Delivery by Nubenetes](images/nubenetes_azure_devops_dual_pipeline_terraform_nginx_vm.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_devops_dual_pipeline_terraform_nginx_vm.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure DevOps Dual-Pipeline CI/CD\" }\n\n"
            "</div>\n\n"
            "1. **Structured Repo &amp; Pipeline 1 — Terraform Infra ([Remote State](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage), [Approvals](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals), [Environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments))**\n"
            "    - Organize `environments/{dev,qa,prod}/` and `modules/` (consistent `snake_case`, per-env `backend.hcl` / `.tfvars`); pass the exact saved binary `tfplan` artifact across the protected `prod-infra` approval gate instead of blind `-auto-approve`.\n"
            "2. **Pipeline 2 — Node / NPM Artifacts, SSH &amp; Atomic NGINX Reload ([Pipeline Artifacts](https://learn.microsoft.com/en-us/azure/devops/pipelines/artifacts/pipeline-artifacts), [`CopyFilesOverSSH@0`](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/copy-files-over-ssh-v0), [`SSH@0`](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/ssh-v0))**\n"
            "    - Build once with `npm ci` + `PublishPipelineArtifact@1`, stage releases under `/var/www/app/releases/$(Build.BuildId)`, flip `current` atomically via `ln -sfn`, validate via `nginx -t`, and run `sudo systemctl reload nginx` without touching `.tfstate`.\n"
            "3. **Production Hardening &amp; Scale Pitfalls ([Azure Bastion](https://learn.microsoft.com/en-us/azure/bastion/bastion-overview), [Managed DevOps Pools](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure))**: Never expose VM port `22` to `0.0.0.0/0` — deploy from private-VNet pools; graduate high-availability fleets from single SSH-managed VMs to **Packer + VMSS**, **App Service**, **Container Apps**, or **AKS**.\n\n"
            "👉 [**Explore the full Dual-Pipeline Matrix, Repo Layout &amp; Azure Pipelines YAML in CI/CD Pipelines →**](cicd.md#architectural-blueprint-decoupled-dual-pipeline-azure-devops-ci-and-cd-terraform-infrastructure-vs-node-and-nginx-linux-vm-delivery)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### GitHub Copilot App With Azure DevOps Repos: Agent Merge, Identity Governance and Branch Policy Guardrails\n\n"
            "!!! info \"Public Preview (Off by Default: Settings > Experimental) — Your Azure DevOps Policies Are the Real Guardrails\"\n"
            "    The standalone **[GitHub Copilot](https://docs.github.com/en/copilot)** app can now clone **Azure DevOps Repos**, branch, commit, open **[Pull Requests](https://learn.microsoft.com/en-us/azure/devops/repos/git/pull-requests?view=azure-devops)**, and—with **Agent Merge**—**[complete PRs](https://learn.microsoft.com/en-us/azure/devops/repos/git/complete-pull-requests?view=azure-devops)** after policies pass. Because the preview has **no per-repo restriction setting and no separate audit log**, every action runs under the **signed-in user's name**—so Azure DevOps permissions, branch policies, and disabled self-approval are the mandatory guardrails. "
            "Expand below or read the complete admin checklist and CLI policy snippet in [CI/CD Pipelines](cicd.md#architectural-blueprint-github-copilot-app-with-azure-devops-repos-agent-merge-governance-and-branch-policy-guardrails).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Copilot App (Preview) · Azure Repos · Agent Merge · Signed-In User Identity · ADO Branch Policies · ADO MCP Server</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_github_copilot_azure_devops_repos_governance.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔌 Expand GitHub Copilot App + Azure DevOps Repos Governance &amp; Agent Merge Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![GitHub Copilot App With Azure DevOps Repos Reference Architecture by Nubenetes showing Opt-In Settings Experimental, 5-Step Agentic PR and Agent Merge Flow, Preview Governance Gaps, Signed-In User Attribution and Mandatory Branch Policy Guardrails](images/nubenetes_github_copilot_azure_devops_repos_governance.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_github_copilot_azure_devops_repos_governance.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: GitHub Copilot App + Azure DevOps Repos\" }\n\n"
            "</div>\n\n"
            "1. **Opt-In Agent PR &amp; Agent Merge Flow ([Copilot Docs](https://docs.github.com/en/copilot), [Complete PRs](https://learn.microsoft.com/en-us/azure/devops/repos/git/complete-pull-requests?view=azure-devops), [ADO MCP Server](https://learn.microsoft.com/en-us/azure/devops/mcp-server/mcp-server-overview?view=azure-devops))**\n"
            "    - Disabled by default (`Settings &gt; Experimental`); pairs cleanly with the **Azure DevOps Remote MCP Server** so agents branch from Azure Boards items, open PRs, and optionally complete via **Agent Merge** once all checks pass.\n"
            "2. **Admin Governance Reality (User Identity, Zero Repo Allowlist &amp; Auditing)**\n"
            "    - No per-repo scoping toggle or separate Copilot audit log exists in preview: every push, PR, and merge appears under the **signed-in developer's identity** inside **[Azure DevOps Auditing](https://learn.microsoft.com/en-us/azure/devops/organizations/audit/azure-devops-auditing?view=azure-devops)**.\n"
            "3. **Mandatory Guardrail &amp; Safe Pilot Pitfall ([Branch Policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops), [Repo Permissions](https://learn.microsoft.com/en-us/azure/devops/repos/git/set-git-repository-permissions?view=azure-devops))**: Disable PR self-approval (`--creator-vote-counts false`) so an independent teammate reviews every agent PR opened under your name, strip *Bypass policies*, and test first on `sample-orders-api` with *\"Do not merge it.\"*\n\n"
            "👉 [**Explore the full Copilot + Azure DevOps governance blueprint, safe pilot prompt &amp; `az repos policy` CLI in CI/CD →**](cicd.md#architectural-blueprint-github-copilot-app-with-azure-devops-repos-agent-merge-governance-and-branch-policy-guardrails)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### GitOps Secrets Management Compared: External Secrets Operator vs. Sealed Secrets vs. SOPS vs. Secrets Store CSI\n\n"
            "!!! info \"Step 0: Replace Static Keys With OIDC Workload Identity / SPIFFE Before Syncing Secrets\"\n"
            "    Zero plaintext secrets belong in Git. Compare **[External Secrets Operator (`ESO`)](https://external-secrets.io/latest/)** (CNCF Incubating enterprise default with automatic polling &amp; dynamic generators), **[Bitnami Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)** (air-gapped `kubeseal` cluster keys), **[Mozilla SOPS](https://getsops.io/)** (`KMS` / `Age` Git-native diffs), and **[Secrets Store CSI Driver](https://secrets-store-csi-driver.sigs.k8s.io/)** (ephemeral `tmpfs` memory mounts bypassing `etcd`). "
            "Expand below or read the full guide in [GitOps](gitops.md#architectural-blueprint-gitops-secrets-management-compared-eso-vs-sealed-secrets-vs-sops-vs-secrets-store-csi).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OIDC Workload ID · External Secrets Operator · Sealed Secrets · SOPS · Secrets Store CSI (tmpfs)</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_gitops_secrets_management_compared.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔑 Expand GitOps Secrets Management Compared Blueprint (ESO vs. Sealed Secrets vs. SOPS vs. CSI)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![GitOps Secrets Management on Kubernetes Compared by Nubenetes](images/nubenetes_gitops_secrets_management_compared.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gitops_secrets_management_compared.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: GitOps Secrets Management Compared\" }\n\n"
            "</div>\n\n"
            "1. **Enterprise Multi-Cluster Default**: **[ESO](https://external-secrets.io/latest/)** stores only safe pointer CRDs in Git, authenticates via OIDC to Vault/AWS/GCP/Azure, and rotates runtime secrets automatically.\n"
            "2. **Bootstrap &amp; Air-Gapped Paths**: Use **[SOPS](https://getsops.io/)** + Cloud KMS/Age for Flux fleet bootstrap or **[Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)** for standalone edge clusters without an external vault.\n"
            "3. **Strict Zero-`etcd` Isolation**: Mount sensitive keys strictly into container RAM (`tmpfs`) using the **[Secrets Store CSI Driver](https://secrets-store-csi-driver.sigs.k8s.io/)**.\n\n"
            "👉 [**Explore the full 4-way matrix and YAML snippets in GitOps →**](gitops.md#architectural-blueprint-gitops-secrets-management-compared-eso-vs-sealed-secrets-vs-sops-vs-secrets-store-csi)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Progressive Delivery and GitOps Engines: Argo CD and Argo Rollouts vs. Flux and Flagger\n\n"
            "!!! info \"Closed-Loop Canary and Blue/Green Promotions Driven by Gateway API and Live SLOs\"\n"
            "    Pair **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** with **[Argo Rollouts (`CNCF Graduated`)](https://argoproj.github.io/argo-rollouts/)**, or **[Flux CD (`CNCF Graduated`)](https://fluxcd.io/flux/)** with **[Flagger (`CNCF Graduated`)](https://docs.flagger.app/)** to shift traffic progressively (`5% → 25% → 50% → 100%`) over **Kubernetes Gateway API `HTTPRoute`** and roll back automatically on Prometheus / Datadog / OTel latency or `5xx` budget regressions. "
            "Expand below or read the full guide in [GitOps](gitops.md#architectural-blueprint-progressive-delivery-and-gitops-engines-argo-cd-and-argo-rollouts-vs-flux-and-flagger).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Argo CD + Argo Rollouts · Flux + Flagger · Gateway API Canary · Blue/Green · Auto-Rollback</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_progressive_delivery_argo_rollouts_vs_flagger.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚦 Expand Progressive Delivery &amp; GitOps Engines Blueprint (Argo Rollouts vs. Flux + Flagger)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Progressive Delivery and GitOps Engines — Argo CD and Argo Rollouts vs. Flux and Flagger by Nubenetes](images/nubenetes_progressive_delivery_argo_rollouts_vs_flagger.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_progressive_delivery_argo_rollouts_vs_flagger.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Progressive Delivery Argo Rollouts vs Flagger\" }\n\n"
            "</div>\n\n"
            "1. **Argo CD + [Argo Rollouts](https://argoproj.github.io/argo-rollouts/)**: Rich Argo UI &amp; CLI dashboard, reusable `AnalysisTemplate` gates, Blue/Green preview services, and Canary traffic splitting (`Rollout` CRD or `workloadRef`).\n"
            "2. **[Flux CD](https://fluxcd.io/flux/) + [Flagger](https://docs.flagger.app/)**: Wraps standard `kind: Deployment` resources non-invasively via `Canary` CRDs, with tight Gateway API, Istio/Cilium/Linkerd, and webhook notification support.\n"
            "3. **Production Pitfall to Avoid**: Always align `HPA` targets with your progressive controller (especially Flagger's cloned `-primary` Deployment) and attach real Prometheus/OTel `5xx`/p99 gates—splitting traffic without automated analysis gives false safety.\n\n"
            "👉 [**Explore the full progressive delivery comparison in GitOps →**](gitops.md#architectural-blueprint-progressive-delivery-and-gitops-engines-argo-cd-and-argo-rollouts-vs-flux-and-flagger)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Multi-Agent Kubernetes and IaC Operations: 7 Specialized AI Agents, Zero Direct Production Write\n\n"
            "!!! info \"AI Proposes, Humans Approve and Push, GitOps Executes — Hub-and-Spoke Ops Across RKE2 and Cloud Clusters\"\n"
            "    Run lean multi-cluster **[RKE2](https://github.com/rancher/rke2)** on-prem and cloud operations safely using **7 scoped AI specialist agents** (Apps/Helm, K8s Platform, Linux OS, PostgreSQL, Storage, Security, Projects), **`12` structured [Agent Skills](https://agentskills.io/)**, and **`200+` versioned Git lessons** orchestrated from a single human-supervised thread. With zero autonomous agent-to-agent calls and GitOps repos kept strictly **read-only for AI**, **[GitHub Actions](https://docs.github.com/en/actions)** → **[GHCR](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)** → **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** → **[Vault](https://developer.hashicorp.com/vault/docs)** + **[ESO](https://external-secrets.io/latest/)** → **[Zabbix](https://www.zabbix.com/documentation/current/en/manual)** &amp; **[Velero](https://velero.io/docs/)** compound speed without surrendering root control. "
            "Expand below or read the full 10-step playbook and read-only RBAC YAML in [GitOps](gitops.md#architectural-blueprint-multi-agent-kubernetes-and-iac-operations-zero-direct-production-write-under-gitops).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">7 AI Agents · 12 Skills · 200+ Git Lessons · RKE2 + Argo CD · ESO + Vault · Zero Prod Write · --dry-run</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_multi_agent_gitops_rke2_zero_prod_write.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Multi-Agent K8s &amp; GitOps Operations Blueprint (7 Agents, 10-Step Loop, Zero Direct Prod Write)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Multi-Agent Kubernetes and IaC Operations: 7 AI Agents, Zero Direct Production Write Under GitOps by Nubenetes](images/nubenetes_multi_agent_gitops_rke2_zero_prod_write.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_multi_agent_gitops_rke2_zero_prod_write.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Multi-Agent Kubernetes & GitOps Operations\" }\n\n"
            "</div>\n\n"
            "1. **Hub-and-Spoke 7 Specialist Agents (`12` Skills, `200+` Git Lessons)**: Scopes expertise cleanly across Apps/Helm, RKE2 Kubernetes, Linux OS, PostgreSQL, Storage, Security, and Projects under one orchestrator conversation with zero peer agent chaining.\n"
            "2. **10-Step Secretless Delivery &amp; Self-Learning Loop**: `GitHub Actions → GHCR → AI Helm Draft → Human PR + gitleaks Scan → Argo CD on RKE2 → Vault + ESO → Zabbix + Velero → Read-Only Diagnosis + --dry-run → Git Lesson`.\n"
            "3. **Production Pitfall to Avoid**: Never grant AI coding agents root/write cluster tokens, Kubernetes `secrets` RBAC reads, or GitOps write push access—keep GitOps read-only for AI so **AI proposes, humans approve &amp; push, and GitOps executes**.\n\n"
            "👉 [**Explore the full 7-agent matrix, 10-step flow &amp; read-only RBAC YAML in GitOps →**](gitops.md#architectural-blueprint-multi-agent-kubernetes-and-iac-operations-zero-direct-production-write-under-gitops)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Terraform and OpenTofu State Recovery and HCP Exit: terrafound vs. Terraformer vs. aztfexport\n\n"
            "!!! info \"Rebuild Lost Terraform, OpenTofu and HCP State Read-Only From Code, CI Logs and Live AWS APIs — Zero Apply\"\n"
            "    **[indent-com/terrafound](https://github.com/indent-com/terrafound)** (`Apache-2.0`, **[PyPI](https://pypi.org/project/terrafound/)**) reconstructs lost `.tfstate` directly from existing `.tf` code, `--from` CI plan logs/old state files, 90+ config rules, and read-only AWS API lookups without running `apply` or editing HCL — even recovering state-only `random_password` secrets via marker-diffing before pushing to S3 (`use_lockfile = true`). Compare it cleanly against **[Native `import {}` Blocks](https://developer.hashicorp.com/terraform/language/import)**, **[`Terraformer`](https://github.com/GoogleCloudPlatform/terraformer)**, and **[`aztfexport`](https://github.com/Azure/aztfexport)** in [Terraform and IaC](terraform.md#architectural-blueprint-terraform-and-opentofu-state-disaster-recovery-and-hcp-migration-terrafound-vs-terraformer-vs-aztfexport).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">indent-com/terrafound · Read-Only AWS Recovery · HCP → S3 Exit · random_password Rescue · SKILL.md · Terraformer &amp; aztfexport</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_terraform_state_recovery_terrafound_vs_terraformer.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 GitHub Repo ↗](https://github.com/indent-com/terrafound){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛟 Expand Terraform &amp; OpenTofu State Disaster Recovery (`terrafound` vs. Terraformer &amp; aztfexport) Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Terraform and OpenTofu State Disaster Recovery and HCP Exit: terrafound vs. Terraformer vs. aztfexport by Nubenetes](images/nubenetes_terraform_state_recovery_terrafound_vs_terraformer.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_terraform_state_recovery_terrafound_vs_terraformer.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Terraform State Recovery with terrafound\" }\n\n"
            "</div>\n\n"
            "1. **6-Step Read-Only Reconstruction + Secret Recovery ([`indent-com/terrafound`](https://github.com/indent-com/terrafound))**\n"
            "    - Plans against empty state, resolves IDs (`--ids`, `--from` CI logs/old `.tfstate`, 90 config rules, read-only AWS APIs), captures read attributes via generated `import {}` plans in parent-to-child passes, recovers state-only `random_password`/HCP vars via marker-diffing, and includes `skills/terrafound/SKILL.md` for AI agents.\n"
            "2. **4-Tool Decision Rule (`terrafound` vs. Native `import {}` vs. `Terraformer` vs. `aztfexport`)**\n"
            "    - Pick **`terrafound`** when `.tf` code exists and `.tfstate`/HCP access is lost; **[Native `import {}`](https://developer.hashicorp.com/terraform/language/import)** for small known IDs; **[`Terraformer`](https://github.com/GoogleCloudPlatform/terraformer)** / **[`aztfexport`](https://github.com/Azure/aztfexport)** when reverse-generating HCL from Click-Ops resources.\n"
            "3. **Production Pitfall to Avoid — Treat Rebuilt State as Plaintext Secrets &amp; Verify Plan Parity**: Never run `apply` until `terraform init -reconfigure` + `terraform plan` match `report.md`; keep `terraform.tfstate` and `recovered.tfvars.json` out of Git behind S3 KMS and native `use_lockfile = true` (or **[OpenTofu State Encryption](https://opentofu.org/docs/language/state/encryption/)**).\n\n"
            "👉 [**Explore the full State Recovery matrix, CLI commands &amp; S3 backend HCL in Terraform →**](terraform.md#architectural-blueprint-terraform-and-opentofu-state-disaster-recovery-and-hcp-migration-terrafound-vs-terraformer-vs-aztfexport) · [📦 **Open `terrafound` Repo** ↗](https://github.com/indent-com/terrafound)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Kubernetes Policy-as-Code and Admission Control: Native CEL vs. Kyverno vs. OPA Gatekeeper\n\n"
            "!!! info \"Prevent Misconfigured Workloads Before `etcd` Persistence — Native In-Process CEL, YAML-First Kyverno, or Cross-Stack Rego Gatekeeper\"\n"
            "    Pair **[Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)** and built-in **[Kubernetes `ValidatingAdmissionPolicy` (CEL)](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/)** (`&lt;1ms`, zero external webhooks) with **[Kyverno (`CNCF Incubating`)](https://kyverno.io/docs/)** (declarative YAML validate/mutate/generate + **Cosign** supply-chain checks) or **[OPA Gatekeeper (`CNCF Graduated`)](https://open-policy-agent.github.io/gatekeeper/website/docs/)** (Rego shared across K8s and Terraform Plan CI). "
            "Expand below or read the full admission matrix and CEL YAML in [Kubernetes Security](kubernetes-security.md#architectural-blueprint-kubernetes-policy-as-code-and-admission-control-native-cel-vs-kyverno-vs-opa-gatekeeper).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Native K8s CEL · Kyverno (CNCF Incubating) · OPA Gatekeeper (CNCF Graduated) · Shift-Left CI</span>\n\n"
            "[📜 Open Full-Page Diagram ↗](images/nubenetes_k8s_policy_as_code_cel_vs_kyverno_vs_gatekeeper.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📜 Expand Kubernetes Policy-as-Code &amp; Admission Control Blueprint (CEL vs. Kyverno vs. Gatekeeper)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kubernetes Policy-as-Code and Admission Control: Native CEL vs. Kyverno vs. OPA Gatekeeper by Nubenetes](images/nubenetes_k8s_policy_as_code_cel_vs_kyverno_vs_gatekeeper.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_policy_as_code_cel_vs_kyverno_vs_gatekeeper.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Kubernetes Policy-as-Code & Admission Control\" }\n\n"
            "</div>\n\n"
            "1. **Zero-Webhook Speed vs. Full Policy Automation ([Native CEL](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/), [Kyverno](https://kyverno.io/docs/))**\n"
            "    - Enforces fast baseline rules (`non-root`, `readOnlyRootFilesystem`) inside `kube-apiserver` via **CEL**, while **Kyverno** adds Pod default mutation, automatic namespace NetworkPolicy generation, and Cosign verification in plain YAML.\n"
            "2. **Unified Governance Across K8s &amp; IaC ([OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/))**\n"
            "    - Shares `Rego` policies across Kubernetes Admission Webhooks, Envoy authz, and Pull Request `terraform plan` validation (`conftest`).\n"
            "3. **Production Pitfall to Avoid**: Exempt `kube-system`/CNI namespaces, roll out rules in `Audit`/`Warn` mode first, bound webhook timeouts (`3–5s`), and validate policies in PR CI before **Argo CD** hits admission denials.\n\n"
            "👉 [**Explore the full Policy-as-Code CEL YAML vs. Kyverno vs. Gatekeeper matrix in Kubernetes Security →**](kubernetes-security.md#architectural-blueprint-kubernetes-policy-as-code-and-admission-control-native-cel-vs-kyverno-vs-opa-gatekeeper) · [✍️ **Kyverno vs. Gatekeeper (Medium)** ↗](https://medium.com/@glen.yu/why-i-prefer-kyverno-over-gatekeeper-for-native-kubernetes-policy-management-35a05bb94964)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cloud Native Software Supply Chain Security: SLSA L3, Syft SBOM, Trivy, Sigstore Cosign and Kyverno\n\n"
            "!!! info \"Close the Gap Between CI Signing and Production Admission — Enforce OIDC Provenance, SBOMs and Immutable `@sha256` Digests\"\n"
            "    Chain **[SLSA Level 3](https://slsa.dev/)** hermetic OIDC builds (`zero static registry keys`), **[Syft (`anchore/syft`)](https://github.com/anchore/syft)** SPDX/CycloneDX SBOMs, **[Trivy](https://trivy.dev/docs/latest/)** CVE/VEX gates, **[Sigstore Cosign](https://docs.sigstore.dev/)** keyless Fulcio + Rekor signing, and **[Kyverno](https://kyverno.io/docs/)** cluster admission rejecting mutable `:latest` tags. "
            "Expand below or inspect the full attestation matrix and Kyverno YAML in [DevSecOps](devsecops.md#architectural-blueprint-cloud-native-software-supply-chain-security-slsa-l3-syft-trivy-cosign-and-kyverno).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">SLSA Level 3 · CI/CD Pipelines · OIDC Keyless · Syft SBOM · Trivy VEX · Sigstore Cosign + Rekor · Kyverno Kubernetes Admission</span>\n\n"
            "[🔏 Open Full-Page Diagram ↗](images/nubenetes_cloud_native_supply_chain_slsa_cosign_syft_trivy.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔏 Expand Cloud Native Supply Chain Security Blueprint (SLSA L3, Syft, Trivy, Cosign &amp; Kyverno)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cloud Native Software Supply Chain Security: SLSA L3, Syft SBOM, Trivy, Sigstore Cosign and Kyverno by Nubenetes](images/nubenetes_cloud_native_supply_chain_slsa_cosign_syft_trivy.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_cloud_native_supply_chain_slsa_cosign_syft_trivy.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Cloud Native Supply Chain Security (SLSA L3)\" }\n\n"
            "</div>\n\n"
            "1. **Hermetic OIDC Provenance &amp; SBOMs ([SLSA](https://slsa.dev/), [Syft](https://github.com/anchore/syft), [Trivy](https://trivy.dev/docs/latest/))**\n"
            "    - Builds inside ephemeral OIDC-authenticated runners without long-lived keys, attaches CycloneDX/SPDX SBOMs as OCI referrers, and blocks critical fixable CVEs pre-push.\n"
            "2. **Keyless Signing &amp; Cluster Enforcement ([Sigstore Cosign](https://docs.sigstore.dev/), [Kyverno](https://kyverno.io/docs/))**\n"
            "    - Fulcio + Rekor issue auditable short-lived signatures for `@sha256` digests, and Kyverno verifies OIDC issuer/repo predicates while mutating Pod tags to immutable digests.\n"
            "3. **Production Pitfall to Avoid**: Signing in CI without cluster admission verification leaves unsigned `:latest` Pods unblocked—cover `initContainers` and use private trust anchors where internal org metadata stays sovereign.\n\n"
            "👉 [**Explore the full SLSA L3, Syft, Trivy &amp; Cosign Kyverno blueprint in DevSecOps →**](devsecops.md#architectural-blueprint-cloud-native-software-supply-chain-security-slsa-l3-syft-trivy-cosign-and-kyverno)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## Observability and AIOps\n\n"
            "### Observability Blueprint: 7 Pillars, Grafana 13.3.2 OSS and AI Observability\n\n"
            "!!! info \"Metrics, Logs, Traces, Profiling, RUM, eBPF and Dual-Plane AI Observability\"\n"
            "    Modern Cloud Native monitoring spans **7 unified pillars** via [Grafana Alloy](https://grafana.com/docs/alloy/latest/) and [OpenTelemetry](https://opentelemetry.io/docs/): Metrics ([Mimir](https://grafana.com/oss/mimir/)), Logs ([Loki](https://grafana.com/oss/loki/)), Traces ([Tempo](https://grafana.com/oss/tempo/)), Profiling ([Pyroscope](https://grafana.com/oss/pyroscope/)), RUM &amp; Synthetics ([Faro](https://grafana.com/oss/faro/) / [k6](https://grafana.com/docs/k6/latest/)), eBPF ([Beyla](https://grafana.com/oss/beyla-ebpf/)), and AI Telemetry ([OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) / [OpenLIT](https://github.com/openlit/openlit)). "
            "Pair self-managed **[Grafana 13.3.2 OSS](https://github.com/grafana/grafana/releases/tag/v13.3.2)** (Cross-Dashboard Variables, Notebooks, CVE hardening) with **[Grafana Cloud AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/)** and Assistant Watchers. "
            "Expand below or read the full guide in [Grafana Observability](grafana.md#architectural-blueprint-7-pillars-of-observability-with-grafana-1332-oss-and-grafana-cloud).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">7 Pillars · Grafana 13.3.2 OSS · Grafana Cloud · OTel GenAI · OpenLIT · AI for Obs</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_observability_7_pillars_grafana_13.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📈 Expand 7 Pillars of Observability &amp; Grafana 13.3.2 / Cloud AI Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![7 Pillars of Observability with Grafana 13.3.2 OSS and Grafana Cloud AI Observability by Nubenetes](images/nubenetes_observability_7_pillars_grafana_13.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_observability_7_pillars_grafana_13.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **The 7 Unified Telemetry Pillars (Collected via [Grafana Alloy](https://grafana.com/docs/alloy/latest/))**\n"
            "    - Metrics ([Prometheus](https://prometheus.io/docs/introduction/overview/) / [Mimir](https://grafana.com/oss/mimir/)), Logs ([Loki](https://grafana.com/oss/loki/)), Traces ([Tempo](https://grafana.com/oss/tempo/)), Continuous Profiling ([Pyroscope](https://grafana.com/oss/pyroscope/)), Frontend RUM &amp; Synthetics ([Faro](https://grafana.com/oss/faro/) / [k6](https://grafana.com/docs/k6/latest/)), Zero-Code eBPF ([Beyla](https://grafana.com/oss/beyla-ebpf/)), and GenAI/Agentic Telemetry ([OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) / [OpenLIT](https://github.com/openlit/openlit)).\n"
            "2. **Grafana 13.3.2 OSS (Self-Managed Core &amp; Hardening)**\n"
            "    - Delivers refreshed visual UX, **Cross-Dashboard Variables**, collaborative **Notebooks**, folder provisioning fixes, and [v13.3.2 security patches](https://github.com/grafana/grafana/releases/tag/v13.3.2) ([What's New](https://grafana.com/docs/grafana/latest/whatsnew/)).\n"
            "3. **Grafana Cloud Dual AI Plane (Obs *for* AI + AI *for* Obs)**\n"
            "    - **Observability *for* AI**: Full LLM/agent trace chains, token spend, and online LLM-as-a-judge evaluations in [Grafana Cloud AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/); **AI *for* Observability**: Grafana Assistant &amp; Watchers summarizing traces, investigating latency spikes, and drafting dashboard plans into Notebooks.\n\n"
            "👉 [**Explore the full 7-Pillar Observability blueprint and OSS vs. Cloud matrix in Grafana →**](grafana.md#architectural-blueprint-7-pillars-of-observability-with-grafana-1332-oss-and-grafana-cloud)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Observability Blueprint: 7 Pillars with Datadog, GPU Monitoring and Bits AI\n\n"
            "!!! info \"Turnkey SaaS Telemetry, eBPF Runtime Security, LLM/GPU Observability and Autonomous Bits AI\"\n"
            "    **[Datadog](https://docs.datadoghq.com/)** unifies all **7 Cloud Native observability pillars** via a single DaemonSet Agent and native [OpenTelemetry OTLP](https://docs.datadoghq.com/opentelemetry/) pipeline: [Metrics](https://docs.datadoghq.com/infrastructure/), [Logs](https://docs.datadoghq.com/logs/), [APM Traces](https://docs.datadoghq.com/tracing/), [Continuous Profiling](https://docs.datadoghq.com/profiler/), [RUM](https://docs.datadoghq.com/real_user_monitoring/) &amp; [Synthetics](https://docs.datadoghq.com/synthetics/), eBPF [USM/NPM/CWS](https://docs.datadoghq.com/universal_service_monitoring/), and full-stack [LLM Observability](https://docs.datadoghq.com/llm_observability/) + [GPU Monitoring](https://docs.datadoghq.com/gpu_monitoring/) paired with autonomous **[Bits AI](https://docs.datadoghq.com/bits_ai/)** SRE. "
            "Expand below or read the full guide in [Monitoring and Observability](monitoring.md#architectural-blueprint-7-pillars-of-observability-with-datadog-llm-observability-and-bits-ai).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">7 Pillars · Datadog · eBPF USM/CWS · LLM &amp; GPU Obs · Bits AI · Datadog MCP</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_observability_7_pillars_datadog.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🐶 Expand 7 Pillars of Observability &amp; Datadog AI / Bits AI Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![7 Pillars of Observability with Datadog, LLM Observability, GPU Monitoring and Bits AI by Nubenetes](images/nubenetes_observability_7_pillars_datadog.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_observability_7_pillars_datadog.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **The 7 Pillars via Single Agent + OTel ([Kubernetes Monitoring](https://docs.datadoghq.com/containers/kubernetes/))**\n"
            "    - Combines [Infrastructure Metrics](https://docs.datadoghq.com/infrastructure/), [Log Management](https://docs.datadoghq.com/logs/), [APM &amp; OTel Traces](https://docs.datadoghq.com/tracing/), [Continuous Profiler](https://docs.datadoghq.com/profiler/), [RUM](https://docs.datadoghq.com/real_user_monitoring/) / [Synthetics](https://docs.datadoghq.com/synthetics/), eBPF [USM](https://docs.datadoghq.com/universal_service_monitoring/) / [NPM](https://docs.datadoghq.com/network_monitoring/performance/) / [CWS](https://docs.datadoghq.com/security/workload_protection/), and [LLM &amp; GPU Telemetry](https://docs.datadoghq.com/llm_observability/).\n"
            "2. **Observability *for* AI (Agents, Tokens, Guardrails &amp; GPUs)**\n"
            "    - Captures multi-agent reasoning &amp; MCP tool spans, token costs, and hallucination/drift checks in [LLM Observability](https://docs.datadoghq.com/llm_observability/), linked directly to neocloud/cluster GPU utilization and zombie-process waste in [GPU Monitoring](https://docs.datadoghq.com/gpu_monitoring/).\n"
            "3. **AI *for* Observability (Autonomous SRE with [Bits AI](https://docs.datadoghq.com/bits_ai/))**\n"
            "    - Powered by Scout 1.0, Bits AI and [Watchdog](https://docs.datadoghq.com/watchdog/) automate alert triage, root-cause analysis, and governed Slack remediations while exposing telemetry to coding agents via the [Datadog MCP Server](https://docs.datadoghq.com/bits_ai/mcp_server/).\n\n"
            "👉 [**Explore the full 7-Pillar Datadog blueprint and comparison matrix in Monitoring →**](monitoring.md#architectural-blueprint-7-pillars-of-observability-with-datadog-llm-observability-and-bits-ai)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Observability Blueprint: Azure Observability Skills Plugin in VS Code and GitHub Copilot\n\n"
            "!!! info \"Troubleshooting in the Flow of Coding — Detect → Investigate → Remediate → Validate on Azure Monitor &amp; Microsoft Foundry\"\n"
            "    Available on the **[Azure Skills Marketplace (`GitHub-Copilot-for-Azure`)](https://github.com/microsoft/GitHub-Copilot-for-Azure)** ([Ignite 2026 Announcement](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-azure-observability-skills-plugin-at-ignite-2026/4573940)), the **Azure Observability Skills Plugin** eliminates manual telemetry, **[Azure MCP Server](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)**, API, KQL query, and skill wiring inside **[VS Code Copilot](https://code.visualstudio.com/docs/copilot/overview)** — turning plain-language questions across **[Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/overview)**, **[AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)**, and **[Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview)** into governed engineering actions. "
            "Expand below or read the full walkthrough in [Monitoring and Observability](monitoring.md#architectural-blueprint-azure-observability-skills-plugin-in-vs-code-and-github-copilot).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">VS Code · GitHub Copilot · Azure Skills Marketplace · Azure Monitor · Microsoft Foundry · AKS · Azure MCP</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_observability_skills_plugin_vscode_copilot.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Azure Skills Marketplace ↗](https://github.com/microsoft/GitHub-Copilot-for-Azure){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🩺 Expand Azure Observability Skills Plugin (VS Code + GitHub Copilot) Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Observability Skills Plugin in VS Code and GitHub Copilot by Nubenetes](images/nubenetes_azure_observability_skills_plugin_vscode_copilot.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_observability_skills_plugin_vscode_copilot.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page Azure Observability Skills Plugin diagram\" }\n\n"
            "</div>\n\n"
            "1. **Zero-Assembly In-Flow Troubleshooting ([`GitHub-Copilot-for-Azure`](https://github.com/microsoft/GitHub-Copilot-for-Azure), [Agent Skills](https://agentskills.io/))**\n"
            "    - Unifies troubleshooting instructions, specialist guidance, and telemetry connection workflows directly inside **[GitHub Copilot](https://code.visualstudio.com/docs/copilot/overview)** so teams no longer wire **[Azure MCP Server](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)** tools, KQL queries, or APIs manually before diagnosing an incident.\n"
            "2. **Closed-Loop Recovery (`Detect → Investigate → Remediate → Validate`)**\n"
            "    - **Detect** evidence-backed health findings → **Investigate** focused dependency paths across **[Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/overview)**, **[Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview)**, and **[Log Analytics](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/log-analytics-overview)** → **Remediate** with mitigation/prevention options → **Validate** post-fix recovery baselines.\n"
            "3. **Built on Azure Monitor, AKS &amp; Microsoft Foundry Guidance**\n"
            "    - Targets slow Azure APIs, failing **[Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview)** agents, **[AKS Container Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/containers/container-insights-overview)** pod issues, and fired production alerts while preserving Entra ID and RBAC control.\n"
            "4. **5-Step VS Code Quick Start ([Ignite 2026 Blog](https://techcommunity.microsoft.com/blog/appsonazureblog/announcing-azure-observability-skills-plugin-at-ignite-2026/4573940))**\n"
            "    - Install via the README → open your app in VS Code → start a fresh Copilot chat → point to an Azure App/API/AKS/Foundry agent → ask in plain language.\n\n"
            "👉 [**Explore the full 4-stage table &amp; open-source counterparts in Monitoring →**](monitoring.md#architectural-blueprint-azure-observability-skills-plugin-in-vs-code-and-github-copilot) · [🧩 **Open Azure Skills Repo** ↗](https://github.com/microsoft/GitHub-Copilot-for-Azure)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### OpenTelemetry Collector Architecture and Telemetry FinOps: Agent vs. Gateway, eBPF and Tail Sampling\n\n"
            "!!! info \"Two-Tier Collector Pipelines (`Node Agent DaemonSet → Gateway Pool`) Cut Observability Spend by 40–70%\"\n"
            "    Pair **[OpenTelemetry Collector (`OTLP`)](https://opentelemetry.io/docs/collector/)** SDKs and zero-code kernel `eBPF` (**[Grafana Beyla](https://grafana.com/docs/beyla/latest/)**) with a decoupled **[two-tier deployment](https://opentelemetry.io/docs/collector/deployment/)**: lightweight node Agents (`k8sattributes` + `loadbalancing` hashed by `traceID`) feeding scalable Gateway pools performing **Tail Sampling** (`100%` errors/slow traces, `5–10%` healthy), PII redaction, cardinality label drops, and vendor-neutral multi-backend routing. "
            "Expand below or read the full FinOps pipeline guide in [Monitoring and Observability](monitoring.md#architectural-blueprint-opentelemetry-collector-architecture-and-telemetry-finops).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OTLP · Agent DaemonSet · TraceID Load-Balance · Gateway Tail Sampling · eBPF Beyla · 40–70% FinOps Savings</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_opentelemetry_collector_finops_pipeline.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📡 Expand OpenTelemetry Collector Architecture &amp; Telemetry FinOps Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![OpenTelemetry Collector Architecture and Telemetry FinOps by Nubenetes](images/nubenetes_opentelemetry_collector_finops_pipeline.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_opentelemetry_collector_finops_pipeline.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: OpenTelemetry Collector & Telemetry FinOps\" }\n\n"
            "</div>\n\n"
            "1. **Tier 1 Node Agent (`DaemonSet`)**: Collects local `OTLP`, `eBPF` ([Beyla](https://grafana.com/docs/beyla/latest/)), logs, and host metrics, stamps K8s metadata locally, and hashes spans by `traceID` to stateful Gateways.\n"
            "2. **Tier 2 Gateway (`Deployment` + HPA)**: Computes `spanmetrics` first, applies **Tail Sampling** (saving `70–90%` trace storage), masks PII inside cluster boundaries, and drops high-cardinality metric labels.\n"
            "3. **Production Pitfall to Avoid**: Never configure `tail_sampling` directly on a `DaemonSet` node Agent without `traceID`-aware load balancing—spans from different hops of one trace will scatter across nodes and silently drop error traces.\n\n"
            "👉 [**Explore the full OTel Collector pipeline YAML and FinOps levers in Monitoring →**](monitoring.md#architectural-blueprint-opentelemetry-collector-architecture-and-telemetry-finops)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### End-to-End Distributed Tracing Across Hybrid Azure Workloads: W3C Trace Context, OpenTelemetry, APIM, Functions, Service Bus and Logic Apps\n\n"
            "!!! info \"Trace Any Multi-Hop Sync &amp; Async Business Transaction End-to-End in Under 2 Minutes\"\n"
            "    Standardizing on **[W3C Trace Context (`traceparent`)](https://www.w3.org/TR/trace-context/) + [OpenTelemetry](https://opentelemetry.io/docs/concepts/context-propagation/)** across **Azure API Management (APIM)**, **Azure Functions**, **Azure Service Bus**, and **Azure Logic Apps Standard** (plus hybrid AKS/on-prem **`OTLP`** services) unifies all 5 hops under one `operation_Id` inside **Application Insights** so latency bottlenecks, dependency failures, retry spikes, and DLQ errors surface in a single click. "
            "Expand below or read the full policies, C# enrichment, and `&lt; 5s` KQL query in [Monitoring and Observability](monitoring.md#architectural-blueprint-end-to-end-distributed-tracing-across-hybrid-azure-workloads-w3c-trace-context-opentelemetry-apim-functions-service-bus-and-logic-apps).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">W3C Trace Context · OpenTelemetry · Azure APIM · Functions · Service Bus · Logic Apps Standard · Application Map · &lt; 2 Min RCA</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_e2e_distributed_tracing_w3c_otel.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔎 Expand End-to-End Distributed Tracing Across Hybrid Azure Workloads Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![End-to-End Distributed Tracing Across Hybrid Azure Workloads by Nubenetes](images/nubenetes_azure_e2e_distributed_tracing_w3c_otel.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_e2e_distributed_tracing_w3c_otel.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: End-to-End Distributed Tracing Across Hybrid Azure Workloads\" }\n\n"
            "</div>\n\n"
            "1. **Sync HTTP + Async Messaging Correlation (`W3C traceparent` + `AMQP Diagnostic-Id`)**: Client App → APIM (`correlationProtocol: W3C`) → Azure Functions (`Azure Monitor OTel Distro`) propagate parent-child `traceparent` headers; Service Bus carries `Diagnostic-Id` in AMQP properties and uses **OpenTelemetry Span Links** for batch consumers, while hybrid AKS/on-prem services join the same `trace-id` via `OTLP`.\n"
            "2. **Business Context &amp; Single-Click Application Map (`&lt; 5s` KQL RCA)**: Stamp allow-listed synthetic dimensions (`order.id`, `correlation.id`, `tenant.id`) on **trace spans and structured logs** so one Application Insights waterfall or KQL query correlates all 5 hops, queue waits, retry spikes, and DLQ poison messages.\n"
            "3. **Production Pitfalls to Avoid**: Enable **App Insights v2 (Enhanced Telemetry)** on Logic Apps Standard (prevents broken hop-5 `operation_Id`), avoid uncoordinated per-service adaptive sampling (use parent-based or OTel Tail Sampling), and **never** put unbounded `order.id` values on metrics or raw PII in tracing headers.\n\n"
            "👉 [**Explore the full 5-hop matrix, APIM XML, `.NET` OTel &amp; KQL query in Monitoring →**](monitoring.md#architectural-blueprint-end-to-end-distributed-tracing-across-hybrid-azure-workloads-w3c-trace-context-opentelemetry-apim-functions-service-bus-and-logic-apps)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AIOps Blueprint: Regulated Amazon EKS Troubleshooting with Amazon Bedrock AgentCore\n\n"
            "!!! info \"30 Min → Under 15s (p90) Regulated Multi-Account EKS Diagnostics via Read-Only AgentCore Swarms &amp; AWS STS\"\n"
            "    Built on **[Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html)** (featured in the **[Invesco AWS FinServ case study](https://aws.amazon.com/blogs/industries/how-invesco-cut-kubernetes-troubleshooting-from-30-minutes-to-seconds-with-amazon-bedrock-agentcore/)**), a **Coordinator + 7 specialist multi-agent swarm** backed by **44 custom read-only Python tools** compresses multi-cluster Amazon EKS troubleshooting from `~30 minutes` to `<15s` (`p90`) while **[Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)**, **[AWS AppConfig](https://docs.aws.amazon.com/appconfig/latest/userguide/what-is-aws-appconfig.html)**, and hub-and-spoke **[AWS STS `AssumeRole`](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRole.html)** IAM boundaries prevent sensitive data exfiltration. "
            "Expand below or read the full walkthrough in [Kubernetes Troubleshooting](kubernetes-troubleshooting.md#architectural-blueprint-regulated-amazon-eks-aiops-troubleshooting-with-amazon-bedrock-agentcore).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Amazon Bedrock AgentCore · 7 EKS Specialists · 44 Read-Only Tools · AWS AppConfig · STS AssumeRole Boundary</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_aws_bedrock_agentcore_eks_aiops_troubleshooting.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🛡️ Expand Regulated Amazon EKS AIOps (Amazon Bedrock AgentCore) Blueprint &amp; Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Regulated Amazon EKS AIOps Troubleshooting with Amazon Bedrock AgentCore by Nubenetes](images/nubenetes_aws_bedrock_agentcore_eks_aiops_troubleshooting.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_bedrock_agentcore_eks_aiops_troubleshooting.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Regulated Amazon EKS AIOps with Bedrock AgentCore\" }\n\n"
            "</div>\n\n"
            "1. **Coordinator + 7 Specialist Agents &amp; 44 Read-Only Python Tools ([AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agents-tools-runtime.html))**\n"
            "    - Splits diagnostic triage across **Troubleshooter, Network, Lookup, Describe, Compliance, Cluster, and Helm** (`8–25` scoped tools each from a shared `44`-tool Python layer) with **[Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)**, **[AgentCore Memory](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory.html)**, and **[Evaluations](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/evaluations.html)**.\n"
            "2. **Hub-and-Spoke `AWS STS AssumeRole`, Dedicated IAM Boundary &amp; `AWS AppConfig`**\n"
            "    - A hub `Agent Execution Role` constrained to a single IAM Permissions Boundary path assumes ephemeral read-only roles in spoke EKS accounts via **[EKS Access Entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)**, while **[AWS AppConfig](https://docs.aws.amazon.com/appconfig/latest/userguide/what-is-aws-appconfig.html)** pushes agent config safely without container redeploys.\n"
            "3. **Production Pitfall to Avoid — Sanitize Before Prompt Assembly &amp; Dual-Lock Read-Only**: Filter internal DNS, node IPs, and secret patterns inside the Python tool layer *before* context enters the LLM, and block writes/secrets at *both* IAM Permissions Boundary and Kubernetes RBAC.\n\n"
            "👉 [**Explore the full Regulated EKS AIOps blueprint &amp; IAM boundary policy in Kubernetes Troubleshooting →**](kubernetes-troubleshooting.md#architectural-blueprint-regulated-amazon-eks-aiops-troubleshooting-with-amazon-bedrock-agentcore)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AIOps Blueprint: Microsoft Azure SRE Agent for Autonomous Incident Triage and Governed Cloud Operations\n\n"
            "!!! info \"One Context-Aware Thread Across Observability, Deployments &amp; Incident Platforms — Governed by Allow/Ask/Deny &amp; Review Mode\"\n"
            "    **[Microsoft Azure SRE Agent](https://learn.microsoft.com/en-us/azure/sre-agent/overview)** unifies telemetry querying, deployment correlation, root-cause synthesis, and mitigation inside one investigation thread — spanning **3 operating patterns**, **5 zero-code extension points**, **[retained operational memory](https://learn.microsoft.com/en-us/azure/sre-agent/memory)**, and **VNet / Managed Identity / RBAC / Bicep** governance. "
            "Expand below or read the complete policy baseline and multi-cloud matrix in [Monitoring and Observability](monitoring.md#architectural-blueprint-microsoft-azure-sre-agent-for-autonomous-cloud-operations-and-governed-incident-response), or watch the [30-Part Video Masterclass (YouTube Playlist)](https://www.youtube.com/playlist?list=PLRghby2v9o6Q), [FinOps Plugin Podcast (EN)](https://www.youtube.com/watch?v=fLuAhoLzc-U&list=PLBMAtCXWYfZA), [FinOps Plugin Podcast (ES)](https://www.youtube.com/watch?v=mVFWXW3cwlw&list=PLB-3xSV3dAoU), [23-Min Overview Podcast (EN)](https://www.youtube.com/watch?v=p9GtEUdZAh8&list=PLBMAtCXWYfZA), [19-Min Overview Podcast (ES)](https://www.youtube.com/watch?v=67CqvhXG0q4&list=PLB-3xSV3dAoU), and [Nubenetes Video Hub](/videos/#enterprise-ai-agents-agentic-sre).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure SRE Agent · 3 Patterns · 5 Extensions (Skills / Subagents / Python / MCP / Hooks) · Allow/Ask/Deny · Retained Memory · Bicep</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Full-Page Diagram ↗](images/nubenetes_azure_sre_agent_aiops_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 30-Video Playlist ↗](https://www.youtube.com/playlist?list=PLRghby2v9o6Q){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (EN) ↗](https://www.youtube.com/watch?v=fLuAhoLzc-U&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (ES) ↗](https://www.youtube.com/watch?v=mVFWXW3cwlw&list=PLB-3xSV3dAoU){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎥 Video Hub Track →](/videos/#enterprise-ai-agents-agentic-sre){: .devops-stack-fullscreen }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Microsoft Azure SRE Agent AIOps &amp; Governed Incident Response Blueprint (30-Part Playlist incl. FinOps Plugin &amp; EN/ES Podcasts)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Azure SRE Agent Reference Architecture by Nubenetes showing Single Investigation Thread, 3 Operating Patterns, 5 Extension Points, Enterprise Security Allow/Ask/Deny Policies and Retained Operational Memory](images/nubenetes_azure_sre_agent_aiops_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_sre_agent_aiops_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Azure SRE Agent\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Azure SRE Agent: Executive ROI, Micro-VM Security, MCP and FinOps (€) — 23-Minute NotebookLM Deep Dive Podcast by Nubenetes](images/nubenetes_azure_sre_agent_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=p9GtEUdZAh8&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 23-Min Deep Dive Podcast on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the **23-Min Podcast (EN)** · [**FinOps Plugin Podcast (EN)** ↗](https://www.youtube.com/watch?v=fLuAhoLzc-U&list=PLBMAtCXWYfZA) · [**FinOps Plugin Podcast (ES)** ↗](https://www.youtube.com/watch?v=mVFWXW3cwlw&list=PLB-3xSV3dAoU) · 📺 [**30-Part Video Masterclass** ↗](https://www.youtube.com/playlist?list=PLRghby2v9o6Q) · 🎥 [**Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Three Operating Patterns &amp; Retained Operational Memory ([Overview](https://learn.microsoft.com/en-us/azure/sre-agent/overview), [Scheduled Tasks](https://learn.microsoft.com/en-us/azure/sre-agent/scheduled-tasks), [Memory](https://learn.microsoft.com/en-us/azure/sre-agent/memory))**\n"
            "    - Combines alert-driven incident automation, proactive scheduled health/compliance sweeps, and grounded source-cited Q&amp;A while retaining prior root causes and resolution steps across incidents.\n"
            "2. **Five Zero-Code Extension Points &amp; Enterprise Integrations ([Skills](https://learn.microsoft.com/en-us/azure/sre-agent/skills), [Subagents](https://learn.microsoft.com/en-us/azure/sre-agent/sub-agents), [Python](https://learn.microsoft.com/en-us/azure/sre-agent/create-python-tool), [MCP](https://learn.microsoft.com/en-us/azure/sre-agent/mcp-server), [Hooks](https://learn.microsoft.com/en-us/azure/sre-agent/tutorial-agent-hooks))**\n"
            "    - Connects Azure Monitor, App Insights, Log Analytics, PagerDuty, ServiceNow, GitHub, Azure DevOps, Teams, SharePoint, and Confluence without custom integration boilerplate.\n"
            "3. **Enterprise Governance &amp; Rollout Pitfall ([Run Modes](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes), [Tool Policies](https://learn.microsoft.com/en-us/azure/sre-agent/tool-access-policies), [Bicep IaC](https://learn.microsoft.com/en-us/azure/sre-agent/deploy-iac))**: Always lock tool actions into explicit `allow`/`ask`/`deny` buckets, bind VNet + Managed Identity via Bicep, and validate thoroughly in **`Review` mode** before enabling autonomous workflows.\n\n"
            "👉 [**Explore the full Azure SRE Agent blueprint, YAML policy &amp; multi-cloud AIOps table in Monitoring →**](monitoring.md#architectural-blueprint-microsoft-azure-sre-agent-for-autonomous-cloud-operations-and-governed-incident-response) · [📺 **30-Part YouTube Masterclass (PLRghby2v9o6Q)** ↗](https://www.youtube.com/playlist?list=PLRghby2v9o6Q) · [🎙️ **FinOps Podcast (EN)** ↗](https://www.youtube.com/watch?v=fLuAhoLzc-U&list=PLBMAtCXWYfZA) · [🎙️ **FinOps Podcast (ES)** ↗](https://www.youtube.com/watch?v=mVFWXW3cwlw&list=PLB-3xSV3dAoU) · [🎥 **Nubenetes Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AIOps Blueprint: AWS Ops Agent for Autonomous Incident Response and Governed Cloud Operations\n\n"
            "!!! info \"Formerly AWS DevOps Agent (re:Invent 2026) — Isolated Agent Spaces, Mitigation Plans with Rollback &amp; €0.00 Idle Billing\"\n"
            "    **[AWS Ops Agent](https://aws.amazon.com/ops-agent/)** unifies CloudWatch, Datadog, Splunk, Grafana, GitHub, PagerDuty, ServiceNow, Slack, and Microsoft Teams inside isolated **[Agent Spaces](https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-what-are-devops-agent-spaces.html)** — pairing GA **Code Change Risk Analysis** (free until Feb 2, 2027), **Critical Paths topology**, **Remote MCP/A2A**, **PrivateLink + CMK + GovCloud**, and pay-as-you-go **`€0.0076/active sec`** billing (`€0.00` idle). "
            "Expand below or read the full comparison matrix and Terraform snippet in [Monitoring and Observability](monitoring.md#architectural-blueprint-aws-ops-agent-for-autonomous-cloud-operations-and-governed-incident-response), or watch the [30-Part Video Masterclass (PLBr9Mb1r_dWM)](https://www.youtube.com/playlist?list=PLBr9Mb1r_dWM), [26-Min Overview Podcast (EN)](https://www.youtube.com/watch?v=GbLb1R9rtm0&list=PLBMAtCXWYfZA), [20-Min (ES)](https://www.youtube.com/watch?v=rWYxjoh3GaM&list=PLB-3xSV3dAoU), [FinOps Podcast (EN)](https://www.youtube.com/watch?v=VgEfDt5SEsE&list=PLBMAtCXWYfZA), and [FinOps Podcast (ES)](https://www.youtube.com/watch?v=X66Ac85_NMM&list=PLB-3xSV3dAoU).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">AWS Ops Agent · Agent Spaces · PrivateLink · MCP &amp; A2A · Terraform · CID OASIS · €0.00 Idle</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Full-Page Diagram ↗](images/nubenetes_aws_ops_agent_aiops_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 30-Video Playlist ↗](https://www.youtube.com/playlist?list=PLBr9Mb1r_dWM){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (EN) ↗](https://www.youtube.com/watch?v=VgEfDt5SEsE&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (ES) ↗](https://www.youtube.com/watch?v=X66Ac85_NMM&list=PLB-3xSV3dAoU){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎥 Video Hub Track →](/videos/#enterprise-ai-agents-agentic-sre){: .devops-stack-fullscreen }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🟠 Expand AWS Ops Agent AIOps, Security &amp; FinOps Blueprint (30-Part Playlist &amp; EN/ES Podcasts)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AWS Ops Agent Reference Architecture by Nubenetes showing 4 Core Capabilities, Agent Spaces, 5 Extensibility Primitives, Multi-Layered Security, Terraform IaC and EUR FinOps](images/nubenetes_aws_ops_agent_aiops_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aws_ops_agent_aiops_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AWS Ops Agent\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![AWS Ops Agent (AWS SRE Agent): Executive ROI, Agent Spaces, MCP and FinOps (€) — 26-Minute NotebookLM Deep Dive Podcast by Nubenetes](images/nubenetes_aws_ops_agent_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=GbLb1R9rtm0&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 26-Min AWS Ops Agent Deep Dive Podcast on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the **26-Min Podcast (EN)** · [**FinOps Podcast (EN)** ↗](https://www.youtube.com/watch?v=VgEfDt5SEsE&list=PLBMAtCXWYfZA) · [**FinOps Podcast (ES)** ↗](https://www.youtube.com/watch?v=X66Ac85_NMM&list=PLB-3xSV3dAoU) · 📺 [**30-Part Video Masterclass** ↗](https://www.youtube.com/playlist?list=PLBr9Mb1r_dWM) · 🎥 [**Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Four Core Capabilities &amp; Persistent Memories ([Overview](https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent.html), [Incident Response](https://docs.aws.amazon.com/devopsagent/latest/userguide/production-operations-autonomous-incident-response.html))**\n"
            "    - Combines autonomous incident response with rollback-ready Mitigation Plans, proactive Evaluations, GA Code Change Risk Analysis (free until Feb 2, 2027), Critical Paths topology, and Managed/Custom Memories.\n"
            "2. **Five Extensibility Primitives &amp; Terraform IaC ([Skills](https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-devops-agent-skills-index.html), [MCP](https://docs.aws.amazon.com/devopsagent/latest/userguide/connecting-to-devops-agent-remote-servers-connecting-to-the-devops-agent-mcp-server.html), [A2A](https://docs.aws.amazon.com/devopsagent/latest/userguide/connecting-to-devops-agent-remote-servers-integrating-with-the-devops-agent-a2a-server.html), [Terraform](https://docs.aws.amazon.com/devopsagent/latest/userguide/getting-started-with-aws-devops-agent-getting-started-with-aws-devops-agent-using-terraform.html))**\n"
            "    - Extends via Skills Catalog, Networking/FinOps/Well-Architected/Bedrock specialists, Custom Agents, Kiro/Claude Code Remote MCP, and A2A — provisioned declaratively with `aws_devopsagent_agent_space`, CDK, or CloudFormation.\n"
            "3. **Security &amp; FinOps Pitfalls ([Security](https://docs.aws.amazon.com/devopsagent/latest/userguide/aws-devops-agent-security.html), [FinOps Specialist](https://docs.aws.amazon.com/devopsagent/latest/userguide/specialists-finops.html), [Pricing](https://aws.amazon.com/ops-agent/pricing/))**: Validate `aws:ResourceTag` support on IAM actions, note the FinOps preview (`us-east-1`) encrypts activity records with your CMK while FinOps chat storage uses a service-managed key, and track monthly expiring AWS Support credits (`30%/75%/100%`) via Cloud Intelligence Dashboards.\n\n"
            "👉 [**Explore the full AWS Ops Agent blueprint, Terraform HCL &amp; multi-cloud table in Monitoring →**](monitoring.md#architectural-blueprint-aws-ops-agent-for-autonomous-cloud-operations-and-governed-incident-response) · [📺 **30-Part YouTube Masterclass (PLBr9Mb1r_dWM)** ↗](https://www.youtube.com/playlist?list=PLBr9Mb1r_dWM) · [🎥 **Nubenetes Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AIOps Blueprint: Google Cloud Gemini Cloud Assist for Multi-Agent Investigations and Proactive Operations\n\n"
            "!!! info \"Lifecycle Multi-Agent SRE — Source-Linked Investigations, Two-Mode Identity, VPC-SC &amp; Proactive Cost Agents\"\n"
            "    **[Google Cloud Gemini Cloud Assist](https://cloud.google.com/products/gemini/cloud-assist)** unifies Application Design Center (`ADC → Terraform`), live console page-context chat, ranked source-linked **[Investigations](https://docs.cloud.google.com/cloud-assist/investigations)**, **[Proactive Alert &amp; Cost Optimization Agents](https://docs.cloud.google.com/cloud-assist/proactive-cost-optimization)** (Private Preview), **[VPC Service Controls](https://docs.cloud.google.com/cloud-assist/release-notes)**, and **[MCP Agents-as-Tools](https://docs.cloud.google.com/cloud-assist/configure-mcp)** inside one platform. "
            "Expand below or read the complete IAM, Audit Logs, and EUR licensing guide in [Monitoring and Observability](monitoring.md#architectural-blueprint-google-cloud-gemini-cloud-assist-for-multi-agent-sre-and-proactive-operations), or watch the [30-Part Video Masterclass (PLfkep3Pg5NfA)](https://www.youtube.com/playlist?list=PLfkep3Pg5NfA), [26-Min Overview Podcast (EN)](https://www.youtube.com/watch?v=xmUdNdx7shk&list=PLBMAtCXWYfZA), [16-Min (ES)](https://www.youtube.com/watch?v=IqyrUZ5N-xA&list=PLB-3xSV3dAoU), [FinOps Podcast (EN)](https://www.youtube.com/watch?v=ir9im99R2jo&list=PLBMAtCXWYfZA), and [FinOps Podcast (ES)](https://www.youtube.com/watch?v=xnz2VhkXTPg&list=PLB-3xSV3dAoU).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Gemini Cloud Assist · Investigations · Two-Mode Identity · VPC-SC · MCP · Eventarc FinOps · Seat-Based (€)</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Full-Page Diagram ↗](images/nubenetes_gcp_gemini_cloud_assist_aiops_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 30-Video Playlist ↗](https://www.youtube.com/playlist?list=PLfkep3Pg5NfA){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (EN) ↗](https://www.youtube.com/watch?v=ir9im99R2jo&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ FinOps Podcast (ES) ↗](https://www.youtube.com/watch?v=xnz2VhkXTPg&list=PLB-3xSV3dAoU){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎥 Video Hub Track →](/videos/#enterprise-ai-agents-agentic-sre){: .devops-stack-fullscreen }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔵 Expand Google Cloud Gemini Cloud Assist Multi-Agent SRE &amp; Proactive FinOps Blueprint (30-Part Playlist &amp; EN/ES Podcasts)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Google Cloud Gemini Cloud Assist Reference Architecture by Nubenetes showing Lifecycle SRE, Investigations, Proactive Agents, Two-Mode Identity, VPC Service Controls, MCP Agents-as-Tools and EUR Licensing](images/nubenetes_gcp_gemini_cloud_assist_aiops_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_gcp_gemini_cloud_assist_aiops_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Google Cloud Gemini Cloud Assist\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![GCP Gemini Cloud Assist: Investigations, Security, MCP and FinOps (€) — NotebookLM Deep Dive Podcast Cover by Nubenetes](images/nubenetes_gcp_gemini_cloud_assist_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=xmUdNdx7shk&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 26-Min GCP Gemini Cloud Assist Deep Dive Podcast on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the **26-Min Podcast (EN)** · [**FinOps Podcast (EN)** ↗](https://www.youtube.com/watch?v=ir9im99R2jo&list=PLBMAtCXWYfZA) · [**FinOps Podcast (ES)** ↗](https://www.youtube.com/watch?v=xnz2VhkXTPg&list=PLB-3xSV3dAoU) · 📺 [**30-Part Video Masterclass** ↗](https://www.youtube.com/playlist?list=PLfkep3Pg5NfA) · 🎥 [**Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Source-Linked Investigations &amp; Proactive Agents ([Investigations](https://docs.cloud.google.com/cloud-assist/investigations), [Proactive Cost Optimization](https://docs.cloud.google.com/cloud-assist/proactive-cost-optimization))**\n"
            "    - Correlates Logging, Monitoring, Trace, and Cloud Asset Inventory into fact-checkable **Observations** with Support handoffs, while Proactive Mode watches alerts and Cloud Billing anomalies (`1×/day/project`) surfacing fixes in Cloud Hub Optimization.\n"
            "2. **Two-Mode Identity, VPC-SC &amp; MCP Agents-as-Tools ([Agent Identity](https://docs.cloud.google.com/cloud-assist/proactive-agents-concepts), [MCP](https://docs.cloud.google.com/cloud-assist/configure-mcp), [Audit Logs](https://docs.cloud.google.com/cloud-assist/audit-logging))**\n"
            "    - Separates interactive **End-User Identity** (personal IAM + explicit mutation consent) from dedicated **Agent Identity** service accounts, runs inside **VPC Service Controls** (Aug 4, 2026), and exposes `ask_cloud_assist`, `design_infra`, and `investigate_issue` to Antigravity, Gemini CLI, and Cursor.\n"
            "3. **Gating &amp; FinOps Pitfall ([Pricing](https://cloud.google.com/products/gemini/pricing), [Eventarc Tasks](https://docs.cloud.google.com/cloud-assist/proactive-agents-tasks))**: Confirm **Google Cloud Premium Support** eligibility before planning Investigations or Proactive Mode (gated since Apr 10, 2026), filter Eventarc triggers specifically on cost-investigation completions before calling Cloud Run functions, and budget Enterprise seats (`€41.40–€49.68/user/mo`) separately from Support.\n\n"
            "👉 [**Explore the full Gemini Cloud Assist blueprint, gcloud IAM &amp; multi-cloud table in Monitoring →**](monitoring.md#architectural-blueprint-google-cloud-gemini-cloud-assist-for-multi-agent-sre-and-proactive-operations) · [📺 **30-Part YouTube Masterclass (PLfkep3Pg5NfA)** ↗](https://www.youtube.com/playlist?list=PLfkep3Pg5NfA) · [🎥 **Nubenetes Video Hub** →](/videos/#enterprise-ai-agents-agentic-sre)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Incident RCA Blueprint: AKS and Istio Upgrade 503 Outage (PDB Drain Deadlocks and Stale Sidecar Routing)\n\n"
            "!!! info \"How Restricted Pod Disruption Budgets + Istio Revision Skew (asm-1-27 → asm-1-29) Knocked Out 30+ Microservices\"\n"
            "    During an **[AKS cluster upgrade](https://learn.microsoft.com/en-us/azure/aks/upgrade-aks-cluster)** updating the **[Istio service mesh add-on](https://learn.microsoft.com/en-us/azure/aks/istio-upgrade)** from `asm-1-27` to `asm-1-29`, restrictive **`PodDisruptionBudget` (PDB)** rules stalled node drains (`disruptionsAllowed = 0`) while namespaces and **Kong** gateway pods stayed on the old revision without restarting—leaving sidecars with stale `istiod` xDS routing and causing cluster-wide `503` errors. "
            "Expand below or read the full PDB math matrix and canary upgrade runbook in [Kubernetes Troubleshooting](kubernetes-troubleshooting.md#architectural-blueprint-incident-rca-aks-and-istio-mesh-upgrade-503-outage-pdb-drain-deadlocks-and-revision-skew).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">AKS Upgrade RCA · Istio asm-1-27 → asm-1-29 · PDB Drain Block · Kong Sidecar xDS · Canary Rollback Guard</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_aks_istio_upgrade_pdb_503_outage_rca.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚨 Expand AKS + Istio Upgrade 503 Outage RCA &amp; Canary Recovery Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Incident RCA: How an AKS and Istio Mesh Upgrade Led to a 503 Outage by Nubenetes](images/nubenetes_aks_istio_upgrade_pdb_503_outage_rca.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_aks_istio_upgrade_pdb_503_outage_rca.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: AKS + Istio Upgrade 503 Outage RCA\" }\n\n"
            "</div>\n\n"
            "1. **Compound Root Cause (`PDB Block` + `Revision Skew` → `Stale Sidecar xDS`)**\n"
            "    - Blocking node evictions prevented graceful pod restarts while control-plane revisions moved forward; **Kong's** un-restarted `asm-1-27` sidecar lost sync with upgraded `istiod`, serving stale endpoint routes (`503`) across `30+` healthy backend services.\n"
            "2. **Fix &amp; Canary Upgrade Sequence ([AKS Istio Upgrade Guide](https://learn.microsoft.com/en-us/azure/aks/istio-upgrade))**\n"
            "    - Adjust PDBs so `disruptionsAllowed >= 1`, run canary revision `asm-1-29` beside `asm-1-27`, relabel namespaces (`istio.io/rev=asm-1-29`), restart Kong &amp; workload deployments, and verify `istioctl proxy-status` = `SYNCED` before retiring the old revision.\n"
            "3. **Production Pitfall to Avoid — Validate PDB Math Before Maintenance**: Rebalancing `maxUnavailable` to `minAvailable` unblocks node drains only when `minAvailable &lt; spec.replicas` (pair `minAvailable: 1` or `maxUnavailable: 1` with `replicas >= 2` and test drains in staging).\n\n"
            "👉 [**Explore the full 4-stage RCA, PDB math table &amp; canary upgrade CLI in Kubernetes Troubleshooting →**](kubernetes-troubleshooting.md#architectural-blueprint-incident-rca-aks-and-istio-mesh-upgrade-503-outage-pdb-drain-deadlocks-and-revision-skew)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cloud Native Chaos Engineering and Resilience Testing: LitmusChaos vs. Chaos Mesh vs. Cloud\n\n"
            "!!! info \"Test Steady-State SLOs, PodDisruptionBudgets and EU DORA Failover Targets With Automated Stop Conditions\"\n"
            "    Pair **[LitmusChaos (`CNCF Incubating`)](https://litmuschaos.io/)** (GitOps/CI workflows + ChaosCenter scorecards) and **[Chaos Mesh (`CNCF Incubating`)](https://chaos-mesh.org/docs/)** (kernel/FUSE Pod, network jitter/partition, DNS, and clock faults) with cloud-layer injectors (**[AWS Fault Injection Service](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** &amp; **[Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)**) behind mandatory **Prometheus / CloudWatch / Azure Monitor auto-abort stop conditions**. "
            "Expand below or read the full resilience playbook in [Chaos Engineering](chaos-engineering.md#architectural-blueprint-cloud-native-chaos-engineering-and-resilience-testing-litmuschaos-vs-chaos-mesh-vs-cloud).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">LitmusChaos (CNCF) · Chaos Mesh (CNCF) · AWS FIS · Azure Chaos Studio · Auto-Abort Probes · EU DORA</span>\n\n"
            "[🧪 Open Full-Page Diagram ↗](images/nubenetes_k8s_chaos_engineering_litmus_vs_chaos_mesh_vs_cloud.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧪 Expand Cloud Native Chaos Engineering &amp; Resilience Testing Blueprint (LitmusChaos vs. Chaos Mesh vs. Cloud)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cloud Native Chaos Engineering and Resilience Testing: LitmusChaos vs. Chaos Mesh vs. AWS FIS and Azure Chaos Studio by Nubenetes](images/nubenetes_k8s_chaos_engineering_litmus_vs_chaos_mesh_vs_cloud.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_k8s_chaos_engineering_litmus_vs_chaos_mesh_vs_cloud.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Cloud Native Chaos Engineering & Resilience Testing\" }\n\n"
            "</div>\n\n"
            "1. **Kubernetes Pod, Kernel &amp; GitOps Faults ([LitmusChaos](https://litmuschaos.io/), [Chaos Mesh](https://chaos-mesh.org/docs/))**\n"
            "    - Validates `PDB`, timeout, and retry behavior under Pod eviction, network partition, DNS blackholes, disk fsync stalls, and clock skew via GitOps-driven probes and resilience scorecards.\n"
            "2. **Cloud Availability Zone &amp; Managed DB Failover ([AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html), [Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview))**\n"
            "    - Exercises real multi-AZ isolation, RDS/Azure SQL failovers, and EBS/Managed Disk detaches that Pod-level chaos tools cannot simulate.\n"
            "3. **Production Pitfall to Avoid**: Never inject faults without an automated `&lt;30s` stop condition wired to PromQL/CloudWatch/Azure Monitor, and pair quarterly Game Days with Velero/VolSync restore proof for **EU DORA** compliance.\n\n"
            "👉 [**Explore the full LitmusChaos vs. Chaos Mesh vs. Cloud Resilience blueprint in Chaos Engineering →**](chaos-engineering.md#architectural-blueprint-cloud-native-chaos-engineering-and-resilience-testing-litmuschaos-vs-chaos-mesh-vs-cloud)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Availability Zone Down Drills on Azure: Infrastructure Resiliency Manager, Fault Injection, Failover and Failback\n\n"
            "!!! info \"Never Trust a Zone-Redundant Design Until You Have Watched It Lose a Zone (GA Since Ignite 2026)\"\n"
            "    **[Azure Infrastructure Resiliency Manager (IRM)](https://learn.microsoft.com/en-us/azure/resiliency/infrastructure-resiliency-manager-overview)** brings managed **[Availability Zone Down Drills](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-about)** across a Service Group: **fault injection → failover → reprotect → reverse failback → reverse reprotect**, complete with built-in faults for VMs, VMSS, AKS node pools, and Azure SQL / PostgreSQL / MySQL Flexible Servers plus live downtime telemetry. "
            "Expand below or read the complete 5-stage drill playbook and provider setup in [Chaos Engineering](chaos-engineering.md#architectural-blueprint-azure-availability-zone-down-drills-with-infrastructure-resiliency-manager).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure IRM (GA) · Zone Down Drills · Chaos Studio · VM / VMSS / AKS / SQL / PG / MySQL · Usage Plan · EU DORA</span>\n\n"
            "[🧪 Open Full-Page Diagram ↗](images/nubenetes_azure_az_down_drill_resiliency_manager.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧪 Expand Azure Availability Zone Down Drills Blueprint (IRM Lifecycle, Built-In Faults &amp; Cost Plan)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Availability Zone Down Drills Architecture Using Infrastructure Resiliency Manager by Nubenetes](images/nubenetes_azure_az_down_drill_resiliency_manager.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_az_down_drill_resiliency_manager.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Availability Zone Down Drills\" }\n\n"
            "</div>\n\n"
            "1. **Managed 5-Stage AZ Loss Lifecycle ([About AZ Down Drills](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-about), [Support Matrix](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-support-matrix))**\n"
            "    - Walks a Service Group through **fault injection → failover → reprotect → reverse failback → reverse reprotect** across VMs, VMSS, AKS node pools, Azure SQL, PostgreSQL/MySQL Flexible Server, and custom Azure Runbooks while timing real downtime.\n"
            "2. **Architect's 3-Step First Drill Playbook ([Execute a Drill](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drill-execute), [Azure Reliability Testing](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test))**\n"
            "    - Pick 1 Service Group with a written hypothesis and named abort authority, run outside production first timing detection/failover/recovery vs baseline, and convert every surprise into a runbook + IaC fix.\n"
            "3. **Production Pitfall &amp; FinOps Cost Gate ([IRM Pricing](https://learn.microsoft.com/en-us/azure/resiliency/infrastructure-resiliency-manager-pricing))**: Baseline posture insights are free, but **Zone Down Drills are a paid capability** requiring a **Usage Plan** on the Service Group — budget recurring Game Days and fix hidden single-zone disks or strict AKS PDBs before prod.\n\n"
            "👉 [**Explore the full Azure IRM 5-stage drill playbook &amp; CLI prerequisites in Chaos Engineering →**](chaos-engineering.md#architectural-blueprint-azure-availability-zone-down-drills-with-infrastructure-resiliency-manager)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## APIs, Messaging, Streaming and Enterprise Integration\n\n"
            "### System Design Blueprint: 8 Architecture Patterns Traced Through One Order\n\n"
            "!!! info \"Start Simple, Scale Deliberately — Layered, Modular Monolith, Microservices, Event-Driven, Serverless, CQRS, Hexagonal and Microkernel\"\n"
            "    Trace the exact same customer order (`Order #7311`) across eight foundational patterns—**[Layered](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/)**, **[Modular Monolith](https://martinfowler.com/bliki/MonolithFirst.html)**, **[Microservices](https://martinfowler.com/articles/microservices.html)**, **Event-Driven**, **Serverless**, **[CQRS + Event Sourcing](https://martinfowler.com/bliki/CQRS.html)**, **[Hexagonal (Ports &amp; Adapters)](https://alistair.cockburn.us/hexagonal-architecture/)**, and **Microkernel**—plus the **Scale Ladder** showing when teams should stay in a Modular Monolith vs. pay the operational cost of distributed services. "
            "Expand below or explore the full 8-pattern trade-off table in [Architecture Foundations](introduction.md#architectural-blueprint-8-software-architecture-patterns-traced-through-one-order).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">8 Architecture Patterns · Modular Monolith · Microservices · Event-Driven · Serverless · CQRS · Hexagonal · Microkernel</span>\n\n"
            "[🧭 Open Full-Page Diagram ↗](images/nubenetes_eight_architecture_patterns_one_order.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧭 Expand 8 Architecture Patterns Traced Through One Order (Scale Ladder &amp; Diagram)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![8 Architecture Patterns Traced Through One Customer Order — Layered, Modular Monolith, Microservices, Event-Driven, Serverless, CQRS, Hexagonal and Microkernel by Nubenetes](images/nubenetes_eight_architecture_patterns_one_order.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_eight_architecture_patterns_one_order.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: 8 Architecture Patterns, One Customer Order\" }\n\n"
            "</div>\n\n"
            "1. **Monolithic to Distributed Progression (`1. Layered` · `2. Modular Monolith` · `3. Microservices`)**\n"
            "    - Move from N-tier CRUD to a **[Modular Monolith](https://martinfowler.com/bliki/MonolithFirst.html)** (recommended Day-0 default: clean module boundaries, single deploy), and adopt **[Microservices](https://martinfowler.com/articles/microservices.html)** only when independent team release cadences or 10× hot-path scaling outweigh network and distributed-data complexity.\n"
            "2. **Async, Event and Serverless Styles (`4. Event-Driven` · `5. Serverless` · `6. CQRS + Event Sourcing`)**\n"
            "    - Use **Event-Driven** fan-out (`OrderPlaced`) for loose coupling, **Serverless** functions (`API` + `Queue`) for spiky burst tasks, and **[CQRS](https://martinfowler.com/bliki/CQRS.html) + [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)** where auditability or read/write separation justifies dual models.\n"
            "3. **Structural Modularity and Composition (`7. Hexagonal` · `8. Microkernel` · `Scale Ladder`)**\n"
            "    - Isolate core domain rules behind **[Hexagonal ports &amp; adapters](https://alistair.cockburn.us/hexagonal-architecture/)** (great inside Modular Monolith modules) or build extensible plug-in cores (**Microkernel**) without prematurely splitting services.\n\n"
            "👉 [**Explore the full 8-pattern matrix &amp; Scale Ladder in Architecture Foundations →**](introduction.md#architectural-blueprint-8-software-architecture-patterns-traced-through-one-order) · [**Compare REST APIs vs. Event-Driven →**](api.md#architectural-blueprint-rest-apis-vs-event-driven-architecture-synchronous-vs-asynchronous) · [✍️ **Hexagonal Architecture (Medium)** ↗](https://medium.com/@sandeepsharmaster/modernize-your-cloud-microservices-apps-hexagonal-architecture-769696494c0)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Architecture Pattern: REST APIs vs. Event-Driven Architecture (Synchronous vs. Asynchronous)\n\n"
            "!!! info \"Good Architecture Combines Both — REST for Direct Responses, Events for Downstream Reactions\"\n"
            "    Not every service needs to know about every other service, and not every operation needs an immediate response. **[REST APIs](https://www.rfc-editor.org/rfc/rfc9110)** ([OpenAPI](https://spec.openapis.org/oas/latest.html)) shine for **immediate request/response**, straightforward contracts, and predictable execution when a caller needs an answer right now; **Event-Driven Architecture** ([AsyncAPI](https://www.asyncapi.com/docs), [CloudEvents](https://cloudevents.io/)) excels at **asynchronous communication**, looser coupling, independent processing, and multi-system fan-out (with explicit engineering for **retries/DLQs, idempotency, ordering, and [OpenTelemetry tracing](https://opentelemetry.io/docs/specs/semconv/messaging/)**). "
            "Expand below or read the full hybrid guide in [APIs with SOAP, REST and gRPC](api.md#architectural-blueprint-rest-apis-vs-event-driven-architecture-synchronous-vs-asynchronous).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">REST APIs · Event-Driven Architecture · Sync vs. Async · OpenAPI · AsyncAPI · CloudEvents</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[⚖️ Open Full-Page Diagram ↗](images/nubenetes_rest_vs_event_driven_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand REST APIs vs. Event-Driven Architecture &amp; Hybrid Order Flow Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![REST APIs vs. Event-Driven Architecture — Synchronous vs. Asynchronous and Hybrid Order Flow by Nubenetes](images/nubenetes_rest_vs_event_driven_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_rest_vs_event_driven_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: REST APIs vs. Event-Driven Architecture\" }\n\n"
            "</div>\n\n"
            "1. **Synchronous REST APIs ([RFC 9110](https://www.rfc-editor.org/rfc/rfc9110), [OpenAPI 3.1](https://spec.openapis.org/oas/latest.html))**\n"
            "    - Deliver immediate request/response, straightforward communication, and predictable execution when callers need instant validation, reads, or command acceptance (e.g., `POST /orders` returning `201 Created`).\n"
            "2. **Asynchronous Event-Driven Architecture &amp; Hybrid Order Flow ([AsyncAPI](https://www.asyncapi.com/docs), [CloudEvents](https://cloudevents.io/), [Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html))**\n"
            "    - Combine synchronous checkout acceptance with asynchronous `OrderPlaced` events on Kafka/RabbitMQ/NATS so confirmation emails, analytics processing, loyalty points, and notifications react independently without blocking the user.\n"
            "3. **Event-Driven Operational Guardrails ([OpenTelemetry Messaging SemConv](https://opentelemetry.io/docs/specs/semconv/messaging/))**\n"
            "    - Account for asynchronous complexity upfront: bounded **retries &amp; Dead-Letter Queues**, **idempotency keys**, **partition ordering**, and end-to-end trace propagation.\n\n"
            "👉 [**Explore the full REST vs. Event-Driven guide in APIs →**](api.md#architectural-blueprint-rest-apis-vs-event-driven-architecture-synchronous-vs-asynchronous) · [**Compare Messaging &amp; Streaming Brokers →**](message-queue.md#architectural-blueprint-apache-kafka-vs-modern-messaging-and-streaming-alternatives)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### API Design Blueprint: REST vs. RESTful (Richardson Maturity Model and HATEOAS)\n\n"
            "!!! info \"REST Is the Architectural Style; RESTful Is an API That Truly Implements It\"\n"
            "    Coined by **[Roy Fielding (2000)](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)** as 6 architectural constraints (not a protocol), true **RESTful** conformance culminates at **[Richardson Maturity Model Level 3](https://martinfowler.com/articles/richardsonMaturityModel.html)** by embedding **HATEOAS** links in responses so servers can evolve URLs without breaking clients. In practice, nearly all everyday \"REST\" APIs stay at **Level 2** (resources + **[HTTP verbs &amp; status codes](https://www.rfc-editor.org/rfc/rfc9110.html)** + **[OpenAPI](https://spec.openapis.org/oas/latest.html)**) for simplicity and speed, reserving Level 3 for long-lived public APIs. "
            "Expand below or inspect the full constraint matrix and JSON comparison in [APIs with SOAP, REST and gRPC](api.md#architectural-blueprint-rest-vs-restful-fielding-constraints-richardson-maturity-model-and-hateoas).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">API Design · Platform Architecture · Fielding 6 Constraints · Richardson Levels 0–3 · Level 2 vs. Level 3 HATEOAS</span>\n\n"
            "[🔌 Open Full-Page Diagram ↗](images/nubenetes_rest_vs_restful_richardson_maturity_model.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔌 Expand REST vs. RESTful (Richardson Maturity Model &amp; HATEOAS) Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![REST vs. RESTful — Fielding's 6 Constraints, Richardson Maturity Model (Levels 0–3), HATEOAS Pros and Cons, and When to Use Each by Nubenetes](images/nubenetes_rest_vs_restful_richardson_maturity_model.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_rest_vs_restful_richardson_maturity_model.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: REST vs. RESTful (Richardson Maturity Model)\" }\n\n"
            "</div>\n\n"
            "1. **REST vs. RESTful &amp; [Fielding's 6 Constraints](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)**\n"
            "    - REST defines 6 constraints (`Client-Server`, `Stateless`, `Cacheable`, `Uniform Interface`, `Layered System`, `Code on Demand*`); an API is strictly **RESTful** when it honors all uniform-interface rules including hypermedia.\n"
            "2. **[Richardson Maturity Model](https://martinfowler.com/articles/richardsonMaturityModel.html) (`Level 0 → Level 3`)**\n"
            "    - Advances from `Level 0` (`POST /api` RPC tunnel) and `Level 1` (resource URIs) to `Level 2` (HTTP verbs + status codes) and `Level 3` (**HATEOAS** response links).\n"
            "3. **Pragmatic Trade-Off: Level 2 vs. Level 3 (`JSON:API` / HAL)**\n"
            "    - Choose **Level 2** for internal microservices, web frontends, and mobile apps (`OpenAPI`-driven); adopt **Level 3 HATEOAS** ([JSON:API](https://jsonapi.org/)) for long-lived public APIs where decoupled URL evolution justifies higher client/server effort.\n\n"
            "👉 [**Explore the full REST vs. RESTful blueprint in APIs →**](api.md#architectural-blueprint-rest-vs-restful-fielding-constraints-richardson-maturity-model-and-hateoas) · [**Compare REST vs. Event-Driven →**](api.md#architectural-blueprint-rest-apis-vs-event-driven-architecture-synchronous-vs-asynchronous)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### API and Serverless Security Blueprint: Mutual TLS (mTLS) Authentication With Azure Functions\n\n"
            "!!! info \"Both Client and Server Exchange Certificates — Require Client Certs and Validate Chain, Thumbprint &amp; Expiry in `.NET`\"\n"
            "    Standard HTTPS authenticates the server only, whereas **[Mutual TLS (`mTLS`, RFC 8446)](https://www.rfc-editor.org/rfc/rfc8446)** verifies **both client and server identities** during the TLS handshake. With **[Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-overview)**, you can enforce **[client certificates (`clientCertMode: Required`)](https://learn.microsoft.com/en-us/azure/app-service/app-service-web-configure-tls-mutual-auth)** (supporting CA-issued or explicitly trusted self-signed certs) and validate **`X-ARR-ClientCert`** in `.NET` to secure trusted app-to-API traffic. "
            "Expand below or inspect the C# validation snippet and multi-cloud parity table in [Serverless Architectures](serverless.md#architectural-blueprint-mutual-tls-mtls-authentication-with-azure-functions-and-cloud-apis).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Mutual TLS (mTLS) · Azure Functions · X-ARR-ClientCert · .NET X509Certificate2 · Self-Signed &amp; Key Vault Rotation</span>\n\n"
            "[🔐 Open Full-Page Diagram ↗](images/nubenetes_mtls_authentication_azure_functions.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔐 Expand Mutual TLS (mTLS) With Azure Functions Blueprint (2-Way Handshake, .NET Validation &amp; Rotation)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![mTLS (Mutual TLS) Authentication With Azure Functions by Nubenetes](images/nubenetes_mtls_authentication_azure_functions.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_mtls_authentication_azure_functions.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: mTLS Authentication With Azure Functions\" }\n\n"
            "</div>\n\n"
            "1. **Two-Way Certificate Handshake (`HTTPS` vs. [`mTLS`](https://www.rfc-editor.org/rfc/rfc8446))**\n"
            "    - Unlike 1-way HTTPS (where only the server presents a certificate), mTLS requires both caller and Azure Functions to exchange and cryptographically verify X.509 certificates before HTTP execution.\n"
            "2. **Azure Functions Enforcement &amp; `.NET` Validation ([TLS Mutual Auth Docs](https://learn.microsoft.com/en-us/azure/app-service/app-service-web-configure-tls-mutual-auth), [Key Vault Certs](https://learn.microsoft.com/en-us/azure/key-vault/certificates/about-certificates))**\n"
            "    - Enable `clientCertEnabled: true` (`clientCertMode: Required`) on the Function App and validate `X-ARR-ClientCert` in `.NET` (`X509Certificate2`) against trusted CAs or pinned self-signed thumbprints.\n"
            "3. **Production Pitfall to Avoid — Validate Beyond Presentation &amp; Plan Overlapping Rotation**: Turning on `Require Client Certificates` only proves *a* cert was sent; always verify issuer chain, thumbprint/SAN allowlists, and expiry in `.NET`/APIM, exempt `/healthz` probes via `clientCertExclusionPaths`, and keep dual thumbprints active across Key Vault rotation windows.\n\n"
            "👉 [**Explore the full Azure Functions mTLS blueprint, .NET validation &amp; multi-cloud parity in Serverless →**](serverless.md#architectural-blueprint-mutual-tls-mtls-authentication-with-azure-functions-and-cloud-apis)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Streaming Blueprint: Modern Apache Kafka 4.x on Kubernetes\n\n"
            "!!! info \"Zero ZooKeeper (KRaft-Only), Tiered Storage, Share Groups (KIP-932) and Real-Time AI Spine\"\n"
            "    Modern **[Apache Kafka 4.x](https://kafka.apache.org/documentation/)** eliminates ZooKeeper via [KRaft](https://kafka.apache.org/documentation/#kraft), offloads cold segments to S3/GCS/Blob with [Tiered Storage](https://kafka.apache.org/documentation/#tiered_storage), adds queue-style **[Share Groups (KIP-932)](https://cwiki.apache.org/confluence/display/KAFKA/KIP-932%3A+Queues+for+Kafka)**, and runs declaratively on [Kubernetes](https://kubernetes.io/docs/home/) via [Strimzi](https://strimzi.io/documentation/) alongside [Cruise Control](https://github.com/linkedin/cruise-control), [Debezium CDC](https://debezium.io/documentation/), [Apicurio Registry](https://www.apicur.io/registry/), [CloudEvents](https://cloudevents.io/), and [Apache Flink](https://nightlies.apache.org/flink/flink-docs-stable/). "
            "Expand below or read the full guide in [Message Queue and Streaming](message-queue.md#architectural-blueprint-modern-apache-kafka-4x-on-kubernetes).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Kafka 4.x · KRaft · Tiered Storage · Strimzi · Debezium &amp; Flink · AI Backbone</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_kafka_4x_kubernetes_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🌊 Expand Modern Apache Kafka 4.x on Kubernetes Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Modern Apache Kafka 4.x on Kubernetes Architecture by Nubenetes](images/nubenetes_kafka_4x_kubernetes_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kafka_4x_kubernetes_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **KRaft-Only Core &amp; Tiered Object Storage ([Kafka Docs](https://kafka.apache.org/documentation/), [KRaft](https://kafka.apache.org/documentation/#kraft), [Tiered Storage](https://kafka.apache.org/documentation/#tiered_storage))**\n"
            "    - Native Raft metadata quorum removes ZooKeeper operational complexity while [Tiered Storage](https://kafka.apache.org/documentation/#tiered_storage) bounds local NVMe costs by offloading older log segments to S3, GCS, or Azure Blob.\n"
            "2. **Kubernetes-Native Strimzi, CDC &amp; Flink ([Strimzi](https://strimzi.io/documentation/), [Cruise Control](https://github.com/linkedin/cruise-control), [Debezium](https://debezium.io/documentation/), [Apicurio](https://www.apicur.io/registry/), [Flink](https://nightlies.apache.org/flink/flink-docs-stable/))**\n"
            "    - Declarative `KafkaNodePool` GitOps CRDs, automated mTLS certificates, [Cruise Control](https://github.com/linkedin/cruise-control) partition rebalancing, and stateful event-time processing pipelines landing into [Apache Iceberg](https://iceberg.apache.org/docs/latest/) lakehouse tables.\n"
            "3. **Queues for Kafka &amp; AI Agent Async Backbone ([CloudEvents](https://cloudevents.io/), [KIP-932](https://cwiki.apache.org/confluence/display/KAFKA/KIP-932%3A+Queues+for+Kafka), [KEDA](https://keda.sh/docs/latest/), [OpenTelemetry](https://opentelemetry.io/docs/))**\n"
            "    - [Share Groups](https://cwiki.apache.org/confluence/display/KAFKA/KIP-932%3A+Queues+for+Kafka) bridge pub/sub streaming with [KEDA](https://keda.sh/docs/latest/)-autoscaled worker queues while real-time CDC feeds live RAG vector indexes and [OpenTelemetry](https://opentelemetry.io/docs/) SLO dashboards.\n\n"
            "👉 [**Explore the full Modern Kafka 4.x blueprint in Message Queue and Streaming →**](message-queue.md#architectural-blueprint-modern-apache-kafka-4x-on-kubernetes)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Architecture Comparison: Apache Kafka vs. Modern Streaming Alternatives\n\n"
            "!!! info \"Choose by Delivery Pattern, Not Popularity — External Brokers (Kafka, RabbitMQ, SQS, Pulsar, NATS, Redis Streams) vs. Stateful CSP Event-Pushing Services\"\n"
            "    Compare **[Apache Kafka 4.x](https://kafka.apache.org/documentation/#log)** (`partitioned replay log`) vs. **[RabbitMQ](https://www.rabbitmq.com/docs/queues)** (`exchange-to-queue routing`), **[Amazon SQS](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html)** (`zero-ops serverless queue`), **[Apache Pulsar](https://pulsar.apache.org/docs/)** (`split brokers + BookKeeper geo-replication`), **[NATS JetStream](https://docs.nats.io/nats-concepts/jetstream)** (`sub-ms Go messaging`), **[Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/)** (`in-memory consumer groups`), **[Redpanda](https://docs.redpanda.com/current/home/)**, and Diskless S3 (**[WarpStream](https://docs.warpstream.com/)**, **[AutoMQ](https://docs.automq.com/)**). For interactive sub-millisecond systems that avoid external HTTP queues and Kafka Actor-style overhead, evaluate **Distributed Stateful Event-Pushing Services** (**[WebSocket](https://www.rfc-editor.org/rfc/rfc6455)** / **[QUIC](https://www.rfc-editor.org/rfc/rfc9000)** / **[MQTT](https://mqtt.org/)**) with in-process **Hash Tables** (across I/O-Event, CPU-Task, and Thread workers) and linear **[CSP Coroutines](https://go.dev/doc/effective_go#concurrency)**. "
            "Expand below or read the full comparison matrix in [Message Queue and Streaming](message-queue.md#architectural-blueprint-apache-kafka-vs-modern-messaging-and-streaming-alternatives).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">6 Brokers by Delivery Pattern (Kafka · RabbitMQ · SQS · Pulsar · NATS · Redis Streams) · Stateful WS/QUIC/MQTT + CSP Coroutines</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[⚖️ Diagram 1: Streams vs. Queues ↗](images/nubenetes_kafka_vs_rabbitmq_queue_vs_log.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🧭 Diagram 2: 6 Brokers &amp; Stateful CSP Push ↗](images/nubenetes_six_message_brokers_and_stateful_csp_push.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🔍 Diagram 3: 6-Engine Matrix ↗](images/nubenetes_kafka_vs_alternatives_matrix.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚖️ Expand Apache Kafka vs. 6 Brokers, Delivery Patterns &amp; Stateful CSP Push (3 Companion Diagrams)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kafka vs. RabbitMQ — Event Streams (Distributed Log) vs. Message Delivery (Smart Queue) Message Lifecycles by Nubenetes](images/nubenetes_kafka_vs_rabbitmq_queue_vs_log.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kafka_vs_rabbitmq_queue_vs_log.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 1: Kafka vs. RabbitMQ (Event Streams vs. Message Delivery)\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kafka Isn't Always the Right Answer — 6 Message Brokers by Delivery Pattern and Stateful Event-Pushing CSP Coroutines by Nubenetes](images/nubenetes_six_message_brokers_and_stateful_csp_push.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_six_message_brokers_and_stateful_csp_push.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 2: 6 Message Brokers and Stateful CSP Event-Pushing\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Apache Kafka vs. Modern Event Streaming and Messaging Alternatives by Nubenetes](images/nubenetes_kafka_vs_alternatives_matrix.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kafka_vs_alternatives_matrix.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 3: 6-Archetype Streaming Alternatives Matrix\" }\n\n"
            "</div>\n\n"
            "1. **6 Brokers Narrowed by Delivery Pattern ([Kafka](https://kafka.apache.org/documentation/), [RabbitMQ](https://www.rabbitmq.com/docs), [Amazon SQS](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html), [Pulsar](https://pulsar.apache.org/docs/), [NATS](https://docs.nats.io/nats-concepts/jetstream), [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/))**\n"
            "    - Need multi-consumer **replay**? Pick **Kafka** or **Pulsar** (geo-replicated split storage). Need **smart routing** or DLX queues? Pick **RabbitMQ**. Want **zero brokers to run**? Pick **Amazon SQS**. Need lightweight low-latency buses? Pick **NATS JetStream** or **Redis Streams** (when already running Redis).\n"
            "2. **Beyond External Brokers: Distributed Stateful Event-Pushing ([WebSocket](https://www.rfc-editor.org/rfc/rfc6455) / [QUIC](https://www.rfc-editor.org/rfc/rfc9000) / [MQTT](https://mqtt.org/)) + [CSP Coroutines](https://go.dev/doc/effective_go#concurrency)**\n"
            "    - For sub-millisecond interactive push, stateful services maintain ultra-fast **global/sharded Hash Tables** across **I/O-Event Workers**, **CPU-Task Workers**, and **Thread Workers** coordinated by linear **CSP Coroutines**—bypassing remote non-interactive HTTP queues and heavyweight external Actor/broker hops.\n"
            "3. **Cloud-Native Variants &amp; Production Guardrail ([Redpanda](https://docs.redpanda.com/current/home/), [WarpStream](https://docs.warpstream.com/), [AutoMQ](https://docs.automq.com/), Cloud PaaS)**\n"
            "    - Use **Redpanda** (C++ zero-JVM) or Diskless S3 engines (`WarpStream`/`AutoMQ`) to cut cross-AZ cloud bills; when using **Stateful CSP Push**, stream async checkpoints onto Kafka/Pulsar whenever audit replay or crash durability across days is required.\n\n"
            "👉 [**Explore the full RabbitMQ vs. Kafka mental model &amp; 6-archetype matrix in Message Queue and Streaming →**](message-queue.md#architectural-blueprint-apache-kafka-vs-modern-messaging-and-streaming-alternatives)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Enterprise Integration Blueprint: Modern TIBCO BWCE on Kubernetes/OpenShift vs. Kafka and Alternatives\n\n"
            "!!! info \"Objective Two-Axis Guide for Banking, Insurance and Omnichannel Retail — Integration Engine (EAI) vs. Event Log\"\n"
            "    **[TIBCO BusinessWorks Container Edition (`BWCE`)](https://docs.tibco.com/products/tibco-activematrix-businessworks-container-edition)** and unified **[TIBCO BusinessWorks 6.12 LTS / 6.13](https://docs.tibco.com/products/tibco-activematrix-businessworks)** now integrate natively with **Kubernetes** and **Red Hat OpenShift** via slimmer [`bwce-docker`](https://github.com/TIBCOSoftware/bwce-docker) OCI images, **[OpenTelemetry](https://opentelemetry.io/docs/)** OTLP traces, **[TIBCO Platform](https://docs.tibco.com/products/tibco-platform)** Data Planes &amp; **MCP Hub**, or pure **[Argo CD](https://argo-cd.readthedocs.io/en/stable/) + [Backstage](https://backstage.io/docs/overview/what-is-backstage/) GitOps** ([`nubenetes/jenkins-without-git-parameter-bwce`](https://github.com/nubenetes/jenkins-without-git-parameter-bwce)). Because **BWCE is an EAI/orchestration engine** while **[Kafka 4.x](https://kafka.apache.org/documentation/)**, **[RabbitMQ](https://www.rabbitmq.com/docs)**, **[Redpanda](https://docs.redpanda.com/current/home/)**, **[NATS](https://docs.nats.io/nats-concepts/jetstream)**, and **[Pulsar](https://pulsar.apache.org/docs/)** are **transport brokers**, evaluate BWCE across both **Transport vs. Mediation** and **Direct Integration Peers** (**[Apache Camel Quarkus](https://camel.apache.org/camel-quarkus/next/)**, **[Temporal](https://docs.temporal.io/)**, **[Quarkus](https://quarkus.io/guides/)/[Spring](https://spring.io/projects/spring-integration)**, **[MuleSoft](https://docs.mulesoft.com/general/)**, **[Azure Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-overview)**). "
            "Expand below or read the complete vendor-neutral matrices in [Message Queue and Streaming](message-queue.md#architectural-blueprint-modern-tibco-bwce-on-kubernetes-and-openshift-vs-kafka-and-cloud-native-alternatives).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">TIBCO BWCE 6.12/6.13 · OpenShift GitOps · BWCE vs. Kafka · Camel Quarkus · Temporal · MCP Hub</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🏦 Diagram 1: BWCE vs. Kafka ↗](images/nubenetes_tibco_bwce_vs_kafka_kubernetes_openshift.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🧭 Diagram 2: Two-Axis Alternatives Matrix ↗](images/nubenetes_tibco_bwce_vs_messaging_and_integration_alternatives.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏦 Expand Modern TIBCO BWCE on Kubernetes/OpenShift vs. Kafka, Brokers &amp; Cloud-Native Integration Peers (2 Companion Diagrams)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Modern TIBCO BWCE on Kubernetes and OpenShift vs. Apache Kafka 4.x by Nubenetes](images/nubenetes_tibco_bwce_vs_kafka_kubernetes_openshift.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_tibco_bwce_vs_kafka_kubernetes_openshift.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 1: Modern TIBCO BWCE vs. Apache Kafka 4.x\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![TIBCO BWCE vs. Streaming Alternatives and Cloud-Native Integration Peers by Nubenetes](images/nubenetes_tibco_bwce_vs_messaging_and_integration_alternatives.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_tibco_bwce_vs_messaging_and_integration_alternatives.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 2: TIBCO BWCE Two-Axis Alternatives Matrix\" }\n\n"
            "</div>\n\n"
            "1. **Cloud-Native BWCE on Kubernetes &amp; OpenShift ([BW 6.12 LTS / 6.13](https://docs.tibco.com/products/tibco-activematrix-businessworks), [`bwce-docker`](https://github.com/TIBCOSoftware/bwce-docker), [TIBCO Platform](https://docs.tibco.com/products/tibco-platform))**\n"
            "    - Combines slimmer Java 17+ OCI images, native **[OpenTelemetry](https://opentelemetry.io/docs/)** (`bw.engine.opentelemetry.enable=true`), and `bw5ToCE` migration with either vendor Data Planes or pure OpenShift `4.20+` GitOps (**[`nubenetes/jenkins-without-git-parameter-bwce`](https://github.com/nubenetes/jenkins-without-git-parameter-bwce)**, **[`jenkins-git-parameter-bwce`](https://github.com/nubenetes/jenkins-git-parameter-bwce)**, **[`global-vars`](https://github.com/nubenetes/jenkins-git-parameter-bwce-global-vars)**).\n"
            "2. **Objective Split: [TIBCO BWCE](https://docs.tibco.com/products/tibco-activematrix-businessworks-container-edition) (EAI Mediator) vs. [Apache Kafka 4.x](https://kafka.apache.org/documentation/) (Event Log) — and Hybrid Synergy**\n"
            "    - Choose **BWCE** for SAP/Mainframe/SWIFT/EDI/SOAP mediation and protecting 500+ audited BW flows; choose **Kafka + code** for multi-TB replay, high-volume fan-out, and AI-coded microservices; **combine both** ([BW Kafka Plug-in](https://docs.tibco.com/products/tibco-activematrix-businessworks-plug-in-for-apache-kafka)) so BWCE adapts legacy cores into clean Kafka streams.\n"
            "3. **Two-Axis Comparison vs. Brokers &amp; Direct EAI Peers ([Camel Quarkus](https://camel.apache.org/camel-quarkus/next/), [Temporal](https://docs.temporal.io/), [RabbitMQ](https://www.rabbitmq.com/docs), [NATS](https://docs.nats.io/nats-concepts/jetstream))**\n"
            "    - **Axis A (Brokers)**: RabbitMQ/[EMS](https://docs.tibco.com/products/tibco-enterprise-message-service), Redpanda, WarpStream, NATS, and Pulsar handle message transport underneath or beside EAI; **Axis B (True EAI/Workflow Peers)**: **Apache Camel Quarkus** leads OSS license-exit (`€0`, 300+ EIPs), **Temporal** leads code-first durable sagas, and **MuleSoft / Logic Apps** lead SaaS iPaaS.\n"
            "4. **Agentic AI &amp; [MCP](https://modelcontextprotocol.io/introduction) Positioning**\n"
            "    - Regulated enterprises expose audited BWCE banking/ERP flows as **governed MCP tools** (via TIBCO Platform MCP Hub or MCP gateways) for safe transactional actions, while **Kafka 4.x** streams live CDC into RAG vector indexes and async multi-agent backbones.\n\n"
            "👉 [**Explore the full vendor-neutral TIBCO BWCE vs. Kafka, Brokers &amp; Camel/Temporal matrices in Message Queue and Streaming →**](message-queue.md#architectural-blueprint-modern-tibco-bwce-on-kubernetes-and-openshift-vs-kafka-and-cloud-native-alternatives)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### System Design Blueprint: Notification System at Scale (Event-Driven Multi-Channel Delivery)\n\n"
            "!!! info \"Delivering Notifications Reliably at Scale — Beyond a Queue and an Email Service\"\n"
            "    A production notification platform requires reliable event ingestion (`User Actions`, `Business Events`, `Scheduled Jobs`, `CRM/ERP`), **[Kafka](https://kafka.apache.org/documentation/) / [RabbitMQ](https://www.rabbitmq.com/docs) / [Azure Service Bus](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview)** buffering, a **Preferences Service** (opt-in/out, frequency caps, categories), **horizontally scalable channel workers** (**[KEDA](https://keda.sh/docs/latest/)** over isolated `Email`, `SMS`, `Push` [FCM](https://firebase.google.com/docs/cloud-messaging)/[APNs](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns), and `WhatsApp` queues), a **Notification DB** tracking delivery attempts &amp; idempotency keys, and **exponential-backoff retries (`1m → 5m → 15m`) + [Dead-Letter Queues (`DLQ`)](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-dead-letter-queues)**. "
            "Expand below or read the full 6-layer matrix in [Message Queue and Streaming](message-queue.md#architectural-blueprint-notification-system-at-scale-event-driven-multi-channel-delivery).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">System Design · Kafka / RabbitMQ / Service Bus · Preferences · KEDA Workers · Email / SMS / Push · Retries &amp; DLQ</span>\n\n"
            "[🔔 Open Full-Page Diagram ↗](images/nubenetes_notification_system_at_scale.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔔 Expand Notification System at Scale (Event-Driven Multi-Channel Delivery) Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Notification System at Scale — Event-Driven Multi-Channel Delivery Architecture by Nubenetes](images/nubenetes_notification_system_at_scale.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_notification_system_at_scale.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Notification System at Scale\" }\n\n"
            "</div>\n\n"
            "1. **Ingestion, Event Bus &amp; Preference-Aware Routing ([Kafka](https://kafka.apache.org/documentation/), [RabbitMQ](https://www.rabbitmq.com/docs), [Azure Service Bus](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview))**\n"
            "    - Ingests API/event payloads into durable topics or queues while a Router checks the **Preferences Service** (opt-in/out, max/day frequency limits, category rules) before fanning out.\n"
            "2. **Horizontally Scalable Channel Workers ([KEDA](https://keda.sh/docs/latest/), [Amazon SES](https://docs.aws.amazon.com/ses/latest/dg/Welcome.html), [FCM](https://firebase.google.com/docs/cloud-messaging), [APNs](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns))**\n"
            "    - Isolates `Email Queue`, `SMS Queue`, and `Push Queue` so slow downstream gateways never block high-priority Push or OTP delivery.\n"
            "3. **Idempotency, Backoff Retries &amp; Dead-Letter Recovery ([RabbitMQ DLX](https://www.rabbitmq.com/docs/dlx), [Service Bus DLQ](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-dead-letter-queues))**\n"
            "    - Tracks logs, outcomes, audit trails, and idempotency keys in the **Notification DB**, applies exponential backoff (`1m → 5m → 15m`) to transient faults, and isolates hard failures into a **DLQ** for triage and replay.\n\n"
            "👉 [**Explore the full Notification System at Scale blueprint in Message Queue and Streaming →**](message-queue.md#architectural-blueprint-notification-system-at-scale-event-driven-multi-channel-delivery)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Messaging Pattern Blueprint: Handling Large Payloads With the Service Bus Claim-Check Pattern\n\n"
            "!!! info \"Decouple 25 MB Payloads Into Private Blob Storage — Route Only `< 5 KB` Pointer Metadata Through Service Bus\"\n"
            "    Even when **[Azure Service Bus Premium](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-premium-messaging)** permits messages up to `100 MB` (`256 KB` on Standard), sending heavy JSON/XML files through queues inflates broker memory pressure, latency, and Dead-Letter Queue (`DLQ`) replay risk. Using the **[Claim-Check Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/claim-check)**, producers store heavy payloads in **[Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction)** behind a **[Private Endpoint](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview)** and publish `< 5 KB` pointer messages (`blobUri`, `correlationId`, `sha256Checksum`) for **[Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-service-bus)** or **[Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-overview)** to claim on demand. "
            "Expand below or read the full thresholds and multi-cloud matrix in [Message Queue and Streaming](message-queue.md#architectural-blueprint-handling-large-payloads-with-the-service-bus-claim-check-pattern).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure Service Bus · Claim-Check Pattern · Blob Private Endpoint · &lt; 5 KB Pointer · Lifecycle TTL · Multi-Cloud</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_service_bus_claim_check_pattern.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📦 Expand Azure Service Bus Claim-Check Pattern Diagram &amp; Threshold Guide</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure Service Bus Claim-Check Pattern — Decoupling Large Payloads From the Messaging Broker by Nubenetes](images/nubenetes_azure_service_bus_claim_check_pattern.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_service_bus_claim_check_pattern.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure Service Bus Claim-Check Pattern\" }\n\n"
            "</div>\n\n"
            "1. **Store Heavy Payloads in Private Blob Storage ([Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/storage-blobs-introduction), [Private Endpoint](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview))**\n"
            "    - Trigger Claim-Check cleanly once payloads cross `256 KB – 1 MB` (`25 MB` JSON/XML documents live in Blob Storage behind `publicNetworkAccess: Disabled`, never saturating Service Bus memory).\n"
            "2. **Publish `&lt; 5 KB` Pointer Metadata &amp; Safeguard Auth ([Claim-Check Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/claim-check), [Service Bus Quotas](https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-quotas))**\n"
            "    - Send only `blobUri`, `correlationId`, and `sha256Checksum` through Service Bus; authenticate consumers via **Entra Managed Identity** instead of static SAS tokens inside queue/DLQ payloads.\n"
            "3. **On-Demand Consumer Retrieval, Lifecycle Cleanup &amp; Multi-Cloud ([Blob Lifecycle](https://learn.microsoft.com/en-us/azure/storage/blobs/lifecycle-management-overview), [AWS SQS+S3](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-s3-messages.html), [GCP Pub/Sub](https://cloud.google.com/pubsub/docs/overview))**\n"
            "    - Consumers process and delete/archive claimed blobs backed by automated Blob Lifecycle TTL rules—matching `SQS + S3` on AWS, `Pub/Sub + GCS` on GCP, and `Kafka/RabbitMQ + Rook-Ceph RGW` on Kubernetes.\n\n"
            "👉 [**Explore the full Claim-Check JSON envelope &amp; multi-cloud threshold matrix in Message Queue →**](message-queue.md#architectural-blueprint-handling-large-payloads-with-the-service-bus-claim-check-pattern)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Streaming Blueprint: Change Data Capture (CDC) — Database Logs as Real-Time Events\n\n"
            "!!! info \"Turning Your Database from a Passive Store into an Event Source — Zero Application-Code Changes\"\n"
            "    Instead of nightly batch jobs, full table reloads, or repetitive database polling, **Change Data Capture (CDC)** reads `INSERT`, `UPDATE`, and `DELETE` changes directly from ordered transaction logs (**[PostgreSQL WAL](https://www.postgresql.org/docs/current/logicaldecoding.html)** / MySQL `binlog`) via **[Debezium](https://debezium.io/documentation/reference/stable/architecture.html)**, **[AWS DMS](https://docs.aws.amazon.com/dms/latest/userguide/Welcome.html)**, or **[Fivetran](https://fivetran.com/docs/core-concepts/architecture)** and streams them over **[Apache Kafka](https://kafka.apache.org/documentation/)** to **[Elasticsearch](https://www.elastic.co/docs/)** / **[OpenSearch](https://opensearch.org/docs/latest/)**, **[Redis](https://redis.io/docs/latest/)**, **Microservices** (**[Outbox Pattern](https://microservices.io/patterns/data/transactional-outbox.html)**), and **[Apache Iceberg](https://iceberg.apache.org/docs/latest/)** lakehouses — also powering **[Strangler Fig](https://martinfowler.com/bliki/StranglerFigApplication.html)** zero-downtime migrations. "
            "Expand below or read the complete capture-method matrix and tooling comparison in [Databases on Kubernetes and Database DevOps](databases.md#architectural-blueprint-change-data-capture-cdc-from-database-log-to-real-time-event-stream).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">CDC · Source WAL / Binlog · Debezium / DMS / Fivetran · Kafka Transport · Search / Redis / Outbox / Iceberg</span>\n\n"
            "[🔄 Open Full-Page Diagram ↗](images/nubenetes_change_data_capture_cdc_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔄 Expand Change Data Capture (CDC) Architecture, 4 Capture Methods &amp; 6 Use Cases Diagram</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Change Data Capture (CDC) — 4-Part Architecture, Capture Mechanisms, and 6 High-ROI Use Cases by Nubenetes](images/nubenetes_change_data_capture_cdc_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_change_data_capture_cdc_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Change Data Capture (CDC) Architecture\" }\n\n"
            "</div>\n\n"
            "1. **4-Part CDC Pipeline (`Source` → `Connector` → `Transport` → `Target`)**\n"
            "    - OLTP writes commit into **[PostgreSQL WAL](https://www.postgresql.org/docs/current/logicaldecoding.html)** / MySQL binlog, **[Debezium](https://debezium.io/documentation/reference/stable/architecture.html)** serializes row events into **[Apache Kafka](https://kafka.apache.org/documentation/)**, and downstream consumers update independently.\n"
            "2. **4 Ways to Capture Changes (`Log-Based` Default)**\n"
            "    - Prefer **Log-Based CDC** (lowest source overhead, captures hard `DELETE`s in commit order) over **Trigger-Based** (write latency), **Polling** (read load, misses deletes), and **Timestamp-Based** (requires soft deletes).\n"
            "3. **6 High-ROI Production Use Cases**\n"
            "    - Incremental analytics &amp; **[Iceberg](https://iceberg.apache.org/docs/latest/)** lakehouses, event-driven microservices with the **[Transactional Outbox](https://microservices.io/patterns/data/transactional-outbox.html)**, **[OpenSearch](https://opensearch.org/docs/latest/)** sync, **[Redis](https://redis.io/docs/latest/)** cache invalidation, **[Strangler Fig](https://martinfowler.com/bliki/StranglerFigApplication.html)** migrations, and continuous audit trails.\n\n"
            "👉 [**Explore the full Change Data Capture (CDC) blueprint in Databases on Kubernetes and Database DevOps →**](databases.md#architectural-blueprint-change-data-capture-cdc-from-database-log-to-real-time-event-stream)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Databases on Kubernetes vs. Managed DBaaS: CloudNativePG (CNCF Incubating) vs. RDS, Cloud SQL and Azure Flexible Server\n\n"
            "!!! info \"Avoid the 9x Storage Double-Replication Trap: Pair CloudNativePG With LocalPV NVMe and Continuous WAL/PITR\"\n"
            "    Compare **[CloudNativePG (`CNCF Incubating`)](https://www.cncf.io/projects/cloudnativepg/)** ([docs](https://cloudnative-pg.io/documentation/current/)) — running declarative Primary + Streaming Replicas on fast `OpenEBS LocalPV` NVMe with continuous `Barman` WAL archiving/`PITR` to object storage — against managed hyperscaler **DBaaS** (`AWS RDS/Aurora`, `GCP Cloud SQL/AlloyDB`, `Azure Flexible Server`) connected over Private Endpoints (`PrivateLink`/`PSC`). "
            "Expand below or read the full hybrid TCO decision matrix in [Databases](databases.md#architectural-blueprint-databases-on-kubernetes-cloudnativepg-vs-managed-cloud-dbaas).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">CloudNativePG (CNCF Incubating) · LocalPV NVMe · WAL/PITR · RDS / Cloud SQL / Azure Flexible</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_cloudnativepg_vs_managed_dbaas.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🐘 Expand Databases on Kubernetes (CloudNativePG) vs. Managed Cloud DBaaS Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Databases on Kubernetes (CloudNativePG) vs. Managed Cloud DBaaS by Nubenetes](images/nubenetes_cloudnativepg_vs_managed_dbaas.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_cloudnativepg_vs_managed_dbaas.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: CloudNativePG vs Managed Cloud DBaaS\" }\n\n"
            "</div>\n\n"
            "1. **CloudNativePG on K8s**: Zero vendor lock-in, instant GitOps preview clones, continuous WAL/PITR to S3/GCS/Blob, and **30–60% FinOps savings** on dense microservice fleets (`OpenEBS LocalPV` avoids Ceph/Longhorn double replication).\n"
            "2. **Managed Cloud DBaaS &amp; Hybrid Rule**: Keep Tier-0 ledgers on RDS/Cloud SQL/Azure Flexible behind Private Endpoints when SLA offload beats portability, while consolidating dev, RAG (`pgvector`), and internal app DBs on **[CloudNativePG](https://cloudnative-pg.io/documentation/current/)**.\n"
            "3. **Production Pitfall to Avoid**: Never skip quarterly WAL/PITR restore drills or pair CloudNativePG with `PodDisruptionBudget`-unaware node drains—verify both failover timing and `LocalPV` backup object locks before production cutover.\n\n"
            "👉 [**Explore the full CloudNativePG vs. Managed DBaaS matrix in Databases →**](databases.md#architectural-blueprint-databases-on-kubernetes-cloudnativepg-vs-managed-cloud-dbaas)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Azure HorizonDB for Agentic AI and Hybrid RAG: Unified PostgreSQL 17, DiskANN, BM25, Apache AGE Graph and Keyless AI Model Management\n\n"
            "!!! info \"One Managed PostgreSQL 17 Platform for OLTP, DiskANN Vector Search, BM25, Apache AGE Graph and Keyless AI Pipelines\"\n"
            "    **[Azure HorizonDB](https://learn.microsoft.com/en-us/azure/horizondb/overview/overview)** eliminates separate vector databases and sync ETL for transactional + agentic AI workloads by combining disaggregated PostgreSQL 17 storage/compute with **[DiskANN](https://learn.microsoft.com/en-us/azure/horizondb/ai/vector-index-diskann)** vector search, **[`pg_textsearch`](https://learn.microsoft.com/en-us/azure/horizondb/ai/full-text-search)** BM25, **[Apache AGE](https://learn.microsoft.com/en-us/azure/horizondb/graph/age-overview)** graphs, **`pg_durable`** AI pipelines, and keyless **[AI Model Management (`AIMM`)](https://learn.microsoft.com/en-us/azure/horizondb/ai/ai-model-management)** (`text-embedding-3-small`, `Cohere-rerank-v4.0-fast`, `gpt-5.4`). "
            "Expand below or read the complete 9-step workflow, SQL snippet, and governance matrix in [Databases](databases.md#architectural-blueprint-azure-horizondb-for-agentic-ai-and-hybrid-rag-unified-postgresql-17-diskann-bm25-apache-age-graph-and-keyless-ai-model-management).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Azure HorizonDB · PostgreSQL 17 · DiskANN + BM25 · Cohere Rerank v4.0 · GPT-5.4 · Apache AGE Graph · Keyless AI Model Mgmt · Foundry Hosted Agents · Private Link</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_azure_horizondb_agentic_rag_postgres_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 HorizonDB Overview ↗](https://learn.microsoft.com/en-us/azure/horizondb/overview/overview){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🤖 AI Model Management ↗](https://learn.microsoft.com/en-us/azure/horizondb/ai/ai-model-management){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🐘 Expand Azure HorizonDB Agentic Architecture: PostgreSQL 17, DiskANN, BM25, Apache AGE &amp; Keyless AIMM</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Azure HorizonDB Agentic Architecture — Unified PostgreSQL 17, Hybrid DiskANN + BM25, Apache AGE Graph and Keyless AI Model Management by Nubenetes](images/nubenetes_azure_horizondb_agentic_rag_postgres_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_azure_horizondb_agentic_rag_postgres_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Azure HorizonDB Agentic Architecture\" }\n\n"
            "</div>\n\n"
            "1. **Single-Engine OLTP + Hybrid RAG + GraphRAG + Durable AI Pipelines (`Steps 1–9`)**\n"
            "    - Unites ACID transactional tables, **`DiskANN`** vector indexing (advanced filtering), **`pg_textsearch` BM25**, **`B-tree`**, and **[Apache AGE](https://learn.microsoft.com/en-us/azure/horizondb/graph/age-overview)** graphs inside one PostgreSQL 17 cluster — an **`on_change` + `pg_durable`** pipeline automatically extracts fields (`gpt-5.4`) and embeds `1536`-d vectors (`text-embedding-3-small`), while `ai.rank` reorders the fused top-30 via **`Cohere-rerank-v4.0-fast`**.\n"
            "2. **Keyless Entra Security &amp; Three Least-Privilege `SECURITY DEFINER` Roles**\n"
            "    - Separates **`agent_read`** (isolated read pool **`pe-hdb-ro`**), **`agent_propose`** (stages one pending proposal only — zero raw ledger writes), and **`api_writer`** (**`pe-hdb-rw`**, commits `approve_and_reserve` + `audit_log` atomically only after human PKCE sign-off); keeps multi-turn agent reasoning on an external **[Foundry Hosted Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)** `gpt-5.4` deployment.\n"
            "3. **Production Pitfall &amp; Selection Rule**: Scope AIMM cleanly inside `database postgres` (check official [limits](https://learn.microsoft.com/en-us/azure/horizondb/overview/limits-in-azure-horizondb)), never skip `pe-hdb-ro` read-pool isolation, keep **Azure AI Search (`Foundry IQ`)** for heterogeneous SharePoint/OneLake doc ACL trimming, and use **[CloudNativePG](https://cloudnative-pg.io/documentation/current/)** when sovereign/multi-cloud Kubernetes portability wins.\n\n"
            "👉 [**Explore the full 9-step workflow, SQL reference &amp; comparison matrix in Databases →**](databases.md#architectural-blueprint-azure-horizondb-for-agentic-ai-and-hybrid-rag-unified-postgresql-17-diskann-bm25-apache-age-graph-and-keyless-ai-model-management)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Cloud Data Platforms and Open Lakehouse Ecosystem: For DevOps, SRE, Kubernetes and AI Architects\n\n"
            "!!! info \"From OLTP Postgres and CDC to Open Table Formats, Managed SaaS Lakehouses and Sovereign Kubernetes OLAP\"\n"
            "    Modern data platforms (**[Databricks](databricks.md)**, **[Snowflake](snowflake.md)**, **[Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview)**, **[BigQuery](https://docs.cloud.google.com/bigquery/docs/introduction)**, **[Redshift/S3 Tables](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html)**) often sit at **#1 or #2 on the cloud bill**, depend on Platform-owned **Terraform, PrivateLink, CMK &amp; SCIM**, and power **governed MCP semantic layers** for AI agents. "
            "Expand below or read the DevOps/SRE analogy bridge, 8-platform matrix, and air-gapped K8s stack in [Cloud Data Platforms and Open Lakehouse](lakehouse-data-platforms.md#architectural-blueprint-cloud-data-platforms-and-open-lakehouse-for-devops-sre-kubernetes-and-ai-architects).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Open Lakehouse · Iceberg &amp; Delta UniForm · Unity &amp; Polaris · Databricks · Snowflake · Fabric · BigQuery · ClickHouse, Trino &amp; Airflow 3</span>\n\n"
            "[🏛️ Open Full-Page Diagram ↗](images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏛️ Expand Cloud Data Platforms &amp; Open Lakehouse Ecosystem Blueprint (8 Platforms + Sovereign K8s)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Cloud Data Platforms and Open Lakehouse Ecosystem Architecture by Nubenetes](images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Cloud Data Platforms and Open Lakehouse\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Cloud Data Platforms, Open Lakehouse & Apache Airflow 3 (2026-2027) — NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_lakehouse_ecosystem_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the Open Lakehouse Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**Podcast (EN)** ↗](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**21-Part Open Lakehouse Playlist (`PLDUUxWPCUnQs`)** ↗](https://www.youtube.com/playlist?list=PLDUUxWPCUnQs)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Plataformas de Datos Cloud, Open Lakehouse y Apache Airflow 3 (ES) — Podcast NotebookLM por Nubenetes](images/nubenetes_lakehouse_ecosystem_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español** ↗](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **DevOps Mental Model (`OLTP → Iceberg/Delta → Catalog → Stateless Compute`)**: Object storage replaces proprietary disk silos, **Apache Iceberg / Delta UniForm** brings ACID + Time Travel to Parquet, **Unity Catalog / Apache Polaris** acts as `etcd`/RBAC, and ephemeral compute suspends to `€0.00`.\n"
            "2. **Cloud SaaS vs. On-Premises Sovereign K8s &amp; OpenShift 5**: Databricks and Snowflake control planes are public-cloud SaaS only; for air-gapped/EU sovereign clusters, run **MinIO/Ceph S3 + Iceberg + Apache Polaris + Trino / ClickHouse Operator / Kubeflow Spark Operator + dbt + Apache Airflow 3 / Dagster** on Kubernetes or **Red Hat OpenShift 5**.\n"
            "3. **Production Pitfall &amp; Multi-IaC / CI/CD Rule**: Lock compute + storage in the same region via PrivateLink, standardize on open Iceberg/UniForm tables, and automate across **Terraform/OpenTofu, Bicep/AVM, Pulumi, or Crossplane** via keyless OIDC pipelines (**GitHub Actions, Azure DevOps, GitLab CI, Jenkins, Argo CD/Flux**).\n\n"
            "👉 [**Explore the full 8-platform comparison matrix in Cloud Data Platforms and Open Lakehouse →**](lakehouse-data-platforms.md#architectural-blueprint-cloud-data-platforms-and-open-lakehouse-for-devops-sre-kubernetes-and-ai-architects)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Databricks Enterprise Reference Architecture: Control vs. Compute Planes, Unity Catalog, Terraform, DABs and Mosaic AI\n\n"
            "!!! info \"Split-Plane Lakehouse: Your Parquet, Delta and Iceberg Data Stays Inside Your Cloud Subscription\"\n"
            "    **[Databricks](https://docs.databricks.com/aws/en/)** runs its managed Control Plane (`UI`, `Unity Catalog`, `Lakeflow`, `AI Gateway`) while keeping your raw storage and optional **Classic Compute** inside your AWS VPC, Azure VNet (**first-party [Azure Databricks](https://learn.microsoft.com/en-us/azure/databricks/introduction/)**), or GCP VPC — plus instant-start **Serverless SQL &amp; Jobs**. "
            "Expand below or inspect the 2-stage Terraform + `databricks.yml` Asset Bundles snippets in [Databricks and Lakehouse Platform](databricks.md#architectural-blueprint-databricks-enterprise-reference-architecture-control-vs-compute-planes-unity-catalog-terraform-dabs-and-mosaic-ai).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Databricks · Unity Catalog · Delta UniForm · 2-Stage Terraform · DABs · AKS/EKS OIDC · Mosaic AI &amp; MLflow 3</span>\n\n"
            "[🧱 Open Full-Page Diagram ↗](images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧱 Expand Databricks Enterprise Reference Architecture Blueprint (Planes, IaC, K8s OIDC &amp; DBU FinOps)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Databricks Enterprise Reference Architecture — Control vs Compute Planes, Unity Catalog, Terraform DABs and Mosaic AI by Nubenetes](images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Databricks Enterprise Reference Architecture\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Databricks Enterprise: Unity Catalog, Terraform, DABs & Mosaic AI — NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_databricks_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the Databricks Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**Podcast (EN)** ↗](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**18-Part Databricks Playlist (`PLSiV_fcUcoHc`)** ↗](https://www.youtube.com/playlist?list=PLSiV_fcUcoHc)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Arquitectura Empresarial de Databricks, Unity Catalog y Mosaic AI (ES) — Podcast NotebookLM por Nubenetes](images/nubenetes_databricks_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español** ↗](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Split-Plane + Unity Catalog (`catalog.schema.table`)**: Keep `No Public IPs` + PrivateLink + CMK in your VPC/VNet, replace legacy `hive_metastore` with **Unity Catalog** (`ABAC`, lineage, Unity Ontology MCP), and turn on **Delta UniForm** for zero-copy Iceberg reads.\n"
            "2. **Multi-IaC + DABs + Multi-CI/CD OIDC**: Separate Stage-1 cloud VPC/Workspace (**Terraform/OpenTofu, Azure Bicep/AVM, or Pulumi**) from Stage-2 Unity Catalog grants; promote Jobs/DLT/Serving via **DABs (`databricks.yml`)** using keyless OIDC across **GitHub Actions, Azure DevOps, GitLab CI, or Jenkins**.\n"
            "3. **DBU FinOps Pitfall (`2–3×` Penalty)**: Never run scheduled prod ETL on All-Purpose interactive clusters — enforce ephemeral **Jobs Compute / Serverless Jobs** (`50–65%` cheaper DBUs), `Liquid Clustering`, and `<= 30 min` auto-terminate policies.\n\n"
            "👉 [**Explore the full Databricks architecture, Terraform &amp; DABs manifests →**](databricks.md#architectural-blueprint-databricks-enterprise-reference-architecture-control-vs-compute-planes-unity-catalog-terraform-dabs-and-mosaic-ai)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Snowflake AI Data Cloud Reference Architecture: 3-Layer Warehouses, Iceberg, SPCS Managed Kubernetes and Cortex AI\n\n"
            "!!! info \"Pure SaaS 3-Layer Simplicity With Open Apache Iceberg, Managed Kubernetes (SPCS) and Governed Cortex AI MCP\"\n"
            "    **[Snowflake](https://docs.snowflake.com/en/user-guide/intro-key-concepts)** decouples centralized storage (native micro-partitions or open **[Apache Iceberg](https://docs.snowflake.com/en/user-guide/tables-iceberg)** + **[Apache Polaris](https://polaris.apache.org/)**) from elastic T-shirt **Virtual Warehouses** (`XS–6XL`) and **Cloud Services / Horizon Catalog** — and adds **[Snowpark Container Services (`SPCS`)](https://docs.snowflake.com/en/developer-guide/snowpark-container-services/overview)** to run OCI Docker &amp; GPU workloads inside Snowflake with zero data egress. "
            "Expand below or inspect the Terraform Resource Monitor + SPCS YAML snippets in [Snowflake AI Data Cloud](snowflake.md#architectural-blueprint-snowflake-enterprise-reference-architecture-shared-data-warehouses-iceberg-snowpark-container-services-terraform-and-cortex-ai).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Snowflake · Virtual Warehouses · Iceberg &amp; Polaris · SPCS (Managed K8s) · Cortex AI &amp; MCP · Terraform &amp; snow CLI</span>\n\n"
            "[❄️ Open Full-Page Diagram ↗](images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">❄️ Expand Snowflake AI Data Cloud Blueprint (3-Layer, SPCS K8s, Cortex MCP &amp; Credit FinOps)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Snowflake AI Data Cloud Reference Architecture — 3-Layer Warehouses, Iceberg, SPCS Managed Kubernetes, Cortex AI and FinOps by Nubenetes](images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Snowflake AI Data Cloud Reference Architecture\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Snowflake AI Data Cloud: Iceberg, SPCS K8s, IaC & Cortex AI — NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_snowflake_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=oxq3T-_cDXA&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the Snowflake Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**Podcast (EN)** ↗](https://www.youtube.com/watch?v=oxq3T-_cDXA&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**18-Part Snowflake Playlist (`PLWWYjsdvUwVE`)** ↗](https://www.youtube.com/playlist?list=PLWWYjsdvUwVE)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Snowflake AI Data Cloud: Iceberg, SPCS Kubernetes, IaC y Cortex AI (ES) — Podcast NotebookLM por Nubenetes](images/nubenetes_snowflake_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=xq0R3D11G4g&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español** ↗](https://www.youtube.com/watch?v=xq0R3D11G4g&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **3-Layer Decoupled SaaS + SPCS Managed K8s**: Isolate ETL, BI, Snowpark, and Cortex compute pools against a single data copy; push OCI images (`FastAPI`, `vLLM`, agents) to **SPCS Compute Pools** with default-deny egress directly beside governed tables.\n"
            "2. **Multi-IaC &amp; Zero-Copy PR CI/CD**: Manage Warehouses, Resource Monitors, and RBAC via **`snowflakedb/snowflake` Terraform/OpenTofu or Pulumi** (OIDC/key-pair auth, zero `ACCOUNTADMIN` in CI), run **Zero-Copy Clone + `dbt` Slim CI + `snow` CLI** in **GitHub Actions, Azure DevOps, GitLab CI, or Jenkins**, and expose **`Snowflake-Labs/mcp`**.\n"
            "3. **Credit FinOps Pitfalls**: Every wake-up bills a **60-second minimum** (stop chatty BI polling!), enforce **`auto_suspend = 60` + Resource Monitor hard caps**, and declare high-churn staging schemas **`TRANSIENT`** to eliminate 7-day Fail-Safe bloat.\n\n"
            "👉 [**Explore the full Snowflake architecture, Terraform &amp; SPCS manifests →**](snowflake.md#architectural-blueprint-snowflake-enterprise-reference-architecture-shared-data-warehouses-iceberg-snowpark-container-services-terraform-and-cortex-ai)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## AI-Era Delivery, Methodologies and Engineering Roles\n\n"
            "### DevOps 2030 Strategic Blueprint: The Four Specialization Lanes and the Two-Lane Mastery Rule\n\n"
            "!!! info \"Unfolded Nubenetes 2030 Premise: Four High-Leverage Specialization Lanes — Anchor in Two Max, Filter Out the Rest\"\n"
            "    The generalist era of hand-scripting CI Bash, copy-pasting Helm YAML, and chasing ticket queues is ending. Between **2027 and 2030**, autonomous agents, declarative control planes, and policy-as-code split Cloud-Native operations into **four specialized disciplines**: **AI-Native DevOps**, **Platform Engineering**, **SRE and Security-as-Code**, and **Architect and Leadership**. "
            "Read the full lane comparison matrix, Pi-shaped pairing guide, and declarative `devops-2030-two-lane-charter.yaml` in **[DevOps](devops.md#architectural-blueprint-devops-2030-the-four-specialization-lanes-and-the-two-lane-mastery-rule)**.\n\n"
            "<div class=\"devops-stack-showcase devops-stack-showcase--open\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Unfolded 2030 Premise · 4 Specialization Lanes · Two-Lane Mastery Rule · Zero Ticket-Ops</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_devops_2030_four_lanes_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📖 DevOps 2030 Deep Dive →](devops.md#architectural-blueprint-devops-2030-the-four-specialization-lanes-and-the-two-lane-mastery-rule){: .devops-stack-fullscreen }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![DevOps 2030 Strategic Premise — The Four High-Leverage Specialization Lanes by Nubenetes](images/nubenetes_devops_2030_four_lanes_architecture.svg){: .devops-stack-image .devops-stack-image--1600x1120 }](images/nubenetes_devops_2030_four_lanes_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: DevOps 2030 Four Specialization Lanes\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "1. **Lane 01 — AI-Native DevOps ([CI/CD](cicd.md) · [AI Agents and MCP](ai-agents-mcp.md) · [GitOps](gitops.md))**\n"
            "    - Autonomous agents and MCP servers execute the pipelines engineers once scripted by hand; human leverage moves to harness design, deterministic eval gates, keyless OIDC boundaries, and live review of high-risk PRs and `.tfplan` diffs.\n"
            "2. **Lane 02 — Platform Engineering ([Developer Portals](developerportals.md) · [Crossplane](crossplane.md) · [IaC](iac.md))**\n"
            "    - Build the self-service Internal Developer Platform and Golden Paths so every product squad consumes Kubernetes, GPUs, and cloud infrastructure as an API instead of reinventing YAML and Terraform per repository.\n"
            "3. **Lane 03 — SRE and Security-as-Code ([SRE](sre.md) · [Security as Code](securityascode.md) · [Monitoring](monitoring.md))**\n"
            "    - Reliability and policy-as-code merge into one discipline: SLO error budgets, kernel `eBPF` and `OTel` FinOps, governed `allow/ask/deny` AIOps SRE agents, `Native CEL`/`Kyverno`/`OPA`, `SLSA L3` provenance, and continuous DORA resilience drills.\n"
            "4. **Lane 04 — Architect and Leadership ([FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md) · [AI Engineering](ai-engineering.md))**\n"
            "    - Step above raw YAML editing to own multi-cloud, hybrid, EU Sovereign, and Neocloud strategy, Euro (`€`) unit economics, regulatory risk (`DORA`/`NIS2`/`AI Act`), ADRs, and high-agency `Team Topologies` — while anchoring in **two lanes max** (`1 primary + 1 adjacent`) so tool-sprawl never dilutes your depth.\n\n"
            "👉 [**Explore the full 2030 lane matrix, Pi-shaped pairings &amp; charter YAML in DevOps →**](devops.md#architectural-blueprint-devops-2030-the-four-specialization-lanes-and-the-two-lane-mastery-rule) · [**Software Engineer vs. AI Engineer →**](ai-engineering.md#architectural-blueprint-software-engineer-vs-ai-engineer-deterministic-code-vs-probabilistic-systems) · [**Post-Scrum &amp; AI Factories →**](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Post-Scrum Methodologies and Role Evolution for AI-Agent Teams\n\n"
            "!!! info \"Beyond Ceremonial Scrum: Kanban Flow, AI-DLC, Spec-Driven Development, DevOps/SRE/IaC and DORA\"\n"
            "    As highlighted by **[Javier Garzás](https://javiergarzas.com/scrum-ya-tiene-sustitutos-metodologias-de-ia)** ([`@javiergarzas`](https://www.youtube.com/@javiergarzas)), autonomous AI coding agents shift the delivery bottleneck from typing code to **[Spec-Driven Development (`SDD`)](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)**, **[Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)**, WIP-capped PR/`.tfplan` verification, and platform stability (**[DORA 2025](https://dora.dev/research/2025/)**). Across **Software Engineering, DevOps, SRE, and IaC**, teams are pairing **[Kanban continuous flow &amp; WIP limits](https://kanbanguides.org/english/)** (which survive AI where fixed 2-week **[Scrum](https://scrumguides.org/scrum-guide.html)** sprints break) with **[AI-Driven Development Lifecycle (`AI-DLC`)](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/)**, **[Anthropic AI-Native SDLC](https://www.anthropic.com/engineering/building-effective-agents)**, **[GitHub Spec Kit](https://github.com/github/spec-kit)**, **[Kiro](https://kiro.dev/)**, **[OpenSpec](https://github.com/Fission-AI/OpenSpec)**, and **[OpenGitOps](https://opengitops.dev/)**. "
            "Expand below or read the complete 4-way comparison, cross-discipline DevOps/SRE/IaC playbook, and curated reference library in [Project Management Methodology](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams), or watch the [25-Part AI Software Factories Masterclass (YouTube Playlist)](https://www.youtube.com/playlist?list=PLdo13p7J73n4), [23-Min Podcast (EN)](https://www.youtube.com/watch?v=q1KWCwww8DI&list=PLBMAtCXWYfZA), and [14-Min Podcast (ES)](https://www.youtube.com/watch?v=zjzAWrvq2qw&list=PLB-3xSV3dAoU).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Kanban WIP · Post-Scrum · AI-DLC · SDD · Software / DevOps / SRE / IaC · DORA</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Diagram 1: Roles &amp; Stack ↗](images/nubenetes_post_scrum_agentic_sdlc_blueprint.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🌊 Diagram 2: Kanban + DevOps/SRE/IaC ↗](images/nubenetes_kanban_vs_scrum_vs_post_scrum_devops_sre_iac.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎯 Diagram 3: AI-PM 2027 ↗](images/nubenetes_ai_pm_2027_nine_capabilities.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🏭 Diagram 4: AI Software Factory ↗](images/nubenetes_ai_software_factory_8_steps.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 25-Video Playlist ↗](https://www.youtube.com/playlist?list=PLdo13p7J73n4){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ 23-Min Podcast (EN) ↗](https://www.youtube.com/watch?v=q1KWCwww8DI&list=PLBMAtCXWYfZA){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" } [🎙️ 14-Min Podcast (ES) ↗](https://www.youtube.com/watch?v=zjzAWrvq2qw&list=PLB-3xSV3dAoU){: .devops-stack-fullscreen .devops-stack-fullscreen--podcast target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧭 Expand Post-Scrum, Kanban vs. Scrum, AI-PM 2027, AI Software Factory Blueprint &amp; EN/ES Podcasts (4 Diagrams + Video Series)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Post-Scrum Methodologies and Role Evolution for AI-Agent Teams by Nubenetes](images/nubenetes_post_scrum_agentic_sdlc_blueprint.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_post_scrum_agentic_sdlc_blueprint.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 1: Post-Scrum & Roles\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Kanban vs. Scrum vs. Post-Scrum Across Software, DevOps, SRE and IaC by Nubenetes](images/nubenetes_kanban_vs_scrum_vs_post_scrum_devops_sre_iac.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_kanban_vs_scrum_vs_post_scrum_devops_sre_iac.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 2: Kanban vs. Scrum vs. Post-Scrum across Software, DevOps, SRE & IaC\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![The 2027 AI Product Manager: 9 Core Capabilities and 3 Converging Roles by Nubenetes](images/nubenetes_ai_pm_2027_nine_capabilities.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_pm_2027_nine_capabilities.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 3: The 2027 AI Product Manager — 9 Capabilities & 3 Converging Roles\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Software Factories: The 8-Step Autonomous Loop and the Human Verification Bottleneck by Nubenetes](images/nubenetes_ai_software_factory_8_steps.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_software_factory_8_steps.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram 4: AI Software Factories — 8-Step Loop & Human Verification Bottleneck\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![AI Software Factories: Practical Guide to Architecture, Stacks, Security & FinOps — 23-Minute NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_ai_software_factories_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=q1KWCwww8DI&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 23-Min Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**23-Min Podcast (EN)** ↗](https://www.youtube.com/watch?v=q1KWCwww8DI&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**25-Part Playlist (PLdo13p7J73n4)** ↗](https://www.youtube.com/playlist?list=PLdo13p7J73n4)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Fábricas de Software con IA: Guía Práctica de Arquitectura, Stacks, Seguridad y FinOps — Podcast NotebookLM (14 min, ES) por Nubenetes](images/nubenetes_ai_software_factories_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=zjzAWrvq2qw&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español (14 min) en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español (14 min)** ↗](https://www.youtube.com/watch?v=zjzAWrvq2qw&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **Why [Kanban](https://kanbanguides.org/english/) Survives AI Where [Scrum](https://scrumguides.org/scrum-guide.html) Breaks ([ProKanban](https://prokanban.org/), [Kanban vs. Scrum](https://www.atlassian.com/agile/kanban/kanban-vs-scrum))**\n"
            "    - Pull-based continuous flow fits hour-long agent PRs and unplanned SRE/IaC interrupts; moving strict **WIP limits (`2–3`)** onto `Spec Approval` and `Human PR / .tfplan Review` applies Little's Law (`Lead Time = WIP / Throughput`) to stop AI review-queue collapse.\n"
            "2. **3-Layer Post-Scrum Stack (`Process · Practices · Tools`)**\n"
            "    - Combines **[Kanban](https://kanbanguides.org/english/)** + **[AWS AI-DLC](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/)** ([`aidlc-workflows`](https://github.com/awslabs/aidlc-workflows)), **[Anthropic AI-Native SDLC](https://www.anthropic.com/engineering/building-effective-agents)** ([Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)), and **[`E2AD`](https://javiergarzas.com/scrum-ya-tiene-sustitutos-metodologias-de-ia)** with **[Spec-Driven Development](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)** ([Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/spec-driven-development), **[GitHub Spec Kit](https://github.com/github/spec-kit)**, **[AWS Kiro](https://kiro.dev/)** + **[EARS](https://alistairmavin.com/ears/)**, **[OpenSpec](https://github.com/Fission-AI/OpenSpec)**), **[`AGENTS.md`](https://agents.md/)**, **[`SKILL.md`](https://agentskills.io/)**, and **[MCP](https://modelcontextprotocol.io/introduction)**.\n"
            "3. **Cross-Discipline Playbook (`Software · DevOps · SRE · IaC`)**\n"
            "    - **Software**: SDD deltas + [Promptfoo](https://www.promptfoo.dev/docs/intro/)/[DeepEval](https://docs.confident-ai.com/)/[Ragas](https://docs.ragas.io/en/stable/); **DevOps**: [OpenGitOps](https://opengitops.dev/) ([Argo CD](https://argo-cd.readthedocs.io/en/stable/)/[Flux](https://fluxcd.io/flux/)); **SRE**: [Google SRE](https://sre.google/sre-book/table-of-contents/) [toil elimination](https://sre.google/sre-book/eliminating-toil/) + [Error Budgets](https://sre.google/workbook/error-budget-policy/) + MCP read-only triage; **IaC**: [Terraform](https://developer.hashicorp.com/terraform/docs)/[OpenTofu](https://opentofu.org/docs/)/[Crossplane](https://docs.crossplane.io/latest/) + [Checkov](https://www.checkov.io/)/[Trivy](https://trivy.dev/)/[OPA](https://www.openpolicyagent.org/docs/latest/)/[Kyverno](https://kyverno.io/docs/introduction/) + WIP-capped `.tfplan` sign-off.\n"
            "4. **IT Role Metamorphosis &amp; [DORA 2025](https://dora.dev/research/2025/) Stability Rule**\n"
            "    - [`Scrum Master`](https://scrumguides.org/scrum-guide.html) → **AI Flow Enabler** ([Team Topologies](https://teamtopologies.com/key-concepts)); `PO` → **Spec Author**; `Dev` → **Agent Orchestrator** ([Context Engineering](https://martinfowler.com/articles/exploring-gen-ai/context-engineering-coding-agents.html)); `QA` → **Eval Systems Engineer**; `SysAdmin/PMO` → **AgentOps SRE** ([Backstage](https://backstage.io/docs/overview/what-is-backstage/), [OpenCost](https://www.opencost.io/docs/), [FinOps](https://www.finops.org/framework/), [Langfuse](https://langfuse.com/docs), [OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)).\n"
            "5. **The 2027 AI Product Manager: 9 Capabilities &amp; 3 Converging Roles (`AI-PM · AI Engineer · FDE`)**\n"
            "    - Based on [Javier Garzás's 2027 AI-PM blueprint](https://www.youtube.com/watch?v=5eXJgkE77w4) (`[SPANISH CONTENT]`), his [66-posting Competency Radar](https://javiergarzas.com/radar-ia-product-manager), [Sonar (`42% -> 65%`)](https://www.sonarsource.com/), [Anthropic Research (`~80%` wait / `44%` non-coding)](https://www.anthropic.com/research), [NN/g Synthetic Users](https://www.nngroup.com/articles/synthetic-users/), and [Lenny's Newsletter](https://www.lennysnewsletter.com/) / [TrueUp](https://www.trueup.io/): AI Evals, Classic + Synthetic Discovery, Post-Scrum (`SDD`/Kanban/`E2AD`), Human + Agent Coordination, [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)/[Codex](https://openai.com/codex/)/[Cursor](https://cursor.com/) for PMs, **3 Converging Roles (`AI-PM`, `AI Engineer`, `FDE`)**, Strategy/Roadmap `#1` weight, AI Guilds, and Direct Hands-On Prototyping.\n"
            "6. **AI Software Factories: 8-Step Loop &amp; Human Verification Bottleneck**\n"
            "    - Adapted from [Javier Garzás](https://javiergarzas.com/libro) ([233 Academy](https://www.233academy.com/)), [Gergely Orosz (`Pragmatic Engineer`)](https://newsletter.pragmaticengineer.com/), [Addy Osmani (`Light vs. Dark Factories` &amp; `Outer Loop`)](https://addyosmani.com/blog/), and Dex Horthy ([HumanLayer](https://www.humanlayer.dev/) / [`12-Factor Agents`](https://github.com/humanlayer/12-factor-agents) at [AI Engineer World's Fair 2026](https://www.ai.engineer/)): maps all 8 autonomous stages from `Intent` (`100% Human`) and `Orchestration -> Harness -> Sandbox -> Model` (`100% Agents`) to **Step 5 (`One Human Tests & Reviews` — the 24h/day attention bottleneck)**, warning that *chatting ≠ factory* and pairing modern eval verification with real discovery ([John Cutler](https://cutlefish.substack.com/)) to stop AI-speed *Feature Factories*.\n\n"
            "👉 [**Explore the full 4-way Scrum vs. Kanban vs. AI-DLC vs. Post-Scrum matrix &amp; DevOps/SRE/IaC playbook →**](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams) · [📺 **Watch 25-Part YouTube Masterclass (PLdo13p7J73n4)** ↗](https://www.youtube.com/playlist?list=PLdo13p7J73n4) · [🎙️ **23-Min Podcast (EN)** ↗](https://www.youtube.com/watch?v=q1KWCwww8DI&list=PLBMAtCXWYfZA) · [🎙️ **14-Min Podcast (ES)** ↗](https://www.youtube.com/watch?v=zjzAWrvq2qw&list=PLB-3xSV3dAoU)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### From Agile SDLC to ADLC: The 5-Level Progression, Closed-Loop Artifact Chain and Risk-Tiered Autonomy\n\n"
            "!!! info \"Phases Merge. Accountability Doesn't. — Don't Skip the Middle Three Levels Between Agile Sprints and ADLC\"\n"
            "    Moving from traditional **Agile SDLC (`Level 1`: 6 sprint phases)** to **ADLC (`Level 5`: 3 continuous loops)** is a deliberate progression — not a binary switch. Grounded in **[Anthropic's AI-Native SDLC Playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)**, **[AWS AI-DLC](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/)**, **[DORA 2025](https://dora.dev/research/2025/)**, **[NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)**, and **[EU AI Act](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)** oversight principles, this working maturity model traces **Levels 1→5**, the **6-stage closed-loop artifact chain** (`Intent → Spec → Plan → Code+Tests → Review Evidence → Production Signal`), and why **system risk** caps regulated workloads (credit engines, payments, IAM) permanently at **Level 4**. "
            "Expand below or read the full matrix and `adlc-governance-policy.yaml` in [Project Management Methodology](project-management-methodology.md#architectural-blueprint-from-agile-sdlc-to-agentic-development-lifecycle-adlc-the-5-level-progression-closed-loop-artifact-chain-and-risk-tiered-autonomy).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">SDLC → ADLC · 5-Level Progression · 6-Stage Artifact Chain · Anthropic AI-Native SDLC · AWS AI-DLC · DORA · Risk-Capped Autonomy</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_sdlc_to_adlc_5_level_progression_artifact_chain.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📘 Anthropic AI-Native SDLC ↗](https://claude.com/resources/articles/the-ai-native-sdlc-playbook){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [☁️ AWS AI-DLC ↗](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔄 Expand From Agile SDLC to ADLC: 5-Level Progression, Artifact Chain &amp; Risk-Tiered Autonomy</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![From Agile SDLC to ADLC — 5-Level Progression and Closed-Loop Artifact Chain by Nubenetes](images/nubenetes_sdlc_to_adlc_5_level_progression_artifact_chain.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_sdlc_to_adlc_5_level_progression_artifact_chain.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: From Agile SDLC to ADLC\" }\n\n"
            "</div>\n\n"
            "1. **5-Level Progression &amp; `6 → 3` Phase Mergers Without Skipping `L2–L4`**\n"
            "    - **L1 Agile SDLC** (`6` phases, human-only) → **L2 AI-Assisted** (suggestions, `6` phases) → **L3 AI-Built** (`Plan+Design` merge, executable specs) → **L4 AI-Led** (`Build+Test` merge, separate build/test/review agents) → **L5 ADLC** (`Deploy*` merges for pre-approved low-risk paths only); earn each jump with `AGENTS.md`, CI tests, SDD, and policy-as-code.\n"
            "2. **The 6-Stage Closed-Loop Artifact Chain ([Anthropic AI-Native SDLC Playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook))**\n"
            "    - Every change leaves a durable versioned record: **`Intent → Spec → Plan → Code + Tests → Review Evidence → Production Signal → Next Intent`** (`intent.md`, `spec.md`, `plan.md`, PR + evals, separate reviewer attestation + named human approval†, and [OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) telemetry). Break the chain and you get faster code nobody can explain.\n"
            "3. **Phases Merge, Accountability Doesn't — Risk Decides Your Ceiling**: Internal dashboards may safely reach **Level 5** canary auto-deploy ([Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/)), while **credit decision engines, core payments, IAM, and regulated AI** ([EU AI Act Art. 14](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)) stay at **Level 4** permanently with named human sign-off and builder ≠ reviewer separation.\n\n"
            "👉 [**Explore the 5-level matrix, risk ceilings &amp; `adlc-governance-policy.yaml` in Project Management Methodology →**](project-management-methodology.md#architectural-blueprint-from-agile-sdlc-to-agentic-development-lifecycle-adlc-the-5-level-progression-closed-loop-artifact-chain-and-risk-tiered-autonomy)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Spec-Driven Development (SDD): The Missing Engineering Layer in AI-DLC (Spec Kit, BMAD and OpenSpec)\n\n"
            "!!! info \"Evolve From Ephemeral Chat Prompts to Version-Controlled Specs Shared by Humans and AI Agents\"\n"
            "    **Spec-Driven Development (`SDD`)** replaces lost chat histories (`Prompt → Generate → Review → Fix → Repeat`) with a durable **7-stage Git-versioned pipeline** (`Intent → Requirements → Specification → Design → Tasks → Implementation → Validation`). "
            "Compare **[GitHub Spec Kit](https://github.com/github/spec-kit)** (structured multi-agent workflow), **[BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD)** (specialist AI roles for complex products), and **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** (lightweight brownfield change folders), plus anti-drift executable spec guardrails. "
            "Expand below or read the comparison matrix and CI contract in **[Project Management Methodology](project-management-methodology.md#architectural-blueprint-spec-driven-development-sdd-fixing-the-missing-engineering-layer-in-ai-dlc)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Spec-Driven Development (SDD) · AI-DLC · GitHub Spec Kit · BMAD Method · OpenSpec · Executable Specs</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_spec_driven_development_sdd_aidlc_frameworks.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Spec Kit ↗](https://github.com/github/spec-kit){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 BMAD Method ↗](https://github.com/bmad-code-org/BMAD-METHOD){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 OpenSpec ↗](https://github.com/Fission-AI/OpenSpec){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">📐 Expand Spec-Driven Development (SDD) Blueprint (Spec Kit, BMAD, OpenSpec &amp; Anti-Drift)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Spec-Driven Development (SDD): Fixing the Missing Engineering Layer in AI-DLC — GitHub Spec Kit, BMAD Method, OpenSpec and Anti-Drift Guardrails by Nubenetes](images/nubenetes_spec_driven_development_sdd_aidlc_frameworks.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_spec_driven_development_sdd_aidlc_frameworks.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Spec-Driven Development (SDD) in AI-DLC\" }\n\n"
            "</div>\n\n"
            "1. **From Chat-Bound Prompts to Repo-Bound Specs (`7` Stages)**: Replaces forgotten chat threads with version-controlled **`Intent → Requirements → Specification → Design → Tasks → Implementation → Validation`** artifacts that preserve the *WHY*, *WHAT*, and constraints across every session, tool, and engineer.\n"
            "2. **Framework Fit (`Spec Kit` vs. `BMAD Method` vs. `OpenSpec`)**: Use **[GitHub Spec Kit](https://github.com/github/spec-kit)** for structured multi-agent guardrails (`Constitution → Specify → Plan → Tasks → Implement`), **[BMAD Method](https://github.com/bmad-code-org/BMAD-METHOD)** for role-based product/architecture/QA discovery, and **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** (`openspec/changes/`) for lightweight incremental changes in existing brownfield codebases.\n"
            "3. **Reality Check &amp; Anti-Drift Guardrails**: Poor specs still yield poor code and prose alone rots like a stale wiki — pair requirement IDs with **executable schemas, invariant tests, and same-PR spec updates** (including hotfixes), avoid *\"Waterfall in a hoodie\"*, and keep human accountability for reviews and security.\n\n"
            "👉 [**Explore the full SDD matrix, repo layout &amp; CI anti-drift contract in Project Management Methodology →**](project-management-methodology.md#architectural-blueprint-spec-driven-development-sdd-fixing-the-missing-engineering-layer-in-ai-dlc)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Self-Hosted AI Software Factory on Kubernetes and OpenShift: Per-Epic Persistent Sandboxes, OpenShell Egress Policy, Tekton and vLLM\n\n"
            "!!! info \"100% In-Cluster Software Factory (`v1.1.0`) — Per-Epic Persistent Sandboxes, Shared PVC, OpenShell Default-Deny Egress and vLLM\"\n"
            "    **[`ai-software-factory` v1.1.0](https://github.com/piomin/ai-software-factory)** ([showcase repo](https://github.com/piomin/ai-software-factory-showcase)) turns GitHub issues/comments/PR reviews into PRs inside Kubernetes / OpenShift with **[Tekton Triggers](https://tekton.dev/docs/triggers/)**, **[OpenCode](https://opencode.ai/)**, in-cluster **[vLLM](https://docs.vllm.ai/en/latest/)**, and **[OpenShell](https://docs.nvidia.com/openshell/about/overview)** sandboxes. "
            "`v1.1.0` introduces **one persistent sandbox pod + shared `/sandbox` PVC per Epic** (sessions, notes &amp; Maven/npm caches preserved; zero cross-Epic bleed), while keeping GitHub tokens strictly out of agent pods. "
            "Expand below or read the YAML manifests and trust-gate guide in **[OpenShift](openshift.md#architectural-blueprint-self-hosted-ai-software-factory-on-kubernetes-and-openshift-per-epic-agent-sandboxes-openshell-egress-policy-tekton-and-vllm)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">OpenShift &amp; K8s · AI Software Factory v1.1.0 · Per-Epic Sandbox &amp; PVC · OpenShell Policy · Tekton · vLLM · OpenCode</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ai_software_factory_k8s_openshift_openshell_tekton_vllm.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Factory Repo ↗](https://github.com/piomin/ai-software-factory){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Showcase Repo ↗](https://github.com/piomin/ai-software-factory-showcase){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🏭 Expand Self-Hosted AI Software Factory v1.1.0 Blueprint (Per-Epic Sandboxes, OpenShell &amp; vLLM)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Self-Hosted AI Software Factory v1.1.0 on Kubernetes and OpenShift: Per-Epic Persistent Sandboxes, OpenShell Egress Policy, Tekton and vLLM by Nubenetes](images/nubenetes_ai_software_factory_k8s_openshift_openshell_tekton_vllm.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_software_factory_k8s_openshift_openshell_tekton_vllm.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Self-Hosted AI Software Factory v1.1.0\" }\n\n"
            "</div>\n\n"
            "1. **Per-Epic Persistent Sandbox &amp; Shared `/sandbox` PVC (`v1.1.0`)**: Moves from ephemeral per-run pods to **1 sandbox pod + 1 `ReadWriteOnce` PVC per Epic**, preserving sessions, shared notes, and warm `Maven`/`npm` caches across retries and parallel sub-tasks — with an hourly `CronJob` stopping idle sandboxes while keeping PVCs intact.\n"
            "2. **Zero-Credential Agent Boundary (`OpenShell` + `Tekton` + `vLLM`)**: 4 event-driven Tekton pipelines execute `prepare → plan → agent → verify → publish`, talking only to in-cluster **[vLLM](https://docs.vllm.ai/en/latest/)**. **OpenShell** enforces default-deny egress (`vLLM`, Maven Central, read-only npm allowed; **GitHub &amp; internet blocked**); only Tekton's `publish` step holds the GitHub App token.\n"
            "3. **Production Pitfalls &amp; Trust Gates**: Gate webhooks with HMAC + CEL `author_association` (`OWNER`/`MEMBER`/`COLLABORATOR`, skip forks), isolate PVCs strictly per Epic (tear down on Epic close), bound GPU concurrency via `ResourceQuota`, and require human approval on every PR.\n\n"
            "👉 [**Explore the full v1.0→v1.1.0 table, egress matrix &amp; Tekton/OpenShell YAML in OpenShift →**](openshift.md#architectural-blueprint-self-hosted-ai-software-factory-on-kubernetes-and-openshift-per-epic-agent-sandboxes-openshell-egress-policy-tekton-and-vllm)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Career and Architecture Blueprint: Software Engineer vs. AI Engineer (Pay, Work, Evals, Guardrails and Stack)\n\n"
            "!!! info \"Unfolded Flagship Analysis: Same 75% Engineering Foundation — Separated by Probabilistic Failure Modes, Evals, Guardrails and Seniority Pay Leverage\"\n"
            "    **Software Engineers** and **AI Engineers** share roughly **70–80% of the same engineering core** (Python/TypeScript, APIs, databases, Docker/Kubernetes, CI/CD, security, and system design). "
            "The true boundary is **deterministic code vs. probabilistic systems**: AI Engineers layer **context engineering**, **hybrid RAG / MCP**, **automated evals**, and **runtime guardrails** on top of strong SWE foundations—no PhD required. "
            "Read the full justified analysis, 4-role matrix, and CI eval gate YAML in **[AI Engineering](ai-engineering.md#architectural-blueprint-software-engineer-vs-ai-engineer-deterministic-code-vs-probabilistic-systems)**.\n\n"
            "<div class=\"devops-stack-showcase devops-stack-showcase--open\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Unfolded Analysis · 75% Shared Core · DevOps/SRE AI Platform · +6% Entry → +19% Staff Pay · Evals &amp; OWASP Guardrails · No PhD</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_software_engineer_vs_ai_engineer.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎬 Start Here: AI History Intro (L01) ↗](https://www.youtube.com/watch?v=OoNCZa84c_E&list=PLelL9hvj6Tfo){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📺 18-Part Playlist ↗](https://www.youtube.com/playlist?list=PLelL9hvj6Tfo){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎥 Video Hub →](/videos/#enterprise-ai-agents-agentic-sre){: .devops-stack-fullscreen }\n\n"
            "  </div>\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Software Engineer vs. AI Engineer: Deterministic Code vs. Probabilistic Systems by Nubenetes](images/nubenetes_software_engineer_vs_ai_engineer.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_software_engineer_vs_ai_engineer.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Software Engineer vs. AI Engineer\" }\n\n"
            "  </div>\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Software Engineer vs. AI Engineer: From Transformers to Production Evals, Pay and No PhD — 16-Minute NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_swe_vs_ai_engineer_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=yuxX4ZqeO9s&list=PLelL9hvj6Tfo){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 16-Min Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**16-Min Podcast (EN)** ↗](https://www.youtube.com/watch?v=yuxX4ZqeO9s&list=PLelL9hvj6Tfo) · 📺 Or explore the [**18-Part Playlist (PLelL9hvj6Tfo)** ↗](https://www.youtube.com/playlist?list=PLelL9hvj6Tfo) (EN Podcasts hub: [PLBMAtCXWYfZA ↗](https://www.youtube.com/playlist?list=PLBMAtCXWYfZA))\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Ingeniero de Software vs. Ingeniero de IA: De Transformers a Evals, Salarios y Sin PhD — Podcast NotebookLM (14 min, ES) por Nubenetes](images/nubenetes_swe_vs_ai_engineer_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=aC5vmIZsG8c&list=PLelL9hvj6Tfo){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español (14 min) en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español (14 min)** ↗](https://www.youtube.com/watch?v=aC5vmIZsG8c&list=PLelL9hvj6Tfo) (ES Podcasts hub: [PLB-3xSV3dAoU ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU)) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "1. **Shared Foundation (`~75%` Overlap) vs. Probabilistic Shift ([Anthropic Effective Agents](https://www.anthropic.com/engineering/building-effective-agents), [Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Stack Overflow 2025 AI](https://survey.stackoverflow.co/2025/ai))**\n"
            "    - Both roles rely on Python/TypeScript, APIs, databases, Docker/Kubernetes, CI/CD, and system design; the boundary is **determinism vs. probability** — AI Engineers manage non-deterministic hallucinations, retrieval drift, context budgets, and silent quality regressions.\n"
            "2. **Why Compensation Diverges by Seniority (`+6%` Entry → `+19%` Staff — *Levels.fyi 2025 Analysis*)**\n"
            "    - Entry-level AI premiums compressed (`~10.7% → ~6%`) as basic prompt wrappers commoditized, while Staff premiums expanded (`~15.8% → ~19%`, US Senior median `~$381k` / `~€351k`, Western Europe `~$77k` / `~€71k` regional bands) because reliable production AI multiplies systems-design scarcity.\n"
            "3. **Evals &amp; Guardrails Become the New CI/CD Contract ([OpenAI Evals](https://platform.openai.com/docs/guides/evals), [Azure Foundry Evals](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai), [Promptfoo](https://www.promptfoo.dev/docs/intro/), [DeepEval](https://docs.confident-ai.com/), [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/), [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework), [NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html))**\n"
            "    - Unit tests alone cannot verify probabilistic outputs; AI Engineers pair golden-dataset regression evals with inline prompt-injection/PII/cost guardrails and standardized [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) + [Langfuse](https://langfuse.com/docs) traces.\n"
            "4. **Stack Delta, No-PhD Reality &amp; Strategic Conclusion ([MCP](https://modelcontextprotocol.io/introduction), [LangChain](https://docs.langchain.com/oss/python/langchain/overview), [Qdrant](https://qdrant.tech/documentation/), [Pinecone](https://docs.pinecone.io/guides/get-started/overview), [Google Cloud AI/ML CAF](https://cloud.google.com/architecture/framework/perspectives/ai-ml))**\n"
            "    - **No PhD required**: PhDs belong to **Research Scientists** pre-training models; **AI Engineers** are product/systems engineers adding foundation model APIs, hybrid RAG, MCP tools, evals, and guardrails onto a rock-solid SWE base.\n"
            "5. **Where DevOps &amp; SRE Fit — AI Platform Engineering &amp; AgentOps (`~65–75%` Existing Overlap)**\n"
            "    - AI Engineers build *what the agent does*; **DevOps / SRE** owns whether it survives production—[Kubernetes](https://kubernetes.io/docs/home/) GPU/`vLLM` serving, LLM &amp; [MCP](https://modelcontextprotocol.io/introduction) Gateways, eval-gated CI/CD ([Promptfoo](https://www.promptfoo.dev/docs/intro/)/[DeepEval](https://docs.confident-ai.com/)), [OWASP](https://genai.owasp.org/llm-top-10/) Zero-Trust sandboxes, [OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) + Euro (`€`) token FinOps, and governed Agentic SRE—placing Senior/Staff ops engineers squarely in the **`+19%` Staff leverage bracket** with **no PhD required**.\n\n"
            "👉 [**Explore the full 5-role analysis, comparison matrix &amp; CI Eval YAML in AI Engineering →**](ai-engineering.md#architectural-blueprint-software-engineer-vs-ai-engineer-deterministic-code-vs-probabilistic-systems) · [🎬 **AI History Intro (L01)** ↗](https://www.youtube.com/watch?v=OoNCZa84c_E&list=PLelL9hvj6Tfo) · [📺 **18-Part Playlist (PLelL9hvj6Tfo)** ↗](https://www.youtube.com/playlist?list=PLelL9hvj6Tfo) · [🎙️ **Podcast (EN)** ↗](https://www.youtube.com/watch?v=yuxX4ZqeO9s&list=PLelL9hvj6Tfo) · [🎙️ **Podcast (ES)** ↗](https://www.youtube.com/watch?v=aC5vmIZsG8c&list=PLelL9hvj6Tfo) · [🎥 **Video Hub →**](/videos/#enterprise-ai-agents-agentic-sre) · [**AI Engineer vs. ML Engineer →**](ai-engineering.md#architectural-blueprint-ai-engineer-vs-ml-engineer-model-layer-vs-product-layer)\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Career and Architecture Blueprint: AI Engineer vs. ML Engineer\n\n"
            "!!! info \"Model Layer vs. Product Layer — Shared Overlap Bridge and Engineering On-Ramp\"\n"
            "    **ML Engineers** build and optimize the **model and GPU compute layer** ([PyTorch](https://pytorch.org/docs/stable/index.html), [Hugging Face Transformers](https://huggingface.co/docs/transformers/index), [PEFT](https://huggingface.co/docs/peft/index), [Kubeflow Trainer](https://www.kubeflow.org/docs/components/trainer/), [KubeRay](https://docs.ray.io/en/latest/cluster/kubernetes/index.html), [vLLM](https://docs.vllm.ai/en/latest/), [KServe](https://kserve.github.io/website/)), whereas **AI Engineers** build the **product and agentic layer** ([LlamaIndex](https://docs.llamaindex.ai/en/stable/), [Qdrant](https://qdrant.tech/documentation/), [LangGraph](https://langchain-ai.github.io/langgraph/), [Google ADK](https://google.github.io/adk-docs/), [MCP](https://modelcontextprotocol.io/introduction), [Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html), [Promptfoo](https://www.promptfoo.dev/docs/intro/), [DeepEval](https://docs.confident-ai.com/), [Ragas](https://docs.ragas.io/en/stable/)). Both share CI/CD, evals, and [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) on [Kubernetes](https://kubernetes.io/docs/home/). "
            "Expand below or read the full comparison in [AI Engineering](ai-engineering.md#architectural-blueprint-ai-engineer-vs-ml-engineer-model-layer-vs-product-layer).\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Model Layer · Product Layer · Shared Bridge · RAG &amp; MCP · vLLM &amp; KServe · Career On-Ramp</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_ai_engineer_vs_ml_engineer.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧭 Expand AI Engineer vs. ML Engineer Architectural Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![AI Engineer vs. ML Engineer: Model Layer vs. Product Layer by Nubenetes](images/nubenetes_ai_engineer_vs_ml_engineer.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_ai_engineer_vs_ml_engineer.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram\" }\n\n"
            "</div>\n\n"
            "1. **ML Engineer — Model &amp; Compute Layer ([PyTorch](https://pytorch.org/docs/stable/index.html), [HF Transformers](https://huggingface.co/docs/transformers/index), [PEFT](https://huggingface.co/docs/peft/index), [vLLM](https://docs.vllm.ai/en/latest/), [MLflow](https://mlflow.org/docs/latest/index.html))**\n"
            "    - Owns training, LoRA/QLoRA fine-tuning, quantization, distributed GPU pipelines ([Kubeflow Trainer](https://www.kubeflow.org/docs/components/trainer/), [KubeRay](https://docs.ray.io/en/latest/cluster/kubernetes/index.html), [Kueue](https://kueue.sigs.k8s.io/docs/overview/)), serving via [KServe](https://kserve.github.io/website/), latency SLOs, and drift monitoring.\n"
            "2. **AI Engineer — Product &amp; Agentic Layer ([LangGraph](https://langchain-ai.github.io/langgraph/), [Google ADK](https://google.github.io/adk-docs/), [MS Agent Framework](https://github.com/microsoft/agent-framework), [MCP](https://modelcontextprotocol.io/introduction))**\n"
            "    - Owns foundation model orchestration, hybrid RAG &amp; vector stores ([LlamaIndex](https://docs.llamaindex.ai/en/stable/), [Qdrant](https://qdrant.tech/documentation/)), [Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), durable state, safety guardrails ([NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/latest/index.html)), and automated evals ([Promptfoo](https://www.promptfoo.dev/docs/intro/), [DeepEval](https://docs.confident-ai.com/), [Ragas](https://docs.ragas.io/en/stable/)).\n"
            "3. **Shared Overlap Bridge &amp; Career On-Ramp ([OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/), [Langfuse](https://langfuse.com/docs), [Kubernetes](https://kubernetes.io/docs/home/))**\n"
            "    - Roles overlap across evals, containers, targeted fine-tuning, and FinOps telemetry—always read the JD beyond the title; engineers from Software, IT, DevOps, and SRE backgrounds enter fastest via AI Engineering.\n\n"
            "👉 [**Explore the full AI Engineer vs. ML Engineer matrix and blueprint in AI Engineering →**](ai-engineering.md#architectural-blueprint-ai-engineer-vs-ml-engineer-model-layer-vs-product-layer)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Role and Architecture Blueprint: The MLOps Engineer and Production MLOps and LLMOps Platform\n\n"
            "!!! info \"6-Layer Platform Machinery, Multi-Cloud Serving Parity, Clean Role Boundaries and 12-Month Maturity KPIs\"\n"
            "    The **MLOps Engineer** builds and operates the cloud platform that turns ML and GenAI experiments into **reproducible, deployable, observable, secure, and cost-aware production systems**. "
            "Aligned with **[Azure MLOps v2](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/machine-learning-operations-v2)**, **[Google Cloud MLOps CD/CT](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)**, **[AWS SageMaker Projects](https://docs.aws.amazon.com/sagemaker/latest/dg/sagemaker-projects.html)**, and open-source **[MLflow](https://mlflow.org/docs/latest/)** / **[Feast](https://docs.feast.dev/)** / **[KServe](https://kserve.github.io/website/)** stacks, expand below or explore the full serving matrix and `mlops-release-pipeline.yaml` in **[MLOps](mlops.md#architectural-blueprint-the-mlops-engineer-and-modern-mlops-and-llmops-platform-architecture)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">MLOps Engineer · 6-Layer Platform · MLflow &amp; Feature Store · LLMOps Eval Gates · Serving &amp; FinOps · Role Evolution</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_mlops_engineer_platform_llmops_architecture.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">⚙️ Expand The MLOps Engineer: 6-Layer ML &amp; LLMOps Platform, Scope Boundaries &amp; 12-Month KPIs</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![The MLOps Engineer — Production ML and LLMOps Platform Architecture by Nubenetes](images/nubenetes_mlops_engineer_platform_llmops_architecture.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_mlops_engineer_platform_llmops_architecture.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: The MLOps Engineer Platform Architecture\" }\n\n"
            "</div>\n\n"
            "1. **6-Layer Platform Stack &amp; Multi-Cloud Serving Matrix (`Azure ML` / `SageMaker` / `Vertex` / `K8s`)**: Provision IaC, Private Link &amp; RBAC (`Layer 1`), `MLflow`/Registry &amp; Feature Store (`Layer 2`), reusable CI/CD/CT DAGs (`Layer 3`), right-sized serving across **Managed Endpoints**, **Serverless Containers (`ACA`/`Cloud Run`)**, and **Kubernetes (`AKS`/`KServe`/`vLLM`)** (`Layer 4`), `LLMOps` gateways &amp; CI evals (`Layer 5`), and drift/latency/EUR FinOps monitoring (`Layer 6`).\n"
            "2. **Clean Role Boundaries &amp; Golden-Path Self-Service (`In Scope` vs. 5 Adjacent Roles)**: MLOps owns the *platform machinery, reliability, and golden templates* — **not** model research (`Data Science`), app-level agents/RAG (`AI Engineer`), ETL warehouses (`Data Engineer`), end-user app hosting/MCP (`AI Apps Platform`), or ROI prioritization (`AI Programs`).\n"
            "3. **12-Month Maturity KPIs &amp; Anti-Patterns to Avoid**: Measure standard-pipeline coverage, live drift/cost alerts, validated-model-to-prod lead time, mandatory GenAI eval CI adoption, and Data Scientist pull — never devolve into a manual ticket-ops deployment desk or promote unpinned notebooks.\n\n"
            "👉 [**Explore the full multi-cloud stack, serving matrix &amp; `mlops-release-pipeline.yaml` in MLOps →**](mlops.md#architectural-blueprint-the-mlops-engineer-and-modern-mlops-and-llmops-platform-architecture)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Forward Deployed Engineering (FDE) and AI-Assisted Field Workflows: Embedded Delivery, Upstream Productization and Azure FDE\n\n"
            "!!! info \"Embedded Production Delivery (Palantir 2009 → 2026 AI Labs/Cloud) + Open-Source Azure FDE Workbench (MIT Pilot)\"\n"
            "    A **[forward deployed engineer (FDE)](https://en.wikipedia.org/wiki/Forward_deployed_engineer)** embeds directly with a client to scope, customize, integrate, and ship a product into production — closing the gap between raw capabilities and messy enterprise environments while feeding lessons back upstream. "
            "Pair the 4-stage FDE operating model with the open-source **[`roie9876/azure-fde`](https://github.com/roie9876/azure-fde)** (`MIT` pilot) AI agent workbench (`13` design skills, `8` MCP tools, Microsoft Foundry, Foundry IQ, Azure pricing, AWS comparisons, and editable Draw.io diagrams). "
            "Expand below or explore the dedicated **[Forward Deployed Engineering (FDE) hub](forward-deployed-engineering.md#architectural-blueprint-forward-deployed-engineering-fde-and-ai-assisted-field-architecture-workflows)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Forward Deployed Engineering (FDE) · Embedded Delivery · Upstream Productization · Azure FDE (MIT) · 13 Design Skills · 8 MCP Tools · Microsoft Foundry &amp; RBAC</span>\n\n"
            "[🚀 Open Full-Page Diagram ↗](images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🐙 Azure FDE Repo ↗](https://github.com/roie9876/azure-fde){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🚀 Expand Forward Deployed Engineering (FDE) &amp; Azure FDE Blueprint (32-Part Playlist incl. EN/ES Podcasts)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Forward Deployed Engineering (FDE) and AI-Assisted Field Workflows by Nubenetes](images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Forward Deployed Engineering (FDE) and Azure FDE\" }\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Forward Deployed Engineering (FDE): Multi-Cloud, Kubernetes & AI Agents — 15-Minute NotebookLM Deep Dive Podcast (EN) by Nubenetes](images/nubenetes_fde_podcast_cover.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Listen to the 15-Min Deep Dive Podcast (EN) on YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Click the cover to play the [**15-Min Podcast (EN)** ↗](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA) · 📺 Or explore the full [**32-Part FDE Playlist (PLYLndwQDYq9I)** ↗](https://www.youtube.com/playlist?list=PLYLndwQDYq9I)\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "<div class=\"devops-stack-visual devops-stack-visual--media\" markdown=\"1\">\n\n"
            "[![Ingeniería Forward Deployed (FDE): Multi-Cloud, Kubernetes y Agentes IA — Podcast NotebookLM (25 min, ES) por Nubenetes](images/nubenetes_fde_podcast_cover_es.webp){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU){: .devops-stack-link .devops-stack-link--video target=\"_blank\" rel=\"noopener noreferrer\" title=\"Escuchar el Podcast en Español (25 min) en YouTube (@nubenetes)\" }\n\n"
            "<p class=\"devops-stack-caption\" markdown=\"1\">\n\n"
            "🎙️ Haz clic en la portada para escuchar el [**Podcast en Español (25 min)** ↗](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU) dentro de [**Cloud Native Podcasts (Español)** ↗](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU) `[SPANISH CONTENT]`\n\n"
            "</p>\n\n"
            "</div>\n\n"
            "1. **FDE Discipline &amp; Upstream Productization Loop ([Wikipedia](https://en.wikipedia.org/wiki/Forward_deployed_engineer), [DoiT](https://www.doit.com/blog/forward-deployed-engineer), [OpenAI FDE Spec](https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco/))**\n"
            "    - Unlike pre-sales SAs or one-off consultants, FDEs run a 4-stage loop (`Embed & Scope → Customize & Integrate → Ship & Prove → Productize Upstream`) so field friction strengthens the core platform for the next customer.\n"
            "2. **Applied OSS Workbench — [`roie9876/azure-fde`](https://github.com/roie9876/azure-fde) (`MIT`, Active Dec 2026)**\n"
            "    - Combines **13 design skills**, **8 MCP tools** (`6` FDE MCP + `2` **[Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp)**), **[Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)**, **Azure Retail Prices**, AWS comparisons, and editable Draw.io diagrams, plus an `Entra ID` + **Foundry IQ** Enterprise pilot.\n"
            "3. **Governance &amp; Anti-Pattern Pitfall**: Avoid one-off local hacks never upstreamed or permanent vendor “rental dependency”; treat `azure-fde` as an **early-stage MIT pilot**, never send private data to its anonymous public edition, and verify AI-cited designs with human review and evals (**[Promptfoo](https://www.promptfoo.dev/docs/intro/)**, **[Arize Phoenix](https://arize.com/docs/phoenix)**).\n\n"
            "👉 [**Explore the dedicated Forward Deployed Engineering (FDE) hub &amp; MCP config →**](forward-deployed-engineering.md#architectural-blueprint-forward-deployed-engineering-fde-and-ai-assisted-field-architecture-workflows) · [**AI Engineering Roadmap →**](ai-engineering.md) · [**Post-Scrum &amp; Converging Roles →**](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Human-in-the-Loop PR Review With GitHub Copilot CLI: Agents Review First, Humans Verify Last\n\n"
            "!!! info \"Terminal-Native PR Loop: Copilot CLI First Pass → Local Branch Checkout → Human Live Verify → Gated Merge\"\n"
            "    Clear accumulating PR queues directly from the terminal with **[GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli)**: let the agent perform the first-pass diff review against `.github/copilot-instructions.md` and `AGENTS.md`, mount the PR branch locally (`gh pr checkout <N>`), **verify the live UI/behavior yourself** (such as active menu tab switching), and squash-merge under GitHub **[Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)** and **[`CODEOWNERS`](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)**. "
            "Featured official training (~40 min): **[Foundations of Agentic AI in GitHub — Microsoft Learn (EN)](https://learn.microsoft.com/en-us/training/modules/foundations-agentic-ai/)** · **[ES](https://learn.microsoft.com/es-es/training/modules/foundations-agentic-ai/)**. "
            "Expand below or read the terminal runbook and review contract in **[Git and GitHub](git.md#architectural-blueprint-human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">GitHub Copilot CLI · Git &amp; CI/CD Pipeline · Human-in-the-Loop PR Review · Local Checkout Verify · Rulesets &amp; CODEOWNERS · Microsoft Learn (~40 min)</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_github_copilot_cli_pr_review_human_in_the_loop.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [🎓 Microsoft Learn Module (~40 min) ↗](https://learn.microsoft.com/en-us/training/modules/foundations-agentic-ai/){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🤖 Expand Human-in-the-Loop PR Review With GitHub Copilot CLI &amp; Agent Supervision Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Agent-First, Human-Last PR Review With GitHub Copilot CLI and GitHub Control Plane by Nubenetes](images/nubenetes_github_copilot_cli_pr_review_human_in_the_loop.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_github_copilot_cli_pr_review_human_in_the_loop.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: GitHub Copilot CLI Human-in-the-Loop PR Review\" }\n\n"
            "</div>\n\n"
            "1. **5-Stage Terminal Loop (`Agents Review First, Humans Verify Last`)**: Triage queued PRs via `gh pr list`/`diff`, run **[GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli)** first-pass review against `.github/copilot-instructions.md` &amp; `AGENTS.md`, check out locally (`gh pr checkout <N>`), verify live behavior yourself (e.g., active menu tab switching), and squash-merge (`gh pr merge`) from the terminal.\n"
            "2. **GitHub as System of Record &amp; Control Plane ([Microsoft Learn: Foundations of Agentic AI in GitHub, ~40 min](https://learn.microsoft.com/en-us/training/modules/foundations-agentic-ai/) · [ES](https://learn.microsoft.com/es-es/training/modules/foundations-agentic-ai/))**: Combine repo instructions, scoped CLI tool approvals, human runtime checks, and non-bypassable **[Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)** + **[`CODEOWNERS`](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)** + CI status checks for safe, traceable SDLC workflows.\n"
            "3. **Production Pitfall to Avoid**: Never merge blindly on a static AI \"LGTM\" — LLMs routinely miss interactive UI state regressions, responsive layout glitches, and subtle business-logic bugs that take 30 seconds to catch when running the checked-out branch locally.\n\n"
            "👉 [**Explore the full 5-Stage PR loop, terminal runbook &amp; Microsoft Learn guide in Git and GitHub →**](git.md#architectural-blueprint-human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Git Workflow Discipline: 5 Common Git Mistakes to Avoid and Recovery Guardrails\n\n"
            "!!! info \"Atomic Commits, Protected main, Safe Shared History, Staged Diff Audits and Verified Conflict Resolution\"\n"
            "    Prevent the five everyday Git anti-patterns that slow reviews, break `git bisect`, leak stray files, and corrupt shared branches: keep commits atomic (**`git add -p`** + **`git diff --staged`**), protect `main` with **[GitHub Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)**, use **[`git revert`](https://git-scm.com/docs/git-revert)** on shared history (**`--force-with-lease`** for private PR branches + **`git reflog`** recovery), and build/test after every conflict merge. "
            "Expand below or read the recovery matrix, daily runbook, and `~/.gitconfig` snippet in **[Git and GitHub](git.md#architectural-blueprint-git-workflow-discipline-5-common-mistakes-to-avoid-and-production-recovery-guardrails)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Git Workflow · Atomic Commits · Protected main &amp; PRs · --force-with-lease · git reflog · Post-Conflict Tests</span>\n\n"
            "  <div class=\"devops-stack-actions\" markdown=\"1\">\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_git_workflow_5_common_mistakes_guardrails.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" } [📄 Official Git Docs ↗](https://git-scm.com/book/en/v2/Git-Branching-Rebasing){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🔀 Expand Git Workflow Discipline: 5 Common Mistakes &amp; Recovery Guardrails Blueprint</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Git Workflow Discipline: 5 Common Mistakes to Avoid and Production Recovery Guardrails by Nubenetes](images/nubenetes_git_workflow_5_common_mistakes_guardrails.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_git_workflow_5_common_mistakes_guardrails.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Git Workflow Discipline — 5 Common Mistakes to Avoid\" }\n\n"
            "</div>\n\n"
            "1. **Atomic Commits &amp; Staged Diff Audits**: Replace monolithic commits and blind `git add .` with targeted staging (**`git add -p`** / `git add src/`), `git status`, and **[`git diff --staged`](https://git-scm.com/docs/git-diff)** so reviews stay fast, `.env`/debug artifacts stay out, and `git bisect` stays deterministic.\n"
            "2. **Protected `main` &amp; Safe History Rewrites**: Gate trunk via short-lived PR branches and **[GitHub Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)**. Use **[`git revert`](https://git-scm.com/docs/git-revert)** on shared branches; reserve rebases for private branches pushed with **[`--force-with-lease`](https://git-scm.com/docs/git-push)** and recover lost local commits with **[`git reflog`](https://git-scm.com/docs/git-reflog)**.\n"
            "3. **Production Pitfall — Clean Markers ≠ Working Code**: Resolving conflict markers only satisfies Git syntax. Always run `git diff --check`, build/compile, and execute the relevant test suite before committing a merge or rebase — and enable `pull.ff=only` plus `merge.conflictStyle=zdiff3` locally.\n\n"
            "👉 [**Explore the full 5-mistake matrix, recovery runbook &amp; ~/.gitconfig snippet in Git and GitHub →**](git.md#architectural-blueprint-git-workflow-discipline-5-common-mistakes-to-avoid-and-production-recovery-guardrails)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### AI-Era Delivery Blueprint: Microsoft Engineering Productivity Ecosystem Across 8 SDLC Workflows and MCP Governance\n\n"
            "!!! info \"Code Faster. Check Everything. Govern the Agents. — 25+ Microsoft and GitHub AI Capabilities Organized by Workflow\"\n"
            "    Cut through Microsoft's overlapping AI developer tooling by mapping **25+ capabilities across 8 workflows**: **[GitHub Copilot](https://github.com/features/copilot)** (`App`, `CLI`, `Code Review`, `SDK`), **Coding Agents** (`Cloud Agent`, `Jira`, `Linear`), **IDEs** (`VS Code`, `Visual Studio 2026`, `Codespaces`), **Code Security** (`Autofix`, `Secret Protection`, `Dependabot`), **[Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)** (`Agent Service`, `Evaluations`, `Agent Optimizer`), **DevOps** (`Actions`, `Azure Pipelines`, `azd`), **Operations** (`Azure SRE Agent`, `Health Models`, `App Insights`), and **Platform/MCP Guardrails** (`ADO MCP`, `Dev Box`, `Entra MCP Firewall`, `Enterprise MCP`). "
            "Expand below or inspect the full GA/Preview matrix and `microsoft-agentic-sdlc-guardrails.yaml` in **[DevOps](devops.md#architectural-blueprint-microsoft-ai-engineering-productivity-ecosystem-8-sdlc-workflows-validation-gates-and-agent-governance)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Microsoft Dev Productivity · 25+ Tools · 8 SDLC Workflows · GitHub Copilot · Foundry · Azure SRE Agent · Entra MCP Firewall</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_microsoft_engineering_productivity_25_ai_tools_sdlc.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧩 Expand Microsoft AI Engineering Productivity Ecosystem (25+ Tools, 8 Workflows &amp; Guardrails)</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Microsoft Tools for Engineering Productivity — 8 AI-Era SDLC Workflows by Nubenetes](images/nubenetes_microsoft_engineering_productivity_25_ai_tools_sdlc.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_microsoft_engineering_productivity_25_ai_tools_sdlc.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Microsoft Tools for Engineering Productivity\" }\n\n"
            "</div>\n\n"
            "1. **Code, Delegate &amp; Build Across 4 Workflows (`Copilot` · `Coding Agents` · `IDEs` · `Microsoft Foundry`)**: Pair parallel `Copilot App` sessions, terminal `CLI`, and async `Cloud`/`Jira`/`Linear` issue-to-PR agents with `VS Code` agent mode, `Visual Studio 2026`, `Codespaces`, and `Foundry` (`Agent Service`, `Evaluations`, `Agent Optimizer` preview).\n"
            "2. **Validate, Ship &amp; Operate (`Code Security` · `DevOps` · `Operations`)**: Balance generation velocity with `Copilot Code Review`, `Autofix`, `Secret Protection`, and `Dependabot`, ship via `GitHub Actions`/`Azure Pipelines`/`azd`, and run 24/7 investigation with `Azure SRE Agent` + `Health Models` + OpenTelemetry `App Insights`.\n"
            "3. **Platform Guardrails &amp; Pitfall to Avoid (`Entra MCP Firewall`, `ADO/Enterprise MCP`, `Dev Box`)**: Never scale autonomous coding or ops agents without scoped permissions, human approval on remediations, and multi-turn evals — **Code faster. Check everything. Govern the agents.**\n\n"
            "👉 [**Explore the full 8-workflow table &amp; `microsoft-agentic-sdlc-guardrails.yaml` in DevOps →**](devops.md#architectural-blueprint-microsoft-ai-engineering-productivity-ecosystem-8-sdlc-workflows-validation-gates-and-agent-governance)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Engineering Culture and Hiring Blueprint: Beyond Culture Fit — Avoiding Yes-Men Teams and the Dead Sea Effect\n\n"
            "!!! info \"Replace Affinity-Bias Vibe Checks With Structured Work Samples, Culture Add and DORA Generative Culture\"\n"
            "    Hiring someone just because they feel familiar breeds echo chambers — especially in IT consulting and enterprise engineering, where *\"culture fit\"* often quietly translates to *\"don't challenge leadership or client SOWs.\"* Grounded in **[Lauren Rivera's Kellogg research](https://www.kellogg.northwestern.edu/academics-research/faculty/rivera_lauren/)**, **[DORA Generative Culture](https://dora.dev/capabilities/generative-organizational-culture/)**, and **[Google re:Work structured interviewing](https://rework.withgoogle.com/intl/en/guides/hiring-use-structured-interviewing)**, this blueprint maps the 4-stage **Dead Sea Effect** cascade and gives leaders a **30-day reset playbook**. "
            "Expand below or read the full rubric and YAML template in **[Interview Questions](interview-questions.md#architectural-blueprint-beyond-culture-fit-anti-echo-chamber-hiring-generative-it-culture-and-the-dead-sea-effect)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">Culture Add · Structured Interviews · DORA Westrum · Dead Sea Effect · IT Consulting &amp; Engineering Role Evolution</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_anti_echo_chamber_it_hiring_culture_add.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧭 Expand Beyond Culture Fit: Anti-Echo-Chamber IT Hiring, Dead Sea Effect &amp; 30-Day Playbook</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Beyond Culture Fit — Anti-Echo-Chamber Hiring, Generative IT Culture and the Dead Sea Effect by Nubenetes](images/nubenetes_anti_echo_chamber_it_hiring_culture_add.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_anti_echo_chamber_it_hiring_culture_add.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Beyond Culture Fit and Generative IT Culture\" }\n\n"
            "</div>\n\n"
            "1. **Empirical Affinity Bias &amp; the 4-Stage Cascade ([Kellogg Research](https://www.kellogg.northwestern.edu/academics-research/faculty/rivera_lauren/))**: More than half of 120 elite consulting, banking, and law evaluators ranked cultural similarity over competence; rejecting productive dissent turns ARBs and client scoping into rubber stamps until market shifts or outages blindside the team.\n"
            "2. **Structured Work Samples &amp; DORA Generative Culture ([Google re:Work](https://rework.withgoogle.com/intl/en/guides/hiring-use-structured-interviewing), [OPM](https://www.opm.gov/policy-data-oversight/assessment-and-selection/other-assessment-methods/work-samples-and-simulations/), [DORA Westrum](https://dora.dev/capabilities/generative-organizational-culture/))**: Require independent written scorecards before debrief, replace vibe rounds with RFC/debugging work samples, rotate a **Designated Dissenter**, run **[Pre-Mortems](https://www.atlassian.com/team-playbook/plays/pre-mortem)**, and enforce **[blameless postmortems](https://sre.google/sre-book/postmortem-culture/)**.\n"
            "3. **2026 AI-Era Production Pitfall — Yes-Men + Sycophantic LLMs**: Losing top talent hurts, *but retaining passive mediocrity that stays only for lack of options is far worse*. In an era where AI assistants default to agreeing with the prompt, compliant teams ship confident hallucinations and flawed client specs at machine speed.\n\n"
            "👉 [**Explore the full comparison matrix, `hiring-rubric.yaml` &amp; 30-day reset in Interview Questions →**](interview-questions.md#architectural-blueprint-beyond-culture-fit-anti-echo-chamber-hiring-generative-it-culture-and-the-dead-sea-effect)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "### Engineering Leadership Blueprint: Silent Talent Attrition — Protecting Maker Flow, Autonomy and Authentic Recognition\n\n"
            "!!! info \"Top Talent Leaves Drop by Drop Through Friction Debt — Not Suddenly Over a Competitor Salary Bump\"\n"
            "    Pay is usually the *exit ramp*, not the trigger. High performers disengage across four predictable stages (**High Agency → Idea Withdrawal → Risk Silence → Resignation**) when overloaded with unproductive meetings, micromanaged on trivia, and rewarded with indifference or extra broken work (**performance punishment**). Grounded in **[DevEx](https://getdx.com/research/devex-what-actually-drives-productivity/)**, **[DORA Well-Being](https://dora.dev/capabilities/well-being/)**, **[Google Project Oxygen](https://rework.withgoogle.com/intl/en/guides/managers-research-behind-great-managers)**, and **[SRE Eliminating Toil](https://sre.google/sre-book/eliminating-toil/)**, this blueprint codifies a practical retention system. "
            "Expand below or adapt `team-operating-agreement.yaml` in **[Project Management Methodology](project-management-methodology.md#architectural-blueprint-silent-engineering-attrition-eliminating-meeting-overload-micromanagement-and-performance-punishment)**.\n\n"
            "<div class=\"devops-stack-showcase\" markdown=\"1\">\n"
            "  <div class=\"devops-stack-toolbar\" markdown=\"1\">\n\n"
            "<span class=\"devops-stack-badge\">DevEx &amp; Flow State · DORA Well-Being · Anti-Micromanagement · Performance Punishment · Engineering Role Evolution</span>\n\n"
            "[🔍 Open Full-Page Diagram ↗](images/nubenetes_silent_talent_attrition_devex_autonomy_retention.svg){: .devops-stack-fullscreen target=\"_blank\" rel=\"noopener noreferrer\" }\n\n"
            "  </div>\n"
            "  <div class=\"devops-stack-guide\" markdown=\"1\">\n\n"
            "<details class=\"devops-stack-details\" markdown=\"1\">\n"
            "<summary class=\"devops-stack-summary\">🧠 Expand Silent Engineering Attrition: 3 Push-Out Vectors, Disengagement Ladder &amp; 4-Pillar Retention System</summary>\n\n"
            "<div class=\"devops-stack-visual\" markdown=\"1\">\n\n"
            "[![Silent Engineering Attrition — Why Top Talent Leaves Drop by Drop by Nubenetes](images/nubenetes_silent_talent_attrition_devex_autonomy_retention.svg){: .devops-stack-image .devops-stack-image--agentic-9l }](images/nubenetes_silent_talent_attrition_devex_autonomy_retention.svg){: .devops-stack-link target=\"_blank\" rel=\"noopener noreferrer\" title=\"Click to open full-page diagram: Silent Engineering Attrition and DevEx Retention\" }\n\n"
            "</div>\n\n"
            "1. **3 Silent Push-Out Drivers &amp; the 4-Stage Disengagement Ladder**: Unproductive meeting inflation, suffocating micromanagement, and zero recognition erode high performers from **High Agency → Idea Withdrawal → Risk Silence → \"Sudden\" Resignation**.\n"
            "2. **4-Pillar DevEx &amp; DORA Retention System ([DevEx](https://getdx.com/research/devex-what-actually-drives-productivity/), [GitLab Async](https://handbook.gitlab.com/handbook/company/culture/all-remote/meetings/), [SRE Toil](https://sre.google/sre-book/eliminating-toil/))**: Cap IC meetings (`< 20%`), protect `≥ 2` no-meeting maker blocks/week, lead via SLOs/ADRs/CI gates instead of surveillance, rotate toil equitably, and track quarterly `DevEx` + `DORA Well-Being` pulses.\n"
            "3. **2026 AI-Era Pitfall — Risk Silence &amp; Wasted Senior Leverage**: Never mistake a burnt-out architect's silence in design reviews for \"alignment,\" and never punish reliable engineers by dumping broken legacy work on them — uninterrupted senior judgment is what keeps AI-accelerated delivery safe.\n\n"
            "👉 [**Explore the full 4-stage ladder, `team-operating-agreement.yaml` &amp; official research in Project Management Methodology →**](project-management-methodology.md#architectural-blueprint-silent-engineering-attrition-eliminating-meeting-overload-micromanagement-and-performance-punishment)\n\n"
            "</details>\n\n"
            "  </div>\n"
            "</div>\n\n"
            "## The Cloud Native Universe We Track\n\n"
            f"<center markdown=\"1\">\n\n{mosaic_html}\n\n</center>\n\n"
            "<p class=\"v2-mosaic-bridge\">🎬 Want playable deep dives from these creators alongside <strong>@nubenetes</strong> masterclasses and podcasts? <a href=\"/videos/\"><strong>Explore the Agentic Video Hub &rarr;</strong></a></p>\n\n"
            # Label Heatmap: full tag cloud sized by resource count, deep-linking
            # to the matching section on the Technical Tags page (cross-page).
            f"{index_heatmap}"
            "---\n\n"
            "**Reference:** [📐 {{BP_TOTAL}} Architecture Blueprints](blueprints.md) · "
            "[🗺️ Full Topic Map](topic-map.md) · "
            "[📐 Methodology &amp; Maturity Taxonomy](methodology.md) · "
            "[🎥 Agentic Video Hub](videos/index.md) · "
            "[🤖 llms-full.txt](/llms-full.txt) · "
            "[📦 JSON Catalog](/api/index.json)\n"
        )

        # Extract structured blueprint catalog for /blueprints/, /api/blueprints.json & llms.txt,
        # auto-populate all homepage blueprint count tokens, render v2-docs/blueprints.md, and
        # add loading="lazy" decoding="async" to SVG images nested inside folded blocks.
        self._blueprints_catalog = extract_blueprints_catalog(index_md)
        bp_total = len(self._blueprints_catalog)
        index_md = build_curated_homepage_markdown(index_md, self._blueprints_catalog)
        tracks_band = index_md.split("## Foundations, Kubernetes and Multi-Cloud Security", 1)[1].split(
            "## The Cloud Native Universe We Track", 1
        )[0]
        h3_blocks = re.split(r"^###\s+", tracks_band, flags=re.MULTILINE)[1:]
        bp_homepage_total = len(h3_blocks)
        bp_open = 0
        for h3_block in h3_blocks:
            has_open_attr = any(re.search(r"\bopen\b", tag) for tag in re.findall(r"<details\b[^>]*>", h3_block))
            outside_block = re.sub(r"<details\b.*?</details>", "", h3_block, flags=re.DOTALL)
            has_outside_img = bool(re.search(r"<img\b|!\[", outside_block))
            if has_open_attr or has_outside_img:
                bp_open += 1
        bp_folded = bp_homepage_total - bp_open

        from collections import Counter
        bp_track_counts = Counter(int(bp["track_number"]) for bp in self._blueprints_catalog)
        index_md = (
            index_md
            .replace("{{BP_TOTAL}}", str(bp_total))
            .replace("{{BP_HOMEPAGE_TOTAL}}", str(bp_homepage_total))
            .replace("{{BP_OPEN}}", str(bp_open))
            .replace("{{BP_FOLDED}}", str(bp_folded))
        )
        for t_num in range(1, max(bp_track_counts.keys(), default=8) + 2):
            index_md = index_md.replace(f"{{{{BP_TRACK_{t_num}}}}}", str(bp_track_counts.get(t_num, 0)))

        blueprints_md = render_blueprints_gallery_md(self._blueprints_catalog)
        bp_path = os.path.join(V2_DIR, "blueprints.md")
        existing_bp = ""
        if os.path.exists(bp_path):
            with open(bp_path, "r", encoding="utf-8") as f:
                existing_bp = f.read()
        if blueprints_md != existing_bp:
            with open(bp_path, "w", encoding="utf-8") as f:
                f.write(blueprints_md)

        # Keep Quick-Nav blueprint count in docs/overrides/main.html synchronized automatically.
        overrides_path = os.path.join("docs", "overrides", "main.html")
        if os.path.exists(overrides_path):
            with open(overrides_path, "r", encoding="utf-8") as f:
                overrides_src = f.read()
            overrides_updated = re.sub(
                r"Architecture Blueprints \(\d+\)",
                f"Architecture Blueprints ({bp_total})",
                overrides_src,
            )
            overrides_updated = re.sub(
                r"All \d+ Blueprints Gallery",
                f"All {bp_total} Blueprints Gallery",
                overrides_updated,
            )
            if overrides_updated != overrides_src:
                with open(overrides_path, "w", encoding="utf-8") as f:
                    f.write(overrides_updated)

        # Build blueprint & companion video lookups per V2 category slug
        bp_by_slug: Dict[str, List[Dict]] = {}
        for bp in self._blueprints_catalog:
            raw_deep = str(bp.get("deep_dive_url") or "").strip()
            path_part = raw_deep.partition("#")[0].strip("/")
            if path_part:
                bp_by_slug.setdefault(path_part, []).append(bp)
        video_tracks_by_slug = get_category_video_tracks()

        def _inject_lazy_in_folded(match):
            block = match.group(0)
            return re.sub(
                r'\{:\s*([^}]*?\.devops-stack-image[^}]*?)\s*\}',
                lambda am: am.group(0) if "loading=" in am.group(1) else f'{{: {am.group(1)} loading="lazy" decoding="async" }}',
                block,
            )

        index_md = re.sub(
            r'<details class="devops-stack-details" markdown="1">.*?</details>',
            _inject_lazy_in_folded,
            index_md,
            flags=re.DOTALL,
        )
        index_md = collapse_excess_blank_lines(inject_svg_intrinsic_dimensions(index_md))

        # Group by dimension (shared by the Topic Map directory page below).
        # Skip non-nav redirect stubs and uncategorized so /topic-map/ stays clean.
        dim_groups = {}
        for f_name, info in data.items():
            slug_check = f_name[:-3] if f_name.endswith(".md") else f_name
            if slug_check in self.redirect_only_merges or slug_check == "uncategorized":
                continue
            dim_groups.setdefault(info["dim"], []).append(f_name)

        with open(os.path.join(V2_DIR, "index.md"), "w") as f:
            f.write(index_md)

        # --- Topic Map: full category directory in a multi-column grid -----------
        def _count_links(node):
            total = len(node.get("__links__", []))
            for k, v in node.items():
                if k != "__links__" and isinstance(v, dict):
                    total += _count_links(v)
            return total

        # Resource-density heatmap: a true colour matrix (distinct from the
        # size-based Label cloud on the index/Tags pages). One tile per category,
        # grouped by the same strategic dimensions as the directory below, with
        # tile warmth encoding how many AI-curated resources it holds. Counts span
        # ~1..160, so a LOG scale is used to avoid collapsing everything into the
        # lowest bucket. Six levels map onto .th-1..6.
        cat_counts = {f_name: _count_links(info["content"]) for f_name, info in data.items()}
        _all_counts = [c for c in cat_counts.values() if c > 0] or [1]
        _hmin, _hmax = math.log(min(_all_counts)), math.log(max(_all_counts))

        def _topic_heat(count):
            if count <= 0:
                return 1
            if _hmax == _hmin:
                return 3
            return 1 + round((math.log(count) - _hmin) / (_hmax - _hmin) * 5)  # 1..6

        active_dims = [dim for dim in self.dimensions.keys() if dim in dim_groups]
        total_cats = sum(len(dim_groups[dim]) for dim in active_dims)

        heatmap_md = (
            "## Resource Density Heatmap\n\n"
            "Each tile is a category; the warmer the colour, the more AI-curated "
            "resources it holds. A fast read of where the Cloud Native ecosystem's "
            "depth concentrates — click any tile to open its page.\n\n"
            "<div class=\"topic-heatmap\">\n"
            "<div class=\"topic-heatmap__legend\">"
            "<span class=\"topic-heatmap__cap\">Fewer</span>"
            "<span class=\"topic-heatcell th-1\"></span>"
            "<span class=\"topic-heatcell th-2\"></span>"
            "<span class=\"topic-heatcell th-3\"></span>"
            "<span class=\"topic-heatcell th-4\"></span>"
            "<span class=\"topic-heatcell th-5\"></span>"
            "<span class=\"topic-heatcell th-6\"></span>"
            "<span class=\"topic-heatmap__cap\">More</span>"
            "</div>\n"
        )
        for dim in active_dims:
            esc_dim = html.escape(dim, quote=True)
            heatmap_md += f"<div class=\"topic-heatmap__row\" data-dim=\"{esc_dim}\">\n"
            heatmap_md += f"<div class=\"topic-heatmap__dim\">{dim}</div>\n"
            heatmap_md += "<div class=\"topic-heatmap__cells\">\n"
            for f in sorted(dim_groups[dim], key=lambda x: cat_counts[x], reverse=True):
                count = cat_counts[f]
                lvl = _topic_heat(count)
                slug = f[:-3] if f.endswith(".md") else f
                heatmap_md += (
                    f"<a class=\"topic-heatcell th-{lvl}\" href=\"/{slug}/\" "
                    f"data-dim=\"{esc_dim}\" "
                    f"title=\"{data[f]['title']} — {count} resources\">"
                    f"<span class=\"topic-heatcell__name\">{data[f]['title']}</span>"
                    f"<span class=\"topic-heatcell__n\">{count}</span></a>\n"
                )
            heatmap_md += "</div>\n</div>\n"
        heatmap_md += "</div>\n\n"

        tm_dim_pills = "".join(
            f'    <button type="button" class="v2-pill" data-tm-dim="{html.escape(dim, quote=True)}" aria-pressed="false">'
            f'<span class="v2-pill-label">{html.escape(dim)}</span>'
            f'<span class="v2-pill-count">{len(dim_groups[dim])}</span></button>\n'
            for dim in active_dims
        )
        tm_controls_md = (
            '<div class="nb-tm-controls" markdown="0">\n'
            '  <div class="nb-hub-controls__top">\n'
            '    <div class="v2-search-wrapper">\n'
            '      <label for="nb-tm-search" class="visually-hidden">Search categories and dimensions</label>\n'
            f'      <input type="search" id="nb-tm-search" class="v2-search-input" placeholder="Search {total_cats} categories across {len(active_dims)} dimensions (e.g. kubernetes, sovereign, lakehouse, mcp)..." autocomplete="off" />\n'
            '      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>\n'
            '      <button type="button" id="nb-tm-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>\n'
            '    </div>\n'
            f'    <span class="nb-hub-status" role="status" aria-live="polite">Showing <strong id="nb-tm-visible">{total_cats}</strong> of <strong id="nb-tm-total">{total_cats}</strong> categories</span>\n'
            '    <button type="button" id="nb-tm-reset" class="v2-reset-btn" hidden>Reset</button>\n'
            '  </div>\n'
            '  <div class="nb-tm-pills" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter categories by strategic dimension">\n'
            f'    <button type="button" class="v2-pill active" data-tm-dim="all" aria-pressed="true"><span class="v2-pill-label">All Dimensions</span><span class="v2-pill-count">{total_cats}</span></button>\n'
            + tm_dim_pills +
            '  </div>\n'
            '</div>\n\n'
            '<div id="nb-tm-empty" class="nb-hub-empty" hidden markdown="0">\n'
            '  <p>No categories match the active search or dimension filter.</p>\n'
            '  <button type="button" id="nb-tm-empty-reset" class="v2-reset-btn">Reset filters</button>\n'
            '</div>\n\n'
        )

        topic_md = (
            "---\n"
            "description: \"The complete Nubenetes V2 directory: every curated Kubernetes, "
            "Cloud Native and DevOps category by strategic dimension, with resource counts.\"\n"
            "search:\n"
            "  exclude: true\n"
            "---\n"
            "# Topic Map\n\n"
            "!!! tip \"The complete Nubenetes V2 directory\"\n"
            "    Every curated category across all strategic dimensions, with the number of "
            "AI-selected resources in each. Looking for the landing page? Back to the "
            "[**2026 Vision**](/).\n\n"
            + tm_controls_md +
            heatmap_md +
            "## Full Category Directory\n\n"
            "<div class=\"topic-map-grid\" markdown=\"1\">\n\n"
        )
        for dim in active_dims:
            esc_dim = html.escape(dim, quote=True)
            topic_md += f"<section class=\"topic-map-dim\" data-dim=\"{esc_dim}\" markdown=\"1\">\n\n"
            # h2 (not h3): the page H1 is "Topic Map", so dimensions must
            # increment by one level (markdownlint MD001). Also gives the
            # right-hand TOC a clean per-dimension index.
            topic_md += f"## {dim}\n\n"
            for f in sorted(dim_groups[dim]):
                count = _count_links(data[f]["content"])
                topic_md += f"- **[{data[f]['title']}](./{f})** <span class=\"topic-count\">{count}</span>\n"
            topic_md += "\n</section>\n\n"
        topic_md += "</div>\n"
        with open(os.path.join(V2_DIR, "topic-map.md"), "w") as f:
            f.write(topic_md)

        # --- Methodology: maturity taxonomy + technical impact reference ---------
        methodology_md = (
            "---\n"
            "description: \"How Nubenetes V2 classifies and ranks resources: the maturity "
            "taxonomy and technical impact (star) scoring used across the Elite portal.\"\n"
            "---\n"
            "# Methodology\n\n"
            "!!! abstract \"How Nubenetes V2 classifies and ranks resources\"\n"
            "    The reference legends below explain the maturity tags and the technical "
            "impact (star) scores applied to every resource in the portal.\n\n"
            "## The Maturity Taxonomy\n\n"
            "To ensure industrial-grade precision, every resource in V2 is classified using our proprietary 5-tier maturity system:\n\n"
            "| Tag | Description | Engineering Context |\n"
            "| :--- | :--- | :--- |\n"
            "| <a href=\"/tags/#de-facto-standard\"><span class=\"md-tag md-tag--success\">[DE FACTO STANDARD]</span></a> | The industry baseline. | Tools like Kubernetes, Terraform, or Prometheus that define the current architecture. |\n"
            "| <a href=\"/tags/#enterprise-stable\"><span class=\"md-tag md-tag--success\">[ENTERPRISE-STABLE]</span></a> | Battle-tested and reliable. | Proven solutions with strong community and commercial support. |\n"
            "| <a href=\"/tags/#emerging\"><span class=\"md-tag md-tag--warning\">[EMERGING]</span></a> | The cutting edge. | High-potential tools and patterns (e.g., AI Agents, MCP) shaping the future. |\n"
            "| <a href=\"/tags/#guide\"><span class=\"md-tag md-tag--secondary\">[GUIDE]</span></a> | Strategic knowledge. | High-quality tutorials, architectural deep-dives, and decision matrices. |\n"
            "| <a href=\"/tags/#case-study\"><span class=\"md-tag md-tag--secondary\">[CASE STUDY]</span></a> | Real-world evidence. | Practical implementations and architectural lessons from production environments. |\n"
            "| <a href=\"/tags/#community-tool\"><span class=\"md-tag md-tag--info\">[COMMUNITY-TOOL]</span></a> | Open-source ecosystem. | Valuable community-driven tools that enrich the ecosystem but may not have enterprise-grade support. |\n"
            "| <a href=\"/tags/#legacy\"><span class=\"md-tag md-tag--critical\">[LEGACY]</span></a> | Historical context. | Established tools that are being replaced or are primarily for maintaining older stacks. |\n"
            "| <a href=\"/tags/#spanish-content\"><span class=\"md-tag md-tag--warning\">[SPANISH CONTENT]</span></a> | Localized knowledge. | Resources in Spanish preserved for native speakers while indexed in English (Mandate 10). |\n\n"
            "## Technical Impact (Relevance Score)\n\n"
            "The stars accompanying each resource represent its **Technical Impact** and **Architectural Relevance** for a 2026 Senior Architect:\n\n"
            "| Impact | Level | Meaning | Visual Code |\n"
            "| :---: | :--- | :--- | :--- |\n"
            "| 🌟🌟🌟🌟🌟 | **Platinum Standard** | Critical industry foundation. Essential knowledge for any Cloud Native architecture. | `==[Highlighted Link]==` |\n"
            "| 🌟🌟🌟🌟 | **Gold Standard** | Highly recommended. Proven value and significant community/enterprise momentum. | `**[Bold Link]**` |\n"
            "| 🌟🌟🌟 | **Silver Standard** | Solid technical reference. Useful for specific use cases or established patterns. | Standard Link |\n"
            "| 🌟🌟 | **Bronze Standard** | Interesting alternative or niche tool. Good to have in the toolkit for specific scenarios. | Standard Link |\n"
            "| 🌟 | **Reference Only** | Basic documentation or historical reference without major current impact. | Standard Link |\n"
        )
        
        generate_ai_engineering_chart()
        generate_devops_big_picture_svg()
        generate_ai_big_picture_svg()
        generate_ai_gateways_svg()
        generate_k8s_stop_signals_svg()
        _ai_eng_blueprints = get_ai_engineering_blueprints()

        with open(os.path.join(V2_DIR, "methodology.md"), "w") as f: f.write(methodology_md)

        special_file_set = {sa["file"] for sa in self.special_assets_rules.get("special_assets", [])}
        archive_exempt_pages = special_file_set | {"introduction.md", "about.md", "ocp3.md", "agentic-ai-stack.md"}

        async def _render_link_group(links_list: List[Dict], is_intro: bool, allow_archive: bool) -> str:
            if not allow_archive:
                out = ""
                for l in links_list:
                    out += await self._render_single_link(l, is_intro)
                return out
            active_links = []
            historical_links = []
            for l in links_list:
                if self._is_historical_item(l):
                    historical_links.append(l)
                else:
                    active_links.append(l)
            # Only collapse historical references when there is a meaningful mix of active and legacy items
            if len(active_links) < 2 or len(historical_links) < 2:
                out = ""
                for l in links_list:
                    out += await self._render_single_link(l, is_intro)
                return out
            out = ""
            for l in active_links:
                out += await self._render_single_link(l, is_intro)
            out += f"\n??? archive \"Historical and Legacy References ({len(historical_links)} pre-2022 or legacy items)\"\n\n"
            for l in historical_links:
                rendered = await self._render_single_link(l, False)
                rendered_lines = rendered.rstrip("\n").split("\n")
                for idx_line, r_line in enumerate(rendered_lines):
                    if idx_line == 0:
                        out += "    " + r_line.lstrip() + "\n"
                    else:
                        out += "      " + r_line.lstrip() + "\n"
            out += "\n"
            return out

        async def render_node(node, depth, base_slug, used_headers, is_intro=False, allow_archive=True, impact_sort=True):
            md = ""
            _fallback_names = {"general reference", "miscellaneous", "other", "standard reference", "uncategorized"}

            def _node_stats(sub):
                links = list(sub.get("__links__", []))
                for k, v in sub.items():
                    if k != "__links__" and isinstance(v, dict):
                        sub_links, _ = _node_stats(v)
                        links.extend(sub_links)
                return links, len(links)

            child_items = [(n, s) for n, s in node.items() if n != "__links__" and isinstance(s, dict)]
            if impact_sort and len(child_items) > 1:
                def _sec_sort_key(pair):
                    sec_name, sub_node = pair
                    clean_low = clean_toc_text(sec_name).lower()
                    is_fb = 1 if clean_low in _fallback_names else 0
                    all_l, total_l = _node_stats(sub_node)
                    de_facto = sum(1 for x in all_l if "[DE FACTO STANDARD]" in (x.get("tags") or []) or (x.get("stars") or 0) >= 5)
                    elite = sum(1 for x in all_l if (x.get("stars") or 0) >= 4)
                    fresh = sum(
                        1 for x in all_l
                        if str(x.get("year") or "").strip() in ("2025", "2026")
                        or str(x.get("gh_pushed") or "").strip()[:4] in ("2025", "2026")
                    )
                    score = de_facto * 5 + elite * 2 + min(fresh, 10) + min(total_l, 15) * 0.2
                    return (is_fb, -score, sec_name.lower())
                child_items.sort(key=_sec_sort_key)
            else:
                child_items.sort(key=lambda pair: pair[0])

            for name, subnode in child_items:
                clean_name = clean_toc_text(name)
                
                # Mandate 30: MD024 - Deduplicate headings to prevent Linter errors
                h_name = clean_name
                counter = 1
                while h_name in used_headers:
                    h_name = f"{clean_name} ({counter})"
                    counter += 1
                used_headers.add(h_name)
                
                slug = f"{base_slug}-{h_name.lower().replace(' ', '-')}"
                # MD025: Ensure only one H1. Main title is H1, so internal headers start at H2 (depth + 3)
                header_level = min(6, depth + 3) 
                md += f"{'#' * header_level} {h_name}\n\n"
                
                if depth == 1 and "__links__" in subnode: 
                    md += await self._generate_comparison_table(subnode["__links__"])
                
                md += await render_node(subnode, depth + 1, slug, used_headers, is_intro, allow_archive, impact_sort=impact_sort)
            
            if "__links__" in node and depth >= 0:
                md += await _render_link_group(node["__links__"], is_intro, allow_archive)

            # Move unclassified/orphan links ("## Standard Reference") to the bottom
            # so curated domain sections and high-impact standards always lead the page.
            if "__links__" in node and depth == -1:
                orphan_links = node["__links__"]
                if orphan_links:
                    md += "## Standard Reference\n\n"
                    md += await _render_link_group(orphan_links, is_intro, allow_archive)
                    md += "\n"
            return md

        compact_exempt_files = special_file_set | {"jenkins.md", "introduction.md", "about.md", "other-awesome-lists.md", "agentic-ai-stack.md"}
        alpha_order_files = {"other-awesome-lists.md", "introduction.md", "about.md", "jenkins.md", "agentic-ai-stack.md"}

        for f_name, info in data.items():
            _slug_check = f_name[:-3] if f_name.endswith(".md") else f_name
            if _slug_check in self.redirect_only_merges or _slug_check == "uncategorized":
                continue
            used_headers = {info['long_title']} # Mandate 30: MD024 - Pre-populate with H1 to avoid duplicates
            # Formulate V1 counterpart link dynamically
            v1_link = f"/v1/{f_name.replace('.md', '/')}"
            # Unique per-page SEO meta description (front-matter) so each page no
            # longer falls back to the identical global site_description. Material
            # emits it as <meta name="description"> + og:description. Enrich it with
            # the page's top resource names (long-tail keywords), filtering out
            # URL/path-like titles for readability; fall back to a clean template.
            def _collect_links(node, acc):
                if "__links__" in node:
                    acc.extend(node["__links__"])
                for _k, _v in node.items():
                    if _k != "__links__" and isinstance(_v, dict):
                        _collect_links(_v, acc)
                return acc
            _page_links = _collect_links(info["content"], [])
            _page_links.sort(
                key=lambda x: (
                    -(x.get("stars") or 0),
                    -(int(x["year"]) if str(x.get("year", "")).isdigit() else 0),
                    (x.get("title") or "").lower(),
                    (x.get("url") or "").lower(),
                )
            )
            _names, _seen_names = [], set()
            for _l in _page_links:
                _nm = nuclear_strip(str(_l.get("title", "")))
                # Drop emojis/stars and edge punctuation that leak into titles.
                _nm = re.sub(r'[\U0001F000-\U0001FAFF☀-➿⭐⭕️]', '', _nm)
                _nm = re.sub(r'\s+', ' ', _nm).strip(" -–—·:|")
                _low = _nm.lower()
                if not (3 <= len(_nm) <= 26):
                    continue
                if "/" in _nm or "http" in _low or any(d in _low for d in (".com", ".io", ".org", ".net", ".dev", ".sh", ".ai", ".xyz")):
                    continue
                if _low in _seen_names:
                    continue
                _seen_names.add(_low)
                _names.append(_nm)
                if len(_names) >= 2:
                    break
            _seo_title = str(info.get('title') or info['long_title'])[:60].strip()
            if len(_names) >= 2:
                _seo_desc = (
                    f"Top {_seo_title} resources for 2026, AI-ranked: {', '.join(_names)} and more "
                    f"— curated Cloud Native tools, guides and references."
                )
            else:
                _seo_desc = (
                    f"Curated, AI-ranked {_seo_title} resources for the 2026 Cloud Native "
                    f"architect: top-tier tools, guides and references ({info['dim']})."
                )
            _seo_desc = _seo_desc.replace("\\", " ").replace('"', "'").replace("\n", " ").strip()
            if len(_seo_desc) > 165:
                _seo_desc = _seo_desc[:162].rsplit(" ", 1)[0].rstrip(" ,;:—-") + "."
            _total_page_count = len(_page_links)
            _fresh_page_count = sum(
                1 for _l in _page_links
                if str(_l.get("year") or "").strip() in ("2025", "2026")
                or str(_l.get("gh_pushed") or "").strip()[:4] in ("2025", "2026")
            )
            _freshness_state = "active" if _fresh_page_count > 0 else "historical"
            _okf_title = re.sub(r'[\U0001F000-\U0001FAFF☀-➿⭐⭕️]', '', str(info.get("long_title") or info.get("title") or "")).strip()
            _okf_title = (_okf_title or str(info.get("title") or "")).replace("\\", " ").replace('"', "'").strip()
            _okf_dim = str(info.get("dim") or "Architectural Foundations").replace("\\", " ").replace('"', "'").strip()
            _hub_slug = f_name.replace(".md", "")
            _page_bps = bp_by_slug.get(_hub_slug, [])
            _page_videos = video_tracks_by_slug.get(_hub_slug, [])[:3]
            _cncf_page_count = sum(
                1 for _l in _page_links
                if str(_l.get("cncf_status") or "").strip().lower() in ("graduated", "incubating", "sandbox")
            )
            _search_boost_yaml = ""
            if _hub_slug in self.subpage_hubs or _page_bps or _total_page_count >= 100:
                _search_boost_yaml = "search:\n  boost: 2\n"

            # Build compact Category Intelligence Bar (every stat chip is an actionable link)
            _dim_href = f"/topic-map/?dim={quote(info['dim'])}"
            _intel_chips = [
                f'<a class="v2-intel-chip v2-intel-chip--dim" href="{html.escape(_dim_href, quote=True)}" title="Explore all {html.escape(info["dim"], quote=True)} categories">{html.escape(info["dim"])}</a>',
            ]
            if _total_page_count > 0:
                _intel_chips.append(
                    f'<a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>{_total_page_count}</strong> Curated</a>'
                )
            else:
                _intel_chips.append(f'<span class="v2-intel-chip"><strong>0</strong> Curated</span>')
            if _fresh_page_count > 0:
                _intel_chips.append(
                    f'<a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>{_fresh_page_count}</strong> Fresh (2025–2026)</a>'
                )
            if _cncf_page_count > 0:
                _intel_chips.append(
                    f'<a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>{_cncf_page_count}</strong> CNCF</a>'
                )
            if _page_bps:
                _bp_word = "Blueprint" if len(_page_bps) == 1 else "Blueprints"
                _intel_chips.append(f'<a class="v2-intel-chip v2-intel-chip--bp" href="{{{{__BP_FIRST_ANCHOR__}}}}">📐 {len(_page_bps)} {_bp_word} ↓</a>')
            if (_page_bps or _total_page_count >= 20) and _total_page_count > 0:
                _intel_chips.append(f'<a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter {_total_page_count} Links ↓</a>')

            _media_row_html = ""
            if _page_videos:
                _vlinks = " · ".join(
                    f'<a href="{html.escape(v["url"], quote=True)}">{html.escape(v["title"])}</a>'
                    for v in _page_videos
                )
                _media_row_html = (
                    f'\n<div class="v2-cat-intel__media">'
                    f'🎥 <strong>Companion Masterclasses:</strong> {_vlinks} · '
                    f'<a class="v2-intel-media__all" href="/videos/">Video Hub →</a>'
                    f'</div>'
                )

            _intel_bar = (
                f'<div class="v2-cat-intel" markdown="0">\n'
                f'<div class="v2-cat-intel__stats">'
                f'{"".join(_intel_chips)}'
                f'<a class="v2-intel-v1" href="{html.escape(v1_link, quote=True)}" target="_blank" rel="noopener">📚 V1 Archive ↗</a>'
                f'</div>'
                f'{_media_row_html}\n'
                f'</div>\n\n'
            )

            md = (
                f"---\n"
                f"type: curation-hub\n"
                f"okf_version: \"0.3\"\n"
                f"name: \"{_okf_title}\"\n"
                f"dimension: \"{_okf_dim}\"\n"
                f"resource_count: {_total_page_count}\n"
                f"fresh_2025_2026_count: {_fresh_page_count}\n"
                f"trust: verified\n"
                f"freshness: {_freshness_state}\n"
                f"provenance: \"https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/{f_name}\"\n"
                f"description: \"{_seo_desc}\"\n"
                f"{_search_boost_yaml}"
                f"---\n"
                f"# {info['long_title']}\n\n"
                f"{_intel_bar}"
            )

            # Provider hub: surface the substantial sub-pages that remain after
            # consolidation so the landing page is a navigable index, not a stub.
            if _hub_slug in self.subpage_hubs:
                _children = [
                    (c, lbl) for (c, lbl) in self.subpage_hubs[_hub_slug]
                    if (f"{c}.md" in data) or os.path.exists(os.path.join(V2_DIR, f"{c}.md"))
                ]
                if _children:
                    _child_links = " · ".join(f"[{lbl}]({c}.md)" for (c, lbl) in _children)
                    md += (
                        f"!!! abstract \"Deep-Dive Topic Pages\"\n"
                        f"    {_child_links}\n\n"
                    )

            # In-page Markdown Table of Contents intentionally omitted.
            # The MkDocs Material theme renders a native, sticky "On this page" TOC
            # (right sidebar) from the headings below, so a duplicated Markdown TOC
            # only added redundant scroll — extreme on large pages (e.g. 250+ links).
            # See v2-mkdocs.yml (toc.integrate removed) and static/v2_filter.js (?v=2.9.12).

            if f_name == "introduction.md":
                md += "## Vision 2026\n\n!!! quote \"The Evolution of Autonomy\"\n    From manual curation to agentic intelligence.\n\n### Ecosystem Map\n\n\n```mermaid\n%%{init: {'themeVariables': {'fontSize': '14px'}, 'flowchart': {'htmlLabels': false, 'padding': 14}}}%%\ngraph TD\n    A[\"Foundations\"] --> B[\"AI & Intelligence\"]\n    A --> C[\"Hardened Infra\"]\n    B --> D[\"Agentic Curation\"]\n    C --> E[\"Enterprise Stability\"]\n    D --> F[\"Nubenetes Portal\"]\n    E --> F\n```\n\n\n"

            if f_name == "about.md":
                md += (
                    "## The Nubenetes Engineering Manifest\n\n"
                    "!!! quote \"The Positive Sum Game\"\n"
                    "    ==*\"Open Source is most successful when is played as a positive sum game\" (Sarah Novotny)*==\n\n"
                    "<div class=\"video-embed-grid\">\n"
                    f"  <div class=\"video-embed\">{self._render_lazy_video_embed('GZl7N8sXyEo', 'Cowboy Bebop - Tank!')}</div>\n"
                    f"  <div class=\"video-embed\">{self._render_lazy_video_embed('t_hdOVsdRSE', 'Jimmy Sax - Time')}</div>\n"
                    "</div>\n\n"
                    "### 1. The Genesis: Munich 2018\n"
                    "Nubenetes was forged in the internals of a massive Cloud Native transformation for a **major multinational car manufacturer** in Munich. Coordinating hundreds of microservices, thousands of developers, and millions of end-users taught us a fundamental truth: **Standardization, Automation, and GitOps are not \"best practices\"—they are survival requirements.**\n\n"
                    "!!! quote \"The Standardization Thesis\"\n"
                    "    ==*\"Kubernetes is not for application development but for platform development. Its magic is in enterprise standardization, not app portability.\"*== — **[Kelsey Hightower](https://www.techrepublic.com/article/kubernetes-magic-is-in-enterprise-standardization-not-app-portability)**\n\n"
                    "    This is the core insight Nubenetes was built on. Kubernetes' real value is not app portability—it is a **standardized platform substrate** that lets an entire organization build on common ground, eliminating per-team snowflakes and person-dependent silos.\n\n"
                    "### 2. Our Engineering Philosophy\n"
                    "We reject technical obfuscation as a competitive advantage. Solutions that are \"the hard way\" by design do not scale and create fragile, person-dependent silos. \n\n"
                    "!!! abstract \"2.1. Correctness by Design\"\n"
                    "    We believe in doing DevOps correctly through the **GitOps pattern**. Automation without correctness is just faster failure. This architectural rigor ensures enterprise-grade stability at scale.\n\n"
                    "!!! abstract \"2.2. The Scientific Method\"\n"
                    "    We build bridges based on **evidence**, not politics or hype. If a solution cannot be empirically verified and automated, it is a liability. Engineers rely on evidence to solve problems.\n\n"
                    "#### 2.3. Anti-Bikeshining: Abstractions over Reinvention\n"
                    "We prioritize established frameworks and enterprise standards over ad-hoc, unmaintainable tooling. Reinventing the wheel is often a symptom of misaligned incentives in the IT sector.\n\n"
                    "#### 2.4. Avoiding Engineering Anti-Patterns\n"
                    "We combat the culture of **Promotion-Based Development (PBD)**, where complexity is manufactured for personal career visibility rather than business value. \n\n"
                    "  - [Promotion-Based Development: A Fast Track to Mediocrity](https://vadimkravcenko.com/shorts/promotion-based-development/) <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Dissects how rewarding \"shiny new things\" over battle-tested stability leads to fragile architectures.\n"
                    "  - [Reddit: The Reality of Promotion-Driven Development](https://www.reddit.com/r/ExperiencedDevs/comments/pw6vuv/promotion_driven_development) <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A raw, evidence-based discussion from senior engineers on the industry's most common misaligned incentives.\n\n"
                    "### 3. The Architectural North Star\n"
                    "We advocate for decoupled, maintainable architectures that survive the test of time and organizational growth.\n\n"
                    "  - [Domain-Driven Design (DDD) for Microservices](https://learn.microsoft.com/en-us/azure/architecture/microservices/model/domain-analysis) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The foundational blueprint for defining service boundaries based on business domains rather than technical layers.\n"
                    "  - [Hexagonal Architecture (Ports and Adapters)](https://medium.com/@sandeepsharmaster/modernize-your-cloud-microservices-apps-hexagonal-architecture-769696494c0) <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Decoupling the application core from external infrastructure (Databases, APIs, UI) to ensure high testability and vendor neutrality.\n\n"
                    "### 4. Comparative Maturity Framework\n\n"
                    "| Principle | Strategic Focus | Primary Toolset | Architectural Impact |\n"
                    "| :--- | :--- | :--- | :--- |\n"
                    "| **DevOps** | Automation & Frequency | CI/CD Pipelines | Operational Speed |\n"
                    "| **GitOps** | ==Correctness & Drift Control== | Git + Kubernetes | ==Enterprise Stability== |\n"
                    "| **SRE** | Reliability & Prevention | Observability | Scalable Quality |\n\n"
                    "#### 4.1. SRE vs. DevOps Responsibility Matrix\n\n"
                    "| **Site Reliability Engineer (SRE) team** | **Developers** | **Operations team** |\n"
                    "| :--- | :--- | :--- |\n"
                    "| Provide and teach effective use of platform tooling to empower developers to be self-sufficient | Treat SREs as application operation partners, not only as first responders to incidents | Provide self-service platform deployment and observability, and enable visibility into ramifications of actions |\n"
                    "| Document clear escalation paths for developers struggling in production | Turn to ops teams for the \"paved path\" or centralized developer control plane | Provide opinionated \"paved path\" platform or developer control plane (DCP), but allow developers to swap platform components if they also want to be accountable |\n\n"
                    "### 5. Strategic Standards and Cultural Shifts\n"
                    "Engineering excellence is as much about **culture** as it is about code. These foundational resources define the strategic landscape of modern Cloud Native organizations:\n\n"
                    "  - [The Agile Manifesto](https://agilemanifesto.org) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The primary root of modern iterative development and the shift away from monolithic planning.\n"
                    "  - [Google: SRE vs. DevOps — Competing Standards or Close Friends?](https://cloud.google.com/blog/products/gcp/sre-vs-devops-competing-standards-or-close-friends) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An essential blueprint for understanding the symbiotic relationship between reliability engineering and delivery speed.\n"
                    "  - [The 4 Levels of GitOps Maturity](https://cloudnativenow.com/features/the-4-levels-of-gitops-maturity) <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A roadmap for evolving from manual deployments to a fully automated, self-healing state.\n"
                    "  - [Necessary Culture Change with GitOps](https://itnext.io/necessary-culture-change-with-gitops-2c63f4fe9604) <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> — Dissects the organizational friction and the necessary mindset shift required to adopt declarative infrastructure.\n\n"
                    "#### 5.1. Red Hat's Standardization Thesis\n"
                    "Industry momentum has aligned behind Kubernetes as the **de facto orchestration standard** for Linux® containers—choosing it means running the standard regardless of which cloud providers are in your future. The following perspectives, gathered in [Red Hat's approach to Kubernetes](https://www.redhat.com/en/solutions/kubernetes-approach), articulate why standardization—not novelty—is the strategic win:\n\n"
                    "| Insight | Source |\n"
                    "| :--- | :--- |\n"
                    "| *\"Given the difficulty of navigating the cloud-native ecosystem, especially the one around Kubernetes, there is a high demand for **easy-to-administer development platforms** that deliver applications in Kubernetes-managed containers.\"* | [OMDIA](https://www.redhat.com/en/solutions/kubernetes-approach) |\n"
                    "| *\"Choosing Kubernetes means you'll be running the **de facto standard** regardless of which cloud environments and providers are in your future.\"* | [CNCF Survey 2019](https://www.redhat.com/en/solutions/kubernetes-approach) |\n"
                    "| *\"It's not just enough to do Kubernetes. **You do need to do CI/CD.** You need to use alerting. You need to understand how the security model of the cloud and your applications interplay.\"* | [Clayton Coleman](https://www.redhat.com/en/solutions/kubernetes-approach) — Senior Distinguished Engineer, Red Hat |\n"
                    "| *\"Kubernetes is scalable. It helps develop applications faster. It does hybrid and multicloud. These are not just technology buzzwords, they're real, legitimate business problems.\"* | [Brian Gracely](https://www.redhat.com/en/solutions/kubernetes-approach) — Director, Product Strategy, Red Hat OpenShift |\n"
                    "| *\"Our job is to **make it easier and easier to use**, either from an ops point of view or a developer point of view—while acknowledging it is complex, because we're solving a complex problem.\"* | [Chris Wright](https://www.redhat.com/en/solutions/kubernetes-approach) — Chief Technology Officer, Red Hat |\n\n"
                    "### 6. Scaling with Evidence: DORA and Value Streams\n"
                    "We advocate for data-driven engineering management to avoid the trap of \"gut-feeling\" decision making.\n\n"
                    "  - [Driving DevOps with Value Stream Management](https://www.infoq.com/articles/DevOps-value-stream) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Dissects how to align microservice delivery with business outcomes through flow metrics.\n"
                    "  - [Better Metrics for Building High Performance Teams](https://www.infoq.com/articles/better-metrics-team-performance) <span class='md-tag md-tag--warning'>[EMERGING]</span> — Beyond LOC and commits: using DORA metrics to cultivate a culture of systemic stability.\n\n"
                    "### 7. Technical Leadership and The 'Glue' Factor\n"
                    "True seniority is measured by the ability to hold teams together through communication and shared context.\n\n"
                    "  - [Being Glue](https://noidea.dog/glue) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An industry-standard analysis of the essential, non-coding technical tasks that ensure project success.\n"
                    "  - [How Big Tech Runs Tech Projects](https://blog.pragmaticengineer.com/project-management-at-big-tech) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A seminal critique of ceremonial Scrum versus result-oriented engineering pragmatism.\n"
                    "  - [Martin Fowler: Retrospectives Antipatterns](https://martinfowler.com/articles/retrospective-antipatterns.html) <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Essential guide for transforming team feedback loops from blame games into architectural improvement cycles.\n\n"
                    "### 8. Meritocracy and Careers in 2026\n"
                    "We advocate for a technical sector where quality and evidence-based decisions take precedence over corporate politics.\n\n"
                    "  - [HBR: Stop Hiring for Culture Fit](https://hbr.org/2019/11/stop-hiring-for-culture-fit) <span class='md-tag md-tag--warning'>[EMERGING]</span> — A critical perspective on how \"culture fit\" often hides bias and hinders technical innovation.\n"
                    "  - [Defining Day-2 Operations](https://dzone.com/articles/defining-day-2-operations) <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Shifts the focus from the excitement of the first deployment to the long-term reality of maintaining production stability.\n\n"
                    "#### 8.1. Automation Anxiety\n"
                    "A human barrier to adoption deserves naming. Sysadmins and engineers may carry a personal fear about adopting automation, since much of their typical day revolves around the very manual tasks and processes that automation promises to eliminate. **Automation anxiety** is the fear that if these tasks can be handled by automated tools, there will no longer be any reason to keep a person in that role—and nobody likes being automated out of a job.\n\n"
                    "This fear is largely unfounded, however: automating manual tasks **frees up people's time** that can instead be spent on more innovative, more strategic, and higher-value projects. The cattle service model does not eliminate engineers—it elevates them from repetitive operators to platform builders.\n\n"
                    "### 9. The 2026 Vision: Agentic Intelligence\n"
                    "Nubenetes has evolved from a historical manual archive into an **Agentic Knowledge Graph**. \n\n"
                    "#### 9.1. V1 Archive (Exhaustive)\n"
                    "Preserves historical context, the original curator's voice, and every technically valid link discovered since 2018. It serves as the foundational truth for the entire ecosystem.\n\n"
                    "#### 9.2. V2 Elite Portal (Distilled)\n"
                    "An O'Reilly-style technical library where 18k+ resources are filtered, ranked by impact, and enriched with AI-driven architectural summaries for high-speed reference.\n\n"
                    "### 10. DevOps Demystified: Role Ambiguity and the OpsDev Pivot\n"
                    "DevOps has suffered significant semantic dilution, often misused as a catch-all role. We define DevOps as the engineering of pipelines and Infrastructure as Code (IaC) using standard tooling under a **cattle service model**, rather than ad-hoc script-writing or monitoring development. A DevOps specialist is not a general full-stack developer who handles QA and Ops on the side. To eliminate confusion, the term **OpsDev** is often a more accurate representation of this infrastructure-first engineering discipline.\n\n"
                    "### 11. The Certification Trap vs. Empirical Skill\n"
                    "While certifications like CKA are prominent on CVs, they are frequently utilized by recruiters as an artificial filter. True engineering value is built by doing—writing automated, testable, and declarative GitOps pipelines, rather than mastering manual CLI execution. Relying purely on certifications often encourages memorizing exam patterns over learning design abstractions. Seniority is measured by empirical evidence and day-2 operational stability, not exam certificates.\n\n"
                    "> *\"I am a big fan of the scientific method. Engineers do not build bridges from a right or left perspective... hello! I have a problem, can you help me? Engineers rely on evidence.\"* — **Mark Stevenson**\n\n"
                    "---\n\n"
                )


            _compact_tree = self._compact_content_tree(info["content"], f_name, compact_exempt_files)
            _body = await render_node(
                _compact_tree,
                -1,
                f_name.replace(".md", ""),
                used_headers,
                is_intro=(f_name == "introduction.md" or f_name == "about.md"),
                allow_archive=(f_name not in archive_exempt_pages),
                impact_sort=(f_name not in alpha_order_files),
            )
            # Mark boundary so v2_filter.js scopes search/filter/sort strictly to curated links
            # (leaving blueprints, comparison matrices, and Essential Picks above untouched).
            if _body.strip():
                _body = '<div id="curated-resources" class="v2-resources-start"></div>\n\n' + _body

            # Build Essential Picks strip + Top Tools & OSS Projects matrix on content-rich hubs
            _essential_block = ""
            _picks_exempt = {"introduction.md", "about.md", "other-awesome-lists.md", "matrix-table.md", "faq.md"}
            if f_name not in _picks_exempt and _total_page_count >= 12:
                _candidates = []
                for _l in _page_links:
                    _st = int(_l.get("stars") or 0)
                    _tags_s = set(_l.get("tags") or [])
                    _cncf_s = str(_l.get("cncf_status") or "").strip().lower()
                    _summ = str(_l.get("ai_summary") or _l.get("description") or "").strip()
                    if is_boilerplate_summary(_summ):
                        continue
                    if _st >= 4 or "[DE FACTO STANDARD]" in _tags_s or _cncf_s in ("graduated", "incubating"):
                        _candidates.append(_l)

                _picks = []
                _seen_pick_urls = set()
                _host_counts: Dict[str, int] = {}
                _repo_seen = set()
                for _l in _candidates:
                    _u_clean = self._clean_display_url(_l.get("url", ""))
                    if _u_clean in _seen_pick_urls:
                        continue
                    _host = ""
                    _repo_key = ""
                    try:
                        _parsed = urlsplit(_u_clean)
                        _host = _parsed.netloc.lower().replace("www.", "")
                        if _host == "github.com":
                            _segs = [s for s in _parsed.path.split("/") if s]
                            if len(_segs) >= 2:
                                _repo_key = f"{_segs[0].lower()}/{_segs[1].lower()}"
                    except Exception:
                        _host = ""
                    if _repo_key:
                        if _repo_key in _repo_seen:
                            continue
                        _repo_seen.add(_repo_key)
                    elif _host:
                        if _host_counts.get(_host, 0) >= 2:
                            continue
                        _host_counts[_host] = _host_counts.get(_host, 0) + 1
                    _seen_pick_urls.add(_u_clean)
                    _picks.append(_l)
                    if len(_picks) >= 6:
                        break

                _oss_tools = []
                _oss_seen = set()
                for _l in _page_links:
                    _u_clean = self._clean_display_url(_l.get("url", ""))
                    if _u_clean in _oss_seen:
                        continue
                    _is_gh = "github.com/" in _u_clean.lower()
                    _cncf_s = str(_l.get("cncf_status") or "").strip().lower()
                    _gh_n = int(_l["gh_stars"]) if str(_l.get("gh_stars", "")).isdigit() else 0
                    _st = int(_l.get("stars") or 0)
                    if (_is_gh or _cncf_s in ("graduated", "incubating", "sandbox")) and (_st >= 4 or _gh_n >= 300 or _cncf_s):
                        _oss_seen.add(_u_clean)
                        _oss_tools.append(_l)
                _oss_tools.sort(
                    key=lambda x: (
                        -(int(x["gh_stars"]) if str(x.get("gh_stars", "")).isdigit() else 0),
                        -(int(x.get("stars") or 0)),
                        str(x.get("title") or "").lower(),
                    )
                )
                _oss_tools = _oss_tools[:8]

                if len(_picks) >= 3:
                    _cards_html = []
                    for _p in _picks:
                        _pu = html.escape(self._clean_display_url(_p.get("url", "")), quote=True)
                        _pt = nuclear_strip(str(_p.get("title") or ""))
                        if not _pt:
                            _pt = _pu.rstrip("/").split("/")[-1] or "Resource"
                        _pm = self._primary_maturity_tag(_p)
                        _pcncf = str(_p.get("cncf_status") or "").strip().lower()
                        _badge_label = f"CNCF {_pcncf.upper()}" if _pcncf in ("graduated", "incubating", "sandbox") else _pm.strip("[]")
                        _gh_fmt = self._format_gh_stars(_p.get("gh_stars"))
                        _yr = str(_p.get("year") or "").strip()
                        _meta_parts = []
                        if _gh_fmt:
                            _meta_parts.append(f"⭐ {_gh_fmt}")
                        elif (_p.get("stars") or 0) > 0:
                            _meta_parts.append("🌟" * int(_p.get("stars") or 0))
                        if _yr.isdigit():
                            _meta_parts.append(_yr)
                        _meta_str = " · ".join(_meta_parts)
                        _desc_raw = str(_p.get("ai_summary") or _p.get("description") or "").replace("\n", " ").strip()
                        _desc_raw = re.sub(r"[`*_]{1,3}", "", _desc_raw)
                        if len(_desc_raw) > 150:
                            _desc_raw = _desc_raw[:147].rsplit(" ", 1)[0] + "..."
                        _cards_html.append(
                            f'<article class="v2-pick-card">\n'
                            f'  <div class="v2-pick-card__head">'
                            f'<span class="v2-pick-card__badge">{html.escape(_badge_label)}</span>'
                            f'<span class="v2-pick-card__meta">{html.escape(_meta_str)}</span>'
                            f'</div>\n'
                            f'  <div class="v2-pick-card__title"><a href="{_pu}" target="_blank" rel="noopener noreferrer">{html.escape(_pt)}</a></div>\n'
                            f'  <p class="v2-pick-card__desc">{html.escape(_desc_raw)}</p>\n'
                            f'</article>'
                        )
                    _essential_block = (
                        "\n## Essential Picks\n\n"
                        '<div class="v2-top-picks" markdown="0">\n'
                        + "\n".join(_cards_html)
                        + "\n</div>\n\n"
                    )
                    if len(_oss_tools) >= 5:
                        _matrix_lines = [
                            '??? abstract "Top Tools and Open Source Projects Matrix"',
                            "    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |",
                            "    | :--- | :--- | :---: | :---: | :---: | :--- |",
                        ]
                        for _t in _oss_tools:
                            _tu = self._clean_display_url(_t.get("url", ""))
                            _tt = nuclear_strip(str(_t.get("title") or "Project")).replace("|", "-")
                            _tcncf = str(_t.get("cncf_status") or "").strip().title()
                            _tmat = f"CNCF {_tcncf}" if _tcncf else self._primary_maturity_tag(_t).strip("[]").title()
                            _tstars = self._format_gh_stars(_t.get("gh_stars")) or "N/A"
                            _tpush = str(_t.get("gh_pushed") or "")[:7]
                            if not (len(_tpush) == 7 and _tpush[:4].isdigit()):
                                _tpush = "N/A"
                            _tlic = str(_t.get("gh_license") or "").strip()
                            if _tlic.upper() in ("", "N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN", "OTHER"):
                                _tlic = "N/A"
                            _trole = str(_t.get("ai_summary") or _t.get("description") or "").replace("\n", " ").replace("|", "-").strip()
                            if len(_trole) > 95:
                                _trole = _trole[:92].rsplit(" ", 1)[0] + "..."
                            _trole = _trole or "Cloud Native reference"
                            _matrix_lines.append(f"    | [{_tt}]({_tu}) | {_tmat} | {_tstars} | {_tpush} | {_tlic} | {_trole} |")
                        _essential_block += "\n".join(_matrix_lines) + "\n\n"
                    _body = _essential_block + _body
            
            if f_name == "jenkins.md":
                dsl_injection = """
!!! info "Jenkins Configuration as Code (CasC) Architectural Reference"
    To design a robust, modern, and reproducible Jenkins infrastructure in 2026, you must understand the distinction and interplay between the three complementary Configuration-as-Code layers.
    
    ### 1. The Controller Layer: [Jenkins Configuration as Code (JCasC)](https://plugins.jenkins.io/configuration-as-code)
    Managing the controller's settings, plugin installations, and credentials via the web UI creates operational snowflakes. JCasC solves this by defining the entire controller configuration in declarative YAML files.
    - **Key Resources**:
        - [Official JCasC Plugin 🌟](https://plugins.jenkins.io/configuration-as-code) — The entry point for declaring your Jenkins configuration in YAML.
        - [Example of JCasC for Kubernetes 🌟](https://github.com/figaw/configuration-as-code-jenkins-k8s) — A practical bootstrap reference.
        - [Read-only Jenkins Configuration 🌟](https://www.jenkins.io/blog/2020/05/25/read-only-jenkins-announcement/) — Lock down the UI configuration screens using JEP-224 to enforce CasC immutability.
    
    ### 2. The Job Generation Layer: [Job DSL Plugin](https://plugins.jenkins.io/job-dsl)
    If you have hundreds of repositories, manually creating Jenkins jobs is non-viable. The Job DSL plugin allows you to describe Jenkins jobs programmatically using a Groovy-based DSL.
    - **Key Resources**:
        - [Job DSL Plugin 🌟](https://plugins.jenkins.io/job-dsl) — Programmatic job generation.
        - [Jenkins Job DSL API Reference 🌟](https://jenkinsci.github.io/job-dsl-plugin) — Comprehensive API reference documentation.
        - [Guide: Jenkins Jobs as Code with Groovy DSL 🌟](https://tech.gogoair.com/jenkins-jobs-as-code-with-groovy-dsl-c8143837593a) — A step-by-step introduction.
    
    ### 3. The Pipeline Execution Layer: [Jenkins Declarative Pipeline](https://www.jenkins.io/solutions/pipeline)
    The execution steps of your build, test, and deploy pipeline belong in the application repository. The `Jenkinsfile` defines this using the Declarative Pipeline syntax, which provides a structured, version-controlled delivery flow.
    - **Key Resources**:
        - [Pipeline as Code with Jenkins 🌟](https://www.jenkins.io/solutions/pipeline) — Conceptual overview.
        - [Jenkinsfile Syntax Book 🌟](https://www.jenkins.io/doc/book/pipeline/jenkinsfile) — Official syntax and grammar reference.
        - [DZone Refcard: Declarative Pipeline with Jenkins 🌟](https://dzone.com/refcardz/declarative-pipeline-with-jenkins) — Quick reference sheet.
        - [Dzone Refcard: Continuous Delivery with Jenkins Pipeline 🌟](https://dzone.com/refcardz/continuous-delivery-with-jenkins-pipeline) — CD workflow design.

    ### 4. The Visual/User Interface Layer: [Pipeline Graph View Plugin](https://plugins.jenkins.io/pipeline-graph-view)
    With the official deprecation of the Blue Ocean plugin, the Pipeline Graph View plugin is the de-facto standard for interactive pipeline visualizations directly embedded in the native Jenkins UI.
    - **Key Resources**:
        - [Pipeline Graph View Plugin 🌟](https://plugins.jenkins.io/pipeline-graph-view) — The modern interactive UI to view execution graphs and stages.
        - [pipeline-graph-view-plugin repository 🌟](https://github.com/jenkinsci/pipeline-graph-view-plugin) — Open-source repository for the Pipeline Graph View project.

    ---
    💡 **Architectural Recommendation**: Use **JCasC** to set up the controller, **Job DSL** to generate your multibranch pipeline jobs automatically, and a **Declarative Jenkinsfile** inside each repo to define the build steps. Enrich the visual feedback loop by deploying the **Pipeline Graph View Plugin**, and lock the UI down to read-only mode to prevent configuration drift.
"""
                _body = _body.replace("### Configuration As Code\n\n", f"### Configuration As Code\n{dsl_injection}\n")
                
                pipeline_code_injection = """
!!! info "[Pipeline as Code with Jenkins: Architectural Core Principles](https://www.jenkins.io/solutions/pipeline)"
    As defined in the official [Jenkins Pipeline Book](https://www.jenkins.io/doc/book/pipeline), Jenkins is fundamentally an automation engine that supports diverse delivery patterns. Modeling your delivery workflow as a **Pipeline** adds a powerful set of automation capabilities:
    
    *   **Code**: Pipelines are implemented directly in code (usually a `Jenkinsfile`) and checked into version control, enabling peer code reviews and auditability.
    *   **Durable**: Pipelines are built to survive both planned and unplanned restarts of the Jenkins controller.
    *   **Pausable**: Pipelines can pause execution to wait for human approval or input before proceeding to deployment.
    *   **Versatile**: They naturally support complex real-world CD topologies, including parallel execution, looping, and fork/join patterns.
    *   **Extensible**: The Pipeline [DSL](https://en.wikipedia.org/wiki/Domain-specific_language) supports custom extensions (e.g., Shared Libraries) and integrations with external plugins.

!!! info "[Jenkins Pipeline Best Practices: Declarative, Scripted, and Shared Libraries](https://www.cloudbees.com/blog/top-10-best-practices-jenkins-pipeline-plugin)"
    Based on CloudBees' strategic guide: [Top 10 Jenkins Pipeline Best Practices](https://www.cloudbees.com/blog/top-10-best-practices-jenkins-pipeline-plugin):
    
    *   **Prefer Declarative Syntax**: Declarative syntax (introduced in 2017) is the modern standard. Many advanced features—such as matrix builds—are exclusively available in Declarative. Avoid legacy Scripted syntax (2014) unless absolutely necessary.
    *   **Use Shared Libraries to Avoid Inline Scripts**: Using `script` tags inside a Declarative pipeline is an anti-pattern. Instead of inline Groovy scripting, encapsulate complex logic as custom steps inside a version-controlled **Shared Library**.
    *   **Do Not Treat Shared Libraries as General Programming Projects**: Pipelines should only orchestrate CI tasks, not run complex business logic. Heavy computations or scripting inside a Shared Library execute on the Jenkins controller (master) rather than the build agents, causing severe memory leaks and performance bottlenecks.
    *   **Scripted Syntax Fallback**: Only resort to Scripted syntax when a task cannot be achieved using a combination of Declarative syntax and a custom Shared Library step.
    *   **Declarative inside Shared Libraries**: **Shared-libraries with scripted pipeline syntax are not recommended** since more custom coding involves more maintenance issues. Use **Declarative Pipeline Syntax** as much as possible inside your libraries.


!!! info "[Building Declarative Pipelines with OpenShift: Jenkinsfile as Code and Syntax Structures](https://www.redhat.com/en/blog/building-declarative-pipelines-openshift-dsl-plugin)"
    As detailed in Red Hat's engineering guide: [Building Declarative Pipelines with OpenShift DSL Plugin](https://www.redhat.com/en/blog/building-declarative-pipelines-openshift-dsl-plugin):
    
    *   **Jenkinsfiles as the De-Facto Standard**: Since Jenkins 2, Jenkinsfiles have quickly become the **de-facto standard for building continuous delivery pipelines**, allowing teams to track, review, audit, and manage the pipeline lifecycle inside source version control just like application code.
    *   **Scripted vs. Declarative Execution**: While the Groovy-based **scripted syntax** was the default in Jenkins 2, the **declarative syntax** (introduced in Jenkins 2.5) offers a simplified way to control all pipeline aspects. Ultimately, **both syntaxes translate to the same execution blocks** in Jenkins and achieve the same result.
    *   **Structure of Declarative Pipelines**: In its simplest form, a declarative pipeline is composed of an **`agent`** (defining the build executor/slave) and a series of **`stages`**, with each stage containing the specific **`steps`** to be executed.
"""
                _body = _body.replace("## CICD\n\n", f"## CICD\n{pipeline_code_injection}\n")
                
                _body = _body.replace(
                    "#### Docker Deployment\n\n",
                    "#### Docker Deployment\n\n"
                    "  - **[Official Jenkins Docker Image](https://github.com/jenkinsci/docker)** <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Official Docker templates and build scripts for Jenkins controllers.\n"
                    "  - **[jenkins-in-docker Swarm Cluster setup](https://github.com/shazChaudhry/docker-jenkins)** <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A reference setup demonstrating how to run scalable Jenkins workers inside a Docker Swarm environment.\n"
                )
                
                _body = _body.replace(
                    "#### Kubernetes Operators\n\n",
                    "#### Kubernetes Operators\n\n"
                    "  - **[Kubernetes Native Jenkins Operator](https://github.com/jenkinsci/kubernetes-operator)** <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Fully-featured Kubernetes Operator to manage Jenkins controllers declaratively.\n"
                    "  - **[Jenkins Operator documentation](https://jenkinsci.github.io/kubernetes-operator/)** <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> — Setup, configuration, backup and restore guides for Jenkins Operator.\n"
                )

                _body = _body.replace(
                    "#### Security and Hardening\n\n",
                    "#### Security and Hardening\n\n"
                    "  - **[Jenkins Security Guide](https://www.jenkins.io/doc/book/security/)** <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Official hardening guide for configuring access control, credentials, protocols, and plugins safely.\n"
                    "  - **[OWASP Jenkins Security Assessment](https://owasp.org/www-project-integration-standards/writeups/jenkins/)** <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Threat modeling and vulnerability checks to secure CI/CD pipelines.\n"
                )

                _body = _body.replace(
                    "#### Helm Deployments\n\n",
                    "#### Helm Deployments\n\n"
                    "  - **[Official Red Hat Jenkins Image for OpenShift](https://github.com/openshift/jenkins)** <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Red Hat's official repository containing container image templates, configurations, and plugins customized for OpenShift.\n"
                    "  - **[Deploy Helm charts with Jenkins on OpenShift 4](https://developers.redhat.com/articles/2021/05/24/deploy-helm-charts-jenkins-cicd-red-hat-openshift-4)** <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Practical Red Hat tutorial demonstrating Helm deployment orchestration within Jenkins pipelines on OpenShift.\n"
                )

                _body = _body.replace(
                    "#### Troubleshooting\n\n",
                    "#### Troubleshooting\n\n"
                    "  - **[CloudBees: Troubleshooting Jenkins Performance](https://support.cloudbees.com/hc/en-us/articles/204856094-Troubleshooting-Jenkins-Performance)** <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Exhaustive reference for debugging heap usage, thread dumps, garbage collection pauses, and pipeline serialization bottlenecks.\n"
                    "  - **[Jenkins Health Advisor by CloudBees](https://plugins.jenkins.io/jenkins-health-advisor-by-cloudbees/)** <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Automatically scans Jenkins controllers for known issues, security vulnerabilities, and performance anomalies.\n"
                )
                
                media_section = f"""
## Curated Slides and Videos

??? note "Jenkinsfile Runner slides. Click to expand!"

    <center markdown="1">

    <script async class="speakerdeck-embed" data-id="c8dea2f5571a4067868401e4316382af" data-ratio="1.77777777777778" src="https://speakerdeck.com/assets/embed.js" data-host="speakerdeck.com"></script>

    </center>

??? note "Cloudbees Flow Videos. Click to expand!"

    <center markdown="1">

    {self._render_lazy_video_embed("tuhGzaQx8gY", "CloudBees Flow Architectural Overview")}

    {self._render_lazy_video_embed("4RFlwU9klQ8", "CloudBees Flow Pipeline Walkthrough")}

    </center>
"""
                _body += media_section
                
                # Permanent Safeguard Validation (Mandate check)
                # Enforce that critical callout injections were successfully merged and did not fail silently due to heading schema drift.
                assert "Jenkins Configuration as Code (CasC) Architectural Reference" in _body, "Safety assertion failed: JCasC callout injection was skipped in V2 jenkins.md!"
                assert "Pipeline as Code with Jenkins: Architectural Core Principles" in _body, "Safety assertion failed: Jenkins Pipeline principles callout was skipped in V2 jenkins.md!"
                assert "Jenkins Pipeline Best Practices" in _body, "Safety assertion failed: Jenkins Pipeline best practices callout was skipped in V2 jenkins.md!"
                assert "Building Declarative Pipelines with OpenShift" in _body, "Safety assertion failed: OpenShift pipeline callout was skipped in V2 jenkins.md!"

            if f_name == "ai-agents-mcp.md":
                enterprise_ai_banner = """
!!! info "Dedicated Architectural Hub: Enterprise AI Platforms"
    For the complete comparative analysis, 7-dimension comparison matrix, strategic decision framework, and curated provider breakdown (Microsoft Azure AI Foundry, Amazon Bedrock and Bedrock AgentCore, Google Cloud Vertex AI and Agent Builder, Red Hat OpenShift AI, IBM watsonx, Databricks Mosaic AI, and Cloudflare Agents), explore the dedicated architectural hub:

    👉 [**Enterprise AI Platforms: Cloud AI Control Planes vs Kubernetes**](./enterprise-ai-platforms.md)

    - **Architectural Comparison**: Managed Public Cloud AI vs Hybrid Turnkey K8s AI vs DIY Kubernetes AI Stack.
    - **Strategic Decision Framework**: When Cloud AI Platforms Beat DIY Kubernetes (and When Kubernetes Wins).
    - **Provider Hubs**: Seamless hybrid integration with AKS, EKS, GKE, and OpenShift.
"""
                if "### Cloud AI Platforms\n\n" in _body:
                    _body = _body.replace("### Cloud AI Platforms\n\n", f"### Enterprise AI Platforms\n{enterprise_ai_banner}\n", 1)
                elif "## Enterprise AI Platforms and Managed Agentic Runtimes\n\n" in _body:
                    pass
                elif "## Cloud AI Platforms and Managed Agentic Runtimes\n\n" in _body:
                    _body = _body.replace("## Cloud AI Platforms and Managed Agentic Runtimes\n\n", f"## Enterprise AI Platforms and Managed Agentic Runtimes\n{enterprise_ai_banner}\n\n", 1)
                else:
                    _body = f"## Enterprise AI Platforms and Managed Agentic Runtimes\n{enterprise_ai_banner}\n\n" + _body
                assert "Dedicated Architectural Hub: Enterprise AI Platforms" in _body, "Safety assertion failed: Enterprise AI banner was skipped in V2 ai-agents-mcp.md!"

            if f_name == "ai-rag-okf.md":
                rag_okf_blueprint = """
## Architectural Comparison Matrix: RAG vs OKF vs GraphRAG vs Vectorless vs CAG vs Agent Memory

!!! info "The 2026 Layered Knowledge Stack"
    Production AI systems in 2026 no longer treat **Vector RAG** as a one-size-fits-all default. Instead, architects combine **Open Knowledge Format (OKF)** for high-trust canonical rules in Git, **Cache-Augmented Generation (CAG)** for bounded static context, **Vectorless Reasoning RAG (PageIndex)** for dense structured documents, **Contextual Hybrid RAG** for massive unstructured archives, **GraphRAG / LightRAG** for multi-hop synthesis, and **Persistent Agent Memory** (**Mem0**, **Graphiti**, **Letta**, **Cognee**) for evolving session state.

| Paradigm | Core Mechanism | Storage Backend | Best-Fit Workloads | Primary Trade-Off |
| :--- | :--- | :--- | :--- | :--- |
| **Open Knowledge Format (OKF)** | Deterministic navigation of Markdown + YAML frontmatter (`type`, provenance, trust, freshness) + relative links | Git repositories / plain files | High-trust canonical knowledge: schemas, KPI definitions, runbooks, architecture rules | Requires human or AI-assisted wiki curation; not suited for millions of raw unstructured logs |
| **Traditional / Hybrid Vector RAG** | Chunking + Dense Embeddings + BM25 Hybrid Search + Reranking (Contextual Retrieval) | Vector DBs (`Qdrant`, `Weaviate`, `Milvus`, `pgvector`) | Massive, fast-moving, unstructured corpora (support tickets, docs, knowledge bases) | Susceptible to semantic drift, chunk boundary loss, and continuous re-indexing overhead |
| **GraphRAG and LightRAG** | LLM entity/relation extraction + graph community summaries + dual-level traversal | Graph DB (`Neo4j`) or hybrid graph-vector stores | Multi-hop relational queries and global thematic synthesis across large corpora | Higher upfront indexing compute and LLM extraction cost (mitigated by LightRAG) |
| **Vectorless Tree RAG (PageIndex)** | Hierarchical Table-of-Contents tree built over documents + iterative LLM reasoning search | Tree JSON / document store (no vector DB) | Dense structured documents (10-K filings, legal contracts, technical specs) | Higher per-query reasoning latency than sub-50ms ANN vector lookups |
| **Cache-Augmented Generation (CAG)** | Preload full bounded corpus into LLM long-context window and reuse KV / Prompt Cache | Model KV Cache / Prompt Cache | Bounded, stable reference corpora fitting within context limits (<200K–1M tokens) | Bounded by model context window and cache TTL/storage cost |
| **Persistent Agent Memory** | Fact extraction, bi-temporal validity windows, and agent self-edited memory blocks | Temporal graph / hybrid store (`Mem0`, `Graphiti`, `Letta`) | Long-running personalized assistants and stateful multi-session enterprise agents | Needs explicit conflict resolution, privacy governance, and retention policies |

### The 2026 Hybrid Knowledge Stack Decision Framework

!!! success "Choosing the Right Layer for Each Knowledge Workload"
    1. **Layer 1 — Canonical Brain (OKF in Git):** Store authoritative schemas, business rules, compliance policies, and SRE runbooks as **OKF bundles** versioned in Git with explicit YAML `trust`, `provenance`, and `freshness` signals.
    2. **Layer 2 — Bounded Static Context (CAG / Prompt Caching):** When a reference manual or codebase subset fits within the prompt cache, preload it directly with **CAG** for zero retrieval error.
    3. **Layer 3 — Long-Tail Unstructured Search (Contextual Hybrid RAG / PageIndex):** Use **Contextual Retrieval** (dense + BM25 + reranker) for high-volume archives, or **PageIndex** for exact hierarchical precision over dense PDFs.
    4. **Layer 4 — Multi-Hop and Temporal State (GraphRAG + Agent Memory):** Layer **LightRAG / GraphRAG** for relational synthesis and **Graphiti / Mem0 / Letta** for time-aware agent memory across sessions.
    5. **Layer 5 — Live Operational Truth (MCP Tool Retrieval):** Never embed volatile operational state; fetch live ground truth on demand via **Model Context Protocol (MCP)** servers.

"""
                _body = rag_okf_blueprint + _body

            if f_name == "agentic-ai-stack.md":
                from src.agentic_stack_renderer import (
                    load_agentic_stack_registry,
                    render_v2_agentic_stack_overview,
                )

                agentic_stack_overview = render_v2_agentic_stack_overview(load_agentic_stack_registry())
                _body = agentic_stack_overview + _body
                assert "The 4-Pillar Open-Source Agentic AI Stack" in _body, "Safety assertion failed: Agentic AI Stack overview skipped in V2 agentic-ai-stack.md!"

            if f_name in ("lakehouse-data-platforms.md", "databricks.md", "snowflake.md"):
                from src.lakehouse_stack_renderer import (
                    load_lakehouse_stack_registry,
                    render_v2_lakehouse_page_matrix,
                )

                _lh_matrix = render_v2_lakehouse_page_matrix(load_lakehouse_stack_registry(), f_name[:-3])
                if _lh_matrix:
                    _body = _lh_matrix + _body
                    assert "Quick-Comparison Matrix and Automated Living Index" in _body, (
                        f"Safety assertion failed: Lakehouse matrix skipped in V2 {f_name}!"
                    )

            if f_name == "ocp5.md":
                ocp5_blueprint = """
## Generational Shift: OCP 4 vs OCP 5 (2026)

!!! info "Red Hat OpenShift Container Platform 5 (OCP 5)"
    Announced and generally available in November 2026, **Red Hat OpenShift 5** converges containers, virtual machines, and enterprise AI workloads on **Kubernetes 1.36**, **CRI-O 1.36**, and **RHCOS 10 (RHEL 10.2)** while offering direct in-place upgrades from **OpenShift 4.22**.

| Architectural Dimension | OpenShift 4 (OCP 4.x) | OpenShift 5 (OCP 5.0+) |
| :--- | :--- | :--- |
| **Kubernetes and Runtime** | Kubernetes 1.13–1.35 / CRI-O 1.x | **Kubernetes 1.36** and **CRI-O 1.36** |
| **Node Operating System** | RHCOS 8 / RHCOS 9 | **RHCOS 10 (RHEL 10.2 base)** with RHCOS 9/10 cluster coexistence |
| **Cluster Operations** | Conversational assistant (OLS Q&A) | **Agentic OpenShift Lightspeed** (supervised triage, remediation, native MCP server and gateway) |
| **Security Baseline** | FIPS 140-2/3, TLS 1.3, SCCs | **Post-Quantum Cryptography (PQC)** control plane, SBOM transparency, sovereign multi-tenancy |
| **Operator Management** | OLM v0 (Subscriptions, InstallPlans) | **Operator Lifecycle Manager v1 (OLM v1)** with `ClusterExtension` APIs and standard K8s RBAC |
| **Support Lifecycle** | 18 months standard (EUS up to 3 years) | **24 months standard** (12 full + 12 maintenance) and up to **5 years Extended Lifecycle Support (ELC)** |
| **Virtualization** | OpenShift Virtualization 4 (KubeVirt) | **OpenShift Virtualization 5** (Autopilot Day-1 baseline, VM templates, Hyper-V direct migration) |
| **Cloud Control Planes** | Standalone masters and optional HCP | **Hosted Control Planes (HyperShift)** as the default standard for ROSA and ARO |
| **Observability UI** | Static Console Dashboards | Native **Perses** dashboards with natural-language generation via Lightspeed |

"""
                _body = ocp5_blueprint + _body

            if f_name in _ai_eng_blueprints:
                _ai_bp = _ai_eng_blueprints[f_name].lstrip()
                _body = f"{_ai_bp}\n\n" + _body
                assert _ai_bp.splitlines()[0] in _body, f"Safety assertion failed: AI Engineering blueprint injection skipped for {f_name}!"

            if f_name == "enterprise-ai-platforms.md":
                enterprise_blueprint = """
1. [Architectural Paradigm Shift: The Managed Agentic Control Plane](#architectural-paradigm-shift-the-managed-agentic-control-plane-2026)
2. [Architectural Comparison Matrix: Managed Cloud AI vs Hybrid K8s AI vs DIY Kubernetes](#architectural-comparison-matrix-managed-cloud-ai-vs-hybrid-k8s-ai-vs-diy-kubernetes)
3. [Strategic Verdict and Decision Framework](#strategic-verdict-when-enterprise-ai-platforms-beat-kubernetes-and-when-k8s-wins)

### Architectural Paradigm Shift: The Managed Agentic Control Plane (2026)

!!! info "The 2026 Architectural Shift: Public Cloud AI Platforms vs DIY Kubernetes"
    Between 2023 and 2024, running enterprise AI on Kubernetes meant assembling a complex **DIY Kubernetes AI Stack** from scratch (installing NVIDIA GPU Operator, KubeRay, Kubeflow, KServe, vLLM, vector databases, LangChain/LangGraph containers, custom Redis state stores, and OpenTelemetry collectors).

    In 2025–2026, public cloud hyperscalers and enterprise Kubernetes platform vendors introduced a major new architectural layer — **Unified Enterprise AI and Agentic Platforms**:

    - **Microsoft Azure**: [Microsoft Azure AI Foundry](https://ai.azure.com) (*Microsoft Foundry*) + [Foundry Agent Service](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview) + [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) + [KAITO](https://github.com/kaito-project/kaito)
    - **AWS**: [Amazon Bedrock](https://aws.amazon.com/bedrock) + [Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore) + [Strands Agents SDK](https://github.com/strands-agents/harness-sdk) + [Amazon SageMaker AI (HyperPod on EKS)](https://aws.amazon.com/sagemaker/ai/)
    - **Google Cloud**: [Vertex AI Agent Builder](https://cloud.google.com/products/agent-builder) + [Gemini Enterprise Agent Platform](https://cloud.google.com/products/gemini-enterprise-agent-platform) + [Google Agent Development Kit (ADK)](https://github.com/google/adk-python)
    - **Red Hat and OpenShift**: [Red Hat OpenShift AI (RHOAI)](https://www.redhat.com/en/products/ai/openshift-ai) + [OpenDataHub Operator](https://github.com/opendatahub-io/opendatahub-operator) + [llm-d](https://github.com/llm-d/llm-d) + [InstructLab](https://github.com/instructlab/instructlab)
    - **Data and Edge Clouds**: [Databricks Mosaic AI](https://www.databricks.com/product/artificial-intelligence), [IBM watsonx](https://www.ibm.com/products/watsonx), and [Cloudflare Agents Platform](https://developers.cloudflare.com/agents)

    Unlike first-generation ML platforms, these platforms natively solve the **five hardest production challenges of GenAI and multi-agent systems** at the control-plane layer:

    1.  **Stateful Agent Execution and Memory Persistence**: Managed durable conversation threads, episodic/long-term memory, and isolated execution sandboxes (e.g., MicroVM-isolated 8-hour agent sessions and code interpreters in Bedrock AgentCore and Foundry Agent Service) without building custom Kubernetes stateful orchestration.
    2.  **Native MCP (Model Context Protocol) and A2A (Agent2Agent) Gateways**: Managed protocol gateways that turn existing enterprise REST/OpenAPI services, databases, and serverless functions into authenticated **MCP tool servers** and enable cross-platform multi-agent collaboration (**A2A**).
    3.  **Enterprise Identity and Zero-Trust Agent Security**: First-class cloud identities for autonomous agents (**Microsoft Entra Agent ID**, **AWS IAM Identity Center for AgentCore**, **GCP IAM**) with automatic document-level RBAC enforced during RAG retrieval (**Azure AI Search / Foundry IQ**, **Bedrock Knowledge Bases**, **Vertex AI Search**).
    4.  **Serverless Multi-Provider Model Routing and Guardrails**: Unified API gateways providing instant access to 200+ frontier and open-weight models with built-in PII redaction, prompt-injection shields, hallucination grounding checks, and continuous evaluation pipelines.
    5.  **Zero Idle GPU Tax**: Pay-per-token model endpoints and pay-per-second serverless agent runtimes eliminate the cost of underutilized H100/B200 GPU nodes sitting idle in Kubernetes clusters during off-peak hours.

### Architectural Comparison Matrix: Managed Cloud AI vs Hybrid K8s AI vs DIY Kubernetes

| Architectural Dimension | Managed Public Cloud AI Platforms (Azure AI Foundry, Bedrock AgentCore, Vertex AI) | Hybrid Turnkey K8s AI Platforms (Red Hat OpenShift AI, KAITO, SageMaker HyperPod) | Standard DIY Kubernetes AI Stack (Self-managed KServe + vLLM + KubeRay + Kubeflow) |
| :--- | :--- | :--- | :--- |
| **Time to Production** | **Days** (managed model catalog, RAG, agent state, and guardrails out-of-the-box) | **1–2 Weeks** (operator-managed pre-validated stack on OpenShift, AKS, or EKS) | **3–6 Months** (manual integration of 10+ CNCF/open-source operators and CRDs) |
| **Operational Overhead (Day-2 SRE)** | **Near Zero** (cloud provider manages GPU drivers, model scaling, and runtime patching) | **Low–Medium** (automated via OpenDataHub, RHOAI, and KAITO operators) | **Very High** (CUDA/driver upgrades, KV-cache tuning, Kueue/Ray upgrades, CRD drift) |
| **Agent State, Memory and MCP Tooling** | **Built-in Managed Service** (Foundry Agent Service, Bedrock AgentCore, Vertex Agent Engine) | **Framework-based** (Llama Stack, Microsoft Agent Framework, LangGraph on K8s) | **100% Custom Build** (self-hosted Redis/Postgres state + custom MCP sidecars) |
| **Cost Profile (FinOps)** | **Best for Variable and Spiky Traffic** (pay-per-token or pay-per-second; zero idle GPU waste) | **Best for Sustained Enterprise Baselines** (predictable cluster licensing + auto-provisioned GPUs) | **Best Only at Massive 24/7 Utilization** (>70% continuous GPU saturation with dedicated SREs) |
| **Enterprise Governance and IAM** | **Turnkey** (Entra Agent ID, AWS IAM, built-in content safety, EU AI Act audit logs) | **Strong** (OpenShift RBAC, TrustyAI, Kueue multi-tenant quotas) | **Fragmented** (requires stitching OPA/Kyverno, Istio, and custom auth proxies) |
| **Data Sovereignty and Air-Gapped Portability** | **Cloud-Bound** (tied to public cloud regions, though SDKs like ADK and Strands are portable) | **100% Portable and Air-Gap Ready** (runs on-prem, bare-metal, sovereign clouds, or public cloud) | **100% Portable** (zero vendor lock-in; runs on any CNCF-conformant Kubernetes cluster) |
| **Hardware and Kernel-Level Control** | **Abstracted** (limited control over custom CUDA kernels, MIG slicing, or disaggregated KV cache) | **High** (`llm-d` disaggregated prefill/decode, NVIDIA GPU Operator, DRA, RoCE/InfiniBand) | **Total Control** (custom schedulers, custom vLLM builds, custom kernel/eBPF tuning) |

### Strategic Verdict: When Enterprise AI Platforms Beat Kubernetes and When K8s Wins

!!! success "Strategic Verdict: The 2026 Enterprise Decision Framework"
    1.  **For 80–90% of Enterprise GenAI, RAG, and Agentic Applications — Managed Cloud AI Platforms are a significantly superior alternative to DIY Kubernetes**:
        If your goal is to build, govern, and scale autonomous AI agents, enterprise RAG copilots, and multi-model workflows using frontier or standard open-weight models, assembling a raw Kubernetes AI stack from scratch is now an engineering anti-pattern (*undifferentiated heavy lifting*). **Azure AI Foundry**, **Amazon Bedrock AgentCore**, and **Google Cloud Vertex AI Agent Builder** deliver faster time-to-market, native enterprise IAM/RBAC, built-in MCP/A2A interoperability, automated evaluation guardrails, and lower Total Cost of Ownership (TCO) for variable workloads.
    2.  **When Kubernetes-Native AI Platforms Remain Superior (The 10–20% High-Control and Sovereign Tier)**:
        - **Data Sovereignty, Regulatory Compliance, and Disconnected/Air-Gapped Environments**: Financial, defense, healthcare, and sovereign workloads that cannot send weights or prompts to multi-tenant public cloud APIs. Here, **Red Hat OpenShift AI (RHOAI)** and **IBM watsonx** provide the exact same turnkey platform experience (model registry, vLLM/`llm-d` serving, agent frameworks, governance) natively on Kubernetes.
        - **Sustained 24/7 High-Volume Open-Weight Inference**: Once token volume crosses a high sustained threshold where per-token API fees exceed dedicated GPU reservation costs, serving open-weight models (Llama, DeepSeek, Qwen, Mistral, Granite) on Kubernetes using **`llm-d`**, **vLLM**, **KServe**, and **KAITO** with the **Kubernetes Gateway API Inference Extension** reduces unit inference costs by **40–70%**.
        - **Massive Distributed Training and Custom Fine-Tuning**: Multi-node pre-training, RLHF/DPO, or custom CUDA kernel workloads across hundreds of GPUs/TPUs require **KubeRay**, **Kueue**, **Volcano**, or **Amazon SageMaker HyperPod on EKS**.
    3.  **The 2026 Hybrid Reference Architecture (Cloud AI Control Plane + Kubernetes Execution Plane)**:
        Every major cloud provider now converges its Managed AI Platform with Kubernetes rather than treating them as mutually exclusive silos:
        - **Microsoft Azure**: Models and agents governed in **Azure AI Foundry** deploy seamlessly onto **AKS** via **KAITO** (CNCF Sandbox) and the open-source **Microsoft Agent Framework**.
        - **AWS**: Agents built with **Strands Agents SDK** run portably across **Amazon Bedrock AgentCore** and **Amazon EKS**, while **SageMaker HyperPod** and **AI on EKS** use EKS directly as their distributed GPU orchestrator.
        - **Google Cloud**: Agents engineered with **Google ADK** deploy with a single command to either **Vertex AI Agent Engine** or **GKE**, while **`llm-d`** brings disaggregated vLLM inference natively to GKE.
        - **Red Hat OpenShift**: **Red Hat OpenShift AI (RHOAI)** and **`llm-d`** unify the entire open-source AI stack into an enterprise-supported platform across any on-premises or hybrid OpenShift Kubernetes cluster.
"""
                _body = f"## Executive Summary and Strategic Blueprint\n{enterprise_blueprint}\n\n" + _body
                assert "The 2026 Architectural Shift: Public Cloud AI Platforms vs DIY Kubernetes" in _body, "Safety assertion failed: Enterprise AI Platforms blueprint injection was skipped!"

            if f_name in EU_SOVEREIGN_BLUEPRINTS:
                _eu_bp = EU_SOVEREIGN_BLUEPRINTS[f_name].lstrip()
                _body = f"{_eu_bp}\n\n" + _body
                assert _eu_bp.splitlines()[0] in _body, f"Safety assertion failed: EU Sovereign blueprint injection skipped for {f_name}!"

            if f_name in NEOCLOUDS_BLUEPRINTS:
                _neo_bp = NEOCLOUDS_BLUEPRINTS[f_name].lstrip()
                _body = f"{_neo_bp}\n\n" + _body
                assert _neo_bp.splitlines()[0] in _body, f"Safety assertion failed: Neoclouds blueprint injection skipped for {f_name}!"

            if f_name in CLOUD_LANDING_ZONE_BLUEPRINTS:
                _lz_bp = CLOUD_LANDING_ZONE_BLUEPRINTS[f_name].lstrip()
                _body = f"{_lz_bp}\n\n" + _body
                assert _lz_bp.splitlines()[0] in _body, f"Safety assertion failed: Cloud Landing Zone blueprint injection skipped for {f_name}!"

            if f_name == "cloud-asset-inventory.md":
                ari_blueprint = """## High-Value Spotlight: Microsoft Azure Resource Inventory (ARI)

!!! tip "When to Use Microsoft ARI vs CloudQuery / Steampipe"
    - **[Azure Resource Inventory (`microsoft/ARI`)](https://github.com/microsoft/ARI)** (`MIT`, PowerShell `7.0+`, cross-platform) is the fastest read-only tool for generating **stakeholder-ready multi-tab Excel workbooks (`ImportExcel`)** and interactive **Draw.io network/organization/resource diagrams** from any Azure Tenant or Management Group with zero persistent infrastructure.
    - **Use ARI** for brownfield cloud discovery, M&amp;A tenant handovers, FinOps tag/cost audits (`-IncludeTags`, `-IncludeCosts`), Azure Security Center/Policy/Advisor reviews (`-SecurityCenter`), pre-migration Landing Zone assessments, and scheduled monthly snapshots via Azure Automation (`-Automation`).
    - **Use CloudQuery or Steampipe** when you need continuous, real-time **multi-cloud** (AWS, GCP, Azure, Kubernetes) SQL querying into PostgreSQL, Parquet, or Grafana dashboards.

### Example ARI Workflows

```powershell
# 1. Full Management Group inventory with Tags and Cost Management
Invoke-ARI -TenantID <Tenant-ID> -ManagementGroup <MG-ID> -IncludeTags -IncludeCosts

# 2. Security posture & Advisor audit on a target subscription
Invoke-ARI -TenantID <Tenant-ID> -SubscriptionID <Sub-ID> -SecurityCenter

# 3. Full Draw.io Network Topology, Organization, and Resources diagrams
Invoke-ARI -TenantID <Tenant-ID> -SubscriptionID <Sub-ID> -DiagramFullEnvironment

# 4. Unattended scheduled snapshots in Azure Automation -> Blob Storage
Invoke-ARI -TenantID <Tenant-ID> -AppId <App-ID> -Secret <Secret> -Automation -StorageAccount <SA> -StorageContainer <Container>
```
"""
                _body = f"{ari_blueprint}\n\n" + _body

            if f_name == "elearning.md":
                elearning_blueprint = """## AI Courses and NVIDIA 2026 Certification Guide

1. [Viral 8 NVIDIA AI Courses 2026 Audit and Successors](#viral-8-nvidia-ai-courses-2026-audit-and-successors)
2. [NVIDIA Courses vs Leading AI Alternatives Comparison Matrix](#nvidia-courses-vs-leading-ai-alternatives-comparison-matrix)
3. [Placement Strategy and Infrastructure Fit on Nubenetes](#placement-strategy-and-infrastructure-fit-on-nubenetes)

!!! info "Verified 2026 Curriculum Audit (Pricing in USD and EUR — `1 USD ≈ 0.92 EUR`)"
    This guide audits NVIDIA's 2026 Deep Learning Institute (`DLI`), **NVIDIA Academy**, and **NVDLI Open-Source** catalogs against leading AI training ecosystems (**Hugging Face**, **Anthropic Academy**, **Microsoft**, **Google**, **DeepLearning.AI**, **fast.ai**, and **OpenAI Academy**). Every link, duration, retirement date, and price is live-verified in both USD (`$`) and EUR (`€`, excl. local VAT where applicable).

### Viral 8 NVIDIA AI Courses 2026 Audit and Successors

Widely shared infographics claiming *"8 Free AI Courses from NVIDIA"* cite outdated course IDs, wrong durations, and **5 retired DLI courses** (enrollment ended July 7, 2026; learner access ends December 31, 2026) alongside paid `$50`–`$90` courses mislabeled as free:

| # | Viral Infographic Course | Live 2026 Status | True Duration | Price (USD / EUR) | Verified Active 2026 Replacement |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Generative AI Explained (`S-FX-07`) | **Retired / Closed** (access ends Dec 31, 2026) | `02:00` | Free (`$0` / `€0.00`) | [Agentic AI Explained (`S-FX-39`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-39+V1) — Free (`$0` / `€0.00`), `1h` |
| **2** | AI for All: From Basics to GenAI Practice | **Active** (`course:15139849`) | `3h 19m` | **Free (`$0` / `€0.00`)** | [NVIDIA Academy: AI for All](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15139849) (Free + Cert) |
| **3** | Getting Started with AI on Jetson Nano (`S-RX-02`) | **Retired / Closed** (access ends Dec 31, 2026) | `08:00` | Free (`$0` / `€0.00`) | [A Beginner's Guide to Autonomous Robots (`S-OV-35`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-OV-35+V1) — Free (`$0` / `€0.00`), `1h` |
| **4** | Building A Brain in 10 Minutes (`T-FX-01`) | **Retired / Closed** (access ends Dec 31, 2026) | `00:10` | Free (`$0` / `€0.00`) | [NVDLI: Fundamentals of Deep Learning](https://github.com/NVDLI/fundamentals-of-deep-learning) — Free (`$0` / `€0.00`) |
| **5** | Building Real-Time Video AI Applications (`S-IV-01`) | **Retired / Closed** (`S-IV-02` expired Feb 2025) | `08:00` | `$90` (~`€82.80`) | [Physical AI with Cosmos 3 (`S-OV-57`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-OV-57+V1) — `$30` (~`€27.60`), `2h` |
| **6** | Building RAG Agents with LLMs (`S-FX-15`) | **Active (Paid, not free)** | `08:00` | **`$90` (~`€82.80`)** | [DLI: Building RAG Agents with LLMs](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-15+V1) (`$90` / ~`€82.80`, Cert) |
| **7** | Accelerate Data Science Workflows (`T-DS-03`) | **Retired / Closed** (access ends Dec 31, 2026) | `01:00` | Free (`$0` / `€0.00`) | [CUDA Python (`S-AC-10`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-10+V1) (`$90` / ~`€82.80`) & [Nsight Systems (`S-AC-14`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-AC-14+V1) (`$30` / ~`€27.60`) |
| **8** | Introduction to AI in the Data Center | **Replaced / Evolved** | `7h 25m` | **`$50` (~`€46.00`)** (`$150` / ~`€138.00` w/ exam) | [AI Infrastructure and Operations Fundamentals](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15139841) (`$50` / ~`€46.00`) & [Coursera](https://www.coursera.org/learn/ai-infrastructure-operations-fundamentals) |

### NVIDIA Courses vs Leading AI Alternatives Comparison Matrix

| Provider / Track | Cost (USD / EUR) | Certificate | Cloud GPU / Lab Environment | Standout Advantage |
| :--- | :--- | :--- | :--- | :--- |
| **NVIDIA Academy (K8s and AI Factories)** | Free (`$0` / `€0.00`), **`$50` (`~€46.00`)**, **`$100` (`~€92.00`)**, **`$150` (`~€138.00` bundle)** | Yes + **NCA-AIIO** exam | Bare-metal K8s & Run:ai cluster labs | Unmatched for **Bare-Metal Kubernetes GPU Operator (`course:15140020`)**, **Run:ai (`course:15853437`)**, and **AI Infrastructure** |
| **NVIDIA DLI Self-Paced Labs** | Free (`$0` / `€0.00`), **`$30` (`~€27.60`)**, **`$90` (`~€82.80`)** | Yes on selected labs | Cloud A100/Brev browser pods | Unique for **Helm/NIM production RAG (`S-FX-19`)**, **NemoClaw sandbox (`S-FX-43`, Free)**, **CUDA Python**, **Nsight** |
| **Hugging Face Agents and LLM Courses** | **Free (`$0` / `€0.00`)** | **Yes (Free verified cert)** | Colab / Kaggle / HF Inference API | Best free vendor-neutral alternative to paid `$90` DLI LangChain/LLM courses |
| **Anthropic Claude Academy** | **Free (`$0` / `€0.00`)** | **Yes (Free Skilljar certs)** | Self-directed CLI / API | Leading free source for **MCP servers (`Introduction to MCP`)** and **Claude Code** |
| **Microsoft AI Agents for Beginners** | **Free (`$0` / `€0.00`)** | Open MIT repo (`★80.9k`) | GitHub Codespaces / Models tier | Comprehensive 18-lesson code-first multi-agent & RAG pattern reference |
| **DeepLearning.AI** | Free videos; Pro **`$30/mo` (`~€27.60/mo`)** or **`$25/mo` annual (`$300/yr` ≈ `€276.00/yr`)** | Paid Pro tier | Managed Jupyter notebooks | Broadest multi-vendor partner ecosystem (`LangChain`, `CrewAI`, `Qdrant`, `Weaviate`) |
| **Google ML Crash Course and fast.ai** | **Free (`$0` / `€0.00`)** | Completion badges | Browser widgets / Colab | Stronger free replacements for retired DLI ML basics (`T-FX-01`, `T-DS-03`) |

### Placement Strategy and Infrastructure Fit on Nubenetes

!!! tip "Strategic Architecture: Hub-and-Spoke Discovery Without Site-Wide Banner Clutter"
    - **Canonical Hub (`/elearning/`)**: Consolidates full pricing, syllabi, retired-course warnings, and competitor comparisons in one place rather than splitting across disconnected micro-pages.
    - **Top Announcement Banner Preserved**: Vendor courses remain out of the permanent site-wide announcement strip (reserved for core architectural pillars: EU Sovereign Cloud, Neoclouds, OpenShift 5, RAG & OKF, Digest, and Video Hub) and are surfaced directly in Quick-Nav dropdowns plus domain pages ([AI](ai.md), [AI Agents & MCP](ai-agents-mcp.md), [RAG & OKF](ai-rag-okf.md), [MLOps](mlops.md), and [Neoclouds Architecture Stack](neoclouds-architecture-stack.md)).
"""
                _body = f"{elearning_blueprint}\n\n" + _body
                assert "AI Courses and NVIDIA 2026 Certification Guide" in _body, "Safety assertion failed: E-Learning blueprint injection skipped!"

            if f_name == "devops.md":
                devops_blueprint = build_devops_big_picture_section(
                    heading_level="##", include_anchor_note=False
                )
                _body = f"{devops_blueprint}\n" + _body
                assert "The DevOps Big Picture: From ls to kubectl" in _body, "Safety assertion failed: DevOps Big Picture blueprint injection skipped!"

            if f_name in ("ai-agents-mcp.md", "ai.md"):
                ai_blueprint = build_ai_big_picture_section(
                    heading_level="##", include_anchor_note=False
                )
                _body = f"{ai_blueprint}\n" + _body
                assert "The AI Engineering Big Picture: From Prompts to MCP Agents" in _body, f"Safety assertion failed: AI Big Picture blueprint injection skipped for {f_name}!"

            if f_name == "api.md":
                ai_gw_blueprint = build_ai_gateways_section(
                    heading_level="##", include_anchor_note=False
                )
                _body = f"{ai_gw_blueprint}\n" + _body
                assert "AI Gateways Compared: LLM Gateway vs API Gateway vs AI Proxy" in _body, "Safety assertion failed: AI Gateways blueprint injection skipped!"

            if f_name == "kubernetes-releases.md":
                k8s_stop_blueprint = build_k8s_stop_signals_section(
                    heading_level="##", folded=False, include_anchor_note=False
                )
                _body = f"{k8s_stop_blueprint}\n" + _body
                assert "Kubernetes 1.38 (KEP-4960): Container Stop Signals" in _body, "Safety assertion failed: K8s Stop Signals blueprint injection skipped!"


            # The flagship "Awesome Lists" page gets a high-impact hero + a grid
            # of its categories (auto-derived from the rendered H2 sections).
            if f_name == "other-awesome-lists.md":
                try:
                    md += build_awesome_lists_header(_body)
                except Exception as e:
                    log_event(f"[WARN] awesome-lists header failed: {str(e)[:100]}")
            md += _body

            # Add Semantic "See Also" — deterministic same-dimension + top tag-overlapping cross-dimension
            _generic_tags = {
                "[COMMUNITY-TOOL]", "[ENTERPRISE-STABLE]", "[DE FACTO STANDARD]",
                "[EMERGING]", "[LEGACY]", "[GUIDE]", "[CASE STUDY]",
                "[DOCUMENTATION]", "[ADVANCED LEVEL]",
            }
            _dim_order_map = {
                (slug + ".md" if not slug.endswith(".md") else slug): idx
                for idx, slug in enumerate(self.dimensions.get(info["dim"], []))
            }
            same_dim = sorted(
                [f for f in data if f != f_name and data[f]["dim"] == info["dim"]],
                key=lambda f: (_dim_order_map.get(f, 999), f.lower()),
            )
            cross_dim_scored = []
            if info.get("content") and isinstance(info["content"], dict):
                page_tags = set()
                for node_links in self._collect_tags_from_tree(info["content"]):
                    page_tags.update(node_links)
                specific_page_tags = {t for t in page_tags if t not in _generic_tags}
                match_tags = specific_page_tags or page_tags
                if match_tags:
                    for f in sorted(data.keys()):
                        if f != f_name and data[f]["dim"] != info["dim"]:
                            other_tags = set()
                            if isinstance(data[f].get("content"), dict):
                                for t in self._collect_tags_from_tree(data[f]["content"]):
                                    other_tags.update(t)
                            overlap = len(match_tags & other_tags)
                            if overlap > 0:
                                cross_dim_scored.append((-overlap, f.lower(), f))
            cross_dim_scored.sort()
            cross_dim = [f for _, _, f in cross_dim_scored]
            related = [f"[{data[f]['title']}](./{f})" for f in same_dim[:3]]
            cross = [f"[{data[f]['title']}](./{f})" for f in cross_dim[:2]]
            if related or cross:
                md += "\n---\n"
                if related:
                    md += f"💡 **Explore Related:** {' | '.join(related)}\n\n"
                if cross:
                    md += f"🔗 **See Also:** {' | '.join(cross)}\n\n"
            
            md = deduplicate_markdown_headings(md)

            if "{{__BP_FIRST_ANCHOR__}}" in md:
                _body_for_ids = md.split("\n---\n", 1)[1] if md.startswith("---\n") and "\n---\n" in md else md
                _in_fence = False
                _heading_ids = []
                for _ln in _body_for_ids.splitlines():
                    _st = _ln.strip()
                    if _st.startswith("```") or _st.startswith("~~~"):
                        _in_fence = not _in_fence
                        continue
                    if _in_fence:
                        continue
                    _hm = re.match(r"^(#{2,3})\s+(.+?)\s*$", _ln)
                    if not _hm:
                        continue
                    _htxt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", _hm.group(2))
                    _htxt = re.sub(r"[`*_~]", "", _htxt).strip()
                    _slug = _slugify_toc_heading(_htxt, "-")
                    if _slug:
                        _heading_ids.append(_slug)
                _id_set = set(_heading_ids)
                _resolved_bp_href = ""
                for _bp in _page_bps:
                    _frag = str(_bp.get("deep_dive_url") or "").partition("#")[2]
                    if _frag and _frag in _id_set:
                        _resolved_bp_href = f"#{_frag}"
                        break
                if not _resolved_bp_href:
                    for _hid in _heading_ids:
                        if _hid not in ("essential-picks", "curated-resources"):
                            _resolved_bp_href = f"#{_hid}"
                            break
                if not _resolved_bp_href:
                    _resolved_bp_href = "#curated-resources"
                md = md.replace("{{__BP_FIRST_ANCHOR__}}", html.escape(_resolved_bp_href, quote=True))

            # Normalize SVG intrinsic width/height (prevents CSS aspect-ratio letterboxing)
            # and collapse excessive multi-blank-line runs outside fenced code blocks.
            md = collapse_excess_blank_lines(inject_svg_intrinsic_dimensions(md))

            # Smart Write: Only update disk if content changed
            target_path = os.path.join(V2_DIR, f_name)
            existing_content = ""
            if os.path.exists(target_path):
                with open(target_path, "r") as f: existing_content = f.read()
            
            if md != existing_content:
                with open(target_path, "w") as f: f.write(md)

    def _aggregate_tags(self, v2_structure: Dict[str, Dict]):
        """Collect every active resource's tags into deterministic, slug-stable
        metadata shared by the Technical Tags page and the index Label Heatmap.

        Returns (sorted_tags, tag_meta, by_tag) where tag_meta[tag] holds
        ``display``, ``slug``, ``count`` and ``kind`` (maturity | language |
        domain). The slug logic is identical to (and deterministic with) what the
        Tags page renders, so the heatmap on the index can deep-link to the right
        ``/tags/#slug`` section even though it is generated in a separate pass.
        """
        active_links = {}
        def collect_links(node):
            if "__links__" in node:
                for l in node["__links__"]:
                    active_links[normalize_url(l["url"])] = l
            for k, v in node.items():
                if k != "__links__" and isinstance(v, dict):
                    collect_links(v)

        for f_name, info in v2_structure.items():
            collect_links(info["content"])

        # Normalize fragmented tag synonyms & prune single/double-hit noise while preserving
        # all maturity badges and primary language buckets.
        canonical_tag_map = {
            "[AGENT]": "[AI-AGENTS]",
            "[AGENTS]": "[AI-AGENTS]",
            "[AGENTIC]": "[AI-AGENTS]",
            "[AGENTIC-AI]": "[AI-AGENTS]",
            "[AGENTIC-CODING]": "[AI-AGENTS]",
            "[AGENTIC-READINESS]": "[AI-AGENTS]",
            "[AGENTIC-SYSTEMS]": "[AI-AGENTS]",
            "[AGENTIC-WORKFLOW]": "[AI-AGENTS]",
            "[AGENTIC-WORKFLOWS]": "[AI-AGENTS]",
            "[MULTI-AGENT]": "[AI-AGENTS]",
            "[AI-ADOPTION]": "[AI]",
            "[AI-ASSISTED]": "[AI]",
            "[GENAI]": "[AI]",
            "[GENERATIVE-AI]": "[AI]",
            "[AI-INFERENCE]": "[LLM]",
            "[INFERENCE]": "[LLM]",
            "[LLMS]": "[LLM]",
            "[GRAPHRAG]": "[RAG]",
            "[VECTOR-SEARCH]": "[RAG]",
            "[COLBERT]": "[RAG]",
            "[K8S]": "[KUBERNETES]",
            "[CONTAINERS]": "[KUBERNETES]",
            "[NEOCLOUDS]": "[NEOCLOUD]",
            "[API-DESIGN]": "[API]",
            "[APIS]": "[API]",
            "[REST-API]": "[API]",
            "[FORWARD-DEPLOYED]": "[FDE]",
            "[FORWARD-DEPLOYED-ENGINEER]": "[FDE]",
            "[VMWARE-EXIT]": "[VIRTUALIZATION]",
            "[KUBEVIRT]": "[VIRTUALIZATION]",
            "[DEV-OPS]": "[DEVOPS]",
            "[DEV-SEC-OPS]": "[DEVSECOPS]",
            "[GIT-OPS]": "[GITOPS]",
            "[TERRAFORM-IAC]": "[TERRAFORM]",
            "[CYBERSECURITY]": "[SECURITY]",
            "[INFOSEC]": "[SECURITY]",
            "[CASE-STUDY]": "[CASE STUDY]",
            "[CASE-STUDIES]": "[CASE STUDY]",
            "[DE-FACTO-STANDARD]": "[DE FACTO STANDARD]",
            "[CICD]": "[CI-CD]",
            "[CI/CD]": "[CI-CD]",
            "[BENCHMARK]": "[BENCHMARKING]",
            "[BENCHMARKS]": "[BENCHMARKING]",
            "[FIN-OPS]": "[FINOPS]",
            "[COST-OPTIMIZATION]": "[FINOPS]",
            "[ENTERPRISE-AI]": "[CLOUD-AI]",
        }

        # Group by tags
        by_tag = {}
        for l in active_links.values():
            tags_to_process = [canonical_tag_map.get(t, t) for t in l.get("tags", [])]
            # Include language indexing ONLY for genuine non-English human languages (Mandate 10)
            human_lang_tag = self._normalize_human_language_tag(l.get("language"))
            if human_lang_tag:
                tags_to_process.append(human_lang_tag)

            seen_tags = set()
            for t in tags_to_process:
                if t in seen_tags:
                    continue
                seen_tags.add(t)
                by_tag.setdefault(t, []).append(l)

        # Sort tags
        standard_order = [
            "[DE FACTO STANDARD]",
            "[ENTERPRISE-STABLE]",
            "[EMERGING]",
            "[GUIDE]",
            "[CASE STUDY]",
            "[COMMUNITY-TOOL]",
            "[LEGACY]",
            "[SPANISH CONTENT]"
        ]

        # Retain all standard maturity tags, language tags with >= 2 resources, and
        # technical domain tags with >= 3 resources (cuts 476+ singletons from tags.md & search index).
        standard_set = set(standard_order)
        by_tag = {
            t: lst for t, lst in by_tag.items()
            if (t in standard_set)
            or (t.endswith("CONTENT]") and len(lst) >= 2)
            or (len(lst) >= 3)
        }

        sorted_tags = [st for st in standard_order if st in by_tag]
        sorted_tags.extend(sorted(t for t in by_tag.keys() if t not in standard_order))

        # Precompute display name + UNIQUE slug for every tag, shared by both the
        # grouped TOC and the section headers so anchors always match. This fixes
        # collisions where C / C# / C++ all slugged to "c-content" (broken links).
        def _tag_display(tag):
            d = tag.replace("[", "").replace("]", "").replace("&", "and").title()
            if d.upper() in [
                "EBPF", "WASM", "GITOPS", "IAC", "SRE", "AI", "MCP", "DB",
                "MLOPS", "GPU", "LLM", "K8S", "CLOUD-AI", "SOVEREIGN-EU",
                "HYPERVISOR", "DRP-RESILIENCE", "RAG", "OKF", "FDE", "YAML", "HCL",
                "SQL", "HTML", "JSON", "API", "CSI", "CNI", "CNCF", "OIDC",
                "RBAC", "DNS", "TLS", "AWS", "GCP", "CLI", "SDK",
            ]:
                d = d.upper()
            return d

        _seen_slugs = set()
        def _tag_slug(tag):
            s = tag.replace("[", "").replace("]", "").lower()
            s = s.replace("#", "-sharp").replace("++", "-plus-plus").replace("&", "-and-").replace("/", "-")
            s = re.sub(r'[^a-z0-9-]', '-', s)
            s = re.sub(r'-+', '-', s).strip('-')
            base, n = s, 1
            while s in _seen_slugs:
                n += 1
                s = f"{base}-{n}"
            _seen_slugs.add(s)
            return s

        def _tag_kind(tag):
            if tag in standard_order:
                return "maturity"
            if tag.endswith("CONTENT]"):
                return "language"
            return "domain"

        tag_meta = {
            tag: {
                "display": _tag_display(tag),
                "slug": _tag_slug(tag),
                "count": len(by_tag[tag]),
                "kind": _tag_kind(tag),
            }
            for tag in sorted_tags
        }
        return sorted_tags, tag_meta, by_tag

    def _render_tag_heatmap(self, sorted_tags, tag_meta, href_base: str = "", intro: str = None) -> str:
        """Confluence-style "popular labels" Label Heatmap: every label is listed
        alphabetically and sized/coloured by how many resources carry it, so the
        most-used tags read biggest/warmest. Sizing uses a LOG scale because counts
        span ~1..2800; a linear scale would collapse everything except the few giant
        maturity tags into the smallest bucket. Six levels map onto .v2-heat-1..6.

        ``href_base`` is prefixed before each ``#slug`` so the same cloud can live on
        the Tags page (same-page anchors, "") or the index (cross-page, "/tags/").
        """
        counts = [tag_meta[t]["count"] for t in sorted_tags]
        if not counts:
            return ""
        lmin, lmax = math.log(min(counts)), math.log(max(counts))

        def _heat_level(count):
            if lmax == lmin:
                return 3
            return 1 + round((math.log(count) - lmin) / (lmax - lmin) * 5)  # 1..6

        if intro is None:
            intro = (
                "Bigger, warmer labels cover more resources. "
                "Click any label to jump to its section below."
            )
        md = f"## Label Heatmap\n\n{intro}\n\n"
        md += '<div class="v2-tag-heatmap">\n'
        for t in sorted(sorted_tags, key=lambda x: tag_meta[x]["display"].lower()):
            m = tag_meta[t]
            disp = m["display"].replace(" Content", "")
            lvl = _heat_level(m["count"])
            tag_attrs = (
                f' data-tag-kind="{m["kind"]}" data-tag-slug="{m["slug"]}"'
                if href_base == ""
                else ""
            )
            md += (
                f'<a class="v2-heat-tag v2-heat-{lvl}" href="{href_base}#{m["slug"]}"'
                f'{tag_attrs} title="{m["count"]} resources">{disp}'
                f'<span class="v2-heat-n">{m["count"]}</span></a>\n'
            )
        md += "</div>\n\n"
        return md

    async def _generate_global_tag_index(self, v2_structure: Dict[str, Dict]):
        sorted_tags, tag_meta, by_tag = self._aggregate_tags(v2_structure)

        md = (
            "---\n"
            "description: \"Technical Tags Index across Nubenetes V2 resources grouped by maturity, language, and domain.\"\n"
            "search:\n"
            "  exclude: true\n"
            "---\n\n"
            "# Technical Tags Index\n\n"
            "!!! tip \"Nubenetes V2 Elite Portal\"\n"
            "    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/).\n\n"
            "!!! info \"Normalized Tag Index (>= 3 resources per technical domain)\"\n"
            "    Fragmented aliases are normalized into canonical domains and singleton tags are archived in the [**V1 Historical Archive**](/v1/) to keep this index fast and crisp.\n\n"
        )

        def _count_label(n):
            return f"{n} resource" + ("" if n == 1 else "s")

        # Partition custom tags: language/format ("X CONTENT") vs technical domains,
        # so the long, low-signal language tail does not bury the maturity tags.
        maturity_tags = [t for t in sorted_tags if tag_meta[t]["kind"] == "maturity"]
        lang_tags = sorted(
            [t for t in sorted_tags if tag_meta[t]["kind"] == "language"],
            key=lambda t: -tag_meta[t]["count"],
        )
        other_tags = sorted(
            [t for t in sorted_tags if tag_meta[t]["kind"] == "domain"],
            key=lambda t: -tag_meta[t]["count"],
        )

        # Instant tag filter controls (before Label Heatmap).
        total_tags = len(sorted_tags)
        md += (
            '<div class="nb-tags-controls" markdown="0">\n'
            '  <div class="nb-hub-controls__top">\n'
            '    <div class="v2-search-wrapper">\n'
            '      <label for="nb-tags-search" class="visually-hidden">Filter technical tags</label>\n'
            f'      <input type="search" id="nb-tags-search" class="v2-search-input" placeholder="Filter {total_tags} technical tags (e.g. ebpf, mcp, rag, sovereign, gpu, spanish)..." autocomplete="off" />\n'
            '      <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>\n'
            '      <button type="button" id="nb-tags-clear" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>\n'
            '    </div>\n'
            f'    <span class="nb-hub-status" role="status" aria-live="polite">Showing <strong id="nb-tags-visible">{total_tags}</strong> of <strong id="nb-tags-total">{total_tags}</strong> tags</span>\n'
            '    <button type="button" id="nb-tags-reset" class="v2-reset-btn" hidden>Reset</button>\n'
            '  </div>\n'
            '  <div class="nb-tags-pills" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter tags by taxonomy group">\n'
            f'    <button type="button" class="v2-pill active" data-tag-filter="all" aria-pressed="true"><span class="v2-pill-label">All Tags</span><span class="v2-pill-count">{total_tags}</span></button>\n'
            f'    <button type="button" class="v2-pill" data-tag-filter="maturity" aria-pressed="false"><span class="v2-pill-label">Maturity &amp; Quality</span><span class="v2-pill-count">{len(maturity_tags)}</span></button>\n'
            f'    <button type="button" class="v2-pill" data-tag-filter="domain" aria-pressed="false"><span class="v2-pill-label">Technical Domains</span><span class="v2-pill-count">{len(other_tags)}</span></button>\n'
            f'    <button type="button" class="v2-pill" data-tag-filter="language" aria-pressed="false"><span class="v2-pill-label">Languages</span><span class="v2-pill-count">{len(lang_tags)}</span></button>\n'
            '  </div>\n'
            '</div>\n\n'
            '<div id="nb-tags-empty" class="nb-hub-empty" hidden markdown="0">\n'
            '  <p>No tags match the active search or taxonomy filter.</p>\n'
            '  <button type="button" id="nb-tags-empty-reset" class="v2-reset-btn">Reset filters</button>\n'
            '</div>\n\n'
        )

        # Label Heatmap at the top of the Tags page (same-page anchors).
        md += self._render_tag_heatmap(sorted_tags, tag_meta, href_base="")

        # Build a grouped TOC: maturity as a clean numbered list; domains and the
        # language/format tail as compact, count-sorted inline pill rows.
        md += "## Table of Contents\n\n"
        if maturity_tags:
            md += "### Maturity and Quality\n\n"
            for t in maturity_tags:
                m = tag_meta[t]
                md += f"1. [{m['display']}](#{m['slug']}) ({_count_label(m['count'])})\n"
            md += "\n"
        if other_tags:
            md += "### Technical Domains\n\n"
            md += " · ".join(
                f"[{tag_meta[t]['display']}](#{tag_meta[t]['slug']}) ({tag_meta[t]['count']})"
                for t in other_tags
            ) + "\n\n"
        if lang_tags:
            md += "### Language and Format\n\n"
            md += "Resources indexed by their primary source language or document format.\n\n"
            md += " · ".join(
                f"[{tag_meta[t]['display'].replace(' Content', '')}](#{tag_meta[t]['slug']}) ({tag_meta[t]['count']})"
                for t in lang_tags
            ) + "\n\n"

        for tag in sorted_tags:
            m = tag_meta[tag]
            tag_display = m["display"]
            # Wrap section inside a .v2-tag-section div and details block for performance.
            # Explicit {#slug} keeps the heading anchor unique and TOC-matching.
            esc_tag_name = html.escape(tag_display.lower(), quote=True)
            md += (
                f'<div class="v2-tag-section" data-tag-kind="{m["kind"]}" '
                f'data-tag-slug="{m["slug"]}" data-tag-name="{esc_tag_name}" markdown="1">\n\n'
            )
            md += f"## {tag_display} {{#{m['slug']}}}\n\n"
            total_count = len(by_tag[tag])
            if total_count > 60:
                summary_text = f"Click to view top 60 of {total_count} resources under {tag_display}"
            else:
                summary_text = f"Click to view {total_count} resources under {tag_display}"
            
            md += f"<details markdown=\"1\">\n"
            md += f"<summary>{summary_text}</summary>\n\n"
            
            # Sort links under this tag by impact stars, composite momentum score, and year
            sorted_links = sorted(
                by_tag[tag],
                key=lambda x: (
                    -(x.get("stars") or 1),
                    -float(x.get("momentum_score") or compute_momentum_score(x)),
                    -(int(x["year"]) if str(x.get("year", "")).isdigit() else 0),
                ),
            )
            
            rendered_links = sorted_links[:60]
            for l in rendered_links:
                md += self._render_compact_tag_link(l)
            
            if total_count > 60:
                md += f"\n*... and {total_count - 60} more resources. For the full exhaustive list, search the [V1 Historical Archive](/v1/).*\n"
            else:
                md += "\n"
            md += f"</details>\n\n"
            md += f"</div>\n\n"

        target_path = os.path.join(V2_DIR, "tags.md")
        
        # Smart Write
        existing_content = ""
        if os.path.exists(target_path):
            with open(target_path, "r") as f: existing_content = f.read()
        if md != existing_content:
            with open(target_path, "w") as f: f.write(md)

    def _generate_llms_txt(self, v2_structure: Dict[str, Dict]):
        """Generate v2-docs/llms.txt, v2-docs/llms-full.txt, and v2-docs/api/index.json (OKF v0.3)."""
        blueprints_catalog = getattr(self, "_blueprints_catalog", []) or []
        bp_count = len(blueprints_catalog)
        bp_all_label = f"all {bp_count} original" if bp_count else "all original"
        bp_the_label = f"the {bp_count} architecture blueprints" if bp_count else "the architecture blueprints"
        lines = [
            "# Nubenetes V2 Elite Portal — Awesome Kubernetes & Cloud Native AI",
            "",
            "> Enterprise-grade, AI-curated reference portal for Kubernetes, Cloud Native infrastructure, Agentic AI/MCP systems, RAG & OKF knowledge stacks, OpenShift 5, MLOps/GPU scheduling, eBPF networking, GitOps, and Platform Engineering (https://nubenetes.com/).",
            "",
            "## Core Portal Hubs & Machine-Readable Endpoints",
            "",
            "- [The 2026 Vision (Home)](https://nubenetes.com/): High-density entry point with Trending Now, Label Heatmap, and ecosystem overview.",
            f"- [Visual Architecture Blueprints Gallery (/blueprints/)](https://nubenetes.com/blueprints/): Filterable visual gallery of {bp_all_label} Cloud Native, AI, Sovereign Cloud, and Platform Engineering vector SVG diagrams.",
            f"- [Agentic Video Hub (/videos/)](https://nubenetes.com/videos/): {len(PLAYLIST_DATES)} curated `@nubenetes` NotebookLM video/podcast playlists across AI Agents, Kubernetes, eBPF, DevSecOps, and IaC + Official Cloud Vendor Video Courses (including Microsoft Learn's 36-episode AKS for IT Admins hands-on series).",
            f"- [Full Curated Corpus (llms-full.txt)](https://nubenetes.com/llms-full.txt): Single-file extended markdown digest of {bp_the_label} plus top 300 flagship resources.",
            "- [Static JSON Catalog (/api/index.json)](https://nubenetes.com/api/index.json): Machine-readable OKF v0.3 JSON index of all categories, plus partitioned `/api/blueprints.json` and `/api/categories/<slug>.json` endpoints.",
            "- [Full Topic Map](https://nubenetes.com/topic-map/): Complete directory of all curated Cloud Native and AI categories.",
            "- [Technical Tags Index](https://nubenetes.com/tags/): Resources indexed by maturity ([DE FACTO STANDARD], [ENTERPRISE-STABLE], [EMERGING]) and technical stack ([MCP], [RAG], [OKF], [GPU], [LLM], [EBPF], [GITOPS]).",
            "- [Tech & Cloud Intelligence Digest](https://nubenetes.com/tech-digest/): Rolling 3/6/12-month top picks across 22 technical domains.",
            "- [Methodology & Maturity Taxonomy](https://nubenetes.com/methodology/): Explanation of the 5-tier maturity taxonomy and composite momentum scoring.",
            "- [V1 Exhaustive Historical Archive](https://nubenetes.com/v1/): Full 19,000+ link historical archive since 2018.",
            "",
        ]

        dim_groups: Dict[str, List[str]] = {}
        for f_name, info in v2_structure.items():
            slug_check = f_name[:-3] if f_name.endswith(".md") else f_name
            if slug_check in self.merge_map or slug_check == "uncategorized":
                continue
            dim_groups.setdefault(info["dim"], []).append(f_name)

        lines.append("## Strategic Dimensions & Categories")
        lines.append("")
        for dim in self.dimensions.keys():
            if dim not in dim_groups:
                continue
            lines.append(f"### {dim}")
            for f_name in sorted(dim_groups[dim]):
                slug = f_name[:-3] if f_name.endswith(".md") else f_name
                title = v2_structure[f_name]["title"]
                lines.append(f"- [{title}](https://nubenetes.com/{slug}/)")
            lines.append("")

        def _collect_all_links(node, acc):
            for l in node.get("__links__", []):
                acc.append(l)
            for k, v in node.items():
                if k != "__links__" and isinstance(v, dict):
                    _collect_all_links(v, acc)
            return acc

        def _rank_key(x: Dict):
            yr = int(x["year"]) if str(x.get("year", "")).isdigit() else 0
            return (
                -(x.get("stars") or 0),
                -float(x.get("momentum_score") or compute_momentum_score(x)),
                -(int(x["gh_stars"]) if str(x.get("gh_stars", "")).isdigit() else 0),
                -yr,
                str(x.get("title") or "").lower(),
                str(x.get("url") or "").lower(),
            )

        # Collect top flagship references deterministically across all pages
        top_refs: Dict[str, Tuple[str, Dict]] = {}
        elite_pool: Dict[str, Tuple[str, Dict]] = {}
        for f_name in sorted(v2_structure.keys()):
            info = v2_structure[f_name]
            dim_name = info["dim"]
            for l in _collect_all_links(info["content"], []):
                nu = normalize_url(l["url"])
                tags = l.get("tags", [])
                stars = l.get("stars") or 0
                cncf = str(l.get("cncf_status") or "").lower()
                if stars >= 5 or "[DE FACTO STANDARD]" in tags:
                    if nu not in top_refs or _rank_key(l) < _rank_key(top_refs[nu][1]):
                        top_refs[nu] = (dim_name, l)
                if stars >= 4 or "[DE FACTO STANDARD]" in tags or "[ENTERPRISE-STABLE]" in tags or cncf in ("graduated", "incubating"):
                    if nu not in elite_pool or _rank_key(l) < _rank_key(elite_pool[nu][1]):
                        elite_pool[nu] = (dim_name, l)

        sorted_top = [pair[1] for pair in sorted(top_refs.values(), key=lambda p: _rank_key(p[1]))][:60]

        if sorted_top:
            lines.append("## Flagship De Facto Standards & High-Momentum References")
            lines.append("")
            for l in sorted_top:
                title = nuclear_strip(str(l.get("title") or "Resource"))
                url = str(l.get("url") or "").strip()
                summary = str(l.get("ai_summary") or l.get("description") or "").replace("\n", " ").strip()
                if len(summary) > 200:
                    summary = summary[:197].rsplit(" ", 1)[0] + "..."
                lines.append(f"- [{title}]({url}): {summary}")
            lines.append("")

        blueprints_catalog = getattr(self, "_blueprints_catalog", [])
        if blueprints_catalog:
            lines.append(f"## Visual Architecture Blueprints ({len(blueprints_catalog)} Original Vector SVG Diagrams)")
            lines.append("")
            for bp in blueprints_catalog:
                lines.append(
                    f"- [{bp['title']}](https://nubenetes.com{bp['deep_dive_url']}) "
                    f"(Track {bp['track_number']}: {bp['track_title']} | SVG: https://nubenetes.com{bp['primary_svg']}): {bp['summary']}"
                )
            lines.append("")

        def _smart_write(path: str, payload: str, label: str):
            existing = ""
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    existing = f.read()
            if payload != existing:
                os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(payload)
                log_event(label)

        _smart_write(
            os.path.join(V2_DIR, "llms.txt"),
            "\n".join(lines),
            f"[LLMs.txt] Generated {os.path.join(V2_DIR, 'llms.txt')} ({len(sorted_top)} flagship references)",
        )

        # --- Extended single-file corpus: v2-docs/llms-full.txt (Top 300 flagship resources) ---
        top_300 = sorted(elite_pool.values(), key=lambda p: _rank_key(p[1]))[:300]
        by_dim_300: Dict[str, List[Dict]] = {}
        for dim_name, item in top_300:
            by_dim_300.setdefault(dim_name, []).append(item)

        full_lines = [
            "# Nubenetes V2 Elite Portal — Full Flagship Corpus (OKF v0.3 / llms-full.txt)",
            "",
            "> High-density, single-file technical reference containing the top 300 verified Cloud Native, Kubernetes, Enterprise AI, MCP, RAG & OKF, OpenShift 5, eBPF, Security, and Platform Engineering resources from https://nubenetes.com/.",
            "> For machine-readable structured metadata across every category, fetch https://nubenetes.com/api/index.json.",
            "",
        ]
        for dim in self.dimensions.keys():
            dim_items = by_dim_300.get(dim, [])
            if not dim_items:
                continue
            full_lines.append(f"## {dim} ({len(dim_items)} flagship resources)")
            full_lines.append("")
            for l in dim_items:
                title = nuclear_strip(str(l.get("title") or "Resource"))
                url = str(l.get("url") or "").strip()
                meta_parts = []
                if l.get("year") and str(l["year"]).isdigit():
                    meta_parts.append(f"Year: {l['year']}")
                if l.get("stars"):
                    meta_parts.append(f"Impact: {l['stars']}/5")
                if l.get("gh_stars"):
                    meta_parts.append(f"GitHub Stars: {l['gh_stars']}")
                lic = str(l.get("gh_license") or "").strip()
                if lic and lic.upper() not in ("N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN"):
                    meta_parts.append(f"License: {lic}")
                cncf = str(l.get("cncf_status") or "").strip().lower()
                if cncf in ("graduated", "incubating", "sandbox"):
                    meta_parts.append(f"CNCF: {cncf}")
                tags_list = [t for t in (l.get("tags") or []) if isinstance(t, str)]
                if tags_list:
                    meta_parts.append("Tags: " + " ".join(tags_list))
                summary = str(l.get("ai_summary") or l.get("description") or "").replace("\n", " ").strip()
                if len(summary) > 320:
                    summary = summary[:317].rsplit(" ", 1)[0] + "..."
                meta_str = " | ".join(meta_parts)
                full_lines.append(f"- [{title}]({url}) ({meta_str}) — {summary}")
            full_lines.append("")

        if blueprints_catalog:
            full_lines.append(f"## Visual Architecture Blueprints ({len(blueprints_catalog)} Original Diagrams)")
            full_lines.append("")
            full_lines.append("> Structured JSON endpoint: https://nubenetes.com/api/blueprints.json | Visual Gallery: https://nubenetes.com/blueprints/")
            full_lines.append("")
            for bp in blueprints_catalog:
                clouds_str = ", ".join(bp.get("clouds", []))
                roles_str = ", ".join(bp.get("roles", []))
                repos_str = f" | Repos: {', '.join(bp['repo_urls'])}" if bp.get("repo_urls") else ""
                full_lines.append(
                    f"- **{bp['title']}** (Track {bp['track_number']}: {bp['track_title']} | Clouds: {clouds_str} | Roles: {roles_str}) — "
                    f"{bp['summary']} | Deep Dive: https://nubenetes.com{bp['deep_dive_url']} | SVG: https://nubenetes.com{bp['primary_svg']}{repos_str}"
                )
            full_lines.append("")

        _smart_write(
            os.path.join(V2_DIR, "llms-full.txt"),
            "\n".join(full_lines),
            f"[LLMs-full.txt] Generated {os.path.join(V2_DIR, 'llms-full.txt')} ({len(top_300)} flagship resources)",
        )

        # --- Static OKF v0.3 JSON Catalog: v2-docs/api/index.json ---
        v2_inv = [m for u, m in self.inventory.items() if not u.startswith("INTRO:") and isinstance(m, dict) and m.get("v2_locations")]
        total_v1 = len([u for u, m in self.inventory.items() if not u.startswith("INTRO:") and isinstance(m, dict)])
        verified_online = sum(1 for m in v2_inv if m.get("status") == "online")
        fresh_total = sum(
            1 for m in v2_inv
            if str(m.get("year") or "").strip() in ("2025", "2026")
            or str(m.get("gh_pushed") or "").strip()[:4] in ("2025", "2026")
        )
        deep_ai_total = sum(1 for m in v2_inv if not is_boilerplate_summary(m.get("ai_summary")))
        cncf_total = sum(1 for m in v2_inv if str(m.get("cncf_status") or "").lower() in ("graduated", "incubating", "sandbox"))

        categories_json = []
        for dim in self.dimensions.keys():
            for f_name in sorted(dim_groups.get(dim, [])):
                info = v2_structure[f_name]
                slug = f_name[:-3] if f_name.endswith(".md") else f_name
                cat_links = _collect_all_links(info["content"], [])
                cat_links.sort(key=_rank_key)
                cat_fresh = sum(
                    1 for l in cat_links
                    if str(l.get("year") or "").strip() in ("2025", "2026")
                    or str(l.get("gh_pushed") or "").strip()[:4] in ("2025", "2026")
                )
                tag_counts: Dict[str, int] = {}
                for l in cat_links:
                    for t in l.get("tags") or []:
                        if isinstance(t, str):
                            tag_counts[t] = tag_counts.get(t, 0) + 1
                top_tags = [t for t, _ in sorted(tag_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8]]
                top_resources = []
                for l in cat_links[:5]:
                    lic = str(l.get("gh_license") or "").strip()
                    if lic.upper() in ("", "N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN"):
                        lic = None
                    summary = str(l.get("ai_summary") or l.get("description") or "").replace("\n", " ").strip()
                    if len(summary) > 220:
                        summary = summary[:217].rsplit(" ", 1)[0] + "..."
                    top_resources.append({
                        "title": nuclear_strip(str(l.get("title") or "Resource")),
                        "url": str(l.get("url") or "").strip(),
                        "year": str(l.get("year") or "") or None,
                        "stars": int(l.get("stars") or 0),
                        "gh_stars": int(l["gh_stars"]) if str(l.get("gh_stars", "")).isdigit() else None,
                        "gh_license": lic,
                        "cncf_status": str(l.get("cncf_status") or "").lower() or None,
                        "tags": list(l.get("tags") or []),
                        "summary": summary,
                    })
                categories_json.append({
                    "slug": slug,
                    "title": info["title"],
                    "long_title": info["long_title"],
                    "dimension": dim,
                    "url": f"https://nubenetes.com/{slug}/",
                    "v1_url": f"https://nubenetes.com/v1/{slug}/",
                    "api_url": f"https://nubenetes.com/api/categories/{slug}.json",
                    "provenance": f"https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/{f_name}",
                    "resource_count": len(cat_links),
                    "fresh_2025_2026_count": cat_fresh,
                    "freshness": "active" if cat_fresh > 0 else "historical",
                    "top_tags": top_tags,
                    "top_resources": top_resources,
                })

                # Write lightweight partitioned category JSON (top 50 ranked resources) for MCP/AI agents.
                full_cat_resources = []
                for l in cat_links[:50]:
                    lic = str(l.get("gh_license") or "").strip()
                    if lic.upper() in ("", "N/A", "NONE", "NOASSERTION", "NULL", "UNKNOWN"):
                        lic = None
                    summary = str(l.get("ai_summary") or l.get("description") or "").replace("\n", " ").strip()
                    full_cat_resources.append({
                        "title": nuclear_strip(str(l.get("title") or "Resource")),
                        "url": str(l.get("url") or "").strip(),
                        "year": str(l.get("year") or "") or None,
                        "stars": int(l.get("stars") or 0),
                        "gh_stars": int(l["gh_stars"]) if str(l.get("gh_stars", "")).isdigit() else None,
                        "gh_license": lic,
                        "cncf_status": str(l.get("cncf_status") or "").lower() or None,
                        "tags": list(l.get("tags") or []),
                        "summary": summary,
                    })
                cat_payload = {
                    "okf_version": "0.3",
                    "slug": slug,
                    "title": info["title"],
                    "dimension": dim,
                    "url": f"https://nubenetes.com/{slug}/",
                    "resource_count": len(cat_links),
                    "fresh_2025_2026_count": cat_fresh,
                    "top_tags": top_tags,
                    "resources": full_cat_resources,
                }
                _smart_write(
                    os.path.join(V2_DIR, "api", "categories", f"{slug}.json"),
                    json.dumps(cat_payload, indent=2, ensure_ascii=False) + "\n",
                    f"[API Category] Updated api/categories/{slug}.json",
                )

        if blueprints_catalog:
            bp_payload = {
                "okf_version": "0.3",
                "portal": "Nubenetes V2 Visual Architecture Blueprints",
                "gallery_url": "https://nubenetes.com/blueprints/",
                "count": len(blueprints_catalog),
                "blueprints": blueprints_catalog,
            }
            _smart_write(
                os.path.join(V2_DIR, "api", "blueprints.json"),
                json.dumps(bp_payload, indent=2, ensure_ascii=False) + "\n",
                f"[API Blueprints] Generated v2-docs/api/blueprints.json ({len(blueprints_catalog)} blueprints)",
            )

        api_payload = {
            "okf_version": "0.3",
            "portal": "Nubenetes V2 Elite Portal",
            "site_url": "https://nubenetes.com/",
            "trust": "verified",
            "endpoints": {
                "llms_txt": "https://nubenetes.com/llms.txt",
                "llms_full_txt": "https://nubenetes.com/llms-full.txt",
                "api_index": "https://nubenetes.com/api/index.json",
                "api_blueprints": "https://nubenetes.com/api/blueprints.json",
                "api_category_template": "https://nubenetes.com/api/categories/{slug}.json",
                "v1_archive": "https://nubenetes.com/v1/",
            },
            "stats": {
                "v1_total_inventory": total_v1,
                "v2_total_resources": len(v2_inv),
                "v2_verified_online": verified_online,
                "v2_fresh_2025_2026": fresh_total,
                "v2_deep_ai_summaries": deep_ai_total,
                "v2_cncf_projects": cncf_total,
                "v2_categories": len(categories_json),
                "v2_architecture_blueprints": len(blueprints_catalog),
            },
            "dimensions": list(self.dimensions.keys()),
            "categories": categories_json,
        }
        api_json_str = json.dumps(api_payload, indent=2, ensure_ascii=False) + "\n"
        _smart_write(
            os.path.join(V2_DIR, "api", "index.json"),
            api_json_str,
            f"[API Catalog] Generated {os.path.join(V2_DIR, 'api', 'index.json')} ({len(categories_json)} categories)",
        )

    async def _sync_enterprise_navigation(self, data: Dict[str, Dict]) -> bool:
        try:
            with open("v2-mkdocs.yml", "r") as f: content = f.read()
            nav = [
                "nav:",
                "  - \"🔙 Back to V1 (Exhaustive)\": https://nubenetes.com/v1/",
                "  - \"The 2026 Vision\": index.md",
                # Flagship: the curated Awesome Lists directory, promoted to a
                # prominent top-level entry (also surfaced in Portal Guide below).
                "  - \"⭐ Awesome Lists\": other-awesome-lists.md",
                "  - \"📐 Architecture Blueprints\": blueprints.md",
                # Portal Guide: collapsible hub for the site-orientation / meta
                # pages — the blueprint gallery, topic directory, how the portal is curated, the tag
                # index and the project About. about.md and other-awesome-lists.md
                # are pulled out of their dimension here (see _FIXED_PAGES below).
                "  - \"Portal Guide\":",
                "    - \"Architecture Blueprints\": blueprints.md",
                "    - \"Topic Map\": topic-map.md",
                "    - \"Awesome Lists\": other-awesome-lists.md",
                "    - \"Methodology\": methodology.md",
                "    - \"Technical Tags\": tags.md",
                "    - \"About\": about.md",
                # Videos: prominent top-level dropdown, kept high in the nav with
                # its category subpages as children.
                "  - \"Agentic Video Hub\":",
                "    - videos/index.md",
                "    - \"AI Agents and MCP\": videos/ai-agents.md",
                "    - \"DevOps, IaC, and SRE\": videos/devops-iac.md",
                "    - \"Cloud Native Core\": videos/cloud-native.md",
                "    - \"Fundamentals\": videos/fundamentals.md",
                "  - \"Intelligence Digest\":",
                "    - \"Tech & Cloud Digest\": tech-digest.md",
                "    - \"Industry & Geo Digest\": industry-digest.md"
            ]

            # Topic pages promoted into a fixed header group above; skip them in
            # the dimension loop so they are not also listed under their dimension.
            _FIXED_PAGES = {"about.md", "other-awesome-lists.md"}

            dim_groups = {}
            for f_name, info in data.items():
                dim_groups.setdefault(info["dim"], []).append(f_name)

            for dim in self.dimensions.keys():
                if dim in dim_groups:
                    dim_order = {
                        (f + ".md" if not f.endswith(".md") else f): i
                        for i, f in enumerate(self.dimensions[dim])
                    }
                    dim_files = [f for f in sorted(dim_groups[dim]) if f not in _FIXED_PAGES]
                    dim_files.sort(key=lambda f: dim_order.get(f, 999))
                    if not dim_files:
                        continue
                    dim_nav = [f"  - \"{dim}\":"]
                    for f in dim_files:
                        dim_nav.append(f"    - \"{data[f]['title']}\": {f}")
                    nav.extend(dim_nav)

            # Replace only the nav section (from 'nav:' to end of file)
            # Use a marker to ensure we don't accidentally eat extra_css etc.
            if "nav:" not in content:
                log_event("[WARN] _sync_enterprise_navigation: 'nav:' not found in v2-mkdocs.yml")
                return False
            nav_start = content.index("nav:")
            updated = content[:nav_start] + "\n".join(nav) + "\n"
            with open("v2-mkdocs.yml", "w") as f: f.write(updated)
            log_event(f"  [OK] Nav synced: {len(nav)} entries written")
            return True
        except Exception as e:
            log_event(f"[WARN] sync enterprise navigation: {str(e)[:100]}")
            return False

import argparse
import sys
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--digest-only", action="store_true", help="Generate only tech-digest.md and industry-digest.md from news_digest.json")
    args = parser.parse_args()

    if args.digest_only:
        engine = V2VisionEngine(render_only=True)
        engine._generate_digest_pages()
        sys.exit(0)

    engine = V2VisionEngine(render_only=args.render_only)
    asyncio.run(engine.analyze_and_cluster())
    
    # --- PLATINUM GITOPS REPORTING (Multi-Comment) ---
    from src.config import TARGET_REPO
    
    # 1. High-Density Metrics Calculation
    total_v1_links = len(engine.inventory)
    v2_links_all = [dict(meta, url=url) for url, meta in engine.inventory.items() if isinstance(meta, dict) and meta.get("v2_locations")]
    total_v2_links = len(v2_links_all)
    
    # Coverage Metrics (Mandate: Transparency in Knowledge Discovery)
    enriched_v2 = [l for l in v2_links_all if l.get('hierarchy') or l.get('ai_summary')]
    total_enriched = len(enriched_v2)
    coverage_pct = round((total_enriched / total_v2_links) * 100, 2) if total_v2_links > 0 else 0
    
    # GitHub Metadata Coverage
    gh_links = [l for l in v2_links_all if "github.com" in str(l.get('url', ''))]
    total_gh = len(gh_links)
    gh_with_metadata = len([l for l in gh_links if l.get('gh_stars') is not None])
    gh_coverage_pct = round((gh_with_metadata / total_gh) * 100, 2) if total_gh > 0 else 0
    
    # Delta & Efficiency
    density_ratio = round((total_v2_links / total_v1_links) * 100, 2) if total_v1_links > 0 else 0
    reduction_delta = total_v1_links - total_v2_links
    
    # Maturity Distribution
    maturity_counts = {}
    for l in v2_links_all:
        tags = l.get('tags', ['[COMMUNITY-TOOL]'])
        for tag in tags:
            maturity_counts[tag] = maturity_counts.get(tag, 0) + 1

    # 2. Document Architecture Audit
    v2_files = sorted([f for f in os.listdir(V2_DIR) if f.endswith(".md")])
    file_list_md = "| # | Document Name | Description |\n| :--- | :--- | :--- |\n"
    for i, f in enumerate(v2_files, 1):
        # Quick extract title from file
        title = "Elite Category"
        try:
            with open(os.path.join(V2_DIR, f), "r") as doc:
                line = doc.readline()
                if line.startswith("# "): title = line.replace("# ", "").strip()
        except Exception as e:
            log_event(f"[WARN] extract title from V2 file {f}: {str(e)[:100]}")
        file_list_md += f"| {i} | `{f}` | {title} |\n"

    # 3. Decision Matrix (Maturity Audit)
    matrix_rows = []
    header_table = "| # | Status | Maturity | Stars | Dimension | Resource |\n| :--- | :--- | :--- | :---: | :--- | :--- |\n"
    for idx, entry in enumerate(engine.maturity_audit, 1):
        status = "💎 ELITE" if entry.get('v2_locations') else "📦 ARCHIVE"
        row = f"| {idx} | {status} | {entry.get('tag', 'N/A')} | {'🌟'*(entry.get('stars') or 0)} | {entry.get('dimension', 'N/A')} | {entry.get('url', 'N/A')} |\n"
        matrix_rows.append(row)

    # 4. Generate PR Body (Main Report)
    with open("pr_description.md", "w") as f:
        f.write(f"## 🏆 V2 Elite: Agentic Optimization Sync (2026)\n\n")
        f.write(f"The V2 Portal has been synchronized with the latest V1 changes. This update enforces the **Minimum Viable Quality (MVQ)** and O'Reilly-style architectural standards.\n\n")
        
        f.write(f"### 📊 High-Density Efficiency\n")
        f.write(f"| Metric | V1 Archive | V2 Elite | Delta / Efficiency |\n")
        f.write(f"| :--- | :---: | :---: | :---: |\n")
        f.write(f"| **Total Resources** | {total_v1_links} | {total_v2_links} | -{reduction_delta} ({density_ratio}% Density) |\n")
        f.write(f"| **AI Enrichment** | N/A | {total_enriched} / {total_v2_links} | {coverage_pct}% Coverage |\n")
        f.write(f"| **GitHub Metadata** | N/A | {gh_with_metadata} / {total_gh} | {gh_coverage_pct}% Coverage |\n")
        f.write(f"| **Maturity Tagging** | Manual | AI-Vetted | 100% Coverage |\n")
        f.write(f"| **Hierarchical Depth** | Flat | Recursive | Max Depth: {engine.max_depth} |\n\n")

        f.write("### 🏗️ Evidence of Elite Status\n")
        f.write("<details><summary>📊 Clic para ver Gráfico de Distribución</summary>\n\n")
        f.write("```mermaid\npie title V2 Maturity Distribution\n")
        for tag, count in maturity_counts.items():
            tag_name = tag.replace('[','').replace(']','')
            f.write(f"    \"{tag_name}\" : {count}\n")
        f.write("```\n\n</details>\n\n")
        
        from src.gemini_utils import SESSION_TRACKER
        f.write(SESSION_TRACKER.get_intelligence_report())
        f.write("\n\n---\n**Detailed Architectural Audit and Decision Matrix follow in comments.**\n")

    # 5. Save Supplementary Reports for Workflow/GitOps
    with open("v2_file_audit.md", "w") as f:
        f.write("### 📜 V2 Document Architecture\n")
        f.write(f"Exhaustive list of {len(v2_files)} generated elite documents.\n\n")
        f.write(file_list_md)

    with open("v2_decision_matrix.md", "w") as f:
        f.write("### 📋 Elite Decision Matrix\n")
        f.write("Detailed logs of maturity promotions and elite selections.\n\n")
        f.write(header_table)
        for row in matrix_rows: f.write(row)
