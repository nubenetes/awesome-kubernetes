---
type: curation-hub
okf_version: "0.3"
name: "Cloud Data Platforms and Open Lakehouse: Architecture, Engines and IaC"
dimension: "Data & Advanced Analytics"
resource_count: 26
fresh_2025_2026_count: 26
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/lakehouse-data-platforms.md"
description: "Top Cloud Data Platforms & Open Lakehouse resources for 2026, AI-ranked: Apache Iceberg GitHub, ClickHouse Real-Time OLAP and more — curated Cloud Native tools."
search:
  boost: 2
---
# Cloud Data Platforms and Open Lakehouse: Architecture, Engines and IaC

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Data%20%26%20Advanced%20Analytics" title="Explore all Data &amp; Advanced Analytics categories">Data &amp; Advanced Analytics</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>26</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>26</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-cloud-data-platforms-and-open-lakehouse-for-devops-sre-kubernetes-and-ai-architects">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 26 Links ↓</a><a class="v2-intel-v1" href="/v1/lakehouse-data-platforms/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [Databricks & Lakehouse Platform](databricks.md) · [Snowflake AI Data Cloud](snowflake.md) · [Open-Source Agentic AI Stack](agentic-ai-stack.md) · [Kubernetes Big Data](kubernetes-bigdata.md) · [Databases & CDC](databases.md) · [Message Queue & Kafka](message-queue.md) · [AI Agents & MCP](ai-agents-mcp.md) · [AI RAG & OKF](ai-rag-okf.md) · [MLOps & MLflow](mlops.md) · [Terraform / OpenTofu](terraform.md) · [Cloud FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md)

## Architectural Blueprint: Cloud Data Platforms and Open Lakehouse — For DevOps, SRE, Kubernetes and AI Architects

!!! info "Why Cloud Data Platforms (Databricks, Snowflake, Iceberg, ClickHouse, Trino) Belong Inside Nubenetes"
    For years, data warehouses lived in a silo separate from Kubernetes and Platform Engineering. In 2026–2027, that boundary is gone: **modern Cloud Data Platforms are frequently the #1 or #2 cloud invoice** alongside compute and GPUs, rely on the exact same **Terraform/OpenTofu Landing Zones, PrivateLink/VPC networking, Customer-Managed Keys (CMK), and Entra/Okta SCIM/OIDC** that Platform teams operate, and expose the **governed semantic KPIs and MCP servers** that stop enterprise AI agents from hallucinating conflicting numbers.

### 1. Beginner Bridge: Translating Lakehouse Concepts for DevOps and SRE Engineers

If you already understand Docker, Kubernetes, and PostgreSQL, you already understand 80% of modern data architecture — only the vocabulary differs:

| DevOps / Cloud Native Concept | Modern Data &amp; Lakehouse Equivalent | Plain-English Explanation |
| :--- | :--- | :--- |
| **Live API State (`PostgreSQL` row-store)** | **OLTP Database** | Optimized for millions of tiny reads/writes per second (`INSERT`/`UPDATE` one customer order). Slow for scanning 10 billion rows. |
| **Immutable `OCI Image` in Registry** | **Open Table Format (`Apache Iceberg`, `Delta Lake`)** | Stores compressed columnar **Parquet** files + JSON/metadata snapshots in cheap object storage (`S3`/`ADLS`/`GCS`/`MinIO`) with ACID transactions and Time Travel. |
| **Stateless `Deployment` / `Pod`** | **Virtual Warehouse / Spark Executors** | Ephemeral compute nodes that spin up in seconds, scan columnar files, and auto-suspend to `€0.00` when idle. Compute never "owns" the data. |
| **`etcd` / Service Registry** | **Open Catalog (`Unity Catalog`, `Apache Polaris`, `Horizon`)** | Central control plane tracking which Parquet files form each table, who has `SELECT`/column-masking RBAC, and full lineage. |
| **`Ingress` / `Envoy` Gateway** | **Federated SQL (`Trino`) &amp; Managed `MCP` Server** | Single query/tool entrypoint letting BI tools, microservices, and AI agents query multiple engines without duplicating raw data. |

### 2. Evolution: Data Warehouse vs. Data Lake vs. Open Lakehouse

