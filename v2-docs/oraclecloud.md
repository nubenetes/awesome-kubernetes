---
type: curation-hub
okf_version: "0.3"
name: "Oracle Cloud Infrastructure (OCI)"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 6
fresh_2025_2026_count: 1
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/oraclecloud.md"
description: "Curated, AI-ranked Oracle Cloud (OCI) resources for the 2027 Cloud Native architect: top-tier tools, guides and references (Cloud Providers (Hyperscalers))."
---
# Oracle Cloud Infrastructure (OCI)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Cloud%20Providers%20%28Hyperscalers%29" title="Explore all Cloud Providers (Hyperscalers) categories">Cloud Providers (Hyperscalers)</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>6</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>1</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/oraclecloud/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: OCI Landing Zones (Core vs. Platform)

!!! info "Operating Model Boundary (OCI CIS and Open Landing Zone Alignment)"
    Scaling an enterprise Oracle Cloud Infrastructure (OCI) Tenancy requires a clear boundary between **foundational tenancy governance** and **shared platform enablement**. While Oracle's [CIS OCI Landing Zone Blueprint](https://docs.oracle.com/en/solutions/cis-oci-benchmark/index.html) and [OCI Open Landing Zone](https://github.com/oci-landing-zones/terraform-oci-open-lz) define compartment hierarchies and CIS security baselines, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Terraform stacks, Resource Manager pipelines, and operational teams. Isolating low-churn, security-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on tenancy-wide governance approvals.

### Core Landing Zone (Foundation and Guardrails)

Establishes the tenancy-wide control plane, CIS security posture, and network perimeter under which every compartment operates:

