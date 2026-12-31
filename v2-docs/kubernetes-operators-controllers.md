---
type: curation-hub
okf_version: "0.3"
name: "Kubernetes Operators and Controllers"
dimension: "The Container Stack"
resource_count: 140
fresh_2025_2026_count: 70
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-operators-controllers.md"
description: "Top Kubernetes Operators & Controllers resources for 2026, AI-ranked: Cluster Addons, Bare Metal Operator and more — curated Cloud Native tools, guides and."
search:
  boost: 2
---
# Kubernetes Operators and Controllers

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>140</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>70</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>3</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-vs-hosted-control-planes">📐 3 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 140 Links ↓</a><a class="v2-intel-v1" href="/v1/kubernetes-operators-controllers/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: Cluster API Infrastructure Providers — Dedicated Cloud and Bare-Metal vs. Hosted Control Planes

!!! info "Official SIG Cluster Lifecycle Multi-Cluster Automation Across Public Cloud, Metal3 Bare Metal and Hosted KaaS"
    **[Kubernetes Cluster API (`CAPI`)](https://cluster-api.sigs.k8s.io/)** turns cluster provisioning, Kubernetes upgrades, and node self-healing into declarative YAML reconciled by a management cluster (`Cluster`, `ClusterClass`, `MachineDeployment`, `MachineHealthCheck` across the `v1beta2` contract). Teams choose between **Dedicated Cloud and Bare-Metal Infrastructure Providers** (**preferred production default** for strict fault-domain isolation) and **Hosted Control Planes paired with Virtualized KaaS Providers** (`Kamaji` + `CAPK` or `KubeSwift CAPI`) for high-density internal Kubernetes-as-a-Service (`KaaS`).

### Dedicated Cloud and Bare-Metal CAPI Providers (`CAPA`, `CAPZ`, `CAPG`, `Metal3`, `CAPV`)

> **Status: Official Kubernetes SIG Cluster Lifecycle &amp; [Metal3 (CNCF Incubating)](https://www.cncf.io/projects/metal3-io/) · Preferred Enterprise Standard.** Provisions dedicated HA control-plane machines and worker pools per workload cluster with zero shared control-plane blast radius.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">CAPI v1beta2 · CAPA (AWS) · CAPZ (Azure) · CAPG (GCP) · Metal3 Bare Metal · CAPV / CAPO / CAPH</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![Cluster API Dedicated Cloud and Bare-Metal Providers Architecture by Nubenetes](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-image width="1600" height="1120" }](images/nubenetes_capi_dedicated_providers.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: Cluster API Dedicated Providers" }

  </div>
</div>

- **Hyperscaler Native Infrastructure &amp; Managed Control Planes**: **[`CAPA`](https://cluster-api-aws.sigs.k8s.io/)** (AWS EC2 / EKS), **[`CAPZ`](https://capz.sigs.k8s.io/)** (Azure VMs / AKS), and **[`CAPG`](https://github.com/kubernetes-sigs/cluster-api-provider-gcp)** (GCP GCE / GKE) automate VPCs, load balancers, IAM, and immutable node rollouts from one unified API.
- **Physical Bare Metal (`Metal3` / `CAPM3`)**: **[Metal3](https://metal3.io/)** (CNCF Incubating) represents physical servers as `BareMetalHost` CRDs driven by Ironic IPMI/Redfish power control, BIOS/RAID configuration, and PXE/image provisioning with zero hypervisor overhead.
- **Private &amp; Sovereign Clouds**: **[`CAPV`](https://github.com/kubernetes-sigs/cluster-api-provider-vsphere)** (VMware vSphere), OpenStack (`CAPO`), Hetzner (`CAPH`), and Proxmox (`CAPMOX`) power EU sovereign data centers and cloud-exit portability.

### Hosted Control Planes and Virtualized KaaS (`Kamaji`, `CAPK`, `KubeSwift CAPI`)

> **Status: Control-Plane-as-Pods FinOps Architecture.** Combines **[Kamaji](https://kamaji.clastix.io/)** (`KamajiControlPlane`) with virtualized worker infrastructure drivers (**[`CAPK`](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** on CNCF Graduated KubeVirt or **[`cluster-api-provider-kubeswift`](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)**) to eliminate 3 control-plane VMs per tenant cluster.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Hosted KaaS · Kamaji Control-Plane-as-Pods · CAPK (KubeVirt VMs) · KubeSwift CAPI + Tenant CSI</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![Cluster API Hosted Control Planes and Virtualized KaaS Architecture (Kamaji, CAPK and KubeSwift) by Nubenetes](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-image width="1600" height="1120" }](images/nubenetes_capi_hosted_virtual_providers.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: Hosted Control Planes and Virtualized KaaS" }

  </div>
</div>

- **`Kamaji` Control-Plane-as-Pods**: Runs each tenant `kube-apiserver`, `kube-controller-manager`, and `kube-scheduler` as lightweight Pods inside the management cluster backed by a shared HA datastore (`etcd`, PostgreSQL, or MySQL), cutting `60–75%` of control-plane compute overhead.
- **VM-Isolated Tenant Workers (`CAPK` &amp; `KubeSwift CAPI`)**: Pair hosted control planes with **[`CAPK`](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** (preferred CNCF Graduated QEMU/KVM boundaries) or **[KubeSwift CAPI](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)** + its **Tenant CSI Driver** so inner tenant clusters provision dynamic host volumes safely.

```yaml
apiVersion: cluster.x-k8s.io/v1beta2
kind: Cluster
metadata:
  name: prod-eu-west-01
spec:
  topology:
    class: enterprise-k8s-v138
    version: v1.38.0
    controlPlane:
      replicas: 3 # Dedicated HA control plane (or swap to KamajiControlPlane for KaaS density)
    workers:
      machineDeployments:
        - class: default-worker
          name: md-0
          replicas: 6
```

## Architectural Blueprint: Cluster API Provider Comparison — Dedicated Multi-Cloud and Bare-Metal vs. Hosted KaaS

!!! info "Selection Rule: Dedicated SIG CAPI for Isolated Enterprise Production; Hosted CPs (Kamaji + CAPK/KubeSwift) for Dense Multi-Tenant KaaS"
    Default to **Dedicated SIG Cluster API providers** (`CAPA`, `CAPZ`, `CAPG`, `Metal3`, `CAPV`) for Tier-1 production workloads needing strict shared-nothing etcd isolation, direct hardware NICs/NVMe, or cloud managed control planes. Adopt **Kamaji + Virtualized Workers** (`CAPK` / `KubeSwift CAPI`) when platform teams operate dozens or hundreds of conformant tenant Kubernetes clusters and must eliminate 3 dedicated control-plane VMs per cluster.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">CAPI Comparison · Dedicated Cloud / Bare-Metal vs. Hosted Control Planes (Kamaji + CAPK / KubeSwift)</span>

[🔍 Open Full-Page Comparison Diagram ↗](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![Cluster API Providers Comparison — Dedicated Cloud and Bare-Metal vs. Hosted Control Planes by Nubenetes](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-image width="1600" height="1120" }](images/nubenetes_capi_providers_comparison.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page comparison diagram: Cluster API Providers" }

  </div>
</div>

### Head-to-Head Cluster API Provider Comparison Matrix

| Dimension | Dedicated SIG CAPI (`CAPA` / `CAPZ` / `CAPG` / `Metal3`) | Hosted CPs and Virtual KaaS (`Kamaji` + `CAPK` / `KubeSwift`) |
| :--- | :--- | :--- |
| **Governance and Maturity** | **Kubernetes SIG Cluster Lifecycle** (`v1beta2`) + **[Metal3 (CNCF Incubating)](https://www.cncf.io/projects/metal3-io/)**. | `Kamaji` OSS + **[CAPK (CNCF Graduated KubeVirt)](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** or pre-1.0 KubeSwift CAPI. |
| **Control-Plane Footprint** | `3x` dedicated control-plane VMs or bare-metal servers (or EKS/AKS/GKE control plane). | **Control-Plane-as-Pods** on shared HA datastore (`60–75%` lower CP compute cost). |
| **Fault-Domain Blast Radius** | **Shared nothing** — each cluster keeps an independent etcd quorum and control plane. | **Shared management cluster** — requires multi-AZ Tier-0 management HA &amp; backups. |
| **Provisioning Speed** | `4–15` minutes (cloud VPC/LB/VM or bare-metal PXE imaging + etcd init). | **Sub-minute control-plane API readiness** plus fast VM worker attachment. |
| **Bare-Metal and Sovereign Fit** | Direct IPMI/Redfish bare metal via **`Metal3`**, OpenStack, vSphere &amp; Hetzner. | Slices bare-metal hosts into isolated multi-tenant Kubernetes clusters safely. |
| **Multi-Tenant KaaS Density** | Low-to-medium (`5–50` core enterprise clusters). | **Very high** (hundreds of tenant clusters, ephemeral CI clusters, IDP portals). |
| **Upgrades and Remediation** | Rolling `KubeadmControlPlane` VM replacement + `MachineHealthCheck`. | Fast Pod Deployment control-plane rollouts + VM worker replacement. |
| **Storage and CNI Integration** | Direct cloud EBS/Disk CSI, Ceph bare-metal NVMe, and native SR-IOV/CNI. | KubeVirt CSI passthrough or KubeSwift **Tenant CSI Driver** isolating host credentials. |
| **Recommended Production Role** | **Preferred Default** for production enterprise fleets, telco, and bare metal. | **Best for Dense KaaS** internal developer platforms and cost-optimized control planes. |

### Official Documentation and References

- **[Kubernetes Cluster API Book](https://cluster-api.sigs.k8s.io/)** &amp; **[`kubernetes-sigs/cluster-api`](https://github.com/kubernetes-sigs/cluster-api)** — Official Cluster API architecture, `ClusterClass`, and `v1beta2` contract documentation.
- **[CAPA (AWS)](https://cluster-api-aws.sigs.k8s.io/)** · **[`CAPA` Repo](https://github.com/kubernetes-sigs/cluster-api-provider-aws)** · **[CAPZ (Azure)](https://capz.sigs.k8s.io/)** · **[`CAPZ` Repo](https://github.com/kubernetes-sigs/cluster-api-provider-azure)** · **[`CAPG` (GCP) Repo](https://github.com/kubernetes-sigs/cluster-api-provider-gcp)** · **[`CAPV` (vSphere) Repo](https://github.com/kubernetes-sigs/cluster-api-provider-vsphere)** — Official hyperscaler and vSphere CAPI providers.
- **[Metal³ Documentation](https://metal3.io/)** · **[CNCF Metal³ Project](https://www.cncf.io/projects/metal3-io/)** · **[`cluster-api-provider-metal3`](https://github.com/metal3-io/cluster-api-provider-metal3)** — CNCF Incubating bare-metal CAPI provisioning via Ironic.
- **[Kamaji Documentation](https://kamaji.clastix.io/)** &amp; **[`cluster-api-control-plane-provider-kamaji`](https://github.com/clastix/cluster-api-control-plane-provider-kamaji)** — Control-Plane-as-Pods provider for high-density Kubernetes-as-a-Service.
- **[Cluster API Provider KubeVirt (`CAPK`)](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** &amp; **[Cluster API Provider KubeSwift](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)** — Virtualized VM worker infrastructure providers for K8s-on-K8s.

## Architectural Blueprint: Kubernetes Multi-Tenancy and Hosted Control Planes (Capsule vs. vCluster vs. Kamaji and HyperShift)

!!! info "Choose the Strictest Tenant Boundary You Actually Need — Shared Namespaces (`Capsule`), Virtual APIs (`vCluster`), or Hosted Control Planes (`Kamaji` / `HyperShift`)"
    Not every multi-tenant problem justifies managing full dedicated control-plane VMs per team. Compare **[Capsule (`CNCF Sandbox`)](https://projectcapsule.dev/)** (shared-cluster namespace tenant groups with zero extra control planes), **[vCluster](https://www.vcluster.com/docs/)** (lightweight virtual API servers synced onto host namespaces for independent CRDs and fast CI previews), and **Hosted Control Planes** via **[Kamaji (`clastix/kamaji`)](https://github.com/clastix/kamaji)** ([Docs](https://kamaji.clastix.io/)) or **[HyperShift](https://hypershift-docs.netlify.app/)** (`Control-Plane-as-Pods` backed by separate worker clusters and `60–75%` lower CP compute cost).

| Architectural Dimension | Capsule (`CNCF Sandbox`) | vCluster (`Virtual K8s-on-K8s`) | Kamaji &amp; HyperShift (`Hosted Control Planes`) |
| :--- | :--- | :--- | :--- |
| **Control-Plane Isolation** | Single shared cluster API &amp; `etcd` | Dedicated virtual API + SQLite/etcd per tenant namespace | Dedicated `kube-apiserver`, CM &amp; scheduler **Pods** in Tier-0 Mgmt cluster |
| **Worker &amp; Kernel Isolation** | Shared host nodes (separated by NetPol + Quotas) | Shared host nodes by default (optional node selector isolation) | **Full physical/VM worker isolation** via CAPI (`Metal3`, `CAPK`, `BYOH`) |
| **Custom CRDs &amp; K8s Version Skew** | Restricted (shared cluster-scoped CRDs &amp; one K8s version) | **Independent CRDs &amp; API versions** per virtual cluster | **Full independent CRDs, CNIs, K8s minor versions &amp; kernel tuning** |
| **Control-Plane Overhead** | ~`0` extra pods | `1–3` lightweight pods (`~150–400 MB` RAM) | Small Pod deployment backed by shared multi-tenant datastore (`60–75%` vs. 3x VMs) |
| **Production Sweet Spot** | Internal enterprise app squads sharing managed EKS/AKS/GKE | Self-service dev sandboxes, ephemeral PR previews, CRD testing | Sovereign/bare-metal `KaaS`, multi-tenant Platform Engineering, OpenShift HCP |

```yaml
apiVersion: kamaji.clastix.io/v1alpha1
kind: TenantControlPlane
metadata:
  name: tenant-eu-sovereign-01
  namespace: kamaji-tenants
spec:
  controlPlane:
    deployment:
      replicas: 2
    service:
      serviceType: LoadBalancer
  kubernetes:
    version: "v1.34.0"
    kubelet:
      cgroupfs: systemd
  networkProfile:
    podCidr: 10.244.0.0/16
    serviceCidr: 10.96.0.0/12
  addons:
    coreDNS: {}
    kubeProxy: {}
    konnectivity:
      server:
        port: 8132
```

*What to Notice:* **Never expose cluster-wide host `etcd` or shared nodes to untrusted workloads** under soft namespace tenancy; isolate tenant datastores and `APIServer` request rates carefully on **Kamaji / HyperShift** Tier-0 management clusters so one noisy tenant's list/watch storm never degrades sibling control planes.

### Multi-Tenancy and Hosted Control Plane References

- **[Kamaji GitHub (`clastix/kamaji`)](https://github.com/clastix/kamaji)** &amp; **[Kamaji Docs](https://kamaji.clastix.io/)** — Production-grade Control-Plane-as-Pods operator for Cluster API &amp; KaaS.
- **[Project Capsule Documentation](https://projectcapsule.dev/)** — CNCF Sandbox multi-tenancy policy operator using `Tenant` CRDs.
- **[vCluster Documentation](https://www.vcluster.com/docs/)** — Virtual Kubernetes clusters running inside host namespaces.
- **[HyperShift Documentation](https://hypershift-docs.netlify.app/)** &amp; **[Gardener Docs](https://gardener.cloud/docs/)** — Enterprise Hosted Control Plane architectures for OpenShift and multi-cloud KaaS.

<center markdown="1">

[![Kubernetes Multi-Tenancy and Hosted Control Planes: Capsule vs. vCluster vs. Kamaji and HyperShift by Nubenetes](/images/nubenetes_k8s_multitenancy_kamaji_vcluster_capsule.svg){: width="1600" height="1120" }](/images/nubenetes_k8s_multitenancy_kamaji_vcluster_capsule.svg)

</center>

*Cross-Linked Hubs: [VM Orchestration on Kubernetes (KubeVirt vs. KubeSwift)](kubernetes-on-premise.md#architectural-blueprint-vm-orchestration-on-kubernetes-kubevirt-cncf-graduated-and-kubeswift-cloud-hypervisor) · [Container Storage on Kubernetes (Rook-Ceph vs. Longhorn)](kubernetes-storage.md#architectural-blueprint-container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating) · [European Sovereign Cloud IaC Maturity](eu-cloud-iac-maturity.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 2.1k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/clastix/kamaji" target="_blank" rel="noopener noreferrer">clastix/kamaji: Build and operate Kubernetes at scale with Control-Plane-as-Pods</a></div>
  <p class="v2-pick-card__desc">Kamaji turns any Kubernetes management cluster into a high-density Kubernetes-as-a-Service (KaaS) control plane factory by running each tenant...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 832 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/gianlucam76/k8s-cleaner" target="_blank" rel="noopener noreferrer">github.com/gianlucam76/k8s-cleaner 🌟</a></div>
  <p class="v2-pick-card__desc">A dynamic garbage-collection engine built to maintain clean, clutter-free cluster environments. By looking up orphaned, obsolete, or outdated...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 9.4k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubernetes-sigs/kubebuilder" target="_blank" rel="noopener noreferrer">kubernetes-sigs/kubebuilder</a></div>
  <p class="v2-pick-card__desc">Kubebuilder is the industry-standard developer framework for generating custom Kubernetes APIs and controllers. Leveraging structured scaffolding,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 3.5k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubernetes/sample-controller" target="_blank" rel="noopener noreferrer">kubernetes/sample-controller</a></div>
  <p class="v2-pick-card__desc">The canonical sample controller repository managed by the Kubernetes API machinery SIG. It serves as the official, direct architectural blueprint...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 3.8k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/NVIDIA/k8s-device-plugin" target="_blank" rel="noopener noreferrer">NVIDIA/k8s-device-plugin: NVIDIA device plugin for Kubernetes</a></div>
  <p class="v2-pick-card__desc">This specialized DaemonSet exposes physical GPU properties to the local kubelet node manager. Operating as the essential link for...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 401 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/scylladb/scylla-operator" target="_blank" rel="noopener noreferrer">scylladb/scylla-operator</a></div>
  <p class="v2-pick-card__desc">The ScyllaDB Operator streamlines deployment and maintenance tasks of high-performance Scylla clusters in-container. It takes care of complex...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [feat(ui): Add AppSet to Application Resource Tree in Argo CD](https://github.com/argoproj/argo-cd/pull/26601) | De Facto Standard | 23k | 2026-06 | Apache-2.0 | The official Argo CD feature enhancement that maps ApplicationSets directly inside the... |
    | [CloudNativePG v1.31.0-rc2](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.31.0-rc2) | Enterprise-Stable | 9.7k | 2026-12 | Apache-2.0 | Second release candidate for CloudNativePG 1.31 introducing ECDSA P-384 default cluster... |
    | [kubernetes-sigs/kubebuilder](https://github.com/kubernetes-sigs/kubebuilder) | De Facto Standard | 9.4k | 2026-11 | Apache-2.0 | Kubebuilder is the industry-standard developer framework for generating custom Kubernetes... |
    | [github.com/actions/actions-runner-controller 🌟](https://github.com/actions/actions-runner-controller) | De Facto Standard | 6.3k | 2026-06 | Apache-2.0 | Official Kubernetes operator designed to manage self-hosted GitHub Actions runner... |
    | [NVIDIA/k8s-device-plugin: NVIDIA device plugin for Kubernetes](https://github.com/NVIDIA/k8s-device-plugin) | De Facto Standard | 3.8k | 2026-06 | Apache-2.0 | This specialized DaemonSet exposes physical GPU properties to the local kubelet node... |
    | [kubernetes/sample-controller](https://github.com/kubernetes/sample-controller) | De Facto Standard | 3.5k | 2026-11 | Apache-2.0 | The canonical sample controller repository managed by the Kubernetes API machinery SIG. It... |
    | [Kubernetes Gateway API](https://github.com/kubernetes-sigs/gateway-api) | Enterprise-Stable | 3k | 2026-11 | Apache-2.0 | Official GitHub repository for the standard Kubernetes Gateway API. This next-generation... |
    | [NVIDIA GPU Operator v26.7.3](https://github.com/NVIDIA/gpu-operator/releases/tag/v26.7.3) | Enterprise-Stable | 3k | 2026-12 | Apache-2.0 | Signed, FedRAMP High Gov-Ready patch release of NVIDIA's Kubernetes operator for automating... |

<div id="curated-resources" class="v2-resources-start"></div>

## Infrastructure

### Data Management

  - **(2024)** [==reactive-tech/kubegres==](https://github.com/reactive-tech/kubegres) <span class='md-tag md-tag--info'>⭐ 1.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-01-04'>🟢 2025-01</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kubegres is a lightweight operator for managing PostgreSQL clusters. It coordinates master-replica setups, automated failovers, and physical backups using native StateSets with minimal footprint.
  - **(2024)** [==spotify/flink-on-k8s-operator: Kubernetes Operator for Apache Flink==](https://github.com/spotify/flink-on-k8s-operator) <span class='md-tag md-tag--info'>⭐ 227</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-26'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Developed by Spotify, this operator simplifies Apache Flink execution. It manages stream-processing job lifecycles, dynamically allocates cluster resources, and automates state checkpointing.
  - **(2024)** [==DB Operator 🌟==](https://github.com/kloeckner-i/db-operator) <span class='md-tag md-tag--info'>⭐ 164</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-09'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The DB Operator facilitates external and in-cluster database administration. It manages PostgreSQL and MySQL configurations natively by separating deployment credentials from application logic, automating dynamic user and table creation using custom resources.
  - **(2023)** [==krestomatio/keydb-operator==](https://github.com/krestomatio/keydb-operator) <span class='md-tag md-tag--info'>⭐ 59</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-27'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Manages KeyDB setups, providing high-speed, multi-threaded cache nodes with automated replica synchronization, cluster scaling, and rapid failover handling.
  - **(2023)** [==OT-CONTAINER-KIT/mongodb-operator: MongoDB Operator==](https://github.com/OT-CONTAINER-KIT/mongodb-operator) <span class='md-tag md-tag--info'>⭐ 49</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-04-27'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Manages MongoDB databases, replica sets, and sharded environments. It automates scaling, credential updates, and physical storage volume mounts within the cluster.
  - **(2023)** [==pravega/pravega-operator==](https://github.com/pravega/pravega-operator) <span class='md-tag md-tag--info'>⭐ 40</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-04-19'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Deploys and maintains high-throughput Pravega streaming architectures, orchestrating the state of BookKeeper, ZooKeeper, and active cluster storage segments.
  - **(2022)** [==didil/autobucket-operator==](https://github.com/didil/autobucket-operator) <span class='md-tag md-tag--info'>⭐ 12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A developer-focused operator that dynamically constructs cloud-native storage buckets (e.g., AWS S3) via dynamic pod annotations, streamlining access to stateful storage assets.
### Cluster Management

  - **(2024)** [==rancher/system-upgrade-controller: System Upgrade Controller==](https://github.com/rancher/system-upgrade-controller) <span class='md-tag md-tag--info'>⭐ 979</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-23'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Orchestrates OS-level and Kubernetes runtime updates across node pools. It structures a sequential drain, upgrade, and uncordon pipeline to maintain continuous service availability.
  - **(2024)** [==openshift/machine-api-operator==](https://github.com/openshift/machine-api-operator) <span class='md-tag md-tag--info'>⭐ 186</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-09'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A foundational OpenShift subsystem that manages machines as standard resources. It dynamically scales cloud infrastructure nodes up or down according to compute demands.
### Bare Metal

  - **(2024)** [==Bare Metal Operator==](https://github.com/metal3-io/baremetal-operator) <span class='md-tag md-tag--info'>⭐ 766</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--primary'>[CNCF INCUBATING]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A Metal3 driver integration designed to inspect, provision, and maintain bare-metal servers using standard Kubernetes resources. It bridges Kubernetes management layers directly to physical infrastructure provisioning.
### Control Plane

  - **(2022)** [==Quentin-M/etcd-cloud-operator==](https://github.com/Quentin-M/etcd-cloud-operator) <span class='md-tag md-tag--info'>⭐ 234</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-09-26'>🟢 2025-09</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An early framework designed to coordinate etcd state engines in dynamic environments. Modern production setups have moved towards official cloud-provider tooling or alternative operators.
### Gitops

  - **(2024)** [==isaaguilar/terraform-operator: Terraform Operator==](https://github.com/GalleyBytes/terraform-operator) <span class='md-tag md-tag--info'>⭐ 379</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-12-09'>🟢 2025-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Executes declarative Terraform pipelines natively as custom resources inside clusters. It matches dynamic GitOps deployment models to external cloud infrastructure, allowing teams to unify orchestration under a single control plane.
### Networking

  - **(2025)** [**Introduction to Azure Application Gateway for Containers (AGC)**](https://blog.cloudtrooper.net/2025/02/28/application-gateway-for-containers-a-not-so-gentle-intro-1) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An introductory architecture guide covering the capabilities of Azure's modern Application Gateway for Containers (AGC). Illustrates how it integrates natively via Gateway API parameters to deliver low-latency application routing.
### Hardware

  - **(2022)** [Sharing a NVIDIA GPU Between Pods in Kubernetes](https://www.cloudnativedeepdive.com/sharing-a-nvidia-gpu-between-pods-in-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — In-depth technical exploration of fractional GPU sharing techniques, including NVIDIA Multi-Instance GPU (MIG) and MPS, within Kubernetes clusters. Resolves major resource allocation bottlenecks to drive cost-effective machine learning workflows.
## Security

### Secrets Management

  - **(2024)** [==digitalis-io/vals-operator==](https://github.com/digitalis-io/vals-operator) <span class='md-tag md-tag--info'>⭐ 168</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-29'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Utilizes the vals framework to dynamically parse and inject secrets from Vault, AWS SSM, and GCP Secret Manager. It prevents local credential storage risks and eliminates third-party platform lock-in.
  - **(2023)** [==registry-creds==](https://github.com/alexellis/registry-creds) <span class='md-tag md-tag--info'>⭐ 350</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-12-21'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Automatically syncs image pull credentials across diverse namespaces from registry platforms like ECR, GCR, and Docker Hub. It solves multi-tenant credential sharing securely without requiring manual duplications.
  - **(2025)** [Four Methods to Access Azure Key Vault from Azure Kubernetes Service (AKS)](https://techcommunity.microsoft.com/discussions/azurepartners/four-methods-to-access-azure-key-vault-from-azure-kubernetes-service-aks/4376662)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores key architectural patterns for integrating Azure Key Vault (AKV) with Azure Kubernetes Service (AKS). Reviews Azure AD Workload Identity federation, the Secrets Store CSI Driver, and AKS-native mechanisms. Enables engineering teams to eliminate static cloud credentials from cluster runtime contexts.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2022)** [Michaelpalacce/SimpleSecrets](https://github.com/Michaelpalacce/SimpleSecrets) <span class='md-tag md-tag--info'>⭐ 25</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — An experimental secrets management utility that simplifies distributing and syncing environment configurations securely across multiple namespaces.
    - **(2021)** [contentful.com: Open-sourcing kube-secret-syncer: A Kubernetes operator to sync secrets from AWS Secrets Manager](https://www.contentful.com/blog/open-source-kube-secret-syncer)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed technical review describing the open-sourcing of kube-secret-syncer. The tool synchronizes secrets dynamically from AWS Secrets Manager to Kubernetes namespaces, removing manual config synchronization overhead.

### Access Control

  - **(2024)** [==FairwindsOps/rbac-manager: RBAC Manager 🌟==](https://github.com/FairwindsOps/rbac-manager) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-01'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — RBAC Manager mitigates the configuration overhead of managing Kubernetes users and permissions. It provides structured Custom Resources that simplify standard RoleBindings and ClusterRoleBindings under a clean API.
  - **(2023)** [==redhat-cop/dynamic-rbac-operator: Dynamic RBAC Operator==](https://github.com/redhat-cop/dynamic-rbac-operator) <span class='md-tag md-tag--info'>⭐ 23</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-04-06'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Dynamically coordinates RBAC permissions based on directory groups or namespace annotations, simplifying user onboarding and access control administration.
### Multi-tenancy

  - **(2024)** [==Capsule Operator==](https://github.com/projectcapsule/capsule) <span class='md-tag md-tag--info'>⭐ 2.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-25'>🟢 2026-10</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Capsule aggregates namespaces into virtual 'tenants', providing secure multi-tenancy. It enforces dynamic network isolation, storage limits, and ingress classes, forming a foundation for platform engineering.
### Vulnerability Management

  - **(2023)** [==ckotzbauer/vulnerability-operator==](https://github.com/ckotzbauer/vulnerability-operator) <span class='md-tag md-tag--info'>⭐ 87</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-13'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Integrates scanning engines with active cluster runtimes, cross-referencing running container image tags against security databases to alert administrators to new vulnerabilities.
### Enterprise Architecture

  - **(2021)** [openshift.com: Is your Operator Air-Gap Friendly?](https://www.redhat.com/en/blog/is-your-operator-air-gap-friendly) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains critical design rules for deploying operators inside highly secure, disconnected, or air-gapped systems, detailing offline container registries, local metadata hosting, and strict network configurations.
## Observability

### Metrics

  - **(2024)** [==VictoriaMetrics/operator==](https://github.com/VictoriaMetrics/operator) <span class='md-tag md-tag--info'>⭐ 566</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Coordinates components of VictoriaMetrics (including VMCluster and VMAgent). It manages complex metrics scraping rules and automates long-term TSDB storage scaling.
  - **(2023)** [==banzaicloud/thanos-operator 🌟==](https://github.com/banzaicloud/thanos-operator) <span class='md-tag md-tag--info'>⭐ 283</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-01-19'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Streamlines Thanos-based monitoring architectures by provisioning Query, Store, Compact, and Ruler resources. It manages historical metrics storage across dynamic environments.
### Monitoring

  - **(2023)** [==IngressMonitorController (Deprecated)==](https://github.com/stakater/IngressMonitorController) <span class='md-tag md-tag--info'>⭐ 748</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — An older monitoring operator designed to orchestrate uptime checks across multiple external platforms. Live Grounding indicates that this project has been archived and deprecated in favor of active native alternatives.
  - **(2023)** [==uptimerobot-operator==](https://github.com/brennerm/uptimerobot-operator) <span class='md-tag md-tag--info'>⭐ 60</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-11-14'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Synchronizes current routing profiles with the UptimeRobot API. It dynamically configures exterior synthetic latency testing targets as new ingresses scale up or out.
### Distributed Tracing

  - **(2021)** [==github.com/open-telemetry/opentelemetry-operator==](https://github.com/open-telemetry/opentelemetry-operator) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-13'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kubernetes operator for automating the deployment and management of the OpenTelemetry Collector. Simplifies application instrumentation via automated inject mechanisms for Java, NodeJS, Python, and Dotnet, facilitating declarative telemetry pipeline management across clusters.
### Logging

  - **(2023)** [==Logging Operator==](https://github.com/OT-CONTAINER-KIT/logging-operator) <span class='md-tag md-tag--info'>⭐ 51</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-06-22'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Simplifies multi-tenant logging infrastructure by coordinating central Fluentd and Fluent Bit setups. It manages complex logging filters and output endpoints declaratively.
## Networking (1)

### DNS and Ingress

  - **(2024)** [==borchero/switchboard: Switchboard==](https://github.com/borchero/switchboard) <span class='md-tag md-tag--info'>⭐ 163</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-11'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Switchboard functions as a Kubernetes-native dynamic router and DNS management hub. It coordinates with global DNS service APIs to orchestrate routing policies, mapping live cluster ingress nodes automatically to external domain registrations.
### Ingress and Routing

  - **(2022)** [==HostPort Operator==](https://github.com/rmb938/hostport-allocator) <span class='md-tag md-tag--info'>⭐ 18</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-07-31'>🟢 2026-07</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An allocation controller that coordinates and locks dedicated hostPorts for pods. It mitigates physical scheduling conflicts when multiple high-performance workloads require direct edge node exposure.
### DNS

  - **(2023)** [==Meerkat==](https://github.com/borchero/meerkat) <span class='md-tag md-tag--info'>⭐ 38</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A dynamic networking operator designed to update and map external DNS routes. It reads internal networking resource allocations to dynamically register up-to-date hostname directories.
### Load Balancing

  - **(2023)** [==redhat-cop/keepalived-operator: Keepalived operator==](https://github.com/redhat-cop/keepalived-operator) <span class='md-tag md-tag--info'>⭐ 123</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-04-03'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Manages Keepalived deployments within Kubernetes clusters. It coordinates VIP (Virtual IP) failover protocols across physical or virtual cluster node interfaces.
### Ingress and Gateway

  - **(2023)** [**Kubernetes Gateway API**](https://github.com/kubernetes-sigs/gateway-api) <span class='md-tag md-tag--info'>⭐ 3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Official GitHub repository for the standard Kubernetes Gateway API. This next-generation specification supersedes standard Ingress, offering expressive, role-oriented, and extensible routing APIs (Gateway, GatewayClass, and Route resources).
## Operations and Reliability

### Addons Management

  - **(2025)** [==Cluster Addons 🌟==](https://github.com/kubernetes-sigs/cluster-addons) <span class='md-tag md-tag--info'>⭐ 155</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-04-24'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This SIG-Cluster-Lifecycle project establishes standard, declarative approaches for managing core cluster addons. It provides structured templates for bootstrapping, upgrading, and removing cluster utilities like CoreDNS or CSI engines safely.
### Cluster Cleanup

  - **(2026)** [==github.com/gianlucam76/k8s-cleaner 🌟==](https://github.com/gianlucam76/k8s-cleaner) <span class='md-tag md-tag--info'>⭐ 832</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-31'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A dynamic garbage-collection engine built to maintain clean, clutter-free cluster environments. By looking up orphaned, obsolete, or outdated configmaps, secrets, persistent volumes, and failed pods, it prunes cluster footprints against user-defined scheduling filters.
### Resource Lifecycle

  - **(2025)** [==github.com/NCCloud/mayfly: Ephemeral Kubernetes Resources 🌟==](https://github.com/NCCloud/mayfly) <span class='md-tag md-tag--info'>⭐ 337</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-05-01'>🟢 2026-05</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Mayfly introduces time-to-live policies on generic Kubernetes resources and testing namespaces. Once designated duration guidelines are reached, Mayfly executes automated teardowns, ensuring transient tests do not leave lingering etcd records or unused services.
### Data Protection and Backup

  - **(2024)** [==vitobotta/velero-notifications==](https://github.com/vitobotta/velero-notifications) <span class='md-tag md-tag--info'>⭐ 35</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-12-28'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — A specialized alerting utility designed to track and publish execution metrics of Velero backups. It monitors backup Custom Resources within the cluster to push real-time success, failure, or warning logs straight to ChatOps integrations including Slack, Discord, and arbitrary HTTP webhooks.
### Observability (1)

  - **(2024)** [K8s KPIs with Kuberhealthy 🌟](https://kubernetes.io/blog/2020/05/29/k8s-kpis-with-kuberhealthy)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This reference details how to implement the Kuberhealthy operator to monitor cluster KPIs. It explains how to deploy synthetic check CRDs that run test cycles of network calls, pod scheduling, and DNS lookups, alerting operators to cluster problems early.
## Platform Engineering

### Gitops and Configuration

  - **(2025)** [==prosimcorp/reforma==](https://github.com/prosimcorp/reforma) <span class='md-tag md-tag--info'>⭐ 57</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-12-31'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Reforma is an emerging schema validation and dynamic mutation engine for Kubernetes manifests. Operating ahead of deployment pipelines, it allows engineers to declarative-define mutating policies and structural validations on raw YAML. This functions as a lightweight, modular alternative to complex mutating admission webhooks.
  - **(2024)** [==glebiller/dynamic-configuration-operator: Dynamic Configuration Operator==](https://github.com/glebiller/dynamic-configuration-operator) <span class='md-tag md-tag--info'>⭐ 33</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A custom controller facilitating zero-downtime, runtime application configurations. It tracks custom properties and systematically updates downstream ConfigMaps or dynamic configurations directly in pod filespaces without triggering heavy, traffic-disruptive pod recycling loops.
### Multi-tenancy (1)

  - **(2024)** [==K8Spin Operator 🌟==](https://github.com/k8spin/k8spin-operator) <span class='md-tag md-tag--info'>⭐ 217</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-23'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ GPL-3.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An early multi-tenant operator created to carve out isolated tenant partitions quickly. While development has slowed in favor of modern virtual-cluster controllers, its early designs show useful approaches for tenant namespace boundaries.
  - **(2024)** [Discover K8Spin open source software](https://k8spin.cloud/oss-projects)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The main portal cataloging K8Spin's open-source projects. Focuses on lightweight cluster sharing tools, providing APIs designed to bootstrap secure developer workspaces instantly.
  - **(2024)** [thenewstack.io: K8Spin Provides Multitenant Isolation for Kubernetes](https://thenewstack.io/k8spin-provides-multitenant-isolation-for-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An article discussing how K8Spin implements virtualized tenant workspaces. Reviews performance overheads and resource boundaries of namespace isolation relative to physical, heavy, multi-cluster architectures.
### Infrastructure Automation

  - **(2020)** [Domain-harvester](https://github.com/shurshun/domain-harvester) <span class='md-tag md-tag--info'>⭐ 29</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-09-22'>🟢 2026-09</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Technical codebase utility built to scan, harvest, and aggregate domain information. Useful for tracking internal infrastructure endpoints and public-facing assets during operational inventory audits.
## Extensibility and Development

### Controller Testing

  - **(2025)** [==github.com/sieve-project/sieve==](https://github.com/sieve-project/sieve) <span class='md-tag md-tag--info'>⭐ 352</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-09-26'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-2-Clause</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Sieve is an advanced chaos testing engine created to validate custom controller stability. By injecting artificial API delays, dynamic component drops, and network splits, it forces edge-case paths to discover concurrency errors and reconciliation bugs.
  - **(2025)** [superorbital.io: Testing Production Kubernetes Controllers](https://superorbital.io/blog/testing-production-controllers)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A highly practical engineering article explaining testing techniques for Kubernetes operators. Discusses unit testing designs, envtest integration, mock clients, and local cluster sandbox validation routines needed to secure resilient operators.
### Frameworks and Tooling

  - **(2026)** [==kubernetes-sigs/kubebuilder==](https://github.com/kubernetes-sigs/kubebuilder) <span class='md-tag md-tag--info'>⭐ 9.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kubebuilder is the industry-standard developer framework for generating custom Kubernetes APIs and controllers. Leveraging structured scaffolding, advanced code generators, and controller-runtime wrappers, it streamlines the creation of highly reliable operators.
  - **(2024)** [opensource.com: Build a Kubernetes Operator in 10 minutes with Operator SDK](https://opensource.com/article/20/3/kubernetes-operator-sdk)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A step-by-step tutorial on bootstrapping custom operators using the Operator SDK. It demonstrates how to wrap Ansible playbooks or Go logic to build automated, declarative infrastructure controls.
### Controller Architecture

#### Conceptual Overviews

  - **(2026)** [Kubernetes.io: Operator pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official documentation explaining the Kubernetes Operator pattern. It covers the fundamentals of custom resource definitions, state reconciliation, and using control loops to manage application lifecycles.
  - **(2025)** [Operator Capability Levels](https://operatorframework.io/operator-capabilities) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This reference defines the five operator maturity tiers. Discusses steps ranging from basic auto-install strategies (Level 1) up to intelligent, autonomous auto-tuning and security-auditing systems (Level 5) to help engineers measure operator capabilities.
  - **(2024)** [dev.to/thenjdevopsguy: What Is A Kubernetes Operator?](https://dev.to/thenjdevopsguy/what-is-a-kubernetes-operator-53kb)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A fundamental introduction analyzing the architecture and patterns behind Kubernetes Operators. Demystifies the reconciliation engine, custom resources, and control loops to teach how human runbooks can be systematically automated in software.
  - **(2024)** [omerxx.com: 10 Things I wish I’d known before building a Kubernetes CRD controller](https://omerxx.com/k8s-controllers)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep-dive technical article compiling essential engineering rules for developing custom Kubernetes controllers. Highlights architectural patterns around dynamic client-go cache managers, custom rate-limiting designs, finalizer safety implementations, and validating webhooks.
### Registries and Catalogs

  - **(2026)** [operatorhub.io](https://operatorhub.io)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — OperatorHub is the central ecosystem registry showcasing community and enterprise Operators. It functions as an indexing catalog that standardizes installation formats, promoting packaging standards aligned with the Operator Lifecycle Manager (OLM) format.
### Guides and Best Practices

  - **(2024)** [cloud.redhat.com: Red Hat Container Community of Practice Operators](https://www.redhat.com/en/blog/red-hat-container-community-of-practice-operators)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A curated reference of operations practices created by Red Hat's Container Community of Practice. Discusses deployment methods, multi-tenant isolation operators, and configuration frameworks built to manage complex setups.
## Automation

### Operators

  - **(2021)** [==faun.pub: A Definitive guide to Kubernetes Operator — The crawl!==](https://faun.pub/a-definitive-guide-to-kubernetes-operator-the-crawl-7647b278c28b) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A progressive tutorial outlining the initial phases of designing, scaffolding, and testing custom Kubernetes operators. It walks through event handling, queue management, and status updates within the controller runtime framework. Developers must balance reconciliation loop frequency with API server load to prevent rate limiting.
  - **(2021)** [==itnext.io: 5 Advanced Kubernetes Operators Every DevOps Engineer Should Know About 🌟==](https://itnext.io/5-advanced-kubernetes-operators-every-devops-engineer-should-know-about-ab46bdc1c7d5) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Surveys advanced production-grade operators that streamline database management, security compliance, and GitOps workflows in enterprise clusters. These controllers reduce human intervention by programmatically enforcing policies and remediating drift. Evaluating third-party operators requires auditing their RBAC permissions and CRD upgrade safety.
  - **(2021)** [==levelup.gitconnected.com: Operators : Extending Kubernetes Capabilities==](https://levelup.gitconnected.com/operators-extending-kubernetes-capabilities-184df001b7e) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Introduces the Operator pattern as a core mechanism for extending Kubernetes control loops to manage complex stateful applications. It explains how Custom Resource Definitions (CRDs) and reconciliation controllers automate Day-2 operational tasks like backups and schema migrations. The architecture requires careful handling of leader election and concurrent reconciliation loops.
## Reliability

### Testing

  - **(2024)** [==cloud-bulldozer/benchmark-operator: The Chuck Norris of cloud benchmarks==](https://github.com/cloud-bulldozer/benchmark-operator) <span class='md-tag md-tag--info'>⭐ 305</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-05-28'>🟢 2025-05</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Automates heavy performance testing (e.g., FIO, uperf) within active clusters. It deploys targets, isolates benchmark metrics, and exports execution data to visualization layers.
  - **(2022)** [kubeload - load testing](https://github.com/Efrat19/kubeload) <span class='md-tag md-tag--info'>⭐ 24</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-03-03'>🕒 2024</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operator framework that manages and scales load testing deployments inside a cluster. It coordinates distributed engines to simulate realistic traffic profiles against selected cluster endpoints, streamlining continuous integration workflows.
### Monitoring (1)

  - **(2024)** [==kuberhealthy 🌟==](https://github.com/kuberhealthy/kuberhealthy) <span class='md-tag md-tag--info'>⭐ 2.3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-03'>🟢 2026-11</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kuberhealthy schedules dynamic, real-world actions as background test suites. It detects underlying API, network, or storage decay that static monitoring tools overlook by continually validating that clusters are functionally operational.
## Security and Compliance

### Secret Management

  - **(2025)** [==github.com/ricoberger/vault-secrets-operator==](https://github.com/ricoberger/vault-secrets-operator) <span class='md-tag md-tag--info'>⭐ 686</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-25'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This operator provides direct synchronization between HashiCorp Vault secrets and Kubernetes Secrets storage classes. By tracking external Vault paths, it triggers dynamic, secure updates to dependent application pods the moment source secrets are rotated.
  - **(2025)** [==github.com/mittwald/kubernetes-secret-generator 🌟==](https://github.com/mittwald/kubernetes-secret-generator) <span class='md-tag md-tag--info'>⭐ 391</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-12-05'>🟢 2025-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This secret generator creates secure random passwords, certificates, and private SSH keys on-demand in-cluster. Generated data is stored directly as encrypted Secrets resources, eliminating the risk of checking cleartext credentials into infrastructure repositories.
  - **(2024)** [thenewstack.io: HashiCorp Vault Operator Manages Kubernetes Secrets](https://thenewstack.io/hashicorp-vault-operator-manages-kubernetes-secrets)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An analytical study examining security profiles using the Vault Secrets Operator. It dissects architectural topologies where dynamic secrets are mirrored from external secret hubs to native pods, validating zero-trust posture across cloud infrastructures.
## Workload Management

### Job Scheduling

#### Operators (1)

  - **(2024)** [==github.com/ContainerSolutions/delayed-jobs-operator==](https://github.com/ContainerSolutions/delayed-jobs-operator) <span class='md-tag md-tag--info'>⭐ 10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A minor controller designed to rate-limit or defer the spin-up of batch execution workloads. It introduces explicit queues or temporal delays before initiating pods, safeguarding backend databases from heavy, simultaneous connection storms.
  - **(2024)** [github.com/lukaszraczylo/jobs-manager-operator 🌟](https://github.com/lukaszraczylo/jobs-manager-operator) <span class='md-tag md-tag--info'>⭐ 40</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A specialized job execution supervisor focused on automated lifecycle pruning. It dynamically clears completed or broken jobs based on custom-defined TTL guidelines, preventing etcd congestion caused by historical batch resources.
  - **(2025)** [==github.com/furiko-io/furiko==](https://github.com/furiko-io/furiko) <span class='md-tag md-tag--info'>⭐ 503</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-02-13'>🟢 2025-02</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Furiko is an advanced execution platform designed to host ad-hoc and cron jobs in complex production clusters. It expands upon native CronJob limitations by offering comprehensive concurrency controls, deep execution history archives, and parameterized triggers suited for high-throughput batch environments.
## Application Delivery

### Continuous Deployment

  - **(2024)** [==Keel 🌟==](https://github.com/keel-hq/keel) <span class='md-tag md-tag--info'>⭐ 2.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-01'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MPL-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Keel is a lightweight CD daemon that monitors container registries and automatically updates deployments, statefulsets, and helm releases without needing external pipeline orchestration.
### Packaging

  - **(2024)** [==KubePlus - Kubernetes Operator to deliver Helm charts as-a-service 🌟==](https://github.com/cloud-ark/kubeplus) <span class='md-tag md-tag--info'>⭐ 735</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-03'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Delivers Helm charts as managed services by generating dynamic APIs. It secures multi-tenant pipelines, enforces platform utilization policies, and integrates Helm deployments with custom billing engines.
## Data and Databases

### Lifecycle Management

  - **(2024)** [==coderanger/migrations-operator: Migrations-Operator==](https://github.com/coderanger/migrations-operator) <span class='md-tag md-tag--info'>⭐ 136</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-06-10'>🟢 2025-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This controller coordinates database schema migration jobs relative to active deployment rollouts. By intercepting deployment events, it executes schema changes as blocking preparatory steps, ensuring application microservices only start up once target database structures align.
### NoSQL Operators

  - **(2026)** [==scylladb/scylla-operator==](https://github.com/scylladb/scylla-operator) <span class='md-tag md-tag--info'>⭐ 401</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The ScyllaDB Operator streamlines deployment and maintenance tasks of high-performance Scylla clusters in-container. It takes care of complex cluster scaling, multi-zone node repair loops, automated backups, and version migrations to deliver bare-metal database performance inside container orchestrators.
## Cloud Native Infrastructure

### Kubernetes Extension

  - **(2026)** [==kubernetes/sample-controller==](https://github.com/kubernetes/sample-controller) <span class='md-tag md-tag--info'>⭐ 3.5k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-02'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The canonical sample controller repository managed by the Kubernetes API machinery SIG. It serves as the official, direct architectural blueprint for creating custom controllers using client-go libraries. Live grounding verifies it is the foundational reference tool for understanding thread-safe informer caches and queue sync mechanisms.
  - **(2023)** [bmc.com: What Is a Kubernetes Operator?](https://www.bmc.com/blogs/kubernetes-operator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive architectural primer detailing the design patterns undergirding Kubernetes Operators. It contrasts standard declarative controllers with domain-specific, active state reconciliation. By 2026, operators have solidified their role as the industry standard for managing stateful applications natively within the Kubernetes control plane.
  - **(2023)** [linuxera.org: Writing Operators using the Operator Framework SDK](https://linuxera.org/writing-operators-using-operator-framework) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A detailed technical guide explaining how to scaffold and manage the operational lifecycle of operators using the CNCF Operator Framework SDK. It highlights the differences between Go, Ansible, and Helm-based operator pipelines. Reconciled with 2026 standards, the SDK remains the gold standard for platform teams enforcing GitOps standards.
  - **(2023)** [metalbear.co: Writing a Kubernetes Operator](https://metalbear.com/blog/writing-a-kubernetes-operator) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An innovative blueprint illustrating operator design with Rust and the kube-rs framework. In 2026, Rust operators are increasingly adopted for edge-computing and resource-constrained environments to minimize memory footprint and avoid the garbage collection pauses of Go and JVM languages.
  - **(2022)** [dev.to/hkhelil: Building a Kubernetes Operator with an NGINX CRD](https://dev.to/hkhelil/building-a-kubernetes-operator-with-an-nginx-crd-3lil)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A step-by-step developer tutorial building an NGINX web server operator from scratch. It guides the reader through CRD definitions and controller structures, making it an excellent practical entry point for understanding the reconciliation model in a hands-on way.

??? archive "Historical and Legacy References (5 pre-2022 or legacy items)"

    - **(2021)** [brennerm.github.io: Kubernetes operators with Python #1: Creating CRDs](https://shipit.dev/posts/k8s-operators-with-python-part-1.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A hands-on developer tutorial detailing custom resource definition (CRD) creation and controller loops implemented in Python using the Kopf framework. Provides an excellent entry point for data engineers and system administrators who favor Python over Go. While Go remains dominant in 2026, Kopf provides an stable alternative for automation tasks.
    - **(2021)** [developers.redhat.com: Managing stateful applications with Kubernetes Operators in Golang 🌟](https://developers.redhat.com/articles/2021/08/04/managing-stateful-applications-kubernetes-operators-golang) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An enterprise guide mapping the management of stateful database engines inside Kubernetes using Go-based operators. Highlights local volume binding, replication coordination, and automatic failovers. Reconciled with 2026 patterns, this forms the underlying theory for stateful database-as-a-service (DBaaS) offerings on Kubernetes.
    - **(2021)** [openshift.com: 7 Best Practices for Writing Kubernetes Operators: An SRE Perspective](https://www.redhat.com/en/blog/7-best-practices-for-writing-kubernetes-operators-an-sre-perspective) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An SRE-centric architectural checklist offering critical best practices for writing production-ready Kubernetes operators. Emphasizes design constraints such as idempotency, API versioning, and status subresources. Current production logs in 2026 prove these patterns are essential to avoid cascading API server rate-limit failures.
    - **(2021)** [openshift.com: Build Your Kubernetes Operator With the Right Tool 🌟](https://www.redhat.com/en/blog/build-your-kubernetes-operator-with-the-right-tool)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comparative guide highlighting the tradeoffs between different operator developer tools like Helm, Ansible, and Go. It establishes a maturity model to help teams choose tools based on their application's lifecycle complexity. Essential reference for migration strategies from simple manifest templates to active state-reconciliation loops.
    - **(2021)** [vivilearns2code.github.io: Writing Controllers For Kubernetes Resources](https://vivilearns2code.github.io/k8s/2021/03/11/writing-controllers-for-kubernetes-custom-resources.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A deep-dive technical exposition on writing direct controllers using the Client-Go library. Explains informer caching, event-filtering, and work queue routing structures. This resource remains highly valuable in 2026 for platform developers seeking to implement low-latency reconcile loops without high-level framework wrappers.

## Kubernetes Operators Controllers

### Introduction

  - [==faun.pub: Kubernetes Controllers, Custom Resources, and Operators Explained==](https://faun.pub/kubernetes-controllers-custom-resources-and-operators-explained-8e92f46829f6) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This article will dive deep into one of Kubernetes’ core concepts — Controllers, Kubernetes API, CRDs, and Operators. This 4-part series covers: Kubernetes controllers, Custom Resources, and operators Building Kubernetes operators Testing Kubebuilder operators Deploying Kubebuilder operators to Kubernetes
  - **(2026)** [itnext.io: Simplify Advanced Workflows in Kubernetes with Jobs Manager Operator](https://itnext.io/kubernetes-operator-to-manage-jobs-7ee96744c74a) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — A problem and idea led to the latest invention, which saved me hours of confusion and frustration and finally untangled the web of dependencies.
  - [awstip.com: Manage AWS services directly from Kubernetes - AWS Controllers for Kubernetes (ACK)](https://awstip.com/manage-aws-services-directly-from-kubernetes-%EF%B8%8F-6c94e376febb) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for awstip.com: Manage AWS services directly from Kubernetes - AWS Controllers for Kubernetes (ACK) covering Introduction in Kubernetes Operators Controllers (awstip.com).
  - [dragondscv.medium.com: Controller runtime — handle resource deletion with predicate](https://mirilittleme.medium.com/controller-runtime-handle-resource-deletion-with-predicate-f69d09dd5802) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for dragondscv.medium.com: Controller runtime — handle resource deletion with predicate covering Introduction in Kubernetes Operators Controllers (mirilittleme.medium.com).
  - [itnext.io: Kubernetes Operators: Cruise Control for Managing Cloud-Native Apps](https://itnext.io/kubernetes-operators-cruise-control-for-managing-cloud-native-apps-db328ef8e345) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes Operators: Cruise Control for Managing Cloud-Native Apps covering Introduction in Kubernetes Operators Controllers (itnext.io).
  - [itnext.io: Kubexpose: A Kubernetes Operator, for fun and profit!](https://itnext.io/kubexpose-a-kubernetes-operator-for-fun-and-profit-f528586eee07) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubexpose: A Kubernetes Operator, for fun and profit! covering Introduction in Kubernetes Operators Controllers (itnext.io).
  - [cncf.io: CNCF Operator White Paper (PDF) 🌟](https://www.cncf.io/wp-content/uploads/2021/07/CNCF_Operator_WhitePaper.pdf)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: CNCF Operator White Paper (PDF) 🌟 covering Introduction in Kubernetes Operators Controllers (cncf.io).
  - [cncf.io: Kubernetes Operators 101](https://www.cncf.io/blog/2020/10/02/kubernetes-operators-101)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Kubernetes Operators 101 covering Introduction in Kubernetes Operators Controllers (cncf.io).
### Writing Kubernetes Operators And Controllers

  - [itnext.io: Testing the Operator SDK and making a prefetch mechanism for Kubernetes](https://itnext.io/testing-the-operator-sdk-and-making-a-prefetch-mechanism-for-kubernetes-7508577efdd7) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Testing the Operator SDK and making a prefetch mechanism for Kubernetes covering Writing Kubernetes Operators and Controllers in Kubernetes Operators Controllers (itnext.io).
## Finops and Autoscaling

### Multi-cluster

  - **(2025)** [==github.com/2-alchemists/krossboard-kubernetes-operator==](https://github.com/2-alchemists/krossboard) <span class='md-tag md-tag--info'>⭐ 62</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-03-18'>🟢 2025-03</span> <span class='md-tag md-tag--critical' title='Restrictive or strong-copyleft license'>⚖️ AGPL-3.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Krossboard provides multi-cluster aggregation of system footprints and utilization. Aimed at enterprise FinOps implementations, it normalizes resource tracking metrics across cloud distributions to generate structured usage metrics and consolidated billing trends.
### Green Ops

  - **(2026)** [kube-green.dev](https://kube-green.dev) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Kube-green is an innovative scheduling tool designed for environment optimization. It suspends unused development namespaces by scaling down deployments, statefulsets, and cronjobs to zero during non-working windows, yielding substantial energy and infrastructure cost reductions.
### Resource Optimization

  - **(2024)** [github.com/ElementTech/kube-reqsizer](https://github.com/ElementTech/kube-reqsizer) <span class='md-tag md-tag--info'>⭐ 206</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-02-09'>🕒 2024</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An intelligent, micro-scale request resizer that monitors active CPU and Memory signatures. It automatically updates container resource request guidelines on-the-fly, reducing computing slack to boost global node density without violating application reliability constraints.
## Infrastructure As Code

### Opentofu

  - **(2024)** [==github.com/flux-iac/tofu-controller==](https://github.com/flux-iac/tofu-controller) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The successor to the TF-controller, this project provides a Kubernetes custom controller designed to reconcile OpenTofu and Terraform resources natively using GitOps principles. Live Grounding indicates that in 2026, the Tofu-Controller is highly valued across enterprise systems, allowing teams to seamlessly declare infrastructure dependencies directly in Git alongside their Kubernetes applications.
### AI Integrations

  - **(2024)** [AI Meets Terraform: Prompt Strategies for Test Generation](https://masterpoint.io/blog/ai-meets-tf-prompt-strategies-for-test-generation) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Explores LLM prompting strategies designed to automatically generate high-quality integration testing assertions for Terraform infrastructure codebases. Outlines systematic framework specifications to minimize manual testing overhead.
### Ansible

  - **(2022)** [The Beginner’s Guide to the Ansible Inventory](https://www.packetcoders.io/the-beginners-guide-to-the-ansible-inventory)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive primer exploring how to declare, structure, and organize Ansible inventories. Covers standard INI and YAML file declarations, host-group structures, nested grouping, and introductory dynamic inventory strategies.
## CICD

  - **(2020)** [==github.com/actions/actions-runner-controller 🌟==](https://github.com/actions/actions-runner-controller) <span class='md-tag md-tag--info'>⭐ 6.3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-12'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Official Kubernetes operator designed to manage self-hosted GitHub Actions runner infrastructure dynamically. Integrates natively with Horizontal Pod Autoscaler (HPA) targets to scale runner deployments in response to webhook event metrics.
## Data Management (1)

  - **(2023)** [==gemini==](https://github.com/FairwindsOps/gemini) <span class='md-tag md-tag--info'>⭐ 436</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-01'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A declarative volume snapshot management controller that automates standard backup schedules. It utilizes the native Kubernetes VolumeSnapshot APIs to orchestrate retention policies and dynamic cross-region backup restorations.
## Infrastructure and Hardware

  - **(2026)** [==NVIDIA/k8s-device-plugin: NVIDIA device plugin for Kubernetes==](https://github.com/NVIDIA/k8s-device-plugin) <span class='md-tag md-tag--info'>⭐ 3.8k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — This specialized DaemonSet exposes physical GPU properties to the local kubelet node manager. Operating as the essential link for hardware-accelerated workloads, it handles task-scheduling configurations and sets device-isolation runtimes so container systems can safely slice and access host GPU hardware.
## Kubernetes Gitops and Packaging

  - **(2024)** [==feat(ui): Add AppSet to Application Resource Tree in Argo CD==](https://github.com/argoproj/argo-cd/pull/26601) <span class='md-tag md-tag--info'>⭐ 23k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official Argo CD feature enhancement that maps ApplicationSets directly inside the dashboard UI tree. This view simplifies managing multi-tenant topologies and nested application definitions for platform operators.
## Kubernetes Operations

  - **(2026)** [==clastix/kamaji: Build and operate Kubernetes at scale with Control-Plane-as-Pods==](https://github.com/clastix/kamaji) <span class='md-tag md-tag--info'>⭐ 2.1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Kamaji turns any Kubernetes management cluster into a high-density Kubernetes-as-a-Service (KaaS) control plane factory by running each tenant kube-apiserver, controller-manager, and scheduler as lightweight Pods backed by a shared multi-tenant etcd, PostgreSQL, or MySQL/NATS datastore. Paired with Cluster API providers (CAPK/KubeVirt, Metal3, or BYOH) and Konnectivity tunnels, it eliminates three dedicated control-plane VMs per tenant cluster and accelerates API provisioning to sub-minute readiness.
## Storage

  - **(2025)** [==github.com/DevOps-Nirvana: Kubernetes Volume / Disk Autoscaler (via Prometheus)==](https://github.com/DevOps-Nirvana/Kubernetes-Volume-Autoscaler) <span class='md-tag md-tag--info'>⭐ 318</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-05-30'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This automation controller watches real-time disk capacities across cluster storage layers via Prometheus queries. When custom consumption thresholds are breached, it triggers dynamic CSI volume expansion, preempting critical disk-exhaustion outages for active database containers.
## Media

  - **(2023)** [==gst-pipeline-operator: A Kubernetes operator for running audio/video processing' pipelines==](https://github.com/tinyzimmer/gst-pipeline-operator) <span class='md-tag md-tag--info'>⭐ 24</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A highly specialized operator configured to execute GStreamer audio/video pipelines inside clusters, scaling media ingestion, processing topologies, and delivery channels dynamically.
## Orchestration

### Kubernetes

#### Operators (2)

  - **(2025)** [Speculator: Redis Operator](https://github.com/OT-CONTAINER-KIT/redis-operator) <span class='md-tag md-tag--info'>⭐ 1.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — An advanced Redis Operator developed by OT Container Kit. Features automated failover management, backup orchestrations, persistence configuration, and Redis Sentinel cluster sizing within Kubernetes native deployments.
  - **(2024)** [Cass Operator](https://github.com/datastax/cass-operator) <span class='md-tag md-tag--info'>⭐ 257</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-12-18'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — DataStax's Kubernetes operator designed to simplify Apache Cassandra cluster deployment and operations. Automates complex stateful management workflows including horizontal scaling, rolling upgrades, and cluster healing.
  - **(2025)** [Kotal operator](https://github.com/kotalco/kotal) <span class='md-tag md-tag--info'>⭐ 222</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-05-04'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A multi-client blockchain node operator for Kubernetes. Simplifies configuring and maintaining decentralized networks (such as Ethereum and IPFS) through native Kubernetes custom resources.

??? archive "Historical and Legacy References (5 pre-2022 or legacy items)"

    - **(2022)** [Sentry Operator](https://github.com/jace-ys/sentry-operator) <span class='md-tag md-tag--info'>⭐ 26</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An infrastructure automation controller developed to provision, update, and manage Sentry instances, projects, and DSN configuration parameters inside a unified Kubernetes environment.
    - **(2021)** [thenewstack.io: When to Use, and When to Avoid, the Operator Pattern 🌟](https://thenewstack.io/kubernetes-when-to-use-and-when-to-avoid-the-operator-pattern) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Evaluates operational trade-offs and complexity overheads associated with implementing the Operator Pattern. Identifies ideal use-cases (highly stateful, transactional databases) and scenarios where basic Helm or IaC scripts suffice.
    - **(2020)** [devops.com: Day 2 for the Operator Ecosystem 🌟](https://devops.com/day-2-for-the-operator-ecosystem) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Focuses on Kubernetes Operator lifecycle maturity models, introducing toolkits like KUDO (Kubernetes Universal Declarative Operator). Covers operational challenges, telemetry gathering, and unified configuration schemas.
    - **(2020)** [kruschecompany.com: What is a Kubernetes Operator and Where it Can be Used?](https://kruschecompany.com/wp-content/uploads/2020/01/kubernetes-operator.jpg)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Illustrated guide defining the role, architecture, and common deployment strategies of Kubernetes Operators. Explains how custom controllers automate day-2 infrastructure management tasks like scaling, backups, and state healing.
    - **(2019)** [infoq.com: Kubernetes Operators in Depth](https://www.infoq.com/articles/kubernetes-operators-in-depth) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — High-density architectural breakdown exploring the reconciliation loop, custom controller watch mechanisms, and cache behaviors inside the Kubernetes API server model. Essential reading for platform architects building operators.

  - **(2024)** [kube-fluentd-operator 🌟](https://github.com/vmware-archive/kube-fluentd-operator) <span class='md-tag md-tag--info'>⭐ 320</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-12-18'>🟢 2025-12</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — A now-archived operator designed to dynamically construct namespace-specific Fluentd logging pipelines in Kubernetes. Modern platform engineering architectures have largely transitioned to standardized OpenTelemetry or Fluent Bit routing setups.
  - **(2023)** [github.com/carlosedp/lbconfig-operator: External Load Balancer Operator' 🌟](https://github.com/carlosedp/lbconfig-operator) <span class='md-tag md-tag--info'>⭐ 63</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-03-01'>🟢 2026-03</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Operator that dynamically provisions and configures external hardware/software load balancers (such as F5 BIG-IP or HAProxy) based on Kubernetes ingress or service resource updates.
## Cloud Native

  - **(2026)** [**How the controller-runtime Cache Actually Works, and Why Your Controller Does Not Crash the API Server**](https://kubernetes.io/blog/2026/07/29/controller-runtime-cache-explained) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[ARCHITECTURE]</span> <span class='md-tag md-tag--primary'>[GOLANG]</span> <span class='md-tag v2-tag-hidden' hidden>[OPERATOR]</span> — An in-depth technical analysis of the `controller-runtime` caching mechanism. It demystifies how local informers prevent API server overload by synchronizing state effectively, rather than issuing synchronous read requests. Foundational knowledge for Go developers authoring performant, enterprise-stable Kubernetes Operators.
## NVIDIA GPU Operator

  - **(2026)** [NVIDIA GPU Operator v26.7.3](https://github.com/NVIDIA/gpu-operator/releases/tag/v26.7.3) <span class='md-tag md-tag--info'>⭐ 3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-12'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Signed, FedRAMP High Gov-Ready patch release of NVIDIA's Kubernetes operator for automating GPU drivers, Container Toolkit, device plugins, MIG, and DCGM monitoring.
  - **(2026)** [Making Kubernetes AI-Ready for NVIDIA Vera Rubin on Day One](https://developer.nvidia.com/blog/making-kubernetes-ai-ready-for-nvidia-vera-rubin-on-day-one) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Deep dive into NVIDIA AI Cluster Runtime (AICR) recipes for configuring, bundling, and validating Kubernetes GPU Operator and DRA stacks on Vera Rubin NVL72 clusters.
## Data and AI

  - **(2024)** [**Red Hat Build of Kueue**](https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html/ai_workloads/red-hat-build-of-kueue) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> — Focuses on Red Hat's enterprise integration of Kueue, a Kubernetes-native job queueing system designed to manage resource quotas, tenant isolation, and fair-share scheduling for high-performance AI/ML and batch workloads. Live Grounding confirms Kueue is crucial in 2026 for orchestrating GPU and CPU cluster resource allocation dynamically across large-scale enterprise clusters.
## Resources

### Education

  - **(2022)** [practicalkubernetes.blogspot.com: Making the case for Kubernetes Operators](https://practicalkubernetes.blogspot.com/2022/01/making-case-for-kubernetes-operators.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses why operators are well-suited for stateful databases and complex storage platforms, translating operational procedures into reliable code loops.
  - **(2021)** [blog.px.dev/k8s-operator: 3 Reasons to Use Kubernetes Operators (and 2 Reasons Not To)](https://blog.px.dev/k8s-operator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Evaluates the advantages and disadvantages of deploying Operators. It contrasts automation capabilities against increased control-plane pressure and code maintenance costs.
  - **(2021)** [container-solutions.com: Kubernetes Operators Explained](https://blog.container-solutions.com/kubernetes-operators-explained)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An foundational architectural guide explaining the design of the Kubernetes Operator pattern. It covers the core mechanics of custom controllers, the reconciliation loop, and CRDs, codifying operational knowledge into software.
  - **(2021)** [iximiuz.com: Exploring Kubernetes Operator Pattern 🌟](https://iximiuz.com/en/posts/kubernetes-operator-pattern) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep-dive analysis on the mechanics of the controller runtime. It explains internal structures such as informers, dynamic work queues, and client-go caches, illustrating how reconciliation loops run concurrently.
  - **(2021)** [kubermatic.com: Why Implementing Kubernetes Operators Is a Good Idea! 🌟](https://www.kubermatic.com/blog/why-implementing-kubernetes-operators-is-a-good-idea)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines the competitive operational advantages of selecting the Operator pattern over traditional scripting approaches, focusing on automated self-healing and standardized state reconciliation.
  - **(2021)** [kubernetes.io: Writing a Controller for Pod Labels](https://kubernetes.io/blog/2021/06/21/writing-a-controller-for-pod-labels)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory blog post from the Kubernetes maintainers details the process of writing an active controller that automatically validates and formats Pod label schemas.
  - **(2021)** [learnsteps.com: Advance Kubernetes: What exactly are Kubernetes Operators?](https://www.learnsteps.com/advanced-kubernetes-what-exactly-are-kubernetes-operators)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory post explaining the mechanics of custom Kubernetes controllers. It maps physical operator duties to software loops to illustrate the benefits of declarative configurations.
  - **(2021)** [medium.com: Getting Started With Kubernetes Operators (Helm Based) - Part 1](https://www.velotio.com/engineering-blog/getting-started-with-kubernetes-operators-helm-based-part-1)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A multi-phase training guide tracking operator design frameworks. It walks through building Helm-based control planes, transitioning to Ansible controllers, and writing performant Golang reconcilers.
  - **(2021)** [spring.io: Get to Know a Kubernetes Operator!](https://spring.io/blog/2021/11/19/get-to-know-a-kubernetes-operator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A guide demonstrating the Java Operator SDK. It details how Java-centric teams can write native controllers using GraalVM to compile down to low-memory native executables.
### Case Study

  - **(2021)** [thenewstack.io: We Pushed Helm to the Limit, then Built a Kubernetes Operator 🌟](https://thenewstack.io/we-pushed-helm-to-the-limit-then-built-a-kubernetes-operator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A real-world case study outlining the transition from Helm charts to custom Go operators. It discusses the scaling limitations of template parsing when implementing complex state machines.
## Architecture

  - **(2026)** [developers.redhat.com: Writing a Kubernetes Operator in Java using Quarkus - **Cheat Sheet** 🌟](https://developers.redhat.com/cheat-sheets/writing-kubernetes-operator-java) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An advanced developer reference for implementing custom Kubernetes Operators in Java using Quarkus. Curator Insight highlights Quarkus' small memory footprint. Live Grounding shows a significant surge in Java Operator SDK adoption for enterprise platforms.
## Cloud Infrastructure

  - **(2026)** [How Kubernetes Operators Fit into Platform Building and When Traditional IaC Isn't Enough](https://www.thestack.technology/how-kubernetes-operators-fit-into-to-platform-building-and-when-traditional-iac-isnt-enough) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Compares traditional static IaC runtimes against active reconciliation patterns in Kubernetes Operators. Highlights instances where platform engineering teams require continuously running controller loops to prevent configuration drifts.
## Cloudnativepg

  - **(2026)** [CloudNativePG v1.31.0-rc2](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.31.0-rc2) <span class='md-tag md-tag--info'>⭐ 9.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Second release candidate for CloudNativePG 1.31 introducing ECDSA P-384 default cluster certificates, 5-second liveness probe termination grace periods, and stricter synchronous failover quorum checks.
## Introduction (1)

  - **(2026)** [Valkey Operator](https://github.com/chideat/valkey-operator) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Open-source Kubernetes operator for Valkey supporting Cluster (with online slot rebalancing), Sentinel failover, and replica topologies, declarative ACLs, cert-manager TLS, data-safe rolling upgrades, and Prometheus observability.
## KAI Scheduler

  - **(2026)** [KAI Scheduler v0.14.13](https://github.com/kai-scheduler/KAI-Scheduler/releases/tag/v0.14.13) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Maintenance release of the CNCF Sandbox Kubernetes-native GPU scheduler enabling gang scheduling, topology-aware placement, and fractional GPU sharing for AI workloads.
## Kuadrant Operator

  - **(2026)** [Kuadrant/kuadrant-operator v1.6.1-rc4](https://github.com/Kuadrant/kuadrant-operator/releases/tag/v1.6.1-rc4) <span class='md-tag md-tag--info'>⭐ 99</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-11'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Release candidate rc4 for Kuadrant Operator v1.6.1, managing Kubernetes Gateway API policy controllers across single and multi-cluster environments.
## Leaderworkerset

  - **(2026)** [Kubernetes LeaderWorkerSet & DisaggregatedSet v1.1.0](https://github.com/kubernetes-sigs/lws/releases/tag/v1.1.0) <span class='md-tag md-tag--info'>⭐ 920</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-12'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Kubernetes SIG Apps API and controller managing tightly coupled multi-host pod groups and disaggregated prefill/decode roles for large-scale distributed AI inference.
## NVIDIA Workload Map

  - **(2026)** [Support New AI Frameworks Faster Using NVIDIA Workload Map](https://developer.nvidia.com/blog/support-new-ai-frameworks-faster-using-nvidia-workload-map) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Overview of NVIDIA Workload Map (formerly Karta), an Apache 2.0 Kubernetes CRD and Go library standardizing structural parsing across 13+ distributed AI workload frameworks.
## Security and Identity

  - **(2021)** [contentful-labs/kube-secret-syncer 🌟](https://github.com/contentful-labs/kube-secret-syncer) <span class='md-tag md-tag--info'>⭐ 193</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-07-10'>🟢 2026-07</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A targeted operator designed to synchronize secrets securely from external services (specifically AWS Parameter Store) directly into native Kubernetes Secrets, ensuring cloud-hosted secrets stay continuously aligned with active workloads.
## Data and Advanced Analytics

  - [itnext.io: Operator Lifecycle Manager](https://itnext.io/wth-is-a-operator-lifecycle-manager-873cf1661b04) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Operator Lifecycle Manager covering Operator Lifecycle Manager OLM in Databases (itnext.io).
## Developer Experience

  - **(2022)** [Kdo: deployless development on Kubernetes 🌟](https://kdo.dev) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Bypasses standard development lifecycles by executing code directly inside Kubernetes environments. It connects local systems directly with cluster networks, eliminating slow container build-and-push cycles.
## Kubernetes (1)

  - **(2023)** [10 Real-World Kubernetes Troubleshooting Scenarios and Solutions](https://livingdevops.com/devops/10-real-world-kubernetes-troubleshooting-scenarios-and-solutions)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This compilation details ten authentic, highly technical outage scenarios encountered in production Kubernetes clusters, complete with step-by-step diagnostic paths and resolutions. It covers complex issues like DNS resolution failure, certificate expiration, and stateful volume mounting locks. The practical nature of these scenarios makes this an invaluable resource for active operations teams.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