1. **Classic Data Warehouse *(Tightly Coupled)***: Fast structured SQL, great for Finance BI, weak for unstructured PDFs/logs/ML, high storage/compute lock-in.
2. **Classic Data Lake *(Cheap S3/ADLS Files Only)***: Great for raw data and Spark ML, weak ACID guarantees, "data swamp" reliability issues, poor BI concurrency.
3. **Modern Open Lakehouse *(2026–2027 Standard)***: Combines **Data Lake economics** (object storage + Parquet) with **Data Warehouse reliability &amp; governance** (ACID, Time Travel, RBAC, fast SQL) using open formats (**[Apache Iceberg](https://iceberg.apache.org/docs/latest/)**, **[Delta Lake + UniForm](https://docs.delta.io/index.html)**) so multiple engines read **one copy of the data**.

### 3. Eight-Platform Side-by-Side Comparison Matrix

| Platform / Engine | Core Sweet Spot | Cloud vs. On-Prem / K8s | Native Open Format | Kubernetes Tie-In | IaC &amp; GitOps Stack | Agentic AI &amp; MCP |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **[Databricks](databricks.md)** | Spark ETL, ML/LLMOps, streaming, Azure-first lakehouse | Public Cloud SaaS (AWS, Azure 1st-party, GCP); data in your VPC | Delta Lake + Liquid Clustering + **UniForm (Iceberg)** | AKS/EKS OIDC Workload ID; Spark-on-K8s parity | `databricks/databricks` TF + **DABs** | Mosaic AI, Vector Search, Unity Ontology &amp; **Managed MCP** |
| **[Snowflake](snowflake.md)** | SQL-first BI, SaaS simplicity, data sharing, cross-cloud DR | Pure Public Cloud SaaS (AWS, Azure, GCP) | Native Micro-Partitions + **Apache Iceberg** | **SPCS** runs Docker/GPU apps on managed K8s inside Snowflake | `snowflakedb/snowflake` TF + `snow` CLI + `dbt` | Cortex AISQL, Search, Analyst &amp; **Managed MCP Server** |
| **[Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview)** | M365/Power BI-centric unified SaaS analytics | Azure SaaS (`OneLake` shortcuts) | Delta Parquet + Iceberg interoperability | Minimal; connects to AKS apps via REST/OneLake | Fabric REST API, Git integration, Terraform | **Fabric IQ** semantic ontology + Copilot |
| **[Google BigQuery](https://docs.cloud.google.com/bigquery/docs/introduction)** | Serverless zero-ops SQL, GCP/Vertex AI workloads | GCP SaaS (+ BigLake multi-cloud) | Capacitor + **BigLake Iceberg** | GKE Workload Identity &amp; Spark serverless | `hashicorp/google` TF + `dbt` | BigQuery ML + Vertex AI grounding |
| **[AWS Redshift &amp; S3 Tables](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html)** | AWS-native IAM/VPC warehouses + managed Iceberg buckets | AWS SaaS / Serverless | **S3 Tables (Managed Iceberg)** | EKS Pod Identity + EMR on EKS | `hashicorp/aws` TF + CDK + `dbt` | Bedrock integration + Zero-ETL |
| **[ClickHouse](https://github.com/ClickHouse/ClickHouse)** | Sub-second OLAP, logs, metrics, OTel &amp; real-time BI | Managed Cloud **AND** On-Prem / K8s | MergeTree + Iceberg/Parquet reads | **[Altinity Operator](https://github.com/ClickHouse/clickhouse-operator)** (Helm/Argo CD) | Terraform + Helm + Kubernetes CRDs | Fast RAG/telemetry backend + MCP connectors |
| **[Trino](https://github.com/trinodb/trino)** | Zero-copy federated ANSI SQL across Iceberg, PG &amp; S3 | **100% On-Prem / Sovereign K8s** or Cloud | Iceberg, Delta, Hudi, Hive | Native Helm charts + HPA/KEDA | Helm + Argo CD + Terraform | Read-only SQL MCP layer over sovereign data |
| **[DuckDB](https://github.com/duckdb/duckdb)** | Embedded zero-ops SQL (`&lt; 500 GB`), CI tests, local dev | Laptop, CI runner, Pod sidecar, Lambda | Parquet, Iceberg, Delta, CSV | Lightweight sidecar / batch Job | Python/CLI inside CI/CD | Fast local eval &amp; agent sandbox analytics |

### 4. Public Cloud SaaS vs. On-Premises and EU Sovereign Reality

- **Databricks and Snowflake control planes are 100% public-cloud SaaS** (`AWS`, `Azure`, `GCP`) — you **cannot** install the proprietary Databricks or Snowflake control plane inside an air-gapped on-premises VMware/OpenShift rack.
- **Hybrid Pattern (Most Enterprises)**: Keep transactional OLTP databases (`PostgreSQL`, `Oracle`, `SQL Server`) on-premises or in private VPCs, replicate incrementally via **log-based CDC** (**[Debezium](https://debezium.io/documentation/reference/stable/architecture.html)** + **Apache Kafka**), traverse **Direct Connect / ExpressRoute + PrivateLink**, and land into cloud Bronze/Silver/Gold lakehouse tables.
- **100% On-Premises, Air-Gapped or EU Sovereign Kubernetes Pattern**: Deploy **MinIO / Ceph RGW (S3-compatible)** → **Apache Iceberg** → **[Apache Polaris](https://github.com/apache/polaris)** (or open-source **[Unity Catalog](https://github.com/unitycatalog/unitycatalog)**) → **[Trino](https://github.com/trinodb/trino)** / **[ClickHouse Operator](https://github.com/ClickHouse/clickhouse-operator)** / **[StarRocks](https://github.com/StarRocks/starrocks)** / **[Kubeflow Spark Operator](https://github.com/kubeflow/spark-operator)** → **[dbt](https://github.com/dbt-labs/dbt)** or **[SQLMesh](https://github.com/SQLMesh/sqlmesh)** + **[Apache Airflow 3](https://airflow.apache.org/docs/helm-chart/stable/index.html)** or **[Dagster](https://github.com/dagster-io/dagster)** managed entirely via Helm and Argo CD on Kubernetes or **[Red Hat OpenShift 5](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)**.

### 5. Data Orchestration Decision Matrix: Apache Airflow 3 vs. Dagster vs. Native Lakehouse Schedulers on Cloud, Kubernetes and OpenShift

| Orchestrator | Sweet Spot &amp; Core Architecture | Hyperscaler Managed vs. K8s / OpenShift 5 | When to Choose It |
| :--- | :--- | :--- | :--- |
| **[Apache Airflow 3.x](https://github.com/apache/airflow)** | Heterogeneous cross-system DAGs &amp; event-driven `@asset` schedules; **1,500+ providers**; **Task Execution API** isolates workers from direct Metadata DB access | Managed: **[AWS MWAA](https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html)**, **[GCP Cloud Composer](https://cloud.google.com/composer/docs/concepts/overview)**, **[Microsoft Fabric Airflow Jobs](https://learn.microsoft.com/en-us/fabric/data-factory/apache-airflow-jobs-concepts)**, Astronomer · Self-Hosted: **[Official Helm Chart](https://airflow.apache.org/docs/helm-chart/stable/index.html)** + `KubernetesExecutor` / `KEDA` + OpenShift 5 `restricted-v2` SCC + keyless OIDC | Multi-system enterprise pipelines spanning CDC → object storage → Databricks → dbt → Snowflake → AI/MCP refreshes |
| **[Dagster](https://github.com/dagster-io/dagster)** | Typed software-defined data assets, built-in column lineage, freshness SLAs, and declarative local-to-prod testing | Managed Dagster+ or self-hosted Kubernetes / OpenShift 5 Helm launchers | Asset-centric data engineering teams prioritizing dbt/Spark/Iceberg lineage and strict Python type contracts |
| **[Databricks Lakeflow / Workflows](https://docs.databricks.com/aws/en/dev-tools/bundles/)** | Managed zero-infra orchestration packaged as GitOps **DABs (`databricks.yml`)** inside the control plane | Serverless or Classic VPC/VNet Jobs inside AWS, Azure, and GCP Databricks | `90%+` intra-Databricks Spark/DLT/SQL/Mosaic AI pipelines (`€0.00` external scheduler floor) |
| **[Snowflake Dynamic Tables &amp; Tasks](https://docs.snowflake.com/en/user-guide/intro-key-concepts)** | Declarative lag-based incremental SQL pipelines and serverless scheduled Tasks directly inside Snowflake | Pure SaaS across AWS, Azure, and GCP (`€0.00` external orchestrator) | Intra-Snowflake SQL transformations without cross-platform SaaS or Kubernetes dependencies |
| **Argo Workflows** | Kubernetes-native CRD container DAGs with zero SaaS warehouse provider coupling | Native on AKS, EKS, GKE, and **[Red Hat OpenShift 5](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)** via Helm / Argo CD | Pure container, CI, ML training, or sovereign air-gapped batch DAGs |

> **FinOps Rule (`€`):** Avoid paying `~€250–€600+/mo` in fixed always-on control-plane fees for managed `MWAA` / `Cloud Composer` environments when your pipeline stays inside a single lakehouse (`DABs` or Snowflake Dynamic Tables cost `€0.00` extra); invest in **Apache Airflow 3** or **Dagster** once orchestration spans multiple clouds, warehouses, CDC streams, and Kubernetes/OpenShift workloads.

### 6. Multi-IaC Tooling and Multi-CI/CD Pipeline Matrix (GitHub Actions, Azure DevOps, GitLab CI, Jenkins, Argo CD and Flux)

#### Multi-IaC Comparison Across Cloud Data Platforms

| IaC Tool | Best-Fit Lakehouse Layer | Keyless Auth &amp; State Strategy | Enterprise Sweet Spot |
| :--- | :--- | :--- | :--- |
| **[Terraform](terraform.md) &amp; [OpenTofu](https://opentofu.org/docs/intro/)** | Stage-1 Cloud VPC/Storage/Workspaces + Stage-2 Unity Catalog / Snowflake RBAC / Warehouses | Remote encrypted state (`OpenTofu` native state/plan encryption) + short-lived **OIDC** | Universal multi-cloud standard (`databricks/databricks`, `snowflakedb/snowflake`, AWS/Azure/GCP) |
| **Azure Bicep &amp; AVM** | Stage-1 Azure Landing Zone (`Microsoft.Databricks/workspaces`, Private Link, ADLS Gen2, Fabric) | Zero state file (ARM resource graph) + Entra **Workload Identity Federation** | Azure-native teams pairing Bicep Stage-1 with Terraform/DABs Stage-2 |
| **[AWS CDK &amp; CloudFormation](aws-iac.md)** | AWS S3 Tables, Glue, Redshift Serverless, PrivateLink, IAM &amp; KMS | CloudFormation stacks + IAM OIDC roles | AWS-first platform engineering shops using TypeScript/Python CDK |
| **[Pulumi](pulumi.md)** | Databricks, Snowflake &amp; cloud resources in Python, TypeScript, Go, or .NET | Encrypted state backend + OIDC + native unit tests | Data/ML teams preferring full programming languages over HCL |
| **[Crossplane](crossplane.md) + GitOps** | Kubernetes-native CRDs reconciling cloud buckets, IAM, and DBs continuously | Cluster identity (Pod/Workload Identity) reconciled via Argo CD / Flux CD | Platform teams offering self-service Kubernetes `Claim` catalogs |
| **Helm + Operator CRDs** | ClickHouse Operator, Trino, StarRocks, Spark Operator, Airflow 3 on K8s / OpenShift 5 | Git-versioned `values.yaml` + sealed/external secrets | On-premises, air-gapped, and EU sovereign Kubernetes lakehouses |

*IaC PR Runners &amp; Policy Gates:* Pair Terraform/OpenTofu with **[Atlantis](https://www.runatlantis.io/docs/)** (self-hosted PR `plan`/`apply`), `HCP Terraform`, `Spacelift`, or `env0` for locked concurrent state, OPA/Rego policy checks, and drift detection.

> **IaC Anti-Patterns to Discard (2026–2027):** Avoid **imperative PowerShell (`Az.Databricks`) or Bash REST scripts** (no declarative state, drift detection, or safe `plan`/`what-if` preview — effectively *"scripted Click-Ops"*) and avoid **procedural Ansible playbooks** for managing SaaS data warehouses/catalogs (`Databricks`, `Snowflake`) or Kubernetes engines (use Terraform/OpenTofu/Pulumi + `DABs`/`dbt`/`Schemachange` for SaaS, and pull-based **Helm + Operators + Argo CD/Flux** on Kubernetes/OpenShift 5; reserve Ansible strictly for Day-0 bare-metal Linux OS/NVMe host preparation when not running Kubernetes).

#### Five-Platform CI/CD Pipeline Comparison

| CI/CD Platform | Keyless OIDC / Identity Mechanism | PR Preview &amp; Data Diff Gate | Production Approval &amp; Rollback | Primary Enterprise Fit |
| :--- | :--- | :--- | :--- | :--- |
| **[GitHub Actions](cicd.md)** | `permissions: id-token: write` → AWS/Azure/GCP/Databricks/Snowflake OIDC | `tofu/terraform plan` + **[dbt Slim CI](https://docs.getdbt.com/docs/deploy/continuous-integration)** (`state:modified+ --defer`) / `SQLMesh` virtual PR / Zero-Copy Clone | GitHub Environments required reviewers + immutable release tags | Cloud-native &amp; OSS repos; fastest ecosystem for Databricks/Snowflake/dbt actions |
| **Azure DevOps Pipelines** | `AzureCLI@2` w/ **Entra Workload Identity Federation** service connection | Multi-stage YAML PR build validating Bicep/TF + `databricks bundle validate` + `dbt` Slim CI | Environment Approval gates + Branch Policies | Microsoft/Entra enterprises running Azure Databricks, Fabric &amp; AKS |
| **GitLab CI/CD** | `id_tokens:` OIDC JWT federation (zero static cloud keys) | Review Apps / ephemeral PR clone schemas + built-in Terraform state &amp; SAST scanning | Protected Environments + manual/timed promotion jobs | Regulated EU banks &amp; self-hosted/air-gapped GitLab installations |
| **[Jenkins](jenkins.md) on K8s** | Ephemeral pod agents (`kubernetes` plugin) + OAuth M2M / Workload Identity | Declarative `Jenkinsfile` running containerized `tofu`, `databricks` CLI, `snow` CLI &amp; `dbt` | `input` approval stage + artifact pinning in Harbor/Artifactory | Enterprises modernizing existing Jenkins estates onto Kubernetes / OpenShift 5 |
| **[Argo CD](argo.md) &amp; [Flux CD](flux.md)** | Cluster-scoped OIDC / Workload Identity (zero push credentials!) | Automated drift detection + PR preview appsets (`ApplicationSet` / `Kustomization`) | Declarative Git revert rollback for Helm/Operators/Crossplane/Spark CRDs | Continuous pull-based GitOps for K8s/OpenShift OLAP, Airflow 3 &amp; sovereign stacks |

<center markdown="1">

[![Cloud Data Platforms and Open Lakehouse Ecosystem Architecture by Nubenetes](/images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg){: width="1600" height="1120" }](/images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg)

</center>

<center markdown="1">

[![Cloud Data Platforms, Open Lakehouse & Apache Airflow 3 (2026-2027) — NotebookLM Deep Dive Podcast (EN) by Nubenetes](/images/nubenetes_lakehouse_ecosystem_podcast_cover.webp)](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA)

*🎙️ Click the cover to play the [Deep Dive Podcast (EN)](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA) · 📺 Or watch the full [21-Part Open Lakehouse Playlist (`PLDUUxWPCUnQs`)](https://www.youtube.com/playlist?list=PLDUUxWPCUnQs).*

</center>

<center markdown="1">

[![Plataformas de Datos Cloud, Open Lakehouse y Apache Airflow 3 (ES) — Podcast NotebookLM por Nubenetes](/images/nubenetes_lakehouse_ecosystem_podcast_cover_es.webp)](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU)

*🎙️ Haz clic en la portada para escuchar el [Podcast en Español](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU) dentro de [Cloud Native Podcasts (Español)](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU).*

</center>

**Companion Video Masterclass &amp; Audio Debate (`@nubenetes`)**: [⭐ **21-Part Open Lakehouse Playlist (7 Deep Dives + 2 Podcasts EN/ES + 12 Shorts)**](https://www.youtube.com/playlist?list=PLDUUxWPCUnQs) · [🎙️ **Podcast (EN)**](https://www.youtube.com/watch?v=Y91GdY-Zpfo&list=PLBMAtCXWYfZA) · [🎙️ **Podcast (ES)**](https://www.youtube.com/watch?v=7RjNxZyYCis&list=PLB-3xSV3dAoU) · [🎥 **Cloud Data Video Tracks**](/videos/#cloud-data-platforms-open-lakehouse-analytics)

*Official References (HTTP-200 Verified):* **[Apache Iceberg](https://iceberg.apache.org/docs/latest/)** · **[Delta Lake &amp; UniForm](https://docs.delta.io/index.html)** · **[Apache Hudi](https://hudi.apache.org/docs/overview/)** · **[Unity Catalog OSS](https://github.com/unitycatalog/unitycatalog)** · **[Apache Polaris](https://polaris.apache.org/)** · **[Databricks Docs](https://docs.databricks.com/aws/en/)** · **[Snowflake Docs](https://docs.snowflake.com/en/user-guide/intro-key-concepts)** · **[Microsoft Fabric](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview)** · **[Google BigQuery](https://docs.cloud.google.com/bigquery/docs/introduction)** · **[AWS Redshift](https://docs.aws.amazon.com/redshift/latest/mgmt/welcome.html)** · **[Amazon S3 Tables](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html)** · **[ClickHouse](https://clickhouse.com/docs)** · **[Trino](https://trino.io/docs/current/)** · **[DuckDB](https://duckdb.org/docs/)** · **[dbt](https://docs.getdbt.com/)** · **[dbt Continuous Integration](https://docs.getdbt.com/docs/deploy/continuous-integration)** · **[Apache Airflow 3 Docs](https://airflow.apache.org/docs/apache-airflow/stable/index.html)** · **[Airflow Helm Chart](https://airflow.apache.org/docs/helm-chart/stable/index.html)** · **[AWS MWAA](https://docs.aws.amazon.com/mwaa/latest/userguide/what-is-mwaa.html)** · **[GCP Cloud Composer](https://cloud.google.com/composer/docs/concepts/overview)** · **[Microsoft Fabric Airflow Jobs](https://learn.microsoft.com/en-us/fabric/data-factory/apache-airflow-jobs-concepts)** · **[OpenTofu](https://opentofu.org/docs/intro/)** · **[Crossplane](https://docs.crossplane.io/latest/)** · **[Atlantis](https://www.runatlantis.io/docs/)** · **[GitHub Actions OIDC](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)** · **[Azure DevOps Workload Identity](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure)** · **[GitLab OIDC](https://docs.gitlab.com/ci/cloud_services/)** · **[Jenkins Kubernetes Plugin](https://plugins.jenkins.io/kubernetes/)** · **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** · **[Flux CD](https://fluxcd.io/flux/)** · **[Red Hat OpenShift 5](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)**.

*Cross-Linked Hubs:* [Databricks and Lakehouse Platform](databricks.md) · [Snowflake AI Data Cloud](snowflake.md) · [Kubernetes Big Data](kubernetes-bigdata.md) · [Databases and CDC](databases.md) · [Message Queue and Kafka](message-queue.md) · [AI Agents and MCP](ai-agents-mcp.md) · [AI RAG and OKF](ai-rag-okf.md) · [Infrastructure as Code](iac.md) · [Terraform / OpenTofu](terraform.md) · [Pulumi](pulumi.md) · [Crossplane](crossplane.md) · [AWS IaC](aws-iac.md) · [CI/CD Pipelines](cicd.md) · [Git &amp; PR Governance](git.md) · [GitOps](gitops.md) · [Argo CD](argo.md) · [Flux CD](flux.md) · [Jenkins](jenkins.md) · [Cloud FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md).

### Quick-Comparison Matrix and Automated Living Index

!!! tip "Bounded-Slot Multi-Source Living Index (Monthly Automated Refresh)"
    Every repository and official documentation reference below was live-verified on **2026-12-27** and is refreshed monthly by `01.4.lakehouse_stack_sync.yml` (up to `10` active slots per pillar, max `2` net additions per month across **GitHub Search**, **Hacker News**, **Official MCP Registry**, **vendor Labs repos**, and **engineering RSS**). Superseded or archived entries move automatically to the folded **Alumni** drawer rather than vanishing.

=== "1. Formats & Catalogs (6)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Apache Iceberg Documentation**](https://iceberg.apache.org/docs/latest/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | ACID open table format spec & engine docs for multi-engine portability |
    | [**apache/iceberg**](https://github.com/apache/iceberg) | `9.5k` | Java | `Apache-2.0` | Active (`2026-12`) | Open Iceberg Java/Python libs, REST catalog clients & v3 row lineage |
    | [**Delta Lake and UniForm Documentation**](https://docs.delta.io/index.html) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Delta Lake transaction log, Liquid Clustering & UniForm Iceberg interop |
    | [**apache/hudi**](https://github.com/apache/hudi) | `6.4k` | Java | `Apache-2.0` | Active (`2026-12`) | High-frequency CDC streaming upserts & record-level lakehouse indexing |
    | [**unitycatalog/unitycatalog**](https://github.com/unitycatalog/unitycatalog) | `4.5k` | Java | `Apache-2.0` | Active (`2026-12`) | Vendor-neutral multimodal catalog for tables, volumes, ML & AI tools |
    | [**apache/polaris**](https://github.com/apache/polaris) | `2.2k` | Java | `Apache-2.0` | Active (`2026-12`) | Open-source Iceberg REST Catalog with centralized RBAC & cred vending |

=== "2. Cloud Platforms (6)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**Databricks Documentation**](https://docs.databricks.com/aws/en/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Databricks Data Intelligence Platform docs (AWS, Azure, GCP) |
    | [**Snowflake Key Concepts and Architecture**](https://docs.snowflake.com/en/user-guide/intro-key-concepts) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | 3-layer decoupled storage, Virtual Warehouses & Time Travel docs |
    | [**Microsoft Fabric and OneLake Overview**](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | SaaS OneLake shortcuts, Spark, Warehouse, Power BI & Fabric IQ |
    | [**Google BigQuery and BigLake Documentation**](https://docs.cloud.google.com/bigquery/docs/introduction) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Serverless warehouse, BigLake Iceberg & Vertex AI ML integration |
    | [**Amazon Redshift Serverless Documentation**](https://docs.aws.amazon.com/redshift/latest/mgmt/welcome.html) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | AWS SQL analytics, Spectrum over S3 & Aurora/DynamoDB zero-ETL |
    | [**Amazon S3 Tables (Managed Iceberg)**](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Managed S3 Iceberg buckets with auto-compaction & snapshot lifecycle |

=== "3. K8s & On-Prem OLAP (6)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**ClickHouse/ClickHouse**](https://github.com/ClickHouse/ClickHouse) | `52k` | C++ | `Apache-2.0` | Active (`2026-12`) | Sub-second columnar OLAP for BI, logs, metrics & OTel traces |
    | [**ClickHouse/clickhouse-operator**](https://github.com/ClickHouse/clickhouse-operator) | `334` | Go | `Apache-2.0` | Active (`2026-12`) | Altinity K8s Operator for sharded ClickHouse + Keeper lifecycle |
    | [**trinodb/trino**](https://github.com/trinodb/trino) | `14k` | Java | `Apache-2.0` | Active (`2026-12`) | Federated ANSI SQL over Iceberg/Delta/MinIO for sovereign K8s |
    | [**StarRocks/starrocks**](https://github.com/StarRocks/starrocks) | `12k` | Java | `Apache-2.0` | Active (`2026-12`) | Vectorized MPP engine for real-time upserts & customer dashboards |
    | [**apache/doris**](https://github.com/apache/doris) | `16k` | Java | `Apache-2.0` | Active (`2026-12`) | MPP real-time warehouse with inverted indexes & K8s Operator |
    | [**kubeflow/spark-operator**](https://github.com/kubeflow/spark-operator) | `3.2k` | Python | `Apache-2.0` | Active (`2026-12`) | Declarative SparkApplication CRDs & GitOps Spark on Kubernetes |

=== "4. DuckDB, dbt & Ops (8)"

    | Resource / Repository | Stars / Type | Stack | License | Status | Best-Fit DevOps / SRE / AI Role |
    | :--- | ---: | :--- | :--- | :--- | :--- |
    | [**duckdb/duckdb**](https://github.com/duckdb/duckdb) | `44k` | C++ | `MIT` | Active (`2026-12`) | Zero-dependency in-process OLAP for CI, sidecars & <500 GB data |
    | [**dbt-labs/dbt**](https://github.com/dbt-labs/dbt) | `14k` | Rust | `Apache-2.0` | Active (`2026-12`) | Modular SQL transformations, data tests & CI/CD across warehouses |
    | [**SQLMesh/sqlmesh**](https://github.com/SQLMesh/sqlmesh) | `3.4k` | Python | `Apache-2.0` | Active (`2026-12`) | Column-level lineage, incremental plans & zero-copy PR previews |
    | [**dagster-io/dagster**](https://github.com/dagster-io/dagster) | `17k` | Python | `Apache-2.0` | Active (`2026-12`) | Asset-centric Python orchestrator with K8s launchers & SLAs |
    | [**apache/airflow**](https://github.com/apache/airflow) | `48k` | Python | `Apache-2.0` | Active (`2026-12`) | De facto DAG & event-driven asset orchestrator across K8s, OpenShift & clouds |
    | [**Apache Airflow Official Kubernetes Helm Chart and 3.x Docs**](https://airflow.apache.org/docs/helm-chart/stable/index.html) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | Production Helm deployment on AKS/EKS/GKE/OpenShift with KEDA & GitSync |
    | [**dbt Slim CI and Lakehouse PR Continuous Integration Docs**](https://docs.getdbt.com/docs/deploy/continuous-integration) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | state:modified+ --defer Slim CI & PR schema gates across CI platforms |
    | [**OpenTofu Open-Source IaC Engine and Multi-CI/CD Docs**](https://opentofu.org/docs/intro/) | `Official Docs` | Docs | `Official` | Verified (`HTTP 200`) | MPL-2.0 Terraform drop-in w/ encrypted state & OIDC CI/CD runners |

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html" target="_blank" rel="noopener noreferrer">Amazon S3 Tables (Managed Iceberg)</a></div>
  <p class="v2-pick-card__desc">AWS documentation for S3 Table Buckets providing built-in Apache Iceberg storage with automated compaction, snapshot management, unreferenced file...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 48k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/apache/airflow" target="_blank" rel="noopener noreferrer">Apache Airflow 3 Workflow and Data Orchestrator</a></div>
  <p class="v2-pick-card__desc">Industry-standard open-source workflow orchestrator (Apache-2.0) powering heterogeneous cross-system data and AI pipelines. Airflow 3.x introduces...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://airflow.apache.org/docs/helm-chart/stable/index.html" target="_blank" rel="noopener noreferrer">Apache Airflow Official Kubernetes Helm Chart and 3.x Docs</a></div>
  <p class="v2-pick-card__desc">Official production Helm chart guide for running Apache Airflow on AKS, EKS, GKE, and Red Hat OpenShift (restricted-v2 non-root SCC compatible),...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://iceberg.apache.org/docs/latest" target="_blank" rel="noopener noreferrer">Apache Iceberg Documentation</a></div>
  <p class="v2-pick-card__desc">Official specification and engine integration guide for Apache Iceberg, the de facto open table format enabling ACID transactions, hidden...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 9.5k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/apache/iceberg" target="_blank" rel="noopener noreferrer">Apache Iceberg GitHub</a></div>
  <p class="v2-pick-card__desc">Primary open-source repository (Apache-2.0) implementing the Iceberg table specification, Java/Python libraries, REST catalog client contracts,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 334 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/ClickHouse/clickhouse-operator" target="_blank" rel="noopener noreferrer">ClickHouse Operator for Kubernetes</a></div>
  <p class="v2-pick-card__desc">Production-grade Kubernetes Operator (Apache-2.0, maintained by Altinity) automating sharded/replicated ClickHouse cluster lifecycle, storage...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [ClickHouse Real-Time OLAP](https://github.com/ClickHouse/ClickHouse) | De Facto Standard | 52k | 2026-12 | Apache-2.0 | High-performance open-source columnar DBMS (`Apache-2.0`) delivering sub-second... |
    | [Apache Airflow 3 Workflow and Data Orchestrator](https://github.com/apache/airflow) | De Facto Standard | 48k | 2026-12 | Apache-2.0 | Industry-standard open-source workflow orchestrator (`Apache-2.0`) powering heterogeneous... |
    | [DuckDB In-Process Analytical SQL Engine](https://github.com/duckdb/duckdb) | De Facto Standard | 44k | 2026-12 | MIT | Fast, zero-dependency in-process OLAP SQL database (`MIT`) reading Parquet, Iceberg, Delta,... |
    | [Dagster Asset-Centric Data Orchestrator](https://github.com/dagster-io/dagster) | De Facto Standard | 17k | 2026-12 | Apache-2.0 | Declarative Python orchestrator (`Apache-2.0`) modeling pipelines as typed software-defined... |
    | [Apache Doris Real-Time Analytical DB](https://github.com/apache/doris) | De Facto Standard | 16k | 2026-12 | Apache-2.0 | Open-source MPP real-time data warehouse (`Apache-2.0`) uniting high-throughput stream... |
    | [dbt (Data Build Tool)](https://github.com/dbt-labs/dbt) | De Facto Standard | 14k | 2026-12 | Apache-2.0 | Industry-standard SQL transformation framework bringing software engineering practices—Git... |
    | [Trino Federated SQL Engine](https://github.com/trinodb/trino) | De Facto Standard | 14k | 2026-12 | Apache-2.0 | Distributed ANSI SQL query engine (`Apache-2.0`) that executes fast interactive analytics... |
    | [StarRocks MPP Lakehouse Engine](https://github.com/StarRocks/starrocks) | Enterprise-Stable | 12k | 2026-12 | Apache-2.0 | Next-generation open-source MPP analytical database (`Apache-2.0`) combining ultra-fast... |

<div id="curated-resources" class="v2-resources-start"></div>

## 4. Embedded Analytics Transformation And Data Orchestration

  - **(2026)** [==Apache Airflow 3 Workflow and Data Orchestrator==](https://github.com/apache/airflow) <span class='md-tag md-tag--info'>⭐ 48k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Industry-standard open-source workflow orchestrator (`Apache-2.0`) powering heterogeneous cross-system data and AI pipelines. Airflow 3.x introduces event-driven `@asset` scheduling, an isolated Task Execution API decoupling workers from direct Metadata DB access, `KubernetesExecutor` / `@task.kubernetes`, OpenLineage metadata emission, and 1,500+ providers spanning Databricks, Snowflake, Spark, dbt, AWS, Azure, and GCP.
  - **(2026)** [==Dagster Asset-Centric Data Orchestrator==](https://github.com/dagster-io/dagster) <span class='md-tag md-tag--info'>⭐ 17k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-23'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Declarative Python orchestrator (`Apache-2.0`) modeling pipelines as typed software-defined data assets with built-in lineage, partitions, freshness SLAs, Kubernetes run launchers, and native integrations for dbt, Databricks, Snowflake, Spark, and Iceberg.
  - **(2026)** [==dbt (Data Build Tool)==](https://github.com/dbt-labs/dbt) <span class='md-tag md-tag--info'>⭐ 14k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-24'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Industry-standard SQL transformation framework bringing software engineering practices—Git version control, modular CTEs, automated schema/data-quality tests, documentation, and CI/CD pull-request checks—to Snowflake, Databricks, BigQuery, Redshift, Fabric, Trino, and DuckDB.
  - **(2026)** [==DuckDB In-Process Analytical SQL Engine==](https://github.com/duckdb/duckdb) <span class='md-tag md-tag--info'>⭐ 44k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-24'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Fast, zero-dependency in-process OLAP SQL database (`MIT`) reading Parquet, Iceberg, Delta, CSV, and remote S3/GCS/HTTPS objects directly from laptops, CI runners, Lambda/Cloud Run functions, or sidecar containers—cutting warehouse credits dramatically for medium-scale datasets (`< 500 GB`).
  - **(2026)** [==Apache Airflow Official Kubernetes Helm Chart and 3.x Docs==](https://airflow.apache.org/docs/helm-chart/stable/index.html) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official production Helm chart guide for running Apache Airflow on AKS, EKS, GKE, and Red Hat OpenShift (`restricted-v2` non-root SCC compatible), featuring `CeleryKubernetesExecutor` with KEDA autoscaling, GitSync/OCI DAG bundles, OIDC Workload Identity, and parity with managed cloud offerings (`AWS MWAA`, `Google Cloud Composer`, and `Microsoft Fabric Apache Airflow Jobs`).
  - **(2026)** [==dbt Slim CI and Lakehouse PR Continuous Integration Docs==](https://docs.getdbt.com/docs/deploy/continuous-integration) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official dbt continuous integration guide implementing `state:modified+ --defer` Slim CI builds, ephemeral PR schemas or zero-copy clones, automated schema/data-quality tests, and production manifest comparison across GitHub Actions, Azure DevOps Pipelines, GitLab CI, and Jenkins.
  - **(2026)** [==OpenTofu Open-Source IaC Engine and Multi-CI/CD Docs==](https://opentofu.org/docs/intro) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official documentation for OpenTofu (`MPL-2.0`, Linux Foundation), the open-source drop-in alternative to Terraform offering native state and plan encryption, provider compatibility across Databricks/Snowflake/AWS/Azure/GCP, keyless OIDC execution in GitHub Actions, Azure DevOps, GitLab CI, and Jenkins, and Atlantis/Spacelift/Argo CD GitOps workflows.
  - **(2026)** [**SQLMesh Data Transformation Framework**](https://github.com/SQLMesh/sqlmesh) <span class='md-tag md-tag--info'>⭐ 3.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-21'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Modern open-source transformation engine (`Apache-2.0`) adding automatic column-level lineage, stateful incremental plans, zero-copy virtual data environments for PR previews, and transparent cost reduction compared to full table rebuilds in CI.
## 3. Kubernetes And On-premises Distributed OLAP Engines

  - **(2026)** [==ClickHouse Real-Time OLAP==](https://github.com/ClickHouse/ClickHouse) <span class='md-tag md-tag--info'>⭐ 52k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — High-performance open-source columnar DBMS (`Apache-2.0`) delivering sub-second aggregations across billions of rows for real-time BI, observability (logs, metrics, OpenTelemetry traces), and security telemetry. Runs smoothly both on managed cloud and self-hosted on Kubernetes or bare-metal Linux.
  - **(2026)** [==Trino Federated SQL Engine==](https://github.com/trinodb/trino) <span class='md-tag md-tag--info'>⭐ 14k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Distributed ANSI SQL query engine (`Apache-2.0`) that executes fast interactive analytics across Apache Iceberg, Delta Lake, PostgreSQL, Kafka, S3, and MinIO without copying data into a proprietary store. Gold-standard engine for sovereign, air-gapped, and hybrid Kubernetes lakehouses.
  - **(2026)** [==Kubeflow Spark Operator for Kubernetes==](https://github.com/kubeflow/spark-operator) <span class='md-tag md-tag--info'>⭐ 3.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span> — Declarative Kubernetes operator (`Apache-2.0`) managing Apache Spark batch and streaming workloads via `SparkApplication` CRDs with full GitOps/Argo CD compatibility, dynamic executor scaling, and multi-tenant queue support on self-managed or cloud Kubernetes clusters.
  - **(2026)** [==ClickHouse Operator for Kubernetes==](https://github.com/ClickHouse/clickhouse-operator) <span class='md-tag md-tag--info'>⭐ 334</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-24'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Production-grade Kubernetes Operator (`Apache-2.0`, maintained by Altinity) automating sharded/replicated ClickHouse cluster lifecycle, storage provisioning, rolling upgrades, Prometheus metrics, and ClickHouse Keeper coordination on AKS, EKS, GKE, OpenShift, or on-premises clusters.
  - **(2026)** [**Apache Doris Real-Time Analytical DB**](https://github.com/apache/doris) <span class='md-tag md-tag--info'>⭐ 16k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Open-source MPP real-time data warehouse (`Apache-2.0`) uniting high-throughput stream ingestion, inverted full-text indexes, and federated lakehouse querying with straightforward MySQL-protocol compatibility and official Kubernetes Operator support.
  - **(2026)** [**StarRocks MPP Lakehouse Engine**](https://github.com/StarRocks/starrocks) <span class='md-tag md-tag--info'>⭐ 12k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Next-generation open-source MPP analytical database (`Apache-2.0`) combining ultra-fast vectorized queries over Iceberg/Hudi/Hive with real-time upserts and materialized views for high-concurrency customer-facing dashboards on Kubernetes.
## 2. Managed Cloud Lakehouse And Warehouse Platforms

  - **(2026)** [==Amazon S3 Tables (Managed Iceberg)==](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — AWS documentation for S3 Table Buckets providing built-in Apache Iceberg storage with automated compaction, snapshot management, unreferenced file removal, and up to 3x faster query throughput across Athena, EMR, Spark, Redshift, and third-party Iceberg engines.
  - **(2026)** [==Databricks Documentation==](https://docs.databricks.com/aws/en) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span> — Official platform documentation covering the Data Intelligence Platform across AWS, Azure (first-party), and GCP, including Unity Catalog, Delta Lake, Photon, Lakeflow ETL, Serverless SQL Warehouses, Asset Bundles, and Mosaic AI. See the dedicated [Databricks hub](databricks.md) for IaC and FinOps blueprints.
  - **(2026)** [==Google BigQuery and BigLake Documentation==](https://docs.cloud.google.com/bigquery/docs/introduction) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span> — Official documentation for Google Cloud's serverless, petabyte-scale data warehouse with BigLake multi-cloud Apache Iceberg support, slot-based autoscaling FinOps, and native Vertex AI / BigQuery ML integration requiring zero cluster infrastructure management.
  - **(2026)** [==Microsoft Fabric and OneLake Overview==](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official Microsoft Learn overview of Fabric SaaS unified analytics uniting OneLake (Delta/Iceberg shortcuts), Spark data engineering, SQL data warehousing, Real-Time Intelligence, Power BI Direct Lake, and Fabric IQ semantic ontologies under Azure/Entra governance.
  - **(2026)** [**Amazon Redshift Serverless Documentation**](https://docs.aws.amazon.com/redshift/latest/mgmt/welcome.html) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official AWS guide to Redshift Provisioned and Serverless SQL analytics featuring tight IAM/VPC integration, Concurrency Scaling, Redshift Spectrum over S3/Glue, and zero-ETL pipelines from Amazon Aurora and DynamoDB.
  - **(2026)** [Snowflake Key Concepts and Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts) 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> <span class='md-tag v2-tag-hidden' hidden>[SNOWFLAKE]</span> — Canonical reference for Snowflake's decoupled three-layer architecture (centralized columnar storage, isolated Virtual Warehouses, and Cloud Services layer), RBAC, zero-copy cloning, and Time Travel. See the dedicated Snowflake hub for SPCS containers, Terraform, and Cortex AI.
## 1. Open Table Formats And Metadata Catalogs

  - **(2026)** [==Apache Iceberg Documentation==](https://iceberg.apache.org/docs/latest) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Official specification and engine integration guide for Apache Iceberg, the de facto open table format enabling ACID transactions, hidden partitioning, safe schema evolution, and time travel directly over Parquet files in cloud or on-premises object storage. Essential for multi-engine portability across Snowflake, Databricks, Trino, BigQuery, Redshift, and Spark.
  - **(2026)** [==Apache Iceberg GitHub==](https://github.com/apache/iceberg) <span class='md-tag md-tag--info'>⭐ 9.5k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Primary open-source repository (`Apache-2.0`) implementing the Iceberg table specification, Java/Python libraries, REST catalog client contracts, and connectors. Monitor releases for v3 format features including deletion vectors, variant types, and row lineage across analytical and AI workloads.
  - **(2026)** [**Apache Hudi GitHub**](https://github.com/apache/hudi) <span class='md-tag md-tag--info'>⭐ 6.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DATA]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> — Open-source lakehouse table format (`Apache-2.0`) engineered for high-frequency streaming upserts, record-level indexing, and Copy-on-Write / Merge-on-Read CDC ingestion directly from Kafka and transactional databases. Widely adopted in real-time fintech, ride-sharing, and event-driven architectures.
  - **(2026)** [Unity Catalog Open Source](https://github.com/unitycatalog/unitycatalog) <span class='md-tag md-tag--info'>⭐ 4.5k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-24'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[DATABRICKS]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span> — Open-source multimodal catalog (`Apache-2.0`) unifying governance, fine-grained access control, and discovery across relational tables (Delta, Iceberg), unstructured volumes, ML models, and AI tools/functions. Lets platform teams standardize open metadata governance across Databricks, Spark, Trino, and DuckDB.
  - **(2026)** [Apache Polaris (Incubating)](https://github.com/apache/polaris) <span class='md-tag md-tag--info'>⭐ 2.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[LAKEHOUSE]</span> <span class='md-tag v2-tag-hidden' hidden>[SNOWFLAKE]</span> — Open-source Apache Iceberg REST Catalog (`Apache-2.0`) enabling multi-engine interoperability with centralized RBAC, credential vending, and cross-cloud governance. Supported closely by Snowflake Open Catalog to eliminate single-engine lock-in over shared Iceberg datasets.
  - **(2026)** [Delta Lake and UniForm Documentation](https://docs.delta.io/index.html) 🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATA-PLATFORM]</span> <span class='md-tag md-tag--primary'>[DATABRICKS]</span> <span class='md-tag v2-tag-hidden' hidden>[LAKEHOUSE]</span> — Official docs for Delta Lake, featuring transaction logs, Liquid Clustering, deletion vectors, and Universal Format (UniForm) for zero-copy Iceberg metadata projection from a single set of Parquet files. Core storage layer behind Databricks Lakehouse and Microsoft Fabric OneLake.

---
💡 **Explore Related:** [Databricks & Lakehouse Platform](./databricks.md) | [Snowflake AI Data Cloud](./snowflake.md) | [Databases](./databases.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

