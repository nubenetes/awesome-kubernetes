---
type: curation-hub
okf_version: "0.3"
name: "Crossplane. A Universal Control Plane API for Cloud Computing. Crossplane Workloads Definitions"
dimension: "Hardened Infrastructure"
resource_count: 11
fresh_2025_2026_count: 3
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/crossplane.md"
description: "Curated, AI-ranked Crossplane resources for the 2026 Cloud Native architect: top-tier tools, guides and references (Hardened Infrastructure)."
---
# Crossplane. A Universal Control Plane API for Cloud Computing. Crossplane Workloads Definitions

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Hardened%20Infrastructure" title="Explore all Hardened Infrastructure categories">Hardened Infrastructure</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>11</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>3</strong> Fresh (2025–2026)</a><a class="v2-intel-v1" href="/v1/crossplane/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Platform Engineering

### Control Planes

#### Crossplane

  - **(2023)** [upbound/platform-ref-multi-k8s: Upbound's reference platform for multi-cloud' Kubernetes with Crossplane](https://github.com/upbound/platform-ref-multi-k8s) <span class='md-tag md-tag--info'>⭐ 66</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-07-06'>🟢 2026-07</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A blueprint repository illustrating standard compositions and platform-ref layouts for deploying multi-cloud Kubernetes clusters using Crossplane. Provides direct, working configurations for credential partitioning, identity federation, and modular configuration hierarchies that conform to the Upbound control plane architecture.
  - **(2026)** [crossplane.io](https://www.crossplane.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official portal for Crossplane, a CNCF incubating framework that extends the Kubernetes API to manage external cloud infrastructure. By transforming Kubernetes clusters into universal control planes, Crossplane allows platform teams to orchestrate cloud databases, VPCs, and serverless resources using custom resources (CRDs) and declarative YAML, standardizing cloud platform automation.

??? archive "Historical and Legacy References (5 pre-2022 or legacy items)"

    - **(2021)** [Crossplane: A Kubernetes Control Plane to Roll Your Own PaaS](https://thenewstack.io/crossplane-a-kubernetes-control-plane-to-roll-your-own-paas)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Describes the strategic value proposition of leveraging Crossplane to design highly tailored, enterprise-grade internal Platform-as-a-Service (PaaS) engines. Explains how platform teams can abstract away raw cloud-provider APIs, presenting developers with simplified, customized APIs (Compositions) that ensure automated compliance and operational consistency.
    - **(2021)** [Presentation: YAML your cloud](https://docs.google.com/presentation/d/1IZXCiQl_NUawHMvKJANCG2_LIBZseUpY-XyPjlghj9E/edit)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical slide-deck detailing how to leverage Crossplane to declare cloud infrastructure purely using Kubernetes-native YAML. It covers custom resource definitions (CRDs), dynamic provider integration, resource composition layers, and best practices for architectural abstractions to decouple infrastructure definitions from vendor-specific formats.
    - **(2021)** [symphony.is: Crossplane - The New Kid in Town](https://symphony.is/blog/crossplane---the-new-kid-in-town-)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Provides a high-level overview of Crossplane's architectural architecture compared to traditional static provisioning tools like Terraform. Highlights the advantages of continuous reconciliation loops that prevent configuration drift and promote dynamic state enforcement across heterogeneous cloud infrastructures.
    - **(2020)** [Crossplane as an OpenShift Operator to manage and provision cloud-native services](https://blog.crossplane.io/crossplane-openshift-operator-cloud-native-services) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Documents the operational integration of Crossplane as a certified Red Hat OpenShift Operator. It highlights how Enterprise Platform Engineers can leverage OpenShift's native RBAC, security context constraints, and Operator Lifecycle Manager (OLM) to safely orchestrate multi-cloud infrastructure directly from Red Hat deployments, enabling compliant developer self-service.
    - **(2019)** [Crossplane, a Universal Control Plane API for Cloud Computing](https://www.infoq.com/news/2019/01/upbound-crossplane)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Features the initial release and architectural goals of Crossplane as a universal control plane API designed to transcend traditional Infrastructure as Code (IaC) architectures. Discusses the early-stage vision of running custom resource definitions in Kubernetes to manage heterogeneous cloud providers, establishing the foundation of modern Platform Engineering.

## Releases

  - **(2026)** [Crossplane v2.4.4 Security and Patch Release](https://github.com/crossplane/crossplane/releases/tag/v2.4.4) <span class='md-tag md-tag--info'>⭐ 12k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Security and bug-fix release for Crossplane v2.4 enforcing XR composition scope checks, tightening provider ServiceAccount RBAC bindings, and updating dependencies.
## Introduction

  - [faun.pub: Defining Infrastructure Declaratively with Crossplane](https://faun.pub/defining-infrastructure-declaratively-with-crossplane-eb9e0a98ae38) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Defining Infrastructure Declaratively with Crossplane covering Introduction in Crossplane (faun.pub).
  - [itnext.io: GitOpsify Cloud Infrastructure with Crossplane and Flux](https://itnext.io/gitopsify-cloud-infrastructure-with-crossplane-and-flux-d605d3043452) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: GitOpsify Cloud Infrastructure with Crossplane and Flux covering Introduction in Crossplane (itnext.io).
  - [itnext.io: Why do developers find Kubernetes so hard?](https://itnext.io/why-do-developers-find-kubernetes-hard-6532e8d6ce7f) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Why do developers find Kubernetes so hard? covering Introduction in Crossplane (itnext.io).

---
💡 **Explore Related:** [IaC](./iac.md) | [Terraform](./terraform.md) | [Pulumi](./pulumi.md)

🔗 **See Also:** [About](./about.md) | [AI Agents & MCP](./ai-agents-mcp.md)