- **Identity and Privileged Access**: [OCI IAM Identity Domains](https://docs.oracle.com/en-us/iaas/Content/Identity/home.htm), dynamic groups, and least-privilege IAM policies.
- **Tenancy Hierarchy and FinOps**: [Compartment hierarchy](https://docs.oracle.com/en-us/iaas/Content/Identity/compartments/managingcompartments.htm), compartment quotas, tag defaults, and [OCI Cost Analysis](https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/costanalysisoverview.htm).
- **Policy and Security Baselines**: Preventive [OCI Security Zones](https://docs.oracle.com/en-us/iaas/security-zone/using/security-zones.htm), detective [OCI Cloud Guard](https://docs.oracle.com/en-us/iaas/cloud-guard/using/index.htm), and hardware-backed encryption with [OCI Vault](https://docs.oracle.com/en-us/iaas/Content/KeyManagement/Concepts/keyoverview.htm).
- **Core Connectivity**: Hub-and-spoke [Virtual Cloud Networks (VCN)](https://docs.oracle.com/en-us/iaas/Content/Network/Concepts/overview.htm), [Dynamic Routing Gateway (DRG v2)](https://docs.oracle.com/en-us/iaas/Content/Network/Tasks/managingDRGs.htm), [OCI FastConnect](https://docs.oracle.com/en-us/iaas/Content/Network/Concepts/fastconnect.htm), and [OCI Network Firewall](https://docs.oracle.com/en-us/iaas/Content/network-firewall/overview.htm).

### Platform Landing Zone (Shared Capabilities and Enablement)

Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [OCI Kubernetes Engine (OKE)](https://docs.oracle.com/en-us/iaas/Content/ContEng/Concepts/contengoverview.htm) and [OCI Container Registry (OCIR)](https://docs.oracle.com/en-us/iaas/Content/Registry/Concepts/registryoverview.htm).
- **Shared Operational Services**: Centralized observability with [OCI Monitoring](https://docs.oracle.com/en-us/iaas/Content/Monitoring/Concepts/monitoringoverview.htm) and [OCI Logging Analytics](https://docs.oracle.com/en-us/iaas/logging-analytics/home.htm), [Private DNS](https://docs.oracle.com/en-us/iaas/Content/DNS/Concepts/dnszonemanagement.htm), and [OCI Bastion](https://docs.oracle.com/en-us/iaas/Content/Bastion/Concepts/bastionoverview.htm).
- **Data and AI Foundations**: Shared analytics and AI platforms including [OCI Generative AI](https://docs.oracle.com/en-us/iaas/Content/generative-ai/home.htm) and [Oracle Autonomous Database](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/index.html).
- **Developer Enablement**: [OCI DevOps](https://docs.oracle.com/en-us/iaas/Content/devops/using/home.htm), [OCI Resource Manager](https://docs.oracle.com/en-us/iaas/Content/ResourceManager/Concepts/resourcemanager.htm), and modular Terraform stacks via [OCI Open Landing Zone](https://github.com/oci-landing-zones/terraform-oci-open-lz).

### Workload Landing Zones (Business Application Delivery)

Dedicated workload compartments isolated per business system and lifecycle stage (such as ERP, customer-facing platforms, or data/AI applications). Because Security Zones, Cloud Guard recipes, and DRG routing are inherited from the Core and Platform layers, product teams can deploy mission-critical workloads rapidly without re-implementing foundational infrastructure.

Ultimately, an OCI landing zone is not merely a compartment tree—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | Identity domains, hub VCN/DRG, Security Zones, Cloud Guard, FinOps | Shared OKE, data/AI, observability, CI/CD, Resource Manager | Business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all OCI compartments | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise OCI Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](/images/nubenetes_oci_landing_zones_core_vs_platform.jpg)](https://docs.oracle.com/en/solutions/cis-oci-benchmark/index.html)

</center>

<div id="curated-resources" class="v2-resources-start"></div>

## Cloud Integrations

### Oracle Cloud

  - **(2023)** [==github.com/oracle==](https://github.com/oracle) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2026-05-17' data-stars='0' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='code repository'></span> — The main open-source hub hosting Oracle's cloud-native integrations, including the OCI Cloud Controller Manager (CCM) and CSI storage plugins. These modules enable standard cloud interactions and dynamic volume provisioning, bridging physical hardware capability with cloud-native platform control planes.
  - **(2023)** [docs.oracle.com: Overview of Resource Manager](https://docs.oracle.com/en-us/iaas/Content/ResourceManager/Concepts/resourcemanager.htm) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — An overview of Oracle Cloud Infrastructure Resource Manager, a managed service utilizing Terraform to orchestrate cloud-native resource provisioning. It enables platform developers to establish secure, repeatable GitOps workflows and state management natively across Oracle Cloud zones.
  - **(2023)** [Oracle Cloud Infrastructure (OCI)](https://docs.oracle.com/en-us/iaas/Content/GSG/Concepts/baremetalintro.htm) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Technical reference for Oracle Cloud Infrastructure (OCI) Bare Metal instances, highlighting how virtualized networking and direct hardware access can be utilized to host high-performance enterprise systems. Focuses on low-latency compute topologies ideal for massive Kubernetes databases and high-volume workloads.
## Oraclecloud

  - **(2026)** [Access OpenAI Models and Codex Through Your Oracle Cloud Commitment](https://openai.com/index/openai-on-oracle-cloud) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Access OpenAI Models and Codex Through Your Oracle Cloud Commitment covering Artificial Intelligence in Oraclecloud (openai.com).
## Databases

  - **(2022)** [thatjeffsmith.com: Best Practices: REST APIs for your Database {Draft!}](http://www.thatjeffsmith.com/archive/2022/02/best-practices-rest-apis-for-your-database-draft)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='blog post'></span> — An in-depth draft outlining architectural patterns and best practices for creating secure, low-latency REST APIs on top of enterprise relational databases. It details serialization strategies, rate limiting, and optimization pathways using Oracle REST Data Services (ORDS) to construct highly resilient microservices backends.
## Managed Kubernetes

  - **(2023)** [Oracle Container Engine for Kubernetes (OKE)](https://docs.oracle.com/en-us/iaas/Content/ContEng/Concepts/contengoverview.htm) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='documentation'></span> — The official product documentation for Oracle Container Engine for Kubernetes (OKE). It highlights the architectural integration of managed master nodes, native storage arrays, virtual cloud networks, and IAM profiles, delivering an enterprise-ready environment for demanding production workloads.

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [About](./about.md) | [AI Agents & MCP](./ai-agents-mcp.md)

