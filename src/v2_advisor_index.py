"""Deterministic static routing index generator for the Nubenetes V2 AI Architect Advisor.

Pure stdlib module (zero third-party `markdown` import so slim CI runners stay green).
Generates `v2-docs/api/advisor-index.json` containing compact category keywords,
multilingual synonyms, Architecture Blueprints metadata, curated video tracks, and
hard FinOps guard configuration (`<= €3.00/month`).
"""

import json
import os
import re
from typing import Any, Dict, List, Optional

from src.logger import log_event

# Maps multilingual terms (ES, FR, DE, PT, IT) and Cloud Native acronyms to
# canonical English retrieval tokens and high-signal V2 category slugs.
MULTILINGUAL_SYNONYMS: Dict[str, List[str]] = {
    "migrar": ["migration", "migrate", "exit", "kubernetes-backup-migrations", "vmware-exit-virtualization"],
    "migracion": ["migration", "migrate", "exit", "kubernetes-backup-migrations"],
    "salir de vmware": ["vmware", "exit", "virtualization", "kubevirt", "proxmox", "vmware-exit-virtualization", "nutanix"],
    "vmware": ["vmware", "vcf", "vsphere", "kubevirt", "proxmox", "nutanix", "vmware-exit-virtualization"],
    "virtualizacion": ["virtualization", "kubevirt", "proxmox", "vmware", "vmware-exit-virtualization", "nutanix"],
    "soberania": ["sovereign", "european", "eu", "gdpr", "dora", "eu-sovereign-cloud"],
    "nube soberana": ["sovereign", "european", "eu", "dora", "eu-sovereign-cloud"],
    "europa": ["europe", "european", "eu", "sovereign", "eu-sovereign-cloud", "neoclouds-europe"],
    "observabilidad": ["observability", "monitoring", "telemetry", "opentelemetry", "monitoring", "grafana", "prometheus"],
    "monitorizacion": ["monitoring", "observability", "metrics", "prometheus", "grafana", "kubernetes-monitoring"],
    "metricas": ["metrics", "prometheus", "grafana", "observability", "monitoring"],
    "trazas": ["tracing", "opentelemetry", "tempo", "jaeger", "monitoring"],
    "seguridad": ["security", "devsecops", "rbac", "policy", "kubernetes-security", "devsecops", "securityascode"],
    "secretos": ["secrets", "vault", "external-secrets", "kms", "securityascode", "kubernetes-security"],
    "politicas": ["policy", "kyverno", "opa", "gatekeeper", "securityascode", "kubernetes-security"],
    "costes": ["finops", "cost", "optimization", "pricing", "opencost", "finops"],
    "costos": ["finops", "cost", "optimization", "pricing", "finops"],
    "ahorro": ["finops", "cost", "savings", "optimization", "finops"],
    "gasto": ["finops", "cost", "budget", "spend", "finops"],
    "presupuesto": ["finops", "budget", "cost", "quota", "finops"],
    "despliegue": ["deployment", "gitops", "cicd", "argo", "flux", "gitops", "cicd"],
    "flota": ["multi-cluster", "fleet", "hub", "spoke", "argo", "rancher", "kubernetes-on-premise"],
    "agentes": ["agents", "agentic", "mcp", "harness", "ai-agents-mcp", "agentic-ai-stack"],
    "agente": ["agent", "agentic", "mcp", "ai-agents-mcp", "agentic-ai-stack"],
    "conocimiento": ["knowledge", "rag", "okf", "graphrag", "ai-rag-okf"],
    "vectores": ["vector", "rag", "embeddings", "qdrant", "pgvector", "ai-rag-okf"],
    "red": ["network", "networking", "cni", "cilium", "ebpf", "networking", "kubernetes-networking"],
    "redes": ["networking", "network", "cni", "cilium", "ebpf", "networking", "kubernetes-networking"],
    "malla": ["service-mesh", "istio", "ambient", "linkerd", "servicemesh", "istio"],
    "almacenamiento": ["storage", "csi", "volumes", "persistent", "kubernetes-storage"],
    "copias": ["backup", "velero", "disaster-recovery", "kubernetes-backup-migrations", "aws-backup"],
    "respaldo": ["backup", "velero", "restore", "kubernetes-backup-migrations"],
    "bases de datos": ["database", "databases", "postgresql", "cnpg", "sql", "databases", "nosql"],
    "base de datos": ["database", "databases", "postgresql", "sql", "databases"],
    "cursos": ["courses", "elearning", "learning", "tutorial", "elearning", "kubernetes-tutorials"],
    "aprender": ["learning", "tutorials", "roadmap", "elearning", "kubernetes-tutorials", "ai-engineering"],
    "videos": ["video", "playlist", "course", "videos"],
    "plantillas": ["templates", "scaffolding", "backstage", "idp", "scaffolding", "developerportals"],
    "inferencia": ["inference", "vllm", "gpu", "llm", "neoclouds", "ai-eng-infra-cloud", "mlops"],
    "auto-escalado": ["autoscaling", "hpa", "keda", "karpenter", "kubernetes-autoscaling"],
    "autoescalado": ["autoscaling", "hpa", "keda", "karpenter", "kubernetes-autoscaling"],
    "uberwachung": ["monitoring", "observability", "prometheus", "grafana", "monitoring"],
    "überwachung": ["monitoring", "observability", "prometheus", "grafana", "monitoring"],
    "sicherheit": ["security", "devsecops", "kubernetes-security", "securityascode"],
    "souverän": ["sovereign", "eu", "europe", "eu-sovereign-cloud"],
    "souveran": ["sovereign", "eu", "europe", "eu-sovereign-cloud"],
    "kosten": ["finops", "cost", "pricing", "finops"],
    "sécurité": ["security", "devsecops", "kubernetes-security", "securityascode"],
    "securite": ["security", "devsecops", "kubernetes-security", "securityascode"],
    "souverain": ["sovereign", "eu", "europe", "eu-sovereign-cloud"],
    "réseau": ["networking", "network", "cilium", "istio", "kubernetes-networking"],
    "reseau": ["networking", "network", "cilium", "istio", "kubernetes-networking"],
    "custos": ["finops", "cost", "optimization", "finops"],
    "segurança": ["security", "devsecops", "kubernetes-security", "securityascode"],
    "seguranca": ["security", "devsecops", "kubernetes-security", "securityascode"],
    "k8s": ["kubernetes", "cluster", "cncf", "kubernetes"],
    "ocp": ["openshift", "ocp5", "ocp4", "openshift"],
    "cni": ["cilium", "calico", "ebpf", "networking", "kubernetes-networking"],
    "csi": ["storage", "volumes", "kubernetes-storage"],
    "otel": ["opentelemetry", "tracing", "telemetry", "monitoring"],
    "idp": ["backstage", "developer-portal", "scaffolding", "developerportals"],
    "sbom": ["supply-chain", "cosign", "sigstore", "trivy", "devsecops", "kubernetes-security"],
    "ebpf": ["cilium", "ebpf", "kernel", "observability", "kubernetes-networking", "monitoring"],
    "mcp": ["mcp", "agents", "model-context-protocol", "ai-agents-mcp", "agentic-ai-stack"],
    "rag": ["rag", "okf", "vector", "graphrag", "retrieval", "ai-rag-okf"],
    "vcf": ["vmware", "vsphere", "broadcom", "vmware-exit-virtualization", "nutanix"],
    "alz": ["azure", "landing-zone", "terraform", "avm", "azure", "terraform"],
    "finops": ["finops", "cost", "opencost", "karpenter", "finops"],
    "gitops": ["gitops", "argo", "flux", "reconciliation", "gitops", "argo", "flux"],
    "devsecops": ["devsecops", "security", "sast", "dast", "sbom", "devsecops", "kubernetes-security"],
    "dra": ["gpu", "dynamic-resource-allocation", "kubernetes", "kubernetes-autoscaling", "neoclouds"],
    "hpa": ["autoscaling", "hpa", "keda", "karpenter", "kubernetes-autoscaling"],
    "keda": ["keda", "autoscaling", "event-driven", "kubernetes-autoscaling"],
    "okf": ["okf", "rag", "knowledge", "llms-txt", "ai-rag-okf"],
    "dora": ["dora", "nis2", "compliance", "sovereign", "eu-sovereign-cloud", "eu-cloud-resilience-sla"],
    "nis2": ["nis2", "dora", "compliance", "sovereign", "eu-sovereign-cloud"],
    "gpu": ["gpu", "neoclouds", "cuda", "slurm", "vllm", "neoclouds", "ai-eng-infra-cloud"],
    "iac": ["iac", "terraform", "opentofu", "pulumi", "crossplane", "ansible", "iac", "terraform"],
    "sso": ["identity", "oidc", "workload-identity", "securityascode"],
}

