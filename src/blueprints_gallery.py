"""Dedicated Visual Architecture Blueprints catalog extractor & gallery renderer.

Extracts structured metadata for all Visual Architecture Blueprints curated in
``v2-docs/index.md`` (original vector SVG blueprints across balanced
domain tracks) so Nubenetes can power:
1. Interactive filterable ``v2-docs/blueprints.md`` (``/blueprints/``)
2. Machine-readable ``v2-docs/api/blueprints.json`` (OKF v0.3)
3. Rich blueprint entries inside ``v2-docs/llms.txt`` & ``v2-docs/llms-full.txt``
"""

import html
import os
import re
import xml.etree.ElementTree as ET
from functools import lru_cache
from typing import Dict, List, Tuple

try:
    from src.fast_enrich import get_readable_category
except Exception:
    def get_readable_category(slug: str) -> str:
        return slug.replace("-", " ").title()


_BLUEPRINTS_START = "## Foundations, Kubernetes and Multi-Cloud Security"
_BLUEPRINTS_END = "## The Cloud Native Universe We Track"

_SVG_MD_IMG_RE = re.compile(
    r"(!\[[^\]]*\]\((?:/?images/)([A-Za-z0-9_.-]+\.svg)\))(?:\{:\s*([^}]*?)\s*\})?"
)
_FENCE_SPLIT_RE = re.compile(r"(```[\s\S]*?```)")


@lru_cache(maxsize=4)
def get_svg_intrinsic_dimensions(images_dir: str = "docs/images") -> Dict[str, Tuple[int, int]]:
    """Return cached ``filename -> (width, height)`` parsed from SVG ``viewBox``/attributes."""
    dims: Dict[str, Tuple[int, int]] = {}
    if not os.path.isdir(images_dir):
        return dims
    for name in os.listdir(images_dir):
        if not name.endswith(".svg"):
            continue
        path = os.path.join(images_dir, name)
        try:
            root = ET.parse(path).getroot()
        except Exception:
            continue
        vb = (root.attrib.get("viewBox") or "").strip()
        parts = [float(p) for p in re.split(r"[\s,]+", vb) if p] if vb else []
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            dims[name] = (int(round(parts[2])), int(round(parts[3])))
            continue
        raw_w = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(?:px)?\s*$", root.attrib.get("width") or "")
        raw_h = re.match(r"^\s*(\d+(?:\.\d+)?)\s*(?:px)?\s*$", root.attrib.get("height") or "")
        if raw_w and raw_h:
            w, h = int(round(float(raw_w.group(1)))), int(round(float(raw_h.group(1))))
            if w > 0 and h > 0:
                dims[name] = (w, h)
    return dims


def inject_svg_intrinsic_dimensions(markdown_text: str, images_dir: str = "docs/images") -> str:
    """Attach exact ``width="W" height="H"`` attributes to diagram SVG Markdown embeds (>=400px)."""
    dims = get_svg_intrinsic_dimensions(images_dir)
    if not dims or ".svg)" not in markdown_text:
        return markdown_text

    def _replace(m: re.Match) -> str:
        img_md, fname, raw_attrs = m.group(1), m.group(2), m.group(3)
        wh = dims.get(fname)
        if not wh or wh[0] < 400:
            return m.group(0)
        w, h = wh
        if raw_attrs is not None:
            if re.search(r"\bwidth\s*=", raw_attrs):
                return m.group(0)
            attrs = f'{raw_attrs} width="{w}" height="{h}"'.strip()
            return f"{img_md}{{: {attrs} }}"
        return f'{img_md}{{: width="{w}" height="{h}" }}'

    return _SVG_MD_IMG_RE.sub(_replace, markdown_text)


def collapse_excess_blank_lines(markdown_text: str) -> str:
    """Collapse 3+ consecutive newlines outside fenced code blocks down to a single blank line."""
    parts = _FENCE_SPLIT_RE.split(markdown_text)
    for idx in range(0, len(parts), 2):
        parts[idx] = re.sub(r"\n{3,}", "\n\n", parts[idx])
    return "".join(parts)

# Curated foundational folded blueprint anchors shown inline on v2-docs/index.md
# alongside all open flagship panoramas (keeps homepage fast & TOC clean while
# /blueprints/, /api/blueprints.json, llms.txt, and Category Hubs retain 100%).
HOMEPAGE_FEATURED_FOLDED_ANCHORS: frozenset[str] = frozenset({
    # Track 1 (1 open + 2 folded = 3 of 13)
    "foundations-blueprint-breaking-down-kubernetes-v138-stable-the-12-core-primitives-and-modern-upgrades",
    "kubernetes-security-in-9-layers-defense-in-depth-architecture",
    # Track 2 (2 folded = 2 of 10)
    "kubernetes-autoscaling-blueprint-hpa-vs-vpa-vs-cluster-autoscaler",
    "kubernetes-cni-and-ebpf-data-planes-compared-cilium-vs-calico-vs-ovn-kubernetes-vs-cloud-cnis",
    # Track 3 (3 folded = 3 of 16)
    "vmware-vsphere-8-eogs-oct-11-2027-and-enterprise-virtualization-migration-openshift-virtualization-vs-vcf-and-phased-mtv-factory",
    "vsphere-80-end-of-support-oct-2027-next-gen-dhi-platform-comparison-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve",
    "kubernetes-multi-tenancy-and-hosted-control-planes-capsule-vs-vcluster-vs-kamaji-and-hypershift",
    # Track 4 (1 open + 3 folded = 4 of 19)
    "production-agentic-ai-system-design-the-9-layer-blueprint",
    "ai-inference-serving-and-gpu-scheduling-on-kubernetes-vllm-kserve-dra-kueue-and-gateway-api",
    "ai-gateways-compared-llm-gateway-vs-api-gateway-vs-ai-proxy",
    # Track 5 (2 open + 2 folded = 4 of 19)
    "iac-provisioning-control-planes-compared-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso",
    "progressive-delivery-and-gitops-engines-argo-cd-and-argo-rollouts-vs-flux-and-flagger",
    # Track 6 (2 folded = 2 of 11)
    "observability-blueprint-7-pillars-grafana-1332-oss-and-ai-observability",
    "opentelemetry-collector-architecture-and-telemetry-finops-agent-vs-gateway-ebpf-and-tail-sampling",
    # Track 7 (2 folded = 2 of 14)
    "system-design-blueprint-8-architecture-patterns-traced-through-one-order",
    "cloud-data-platforms-and-open-lakehouse-ecosystem-for-devops-sre-kubernetes-and-ai-architects",
    # Track 8 (2 open + 1 folded = 3 of 10)
    "post-scrum-methodologies-and-role-evolution-for-ai-agent-teams",
})

_CROSS_REF_RE = re.compile(
    r"(?:Explore every layer across the Nubenetes V2 hubs|see how this substrate powers|"
    r"jump directly to the \[[^\]]+\]\([^)]+\)|Read the full lane comparison)[^.]*\.",
    re.IGNORECASE,
)

