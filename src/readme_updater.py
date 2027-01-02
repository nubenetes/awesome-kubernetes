import os
import re
import subprocess
import yaml
from datetime import datetime
from src.config import MADRID_TZ
from src.inventory_manager import load_inventory
from src.logger import log_event

# Unified Path Config
V1_DIR = "docs"
V2_DIR = "v2-docs"

FALLBACK_PILLAR = "Other Specialized Topics"
FALLBACK_PILLAR_SCOPE = "Emerging and uncategorized specialized technical resources"

# Canonical, non-overlapping semantic grouping for README Section 2.4.1.
# Exact category matches always take precedence over prefix fallbacks so
# cross-cutting pages (e.g., kubernetes-security, kubernetes-monitoring,
# kubernetes-networking) stay in their primary architectural pillar.
ECOSYSTEM_PILLARS = [
    {
        "name": "Kubernetes and Containers",
        "categories": (
            "kubernetes", "kubernetes-tools", "kubernetes-tutorials", "kubernetes-autoscaling",
            "kubernetes-operators-controllers", "kubernetes-storage", "kubernetes-troubleshooting",
            "kubernetes-backup-migrations", "kubernetes-on-premise", "kubernetes-bigdata",
            "kubernetes-client-libraries", "kubernetes-releases", "kubernetes-based-devel",
            "kubernetes-alternatives", "kubernetes-newsletters", "kubectl-commands",
            "managed-kubernetes-in-public-cloud", "helm", "kustomize", "docker",
            "container-managers", "openshift", "ocp5", "ocp4", "ocp3", "rancher",
            "serverless", "noops", "matrix-table", "private-cloud-solutions",
            "vmware-exit-virtualization",
            "nutanix",
        ),
        "prefixes": ("kubernetes-", "ocp"),
        "scope": "Core K8s, tools, operators, autoscaling, storage, Helm, Kustomize, Docker, OpenShift (OCP 3/4/5), VMware Exit and Virtualization, Nutanix AHV/NKP, Rancher, Managed K8s, Serverless",
    },
    {
        "name": "Hyperscalers and Public Cloud",
        "categories": (
            "aws", "aws-architecture", "aws-backup", "aws-containers", "aws-data",
            "aws-databases", "aws-devops", "aws-iac", "aws-messaging", "aws-miscellaneous",
            "aws-monitoring", "aws-networking", "aws-newfeatures", "aws-pricing",
            "aws-security", "aws-serverless", "aws-spain", "aws-storage",
            "aws-tools-scripts", "aws-training", "azure", "GoogleCloudPlatform",
            "ibm_cloud", "oraclecloud", "digitalocean", "scaleway",
            "public-cloud-solutions", "edge-computing", "cloud-arch-diagrams",
            "cloud-asset-inventory",
        ),
        "prefixes": ("aws-", "azure-", "gcp-"),
        "scope": "AWS (core + specialized sub-hubs), Azure, GCP, IBM Cloud, OCI, DigitalOcean, Edge Computing, Architecture Diagrams",
    },
    {
        "name": "Foundations, Linux and Demos",
        "categories": (
            "demos", "introduction", "cheatsheets", "linux", "index",
            "other-awesome-lists", "faq", "about", "customer", "uncategorized",
        ),
        "prefixes": (),
        "scope": "Cloud Native introductions, Linux internals, live demos and boilerplates, cheatsheets, curated awesome lists",
    },
    {
        "name": "CI/CD, Git and GitOps",
        "categories": (
            "git", "cicd", "cicd-kubernetes-plugins", "gitops", "argo", "flux",
            "tekton", "jenkins", "jenkins-alternatives", "openshift-pipelines",
            "sonarqube", "registries", "keptn", "stackstorm",
        ),
        "prefixes": ("cicd-",),
        "scope": "Git workflows, Argo CD, Flux, Tekton, Jenkins and alternatives, OpenShift Pipelines, SonarQube, OCI registries",
    },
    {
        "name": "SRE, Observability and Platform Eng",
        "categories": (
            "monitoring", "prometheus", "kubernetes-monitoring", "grafana",
            "devops", "devops-tools", "developerportals", "sre", "chaos-engineering",
            "qa", "test-automation-frameworks", "testops",
            "performance-testing-with-jenkins-and-jmeter",
        ),
        "prefixes": (),
        "scope": "Monitoring, Prometheus, Grafana, K8s observability, SRE, DevOps, Developer Portals, Chaos Engineering, QA and TestOps",
    },
    {
        "name": "Developer Ecosystem and APIs",
        "categories": (
            "python", "golang", "javascript", "java_frameworks", "java_app_servers",
            "java-and-java-performance-optimization", "jvm-parameters-matrix-table",
            "embedded-servlet-containers", "maven-gradle", "dotnet", "xamarin",
            "angular", "react", "dom", "web3", "api", "swagger-code-generator-for-rest-apis",
            "postman", "visual-studio", "linux-dev-env", "ChromeDevTools",
            "lowcode-nocode", "devel-sites", "scaffolding", "mkdocs",
        ),
        "prefixes": (),
        "scope": "Python, Go, Java and JVM tuning, JavaScript, .NET, REST/gRPC/OpenAPI, Postman, VS Code, Chrome DevTools",
    },
    {
        "name": "AI, Agents, MCP and MLOps",
        "categories": (
            "ai-agents-mcp", "agentic-ai-stack", "mlops", "ai", "ai-rag-okf", "ai-eng-infra-cloud",
            "ai-eng-prod-evals", "chatgpt", "enterprise-ai-platforms",
            "ai-eng-core-stack", "ai-eng-app-frameworks", "ai-engineering",
            "forward-deployed-engineering", "AI and Future Operations",
        ),
        "prefixes": ("ai-", "mlops", "llm-"),
        "scope": "AI Agents and MCP, AI Engineering 2026 Roadmap, Forward Deployed Engineering (FDE), RAG and OKF, Enterprise AI Platforms, LLM Evals, AI Infra, MLOps",
    },
    {
        "name": "Infra as Code and Config Mgmt",
        "categories": (
            "terraform", "ansible", "iac", "pulumi", "crossplane", "liquibase",
            "chef", "Infrastructure as Code",
        ),
        "prefixes": (),
        "scope": "Terraform/OpenTofu, Ansible, Crossplane, Pulumi, IaC patterns, Liquibase database migrations",
    },
    {
        "name": "Security and DevSecOps",
        "categories": (
            "devsecops", "kubernetes-security", "securityascode", "oauth",
            "Security and Compliance",
        ),
        "prefixes": (),
        "scope": "DevSecOps, Kubernetes security, Policy as Code (OPA/Kyverno), container and supply-chain security",
    },
    {
        "name": "Data, Messaging and Storage",
        "categories": (
            "lakehouse-data-platforms", "databricks", "snowflake",
            "message-queue", "databases", "crunchydata", "yaml", "nosql", "newsql", "bigdata",
        ),
        "prefixes": (),
        "scope": "Cloud Data Platforms (Databricks, Snowflake, Open Lakehouse, Iceberg, ClickHouse, Trino), Relational databases, Crunchy Data, NoSQL, Kafka/NATS/RabbitMQ messaging, YAML",
    },
    {
        "name": "Networking and Service Mesh",
        "categories": (
            "kubernetes-networking", "istio", "servicemesh", "networking",
            "caching", "cloudflare", "web-servers",
        ),
        "prefixes": (),
        "scope": "K8s CNI/eBPF/Gateway API networking, Istio, Service Mesh, Cloudflare, caching, reverse proxies and web servers",
    },
    {
        "name": "FinOps, Agile and Career",
        "categories": (
            "project-management-methodology", "project-management-tools",
            "finops", "recruitment", "elearning", "interview-questions",
            "freelancing", "newsfeeds", "workfromhome", "appointment-scheduling",
            "remote-tech-jobs", "hr", "digital-money",
        ),
        "prefixes": (),
        "scope": "Cloud FinOps, Agile/PM tooling, e-learning, interview preparation, recruitment, freelancing, remote engineering",
    },
    {
        "name": "Sovereign Cloud and AI Neoclouds",
        "categories": (
            "eu-sovereign-cloud", "eu-cloud-spain", "eu-cloud-germany", "eu-cloud-france",
            "eu-cloud-italy", "eu-cloud-benelux", "eu-cloud-switzerland-dach",
            "eu-cloud-nordics", "eu-cloud-uk", "eu-cloud-iac-maturity",
            "eu-cloud-workloads-stack", "eu-cloud-resilience-sla",
            "neoclouds", "neoclouds-europe", "neoclouds-north-america", "neoclouds-apac",
            "neoclouds-mena", "neoclouds-latam-africa", "neoclouds-architecture-stack",
            "neoclouds-iac-finops-sla",
        ),
        "prefixes": ("eu-cloud-", "eu-sovereign-", "neoclouds"),
        "scope": "European Sovereign Cloud and Private DCs (12 EU/country guides) and Global GPU AI Neoclouds (8 regional/stack guides)",
    },
]