DIMENSION_CLARIFIERS: Dict[str, List[str]] = {
    "AI": [
        "Focus on MCP servers and open-source agent harnesses",
        "Compare production RAG and vector database stacks",
        "Filter to permissive Apache-2.0 or MIT OSS only",
    ],
    "European Sovereign Cloud & Private DCs": [
        "Compare EU sovereign cloud options for DORA / NIS2",
        "Focus on VMware exit, KubeVirt, and Proxmox alternatives",
        "Show providers with strong Terraform / IaC maturity",
    ],
    "Neoclouds & GPU AI Clouds": [
        "Compare EU vs North America GPU neoclouds",
        "Focus on Slurm vs Kubernetes and vLLM inference stacks",
        "Include GPU FinOps and goodput optimization tools",
    ],
    "Hardened Infrastructure": [
        "Compare Terraform, OpenTofu, Pulumi, and Crossplane",
        "Focus on Kubernetes policy-as-code and supply-chain security",
        "Show CNCF graduated and enterprise-stable options only",
    ],
    "Platform & Site Reliability": [
        "Compare OpenTelemetry, Prometheus, and Grafana stacks",
        "Focus on Internal Developer Portals (Backstage) and SRE",
        "Show production-ready 2025-2026 tools only",
    ],
    "Networking & Service Mesh": [
        "Compare Cilium eBPF vs Istio Ambient vs Envoy Gateway",
        "Focus on Gateway API migrations from ingress-nginx",
        "Filter to CNCF graduated or incubating networking projects",
    ],
    "The Container Stack": [
        "Compare managed K8s vs OpenShift 5 vs on-prem distros",
        "Focus on VMware exit, KubeVirt, and multi-cluster ops",
        "Include storage, backup/DR, and autoscaling blueprints",
    ],
    "Engineering Pipeline": [
        "Compare Argo CD vs Flux for fleet-scale GitOps",
        "Focus on supply-chain hardening, SBOM, and CI/CD runners",
        "Show permissive open-source delivery tools only",
    ],
    "Data & Advanced Analytics": [
        "Compare open Lakehouse stacks (Iceberg, Databricks, Snowflake)",
        "Focus on PostgreSQL operators, streaming, and CDC pipelines",
        "Filter to 2025-2026 fresh Apache-2.0 / MIT data tools",
    ],
    "Cloud Providers (Hyperscalers)": [
        "Compare AKS vs EKS vs GKE reference architectures",
        "Focus on FinOps, workload identity, and landing zones",
        "Include official vendor video courses and blueprints",
    ],
}