_MEDIUM_PERSONAL_RE = re.compile(
    r"https://(?:medium\.com/@[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|[A-Za-z0-9_-]+\.medium\.com/[A-Za-z0-9_.-]+)"
)
_NON_PERSONAL_GITHUB_OWNERS: frozenset[str] = frozenset({
    "nubenetes", "microsoft", "azure", "azure-samples", "google", "googlecloudplatform",
    "googlecontainertools", "google-gemini", "awslabs", "aws", "kubernetes", "kubernetes-sigs",
    "cncf", "argoproj", "fluxcd", "istio", "cilium", "projectcalico", "envoyproxy", "grafana",
    "prometheus", "open-telemetry", "open-gitops", "opencontainers", "containerd", "cri-o",
    "kubevirt", "kubev2v", "k8snetworkplumbingwg", "nmstate", "openshift", "redhat", "rancher",
    "harvester", "siderolabs", "clastix", "metal3-io", "ionos-cloud", "kubeswift-io",
    "cloud-hypervisor", "nutanix", "nutanix-cloud-native", "oci-landing-zones", "apache",
    "databricks", "snowflake-labs", "snowflakedb", "clickhouse", "starrocks", "trinodb",
    "duckdb", "dbt-labs", "sqlmesh", "dagster-io", "unitycatalog", "mlflow", "kubeflow",
    "nvidia", "nvidia-nemo", "nvdli", "openai", "anthropics", "langchain-ai", "pgvector",
    "vllm-project", "kserve", "llm-d", "kaito-project", "opendatahub-io", "instructlab",
    "strands-agents", "openlit", "aquasecurity", "anchore", "falcosecurity", "sigstore",
    "gitleaks", "bitnami-labs", "longhorn", "openebs", "rook", "kedacore", "knative",
    "crossplane", "hashicorp", "opentofu", "pulumi", "ansible", "jenkins-x", "jenkinsci",
    "tibcosoftware", "linkedin", "github", "features", "fission-ai", "humanlayer",
    "indent-com", "org-b-emu", "sindresorhus", "trac-systems", "holepunchto",
})

# Word-boundary ecosystem classifiers (eliminates substring leaks such as
# "aks" in "jailbreaks", "entra" in "centralized", "vpc" in GCP "VPC Service Controls",
# and Google DORA engineering metrics vs. EU DORA regulation).
_AZURE_RE = re.compile(
    r"\b(azure|aks|entra(?:\s+id|\s+agent|\s+mcp|\s+joined)?|bicep|avm|managed\s+devops\s+pools|"
    r"microsoft\s+foundry|foundry\s+iq|foundry\s+agent|fabric\s+iq|microsoft\s+fabric|onelake|adls|"
    r"app\s+gateway|agic|aztfexport|azurerm|service\s+bus)\b",
    re.IGNORECASE,
)
_AWS_RE = re.compile(
    r"\b(aws|amazon\s+eks|eks|bedrock|sagemaker|aws\s+vpc|vpc\s+endpoints|aws\s+ops\s+agent|"
    r"devops\s+agent|aws\s+fis|fault\s+injection\s+service|cloudformation|aws\s+cdk|aws\s+sts|"
    r"amazon\s+rds|rds|s3\s+tables|redshift|amazon\s+sqs|ebs\s+csi|efs\s+csi)\b",
    re.IGNORECASE,
)
_GCP_RE = re.compile(
    r"\b(gcp|gke|google\s+cloud|vertex\s+ai|cloud\s+armor|cloud\s+run|gemini\s+cloud\s+assist|"
    r"bigquery|cloud\s+sql|cloud\s+composer|eventarc|vpc\s+service\s+controls|vpc-sc)\b",
    re.IGNORECASE,
)
_EU_ONPREM_RE = re.compile(
    r"\b(sovereign|eu\s+dora|dora\s+tiers|dora\s+compliance|dora\s+failover|dora\s+resilience|"
    r"nis2|eu\s+ai\s+act|secnumcloud|bsi\s+c5|ens|on-prem|on-premises|bare-metal|bare\s+metal|"
    r"air-gapped|air\s+gapped|openshift|harvester|talos|vmware|vsphere|kubevirt|kubeswift|"
    r"neocloud|neoclouds|metal3|active\s+directory|ad\s+ds|nutanix|ahv|proxmox)\b",
    re.IGNORECASE,
)
_K8S_CNCF_RE = re.compile(
    r"\b(kubernetes|k8s|kubectl|aks|eks|gke|nkp|rke2|k3s|openshift\s+virtualization|docker|podman|oci\s+image|oci\s+images|oci\s+runtimes|containerd|cri-o|"
    r"cncf|gitops|argo\s*cd|argo\s+rollouts|argo\s+workflows|flux|flagger|helm|kustomize|ebpf|"
    r"opentelemetry|otel|istio|cilium|calico|ovn-kubernetes|gateway\s+api|cloudnativepg|"
    r"kafka\s+4|strimzi|crossplane|kro|velero|volsync|rook-ceph|longhorn|openebs|vcluster|"
    r"kamaji|hypershift|cluster\s+api|capi|kubeflow|kserve|kueue|kyverno|gatekeeper|"
    r"spiffe|spire|cert-manager|litmuschaos|chaos\s+mesh|spcs|statefulset|poddisruptionbudget|pdb|"
    r"hpa|vpa|keda|knative|backstage|dapr)\b",
    re.IGNORECASE,
)

_ROLE_PLATFORM_RE = re.compile(
    r"\b(platform\s+engineering|platform\s+layer|internal\s+developer\s+platform|idp|idps|backstage|"
    r"golden\s+path|golden\s+paths|terraform|opentofu|iac|bicep|avm|crossplane|kro|ansible|gitops|"
    r"argo\s*cd|argo\s+rollouts|flux|flagger|ci/cd|ci\s+and\s+cd|pipeline|pipelines|jenkins|"
    r"github\s+actions|azure\s+pipelines|azure\s+devops|simulated\s+stacks|terrafound|terraformer|"
    r"aztfexport|dagger|dab|dabs)\b",
    re.IGNORECASE,
)
_ROLE_K8S_SRE_RE = re.compile(
    r"\b(kubernetes|k8s|kubectl|aks|eks|gke|nkp|rke2|k3s|sre|site\s+reliability|day\s+2\s+operations|observability|"
    r"opentelemetry|otel|grafana|datadog|prometheus|ebpf|beyla|autoscal\w*|hpa|vpa|keda|karpenter|"
    r"backup|disaster\s+recovery|failover|failback|resiliency|resilience|chaos\s+engineering|"
    r"litmuschaos|chaos\s+mesh|stop\s+signal\w*|pod\s+lifecycle|statefulset|outage|rca|"
    r"troubleshooting|incident|service\s+mesh|istio|cilium|gateway\s+api|rook-ceph|longhorn|"
    r"cloudnativepg|multi-tenancy|vcluster|kamaji|cluster\s+api|kubevirt)\b",
    re.IGNORECASE,
)
_ROLE_DEVOPS_SRE_RE = re.compile(r"\b(sre|site\s+reliability)\b", re.IGNORECASE)
_ROLE_AI_MLOPS_RE = re.compile(
    r"\b(ai|ai-native|ai-era|aiops|genai|gen-ai|llm|llms|llmops|mlops|rag|mcp|"
    r"model\s+context\s+protocol|ai\s+agent\w*|agentic|coding\s+agent\w*|sre\s+agent|ops\s+agent|"
    r"agentcore|bedrock|foundry|vertex\s+ai|gemini\s+cloud\s+assist|bits\s+ai|copilot|"
    r"langgraph|langchain|llamaindex|adk|inference|vllm|kserve|gpu|gpus|kubeflow|mlflow|feast|"
    r"garak|promptfoo|deepeval|ragas|neocloud\w*|cortex\s+ai|mosaic\s+ai|fabric\s+iq|"
    r"ai-dlc|software\s+factories|ai-pm|ai\s+engineer\w*|ml\s+engineer\w*)\b",
    re.IGNORECASE,
)
_ROLE_SECURITY_RE = re.compile(
    r"\b(security|security-as-code|devsecops|zero-trust|zero\s+trust|waf|policy-as-code|"
    r"policy\s+as\s+code|validatingadmissionpolicy|cel|kyverno|gatekeeper|opa|rbac|secret|secrets|"
    r"kms|cmk|entra\s+id|entra\s+agent\s+id|active\s+directory|identity|pki|spiffe|spire|"
    r"cert-manager|mtls|mutual\s+tls|slsa|sbom|syft|trivy|cosign|sigstore|guardrails|garak|"
    r"red-teaming|vulnerability|worm|vpc\s+service\s+controls|privatelink|private\s+link|"
    r"permissions\s+boundary|compliance|eu\s+dora|nis2|eu\s+ai\s+act|sovereignty|codeowners|"
    r"rulesets|autofix|secret\s+protection)\b",
    re.IGNORECASE,
)
_ROLE_DEVOPS_SEC_RE = re.compile(r"\b(security-as-code|opa|kyverno)\b", re.IGNORECASE)
_ROLE_FINOPS_STRATEGY_RE = re.compile(
    r"\b(finops|tco|unit\s+economics|cost\s+optimization|cost\s+monitoring|opencost|price\s+changes|"
    r"pricing|licensing|volume-discount|reservation|savings|tail\s+sampling|tiering|"
    r"post-scrum|scrum|kanban|methodology|methodologies|role\s+evolution|specialization\s+lanes|"
    r"devops\s+2030|career|pay\s+leverage|salary|compensation|hiring|culture\s+fit|culture\s+add|"
    r"dead\s+sea\s+effect|attrition|retention|leadership|team\s+topologies|forward\s+deployed|"
    r"fde|ai-pm|product\s+manager)\b",
    re.IGNORECASE,
)