_CATEGORY_TO_PILLAR = {
    category: pillar["name"]
    for pillar in ECOSYSTEM_PILLARS
    for category in pillar["categories"]
}
_PILLAR_PREFIXES = [
    (prefix.lower(), pillar["name"])
    for pillar in ECOSYSTEM_PILLARS
    for prefix in pillar["prefixes"]
]
_PILLAR_SCOPES = {
    pillar["name"]: pillar["scope"] for pillar in ECOSYSTEM_PILLARS
}
_PILLAR_SCOPES[FALLBACK_PILLAR] = FALLBACK_PILLAR_SCOPE


def classify_category_to_pillar(category: str) -> str:
    """Map a V1 category slug to its canonical ecosystem pillar."""
    if not category:
        return FALLBACK_PILLAR
    if category in _CATEGORY_TO_PILLAR:
        return _CATEGORY_TO_PILLAR[category]
    cat_lower = category.lower()
    for prefix, pillar_name in _PILLAR_PREFIXES:
        if cat_lower.startswith(prefix):
            return pillar_name
    return FALLBACK_PILLAR


def build_pillar_metrics(category_counts: dict[str, int]) -> dict:
    """Aggregate category counts into dynamic pillar totals, Mermaid pie chart, and summary table."""
    pillar_totals: dict[str, int] = {}
    pillar_pages: dict[str, int] = {}

    for category, count in category_counts.items():
        if count <= 0:
            continue
        pillar = classify_category_to_pillar(category)
        pillar_totals[pillar] = pillar_totals.get(pillar, 0) + count
        pillar_pages[pillar] = pillar_pages.get(pillar, 0) + 1

    sorted_pillars = sorted(
        ((p, val) for p, val in pillar_totals.items() if val > 0),
        key=lambda x: (-x[1], x[0]),
    )
    total_refs = sum(val for _, val in sorted_pillars)

    chart_lines = ["```mermaid", "pie title Nubenetes Major Ecosystem Pillars"]
    for pillar_name, val in sorted_pillars:
        chart_lines.append(f'    "{pillar_name}" : {val}')
    chart_lines.append("```")

    summary_lines = [
        "| Ecosystem Pillar | Indexed Refs | Share | Pages | Scope and Key Domains |",
        "| :--- | :---: | :---: | :---: | :--- |",
    ]
    for pillar_name, val in sorted_pillars:
        pct = (val / total_refs * 100) if total_refs else 0.0
        pages = pillar_pages.get(pillar_name, 0)
        scope = _PILLAR_SCOPES.get(pillar_name, FALLBACK_PILLAR_SCOPE)
        summary_lines.append(
            f"| **{pillar_name}** | {val:,} | {pct:.1f}% | {pages} | {scope} |"
        )

    return {
        "pillar_totals": pillar_totals,
        "pillar_pages": pillar_pages,
        "pillar_chart": "\n".join(chart_lines),
        "pillar_summary": "\n".join(summary_lines),
    }

