---
type: curation-hub
okf_version: "0.3"
name: "Databricks and Lakehouse Platform: Unity Catalog, IaC, Kubernetes and Mosaic AI"
dimension: "Data & Advanced Analytics"
resource_count: 15
fresh_2025_2026_count: 15
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/databricks.md"
description: "Top Databricks & Lakehouse Platform resources for 2027, AI-ranked: Databricks CLI Repository, Databricks Python SDK and more — curated Cloud Native tools, guides."
search:
  boost: 2
---
# Databricks and Lakehouse Platform: Unity Catalog, IaC, Kubernetes and Mosaic AI

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Data%20%26%20Advanced%20Analytics" title="Explore all Data &amp; Advanced Analytics categories">Data &amp; Advanced Analytics</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>15</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>15</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-databricks-enterprise-reference-architecture-control-vs-compute-planes-unity-catalog-terraform-dabs-and-mosaic-ai">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 15 Links ↓</a><a class="v2-intel-v1" href="/v1/databricks/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [Cloud Data Platforms & Open Lakehouse](lakehouse-data-platforms.md) · [Snowflake AI Data Cloud](snowflake.md) · [Open-Source Agentic AI Stack](agentic-ai-stack.md) · [Microsoft Azure](azure.md) · [AWS](aws.md) · [Terraform / OpenTofu](terraform.md) · [MLOps & MLflow](mlops.md) · [AI Agents & MCP](ai-agents-mcp.md) · [Cloud FinOps](finops.md)

## Architectural Blueprint: Databricks Enterprise Reference Architecture — Control vs. Compute Planes, Unity Catalog, Terraform, DABs and Mosaic AI