def _slugify_heading(text: str) -> str:
    clean = html.unescape(text).lower().replace("&", "")
    clean = re.sub(r"[^a-z0-9\s-]", "", clean)
    clean = re.sub(r"\s+", "-", clean.strip())
    clean = re.sub(r"-+", "-", clean)
    return clean.strip("-")


def _strip_markdown(text: str) -> str:
    txt = html.unescape(text)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"[`*_]{1,3}", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def _classify_clouds(primary_text: str, full_card_text: str, category_slug: str) -> List[str]:
    clouds: List[str] = []
    is_lakehouse = category_slug in ("databricks", "snowflake", "lakehouse-data-platforms")
    if category_slug == "azure" or is_lakehouse or _AZURE_RE.search(primary_text):
        clouds.append("Azure")
    if category_slug.startswith("aws") or is_lakehouse or _AWS_RE.search(primary_text):
        clouds.append("AWS")
    if category_slug == "GoogleCloudPlatform" or is_lakehouse or _GCP_RE.search(primary_text):
        clouds.append("GCP")
    if (
        category_slug.startswith("eu-")
        or category_slug in ("kubernetes-on-premise", "vmware-exit-virtualization", "nutanix", "openshift", "ocp5", "ocp4", "rancher")
        or _EU_ONPREM_RE.search(primary_text)
    ):
        clouds.append("EU Sovereign & On-Prem")
    if (
        category_slug.startswith("kubernetes")
        or category_slug in (
            "docker", "helm", "argo", "flux", "gitops", "istio", "servicemesh",
            "crossplane", "grafana", "prometheus", "openshift", "ocp5", "rancher",
        )
        or _K8S_CNCF_RE.search(primary_text)
    ):
        clouds.append("Kubernetes & CNCF")
    if not clouds:
        if _K8S_CNCF_RE.search(full_card_text):
            clouds.append("Kubernetes & CNCF")
        else:
            clouds.append("Multi-Cloud & Agnostic")
    return clouds


def _classify_roles(primary_text: str, full_card_text: str, category_slug: str) -> List[str]:
    roles: List[str] = []
    if (
        category_slug in (
            "iac", "terraform", "ansible", "crossplane", "argo", "flux", "gitops",
            "cicd", "jenkins", "developerportals", "devops", "scaffolding", "pulumi",
        )
        or _ROLE_PLATFORM_RE.search(full_card_text)
    ):
        roles.append("Platform & IaC")
    if (
        category_slug.startswith("kubernetes")
        or category_slug in ("sre", "monitoring", "grafana", "prometheus", "chaos-engineering")
        or _ROLE_K8S_SRE_RE.search(primary_text)
        or (category_slug == "devops" and _ROLE_DEVOPS_SRE_RE.search(full_card_text))
    ):
        roles.append("Kubernetes & SRE")
    if (
        category_slug in (
            "ai", "ai-agents-mcp", "ai-engineering", "ai-eng-core-stack", "ai-eng-app-frameworks",
            "ai-eng-infra-cloud", "ai-eng-prod-evals", "ai-rag-okf", "agentic-ai-stack",
            "enterprise-ai-platforms", "mlops", "chatgpt",
        )
        or _ROLE_AI_MLOPS_RE.search(primary_text)
    ):
        roles.append("AI & MLOps")
    if (
        category_slug in ("kubernetes-security", "securityascode", "devsecops", "aws-security")
        or _ROLE_SECURITY_RE.search(primary_text)
        or (category_slug == "devops" and _ROLE_DEVOPS_SEC_RE.search(full_card_text))
    ):
        roles.append("Security & Governance")
    if (
        category_slug in ("finops", "project-management-methodology", "interview-questions", "forward-deployed-engineering")
        or _ROLE_FINOPS_STRATEGY_RE.search(primary_text)
    ):
        roles.append("FinOps & Strategy")
    if not roles:
        roles.append("Platform & IaC")
    return roles


