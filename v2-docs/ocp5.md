---
type: curation-hub
okf_version: "0.3"
name: "OCP 5"
dimension: "The Container Stack"
resource_count: 26
fresh_2025_2026_count: 26
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ocp5.md"
description: "Top OCP 5 resources for 2026, AI-ranked: kubevirt, OKD Official Blog and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# OCP 5

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>26</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>26</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 26 Links ↓</a><a class="v2-intel-v1" href="/v1/ocp5/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLXDBfnEd7RX8">Red Hat OpenShift 5 Guide</a> · <a href="https://www.youtube.com/playlist?list=PLU_tovQ-veEc">ARO with Hosted Control Planes (HCP)</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [OpenShift Overview](openshift.md) · [OCP 4](ocp4.md) · [OpenShift Pipelines](openshift-pipelines.md) · [VMware Exit & Virtualization](vmware-exit-virtualization.md) · [OpenShift AI (RHOAI)](enterprise-ai-platforms.md) · [AI Agents & MCP](ai-agents-mcp.md)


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

<div id="curated-resources" class="v2-resources-start"></div>

## Enterprise Kubernetes

  - **(2022)** [==github.com/openshift/hypershift: HyperShift==](https://github.com/openshift/hypershift) <span class='md-tag md-tag--info'>⭐ 526</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-12'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — HyperShift decouples the OpenShift control plane from the infrastructure, hosting it as standard containerized workloads within a central management cluster. This architecture enables lightning-fast provisioning, significantly lower operational overhead, and highly cost-effective multi-tenant fleet management.
## Official Documentation Release Notes And Lifecycle

  - **(2026)** [OpenShift Container Platform 5.0 Official Documentation](https://docs.redhat.com/en/documentation/openshift_container_platform/5.0) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Complete official Red Hat documentation library for OCP 5.0 spanning installation, in-place upgrades from 4.22, OVN-Kubernetes networking, storage, security, virtualization, and AI workloads.
  - **(2026)** [OpenShift Container Platform 5.0 Release Notes](https://docs.redhat.com/en/documentation/openshift_container_platform/5.0/html/release_notes/ocp-5-0-release-notes) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Authoritative OCP 5.0 release notes documenting Kubernetes 1.36 and CRI-O 1.36 updates, RHCOS 10 (RHEL 10.2) baseline, OLM v1 changes, `oc-mirror` v2 transition, deprecations, and known issues.
  - **(2026)** [Red Hat OpenShift 5 Predictable Lifecycles and Extended Support](https://www.redhat.com/en/technologies/cloud-computing/openshift-5/predictable) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Overview of OpenShift 5's 24-month standard support lifecycle, up to 5-year Extended Lifecycle Support (ELC) cadence (starting with OCP 5.2), and pre-flight upgrade planning.
  - **(2026)** [Red Hat OpenShift Container Platform Life Cycle Policy](https://access.redhat.com/support/policy/updates/openshift) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official Red Hat support matrix detailing Full Support, Maintenance Support, Extended Update Support (EUS), and Extended Lifecycle Support (ELC) windows across OCP 4.x and OCP 5.x releases.
## Openshift Container Platform 5 Overview

  - **(2026)** [Announcing Red Hat OpenShift 5](https://www.redhat.com/en/blog/announcing-red-hat-openshift-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official Red Hat engineering launch blog detailing the core architectural pillars of OCP 5.0, including Kubernetes 1.36, agentic Lightspeed workflows, OLM v1, RHCOS 10, and streamlined upgrades from OCP 4.22.
  - **(2026)** [Red Hat OpenShift 5 for Developers](https://developers.redhat.com/articles/2026/11/09/red-hat-openshift-5-for-developers) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Technical developer overview examining what is new in OCP 5.0 for application engineers, including MCP tool integration, local sandboxes, secure software supply chains, and Red Hat Developer Hub workflows.
  - **(2026)** [Red Hat OpenShift 5 Product Overview](https://www.redhat.com/en/technologies/cloud-computing/openshift-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Red Hat product portal for OpenShift 5 covering agentic operations, zero-trust post-quantum security, unified container/VM/AI workloads, and predictable multi-year lifecycles.
  - **(2026)** [Red Hat Press Release: OpenShift 5 Transforms Hybrid Cloud Operations with Real-Time Intelligence and Zero Trust Security](https://www.redhat.com/en/about/press-releases/red-hat-openshift-5-transforms-hybrid-cloud-operations-real-time-intelligence-and-zero-trust-security) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Official launch announcement from KubeCon + CloudNativeCon highlighting post-quantum cryptography readiness, sovereign cloud multi-tenancy, and AI-assisted operational resilience.
## Zero Trust Security Post-quantum Cryptography And Digital Sovereignty

  - **(2026)** [Post-Quantum Cryptography in Red Hat Enterprise Linux 10](https://www.redhat.com/en/blog/post-quantum-cryptography-red-hat-enterprise-linux-10) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Deep dive into the RHEL 10 / RHCOS 10 cryptographic foundation underpinning OpenShift 5's control-plane post-quantum cryptography (PQC) support and NIST ML-KEM/ML-DSA readiness.
  - **(2026)** [Red Hat Post-Quantum Cryptography Architecture](https://www.redhat.com/en/topics/security/post-quantum-cryptography) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural primer on defending long-lived hybrid cloud platforms against harvest-now-decrypt-later threats with quantum-resistant TLS, crypto-agility, and sovereign key policies.
  - **(2026)** [GitHub: ComplianceAsCode/compliance-operator](https://github.com/ComplianceAsCode/compliance-operator) <span class='md-tag md-tag--info'>⭐ 61</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official OpenShift Compliance Operator allowing platform teams to define security and regulatory profiles once (CIS, PCI-DSS, NIST, FedRAMP) and enforce them uniformly across hybrid OCP 5 fleets.
  - **(2026)** [GitHub: openshift/cert-manager-operator](https://github.com/openshift/cert-manager-operator) <span class='md-tag md-tag--info'>⭐ 38</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — OpenShift cert-manager Operator for automated zero-trust X.509 certificate issuance, rotation, and lifecycle management across ingress, workloads, and control-plane endpoints.
## Hosted Control Planes Managed Cloud Services And Edge

  - **(2026)** [How Red Hat OpenShift 5 Transforms ROSA Operations on AWS](https://www.redhat.com/en/blog/how-red-hat-openshift-5-transforms-red-hat-openshift-service-aws-operations) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural breakdown of Red Hat OpenShift Service on AWS (ROSA) on OCP 5 with Hosted Control Planes (HCP) as the default cloud topology for faster provisioning and reduced control-plane cost.
  - **(2026)** [Red Hat OpenShift 5 Now Available on Azure Red Hat OpenShift (ARO)](https://www.redhat.com/en/blog/red-hat-openshift-5-now-available-azure-red-hat-openshift) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Announcement and architectural overview of OpenShift 5 on Microsoft Azure Red Hat OpenShift (ARO), integrating Hosted Control Planes, enterprise Azure networking, and unified managed lifecycle operations.
  - **(2026)** [GitHub: openshift/rosa](https://github.com/openshift/rosa) <span class='md-tag md-tag--info'>⭐ 105</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official CLI for provisioning, upgrading, and managing Red Hat OpenShift Service on AWS (ROSA) clusters with Hosted Control Planes.
## Intelligent And Agentic Operations With Openshift Lightspeed And MCP

  - **(2026)** [Red Hat OpenShift Lightspeed Developer Hub](https://developers.redhat.com/products/openshift/lightspeed) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official hub for OpenShift Lightspeed, which evolves in OCP 5 into an active agentic operations platform with supervised alert triage, root-cause diagnostics, natural-language VM management, and Bring Your Own Knowledge (BYOK).
  - **(2026)** [GitHub: openshift/lightspeed-service](https://github.com/openshift/lightspeed-service) <span class='md-tag md-tag--info'>⭐ 73</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-19'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Core open-source backend service powering OpenShift Lightspeed (OLS), integrating cluster context and RAG documentation with OpenAI, Azure OpenAI, IBM watsonx, RHEL AI, and Red Hat OpenShift AI.
  - **(2026)** [GitHub: openshift/lightspeed-agentic-operator](https://github.com/openshift/lightspeed-agentic-operator) <span class='md-tag md-tag--info'>⭐ 17</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-22'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Open-source operator enabling supervised agentic workflows, automated incident investigations, and human-in-the-loop remediation proposals in OpenShift 5.
## Virtualization

  - **(2026)** [**kubevirt**](https://github.com/kubevirt/kubevirt) <span class='md-tag md-tag--info'>⭐ 7.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--success'>[CNCF GRADUATED]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — KubeVirt is a graduated CNCF project that allows virtual machines to run natively alongside standard container workloads on Kubernetes. By utilizing KVM virtualization inside Pods, it helps enterprises transition legacy virtual machine applications to modern cloud-native platforms. It has become the de facto standard for hyperconverged infrastructure setups, allowing unified management of containers and VMs.
## OKD 5 Community Distribution

  - **(2026)** [OKD Official Blog](https://okd.io/blog) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official OKD working group announcements covering OKD 5 milestones, Stream CoreOS transitions, community operator updates, and architectural deep dives.
  - **(2026)** [GitHub: okd-project/okd-scos (OKD 5 on CentOS Stream CoreOS)](https://github.com/okd-project/okd-scos) <span class='md-tag md-tag--info'>⭐ 27</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-04-13'>🟢 2025-04</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Upstream CentOS Stream CoreOS (SCOS) build and release repository powering OKD 5, aligning community OpenShift releases with Kubernetes 1.36, RHEL 10 lineage, and OLM v1.
## Operator Lifecycle Manager V1 And Disconnected Operations

  - **(2026)** [GitHub: operator-framework/operator-controller (OLM v1)](https://github.com/operator-framework/operator-controller) <span class='md-tag md-tag--info'>⭐ 218</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Core controller of Operator Lifecycle Manager v1 (OLM v1) adopted in OpenShift 5, introducing declarative `ClusterExtension` APIs, simplified dependency resolution, and standard Kubernetes RBAC scoping.
  - **(2026)** [GitHub: openshift/oc-mirror](https://github.com/openshift/oc-mirror) <span class='md-tag md-tag--info'>⭐ 124</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official OpenShift CLI plugin (`oc-mirror` v2) for mirroring OCP 5 release payloads, OLM operator catalogs, Helm charts, and container images into air-gapped and disconnected enterprise registries.
## Observability And Native Perses Dashboards

  - **(2026)** [Guide to Observability in Red Hat OpenShift 5](https://www.redhat.com/en/blog/guide-observability-red-hat-openshift-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official technical guide to OpenShift 5 observability covering OpenTelemetry pipelines, Cluster Observability Operator, Perses native dashboards, and Lightspeed-assisted alert correlation.
## Openshift Virtualization 5 And Unified Workloads

  - **(2026)** [What is New in Red Hat OpenShift Virtualization 5](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Red Hat deep dive into OpenShift Virtualization 5, introducing Virtualization Autopilot Day-1 baselines, native VM templates, natural-language VM provisioning via Lightspeed, and direct migration from Microsoft Hyper-V.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [Kubernetes](./kubernetes.md) | [AI Agents & MCP](./ai-agents-mcp.md)

