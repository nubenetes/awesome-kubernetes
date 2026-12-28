---
type: curation-hub
okf_version: "0.3"
name: "SUSE Rancher"
dimension: "The Container Stack"
resource_count: 67
fresh_2025_2026_count: 14
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/rancher.md"
description: "Top Rancher resources for 2026, AI-ranked: **k3s**, **k3d** and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# SUSE Rancher

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>67</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>14</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-declarative-on-premises-kubernetes-fleet-management-gitops-cluster-api-and-rke2">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 67 Links ↓</a><a class="v2-intel-v1" href="/v1/rancher/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: Declarative On-Premises Kubernetes Fleet Management — GitOps, Cluster API and RKE2

!!! info "More Kubernetes Clusters Does Not Require a Bigger DevOps Team — O(1) Declarative Fleet Automation"
    Combining **[GitOps](https://argo-cd.readthedocs.io/en/stable/)** (**Argo CD** or **[Flux CD](https://fluxcd.io/flux/)**) with **[Kubernetes Cluster API (`CAPI` v1beta2)](https://github.com/kubernetes-sigs/cluster-api)**, the **[RKE2 Provider (`CAPRKE2`)](https://github.com/rancher/cluster-api-provider-rke2)**, **[Rancher Turtles](https://turtles.docs.rancher.com/)**, and centralized **[SUSE Rancher Manager](https://ranchermanager.docs.rancher.com/) + [Prometheus](https://prometheus.io/docs/introduction/overview/) / [Mimir](https://grafana.com/docs/mimir/latest/) / Grafana** transforms cluster provisioning, immutable rolling upgrades, elastic node scaling, and unhealthy-node replacement into reviewed Git commits — running **100% open-source and on-premises** with zero hyperscaler lock-in.

<center markdown="1">

[![Declarative On-Premises Kubernetes Fleet Architecture: GitOps, Cluster API (CAPI) and RKE2 by Nubenetes](/images/nubenetes_capi_gitops_rke2_onprem_fleet.svg){: width="1600" height="1120" }](/images/nubenetes_capi_gitops_rke2_onprem_fleet.svg)

</center>

### High-Level 6-Layer Architecture Breakdown

| Layer | Core Components | Primary Responsibility | Key Failure Mode Eliminated |
| :--- | :--- | :--- | :--- |
| **1. GitOps SSOT** | GitLab / GitHub, `ClusterClass`, overlays, Kyverno/Conftest CI, Renovate | Stores desired state for `clusters/{sandbox,stage,prod}/` behind MR/PR approval gates and policy checks | Manual Click-Ops drift, undocumented SSH changes, and untracked cluster versions |
| **2. GitOps Engine** | **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** `ApplicationSet` or **[Flux CD](https://fluxcd.io/flux/)** `Kustomization` | Pulls approved YAML continuously, enforces `Sandbox → Stage → Prod` promotion waves, and delivers Day-2 add-ons | Imperative pipeline snowflakes and configuration divergence across datacenters |
| **3. Management Cluster** | **[CAPI Core](https://cluster-api.sigs.k8s.io/)** + **[`CAPRKE2`](https://github.com/rancher/cluster-api-provider-rke2)** + **[Rancher Turtles](https://turtles.docs.rancher.com/)** | Reconciles `Cluster`, `RKE2ControlPlane`, `MachineDeployment`, and `MachineHealthCheck` CRDs; auto-imports clusters into Rancher | Ad-hoc kubeadm/shell orchestration and brittle manual node lifecycle scripts |
| **4. Infra Providers** | **[`CAPV`](https://github.com/kubernetes-sigs/cluster-api-provider-vsphere)** (vSphere), **[`CAPO`](https://github.com/kubernetes-sigs/cluster-api-provider-openstack)** (OpenStack), **[`CAPMOX`](https://github.com/ionos-cloud/cluster-api-provider-proxmox)** (Proxmox VE), **Metal3** | Abstracts hypervisor/bare-metal VM creation, IPAM, and cloud-init bootstrapping behind a single Kubernetes API | Vendor-locked automation tied to a single hypervisor or public cloud API |
| **5. Workload `RKE2` Fleet** | **[RKE2](https://docs.rke2.io/)** (`Sandbox`, `Stage`, `Production ×N`) | Runs CIS-hardened, CNCF-conformant Kubernetes clusters with immutable OS/version rolling replacements (`maxSurge: 1`) | Long-lived "pet" nodes accumulating drift, failed in-place patching, and version skew |
| **6. Centralized Ops** | **[SUSE Rancher Manager](https://ranchermanager.docs.rancher.com/)**, **[Prometheus](https://prometheus.io/docs/introduction/overview/)**, **[Mimir](https://grafana.com/docs/mimir/latest/)**, Grafana | Provides unified OIDC RBAC, Rancher Fleet governance, remote-write metrics/alerts, and `capi_*` controller SLO visibility | Fragmented dashboards, per-cluster local admin keys, and blind reconciliation stalls |

### Scaling Economics: Imperative Pet Clusters vs. Declarative Fleet Factory

| Lifecycle Dimension | Imperative Scripts / Manual Clusters — `O(N)` Effort | Declarative GitOps + CAPI + RKE2 Fleet — `O(1)` Effort |
| :--- | :--- | :--- |
| **Provisioning** | One-off Terraform/Ansible runs + manual post-install tickets per cluster | Single **[`ClusterClass`](https://cluster-api.sigs.k8s.io/user/guide/configuration/cluster-class/)** overlay merged via Git MR produces repeatable HA clusters in minutes |
| **Kubernetes &amp; OS Upgrades** | Maintenance-window runbooks and fragile in-place package upgrades | Bump `version:` in Git; `RKE2ControlPlane` performs immutable surge, drain, replace, and verification waves |
| **Elastic Scaling** | Manual hypervisor VM cloning + node join tokens | Adjust `MachineDeployment.spec.replicas` in Git or attach Cluster Autoscaler to CAPI |
| **Unhealthy Node Replacement** | PagerDuty alert → human SSH triage → manual cordon/drain/rebuild | **`MachineHealthCheck`** automatically detects `NotReady` conditions, cordons, drains, deletes, and replaces the node |
| **Multi-Hypervisor Portability** | Rewrite automation for vSphere vs. OpenStack vs. Proxmox vs. bare metal | Swap only the `InfrastructureMachineTemplate` (`CAPV`, `CAPO`, `CAPMOX`, or `Metal3`) while keeping GitOps unchanged |
| **Day-2 Security &amp; Telemetry** | Per-cluster static kubeconfigs and siloed Grafana instances | Centralized OIDC RBAC in Rancher Manager + unified `remote_write` into Prometheus/Mimir/Alertmanager |

### Minimal Placeholder-Only Declarative Fleet Manifest (`CAPI` + `CAPRKE2`)

```yaml
apiVersion: cluster.x-k8s.io/v1beta2
kind: Cluster
metadata:
  name: prod-dc01-eu
  namespace: capi-fleet-prod
spec:
  clusterNetwork:
    pods:
      cidrBlocks: ["10.40.0.0/16"]
    services:
      cidrBlocks: ["10.41.0.0/16"]
  controlPlaneRef:
    apiVersion: controlplane.cluster.x-k8s.io/v1beta1
    kind: RKE2ControlPlane
    name: prod-dc01-eu-cp
  infrastructureRef:
    apiVersion: infrastructure.cluster.x-k8s.io/v1beta1
    kind: VSphereCluster # Swap to OpenStackCluster / ProxmoxCluster / Metal3Cluster
    name: prod-dc01-eu
---
apiVersion: controlplane.cluster.x-k8s.io/v1beta1
kind: RKE2ControlPlane
metadata:
  name: prod-dc01-eu-cp
  namespace: capi-fleet-prod
spec:
  replicas: 3
  version: v1.32.4+rke2r1
  rolloutStrategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
  serverConfig:
    profile: cis
---
apiVersion: cluster.x-k8s.io/v1beta2
kind: MachineHealthCheck
metadata:
  name: prod-dc01-eu-workers-mhc
  namespace: capi-fleet-prod
spec:
  clusterName: prod-dc01-eu
  maxUnhealthy: 40% # Circuit breaker against transient SAN/network blips
  selector:
    matchLabels:
      nodepool: workers-general
  unhealthyConditions:
    - type: Ready
      status: "False"
      timeout: 300s
    - type: Ready
      status: Unknown
      timeout: 300s
```

### What to Notice — 4 Production Pitfalls and Guardrails

1. **Management Cluster Single Point of Failure (`clusterctl move`):** The management cluster holds reconciliation state for the entire fleet. Back up its `etcd` continuously to off-cluster S3/object storage, keep all GitOps definitions reproducible, and test periodic `clusterctl move` drills to a standby management cluster so losing the control plane never strands production workloads.
2. **Avoid Runtime Package Downloads During Node Replacement:** If worker replacement relies on live `cloud-init` `apt`/`yum` downloads from the internet, air-gapped or throttled datacenters will break auto-healing. Pre-bake hardened OS + `RKE2` binaries via `image-builder` and mirror all container images in a local Harbor registry.
3. **Cap `MachineHealthCheck` Blast Radius (`maxUnhealthy: 40%`):** Without a `maxUnhealthy` circuit breaker and realistic `nodeStartupTimeout`, a transient SAN storage glitch or BGP flap can mark an entire worker pool `Unknown` and cause CAPI to delete healthy VMs simultaneously.
4. **Decouple Telemetry Pipelines From UI Management Auth:** Keep Prometheus/Grafana Alloy `remote_write` metrics flowing directly to centralized **Mimir / Prometheus + Alertmanager** over dedicated service accounts so alerts continue firing even during Rancher Manager UI upgrades.

### Official References (HTTP-200 Verified)

- **[Cluster API (`kubernetes-sigs/cluster-api`)](https://github.com/kubernetes-sigs/cluster-api)** — Official Kubernetes SIG Cluster Lifecycle repository for declarative cluster lifecycle management.
- **[The Cluster API Book](https://cluster-api.sigs.k8s.io/)** — Authoritative documentation for **[Core Concepts](https://cluster-api.sigs.k8s.io/user/concepts.html)**, **[Quick Start](https://cluster-api.sigs.k8s.io/user/quick-start.html)**, and **[ClusterClass Templates](https://cluster-api.sigs.k8s.io/user/guide/configuration/cluster-class/)**.
- **[Cluster API Provider RKE2 (`CAPRKE2`)](https://github.com/rancher/cluster-api-provider-rke2)** · **[RKE2 Official Docs](https://docs.rke2.io/)** — CIS-hardened CNCF-conformant Kubernetes bootstrap and control-plane provider.
- **[Rancher Turtles](https://turtles.docs.rancher.com/)** · **[SUSE Rancher Manager Docs](https://ranchermanager.docs.rancher.com/)** — Native CAPI operator extension integrating fleet provisioning directly with Rancher Manager and Fleet.
- **Infrastructure Providers:** **[`CAPV` (vSphere)](https://github.com/kubernetes-sigs/cluster-api-provider-vsphere)** · **[`CAPO` (OpenStack)](https://github.com/kubernetes-sigs/cluster-api-provider-openstack)** · **[`CAPMOX` (Proxmox VE)](https://github.com/ionos-cloud/cluster-api-provider-proxmox)**.
- **GitOps and Observability:** **[Argo CD](https://argo-cd.readthedocs.io/en/stable/)** · **[Flux CD](https://fluxcd.io/flux/)** · **[Prometheus](https://prometheus.io/docs/introduction/overview/)** · **[Grafana Mimir](https://grafana.com/docs/mimir/latest/)**.

*Cross-Linked Hubs: [Cluster API Infrastructure Providers](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-vs-hosted-control-planes) · [Kubernetes Multi-Tenancy and Hosted Control Planes](kubernetes-operators-controllers.md#architectural-blueprint-kubernetes-multi-tenancy-and-hosted-control-planes-capsule-vs-vcluster-vs-kamaji-and-hypershift) · [vSphere 8.0 EOGS DHI Comparison (`VCF 9.x`, `Nutanix AHV`, `Proxmox VE`)](nutanix.md#architectural-blueprint-vsphere-80-end-of-support-october-2027-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve-and-nutanix-cloud-platform) · [Argo CD v3.6 GitOps](argo.md#architectural-blueprint-enterprise-gitops-with-argo-cd-v36).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://k3s.io" target="_blank" rel="noopener noreferrer">**k3s**</a></div>
  <p class="v2-pick-card__desc">A highly popular, fully compliant, lightweight Kubernetes distribution designed specifically for Edge, IoT, and DevSecOps CI pipelines. Packaged...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.rancher.com" target="_blank" rel="noopener noreferrer">rancher.com</a></div>
  <p class="v2-pick-card__desc">A leading enterprise Kubernetes platform facilitating multi-cluster operations across bare-metal, private, and public clouds. It centralizes...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 6.6k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/k3d-io/k3d" target="_blank" rel="noopener noreferrer">**k3d**</a></div>
  <p class="v2-pick-card__desc">Curator Insight features k3d as an indispensable utility for launching multi-node K3s clusters inside Docker containers. Live grounding in 2026...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 5.2k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/harvester/harvester" target="_blank" rel="noopener noreferrer">Harvester</a></div>
  <p class="v2-pick-card__desc">Curator Insight showcases Harvester as a modern open-source HCI built on KubeVirt and Longhorn. Live grounding in 2026 confirms Harvester has...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">⭐ 7.4k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/alexellis/k3sup" target="_blank" rel="noopener noreferrer">**k3sup (said &#x27;ketchup&#x27;)**</a></div>
  <p class="v2-pick-card__desc">An utility by Alex Ellis using SSH to provision K3s directly from local machines. It sets up secure, direct API configurations, bridges cluster...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.rancher.com/docs/rancher/v2.x/en" target="_blank" rel="noopener noreferrer">**Rancher 2**</a></div>
  <p class="v2-pick-card__desc">The comprehensive user manual and operational documentation for SUSE Rancher v2.x. This reference is indispensable for understanding cluster...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [**k3sup (said 'ketchup')**](https://github.com/alexellis/k3sup) | Enterprise-Stable | 7.4k | 2026-03 | N/A | An utility by Alex Ellis using SSH to provision K3s directly from local machines. It sets... |
    | [**k3d**](https://github.com/k3d-io/k3d) | De Facto Standard | 6.6k | 2026-11 | MIT | Curator Insight features k3d as an indispensable utility for launching multi-node K3s... |
    | [Harvester](https://github.com/harvester/harvester) | De Facto Standard | 5.2k | 2026-10 | Apache-2.0 | Curator Insight showcases Harvester as a modern open-source HCI built on KubeVirt and... |
    | [**k3OS**](https://github.com/rancher/k3os) | Legacy | 3.5k | 2023-12 | Apache-2.0 | Curator Insight highlights k3OS as a purpose-built operating system designed for K3s. Live... |
    | [github.com/erebe/personal-server: Personal server configuration with k3s' 🌟](https://github.com/erebe/personal-server) | Enterprise-Stable | 3.2k | 2026-10 | N/A | An infrastructure-as-code repository showcasing a highly efficient, custom home-lab or... |
    | [techno-tim/k3s-ansible](https://github.com/timothystewart6/k3s-ansible) | Enterprise-Stable | 3k | 2026-10 | Apache-2.0 | Curator Insight highlights k3s-ansible as a widely adopted playbook for HA K3s deployments.... |
    | [github.com/rancher/fleet](https://github.com/rancher/fleet) | Enterprise-Stable | 1.7k | 2026-10 | Apache-2.0 | Curator Insight presents Fleet as Rancher's GitOps engine for massive scale. Live grounding... |
    | [cnrancher/autok3s](https://github.com/cnrancher/autok3s) | Community-Tool | 938 | 2025-11 | Apache-2.0 | Curator Insight defines autok3s as a lightweight tool to provision and manage K3s clusters... |

<div id="curated-resources" class="v2-resources-start"></div>

## Kubernetes Management

### Multi-cluster Orchestration

  - **(2026)** [==rancher.com==](https://www.rancher.com) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A leading enterprise Kubernetes platform facilitating multi-cluster operations across bare-metal, private, and public clouds. It centralizes cluster provisioning, authentication policies, access control (RBAC), and observability under a unified interface.
### Documentation

  - **(2026)** [****Rancher 2****](https://www.rancher.com/docs/rancher/v2.x/en) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The comprehensive user manual and operational documentation for SUSE Rancher v2.x. This reference is indispensable for understanding cluster recovery plans, API integrations, and networking topology guidelines.
### Infrastructure As Code

  - **(2026)** [github.com/rancherfederal/rke2-aws-tf](https://github.com/ranchergovernment/rke2-aws-tf) <span class='md-tag md-tag--info'>⭐ 93</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A production-ready, highly secure Terraform configuration designed for deploying hardened RKE2 clusters inside AWS environments. Conforms to government security and strict CIS compliance benchmarks.
  - **(2021)** [Bootstrap RKE Kubernetes Cluster in AWS Environment](https://github.com/LukeMwila/bootstrap-rke-cluster-in-aws) <span class='md-tag md-tag--info'>⭐ 19</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An automation playbook demonstrating how to bootstrap highly available Rancher Kubernetes Engine (RKE) clusters in an AWS infrastructure environment using structured Terraform configurations.
### Networking

  - **(2025)** [Rancher CNI Providers 🌟](https://www.rancher.com/docs/rancher/v2.x/en/faq/networking/cni-providers) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Centralized reference for configuring Container Network Interface (CNI) providers within Rancher clusters. Details the networking benefits, security policies, and eBPF routing properties of Canal, Calico, Flannel, and Cilium.
### Product Updates

#### Rancher 2.6

  - **(2021)** [devclass.com: Rancher presents first big release after SUSE acquisition, ups game on hosted cluster provisioning](https://www.devclass.com/containers/2021/09/02/rancher-presents-first-big-release-after-suse-acquisition-ups-game-on-hosted-cluster-provisioning/1627301) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A release overview tracking the launch of Rancher 2.6, the first landmark version following SUSE's acquisition. Highlights the platform's refined user experience and deep public cloud managed-cluster provisioning tools.
  - **(2021)** [suse.com: SUSE Rancher 2.6 delivers interoperability across multi-cloud environments with redesigned user experience, hosted cluster support, and improved security posture](https://www.suse.com/c/intro-rancher-2-6-features) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official SUSE release summary detailing Rancher 2.6's new features. Focuses on improved multi-cloud interoperability, centralized security scanning, and simplified provisioning loops for EKS and GKE engines.
  - **(2020)** [devclass.com: Open sauce - Rancher 2.5 puts new UI forward, gets to continuously delivering](https://www.devclass.com/ci-cd/2020/10/06/open-sauce-rancher-25-puts-new-ui-forward-gets-to-continuously-delivering/1628365) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An archival product review documenting the launch of Rancher 2.5, which redesigned the platform's dashboard UI and introduced automated multi-cluster application delivery powered by Fleet GitOps tools.
  - **(2020)** [thenewstack.io: Rancher 2.5 Sets out to Be the Stock Kubernetes Build for GitOps](https://thenewstack.io/rancher-2-5-sets-out-to-be-the-stock-kubernetes-build-for-gitops) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An editorial evaluating Rancher 2.5's ambition to serve as the unified standard platform for GitOps continuous deployment, scaling from local systems up to millions of edge computing clusters.
### Monitoring and Observability

  - **(2023)** [Monitor Etcd with Prometheus and Grafana using Rancher](https://www.suse.com/c/rancher_blog/monitor-etcd-with-prometheus-and-grafana-using-rancher) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operational runbook explaining how to configure Prometheus and Grafana within SUSE Rancher to audit and visualize etcd status. Evaluates critical etcd parameters including database size, disk synchronization latency, and peer communication health.
  - **(2023)** [rancher.com: Custom alerts using Prometheus queries](https://www.suse.com/c/rancher_blog/custom-alerts-using-prometheus-queries) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operational guide focusing on formulating custom alert conditions using PromQL queries in Rancher. Shows how to integrate metrics with alert systems and route notifications to modern receivers like Slack or PagerDuty.
### Case Studies

  - **(2022)** [rancher.com: Driving Kubernetes Adoption in Finance with Rancher](https://www.suse.com/c/rancher_blog/driving-kubernetes-adoption-in-finance-with-rancher) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep dive case study exploring how banking and financial institutions adopt Rancher to support strict compliance requirements, air-gapped security deployments, and centralized multi-tenant access control.
### Education

  - **(2020)** [Rancher Labs launches free training course to meet surging demand for Kubernetes skills](https://www.computing.co.uk/news/4015423/rancher-labs-launches-free-training-course-meet-surging-demand-kubernetes) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — News coverage highlighting Rancher Labs' release of free structural training academies designed to meet surging market demands for cloud-native orchestration and DevSecOps tooling expertise.
### Hyperconverged Infrastructure

  - **(2022)** [zdnet.com: SUSE Harvester: Deploying virtual machines with Kubernetes](https://www.zdnet.com/article/suse-harvester-deploying-virtual-machines-with-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — A technical assessment of SUSE Harvester, a modern hyperconverged infrastructure (HCI) solution built natively on Kubernetes components (using KubeVirt and Longhorn) to run virtual machines and containers simultaneously.
### Industry History

  - **(2020)** [zdnet.com: Rancher Labs closes $40M funding round to "run Kubernetes everywhere"](https://www.zdnet.com/article/rancher-labs-closes-40m-funding-round-to-run-kubernetes-everywhere) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Historical coverage of Rancher Labs' $40 million Series D funding round in 2020. This pivotal event accelerated global enterprise Kubernetes adoption and set the stage for its acquisition by SUSE.
### Introduction

  - **(2021)** [dzone: Getting Started With Rancher 🌟](https://dzone.com/refcardz/getting-started-with-rancher) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A quick-start Refcard outlining basic SUSE Rancher setup mechanisms, underlying architecture, CNI options, and step-by-step guidance on initial multi-cluster configuration.
### Multi-tenancy

  - **(2023)** [suse.com: My First Impressions with SUSE Rancher Kubernetes Projects](https://www.suse.com/c/rancher_blog/my-first-impressions-with-suse-rancher-kubernetes-projects) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An exploration of SUSE Rancher's 'Projects' abstraction layer. It explains how Projects group namespaces together, enabling administrative actions, security compliance, and centralized RBAC limits across microservices.
## Edge and Iot

### Lightweight Kubernetes

  - **(2026)** [==**k3s**==](https://k3s.io) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A highly popular, fully compliant, lightweight Kubernetes distribution designed specifically for Edge, IoT, and DevSecOps CI pipelines. Packaged as a single binary, it replaces heavy etcd processes with flexible database options.
  - **(2023)** [K8s vs k3s](https://www.civo.com/blog/k8s-vs-k3s) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — An architectural breakdown comparing upstream K8s clusters to lightweight K3s deployments. Evaluates memory overhead, structural dependency removals, and optimal use cases for edge architectures.
### Cluster Provisioning

  - **(2026)** [****k3sup (said 'ketchup')****](https://github.com/alexellis/k3sup) <span class='md-tag md-tag--info'>⭐ 7.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-03-05'>🟢 2026-03</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An utility by Alex Ellis using SSH to provision K3s directly from local machines. It sets up secure, direct API configurations, bridges cluster nodes instantly, and configures target servers for operational readiness.
  - **(2024)** [k3s_hetzner](https://gitlab.com/k3s_hetzner/k3s_hetzner) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — A highly optimized Terraform and shell module to quickly provision high-availability, low-cost K3s clusters on Hetzner Cloud virtual infrastructure, including private network bridging.
  - **(2022)** [clanktron/k3s-ansible](https://github.com/clanktron/k3s-ansible) <span class='md-tag md-tag--info'>⭐ 36</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A robust, multi-node Ansible playbook developed to cleanly orchestrate K3s setups, handle system dependencies, bind node components, and extract active kubeconfigs automatically.
  - **(2021)** [tinyzimmer/k3p](https://github.com/tinyzimmer/k3p) <span class='md-tag md-tag--info'>⭐ 13</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A lightweight community helper tool designed to easily spin up and destroy transient K3s test structures inside local engineering environments or automated CI pipelines.
### Bare Metal

#### Home Lab

  - **(2020)** [blog.nootch.net: Kubernetes at Home With K3s](https://blog.nootch.net/post/kubernetes-at-home-with-k3s) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A personal home-lab engineering log detailing bare-metal K3s installation, storage mounting strategies, and managing multi-tenant microservices on budget-friendly consumer hardware.
  - **(2022)** [github.com/erebe/personal-server: Personal server configuration with k3s' 🌟](https://github.com/erebe/personal-server) <span class='md-tag md-tag--info'>⭐ 3.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An infrastructure-as-code repository showcasing a highly efficient, custom home-lab or personal server automation template utilizing K3s and declarative configurations.
  - **(2020)** [blog.alexellis.io: Bare-metal Kubernetes with K3s](https://blog.alexellis.io/bare-metal-kubernetes-with-k3s) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A foundational tutorial by Alex Ellis on provisioning fully compliant bare-metal Kubernetes nodes on physical hardware using K3s, metalLB, and generic local network environments.
### Architecture Patterns

#### Edge Data Store

  - **(2021)** [thenewstack.io: How K3s, Portworx, and Calico Can Serve as a Foundation of Cloud Native Edge Infrastructure](https://thenewstack.io/how-k3s-portworx-and-calico-can-serve-as-a-foundation-of-cloud-native-edge-infrastructure) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A systems design blueprint exploring how to combine the lightweight footprint of K3s with Calico's secure CNI network policies and Portworx's persistent distributed block storage at the edge.
  - **(2021)** [thenewstack.io: Tutorial - Configure Cloud Native Edge Infrastructure with K3s, Calico, Portworx](https://thenewstack.io/tutorial-configure-cloud-native-edge-infrastructure-with-k3s-calico-portworx) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — A step-by-step tutorial configuring a complete edge topology. Leverages K3s orchestration, Calico eBPF-driven networking policies, and resilient Portworx data storage systems.
### Application Lifecycle

  - **(2022)** [Keptn Control Plane on k3s](https://github.com/keptn-sandbox/keptn-on-k3s) <span class='md-tag md-tag--info'>⭐ 29</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A sandbox project demonstrating how to host Keptn's automated cloud-native application delivery and lifecycle control plane directly on a highly efficient K3s edge engine.
### CICD

  - **(2021)** [k3s-gitlab](https://github.com/apk8s/k3s-gitlab) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An automation repository dedicated to bootstrapping a local K3s runtime optimized for orchestrating GitLab CI runners, streamlining testing of containerized microservices.
### Hardware

  - **(2021)** [dev.to/dashaun: K3s on Raspberry Pi and ClusterHat](https://dev.to/dashaun/k3s-on-raspberry-pi-and-clusterhat-m6k) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An exploration of setting up K3s clusters on clustered Raspberry Pi physical hardware boards, examining ARM-based architecture performance and low-power microservice hosting loops.
### High Availability

  - **(2021)** [gabrieltanner.org: Setting up a HA Kubernetes cluster using K3S](https://gabrieltanner.org/blog/ha-kubernetes-cluster-using-k3s) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical tutorial demonstrating how to install high-availability K3s clusters by leveraging external SQL databases (like PostgreSQL) to store states as an alternative to etcd.
### Infrastructure As Code (1)

  - **(2023)** [github.com/aws-samples/cdk-k3s-cluster 🌟](https://github.com/aws-samples/aws-cdk-for-k3scluster) <span class='md-tag md-tag--info'>⭐ 61</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An AWS Cloud Development Kit (CDK) resource package that constructs complete K3s virtual machine clusters on EC2, offering a highly economical alternative to managed AWS EKS services.
### Introduction (1)

  - **(2020)** [dev.to: All about k3s - Lightweight Kubernetes 🌟](https://dev.to/abhinavd26/all-about-k3s-lightweight-kubernetes-3ell) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A basic primer reviewing K3s' lightweight design principles, highlighting how removing non-essential drivers allows it to run smoothly on minimal RAM configurations.
### Security

  - **(2021)** [sysdig.com: K3s + Sysdig: Deploying and securing your cluster… in less than 8 minutes! 🌟](https://www.sysdig.com/blog/k3s-sysdig-falco) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — A technical runtime safety guide showcasing integration of Sysdig monitoring agents and CNCF Falco threat detection engines inside light K3s edge frameworks.
## Local Development

### Kubernetes Environments

  - **(2025)** [==**k3d**==](https://github.com/k3d-io/k3d) <span class='md-tag md-tag--info'>⭐ 6.6k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-02'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Curator Insight features k3d as an indispensable utility for launching multi-node K3s clusters inside Docker containers. Live grounding in 2026 affirms k3d remains the leading choice for local multi-node Kubernetes orchestration, integration testing, and local CI/CD pipelines due to its rapid spin-up speeds and minimal resource footprint.
  - **(2021)** [dev.to/iamunnip: Building a local Kubernetes cluster using k3d](https://dev.to/iamunnip/building-a-local-kubernetes-cluster-using-k3d-2p3d)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight provides a basic building block tutorial for local k3d clusters. Live grounding in 2026 confirms this guide is an excellent entry-level resource for developer onboarding, offering step-by-step instructions on setting up multi-node environments and local load balancers.
### Container Runtimes

  - **(2026)** [**rancherdesktop.io**](https://rancherdesktop.io) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An open-source desktop application bringing Kubernetes and container management to macOS, Windows, and Linux. Built on K3s and nerdctl, it serves as a robust local developer alternative to commercial virtualization solutions.
### Gitops

  - **(2021)** [github.com/gruberdev/local-gitops: Local Gitops 🌟](https://github.com/gruberdev/local-gitops) <span class='md-tag md-tag--info'>⭐ 120</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A lightweight developer tool simulating local GitOps loops inside isolated testing frameworks. Ideal for testing Kubernetes state declarations on personal development hardware.
### Product Updates (1)

  - **(2022)** [suse.com: Rancher Desktop 1.0.0 Has Arrived](https://www.suse.com/c/rancher_blog/rancher-desktop-1-0-0-has-arrived) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official product launch overview of Rancher Desktop 1.0.0. Explains its technical ability to dynamically toggle Kubernetes API versions and switch runtimes easily between containerd and dockerd.
### Tooling

  - **(2022)** [blog.getambassador.io: Best Tools for Kubernetes Local Development: A Comprehensive Guide](https://blog.getambassador.io/best-tools-for-kubernetes-local-development-a-comprehensive-guide-3577d351d31e) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comparative market review assessing local Kubernetes developer pipelines including Minikube, Kind, and K3s. Highlights developer speed, local resources consumption, and production parity.
## Platform Engineering

  - **(2025)** [==Harvester==](https://github.com/harvester/harvester) <span class='md-tag md-tag--info'>⭐ 5.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-31'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Curator Insight showcases Harvester as a modern open-source HCI built on KubeVirt and Longhorn. Live grounding in 2026 confirms Harvester has fully matured into an enterprise-stable alternative to VMware ESXi, enabling seamless co-habitation of VM and container environments under unified Kubernetes control planes.
## Edge Computing

### Kubernetes Orchestration

  - **(2024)** [**techno-tim/k3s-ansible**](https://github.com/timothystewart6/k3s-ansible) <span class='md-tag md-tag--info'>⭐ 3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Curator Insight highlights k3s-ansible as a widely adopted playbook for HA K3s deployments. Live grounding in 2026 shows that while still highly useful for bare-metal home labs and edge clusters, active maintainer shifts require users to cross-verify configuration options against newer Ansible collections. It remains a reliable solution for provisioning multi-master etcd setups and edge nodes.
### Operating Systems

#### Archived Projects

  - **(2022)** [****k3OS****](https://github.com/rancher/k3os) <span class='md-tag md-tag--info'>⭐ 3.5k</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-12-08'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Curator Insight highlights k3OS as a purpose-built operating system designed for K3s. Live engineering truth in 2026 confirms k3OS has been officially archived by Rancher. Platform engineers seeking an active declarative OS for container workloads have transitioned to alternatives like Talos Linux or MicroOS.
  - **(2020)** [**K3OS Value Add**](https://www.youtube.com/watch?v=2LNxGVS81mE) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/2LNxGVS81mE' data-yt-raw='https://www.youtube.com/watch?v=2LNxGVS81mE' data-yt-short='0' data-yt-title='**K3OS Value Add**'>▶ Watch</button>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Curator Insight details the conceptual value add of k3OS. Live grounding in 2026 reviews this video for historical context on single-purpose OS design, emphasizing immutable infrastructure patterns that have now matured into modern OS initiatives.
### Kubernetes Provisioning

  - **(2023)** [cnrancher/autok3s](https://github.com/cnrancher/autok3s) <span class='md-tag md-tag--info'>⭐ 938</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-11-25'>🟢 2025-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight defines autok3s as a lightweight tool to provision and manage K3s clusters across various cloud providers. Live engineering truth in 2026 notes that its development has stabilized, functioning well for localized multi-cloud rapid prototyping. It provides an API and a CLI wrapper to simplify provisioning on AWS, Alibaba, and Tencent Cloud.
## Enterprise Infrastructure

  - **(2025)** [**github.com/rancher/fleet**](https://github.com/rancher/fleet) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-24'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Curator Insight presents Fleet as Rancher's GitOps engine for massive scale. Live grounding in 2026 verifies Fleet remains highly enterprise-stable, powering large-scale multi-cluster deployments across thousands of distributed edge devices by optimizing resource footprints compared to traditional GitOps operators.
## Rancher Enterprise Management For Kubernetes

  - [Faster Kubernetes Development with Rancher, DevSpace and Loft](https://www.suse.com/c/rancher_blog/faster-kubernetes-development-with-rancher-devspace-and-loft)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Faster Kubernetes Development with Rancher, DevSpace and Loft covering Rancher Enterprise management for Kubernetes in Rancher (suse.com).
  - [Multi-Cluster Vulnerability Scanning with Alcide and Rancher](https://www.suse.com/c/rancher_blog/multi-cluster-vulnerability-scanning-with-alcide-and-rancher)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Multi-Cluster Vulnerability Scanning with Alcide and Rancher covering Rancher Enterprise management for Kubernetes in Rancher (suse.com).
  - [rancher.com: Rancher 2.5 Delivers On "Computing Everywhere" Strategy](https://www.suse.com/c/rancher_blog/rancher-2-5-delivers-on-computing-everywhere-strategy)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher.com: Rancher 2.5 Delivers On "Computing Everywhere" Strategy covering Rancher Enterprise management for Kubernetes in Rancher (suse.com).
  - [rancher: Speed Up Development with Automated Kubernetes Deployments](https://www.suse.com/c/rancher_blog/speed-up-development-with-automated-kubernetes-deployments)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher: Speed Up Development with Automated Kubernetes Deployments covering Rancher Enterprise management for Kubernetes in Rancher (suse.com).
## K3S

  - [rancher.com: Set up K3s in High Availability using k3d](https://www.suse.com/c/rancher_blog/set-up-k3s-in-high-availability-using-k3d)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher.com: Set up K3s in High Availability using k3d covering K3S in Rancher (suse.com).
  - [rancher.com: Set up Your K3s Cluster for High Availability](https://www.suse.com/c/rancher_blog/set-up-your-k3s-cluster-for-high-availability-on-digitalocean)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher.com: Set up Your K3s Cluster for High Availability covering K3S in Rancher (suse.com).
  - [Upgrade Your K3s Clusters Smoothly in Rancher 2.4](https://www.suse.com/c/rancher_blog/upgrade-your-k3s-clusters-smoothly-in-rancher-2-4)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Upgrade Your K3s Clusters Smoothly in Rancher 2.4 covering K3S in Rancher (suse.com).
## K3D

  - [itnext.io: Kubernetes + Rancher Cluster Manager 2.6 on your macOS laptop with k3d/k3s in 5 min](https://itnext.io/kubernetes-rancher-cluster-manager-2-6-on-your-macos-laptop-with-k3d-k3s-in-5-min-8acdb94f3376) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes + Rancher Cluster Manager 2.6 on your macOS laptop with k3d/k3s in 5 min covering K3D in Rancher (itnext.io).
  - [cncf.io: Introduction to k3d: Run K3s in Docker](https://www.cncf.io/blog/2021/03/16/introduction-to-k3d-run-k3s-in-docker)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Introduction to k3d: Run K3s in Docker covering K3D in Rancher (cncf.io).
## Rancher Fleet To Manage Multiple Kubernetes Clusters

  - [itnext.io: Fleet Management of Kubernetes Clusters at Scale — Rancher’s Fleet](https://itnext.io/fleet-management-of-kubernetes-clusters-at-scale-ranchers-fleet-de161cc52325) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Fleet Management of Kubernetes Clusters at Scale — Rancher’s Fleet covering Rancher Fleet to manage multiple kubernetes clusters in Rancher (itnext.io).
  - [**Fleet** Management for kubernetes](https://www.suse.com/c/rancher_blog/fleet-management-for-kubernetes-is-here)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for **Fleet** Management for kubernetes covering Rancher Fleet to manage multiple kubernetes clusters in Rancher (suse.com).
## CICD (1)

  - **(2020)** [Deploy a Rancher Cluster with GitLab CI and Terraform](https://www.suse.com/c/rancher_blog/deploy-a-rancher-cluster-with-gitlab-ci-and-terraform) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Step-by-step automation blueprint demonstrating how to provision and orchestrate Rancher multi-cluster control planes. Harnesses Terraform to scale target virtual machines and GitLab CI to deploy and maintain management-plane state configurations.
## Cloud Native

  - **(2022)** [aws-quickstart.github.io: Rancher on the AWS Cloud. Quick Start Reference Deployment](https://aws-quickstart.github.io/quickstart-eks-rancher) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official AWS Quick Start reference guide for standing up Rancher on AWS. This architecture installs Rancher on an Amazon EKS cluster, giving enterprise operations teams a unified interface to govern multiple downstream clusters, enforce unified RBAC models, and manage complex multi-tenant environments.
## Container Engines

  - **(2021)** [K3C](https://github.com/rancher/k3c) <span class='md-tag md-tag--info'>⭐ 562</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Curator Insight features K3C as a classic lightweight container engine. Live grounding in 2026 confirms that K3C is an archived repository, serving primarily as an intellectual precursor to container daemon simplification and modular containerd patterns.
## Hosted Rancher

  - [Announcing **Hosted Rancher** with Rancher 2.4 🌟](https://www.suse.com/c/rancher_blog/announcing-hosted-rancher-with-rancher-2-4)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Announcing **Hosted Rancher** with Rancher 2.4 🌟 covering Hosted Rancher in Rancher (suse.com).
## Infrastructure

  - **(2024)** [RKE2 Standalone Disaster Recovery Guide](https://support.tools/post/rke2-standalone-disaster-recovery) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Critical disaster recovery operational manual targeting RKE2 standalone clusters. Focuses on backup restoration, etcd snapshot recovery, and certificate rotation when cluster management planes fail.
## K3S In Public Clouds

  - [Run Rancher 2.4 in Azure with K3s and MySQL](https://www.suse.com/c/rancher_blog/run-rancher-2-4-in-azure-with-k3s-and-mysql)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Run Rancher 2.4 in Azure with K3s and MySQL covering K3S in Public Clouds in Rancher (suse.com).
## Rancher 2 RKE

  - [**Rancher 2 RKE**](https://www.rancher.com/products/secure-kubernetes-distribution)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for **Rancher 2 RKE** covering Rancher 2 RKE in Rancher (rancher.com).
## Rancher On Microsoft Azure

  - [rancher.com/blog: Deploy Kubernetes Clusters on Microsoft Azure with Rancher](https://www.suse.com/c/rancher_blog/deploy-kubernetes-clusters-on-microsoft-azure-with-rancher)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher.com/blog: Deploy Kubernetes Clusters on Microsoft Azure with Rancher covering Rancher on Microsoft Azure in Rancher (suse.com).
## Rancher RKE On Vsphere

  - [rancher.com/blog: Stateful Kubernetes Workloads on vSphere with RKE](https://www.suse.com/c/rancher_blog/stateful-kubernetes-workloads-on-vsphere-with-rke)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for rancher.com/blog: Stateful Kubernetes Workloads on vSphere with RKE covering Rancher RKE on vSphere in Rancher (suse.com).

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md) | [Demos](./demos.md)