def extract_blueprints_catalog(index_md: str) -> List[Dict]:
    """Parse all domain tracks and their Visual Architecture Blueprints from index.md."""
    if _BLUEPRINTS_START not in index_md:
        raise ValueError(f"Could not locate {_BLUEPRINTS_START!r} in index_md")
    start_idx = index_md.index(_BLUEPRINTS_START)
    end_idx = index_md.index(_BLUEPRINTS_END, start_idx) if _BLUEPRINTS_END in index_md[start_idx:] else len(index_md)
    region = index_md[start_idx:end_idx]

    track_matches = list(re.finditer(r"(?m)^## ([^\n]+)$", region))
    catalog: List[Dict] = []

    for t_i, t_m in enumerate(track_matches):
        track_number = t_i + 1
        track_title = html.unescape(t_m.group(1).strip())
        t_start = t_m.end()
        t_end = track_matches[t_i + 1].start() if t_i + 1 < len(track_matches) else len(region)
        track_body = region[t_start:t_end]

        card_matches = list(re.finditer(r"(?m)^### ([^\n]+)$", track_body))
        for c_i, c_m in enumerate(card_matches):
            raw_title = c_m.group(1).strip()
            title = html.unescape(raw_title)
            anchor = _slugify_heading(raw_title)
            c_start = c_m.end()
            c_end = card_matches[c_i + 1].start() if c_i + 1 < len(card_matches) else len(track_body)
            block = track_body[c_start:c_end]

            svgs_raw = re.findall(r"\(((?:/?images/)[^)]+\.svg)\)", block)
            svg_urls: List[str] = []
            for s in svgs_raw:
                norm = s if s.startswith("/") else f"/{s}"
                if norm not in svg_urls:
                    svg_urls.append(norm)
            if not svg_urls:
                continue

            badge_m = re.search(r'<span class="devops-stack-badge">([^<]+)</span>', block)
            badge = html.unescape(badge_m.group(1).strip()) if badge_m else track_title

            info_m = re.search(r'!!! [a-z]+ "([^"]+)"\n((?:\s{4}.*\n)+)', block)
            info_hdr = ""
            summary_raw = ""
            if info_m:
                info_hdr = html.unescape(info_m.group(1).strip())
                summary_raw = " ".join(line.strip() for line in info_m.group(2).splitlines())
            info_body_full = _strip_markdown(summary_raw)
            summary = info_body_full
            if len(summary) > 260:
                summary = summary[:257].rsplit(" ", 1)[0] + "..."

            deep_url = f"/#{anchor}"
            explore_m = re.search(r"👉\s*\[\*\*[^\]]+\*\*\]\(([a-zA-Z0-9_-]+)\.md(#[^)]+)?\)", block)
            if explore_m:
                deep_url = f"/{explore_m.group(1)}/{explore_m.group(2) or ''}"
            else:
                any_md = re.search(r"\]\(([a-zA-Z0-9_-]+)\.md(#[^)]+)?\)", block)
                if any_md:
                    deep_url = f"/{any_md.group(1)}/{any_md.group(2) or ''}"

            cat_slug = deep_url.partition("#")[0].strip("/") or "devops"
            cat_title = get_readable_category(cat_slug)

            nubenetes_repos = sorted(set(re.findall(r"https://github\.com/nubenetes/[A-Za-z0-9_.-]+", block)))
            tagged_repos = re.findall(
                r"\[[^\]]*🐙[^\]]*\]\((https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)\)",
                block,
            )
            personal_repos = list(dict.fromkeys(
                f"https://github.com/{m.group(1)}/{m.group(2)}"
                for m in re.finditer(r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", block)
                if m.group(1).lower() not in _NON_PERSONAL_GITHUB_OWNERS
            ))
            repos = list(dict.fromkeys(nubenetes_repos + tagged_repos + personal_repos))
            medium_articles = list(dict.fromkeys(_MEDIUM_PERSONAL_RE.findall(block)))
            videos_found = set(
                v.replace("&amp;", "&")
                for v in re.findall(
                    r"https://www\.youtube\.com/(?:playlist\?list=[A-Za-z0-9_-]+|watch\?v=[A-Za-z0-9_-]+(?:&amp;list=[A-Za-z0-9_-]+|&list=[A-Za-z0-9_-]+)?)",
                    block,
                )
            )
            for vm in re.finditer(
                r"\]\(((?:https://nubenetes\.com)?/?videos(?:/[a-zA-Z0-9_-]+)?(?:\.md)?/?(?:#[A-Za-z0-9_-]+)?)\)",
                block,
            ):
                raw_v = vm.group(1).strip()
                if raw_v.startswith("https://nubenetes.com"):
                    raw_v = raw_v[len("https://nubenetes.com"):]
                path_p, _, frag_p = raw_v.partition("#")
                path_p = path_p.strip("/")
                path_p = re.sub(r"\.md$", "", path_p)
                if path_p.endswith("/index"):
                    path_p = path_p[:-len("/index")]
                norm_v = f"/{path_p}/" + (f"#{frag_p}" if frag_p else "")
                videos_found.add(norm_v)
            videos = sorted(videos_found)

            has_open_attr = any(re.search(r"\bopen\b", tag) for tag in re.findall(r"<details\b[^>]*>", block))
            outside_details = re.sub(r"<details\b.*?</details>", "", block, flags=re.DOTALL)
            has_outside_img = bool(re.search(r"<img\b|!\[", outside_details))
            is_open = "devops-stack-showcase--open" in block or has_open_attr or has_outside_img
            on_homepage = bool(is_open or anchor in HOMEPAGE_FEATURED_FOLDED_ANCHORS)

            cleaned_info_body = _CROSS_REF_RE.sub("", info_body_full)
            primary_text = f"{title} {badge} {info_hdr} {cleaned_info_body}"
            full_card_text = f"{primary_text} {_CROSS_REF_RE.sub('', _strip_markdown(block))}"

            catalog.append({
                "id": f"bp-{len(catalog) + 1:02d}",
                "title": title,
                "anchor": anchor,
                "home_url": (
                    f"https://nubenetes.com/#{anchor}"
                    if on_homepage
                    else f"https://nubenetes.com/blueprints/#{anchor}"
                ),
                "track_number": track_number,
                "track_title": track_title,
                "is_flagship_open": is_open,
                "on_homepage": on_homepage,
                "badge": badge,
                "category_slug": cat_slug,
                "category_title": cat_title,
                "primary_svg": svg_urls[0],
                "svg_urls": svg_urls,
                "svg_count": len(svg_urls),
                "deep_dive_url": deep_url,
                "repo_urls": repos,
                "personal_repo_urls": personal_repos,
                "medium_article_urls": medium_articles,
                "video_urls": videos,
                "clouds": _classify_clouds(primary_text, full_card_text, cat_slug),
                "roles": _classify_roles(primary_text, full_card_text, cat_slug),
                "summary": summary,
            })

    if len(catalog) < 55:
        raise ValueError(f"Expected >= 55 architecture blueprints, found {len(catalog)}")
    return catalog


def build_curated_homepage_markdown(full_index_md: str, catalog: List[Dict]) -> str:
    """Return a slimmed homepage markdown keeping only open flagships + featured track anchors.

    Also appends a ``/blueprints/?track=N`` bridge link at the bottom of each track and
    rewrites off-homepage ``#anchor`` links inside Start Here / Learning Paths / Decision
    Matrix directly to their V2 Category Hub deep-dive URLs so zero homepage anchors break.
    """
    if _BLUEPRINTS_START not in full_index_md:
        return full_index_md
    start_idx = full_index_md.index(_BLUEPRINTS_START)
    end_idx = (
        full_index_md.index(_BLUEPRINTS_END, start_idx)
        if _BLUEPRINTS_END in full_index_md[start_idx:]
        else len(full_index_md)
    )
    region = full_index_md[start_idx:end_idx]

    on_home_anchors = {bp["anchor"] for bp in catalog if bp.get("on_homepage")}
    off_home_map = {bp["anchor"]: bp["deep_dive_url"] for bp in catalog if not bp.get("on_homepage")}

    track_matches = list(re.finditer(r"(?m)^## ([^\n]+)$", region))
    out_parts: List[str] = []
    if track_matches and track_matches[0].start() > 0:
        out_parts.append(region[: track_matches[0].start()])

    for t_i, t_m in enumerate(track_matches):
        track_num = t_i + 1
        track_title = html.unescape(t_m.group(1).strip())
        t_header = region[t_m.start() : t_m.end()]
        t_body_start = t_m.end()
        t_body_end = track_matches[t_i + 1].start() if t_i + 1 < len(track_matches) else len(region)
        t_body = region[t_body_start:t_body_end]

        card_matches = list(re.finditer(r"(?m)^### ([^\n]+)$", t_body))
        if not card_matches:
            out_parts.append(t_header + t_body)
            continue

        intro = t_body[: card_matches[0].start()]
        kept_blocks: List[str] = []
        track_total = 0

        for c_i, c_m in enumerate(card_matches):
            raw_title = c_m.group(1).strip()
            anchor = _slugify_heading(raw_title)
            c_start = c_m.start()
            c_end = card_matches[c_i + 1].start() if c_i + 1 < len(card_matches) else len(t_body)
            block = t_body[c_start:c_end]
            has_svg = bool(re.search(r"\(((?:/?images/)[^)]+\.svg)\)", block))
            if has_svg:
                track_total += 1
            if not has_svg or anchor in on_home_anchors:
                kept_blocks.append(block)

        out_parts.append(t_header)
        out_parts.append(intro)
        for blk in kept_blocks:
            out_parts.append(blk)
        kept_cnt = len(kept_blocks)
        if track_total > kept_cnt:
            tt_esc = html.escape(track_title)
            out_parts.append(
                f'<p class="v2-mosaic-bridge">📐 Showing <strong>{kept_cnt} of {track_total}</strong> '
                f'blueprints in <strong>{tt_esc}</strong> — '
                f'<a href="/blueprints/?track={track_num}"><strong>Explore all {track_total} Track {track_num} '
                f'Blueprints in the Interactive Gallery &rarr;</strong></a></p>\n\n'
            )

    curated_md = full_index_md[:start_idx] + "".join(out_parts) + full_index_md[end_idx:]

    # Rewrite any off-homepage #anchor links (Start Here / Paths / Quick Decision Matrix)
    # straight to their canonical V2 Category Hub deep-dive URLs.
    if off_home_map:
        curated_md = re.sub(
            r"\]\(#([^)\s]+)\)",
            lambda m: f"]({off_home_map[m.group(1)]})" if m.group(1) in off_home_map else m.group(0),
            curated_md,
        )
        curated_md = re.sub(
            r'href="#([^"\s]+)"',
            lambda m: f'href="{html.escape(off_home_map[m.group(1)], quote=True)}"'
            if m.group(1) in off_home_map
            else m.group(0),
            curated_md,
        )

    return curated_md


_TRACK_TAGLINES: Dict[int, str] = {
    1: "Containers, Kubernetes v1.38 primitives, Zero-Trust PKI, Entra ID, RBAC, Foundry governance, and CSPM.",
    2: "HPA/VPA/Karpenter/KEDA scaling, cgroup v2 resize, AKS/EKS container platforms, CNI/eBPF, and Gateway API.",
    3: "On-prem CAPI/RKE2 fleets, VMware vSphere 8 exit, virtualization, multi-tenancy, storage, and DORA DR.",
    4: "9-layer agentic systems, MAF/Foundry/AKS agents, production RAG, GPU inference, red-teaming, and EU AI sovereignty.",
    5: "GKE/Azure IDPs, Terraform/OpenTofu/Crossplane, state DR, Argo CD GitOps, policy-as-code, and SLSA L3 supply chain.",
    6: "7-pillar Grafana/Datadog stacks, Azure SRE & AWS Ops agents, Gemini Cloud Assist, OTel FinOps, and chaos drills.",
    7: "Architecture patterns, REST/mTLS, Kafka/queues, stateful protocols, CloudNativePG, HorizonDB, and open lakehouses.",
    8: "DevOps 2030 lanes, ADLC & Spec-Driven Dev, AI software factories, career tracks, MCP servers, and DevEx retention.",
}


def render_start_here_tracks_html(catalog: List[Dict]) -> str:
    """Render deterministic 2x4 Start Here Track cards with collapsible categorized blueprint drawers.

    Every blueprint in ``catalog`` is rendered as a direct clickable link (homepage anchor when
    featured on ``v2-docs/index.md``, or canonical V2 Category Hub deep-dive URL otherwise).
    Uses zero ``<h2>``–``<h4>`` tags so the right-column page outline and MD001 stay clean.
    """
    tracks: Dict[int, Dict] = {}
    for bp in catalog:
        tnum = int(bp["track_number"])
        tentry = tracks.setdefault(
            tnum,
            {"title": bp["track_title"], "items": []},
        )
        tentry["items"].append(bp)

    sorted_nums = sorted(tracks.keys())
    num_tracks = len(sorted_nums)
    total = len(catalog)

    out: List[str] = [
        '<div class="nb-start-tracks-wrap" markdown="0">',
        '<div class="nb-start-tracks-bar">',
        (
            f'<div class="nb-start-tracks-bar__meta">'
            f'<strong>{num_tracks} domain tracks</strong> &middot; '
            f'<strong>{total}</strong> clickable blueprints &middot; '
            f'expand any card for categorized lists'
            f'</div>'
        ),
        (
            f'<button type="button" id="nb-start-tracks-toggle" '
            f'class="nb-start-tracks-bar__btn" aria-expanded="false">'
            f'Expand all {num_tracks} tracks</button>'
        ),
        '</div>',
        '<div class="nb-start-tracks-grid">',
    ]

    for tnum in sorted_nums:
        tentry = tracks[tnum]
        title = tentry["title"]
        items = tentry["items"]
        count = len(items)
        t_anchor = _slugify_heading(title)
        tagline = _TRACK_TAGLINES.get(
            tnum,
            "Curated vendor-neutral vector architecture blueprints and production deep dives.",
        )

        # Group items by category hub (preserving item order within each category).
        cats: Dict[str, Dict] = {}
        for bp in items:
            cslug = bp.get("category_slug") or bp["deep_dive_url"].partition("#")[0].strip("/") or "devops"
            ctitle = bp.get("category_title") or get_readable_category(cslug)
            cat_url = bp["deep_dive_url"].partition("#")[0] or f"/{cslug}/"
            centry = cats.setdefault(
                cslug,
                {"title": ctitle, "url": cat_url, "items": []},
            )
            centry["items"].append(bp)

        sorted_cats = sorted(cats.values(), key=lambda c: (-len(c["items"]), c["title"].lower()))
        num_cats = len(sorted_cats)

        chips: List[str] = []
        for c in sorted_cats[:4]:
            chips.append(
                f'<a class="nb-start-track__chip" href="{html.escape(c["url"], quote=True)}">'
                f'{html.escape(c["title"])} <span>{len(c["items"])}</span></a>'
            )
        if num_cats > 4:
            chips.append(
                f'<span class="nb-start-track__chip nb-start-track__chip--more">'
                f'+{num_cats - 4} hubs</span>'
            )

        cat_groups_html: List[str] = []
        for c in sorted_cats:
            li_parts: List[str] = []
            for bp in c["items"]:
                href = f"#{bp['anchor']}" if bp.get("on_homepage") else bp["deep_dive_url"]
                if bp.get("is_flagship_open"):
                    flag = (
                        ' <span class="nb-start-track__flag nb-start-track__flag--open" '
                        'title="Open by default on this page">⭐ Open</span>'
                    )
                elif bp.get("on_homepage"):
                    flag = (
                        ' <span class="nb-start-track__flag nb-start-track__flag--home" '
                        'title="Featured on this page">🏠 On page</span>'
                    )
                else:
                    flag = ""
                li_parts.append(
                    f'<li><a href="{html.escape(href, quote=True)}">'
                    f'{html.escape(bp["title"])}</a>{flag}</li>'
                )
            cat_groups_html.append(
                '<div class="nb-start-track__cat-group">'
                f'<div class="nb-start-track__cat-head">'
                f'<a href="{html.escape(c["url"], quote=True)}">{html.escape(c["title"])}</a>'
                f' <span>{len(c["items"])}</span></div>'
                f'<ul class="nb-start-track__items">{"".join(li_parts)}</ul>'
                '</div>'
            )

        out.append(
            f'<article class="nb-start-track" data-start-track="{tnum}">'
            '<div class="nb-start-track__top">'
            f'<span class="nb-start-track__num">{tnum:02d}</span>'
            f'<a class="nb-start-track__title" href="#{html.escape(t_anchor, quote=True)}">'
            f'{html.escape(title)}</a>'
            f'<span class="nb-start-track__count" data-start-track-count="{tnum}">{count} blueprints</span>'
            '</div>'
            f'<p class="nb-start-track__tagline">{html.escape(tagline)}</p>'
            f'<div class="nb-start-track__chips">{"".join(chips)}</div>'
            '<details class="nb-start-track__details">'
            f'<summary class="nb-start-track__summary">Browse all {count} blueprints ({num_cats} hubs)</summary>'
            f'<div class="nb-start-track__cat-list">{"".join(cat_groups_html)}</div>'
            '</details>'
            '<div class="nb-start-track__foot">'
            f'<a class="nb-start-track__gallery-link" href="/blueprints/?track={tnum}">'
            f'Open Track {tnum} in Gallery ({count}) &rarr;</a>'
            '</div>'
            '</article>'
        )

    out.extend(['</div>', '</div>'])
    return "\n".join(out)


def render_blueprints_gallery_md(catalog: List[Dict]) -> str:
    """Render v2-docs/blueprints.md as a filterable visual gallery of all blueprints."""
    total = len(catalog)
    tracks: Dict[int, Dict] = {}
    cat_meta: Dict[str, Dict] = {}
    track_cat_meta: Dict[int, Dict[str, Dict]] = {}
    for item in catalog:
        tnum = item["track_number"]
        tracks.setdefault(tnum, {"title": item["track_title"], "items": []})["items"].append(item)
        cslug = item.get("category_slug") or item["deep_dive_url"].partition("#")[0].strip("/") or "devops"
        ctitle = item.get("category_title") or get_readable_category(cslug)
        entry = cat_meta.setdefault(cslug, {"title": ctitle, "count": 0})
        entry["count"] += 1
        tcat = track_cat_meta.setdefault(tnum, {}).setdefault(cslug, {"title": ctitle, "count": 0})
        tcat["count"] += 1

    cat_options = sorted(cat_meta.items(), key=lambda kv: (-kv[1]["count"], kv[1]["title"].lower()))

    cloud_filters = [
        "Kubernetes & CNCF",
        "Azure",
        "AWS",
        "EU Sovereign & On-Prem",
        "GCP",
        "Multi-Cloud & Agnostic",
    ]
    role_filters = [
        "Kubernetes & SRE",
        "Platform & IaC",
        "Security & Governance",
        "AI & MLOps",
        "FinOps & Strategy",
    ]
    asset_defs = [
        ("Flagship Open", "⭐ Open Flagships", lambda it: bool(it.get("is_flagship_open"))),
        ("Homepage Showcase", "🏠 Homepage", lambda it: bool(it.get("on_homepage"))),
        ("Multi-Diagram", "🖼️ Multi-SVG", lambda it: int(it.get("svg_count", 1)) > 1),
        ("Has Companion Video", "📺 Video Series", lambda it: bool(it.get("video_urls"))),
        ("Has GitHub Repo", "🐙 GitHub Repo", lambda it: bool(it.get("repo_urls"))),
        ("GitHub Personal Repo", "👤 GitHub Personal Repo", lambda it: bool(it.get("personal_repo_urls"))),
        ("Medium Personal Article", "✍️ Medium Personal Article", lambda it: bool(it.get("medium_article_urls"))),
    ]
    cloud_counts = {cf: sum(1 for it in catalog if cf in it["clouds"]) for cf in cloud_filters}
    role_counts = {rf: sum(1 for it in catalog if rf in it["roles"]) for rf in role_filters}
    asset_counts = {key: sum(1 for it in catalog if pred(it)) for key, _lbl, pred in asset_defs}

    lines = [
        "---",
        "type: architecture-gallery",
        'okf_version: "0.3"',
        'name: "Nubenetes Visual Architecture Blueprints Gallery"',
        "trust: verified",
        "freshness: active",
        f'description: "Interactive visual catalog of all {total} original Nubenetes Cloud Native, Kubernetes, Agentic AI, Sovereign Cloud, GitOps, and Platform Engineering vector SVG architecture blueprints across {len(cat_options)} Category Hubs."',
        "search:",
        "  boost: 3",
        "---",
        "",
        "# Visual Architecture Blueprints Gallery",
        "",
        f'!!! info "{total} Original Dark-Slate Vector Architecture Blueprints Across {len(tracks)} Balanced Domain Tracks and {len(cat_options)} Category Hubs"',
        f"    Browse and filter all **{total} Nubenetes vector SVG blueprints** by **Cloud**, **Engineering Role**, **Category Hub**, or **Track** — switch between the visual **Grid** and **Compact** index, or click any diagram to zoom, pan, and step through filtered blueprints with `← / →`. Every card links straight to its full **Category Deep Dive** and machine-readable **[`/api/blueprints.json`](/api/blueprints.json)** / **[`/llms-full.txt`](/llms-full.txt)** endpoints.",
        "",
        '<div class="nb-bp-gallery" markdown="0">',
        '<div class="nb-bp-gallery-controls">',
        '<div class="nb-bp-controls-top">',
        '<div class="v2-search-wrapper">',
        '<label for="nb-bp-search" class="visually-hidden">Filter architecture blueprints</label>',
        '<input id="nb-bp-search" type="search" class="v2-search-input" placeholder="Search blueprints, tech, or hubs (e.g. CAF, eBPF, RAG, Karpenter, 2030)..." autocomplete="off" />',
        '<button type="button" id="nb-bp-search-clear" class="v2-search-clear" aria-label="Clear blueprint search" hidden>&times;</button>',
        '<kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>',
        '</div>',
        '<div class="v2-sort-group">',
        '<label for="nb-bp-track" class="v2-sort-label">Track</label>',
        '<select id="nb-bp-track" class="v2-sort-select">',
        f'<option value="all" selected>All {len(tracks)} Tracks</option>',
    ]
    for tnum in sorted(tracks.keys()):
        ttitle = html.escape(tracks[tnum]["title"])
        tcnt = len(tracks[tnum]["items"])
        lines.append(f'<option value="{tnum}">{tnum}. {ttitle} ({tcnt})</option>')
    lines.extend([
        '</select>',
        '</div>',
        '<div class="v2-sort-group">',
        '<label for="nb-bp-category" class="v2-sort-label">Category</label>',
        '<select id="nb-bp-category" class="v2-sort-select">',
        f'<option value="all" selected>All {len(cat_options)} Category Hubs</option>',
    ])
    for cslug, cinfo in cat_options:
        lines.append(
            f'<option value="{html.escape(cslug, quote=True)}">{html.escape(cinfo["title"])} ({cinfo["count"]})</option>'
        )
    lines.extend([
        '</select>',
        '</div>',
        '<div class="v2-sort-group">',
        '<label for="nb-bp-sort" class="v2-sort-label">Sort</label>',
        '<select id="nb-bp-sort" class="v2-sort-select">',
        '<option value="track" selected>Track Order</option>',
        '<option value="newest">Recently Added</option>',
        '<option value="az">Title (A–Z)</option>',
        '</select>',
        '</div>',
        '<div class="v2-segmented nb-bp-view-switch" role="group" aria-label="Gallery view density">',
        '<button type="button" class="v2-seg-btn nb-bp-view-btn" data-bp-view="grid" aria-pressed="true" title="Visual card grid">▦ Grid</button>',
        '<button type="button" class="v2-seg-btn nb-bp-view-btn" data-bp-view="compact" aria-pressed="false" title="Compact high-density index">☰ Compact</button>',
        '</div>',
        '</div>',
        '<div class="nb-bp-pill-toolbar" role="toolbar" focusgroup="toolbar wrap" aria-label="Filter blueprints by Cloud, Role, or Format">',
        '<div class="nb-bp-facet-group" role="group" aria-label="All and Cloud Ecosystems">',
        f'<button type="button" class="nb-bp-pill active" data-bp-filter="all" data-bp-group="all" aria-pressed="true"><span class="v2-pill-label">All Blueprints</span><span class="v2-pill-count">{total}</span></button>',
        '<span class="nb-bp-facet-label" aria-hidden="true">Cloud:</span>',
    ])
    for cf in cloud_filters:
        if cloud_counts[cf] > 0:
            cf_esc = html.escape(cf, quote=True)
            lines.append(
                f'<button type="button" class="nb-bp-pill" data-bp-filter="{cf_esc}" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">{cf_esc}</span><span class="v2-pill-count">{cloud_counts[cf]}</span></button>'
            )
    lines.extend([
        '</div>',
        '<div class="nb-bp-facet-group" role="group" aria-label="Engineering Roles">',
        '<span class="nb-bp-facet-label" aria-hidden="true">Role:</span>',
    ])
    for rf in role_filters:
        if role_counts[rf] > 0:
            rf_esc = html.escape(rf, quote=True)
            lines.append(
                f'<button type="button" class="nb-bp-pill" data-bp-filter="{rf_esc}" data-bp-group="role" aria-pressed="false"><span class="v2-pill-label">{rf_esc}</span><span class="v2-pill-count">{role_counts[rf]}</span></button>'
            )
    lines.extend([
        '</div>',
        '<div class="nb-bp-facet-group" role="group" aria-label="Highlights and Companion Assets">',
        '<span class="nb-bp-facet-label" aria-hidden="true">Highlights:</span>',
    ])
    for akey, albl, _pred in asset_defs:
        if asset_counts[akey] > 0:
            ak_esc = html.escape(akey, quote=True)
            al_esc = html.escape(albl)
            lines.append(
                f'<button type="button" class="nb-bp-pill" data-bp-filter="{ak_esc}" data-bp-group="asset" aria-pressed="false"><span class="v2-pill-label">{al_esc}</span><span class="v2-pill-count">{asset_counts[akey]}</span></button>'
            )
    lines.extend([
        '</div>',
        '</div>',
        '<div class="v2-filter-stats">',
        f'<span class="v2-stats-summary" role="status" aria-live="polite">Showing <strong id="nb-bp-visible">{total}</strong> of <strong>{total}</strong> blueprints</span>',
        '<button type="button" id="nb-bp-reset" class="v2-reset-btn" hidden>Reset filters</button>',
        '</div>',
        '</div>',
        '<div id="nb-bp-empty" class="nb-bp-empty" hidden>',
        '<p class="nb-bp-empty__title">No architecture blueprints match your current filter combination.</p>',
        '<p class="nb-bp-empty__sub">Try clearing a facet pill, switching Category Hub or Track to All, or broadening your search term.</p>',
        '<button type="button" id="nb-bp-empty-reset" class="nb-bp-empty__btn">Reset all filters</button>',
        '</div>',
    ])

    # Pre-rendered sticky right-sidebar 2-level taxonomy tree (Track -> Category Hubs),
    # hydrated into Material's .md-sidebar--secondary by docs/static/v2_filter.js.
    lines.extend([
        '<div id="nb-bp-toc" class="nb-bp-toc" hidden>',
        '<div class="nb-bp-toc__header">',
        f'<span class="nb-bp-toc__heading">Tracks &amp; Hubs <span id="nb-bp-toc-total" class="nb-bp-toc__total">{total}</span></span>',
        '<div class="nb-bp-toc__tools">',
        '<button type="button" id="nb-bp-toc-reset" class="nb-bp-toc__tool-btn nb-bp-toc__tool-btn--reset" hidden>Reset</button>',
        '<button type="button" id="nb-bp-toc-expand" class="nb-bp-toc__tool-btn" aria-expanded="false">Expand all</button>',
        '</div>',
        '</div>',
        '<div class="nb-bp-toc__tracks" role="region" aria-label="Blueprint domain tracks and nested category hubs">',
    ])
    for tnum in sorted(tracks.keys()):
        is_first = (tnum == 1)
        ttitle_esc = html.escape(tracks[tnum]["title"])
        tcnt = len(tracks[tnum]["items"])
        tcats = sorted(
            track_cat_meta.get(tnum, {}).items(),
            key=lambda kv: (-kv[1]["count"], kv[1]["title"].lower()),
        )
        grp_cls = "nb-bp-toc__group is-open" if is_first else "nb-bp-toc__group"
        exp_str = "true" if is_first else "false"
        hid_attr = "" if is_first else " hidden"
        lines.extend([
            f'<div class="{grp_cls}" data-toc-track-group="{tnum}">',
            '<div class="nb-bp-toc__track-row">',
            f'<button type="button" class="nb-bp-toc__toggle" data-bp-toc-toggle="{tnum}" aria-expanded="{exp_str}" aria-controls="nb-bp-toc-cats-{tnum}" aria-label="Toggle Track {tnum} category hubs">&#9656;</button>',
            f'<a href="#track-{tnum}" class="nb-bp-toc__track-link" data-bp-toc-track="{tnum}">'
            f'<span class="nb-bp-toc__num">{tnum}.</span>'
            f'<span class="nb-bp-toc__label">{ttitle_esc}</span>'
            f'<span class="nb-bp-toc__count" data-toc-track-count="{tnum}">{tcnt}</span>'
            '</a>',
            '</div>',
            f'<ul id="nb-bp-toc-cats-{tnum}" class="nb-bp-toc__cats" data-toc-cats="{tnum}"{hid_attr}>',
        ])
        for cslug, cinfo in tcats:
            cs_esc = html.escape(cslug, quote=True)
            ct_esc = html.escape(cinfo["title"])
            ct_attr = html.escape(cinfo["title"], quote=True)
            ccnt = cinfo["count"]
            lines.append(
                '<li class="nb-bp-toc__cat-item">'
                f'<button type="button" class="nb-bp-toc__cat-btn" data-bp-toc-cat="{cs_esc}" data-bp-toc-cat-track="{tnum}" aria-pressed="false" title="Filter Track {tnum} by {ct_attr} ({ccnt})">'
                f'<span class="nb-bp-toc__cat-label">{ct_esc}</span>'
                f'<span class="nb-bp-toc__count" data-toc-cat-count="{tnum}:{cs_esc}">{ccnt}</span>'
                '</button>'
                '</li>'
            )
        lines.extend([
            '</ul>',
            '</div>',
        ])
    lines.extend([
        '</div>',
        '<details class="nb-bp-toc__all-hubs">',
        f'<summary class="nb-bp-toc__all-summary">All {len(cat_options)} Category Hubs</summary>',
        '<ul class="nb-bp-toc__cats nb-bp-toc__cats--global">',
    ])
    for cslug, cinfo in cat_options:
        cs_esc = html.escape(cslug, quote=True)
        ct_esc = html.escape(cinfo["title"])
        ct_attr = html.escape(cinfo["title"], quote=True)
        ccnt = cinfo["count"]
        lines.append(
            '<li class="nb-bp-toc__cat-item">'
            f'<button type="button" class="nb-bp-toc__global-cat-btn" data-bp-toc-global-cat="{cs_esc}" aria-pressed="false" title="Filter all tracks by {ct_attr} ({ccnt})">'
            f'<span class="nb-bp-toc__cat-label">{ct_esc}</span>'
            f'<span class="nb-bp-toc__count" data-toc-global-cat-count="{cs_esc}">{ccnt}</span>'
            '</button>'
            '</li>'
        )
    lines.extend([
        '</ul>',
        '</details>',
        '</div>',
    ])

    svg_dims = get_svg_intrinsic_dimensions()
    card_idx = 0
    for tnum in sorted(tracks.keys()):
        ttitle = html.escape(tracks[tnum]["title"])
        titems = tracks[tnum]["items"]
        lines.append(f'<section id="track-{tnum}" class="nb-bp-track-section" data-track-section="{tnum}" tabindex="-1">')
        lines.append(f'<h2>Track {tnum}: {ttitle} <span class="nb-bp-track-count">{len(titems)}</span></h2>')
        lines.append('<div class="nb-bp-grid">')
        for item in titems:
            card_idx += 1
            cslug = item.get("category_slug") or item["deep_dive_url"].partition("#")[0].strip("/") or "devops"
            ctitle = item.get("category_title") or get_readable_category(cslug)
            card_tags = list(item["clouds"]) + list(item["roles"])
            if item.get("is_flagship_open"):
                card_tags.append("Flagship Open")
            if item.get("on_homepage"):
                card_tags.append("Homepage Showcase")
            if int(item.get("svg_count", 1)) > 1:
                card_tags.append("Multi-Diagram")
            if item.get("video_urls"):
                card_tags.append("Has Companion Video")
            if item.get("repo_urls"):
                card_tags.append("Has GitHub Repo")
            if item.get("personal_repo_urls"):
                card_tags.append("GitHub Personal Repo")
            if item.get("medium_article_urls"):
                card_tags.append("Medium Personal Article")
            tags_joined = "|".join(card_tags)
            svgs_joined = "|".join(item["svg_urls"])
            extra_source_tokens = " ".join(
                list(item.get("personal_repo_urls") or [])
                + list(item.get("medium_article_urls") or [])
                + (["personal repo"] if item.get("personal_repo_urls") else [])
                + (["medium article"] if item.get("medium_article_urls") else [])
            )
            search_blob = (
                f"{item['title']} {item['badge']} {item['summary']} {item['track_title']} "
                f"{ctitle} {cslug} {' '.join(card_tags)} {extra_source_tokens}"
            )
            lazy_attrs = "" if card_idx <= 2 else ' loading="lazy" decoding="async"'
            title_esc = html.escape(item["title"])
            title_attr = html.escape(item["title"], quote=True)
            badge_esc = html.escape(item["badge"])
            summary_esc = html.escape(item["summary"])
            svg_esc = html.escape(item["primary_svg"], quote=True)
            deep_esc = html.escape(item["deep_dive_url"], quote=True)
            cslug_esc = html.escape(cslug, quote=True)
            ctitle_esc = html.escape(ctitle)
            ctitle_attr = html.escape(ctitle, quote=True)
            anchor_esc = html.escape(item["anchor"], quote=True)
            track_anchor_esc = html.escape(_slugify_heading(tracks[tnum]["title"]), quote=True)
            home_href = f"/#{anchor_esc}" if item.get("on_homepage") else f"/#{track_anchor_esc}"

            lines.append(
                f'<article class="nb-bp-card" id="{anchor_esc}" data-track="{tnum}" '
                f'data-cat="{cslug_esc}" '
                f'data-bp-order="{card_idx}" '
                f'data-tags="{html.escape(tags_joined, quote=True)}" '
                f'data-svgs="{html.escape(svgs_joined, quote=True)}" '
                f'data-bp-title="{title_attr}" '
                f'data-deep-url="{deep_esc}" '
                f'data-home-url="{home_href}" '
                f'data-search="{html.escape(search_blob, quote=True)}">'
            )
            svg_fname = item["primary_svg"].rsplit("/", 1)[-1]
            wh = svg_dims.get(svg_fname)
            wh_attrs = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
            lines.append(
                f'<a class="nb-bp-card__visual" href="{svg_esc}" target="_blank" rel="noopener noreferrer" '
                f'title="Inspect diagram: {title_attr}">'
                f'<img class="nb-bp-card__img" src="{svg_esc}" alt="{title_attr}"{wh_attrs}{lazy_attrs} />'
                f'</a>'
            )
            lines.append('<div class="nb-bp-card__body">')
            lines.append('<div class="nb-bp-card__badges">')
            lines.append(
                f'<button type="button" class="nb-bp-card__cat-chip" data-bp-cat-jump="{cslug_esc}" '
                f'title="Filter blueprints in {ctitle_attr}">📂 {ctitle_esc}</button>'
            )
            if item.get("is_flagship_open"):
                lines.append('<span class="nb-bp-card__flagship">⭐ Flagship</span>')
            lines.append(f'<span class="nb-bp-card__badge">{badge_esc}</span>')
            lines.append('</div>')
            lines.append(f'<h3 class="nb-bp-card__title">{title_esc}</h3>')
            if summary_esc:
                lines.append(f'<p class="nb-bp-card__summary">{summary_esc}</p>')
            lines.append('<div class="nb-bp-card__tags">')
            for tg in list(item["clouds"]) + list(item["roles"]):
                tg_esc = html.escape(tg, quote=True)
                lines.append(
                    f'<button type="button" class="nb-bp-card__tag" data-bp-tag-jump="{tg_esc}" '
                    f'title="Toggle filter: {tg_esc}">{html.escape(tg)}</button>'
                )
            lines.append('</div>')
            lines.append('<div class="nb-bp-card__actions">')
            lines.append(f'<a class="nb-bp-card__action" href="{deep_esc}">📖 Deep Dive</a>')
            lines.append(
                f'<a class="nb-bp-card__action nb-bp-card__action--svg" href="{svg_esc}" target="_blank" rel="noopener noreferrer">'
                f'🔍 SVG{" (" + str(item["svg_count"]) + ")" if item["svg_count"] > 1 else ""} ↗</a>'
            )
            if item.get("on_homepage"):
                lines.append(
                    f'<a class="nb-bp-card__action nb-bp-card__action--home" href="/#{anchor_esc}" '
                    f'title="View in Homepage Track {tnum}">🏠 Track {tnum}</a>'
                )
            if item["repo_urls"]:
                repo_esc = html.escape(item["repo_urls"][0], quote=True)
                lines.append(
                    f'<a class="nb-bp-card__action" href="{repo_esc}" target="_blank" rel="noopener noreferrer">🐙 Repo ↗</a>'
                )
            if item.get("medium_article_urls"):
                med_esc = html.escape(item["medium_article_urls"][0], quote=True)
                lines.append(
                    f'<a class="nb-bp-card__action" href="{med_esc}" target="_blank" rel="noopener noreferrer">✍️ Article ↗</a>'
                )
            if item["video_urls"]:
                vid_url = item["video_urls"][0]
                vid_esc = html.escape(vid_url, quote=True)
                ext_attrs = ' target="_blank" rel="noopener noreferrer"' if vid_url.startswith("http") else ""
                lines.append(
                    f'<a class="nb-bp-card__action" href="{vid_esc}"{ext_attrs}>📺 Series{" ↗" if ext_attrs else ""}</a>'
                )
            lines.append('</div>')
            lines.append('</div>')
            lines.append('</article>')
        lines.append('</div>')
        lines.append('</section>')

    lines.extend([
        '</div>',
        "",
    ])
    return "\n".join(lines)