DEFAULT_CLARIFIERS: List[str] = [
    "Compare the top 3 production-ready trade-offs",
    "Filter to permissive Apache-2.0 / MIT open source",
    "Show matching architecture blueprints and video courses",
]

_STOPWORDS = frozenset({
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
    "into", "over", "under", "your", "their", "have", "has", "had", "not",
    "but", "can", "will", "more", "most", "top", "best", "all", "new", "use",
    "used", "using", "via", "also", "such", "its", "one", "two", "per", "any",
    "how", "what", "when", "where", "which", "who", "why", "out", "off", "non",
    "about", "across", "between", "through", "including", "provides", "based",
    "cloud", "native", "resources", "curated", "list", "guide", "overview",
    "official", "documentation", "docs", "project", "tool", "tools", "open",
    "source", "software", "platform", "system", "support", "supports", "data",
    "modern", "enterprise", "production", "high", "level", "edition", "portal",
})


def _clean_text(value: Any, max_len: int = 0) -> str:
    txt = re.sub(r"\s+", " ", str(value or "")).strip()
    if max_len and len(txt) > max_len:
        cut = txt[: max(1, max_len - 3)].rsplit(" ", 1)[0]
        return (cut or txt[: max(1, max_len - 3)]) + "..."
    return txt


def _extract_keywords(cat: Dict[str, Any], max_keywords: int = 24) -> List[str]:
    chunks: List[str] = [
        str(cat.get("slug") or "").replace("-", " ").replace("_", " "),
        str(cat.get("title") or ""),
        str(cat.get("long_title") or ""),
        str(cat.get("dimension") or ""),
    ]
    for tag in cat.get("top_tags") or []:
        if isinstance(tag, str):
            chunks.append(tag.strip("[]").lower().replace("-", " "))
    for res in (cat.get("top_resources") or [])[:5]:
        if isinstance(res, dict):
            chunks.append(str(res.get("title") or ""))
            chunks.append(str(res.get("summary") or "")[:120])

    seen = set()
    keywords: List[str] = []
    # Prioritize slug & title tokens first
    for chunk in chunks:
        for tok in re.findall(r"[a-z0-9][a-z0-9+#.-]{1,24}", chunk.lower()):
            tok = tok.strip(".-")
            if len(tok) < 2 or tok in _STOPWORDS or tok.isdigit() or tok in seen:
                continue
            seen.add(tok)
            keywords.append(tok)
            if len(keywords) >= max_keywords:
                return keywords
    return keywords