!!! info "Split-Plane Security Model: Your Data Never Leaves Your Cloud Storage Account"
    Unlike pure black-box SaaS warehouses, **[Databricks](https://docs.databricks.com/aws/en/)** separates its managed **Control Plane** (UI, REST APIs, Unity Catalog metadata, Job scheduler, AI Gateway) from your data and optional **Classic Compute Plane** inside your own AWS VPC, Azure VNet, or GCP VPC. On Azure, **[Azure Databricks](https://learn.microsoft.com/en-us/azure/databricks/introduction/)** deploys as a native first-party Azure service (`Microsoft.Databricks/workspaces`) wired seamlessly into Microsoft Entra ID, ADLS Gen2, Private Link, and Power BI / Fabric.

### 1. Compute Engine and Plane Comparison Matrix

| Databricks Plane / Compute | Where It Runs | Cold Start | Relative DBU Cost | Ideal Production Workload |
| :--- | :--- | :---: | :---: | :--- |
| **Jobs Compute *(Classic)*** | Customer VPC/VNet private subnets (`NPIP`) | `2–4 min` | **Lowest** (`1.0×` baseline, Spot/Graviton) | Scheduled batch ETL, ML training, heavy Spark jobs |
| **All-Purpose Compute *(Interactive)*** | Customer VPC/VNet private subnets | `2–4 min` | **Highest (`~2–3×` Jobs)** | Interactive notebooks, debugging, ad-hoc exploration (never scheduled prod jobs!) |
| **Serverless SQL Warehouse** | Databricks-managed isolated pool | **`&lt; 10 sec`** | Medium-High *(pay-per-second)* | Power BI / Tableau dashboards, ad-hoc SQL, **MCP query tools** |
| **Serverless Jobs / Lakeflow (DLT)** | Databricks-managed isolated pool | **`&lt; 15 sec`** | Low-Medium *(zero idle VMs)* | Bursting pipelines without VPC subnet IP exhaustion |
| **Mosaic AI Serving &amp; Vector Search** | Managed GPU/CPU serverless endpoints | Scale-to-zero / warm | Token or GPU-hr | Governed LLM endpoints, RAG indexes inheriting **Unity Catalog ACLs** |

### 2. Multi-IaC (2-Stage Terraform/OpenTofu, Azure Bicep, Pulumi) and Multi-CI/CD Pipelines (GitHub Actions, Azure DevOps, GitLab CI, Jenkins)

Always split Databricks IaC into **Stage 1** (`VPC/VNet`, `CMK`, `PrivateLink`, `Workspace` via **Terraform/OpenTofu**, **Azure Bicep/AVM**, **AWS CDK**, or **Pulumi**) and **Stage 2** (`Unity Catalog`, `Grants`, `SQL Warehouses`, `Cluster Policies` via **`databricks/databricks`** TF/OpenTofu or **`pulumi/databricks`**) to avoid chicken-and-egg provider authentication failures:

```hcl
# Stage 2: Workspace & Unity Catalog governance via databricks/databricks (placeholders only)
resource "databricks_catalog" "analytics" {
  name    = "prod_analytics"
  comment = "Governed Gold/Silver lakehouse catalog managed via Terraform"
  owner   = "platform-data-admins"
}

resource "databricks_grants" "analytics_readers" {
  catalog = databricks_catalog.analytics.name
  grant {
    principal  = "bi-analysts-group"
    privileges = ["USE_CATALOG"]
  }
}

resource "databricks_sql_endpoint" "bi_serverless" {
  name                      = "prod-bi-serverless"
  cluster_size              = "Small"
  enable_serverless_compute = true
  auto_stop_mins            = 10
  spot_instance_policy      = "COST_OPTIMIZED"
}
```

```yaml
# databricks.yml — Databricks Asset Bundle (DABs) for dev/prod GitOps promotion
bundle:
  name: orders_lakehouse_etl

targets:
  dev:
    mode: development
    default: true
    workspace:
      host: "https://adb-0000000000000000.0.azuredatabricks.net"
  prod:
    mode: production
    workspace:
      host: "https://adb-1111111111111111.1.azuredatabricks.net"
      root_path: "/Shared/.bundle/${bundle.name}/${bundle.target}"

resources:
  jobs:
    daily_silver_gold:
      name: "daily-silver-gold-${bundle.target}"
      job_clusters:
        - job_cluster_key: "etl_ephemeral"
          new_cluster:
            spark_version: "16.4.x-scala2.12"
            node_type_id: "Standard_D4ds_v5"
            autoscale: { min_workers: 1, max_workers: 4 }
```

```yaml
# .github/workflows/databricks-cicd.yml — Keyless OIDC GitHub Actions (placeholders only)
permissions:
  id-token: write
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: prod
    steps:
      - uses: actions/checkout@v4
      - uses: azure/login@v2  # Replace with aws-actions/configure-aws-credentials or google-github-actions/auth
        with:
          client-id: "00000000-0000-0000-0000-000000000000"
          tenant-id: "00000000-0000-0000-0000-000000000000"
          subscription-id: "00000000-0000-0000-0000-000000000000"
      - run: |
          tofu -chdir=infra/stage2 init && tofu -chdir=infra/stage2 plan -out=tfplan
          databricks bundle validate -t prod
          databricks bundle deploy -t prod
```

```yaml
# azure-pipelines.yml — Azure DevOps Pipelines w/ Entra Workload Identity Federation (placeholders only)
trigger: [main]
stages:
  - stage: DeployProd
    jobs:
      - job: BundleAndIaC
        pool: { vmImage: ubuntu-latest }
        steps:
          - task: AzureCLI@2
            inputs:
              azureSubscription: 'sc-databricks-prod-wif'
              scriptType: bash
              scriptLocation: inlineScript
              inlineScript: |
                databricks bundle validate -t prod
                databricks bundle deploy -t prod
```

- **GitLab CI (`id_tokens` OIDC JWT)**: Issue a short-lived JWT (`aud: https://example.com`) exchanged for cloud/Databricks OAuth M2M tokens inside protected `prod` environments — zero PATs stored in CI/CD variables.
- **Jenkins on Kubernetes (`kubernetes` Plugin)**: Run ephemeral agent pods containing pinned `tofu`, `databricks` Go CLI, and `pytest`, authenticating via Workload Identity / OAuth M2M credentials with an explicit `input` promotion gate before `bundle deploy -t prod`.

### 3. Production Pitfalls, Kubernetes Tie-In and DBU FinOps

1. **All-Purpose Jobs Penalty (`2–3×` DBUs):** Never schedule recurring production ETL onto shared interactive clusters — enforce ephemeral **Jobs Compute** or **Serverless Jobs** via DABs and cap interactive auto-termination at `<= 30 min` using **Cluster Policies**.
2. **Legacy `hive_metastore` Sprawl:** Bypassing **[Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)** traps tables inside a single workspace, breaks automated column lineage, and blocks end-user RBAC passthrough for external **MCP AI agents** (Unity Ontology + Metric Views).
3. **Mixing Account &amp; Workspace Terraform State:** Separate Stage 1 cloud infra from Stage 2 Unity Catalog resources using short-lived OIDC service principals (`ARM_USE_OIDC` / AWS IAM Role).
4. **Small-File Compaction &amp; Legacy Z-ORDER:** Replace rigid manual partitioning with **Liquid Clustering** + Predictive Optimization (`OPTIMIZE`/`VACUUM`) and enable **UniForm** so Snowflake, Trino, and DuckDB read a single Parquet copy zero-copy.
5. **Kubernetes &amp; AI Convergence:** AKS/EKS/GKE microservices invoke Databricks SQL Statements, Vector Search, or Mosaic AI Serving using **OIDC Workload Identity** — zero static PAT tokens stored in Kubernetes `Secret`s — while **[MLflow 3](https://github.com/mlflow/mlflow)** provides vendor-neutral tracing across both Databricks and self-hosted K8s (`vLLM`/`KServe`).

<center markdown="1">

[![Databricks Enterprise Reference Architecture — Control vs Compute Planes, Unity Catalog, Terraform DABs and Mosaic AI by Nubenetes](/images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg){: width="1600" height="1120" }](/images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg)

</center>

<center markdown="1">

[![Databricks Enterprise: Unity Catalog, Terraform, DABs & Mosaic AI — NotebookLM Deep Dive Podcast (EN) by Nubenetes](/images/nubenetes_databricks_podcast_cover.webp)](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA)

*🎙️ Click the cover to play the [Deep Dive Podcast (EN)](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA) · 📺 Or watch the full [18-Part Databricks Playlist (`PLSiV_fcUcoHc`)](https://www.youtube.com/playlist?list=PLSiV_fcUcoHc).*

</center>

<center markdown="1">

[![Arquitectura Empresarial de Databricks, Unity Catalog y Mosaic AI (ES) — Podcast NotebookLM por Nubenetes](/images/nubenetes_databricks_podcast_cover_es.webp)](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU)

*🎙️ Haz clic en la portada para escuchar el [Podcast en Español](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU) dentro de [Cloud Native Podcasts (Español)](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU).*

</center>

**Companion Video Masterclass &amp; Audio Debate (`@nubenetes`)**: [⭐ **18-Part Databricks Playlist (6 Deep Dives + 2 Podcasts EN/ES + 10 Shorts)**](https://www.youtube.com/playlist?list=PLSiV_fcUcoHc) · [🎙️ **Podcast (EN)**](https://www.youtube.com/watch?v=7FbsjfilPmg&list=PLBMAtCXWYfZA) · [🎙️ **Podcast (ES)**](https://www.youtube.com/watch?v=ZeWbAaVnEUo&list=PLB-3xSV3dAoU) · [🎥 **Cloud Data Video Tracks**](/videos/#cloud-data-platforms-open-lakehouse-analytics)

*Official References (HTTP-200 Verified):* **[Databricks Documentation](https://docs.databricks.com/aws/en/)** · **[Azure Databricks Intro](https://learn.microsoft.com/en-us/azure/databricks/introduction/)** · **[Unity Catalog Docs](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)** · **[Unity Catalog OSS](https://github.com/unitycatalog/unitycatalog)** · **[Delta Lake &amp; UniForm](https://docs.delta.io/index.html)** · **[Terraform Provider Docs](https://registry.terraform.io/providers/databricks/databricks/latest/docs)** · **[Asset Bundles (DABs)](https://docs.databricks.com/aws/en/dev-tools/bundles/)** · **[Databricks CI/CD Guide](https://docs.databricks.com/aws/en/dev-tools/ci-cd/)** · **[Databricks GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)** · **[Azure Databricks Azure DevOps CI/CD](https://learn.microsoft.com/en-us/azure/databricks/dev-tools/ci-cd/azure-devops)** · **[Azure Databricks Bicep Reference](https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces)** · **[Pulumi Databricks](https://www.pulumi.com/registry/packages/databricks/)** · **[Databricks CLI](https://github.com/databricks/cli)** · **[Mosaic AI &amp; ML](https://docs.databricks.com/aws/en/machine-learning)** · **[MLflow 3](https://github.com/mlflow/mlflow)**.

*Cross-Linked Hubs:* [Cloud Data Platforms and Open Lakehouse](lakehouse-data-platforms.md) · [Snowflake AI Data Cloud](snowflake.md) · [Azure Storage &amp; ADLS Gen2](azure.md#architectural-blueprint-microsoft-azure-storage-architecture-access-tiers-redundancy-and-zero-trust-data-protection) · [Terraform / OpenTofu](terraform.md) · [Pulumi](pulumi.md) · [CI/CD Pipelines](cicd.md) · [Jenkins](jenkins.md) · [MLOps Platform Architecture](mlops.md) · [AI Agents and MCP](ai-agents-mcp.md).

### Quick-Comparison Matrix and Automated Living Index

!!! tip "Bounded-Slot Multi-Source Living Index (Monthly Automated Refresh)"
    Every repository and official documentation reference below was live-verified on **2026-12-27** and is refreshed monthly by `01.4.lakehouse_stack_sync.yml` (up to `10` active slots per pillar, max `2` net additions per month across **GitHub Search**, **Hacker News**, **Official MCP Registry**, **vendor Labs repos**, and **engineering RSS**). Superseded or archived entries move automatically to the folded **Alumni** drawer rather than vanishing.

=== "1. Platform & Delta (3)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Azure Databricks First-Party Architecture**](https://learn.microsoft.com/en-us/azure/databricks/introduction/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | First-party Azure service with Entra ID SSO/SCIM & VNet injection |
    | [**delta-io/delta**](https://github.com/delta-io/delta) | `9.1k` | Scala | `Apache-2.0` | Active (`2026-12`) | Open ACID storage with deletion vectors & Liquid Clustering |
    | [**Delta Lake UniForm Documentation**](https://docs.delta.io/index.html) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Delta Lake transaction log, Liquid Clustering & UniForm Iceberg interop |

=== "2. Unity Catalog (2)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Databricks Unity Catalog Documentation**](https://docs.databricks.com/aws/en/data-governance/unity-catalog/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | 3-level namespace, ABAC, lineage, Federation & Metric Views |
    | [**unitycatalog/unitycatalog**](https://github.com/unitycatalog/unitycatalog) | `4.5k` | Java | `Apache-2.0` | Active (`2026-12`) | Vendor-neutral multimodal catalog for tables, volumes, ML & AI tools |

=== "3. IaC, DABs & CI/CD (8)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Databricks Terraform Provider Documentation**](https://registry.terraform.io/providers/databricks/databricks/latest/docs) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Official TF/OpenTofu docs for workspaces, UC & SQL Warehouses |
    | [**databricks/terraform-provider-databricks**](https://github.com/databricks/terraform-provider-databricks) | `626` | Go | `Databricks` | Active (`2026-12`) | Source & 2-stage Landing Zone auth patterns for Databricks TF |
    | [**Databricks Asset Bundles (DABs) Documentation**](https://docs.databricks.com/aws/en/dev-tools/bundles/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | GitOps databricks.yml packaging for Jobs, DLT & Model Serving |
    | [**databricks/cli**](https://github.com/databricks/cli) | `444` | Go | `Databricks` | Active (`2026-12`) | Unified Go CLI (bundle validate/deploy/run) & OAuth M2M CI/CD |
    | [**databricks/databricks-sdk-py**](https://github.com/databricks/databricks-sdk-py) | `581` | Python | `Apache-2.0` | Active (`2026-12`) | Typed Python SDK for platform & workspace automation |
    | [**Databricks Official CI/CD Pipelines Guide**](https://docs.databricks.com/aws/en/dev-tools/ci-cd/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | End-to-end DABs & IaC CI/CD across GitHub Actions, ADO, GitLab & Jenkins |
    | [**Azure Databricks Bicep and ARM Template Reference**](https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Stage-1 Azure Landing Zone Bicep/AVM workspace & VNet injection |
    | [**Pulumi Databricks Provider (Python, TypeScript, Go and .NET)**](https://www.pulumi.com/registry/packages/databricks/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Code-first Python/TS IaC for data & platform teams automating Databricks |

=== "4. Mosaic AI & MLflow (2)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Databricks Machine Learning and Mosaic AI Docs**](https://docs.databricks.com/aws/en/machine-learning) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Mosaic AI Model Serving, Vector Search, AI Gateway & MCP |
    | [**mlflow/mlflow**](https://github.com/mlflow/mlflow) | `31k` | Python | `Apache-2.0` | Active (`2026-12`) | MLflow 3 GenAI tracing, prompt registry, evals & model serving |

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces" target="_blank" rel="noopener noreferrer">Azure Databricks Bicep and ARM Template Reference</a></div>
  <p class="v2-pick-card__desc">Official Microsoft Learn schema reference for Microsoft.Databricks/workspaces powering Stage-1 Azure Landing Zone provisioning in Bicep, Azure...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://learn.microsoft.com/en-us/azure/databricks/introduction" target="_blank" rel="noopener noreferrer">Azure Databricks First-Party Architecture</a></div>
  <p class="v2-pick-card__desc">Official Microsoft Learn guide to Azure Databricks, deployed as a native first-party Azure Resource Manager service...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://docs.databricks.com/aws/en/dev-tools/bundles" target="_blank" rel="noopener noreferrer">Databricks Asset Bundles (DABs) Documentation</a></div>
  <p class="v2-pick-card__desc">Official GitOps packaging standard (databricks.yml) for defining, validating, and deploying Lakeflow/Jobs pipelines, DLT workflows, SQL...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://docs.databricks.com/aws/en/machine-learning" target="_blank" rel="noopener noreferrer">Databricks Machine Learning and Mosaic AI Docs</a></div>
  <p class="v2-pick-card__desc">Official guide to Mosaic AI covering governed Model Serving, Vector Search (auto-synced to Delta tables inheriting Unity Catalog ACLs), AI Gateway...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://registry.terraform.io/providers/databricks/databricks/latest/docs" target="_blank" rel="noopener noreferrer">Databricks Terraform Provider Documentation</a></div>
  <p class="v2-pick-card__desc">Official Terraform and OpenTofu provider registry docs for automating workspaces, Unity Catalog metastores/catalogs/grants, cluster policies,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 626 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/databricks/terraform-provider-databricks" target="_blank" rel="noopener noreferrer">Databricks Terraform Provider GitHub</a></div>
  <p class="v2-pick-card__desc">Source repository (Apache-2.0/official) for the Databricks Terraform provider featuring account-level vs. workspace-level authentication patterns,...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [MLflow 3 Open-Source AI and LLM Platform](https://github.com/mlflow/mlflow) | De Facto Standard | 31k | 2026-12 | Apache-2.0 | Leading open-source ML and GenAI lifecycle platform (`Apache-2.0`) created at Databricks... |
    | [Delta Lake GitHub Repository](https://github.com/delta-io/delta) | De Facto Standard | 9.1k | 2026-12 | Apache-2.0 | Open-source ACID storage layer (`Apache-2.0`) powering Databricks Bronze/Silver/Gold... |
    | [Unity Catalog Open Source](https://github.com/unitycatalog/unitycatalog) | De Facto Standard | 4.5k | 2026-12 | Apache-2.0 | Open-source multimodal catalog (`Apache-2.0`) unifying governance, fine-grained access... |
    | [Databricks Terraform Provider GitHub](https://github.com/databricks/terraform-provider-databricks) | De Facto Standard | 626 | 2026-12 | Databricks | Source repository (`Apache-2.0`/official) for the Databricks Terraform provider featuring... |
    | [Databricks Python SDK](https://github.com/databricks/databricks-sdk-py) | Enterprise-Stable | 581 | 2026-12 | Apache-2.0 | Official strongly typed Python SDK (`Apache-2.0`) for automating workspace administration,... |
    | [Databricks CLI Repository](https://github.com/databricks/cli) | Legacy | 444 | 2026-12 | Databricks | Unified Go-based CLI (`databricks bundle validate/deploy/run`) replacing legacy Python... |

<div id="curated-resources" class="v2-resources-start"></div>

## CICD

  - **(2026)** [==Azure Databricks Bicep and ARM Template Reference==](https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official Microsoft Learn schema reference for `Microsoft.Databricks/workspaces` powering Stage-1 Azure Landing Zone provisioning in Bicep, Azure Verified Modules (AVM), and ARM—configuring VNet injection, No Public IPs, Private Link, CMK encryption, and Entra ID RBAC ahead of Stage-2 Unity Catalog automation.
  - **(2026)** [==Databricks Asset Bundles (DABs) Documentation==](https://docs.databricks.com/aws/en/dev-tools/bundles) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official GitOps packaging standard (`databricks.yml`) for defining, validating, and deploying Lakeflow/Jobs pipelines, DLT workflows, SQL dashboards, Model Serving endpoints, and permissions across `dev`/`staging`/`prod` via GitHub Actions or Azure DevOps.
  - **(2026)** [==Databricks Official CI/CD Pipelines Guide==](https://docs.databricks.com/aws/en/dev-tools/ci-cd) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official Databricks CI/CD documentation covering GitOps promotion of notebooks, DLT/Lakeflow pipelines, Jobs, SQL assets, and Mosaic AI models across `dev`/`staging`/`prod` using Databricks Asset Bundles (`DABs`), OAuth M2M/OIDC service principals, GitHub Actions, Azure DevOps Pipelines, GitLab CI, and Jenkins.
  - **(2026)** [==Databricks Terraform Provider Documentation==](https://registry.terraform.io/providers/databricks/databricks/latest/docs) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official Terraform and OpenTofu provider registry docs for automating workspaces, Unity Catalog metastores/catalogs/grants, cluster policies, Serverless SQL Warehouses, secret scopes, SCIM groups, and Budget Policies with zero Click-Ops.
  - **(2026)** [==Databricks Terraform Provider GitHub==](https://github.com/databricks/terraform-provider-databricks) <span class='md-tag md-tag--info'>⭐ 626</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Databricks</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='626' data-impact='5' data-lic='Databricks' data-lic-kind='other' data-cncf='' data-archived='0' data-level='intermediate' data-type='repository'></span> — Source repository (`Apache-2.0`/official) for the Databricks Terraform provider featuring account-level vs. workspace-level authentication patterns, OIDC service principals, and upgrade guides for 2-stage Landing Zone deployments.
  - **(2026)** [**Pulumi Databricks Provider (Python, TypeScript, Go and .NET)**](https://www.pulumi.com/registry/packages/databricks) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official Pulumi registry documentation enabling platform and data engineering teams to define Databricks workspaces, Unity Catalog grants, clusters, SQL warehouses, and Asset Bundles directly in strongly typed Python, TypeScript, Go, or .NET with unit tests and CI/CD state locking.
  - **(2026)** [**Databricks Python SDK**](https://github.com/databricks/databricks-sdk-py) <span class='md-tag md-tag--info'>⭐ 581</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-23'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='581' data-impact='4' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='repository'></span> — Official strongly typed Python SDK (`Apache-2.0`) for automating workspace administration, job orchestration, cluster lifecycle, and custom platform engineering tooling with unified cloud authentication across AWS, Azure, and GCP.
  - **(2026)** [**Databricks CLI Repository**](https://github.com/databricks/cli) <span class='md-tag md-tag--info'>⭐ 444</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Databricks</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='444' data-impact='4' data-lic='Databricks' data-lic-kind='other' data-cncf='' data-archived='0' data-level='intermediate' data-type='repository'></span> — Unified Go-based CLI (`databricks bundle validate/deploy/run`) replacing legacy Python CLIs, built for CI/CD runners, OAuth M2M authentication, and interactive SRE diagnostics against workspaces and Unity Catalog.
## 1. Platform Architecture Azure First-party Integration And Delta Engine

  - **(2026)** [==Azure Databricks First-Party Architecture==](https://learn.microsoft.com/en-us/azure/databricks/introduction) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official Microsoft Learn guide to Azure Databricks, deployed as a native first-party Azure Resource Manager service (`Microsoft.Databricks/workspaces`) with Microsoft Entra ID SSO/SCIM, VNet injection, Private Link, Unity Catalog over ADLS Gen2, and direct Power BI / Fabric interoperability.
  - **(2026)** [==Delta Lake GitHub Repository==](https://github.com/delta-io/delta) <span class='md-tag md-tag--info'>⭐ 9.1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='9117' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='repository'></span> — Open-source ACID storage layer (`Apache-2.0`) powering Databricks Bronze/Silver/Gold Medallion tables with optimistic concurrency, deletion vectors, **Liquid Clustering** (replacing brittle manual partitioning and Z-ORDER), and Change Data Feed for incremental downstream processing.
  - **(2026)** [Delta Lake and UniForm Documentation](https://docs.delta.io/index.html) 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[DATABRICKS]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official docs for Delta Lake, featuring transaction logs, Liquid Clustering, deletion vectors, and Universal Format (UniForm) for zero-copy Iceberg metadata projection from a single set of Parquet files. Core storage layer behind Databricks Lakehouse and Microsoft Fabric OneLake.
## 2. Unity Catalog Governance Lineage And Lakehouse Federation

  - **(2026)** [==Databricks Unity Catalog Documentation==](https://docs.databricks.com/aws/en/data-governance/unity-catalog) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Canonical guide to Databricks' three-level namespace (`catalog.schema.table`), centralized RBAC/ABAC, row/column masking, automated column-level lineage, audit logs, External Locations, Lakehouse Federation (querying Snowflake, PostgreSQL, BigQuery, SQL Server in place), and governed Unity Ontology / Metric Views for MCP AI agents.
  - **(2026)** [Unity Catalog Open Source](https://github.com/unitycatalog/unitycatalog) <span class='md-tag md-tag--info'>⭐ 4.5k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-24'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[DATABRICKS]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='4462' data-impact='1' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open-source multimodal catalog (`Apache-2.0`) unifying governance, fine-grained access control, and discovery across relational tables (Delta, Iceberg), unstructured volumes, ML models, and AI tools/functions. Lets platform teams standardize open metadata governance across Databricks, Spark, Trino, and DuckDB.
## 4. Mosaic AI Mlflow And Agentic MCP Integration

  - **(2026)** [==Databricks Machine Learning and Mosaic AI Docs==](https://docs.databricks.com/aws/en/machine-learning) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[DOCUMENTATION]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official guide to Mosaic AI covering governed Model Serving, Vector Search (auto-synced to Delta tables inheriting Unity Catalog ACLs), AI Gateway rate limiting/guardrails, Agent Framework evaluations, and Managed MCP Server endpoints for enterprise AI agents.
  - **(2026)** [MLflow 3 Open-Source AI and LLM Platform](https://github.com/mlflow/mlflow) <span class='md-tag md-tag--info'>⭐ 31k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[DATA-PLATFORM]</span> <span class='md-tag v2-tag-hidden' hidden>[DATABRICKS]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-27' data-stars='30576' data-impact='1' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Leading open-source ML and GenAI lifecycle platform (`Apache-2.0`) created at Databricks and deeply integrated with Unity Catalog, providing experiment tracking, OpenTelemetry-compatible GenAI tracing, prompt registries, LLM evaluation harnesses, and container-ready model packaging for Kubernetes/AKS/EKS.

---
💡 **Explore Related:** [Cloud Data Platforms & Open Lakehouse](./lakehouse-data-platforms.md) | [Snowflake AI Data Cloud](./snowflake.md) | [Databases](./databases.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [AI](./ai.md)

