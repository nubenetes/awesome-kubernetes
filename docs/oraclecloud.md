# Oracle Cloud Infrastructure (OCI)

1. [Introduction](#introduction)
2. [Oracle RAC](#oracle-rac)
3. [Oracle Container Engine for Kubernetes (OKE)](#oracle-container-engine-for-kubernetes-oke)

## Introduction

Scaling an enterprise Oracle Cloud Infrastructure (OCI) Tenancy requires a clear boundary between **foundational tenancy governance** and **shared platform enablement**. While Oracle's [CIS OCI Landing Zone Blueprint](https://docs.oracle.com/en/solutions/cis-oci-benchmark/index.html) and [OCI Open Landing Zone](https://github.com/oci-landing-zones/terraform-oci-open-lz) define compartment hierarchies and CIS security baselines, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Terraform stacks, Resource Manager pipelines, and operational teams. Isolating low-churn, security-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on tenancy-wide governance approvals.

**Core Landing Zone (Foundation and Guardrails)** — Establishes the tenancy-wide control plane, CIS security posture, and network perimeter under which every compartment operates:

- **Identity and Privileged Access**: [OCI IAM Identity Domains](https://docs.oracle.com/en-us/iaas/Content/Identity/home.htm), dynamic groups, and least-privilege IAM policies.
- **Tenancy Hierarchy and FinOps**: [Compartment hierarchy](https://docs.oracle.com/en-us/iaas/Content/Identity/compartments/managingcompartments.htm), compartment quotas, tag defaults, and [OCI Cost Analysis](https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/costanalysisoverview.htm).
- **Policy and Security Baselines**: Preventive [OCI Security Zones](https://docs.oracle.com/en-us/iaas/Content/security-zone/using/security-zones.htm), detective [OCI Cloud Guard](https://docs.oracle.com/en-us/iaas/cloud-guard/using/index.htm), and hardware-backed encryption with [OCI Vault](https://docs.oracle.com/en-us/iaas/Content/KeyManagement/Concepts/keyoverview.htm).
- **Core Connectivity**: Hub-and-spoke [Virtual Cloud Networks (VCN)](https://docs.oracle.com/en-us/iaas/Content/Network/Concepts/overview.htm), [Dynamic Routing Gateway (DRG v2)](https://docs.oracle.com/en-us/iaas/Content/Network/Tasks/managingDRGs.htm), [OCI FastConnect](https://docs.oracle.com/en-us/iaas/Content/Network/Concepts/fastconnect.htm), and [OCI Network Firewall](https://docs.oracle.com/en-us/iaas/Content/network-firewall/overview.htm).

**Platform Landing Zone (Shared Capabilities and Enablement)** — Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [OCI Kubernetes Engine (OKE)](https://docs.oracle.com/en-us/iaas/Content/ContEng/Concepts/contengoverview.htm) and [OCI Container Registry (OCIR)](https://docs.oracle.com/en-us/iaas/Content/Registry/Concepts/registryoverview.htm).
- **Shared Operational Services**: Centralized observability with [OCI Monitoring](https://docs.oracle.com/en-us/iaas/Content/Monitoring/Concepts/monitoringoverview.htm) and [OCI Logging Analytics](https://docs.oracle.com/en-us/iaas/logging-analytics/home.htm), [Private DNS](https://docs.oracle.com/en-us/iaas/Content/DNS/Concepts/dnszonemanagement.htm), and [OCI Bastion](https://docs.oracle.com/en-us/iaas/Content/Bastion/Concepts/bastionoverview.htm).
- **Data and AI Foundations**: Shared analytics and AI platforms including [OCI Generative AI](https://docs.oracle.com/en-us/iaas/Content/generative-ai/home.htm) and [Oracle Autonomous Database](https://docs.oracle.com/en-us/iaas/autonomous-database-serverless/index.html).
- **Developer Enablement**: [OCI DevOps](https://docs.oracle.com/en-us/iaas/Content/devops/using/home.htm), [OCI Resource Manager](https://docs.oracle.com/en-us/iaas/Content/ResourceManager/Concepts/resourcemanager.htm), and modular Terraform stacks via [OCI Open Landing Zone](https://github.com/oci-landing-zones/terraform-oci-open-lz).

**Workload Landing Zones (Business Application Delivery)** — Dedicated workload compartments isolated per business system and lifecycle stage (such as ERP, customer-facing platforms, or data/AI applications). Because Security Zones, Cloud Guard recipes, and DRG routing are inherited from the Core and Platform layers, product teams can deploy mission-critical workloads rapidly without re-implementing foundational infrastructure.

Ultimately, an OCI landing zone is not merely a compartment tree—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | Identity domains, hub VCN/DRG, Security Zones, Cloud Guard, FinOps | Shared OKE, data/AI, observability, CI/CD, Resource Manager | Business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all OCI compartments | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise OCI Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](images/nubenetes_oci_landing_zones_core_vs_platform.jpg)](https://docs.oracle.com/en/solutions/cis-oci-benchmark/index.html)

</center>

- [Oracle Cloud Infrastructure (OCI)](https://docs.oracle.com/en-us/iaas/Content/GSG/Concepts/baremetalintro.htm)
- [github.com/oracle](https://github.com/oracle)
- [blogs.oracle.com: Access hands-on exercises for Oracle Cloud Infrastructure with ease](https://blogs.oracle.com/oracleuniversity/post/hands-on-labs-oci-training)
- [docs.oracle.com: Overview of Resource Manager](https://docs.oracle.com/en-us/iaas/Content/ResourceManager/Concepts/resourcemanager.htm)
- [thatjeffsmith.com: Best Practices: REST APIs for your Database {Draft!}](http://www.thatjeffsmith.com/archive/2022/02/best-practices-rest-apis-for-your-database-draft)

## Oracle RAC

- [blogs.oracle.com: Oracle RAC on Docker - Now with Full Production Support](https://blogs.oracle.com/maa/post/oracle-rac-on-docker-now-with-full-production-support)

## Oracle Container Engine for Kubernetes (OKE)

- [Oracle Container Engine for Kubernetes (OKE)](https://docs.oracle.com/en-us/iaas/Content/ContEng/Concepts/contengoverview.htm)
- [blogs.oracle.com: Announcing private Kubernetes clusters](https://blogs.oracle.com/cloud-infrastructure/announcing-private-kubernetes-clusters)

## Artificial Intelligence
  - **(2026)** [Access OpenAI Models and Codex Through Your Oracle Cloud Commitment](https://openai.com/index/openai-on-oracle-cloud) 🌟 - A strategic partnership enabling native access to OpenAI frontier models and Codex on Oracle Cloud Infrastructure.