def _safe_load_video_tracks() -> Dict[str, List[Dict[str, str]]]:
    try:
        from src.v2_video_portal import get_category_video_tracks

        tracks = get_category_video_tracks()
        if isinstance(tracks, dict):
            return tracks
    except Exception as exc:
        log_event(f"[WARN] Could not load category video tracks for advisor index: {str(exc)[:100]}")
    return {}


def build_advisor_index_payload(
    categories_json: List[Dict[str, Any]],
    blueprints_catalog: List[Dict[str, Any]],
    video_tracks_by_slug: Optional[Dict[str, List[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """Build the compact OKF v0.3 routing payload for `/api/advisor-index.json`."""
    if video_tracks_by_slug is None:
        video_tracks_by_slug = _safe_load_video_tracks()

    compact_categories: List[Dict[str, Any]] = []
    for cat in categories_json:
        slug = str(cat.get("slug") or "").strip()
        if not slug:
            continue
        dim = str(cat.get("dimension") or "").strip()
        raw_videos = video_tracks_by_slug.get(slug) or []
        videos = [
            {
                "t": _clean_text(v.get("title"), 80),
                "u": str(v.get("url") or "").strip(),
            }
            for v in raw_videos[:3]
            if isinstance(v, dict) and v.get("title") and v.get("url")
        ]
        top_preview = []
        for res in (cat.get("top_resources") or [])[:3]:
            if not isinstance(res, dict) or not res.get("url"):
                continue
            entry: Dict[str, Any] = {
                "t": _clean_text(res.get("title"), 80),
                "u": str(res.get("url") or "").strip(),
                "s": int(res.get("stars") or 0),
                "y": str(res.get("year") or "") or None,
                "sum": _clean_text(res.get("summary"), 140),
            }
            if res.get("gh_stars") is not None:
                entry["gh"] = int(res["gh_stars"])
            if res.get("gh_license"):
                entry["lic"] = str(res["gh_license"])
            if res.get("cncf_status"):
                entry["cncf"] = str(res["cncf_status"])
            if res.get("tags"):
                entry["tags"] = list(res["tags"])[:3]
            top_preview.append(entry)

        compact_categories.append({
            "slug": slug,
            "title": _clean_text(cat.get("title"), 80),
            "long_title": _clean_text(cat.get("long_title"), 120),
            "dim": dim,
            "url": f"/{slug}/",
            "v1": f"/v1/{slug}/",
            "api": f"/api/categories/{slug}.json",
            "n": int(cat.get("resource_count") or 0),
            "fresh": int(cat.get("fresh_2025_2026_count") or 0),
            "tags": list(cat.get("top_tags") or [])[:6],
            "kw": _extract_keywords(cat, max_keywords=22),
            "videos": videos,
            "clarifiers": list(DIMENSION_CLARIFIERS.get(dim, DEFAULT_CLARIFIERS)),
            "top": top_preview,
        })

    compact_blueprints: List[Dict[str, Any]] = []
    for bp in blueprints_catalog:
        if not isinstance(bp, dict) or not bp.get("title"):
            continue
        compact_blueprints.append({
            "id": str(bp.get("id") or ""),
            "t": _clean_text(bp.get("title"), 120),
            "badge": _clean_text(bp.get("badge"), 95),
            "cat": str(bp.get("category_slug") or ""),
            "cat_t": _clean_text(bp.get("category_title"), 60),
            "url": str(bp.get("deep_dive_url") or bp.get("home_url") or "/blueprints/"),
            "svg": str(bp.get("primary_svg") or ""),
            "trk": int(bp.get("track_number") or 0),
            "trk_t": _clean_text(bp.get("track_title"), 70),
            "clouds": list(bp.get("clouds") or [])[:4],
            "roles": list(bp.get("roles") or [])[:4],
            "sum": _clean_text(bp.get("summary"), 180),
        })

    return {
        "okf_version": "0.3",
        "portal": "Nubenetes V2 Architect Advisor",
        "finops_guard": {
            "max_monthly_eur": 3.0,
            "default_daily_eur": 0.15,
            "currency": "EUR",
            "allowed_model": "gemini-flash-lite-latest",
            "grounding_enabled": False,
            "thinking_budget": 0,
            "fail_mode": "graceful_local_advisor",
        },
        "multilingual_synonyms": MULTILINGUAL_SYNONYMS,
        "categories": compact_categories,
        "blueprints": compact_blueprints,
    }


def write_advisor_index(
    v2_dir: str,
    categories_json: List[Dict[str, Any]],
    blueprints_catalog: List[Dict[str, Any]],
    video_tracks_by_slug: Optional[Dict[str, List[Dict[str, Any]]]] = None,
) -> str:
    """Write `v2-docs/api/advisor-index.json` deterministically if content changed."""
    payload = build_advisor_index_payload(categories_json, blueprints_catalog, video_tracks_by_slug)
    api_dir = os.path.join(v2_dir, "api")
    os.makedirs(api_dir, exist_ok=True)
    out_path = os.path.join(api_dir, "advisor-index.json")
    serialized = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"

    existing = ""
    if os.path.exists(out_path):
        try:
            with open(out_path, "r", encoding="utf-8") as fh:
                existing = fh.read()
        except Exception as exc:
            log_event(f"[WARN] Could not read existing advisor-index.json: {str(exc)[:100]}")

    if serialized != existing:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(serialized)
        log_event(
            f"[Advisor Index] Generated {out_path} "
            f"({len(payload['categories'])} categories, {len(payload['blueprints'])} blueprints, "
            f"{len(serialized.encode('utf-8')):,} bytes)"
        )
    return out_path