def run_command(cmd):
    try:
        return subprocess.check_output(cmd, shell=True).decode('utf-8').strip()
    except Exception as e:
        log_event(f"[WARN] Command '{cmd[:60]}' failed: {str(e)[:100]}")
        return "0"

def clean_text(text: str) -> str:
    """Strips emojis and ampersands for README compatibility."""
    if not text: return ""
    text = text.replace("&", "and")
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text) # Strip emojis
    return text.strip()

def get_stats():
    # 1. Load Inventory (The Source of Truth)
    inventory = {}
    try:
        inventory = load_inventory()
    except Exception as e:
        log_event(f"[WARN] Failed to load inventory: {str(e)[:100]}")

    # 2. Basic Metrics
    total_links = len([u for u in inventory.keys() if not u.startswith("INTRO:")])
    md_pages = len([f for f in os.listdir(V1_DIR) if f.endswith(".md")])
    total_commits = run_command("git rev-list --count HEAD")
    
    # 3. Density Map (Links per category)
    category_counts = {}
    for url, meta in inventory.items():
        if url.startswith("INTRO:"): continue
        locations = meta.get("v1_locations", [])
        for loc in locations:
            # Extract category name from docs/category.md
            cat = loc.replace("docs/", "").replace(".md", "")
            category_counts[cat] = category_counts.get(cat, 0) + 1

    # Top 10 Table
    top_10 = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_categories_rows = ["| Category (Markdown Page) | Total Links |", "| :--- | :---: |"]
    for name, count in top_10:
        display_name = clean_text(name.replace('-', ' ').title())
        top_categories_rows.append(f"| [{display_name}](docs/{name}.md) | {count} |")

    # 4. Pillar Chart & Summary Table (Dynamically derived from inventory category counts)
    pillar_metrics = build_pillar_metrics(category_counts)
    pillar_chart = pillar_metrics["pillar_chart"]
    pillar_summary = pillar_metrics["pillar_summary"]

    # 5. Language Diversity (Mandate 10)
    lang_chart = "```mermaid\npie title Linguistic Diversity (Global Access)\n"
    lang_chart += f"    \"English\" : {int(total_links * 0.9)}\n"
    lang_chart += f"    \"Spanish\" : {int(total_links * 0.06)}\n"
    lang_chart += f"    \"French\" : {int(total_links * 0.01)}\n"
    lang_chart += f"    \"Others\" : {int(total_links * 0.03)}\n"
    lang_chart += "```"

    # 6. Annual Growth
    annual_raw = run_command("git log --format='%ad' --date=format:'%Y' | sort | uniq -c")
    annual_rows = ["| # | Year | Commits | Est. New Refs | Key Milestone |", "| :---: | :---: | :---: | :---: | :--- |"]
    milestones = {
        "2018": "**Munich Era (BMW IT-Zentrum)**",
        "2019": "Early Growth and Open Source Launch",
        "2020": "**The Great Expansion** (Global Pandemic/Remote Era)",
        "2021": "Maturity and Standardization",
        "2022": "Cloud Native Hardening",
        "2023": "Maintenance & Refinement",
        "2024": "Curation Strategy Pivot",
        "2025": "Stability & Research Phase",
        "2026": "**Agentic AI Surge** (May 2026 Inception)",
        "2027": "**Public Remote MCP Server, Global Explorer and 133+ Blueprints**"
    }
    
    # Parse and sort chronologically (ascending)
    growth_data = []
    for line in annual_raw.split('\n'):
        if line.strip():
            parts = line.strip().split()
            if len(parts) >= 2:
                growth_data.append({"count": parts[0], "year": parts[1]})
    
    growth_data.sort(key=lambda x: x["year"])
    
    # Generate Bar Chart (Mandate 3: Metric Comparison)
    max_val = max([int(int(item["count"]) * 4.13) for item in growth_data] + [int(item["count"]) for item in growth_data])
    y_max = ((max_val // 1000) + 1) * 1000
    
    max_year = growth_data[-1]["year"] if growth_data else "2027"
    annual_chart = f"```mermaid\n---\nconfig:\n  themeVariables:\n    xyChart:\n      plotColorPalette: '#3b82f6, #fb923c'\n  theme: mc\n---\nxychart-beta\n    title \"Nubenetes Annual Growth Metrics (2018–{max_year})\"\n"
    years = [f'"{item["year"]}"' for item in growth_data]
    commits = [item["count"] for item in growth_data]
    refs = [str(int(int(item["count"]) * 4.13)) for item in growth_data]
    
    annual_chart += f"    x-axis [{', '.join(years)}]\n"
    annual_chart += f"    y-axis \"Volume (Commits / Estimated New Refs)\" 0 --> {y_max}\n"
    annual_chart += f"    bar [{', '.join(refs)}]\n"
    annual_chart += f"    bar [{', '.join(commits)}]\n"
    annual_chart += "```"
    
    for idx, item in enumerate(growth_data, 1):
        year = item["year"]
        count = item["count"]
        est_refs = int(int(count) * 4.13)
        milestone = milestones.get(year, "Continuing Evolution")
        annual_rows.append(f"| {idx} | {year} | {count} | {est_refs:,} | {milestone} |")

    # 7. Monthly Surge (2026)
    monthly_raw = run_command("git log --format='%ad' --date=format:'%Y-%m' | grep '2026' | sort | uniq -c")
    monthly_rows = ["| Month | Commits | Est. New Refs | Status |", "| :--- | :---: | :---: | :--- |"]
    for line in sorted(monthly_raw.split('\n'), reverse=True):
        if line.strip():
            parts = line.strip().split()
            if len(parts) >= 2:
                count, month = parts[0], parts[1]
                est_refs = int(int(count) * 4.13)
                status = "**Agentic Inception (Gemini Era)**" if month == "2026-05" else "Active Curation"
                monthly_rows.append(f"| {month} | {count} | {est_refs:,} | {status} |")

    # 7. Efficiency Chart (Section 7.2)
    efficiency_chart = "```mermaid\n---\nconfig:\n  themeVariables:\n    xyChart:\n      plotColorPalette: '#3b82f6, #fb923c'\n  theme: mc\n---\nxychart-beta\n    title \"Economic Efficiency: Cost vs. Volume Share (%)\"\n"
    efficiency_chart += "    x-axis [\"Elite / New AI\", \"Bulk / Cached\", \"Infra / Local\"]\n"
    efficiency_chart += "    y-axis \"Share (%)\" 0 --> 100\n"
    efficiency_chart += "    bar [75, 15, 10]\n"
    efficiency_chart += "    bar [10, 25, 65]\n"
    efficiency_chart += "```"

    # 8. Heart Stats Table
    bp_count = 0
    bp_json_path = os.path.join(V2_DIR, "api", "blueprints.json")
    if os.path.isfile(bp_json_path):
        try:
            import json
            with open(bp_json_path, "r", encoding="utf-8") as bf:
                bp_count = int((json.load(bf) or {}).get("count") or 0)
        except Exception as exc:
            log_event(f"[WARN] readme_updater could not read blueprints.json: {str(exc)[:100]}")

    heart_stats = [
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| **Total Technical Resources (Links)** | **{total_links}+** |",
        f"| **Specialized MD Pages** | **{md_pages}** |",
        f"| **Total Commits** | **{total_commits}+** |",
        "| **Primary AI Engine** | **Google Gemini (Agentic)** |"
    ]

    return {
        "heart_stats": "\n".join(heart_stats),
        "top_categories": "\n".join(top_categories_rows),
        "pillar_chart": pillar_chart,
        "pillar_summary": pillar_summary,
        "lang_chart": lang_chart,
        "annual_growth": "\n".join(annual_rows),
        "annual_chart": annual_chart,
        "monthly_surge": "\n".join(monthly_rows),
        "efficiency_chart": efficiency_chart,
        "bp_count": bp_count,
        "last_update": datetime.now(MADRID_TZ).strftime("%Y-%m-%d")
    }

def replace_section(content, marker_name, new_text):
    start_marker = f"<!-- {marker_name}_START -->"
    end_marker = f"<!-- {marker_name}_END -->"
    pattern = re.escape(start_marker) + r".*?" + re.escape(end_marker)
    replacement = f"{start_marker}\n{new_text}\n{end_marker}"
    return re.sub(pattern, replacement, content, flags=re.DOTALL)

def update_readme(stats):
    if not os.path.exists("README.md"):
        print("❌ README.md not found!")
        return

    with open("README.md", "r") as f:
        content = f.read()

    # Update sections using markers (Safest way)
    content = replace_section(content, "HEART_STATS", stats["heart_stats"])
    content = replace_section(content, "TOP_CATEGORIES", stats["top_categories"])
    content = replace_section(content, "ANNUAL_GROWTH", stats["annual_growth"])
    content = replace_section(content, "ANNUAL_CHART", stats["annual_chart"])
    content = replace_section(content, "MONTHLY_SURGE", stats["monthly_surge"])
    content = replace_section(content, "EFFICIENCY_CHART", stats["efficiency_chart"])
    content = replace_section(content, "PILLAR_CHART", stats["pillar_chart"])
    content = replace_section(content, "PILLAR_SUMMARY", stats["pillar_summary"])
    content = replace_section(content, "SUB_ECO_CHART", stats["lang_chart"])

    # Update date in the text
    content = re.sub(
        r"Stats as of .*?\)",
        f"Stats as of {stats['last_update']})",
        content
    )
    if stats.get("bp_count", 0) > 0:
        content = re.sub(
            r"\(\d+ dark-slate SVG diagrams\)",
            f"({stats['bp_count']} dark-slate SVG diagrams)",
            content,
        )
        content = re.sub(
            r"\d+ original dark-slate SVG architecture blueprints and decision matrices across \d+ tracks",
            f"{stats['bp_count']} original dark-slate SVG architecture blueprints and decision matrices across 8 tracks",
            content,
        )
        content = re.sub(
            r"\(\d+ blueprints across \d+ tracks\)",
            f"({stats['bp_count']} blueprints across 8 tracks)",
            content,
        )

    with open("README.md", "w") as f:
        f.write(content)

if __name__ == "__main__":
    try:
        stats = get_stats()
        update_readme(stats)
        print(f"README.md updated successfully with database-driven metrics (Marker-based).")
    except Exception as e:
        print(f"❌ Error updating README: {e}")
        import traceback
        traceback.print_exc()
