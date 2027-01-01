---
type: curation-hub
okf_version: "0.3"
name: "Cloud Asset Inventory"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 11
fresh_2025_2026_count: 6
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/cloud-asset-inventory.md"
description: "Curated, AI-ranked Cloud Asset Inventory resources for the 2027 Cloud Native architect: top-tier tools, guides and references (Cloud Providers (Hyperscalers))."
---
# Cloud Asset Inventory

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Cloud%20Providers%20%28Hyperscalers%29" title="Explore all Cloud Providers (Hyperscalers) categories">Cloud Providers (Hyperscalers)</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>11</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>6</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/cloud-asset-inventory/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## High-Value Spotlight: Microsoft Azure Resource Inventory (ARI)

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

<div id="curated-resources" class="v2-resources-start"></div>

## Cloud Infrastructure and Orchestration

### Storage and Databases

  - **(2026)** [==Ceph: A Distributed Object, Block, and File Storage Platform==](https://github.com/ceph/ceph) <span class='md-tag md-tag--info'>⭐ 17k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-13'>🟢 2026-06</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-06' data-added='2026-06-13' data-stars='16707' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='infrastructure'></span> — An enterprise-grade, highly scalable distributed storage ecosystem providing object, block, and file system storage on a single unified cluster. Widely adopted as the primary storage layer backing cloud platforms and Kubernetes orchestration (Rook-Ceph).
### Asset Management and Governance

#### Cloud Analytics

  - **(2026)** [cloudquery.io: Cloud Query: The open-source cloud asset inventory powered by SQL](https://www.cloudquery.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='framework'></span> — An open-source high-performance security and asset discovery tool that parses cloud configuration APIs into standard SQL databases. Enables infrastructure teams to perform complex auditing, compliance mapping, and security reporting.
  - **(2026)** [steampipe](https://steampipe.io)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='library'></span> — An extensible open-source command-line framework that translates APIs and cloud inventories into virtual SQL tables. Enables DevOps engineers to construct real-time dashboards and audit configuration profiles on multi-cloud hosts.
  - **(2023)** [cloudquery.io: Building an Open-Source Cloud Asset Inventory with CloudQuery and Grafana](https://www.cloudquery.io/learning-center/cloud-asset-management)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='tutorial'></span> — Step-by-step implementation guide detailing how to ingest cloud infrastructure state via CloudQuery and visualize data patterns within Grafana. Outlines pipeline construction, scheduling, and database optimization.
  - **(2022)** [Querying AWS at scale across APIs, Regions, and accounts](https://aws.amazon.com/blogs/opensource/querying-aws-at-scale-across-apis-regions-and-accounts) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog'></span> — Enterprise guide mapping performance configurations designed to query massive multi-account, multi-region AWS environments. Analyzes API latency limitations, concurrency protocols, and security audits utilizing SQL query abstractions.
### Public Cloud Administration

#### Azure Architecture

  - **(2025)** [Subscription Vending Implementation Guidance](https://learn.microsoft.com/en-us/azure/architecture/landing-zones/subscription-vending) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='documentation'></span> — Automated governance framework detailing Azure Subscription Vending models. Outlines how to programmatically create subscription structures incorporating secure routing, virtual network configurations, policies, and role-based access management.
  - **(2025)** [Transitioning an Existing Azure Environment to the Azure Landing Zone Reference Architecture](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/enterprise-scale/transition) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='documentation'></span> — Architectural migration playbook addressing transitioning legacy cloud setups to formal Microsoft Azure Landing Zones. Covers organizational tier hierarchies, network architectures, and systemic governance patterns.
  - **(2023)** [AWS Cloud Practitioner - Curso Completo 2023](https://www.youtube.com/watch?v=zQyrhjEAqLs) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/zQyrhjEAqLs' data-yt-raw='https://www.youtube.com/watch?v=zQyrhjEAqLs' data-yt-short='0' data-yt-title='AWS Cloud Practitioner - Curso Completo 2023'>▶ Watch</button> <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='video'></span> — Comprehensive Spanish instructional syllabus targeting the AWS Certified Cloud Practitioner domain. Details key global infrastructure components, core services (EC2, S3, RDS, VPC), billing architectures, and foundational security frameworks.
### Serverless Architecture

  - **(2021)** [ServerlessHorrors: A Web Compiling Nightmares in the Serverless World](https://revistacloud.com/serverlesshorrors-la-web-que-recoge-las-peores-pesadillas-del-mundo-serverless)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='article'></span> — A catalog documenting real-world runtime failures, billing anomalies, database connection exhaustion, cold start latency bottlenecks, and unexpected vendor configurations within modern serverless cloud setups.
## Cloud Platform Management

  - **(2026)** [==github.com/microsoft/ARI: Azure Resource Inventory 🌟🌟🌟==](https://github.com/microsoft/ARI) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-23'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-11' data-added='2026-06-02' data-stars='1749' data-impact='5' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — High-value MIT-licensed PowerShell 7.0+ engine from Microsoft (1,749 stars) for read-only, zero-agent discovery across Azure Tenants, Management Groups, Subscriptions, and Resource Groups. Generates multi-tab interactive Excel workbooks (ImportExcel) with Azure Security Center, Policy, Advisor, Tags, VM quotas, and Cost Management data, plus interactive Draw.io architecture diagrams (Network Topology with peering/hover metadata, Organization, and Resources views). Ideal for brownfield onboarding, M&A tenant handovers, FinOps/security audits, and scheduled Azure Automation governance.
## Infrastructure As Code

  - **(2024)** [CloudCanvas - Diagramming for Cloud Infrastructure](https://cloudcanvas.co)  <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='' data-added='2026-06-14' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — CloudCanvas is an emerging interactive workspace tool tailored for designing cloud topologies and auto-generating infrastructure-as-code manifests. By linking architectural nodes directly to API-driven configurations, it helps bridge the gap between architectural diagramming and operational execution.

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

