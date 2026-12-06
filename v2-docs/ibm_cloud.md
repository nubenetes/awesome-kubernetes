---
type: curation-hub
okf_version: "0.3"
name: "IBM"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 15
fresh_2025_2026_count: 4
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ibm_cloud.md"
description: "Top IBM Cloud resources for 2026, AI-ranked: IBM Cloud, Download WAS Liberty and more — curated Cloud Native tools, guides and references."
---
# IBM

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ibm_cloud/).

!!! info "Architectural Context"
    Detailed reference for IBM in the context of Cloud Providers (Hyperscalers).

## Architectural Blueprint: IBM Cloud Landing Zones (Core vs. Platform)

!!! info "Operating Model Boundary (IBM Cloud Framework for Financial Services Alignment)"
    Scaling a regulated enterprise IBM Cloud estate requires a clear boundary between **foundational enterprise governance** and **shared platform enablement**. While the [IBM Cloud Framework for Financial Services](https://cloud.ibm.com/docs/framework-financial-services?topic=framework-financial-services-about) and [IBM Cloud Deployable Reference Architectures](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra) codify zero-trust compliance controls, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Schematics workspaces, IBM Cloud Projects, and operational teams. Isolating low-churn, compliance-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on enterprise-wide governance approvals.

### Core Landing Zone (Foundation and Guardrails)

Establishes the enterprise-wide control plane, regulated compliance posture, and network perimeter under which every IBM Cloud account operates:

- **Identity and Enterprise Hierarchy**: [IBM Cloud IAM, Account, and Enterprise Management](https://cloud.ibm.com/docs/account) (Access Groups, Trusted Profiles, Enterprise Account Groups, and Resource Groups).
- **Policy and Regulated Compliance**: [IBM Cloud Framework for Financial Services](https://cloud.ibm.com/docs/framework-financial-services?topic=framework-financial-services-about), [IBM Cloud Secure Enterprise and Projects](https://cloud.ibm.com/docs/secure-enterprise), and [Secure Infrastructure for VPC](https://cloud.ibm.com/docs/secure-infrastructure-vpc) (Context-Based Restrictions and compliance baselines).
- **Encryption and Key Management**: Customer-managed hardware encryption with [IBM Key Protect](https://cloud.ibm.com/docs/key-protect?topic=key-protect-about) and Hyper Protect Crypto Services.
- **Core Connectivity**: Hub-and-spoke [IBM Cloud VPC](https://cloud.ibm.com/docs/vpc?topic=vpc-about-networking-for-vpc), [IBM Cloud Transit Gateway](https://cloud.ibm.com/docs/transit-gateway?topic=transit-gateway-about), and [IBM Cloud Direct Link](https://cloud.ibm.com/docs/dl).

### Platform Landing Zone (Shared Capabilities and Enablement)

Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [Red Hat OpenShift on IBM Cloud (ROKS)](https://cloud.ibm.com/docs/openshift?topic=openshift-getting-started), [IBM Cloud Code Engine](https://cloud.ibm.com/docs/codeengine?topic=codeengine-getting-started), and [IBM Cloud Container Registry](https://cloud.ibm.com/docs/Registry?topic=Registry-getting-started).
- **Shared Operational Services**: Centralized observability with [IBM Cloud Monitoring](https://cloud.ibm.com/docs/monitoring?topic=monitoring-getting-started) and [IBM Cloud Logs](https://cloud.ibm.com/docs/cloud-logs?topic=cloud-logs-getting-started), [IBM Cloud DNS Services](https://cloud.ibm.com/docs/dns-svcs), and [IBM Cloud Secrets Manager](https://cloud.ibm.com/docs/secrets-manager).
- **Data and AI Foundations**: Shared enterprise AI and governance platforms powered by [IBM watsonx.ai](https://www.ibm.com/products/watsonx-ai), watsonx.data, and watsonx.governance.
- **Developer Enablement**: Terraform automation via [IBM Cloud Schematics](https://cloud.ibm.com/docs/schematics) and pre-validated [Deployable Architectures](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra).

### Workload Landing Zones (Business Application Delivery)

Dedicated accounts and VPCs isolated per regulated business domain (such as core banking/ERP, customer-facing platforms, or enterprise AI workloads). Because Context-Based Restrictions, key management, and Transit Gateway routing are inherited from the Core and Platform layers, product teams can ship compliant software rapidly without re-implementing foundational infrastructure.

Ultimately, an IBM Cloud landing zone is not merely a VPC topology—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | IAM, hub VPC/Transit Gateway, compliance controls, KMS, billing | Shared ROKS/Code Engine, watsonx, observability, Schematics | Regulated business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all enterprise accounts | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise IBM Cloud Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](/images/nubenetes_ibm_cloud_landing_zones_core_vs_platform.jpg)](https://cloud.ibm.com/docs/deployable-reference-architectures?topic=deployable-reference-architectures-vsi-ra)

</center>


## Cloud-native Java

### Runtimes

#### Open Liberty

##### Source Code

  - **(2026)** [**github.com/openliberty**](https://github.com/openliberty) <span class='md-tag md-tag--warning'>[JAVA CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The primary GitHub hub containing repositories for Open Liberty, hosting its core runtime, tooling, and integrations. Live Grounding shows a highly collaborative community pushing frequent optimizations for Jakarta EE and MicroProfile.
  - **(2026)** [**openliberty.io**](https://openliberty.io) 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The project portal for Open Liberty, IBM's open-source, highly modular Java runtime designed for microservices and cloud-native applications. Live Grounding highlights its performance, dynamic reloading capabilities, and seamless integration with container platforms.
#### Websphere

##### Docker

  - **(2026)** [**DockerHub: websphere-liberty**](https://hub.docker.com/_/websphere-liberty) 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The official WebSphere Liberty image on Docker Hub, providing a highly optimized cloud-native runtime designed for Java EE and MicroProfile. Live Grounding emphasizes its value for enterprise application modernization, delivering low-footprint containers with IBM technical backing.
## Enterprise Integration

### Cloud-native Storage

#### IBM Spectrum Scale Integration

  - **(2020)** [redbooks.ibm.com: IBM Storage for Red Hat OpenShift. IBM block storage & IBM Spectrum Scale](https://www.redbooks.ibm.com/abstracts/redp5565.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This comprehensive Redbook outlines deployment architecture guidelines for IBM Block Storage and IBM Spectrum Scale CSI drivers within OpenShift environments. It details technical patterns for high-performance file sharing, security isolation, multi-zone availability, and persistent volume provisioning needed for enterprise-grade workloads.
#### IBM Storage Systems

  - **(2022)** [IBM Spectrum](https://www.ibm.com/solutions) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — IBM Spectrum (now rebranded under IBM Storage) delivers enterprise-grade software-defined storage architectures tailored for highly demanding Kubernetes deployments. The portfolio provides integrated high-performance block, file, and object interfaces designed for secure backup, recovery, and dynamic persistent volume management in complex hybrid-cloud ecosystems.
### Enterprise Mainframe

#### Bare Metal Installation

  - **(2021)** [Installing OCP in a Mainframe z-series](https://www.redhat.com/en/blog/installing-ocp-in-a-mainframe-z-series) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — A highly technical installation playbook detailing step-by-step procedures to bootstrap OpenShift Container Platform on physical IBM z-series hardware. The document covers hypervisor setup, configuration of IBM z/VM or KVM on s390x, ignition file delivery, and DNS resolution strategies specific to high-availability mainframe deployments.
#### Deployment Experience

  - **(2020)** [Red Hat OpenShift Installation Process Experiences on IBM Z/LinuxONE](https://www.redhat.com/en/blog/red-hat-openshift-installation-process-experiences-on-ibm-z-linuxone) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive practical review of provisioning OpenShift on IBM Z and LinuxONE infrastructures, discussing user-provisioned infrastructure (UPI) workflows. It details network configuration challenges, storage integration (FCP/FC), and operating system (RHCOS) deployment mechanics typical of s390x systems.
#### Openshift On IBM Z

  - **(2020)** [IBM and Red Hat bring OpenShift to IBM Z and LinuxONE](https://www.redhat.com/en/blog/ibm-and-red-hat-bring-openshift-to-ibm-z-and-linuxone) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This collaboration expands the Red Hat OpenShift Container Platform to IBM Z and LinuxONE s390x architectures. It bridges heritage mainframe reliability with modern container orchestration, enabling low-latency integration with transactional data and secure execution via IBM's Secure Service Container technology.
### Microservices

#### Graphql and Open Liberty

  - **(2020)** [developers.redhat.com: Support for GraphQL with Open Liberty 20.0.0.6](https://developers.redhat.com/blog/2020/06/17/support-for-graphql-with-open-liberty-20-0-0-6) <span class='md-tag md-tag--warning'>[JAVA CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Open Liberty 20.0.0.6 introduces first-class support for Eclipse MicroProfile GraphQL, enabling enterprise Java developers to build type-safe, efficient, and schema-first microservice APIs. By mitigating over-fetching and under-fetching, this integration optimizes network overhead in cloud-native deployments while aligning with OpenShift ecosystem norms.
### Multi-cluster Management

#### IBM Cloud Pak SDK

  - **(2020)** [github.com/IBM/CP4MCM-SDK : Business Partner App Integration with IBM MCM](https://github.com/IBM/CP4MCM-SDK) <span class='md-tag md-tag--info'>⭐ 2</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-8e71233c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 11 L 20 3 L 30 3 L 40 11 L 50 10" fill="none" stroke="url(#spark-grad-8e71233c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="10" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — An integration SDK for registering and packaging third-party application services within the IBM Cloud Pak for Multicloud Management (CP4MCM) ecosystem. Live Grounding Note: CP4MCM and this SDK are largely archived or superseded by newer Red Hat Advanced Cluster Management (RHACM) methodologies, making this mostly historical for legacy integrations.
## Ibm_cloud

### IBM Cloud Pak For Multicloud Management CP4MCM

  - [IBM Cloud Pak for Multicloud Management](https://www.ibm.com/solutions/cloud/cloud-pak-for-management) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for IBM Cloud Pak for Multicloud Management covering IBM Cloud Pak for Multicloud Management CP4MCM in Ibm_Cloud (ibm.com).
### Websphere Liberty With Support Of Java Microservices And Cloud Native Apps

  - [Download WAS Liberty](https://openliberty.io/downloads) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Download WAS Liberty covering WebSphere Liberty with support of Java Microservices and Cloud Native Apps in Ibm_Cloud (openliberty.io).
## Infrastructure

### Cloud Market

#### IBM (1)

##### Corporate Strategy

  - **(2020)** [xataka.com: IBM se multiplica: la IBM de siempre mantiene el foco en la nube, pero crea una nueva empresa para los servicios de red gestionados 🌟](https://www.xataka.com/pro/ibm-se-parte-dos-109-anos-despues-nube-da-dinero-que-se-creara-empresa-centrada-ella) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — A Spanish-language news analysis explaining IBM's historical split that spun off Kyndryl to focus IBM squarely on Hybrid Cloud and AI. Live Grounding verifies this corporate reorganization succeeded in clarifying IBM's strategic technology focus around OpenShift and hybrid cloud workloads.
### Cloud Providers

#### IBM Cloud

  - **(2026)** [**IBM Cloud**](https://www.ibm.com/solutions/cloud) 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The business and technical portal for IBM Cloud. Live Grounding highlights its specialization in enterprise hybrid-cloud, secure financial cloud environments, and deep integration with Red Hat OpenShift architectures.
### Mainframe Modernization

#### IBM (2)

##### Containers

  - **(2019)** [IBM Leverages Containers to Advance DevOps on Mainframes](https://cloudnativenow.com/topics/cloudnativedevelopment/ibm-leverages-containers-to-advance-devops-on-mainframes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details how IBM brought containerization architectures (like z/OS Container Extensions) to its zSystems mainframes. Live Grounding confirms this as a key modernization vector, enabling developers to build and test mainframe workloads using Git-driven Docker/Kubernetes workflows.

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [Ansible](./ansible.md) | [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md)

