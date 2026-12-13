---
type: curation-hub
okf_version: "0.3"
name: "On-Premise Production Kubernetes Cluster Installers"
dimension: "The Container Stack"
resource_count: 76
fresh_2025_2026_count: 25
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-on-premise.md"
description: "Top Kubernetes On Premise resources for 2026, AI-ranked: **Kubespray**, krd and more — curated Cloud Native tools, guides and references."
---
# On-Premise Production Kubernetes Cluster Installers

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/kubernetes-on-premise/).

!!! info "Architectural Context"
    Detailed reference for On-Premise Production Kubernetes Cluster Installers in the context of The Container Stack.

## Architectural Blueprint: VM Orchestration on Kubernetes — KubeVirt (CNCF Graduated) and KubeSwift (Cloud Hypervisor)

!!! info "CNCF Graduated Enterprise Standard (KubeVirt) Alongside Emerging Cloud Hypervisor MicroVMs (KubeSwift)"
    **Virtualization inside Kubernetes has matured into two complementary architectural approaches.** **[KubeVirt](https://kubevirt.io/)** (**[CNCF Graduated on November 4, 2026](https://www.cncf.io/projects/kubevirt/)**) is the **preferred production enterprise standard** for running long-lived Linux and Windows virtual machines side-by-side with containers on a single Kubernetes control plane using `libvirt` + `QEMU/KVM`. Alongside it, **[KubeSwift](https://github.com/kubeswift-io/kubeswift)** (`v0.21.2` → `v0.34.0`, open-source pre-1.0) explores a leaner Rust-based **[Cloud Hypervisor](https://www.cloudhypervisor.org/)** path tailored to long-lived VMs, running ordinary Kubernetes Pods inside microVMs (`runtimeClassName: kubeswift-microvm`), and zero-trust isolation for autonomous AI agents.

### KubeVirt Architecture: CNCF Graduated Enterprise Virtualization Standard

> **Status: [CNCF Graduated (Nov 2026)](https://www.cncf.io/projects/kubevirt/) · Preferred Default for Production Enterprise Platforms.** KubeVirt passed third-party security audits, celebrates 10+ years of upstream maturity, and powers battle-tested enterprise distributions including **Red Hat OpenShift Virtualization 4 and 5**, **SUSE Harvester HCI**, and Azure ARO Direct Virtualization.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">KubeVirt · CNCF Graduated (Nov 2026) · Preferred Production Standard · QEMU/KVM + libvirt · CDI &amp; DRA GPUs · CAPK</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![KubeVirt Architecture — Enterprise VM Orchestration on Kubernetes (CNCF Graduated) by Nubenetes](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-image }](images/nubenetes_kubevirt_architecture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: KubeVirt CNCF Graduated Architecture" }

  </div>
</div>

- **Declarative Cluster Control Plane (`virt-api` &amp; `virt-controller`)**: Exposes `VirtualMachine` (`VM`), `VirtualMachineInstance` (`VMI`), and snapshot CRDs in the Kubernetes API; `virt-controller` schedules `virt-launcher` Pods through `kube-scheduler` and coordinates live migrations and node-drain evacuations.
- **Node Data Plane (`virt-handler` &amp; `virt-launcher`)**: Wraps **`libvirtd` + `QEMU/KVM`** (alongside upstream non-KVM hypervisor extensibility) inside a standard Kubernetes Pod sandbox with cgroups and network namespaces, running RHEL, Ubuntu, Windows Server, and legacy monoliths cleanly alongside container workloads.
- **Enterprise Storage, Networking &amp; Accelerators**: **[Containerized Data Importer (`CDI`)](https://github.com/kubevirt/containerized-data-importer)** ingests `qcow2`/`raw`/`VMDK`/OCI disks into CSI PVCs (`IncrementalBackup`, external snapshots, `virtio-scsi` IOThreads); `Multus` + `OVN-Kubernetes` / `SR-IOV` preserve VM L2/VLAN identity across live migrations; **Dynamic Resource Allocation (`DRA`)** orchestrates GPUs and high-speed network devices.
- **VMware Exit &amp; Kubernetes-on-Kubernetes**: Pairs with **Konveyor Forklift**, **Metal3**, and **KubeVirtBMC** for large-scale vSphere migrations (proven across `2,500+` VMs), and with **[Cluster API Provider KubeVirt (`CAPK`)](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** for multi-tenant clusters.

### KubeSwift Architecture: Cloud Hypervisor MicroVMs, AI Agent Sandboxes and Tenant CSI

> **Status: Open-Source Pre-1.0 (`v0.21.2` → `v0.34.0` preview) · Emerging Rust [Cloud Hypervisor](https://www.cloudhypervisor.org/) Stack.** KubeSwift focuses on where traditional virtualization, lean platform engineering, and the zero-trust isolation demands of autonomous AI agents intersect.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">KubeSwift (Pre-1.0 v0.34) · Cloud Hypervisor · runtimeClassName: kubeswift-microvm · Zero-NIC vsock · Tenant CSI + CAPI</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![KubeSwift Architecture — Cloud Hypervisor MicroVMs, Zero-Trust AI Agent Sandboxes and Lean VMs by Nubenetes](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-image }](images/nubenetes_kubeswift_architecture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: KubeSwift Cloud Hypervisor Architecture" }

  </div>
</div>

1. **Running Standard Kubernetes Pods Inside MicroVMs (`runtimeClassName: kubeswift-microvm`, Opt-In Preview)**:
   - Run ordinary `Deployments`, `Jobs`, `Services`, `Secrets`, and `ConfigMaps` inside isolated **[Cloud Hypervisor](https://github.com/cloud-hypervisor/cloud-hypervisor)** microVMs—preserving familiar **`kubectl exec`** and **`kubectl logs`** workflows—with native integration for **[Kubernetes SIGs Agent Sandbox (`kubernetes-sigs/agent-sandbox`)](https://github.com/kubernetes-sigs/agent-sandbox)**.
2. **Isolating Autonomous AI Agents and Untrusted Workloads (Zero-Trust Egress)**:
   - **Brokered Egress Over `vsock` Without a Guest NIC**: MicroVMs run without a network interface inside the guest while routing approved service traffic over `vsock`.
   - **Proxied Egress With External Credential Injection**: Agents consume external APIs without ever possessing API keys or tokens inside guest memory or environment variables.
   - **Per-Sandbox [SPIFFE](https://spiffe.io/) Identities &amp; Egress Auditing**: Assigns verifiable cryptographic workload identities and logs egress flows per sandbox.
   - **Stateful Sandbox Suspend &amp; Resume**: Suspends and resumes microVMs while preserving live memory, processes, and filesystem state, governed by admission policies for sandbox workloads.
3. **Operating Long-Lived Virtual Machines at Scale**:
   - **Dynamic Storage &amp; Live Maintenance**: Supports dynamic volume hot-plug/hot-unplug, live migration with attached hot-plugged volumes, and live upgrades of VM launchers during Kubernetes node drains.
   - **Fast Snapshots &amp; Image Supply Chain**: Copy-on-write memory cloning from snapshots, in-place disk rollback, declarative publishing of signed golden VM images to OCI registries, and tenant console/SSH/port forwarding without granting direct access to privileged launcher pods.
4. **Kubernetes-on-Kubernetes (`Tenant CSI Driver` &amp; `cluster-api-provider-kubeswift`)**:
   - Tenant Kubernetes clusters running inside KubeSwift VMs dynamically provision persistent volumes from the underlying infrastructure cluster via a native **Tenant CSI Driver**, pairing with **[Cluster API Provider KubeSwift](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)** to build lean Kubernetes-as-a-Service (`KaaS`) platforms.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: autonomous-agent-sandbox
spec:
  runtimeClassName: kubeswift-microvm # Opt-in Cloud Hypervisor microVM isolation (pre-1.0)
  containers:
    - name: agent-runner
      image: ghcr.io/example/ai-sandbox:v1
      envFrom:
        - configMapRef:
            name: agent-sandbox-config
```

## Architectural Blueprint: KubeVirt vs. KubeSwift — Enterprise Virtualization and AI Agent MicroVM Comparison

!!! info "Objective Selection Rule: Start With CNCF Graduated KubeVirt for Enterprise Production; Evaluate KubeSwift for AI Agent MicroVMs and Lean Labs"
    **[KubeVirt](https://kubevirt.io/)** holds **[CNCF Graduated](https://www.cncf.io/projects/kubevirt/)** status and commercial ecosystem backing, making it the clear **preferred default** for regulated production VMs, Windows Server, and VMware exits. **[KubeSwift](https://github.com/kubeswift-io/kubeswift)** remains **open-source and pre-1.0** (`v0.34`), making it a strong experimental/pilot candidate specifically when teams prioritize **Rust Cloud Hypervisor density**, **`runtimeClassName` Pod-in-microVM**, **zero-NIC `vsock` AI agent credential brokering**, or a **Tenant CSI KaaS** control plane.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">KubeVirt (CNCF Graduated Preferred) vs. KubeSwift (Pre-1.0 Cloud Hypervisor) · AI Agent Sandboxes &amp; KaaS Matrix</span>

[🔍 Open Full-Page Comparison Diagram ↗](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![VM Orchestration on Kubernetes — KubeVirt (CNCF Graduated) vs. KubeSwift (Cloud Hypervisor) Comparison by Nubenetes](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-image }](images/nubenetes_kubevirt_vs_kubeswift_comparison.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page comparison diagram: KubeVirt vs. KubeSwift" }

  </div>
</div>

### Head-to-Head Architecture and Production Readiness Matrix

| Dimension | KubeVirt (`CNCF Graduated · Preferred Standard`) | KubeSwift (`Open-Source Pre-1.0 · v0.34 Preview`) |
| :--- | :--- | :--- |
| **Governance and Maturity** | **CNCF Graduated (Nov 2026)**, third-party security audit, 10+ year ecosystem, `v1.10+` GA. | **Open-source pre-1.0 (`v0.21.2` → `v0.34.0`)**, active fast-moving development. |
| **Hypervisor / VMM Engine** | **`libvirt` + `QEMU/KVM`** inside `virt-launcher` Pods (plus non-KVM hypervisor extensibility). | Rust-based **[Cloud Hypervisor](https://www.cloudhypervisor.org/)** VMM (minimal TCB and paravirt footprint). |
| **Primary Workload Sweet Spot** | Enterprise Linux &amp; Windows VMs, VMware vSphere migrations, HCI, telco &amp; `DRA` GPU VMs. | Lean Linux VMs, ordinary K8s Pods inside microVMs, autonomous AI agent sandboxes. |
| **Pod-in-MicroVM &amp; `agent-sandbox`** | VM-first CRD workflow (`VM` / `VMI`); container microVMs typically use Kata/gVisor separately. | Native **`runtimeClassName: kubeswift-microvm`** + **`kubernetes-sigs/agent-sandbox`** integration. |
| **Zero-Trust AI Agent Egress** | Standard Kubernetes `NetworkPolicy`, Multus/OVN-Kubernetes, Service Mesh &amp; egress gateways. | **Zero-NIC `vsock` brokered egress**, external credential-injecting proxy, per-sandbox **SPIFFE** &amp; audit logs. |
| **Snapshots, Cloning &amp; Live Ops** | Live migration, `IncrementalBackup`, external snapshots, Confidential VMs (`SEV`/`TDX`), volume hot-plug. | Hot-plug live migration, live launcher upgrades on node drain, **CoW memory cloning**, in-place disk rollback, stateful **suspend/resume**. |
| **Images &amp; Tenant Console Access** | **`CDI`** (`qcow2`/`VMDK`/OCI `containerDisk`) + `virt-api` `/console` / `/vnc` (`virtctl`). | Declarative **signed golden VM images to OCI**, tenant console/SSH/port forwarding without privileged launcher pod access. |
| **Kubernetes-on-Kubernetes (`KaaS`)** | Mature **[Cluster API Provider KubeVirt (`CAPK`)](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)**. | Native **Tenant CSI Driver** (host-cluster dynamic PVs) + **[Cluster API Provider KubeSwift](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)**. |
| **Recommended Production Role** | **Preferred Default** for production SLAs, enterprise compliance &amp; supported HCI platforms. | **Evaluate / Pilot** for zero-trust AI agent microVMs, Cloud Hypervisor density &amp; K8s-on-K8s labs. |

!!! tip "Decision Guidance: CNCF Graduated Default vs. Specialized Pre-1.0 Pilot"
    - **Adopt KubeVirt First** whenever you need a **CNCF Graduated**, commercially backed (`OpenShift Virtualization`, `SUSE Harvester`) platform for Windows Server, mission-critical Linux VMs, VMware migrations (`Forklift`), or `DRA` GPU virtualization.
    - **Evaluate KubeSwift** for specialized platform engineering and agentic AI pilots where **zero-NIC `vsock` egress**, **out-of-guest credential injection**, **stateful suspend/resume**, and **Cloud Hypervisor Pod sandboxing** directly address untrusted code or multi-tenant KaaS isolation—accepting pre-1.0 API evolution.

### Official Documentation and References

- **[KubeVirt Official Website](https://kubevirt.io/)** · **[KubeVirt User Guide](https://kubevirt.io/user-guide/)** · **[`kubevirt/kubevirt` Repository](https://github.com/kubevirt/kubevirt)** — Canonical CNCF Graduated Kubernetes virtualization engine and documentation.
- **[CNCF KubeVirt Graduated Project Page](https://www.cncf.io/projects/kubevirt/)** · **[Containerized Data Importer (`CDI`)](https://github.com/kubevirt/containerized-data-importer)** · **[Cluster API Provider KubeVirt (`CAPK`)](https://github.com/kubernetes-sigs/cluster-api-provider-kubevirt)** — CNCF maturity status, VM disk ingestion, and K8s-on-K8s provisioning.
- **[`kubeswift-io/kubeswift` Repository](https://github.com/kubeswift-io/kubeswift)** &amp; **[Cluster API Provider KubeSwift](https://github.com/kubeswift-io/cluster-api-provider-kubeswift)** — Open-source KubeSwift orchestrator, Tenant CSI, and CAPI infrastructure provider.
- **[Cloud Hypervisor Website](https://www.cloudhypervisor.org/)** &amp; **[`cloud-hypervisor/cloud-hypervisor`](https://github.com/cloud-hypervisor/cloud-hypervisor)** — Rust-based open-source VMM powering KubeSwift VMs and microVMs.
- **[Kubernetes SIGs Agent Sandbox (`kubernetes-sigs/agent-sandbox`)](https://github.com/kubernetes-sigs/agent-sandbox)** &amp; **[SPIFFE Standard](https://spiffe.io/)** — Standardized declarative AI agent sandbox APIs and cryptographic workload identity specifications.

*Cross-Linked Hubs: [When to Switch From VMs &amp; Docker to Kubernetes](managed-kubernetes-in-public-cloud.md#architectural-blueprint-when-to-switch-from-vms-and-docker-to-serverless-containers-or-kubernetes) · [OpenShift 4.20 Data Plane Evolution](openshift.md#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh) · [Production Agentic AI System Design](ai-agents-mcp.md#architectural-blueprint-production-agentic-ai-system-design) · [Kubernetes Security in 9 Layers](kubernetes-security.md#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth).*

## Architectural Blueprint: Enterprise Kubernetes Virtualization and VMware Exit Platforms (OpenShift 5, SUSE Harvester RKE2 and Talos)

!!! info "From Raw KubeVirt Engine to Turnkey Enterprise HCI: Connecting Virtualization, Container Storage and Multi-Cluster Control"
    In enterprise production, teams rarely deploy upstream **[KubeVirt](https://kubevirt.io/)** ([CNCF Graduated](https://www.cncf.io/projects/kubevirt/)) in isolation—they consume it through a **packaged Kubernetes HCI platform** unifying OS hardening, storage (`Rook-Ceph` vs. `Longhorn`), SDN networking, VMware/Hyper-V migration tooling, and multi-cluster orchestration. Understanding **Layer 2 Packaged HCI Platforms** clarifies how **[Red Hat OpenShift Virtualization 5](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization)**, **[SUSE Harvester HCI (`RKE2`)](https://harvesterhci.io/)**, and **[Talos Linux](https://www.talos.dev/) + KubeVirt** compare against hypervisor-first **[Proxmox VE + CAPMOX](https://github.com/ionos-cloud/cluster-api-provider-proxmox)** *(note: legacy `RKE1` reached End of Life, making FIPS-hardened **[`RKE2`](https://docs.rke2.io/)** the active Rancher/SUSE standard)*.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Enterprise HCI · OpenShift Virtualization 5 · SUSE Harvester (RKE2 + Longhorn) · Talos + KubeVirt · Proxmox CAPMOX</span>

[🔍 Open Full-Page Comparison Diagram ↗](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![Enterprise Kubernetes Virtualization and VMware Exit Platforms — OpenShift Virtualization 5 vs. SUSE Harvester RKE2 vs. Talos and KubeVirt by Nubenetes](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-image }](images/nubenetes_enterprise_k8s_hci_vmware_exit_platforms.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page comparison diagram: Enterprise Kubernetes Virtualization Platforms" }

  </div>
</div>

### Enterprise Kubernetes Virtualization and HCI Comparison Matrix

| Dimension | Red Hat OpenShift Virtualization 5 | SUSE Harvester HCI (`RKE2`) | Talos Linux + KubeVirt (`Cozystack`) | Proxmox VE + `CAPMOX` *(Hypervisor-First Contrast)* |
| :--- | :--- | :--- | :--- | :--- |
| **Base OS and Kubernetes** | **RHCOS 10** (`RHEL 10.2`) + **[OpenShift 5](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)** (`K8s 1.36`, `OLM v1`, `PQC`). | **SLE Micro** + **[`RKE2`](https://docs.rke2.io/)** (FIPS-hardened; replaces EOL `RKE1`). | **[Talos Linux](https://www.talos.dev/)** immutable gRPC-API OS (zero SSH/shell). | Debian + Proxmox KVM/LXC kernel (VMs sit outside Kubernetes). |
| **Default Storage Backbone** | **OpenShift Data Foundation (`Rook-Ceph`)** + SAN/enterprise CSI. | **[Longhorn](https://docs.harvesterhci.io/)** (`CNCF Incubating`) + LVM Local Storage. | **`Rook-Ceph`** (`CNCF Graduated`) or OpenEBS `Mayastor`. | Native ZFS / Ceph / NFS + Proxmox Backup Server (`PBS`). |
| **Networking and L2 VLANs** | `OVN-Kubernetes` + `Multus` + `SR-IOV` + BGP cloud connector. | `Kube-OVN` / `Canal` + built-in L2 `Multus` VLAN trunks. | `Cilium` eBPF + `Kube-OVN` + `Multus`. | Linux Bridge / Open vSwitch / Proxmox SDN. |
| **VMware and Hyper-V Exit** | **[`MTV` (`Konveyor Forklift`)](https://github.com/kubev2v/forklift)**: direct vSphere and **[Microsoft Hyper-V](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5)** migration + Autopilot Day-1. | `vm-import-controller` for VMware vSphere and KVM imports. | Upstream `Konveyor Forklift` + `CDI` disk ingestion. | Native Proxmox ESXi live import wizard. |
| **Multi-Cluster and `KaaS`** | Red Hat ACM + **[Hosted Control Planes (`HyperShift`)](https://github.com/openshift/hypershift)** default. | Rancher UI manages VMs alongside tenant `RKE2` clusters. | **[Cozystack](https://cozystack.io/)** (`Kamaji` + `CAPK`) + Metal3 bare metal. | **[`CAPMOX`](https://github.com/ionos-cloud/cluster-api-provider-proxmox)** provisions Kubernetes clusters on Proxmox VMs. |
| **Licensing and Commercial SLA** | Red Hat commercial subscription (up to **5-year ELC** SLA). | **100% Apache 2.0 OSS** + optional **Harvester Prime** enterprise SLA. | **100% Apache 2.0 / MPL-2.0 OSS** (optional Sidero Omni support). | AGPLv3 OSS + optional low-cost Proxmox enterprise support. |
| **Best-Fit Enterprise Profile** | Regulated finance, gov, 5-yr ELC fleets &amp; Azure ARO hybrid. | Rancher-standardized teams, lean edge, SMB &amp; turnkey HCI appliances. | EU sovereign clouds, GitOps/API purists &amp; license-free bare metal. | Classic sysadmin teams keeping traditional KVM virtualization separate. |

### Connecting the Complete Nubenetes On-Premise Architecture Stack

- **Want Commercial 5-Year ELC, Autopilot Day-1 &amp; Hyper-V/vSphere Exits?**: Start with **[OpenShift Virtualization 5 (`ocp5.md`)](ocp5.md)** backed by **Rook-Ceph / ODF** ([Kubernetes Storage](kubernetes-storage.md#architectural-blueprint-container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating)) and **HyperShift** Hosted Control Planes.
- **Want Turnkey Open-Source Appliance HCI With Low Memory Overhead?**: Adopt **[SUSE Harvester (`RKE2` + `KubeVirt` + `Longhorn`)](https://harvesterhci.io/)** inside Rancher multi-cluster environments.
- **Want Immutable Zero-SSH Bare Metal &amp; Sovereign Cloud Density?**: Pair **[Talos Linux](https://github.com/siderolabs/talos)** + **KubeVirt** + **`Rook-Ceph`** (or **[Cozystack](https://cozystack.io/)** with `Kamaji`) to eliminate hypervisor licensing while automating multi-tenant `KaaS` ([Cluster API Providers](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-infrastructure-providers-dedicated-cloud-and-bare-metal-vs-hosted-control-planes)).

### Official Documentation and References (1)

- **[Red Hat OpenShift Virtualization](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization)** · **[OpenShift 5 Overview](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)** · **[What is New in OpenShift Virtualization 5](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5)** · **[`openshift/hypershift`](https://github.com/openshift/hypershift)** — Red Hat OCP 5 virtualization, Autopilot Day-1, Hyper-V direct migration, and HyperShift HCPs.
- **[`kubev2v/forklift` (Konveyor Forklift / MTV)](https://github.com/kubev2v/forklift)** — Upstream migration toolkit moving VMware vSphere, Hyper-V, and OpenStack VMs onto KubeVirt.
- **[SUSE Harvester HCI Website](https://harvesterhci.io/)** · **[Harvester Documentation](https://docs.harvesterhci.io/)** · **[`harvester/harvester`](https://github.com/harvester/harvester)** · **[RKE2 Documentation](https://docs.rke2.io/)** — Open-source `RKE2` + KubeVirt + Longhorn hyperconverged infrastructure.
- **[Talos Linux Website](https://www.talos.dev/)** · **[`siderolabs/talos`](https://github.com/siderolabs/talos)** · **[Cozystack PaaS](https://cozystack.io/)** — Immutable API-driven Kubernetes OS and open-source Talos + KubeVirt + Kamaji PaaS stack.
- **[Cluster API Provider Proxmox (`CAPMOX`)](https://github.com/ionos-cloud/cluster-api-provider-proxmox)** — Declarative Kubernetes cluster orchestration atop Proxmox VE.

*Cross-Linked Hubs: [OpenShift 5 Resource Hub](ocp5.md) · [Private Cloud Solutions](private-cloud-solutions.md) · [Kubernetes Storage (`Rook-Ceph` vs. `Longhorn`)](kubernetes-storage.md#architectural-blueprint-kubernetes-storage-comparison-rook-ceph-vs-longhorn-openebs-and-cloud-csi-drivers) · [Cluster API Infrastructure Providers](kubernetes-operators-controllers.md#architectural-blueprint-cluster-api-provider-comparison-dedicated-multi-cloud-and-bare-metal-vs-hosted-kaas).*


## Application Delivery

### Developer Platforms

#### Vmware Tanzu

  - **(2022)** [zdnet.com: VMware brings Tanzu Application Platform into GA to ease Kubernetes adoption](https://www.zdnet.com/article/vmware-brings-tanzu-application-platform-into-ga-to-ease-kubernetes-adoption) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — News of VMware's general availability announcement of Tanzu Application Platform (TAP). TAP serves as an enterprise-grade PaaS (Platform-as-a-Service) overlay on Kubernetes, packaging cloud-native buildpacks, API portals, Cartographer supply chains, and security scanning tools to deliver a streamlined developer experience.
## Architectural Foundations

### Demos

#### Kubernetes Demos

  - [itnext.io: Kubernetes Journey — Up and running out of the cloud — How to setup the Masters using kubeadm bootstrap](https://itnext.io/kubernetes-journey-up-and-running-out-of-the-cloud-how-to-setup-the-masters-using-kubeadm-9a496a14fbc1?gi=7f135b166a22) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes Journey — Up and running out of the cloud — How to setup the Masters using kubeadm bootstrap covering Kubernetes Demos in Demos (itnext.io).
## Clusterapi

  - [itnext.io: Multi-Cloud and Multi-Cluster Declarative Kubernetes Cluster Creation and Management with Cluster API (CAPI — v1alpha3)](https://itnext.io/multi-cloud-and-multi-cluster-declarative-kubernetes-cluster-creation-and-management-with-cluster-6df8efdc2a89?gi=8fe61ee6fa7f) 🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Technical documentation and implementation reference for itnext.io: Multi-Cloud and Multi-Cluster Declarative Kubernetes Cluster Creation and Management with Cluster API (CAPI — v1alpha3) covering ClusterAPI in Kubernetes On Premise (itnext.io).
  - [cncf.io: Kubernetes Cluster API reaches production readiness with version' 1.0](https://www.cncf.io/blog/2021/10/06/kubernetes-cluster-api-reaches-production-readiness-with-version-1-0)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Kubernetes Cluster API reaches production readiness with version' 1.0 covering ClusterAPI in Kubernetes On Premise (cncf.io).
## Databases

### Kubernetes Operators

#### Vmware Tanzu (1)

  - **(2020)** [tanzu.vmware.com: VMware Tanzu SQL: MySQL at Scale Made Easy for Kubernetes](https://blogs.vmware.com/tanzu/vmware-tanzu-sql-mysql-at-scale-kubernetes) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Tanzu SQL provides a robust, operator-driven solution for provisioning and operating MySQL databases within Kubernetes clusters. It automates common lifecycle events such as data replication, high availability clustering, automatic backups, and critical security patching.
## Delivery

### Air-gapped Deployments

#### Zero Trust

  - **(2026)** [==defenseunicorns/zarf==](https://github.com/zarf-dev/zarf) <span class='md-tag md-tag--info'>⭐ 2081</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-7f272ef8" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 10 L 20 2 L 30 12 L 40 2 L 50 3" fill="none" stroke="url(#spark-grad-7f272ef8)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A highly resilient developer tool designed by Defense Unicorns to package, deploy, and manage Kubernetes clusters and cloud-native applications in strictly air-gapped, offline, or secure zero-trust environments. Zarf bundles container registries, Helm charts, binary dependencies, and configurations into a single cryptographically signed archive file, completely removing internet reliance.
## Deploying Kubernetes Cluster With Kubeadm

  - [faun.pub: Configuring HA Kubernetes cluster on bare metal servers with kubeadm. 1/3](https://faun.pub/configuring-ha-kubernetes-cluster-on-bare-metal-servers-with-kubeadm-1-2-1e79f0f7857b?gi=6deba9a0f139) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Configuring HA Kubernetes cluster on bare metal servers with kubeadm. 1/3 covering Deploying Kubernetes Cluster with Kubeadm in Kubernetes On Premise (faun.pub).
## Education

### Kubernetes

#### Training

  - **(2020)** [tanzu.vmware.com: Introducing KubeAcademy Pro: In-Depth Kubernetes Training, Totally Free](https://blogs.vmware.com/tanzu/introducing-kubeacademy-pro-in-depth-kubernetes-training-totally-free)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — KubeAcademy by VMware provides modular education resources and deep-dive technical courses targeting Kubernetes administrators and application developers. It focuses on practical application scaling, cluster security, debugging, and continuous integration concepts.
## Infrastructure

### AI and GPU Computing

#### Vmware Tanzu (2)

  - **(2022)** [dev.to/saintdle: Deploying Nvidia GPU enabled Tanzu Kubernetes Clusters](https://dev.to/saintdle/deploying-nvidia-gpu-enabled-tanzu-kubernetes-clusters-40ma) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — A detailed engineering walkthrough detailing the enablement of Nvidia GPU acceleration within guest Tanzu Kubernetes Grid (TKG) clusters on vSphere. Covers vGPU profiles, driver configuration, and assigning hardware-accelerated nodes to support AI/ML and deep learning workloads.
### Bare Metal

#### Cluster API

  - **(2021)** [thenewstack.io: Provision Bare-Metal Kubernetes with the Cluster API](https://thenewstack.io/provision-bare-metal-kubernetes-with-the-cluster-api) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep dive into utilizing Cluster API for declarative provisioning on physical hardware. The guide details how Cluster API Provider BYOH (Bring Your Own Host) and Metal3 bridge the gap between bare-metal lifecycle management and cloud-like declarative workflows, orchestrating native bare-metal nodes through Kubernetes CRDs.
### Cloud Market

#### Openstack

  - **(2019)** [thenewstack.io: Bad News for Cloud Computing: OpenStack Use Plummets and Discounts Dry Up](https://thenewstack.io/bad-news-for-cloud-computing-openstack-use-plummets-and-discounts-dry-up) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — An analytical piece detailing the sharp decline in OpenStack market share as public cloud hyperscalers expanded. Live Grounding confirms that OpenStack remains stable only in telecom NFV and niche on-premises private clouds, while generic enterprise deployments have shifted to Kubernetes and hybrid-cloud runtimes.
### Cluster Management

#### Cluster API (1)

  - **(2021)** [==github.com: Cluster API Helm Chart==](https://github.com/kgamanji/cluster-api-helm-chart) <span class='md-tag md-tag--info'>⭐ 57</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-b6a3faaa" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 5 L 20 12 L 30 12 L 40 9 L 50 7" fill="none" stroke="url(#spark-grad-b6a3faaa)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="7" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A community-driven Helm chart designed to package and deploy Cluster API (CAPI) resources and operators inside a management cluster. While it simplified CAPI components deployment via traditional Helm CI/CD pipelines, current production standards in 2026 have shifted entirely to official declarative setups via clusterctl or native GitOps operators, rendering this chart obsolete.
  - **(2021)** [thenewstack.io: Cluster API Offers a Way to Manage Multiple Kubernetes Deployments](https://thenewstack.io/cluster-api-offers-a-way-to-manage-multiple-kubernetes-deployments)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory technical overview of the Kubernetes Cluster API (CAPI) subproject. The article clarifies how CAPI leverages the Kubernetes operator pattern to deliver declarative, API-driven cluster creation, configuration, and management across heterogeneous cloud providers, establishing a unified control plane for multi-cluster operations.
#### Cluster API Providers

  - **(2023)** [==weaveworks/cluster-api-provider-existinginfra==](https://github.com/weaveworks/cluster-api-provider-existinginfra) <span class='md-tag md-tag--info'>⭐ 45</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-14160f2c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 7 L 20 6 L 30 12 L 40 6 L 50 12" fill="none" stroke="url(#spark-grad-14160f2c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="12" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — Formerly known as CAPE, this Cluster API provider enabled declarative cluster bootstrap over pre-existing SSH-accessible infrastructure (bare-metal or legacy virtual machines). Following the shutdown of Weaveworks in 2024, the project was officially archived, yet it continues to serve as an engineering reference for building custom SSH-driven infrastructure control loops.
#### Gitops

  - **(2021)** [piotrminkowski.com: Create and Manage Kubernetes Clusters with Cluster API and ArgoCD](https://piotrminkowski.com/2021/12/03/create-kubernetes-clusters-with-cluster-api-and-argocd)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive technical guide showcasing the integration of Cluster API and ArgoCD to manage the infrastructure lifecycle through a GitOps model. The author demonstrates declarative target cluster definitions stored in Git, allowing ArgoCD to reconcile and trigger Cluster API operators on a management cluster for automated target cluster deployments.
### Cluster Provisioning

#### Bare Metal (1)

  - **(2026)** [==poseidon/typhoon==](https://github.com/poseidon/typhoon) <span class='md-tag md-tag--info'>⭐ 2055</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-3a94433d" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 9 L 20 9 L 30 5 L 40 11 L 50 3" fill="none" stroke="url(#spark-grad-3a94433d)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[HCL CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Typhoon is a minimalist, secure, and performant bare-metal and multi-cloud Kubernetes distribution built entirely with Terraform. It bootstraps standard, upstream CNCF-compliant Kubernetes onto Flatcar Container Linux (and historically CoreOS), providing an excellent reference model for git-driven infrastructure without vendor lock-in.
#### Legacy Tooling

  - **(2021)** [==**k8s-tew**==](https://github.com/darxkies/k8s-tew) <span class='md-tag md-tag--info'>⭐ 307</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-79ea7d28" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 6 L 20 3 L 30 8 L 40 10 L 50 10" fill="none" stroke="url(#spark-grad-79ea7d28)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="10" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ GPL-3.0</span> <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — "Kubernetes The Easy Way" (k8s-tew) was a shell wrapper and declarative configuration tool designed to bypass the complex manual configuration steps associated with bootstrapping clusters via kubeadm. With the mature advancement of declarative Cluster API patterns and standard distribution installers, this repository is now obsolete and serves only historical reference value.
### Container Runtimes

#### Sandboxing

  - **(2021)** [==Kata Containers on MicroK8s==](https://github.com/didier-durand/microk8s-kata-containers) <span class='md-tag md-tag--info'>⭐ 35</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-ab473c19" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 10 L 20 4 L 30 10 L 40 7 L 50 12" fill="none" stroke="url(#spark-grad-ab473c19)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="12" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — A community repository providing integration instructions and configurations to run Kata Containers within a Canonical MicroK8s environment. This architecture allows security teams to deploy hardware-isolated, hypervisor-sandboxed container runtimes (using QEMU or Cloud Hypervisor) inside lightweight local clusters, resolving tenant isolation concerns in multi-tenant environments.
### Datacenter

#### AI Factories

  - **(2026)** [**Achieve Productive AI Capacity Faster and More Predictably with NVIDIA DSX POD**](https://developer.nvidia.com/blog/achieve-productive-ai-capacity-faster-and-more-predictably-with-nvidia-dsx-pod) <span class='md-tag md-tag--warning'>[EN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[AI-FACTORY]</span> <span class='md-tag md-tag--primary'>[DATACENTER]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[HARDWARE]</span> <span class='md-tag md-tag--primary'>[INFRASTRUCTURE]</span> — NVIDIA DSX POD is a factory-built reference design that pre-integrates rack-scale AI infrastructure into shipping containers for exhaustive validation prior to site delivery. Aligning with the NVIDIA Vera Rubin platform, it defines coordinated requirements across compute, networking, liquid cooling, and 800V DC power delivery. This containerized approach accelerates AI factory deployments by moving complex integration into controlled environments, allowing operators to rapidly expand capacity with predictable software optimization.
### Hybrid Cloud

#### Gitops (1)

  - **(2021)** [Kubernetes GitOps with Azure Arc and Charmed Kubernetes](https://canonical.com/blog/gitops-with-azure-arc-and-charmed-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical case study showcasing hybrid cloud management by linking Canonical's Charmed Kubernetes clusters with Microsoft Azure Arc. It details how Azure Arc acts as an overlay management plane, allowing administrators to push unified GitOps policies, access controls, and application resources to on-premises Charmed clusters.
### Kubernetes Distributions

#### Automated Operations

  - **(2026)** [Charmed Kubernetes](https://ubuntu.com/kubernetes/charmed-k8s) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Canonical's enterprise Kubernetes distribution orchestrated using Juju Charms. This platform automates deployment, scaling, lifecycle management, and day-2 operations of multi-cloud Kubernetes clusters using modular, declarative software models, ensuring easy integration with Ceph, OpenStack, and major public clouds.
#### Custom Installers

  - **(2026)** [kurl.sh](https://kurl.sh) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An open-source online utility and framework designed to construct custom, production-ready, air-gapped Kubernetes distribution installers. Replicated/kurl aggregates chosen components (like CNIs, storage, and registries) into a single bash-driven installer script to facilitate simple downstream application deliveries.
#### Edge and Iot

  - **(2026)** [==K0s - Zero Friction Kubernetes==](https://github.com/k0sproject/k0s) <span class='md-tag md-tag--info'>⭐ 6571</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-e23c48a1" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 5 L 20 2 L 30 2 L 40 3 L 50 5" fill="none" stroke="url(#spark-grad-e23c48a1)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — The official open-source repository for the k0s Kubernetes distribution. Features active enterprise-grade developer tracks, offering built-in advanced networking plugins (Calico CNI, Kube-router), support for virtualized control planes, and automated bootstrapping tools without external dependencies.
  - **(2023)** [==xiaods/k8e==](https://github.com/xiaods/k8e) <span class='md-tag md-tag--info'>⭐ 514</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-93a7dc4f" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 3 L 10 7 L 20 11 L 30 8 L 40 13 L 50 4" fill="none" stroke="url(#spark-grad-93a7dc4f)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="4" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A lightweight Kubernetes distribution (k8e, standing for "k8s easy") modeled after K3s but strictly adhering to standard upstream components. It is tailored for low-resource edge architectures, CI environments, and hobbyist networks requiring low memory profiles and simple setups.
  - **(2026)** [**Microk8s**](https://canonical.com/microk8s) <span class='md-tag md-tag--warning'>[GO CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Canonical's lightweight, zero-ops Kubernetes distribution designed for developers, IoT devices, and edge computing. MicroK8s is packaged as a single snap package with automatic updates, high-availability clustering, and a modular architecture that supports one-click deployment of common add-ons like Istio, Knative, and GPU acceleration.
  - **(2026)** [k0s](https://k0sproject.io) <span class='md-tag md-tag--warning'>[GO CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Mirantis' zero-friction, single-binary Kubernetes distribution. Designed to operate across any cloud, hybrid, or edge infrastructure, k0s packages all control plane and node dependencies in a single executable, drastically simplifying lifecycle maintenance, upgrading, and operational footprint.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2020)** [infoq.com: Mirantis Announces k0s, a New Kubernetes Distribution](https://www.infoq.com/news/2020/12/k0s-kubernetes-distribution)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A retrospective announcement of Mirantis' launch of k0s. Highlighted its zero-friction approach, multi-master architectural patterns with a decentralized control plane, and its capability to run isolated control planes separate from application workload nodes.
    - **(2020)** [thenewstack.io: Deploy a Kubernetes Cluster on Ubuntu Server with Microk8s](https://thenewstack.io/deploy-a-kubernetes-cluster-on-ubuntu-server-with-microk8s)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A step-by-step guide outlining how to install, configure, and scale MicroK8s on an Ubuntu Server environment. It demonstrates the simplicity of setting up multi-node local clusters with high availability (dqlite-backed control planes) using snap commands.
    - **(2020)** [thenewstack.io: Deploy Microk8s and the Kubernetes Dashboard for K8s Development](https://thenewstack.io/deploy-microk8s-and-the-kubernetes-dashboard-for-k8s-development)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical tutorial covering the setup of Canonical's MicroK8s on local environments coupled with the enablement of the official Kubernetes Web UI (Dashboard). The guide details how MicroK8s' single-command add-on framework simplifies cluster observability and bootstrapping for developers.

#### Enterprise Distributions

  - **(2026)** [OKD](https://okd.io) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — The community-backed, open-source upstream counterpart to Red Hat OpenShift. OKD integrates Kubernetes with core Linux container tools (like Fedora CoreOS) to offer a complete self-managing, multi-tenant container platform designed for declarative applications, CI/CD, and simplified enterprise operations.
#### Market Landscapes

  - **(2022)** [infoworld.com: 6 Kubernetes distributions leading the container revolution](https://www.infoworld.com/article/2266054/6-kubernetes-distributions-leading-the-container-revolution.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comparative market overview focusing on major commercial Kubernetes platforms driving enterprise cloud-native architecture. Evaluates core features of Red Hat OpenShift, VMware Tanzu Grid, Rancher Kubernetes Engine (RKE), Mirantis Kubernetes Engine, Docker Enterprise, and Canonical Kubernetes, contrasting their operational models and target markets.
#### Selection Criteria

  - **(2021)** [acloudguru.com: Which Kubernetes distribution is right for you?](https://www.pluralsight.com/resources/blog/cloud/which-kubernetes-distribution-is-right-for-you)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An analytical guide comparing various Kubernetes distributions (including EKS, GKE, AKS, OpenShift, Rancher, and lightweight distributions like K3s) based on business needs, deployment environments, operational overhead, and budget. It guides enterprise architects in matching target environments with appropriate vendor or vanilla offerings.
### Training and Enablement

#### Educational Content

  - **(2024)** [kube.academy/pro 🌟](https://kube.academy/pro)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A premier education and certification program developed by VMware Tanzu focusing on core Kubernetes principles, multi-cluster management, networking, and security. Curated for intermediate and advanced engineers, offering deep technical tracks and real-world architectures.
#### Interactive Labs

  - **(2026)** [VMware hands-on Labs 🌟](https://labs.hol.vmware.com/HOL)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A highly rated, free cloud-based interactive training platform provided by Broadcom/VMware. It allows platform engineers and administrators to gain hands-on operational experience with VMware Tanzu, vSphere with Kubernetes, NSX-T, and modern multicloud management tools without needing local hardware.
### Virtualization

#### Vmware Tanzu (3)

  - **(2020)** [**VMware vSphere 7 with Kubernetes** - Project Pacific](https://www.vmware.com/products/cloud-infrastructure/vsphere) <span class='md-tag md-tag--warning'>[PROPRIETARY CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — A transformative enterprise initiative (Project Pacific) that embedded native Kubernetes capabilities directly into the ESXi hypervisor. vSphere with Tanzu enables virtualization administrators to manage VMs and native Tanzu Kubernetes Grid (TKG) guest clusters inside a single vSphere Client interface, converging IT operations.
  - **(2020)** [cormachogan.com: A first look at vSphere with Kubernetes in action](https://cormachogan.com/2020/04/01/a-first-look-at-vsphere-with-kubernetes-in-action)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A hands-on architectural exploration of the early vSphere with Kubernetes implementation. The post walks through supervisor cluster enablement, native vSphere Pods execution, storage class integration with VMware CNS (Cloud Native Storage), and basic network policies.
  - **(2020)** [cormachogan.com: Building a TKG Cluster in vSphere with Kubernetes](https://cormachogan.com/2020/04/07/building-a-tkg-guest-cluster-in-vsphere-with-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep technical guide demonstrating how to declare and bootstrap Tanzu Kubernetes Grid (TKG) workload clusters (guest clusters) inside a vSphere supervisor cluster. Explains the underlying declarative custom resource definition (CRD) configurations matching Cluster API mechanics.
## Kubernetes (1)

### Operations

#### Productivity

  - **(2021)** [Kubernetes productivity tips and tricks 🌟](https://www.theodo.com/en-fr/blog)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practitioner's guide to enhancing CLI-based Kubernetes productivity. It explores advanced setups such as custom shell autocompletion, kubectx/kubens utilities, smart aliases, and log-tailing helpers designed to reduce cognitive overhead during real-time incident responses.
## Kubernetes Operations

### Operators and Multi-tenancy

#### Hosted Control Planes

  - **(2026)** [==clastix/kamaji: Build and operate Kubernetes at scale with Control-Plane-as-Pods==](https://github.com/clastix/kamaji) <span class='md-tag md-tag--info'>⭐ 2114</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-917b0f83" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 12 L 20 10 L 30 13 L 40 5 L 50 5" fill="none" stroke="url(#spark-grad-917b0f83)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Kamaji turns any Kubernetes management cluster into a high-density Kubernetes-as-a-Service (KaaS) control plane factory by running each tenant kube-apiserver, controller-manager, and scheduler as lightweight Pods backed by a shared multi-tenant etcd, PostgreSQL, or MySQL/NATS datastore. Paired with Cluster API providers (CAPK/KubeVirt, Metal3, or BYOH) and Konnectivity tunnels, it eliminates three dedicated control-plane VMs per tenant cluster and accelerates API provisioning to sub-minute readiness.
## Kubernetes Platforms

### Mirantis

#### Enterprise

  - **(2020)** [Mirantis Docker Enterprise 3.1+ with Kubernetes](https://www.mirantis.com/software/mirantis-kubernetes-engine) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Formerly Docker Enterprise, Mirantis Kubernetes Engine (MKE) provides enterprise-ready cluster deployment capabilities utilizing either Kubernetes or Swarm orchestrators. It features integrated identity management, safe private image registries, and granular role-based security tooling.
### Rancher

#### Multi-cluster

  - **(2026)** [Rancher: Enterprise management for Kubernetes](https://nubenetes.com/rancher) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Rancher is a unified platform for managing multi-cluster, heterogeneous Kubernetes deployments across diverse cloud providers and bare metal hosts. It simplifies operational management by providing centralized authentication, unified RBAC access, structured audit logs, and simplified Helm catalog deployments.
### Red Hat Openshift

#### Enterprise (1)

  - **(2026)** [Openshift Container Platform](https://nubenetes.com/openshift) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Red Hat OpenShift is a premier enterprise-grade hybrid cloud Kubernetes application platform. It adds out-of-the-box developer tooling, integrated security standards, cluster virtualization, internal registry configurations, and Operator-based life cycle management directly over raw Kubernetes.
## Kubevirt And Bare Metal

  - **(2026)** [Rebuilding a 2,500-VM test lab on KubeVirt: Keeping IPMI provisioning with KubeVirtBMC](https://www.cncf.io/blog/2026/12/03/rebuilding-2500-vm-test-lab-on-kubevirt) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Production case study detailing an in-place migration of 2,500 test VMs across 300 physical hosts from VMware vSphere to KubeVirt, Metal3, Forklift, and KubeVirtBMC.
## Networking

### CNI Plugins

#### Overlay Networks

  - **(2024)** [==github: Weave Net - Weaving Containers into Applications==](https://github.com/weaveworks/weave) <span class='md-tag md-tag--info'>⭐ 6604</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-d5161111" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 10 L 20 10 L 30 7 L 40 2 L 50 5" fill="none" stroke="url(#spark-grad-d5161111)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — Weave Net is a widely adopted container CNI plugin that creates an autonomous peer-to-peer overlay network with no external database requirements. The repository was archived by Weaveworks in 2024, prompting enterprise engineering teams to migrate to active, high-performance CNIs like Cilium (eBPF-driven) or Calico.
### Service Mesh

#### Vmware Tanzu (4)

  - **(2020)** [blogs.vmware.com: VMware Tanzu Service Mesh, built on VMware NSX is Now Available!](https://blogs.vmware.com/networkvirtualization/2020/03/vmware-tanzu-service-mesh-built-on-vmware-nsx-is-now-available.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Announcement of VMware Tanzu Service Mesh (TSM), an Istio-based commercial service mesh integrated with VMware NSX. TSM delivers end-to-end traffic management, zero-trust security policies, cross-cluster connectivity, and deep API observability across hybrid and multi-cloud Kubernetes deployments.
## Observability

### Dashboards

#### Developer Tooling

  - **(2023)** [==vmware-tanzu/octant==](https://github.com/vmware-archive/octant) <span class='md-tag md-tag--info'>⭐ 6234</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-748690fb" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 4 L 20 4 L 30 3 L 40 13 L 50 5" fill="none" stroke="url(#spark-grad-748690fb)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — Octant was an open-source, extensible developer dashboard designed to visualize local and remote Kubernetes cluster states, resource dependencies, and logs. Project development was officially archived in 2023 as developers shifted to other open-source or commercial alternatives like Lens, OpenLens, and K9s.
## Platform and Site Reliability

### DevOps

#### State Of DevOps. Googles DevOps Research And Assessment DORA

  - [itprotoday.com: Google DORA Report Details Best Practices to Speed DevOps](https://www.techtarget.com/it-strategy/answer/ITPro-Today-Network-Computing-IoT-World-Today-combine-with-TechTarget) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Technical documentation and implementation reference for itprotoday.com: Google DORA Report Details Best Practices to Speed DevOps covering State of DevOps. Googles DevOps Research and Assessment DORA in DevOps (techtarget.com).
## Provisioning

### Ansible

#### Advanced Infrastructure

  - **(2024)** [==krd==](https://github.com/electrocucaracha/krd) <span class='md-tag md-tag--info'>⭐ 39</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-591523b5" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 8 L 20 13 L 30 12 L 40 12 L 50 8" fill="none" stroke="url(#spark-grad-591523b5)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="8" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[SHELL/ANSIBLE CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — The Kubernetes Reference Deployment (KRD) leverages Ansible playbooks and shell scripts to automate multi-node cluster provisioning with advanced network architectures, hardware acceleration (SR-IOV), nested VM hypervisors, and distributed storage engines.
#### Development Environments

  - **(2024)** [==github.com/bluxmit: Kubespray Workspace==](https://github.com/bluxmit/alnoda-workspaces) <span class='md-tag md-tag--info'>⭐ 1361</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-4121a536" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 4 L 10 4 L 20 5 L 30 6 L 40 10 L 50 5" fill="none" stroke="url(#spark-grad-4121a536)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--critical' title='Restrictive or strong-copyleft license'>⚖️ AGPL-3.0</span> <span class='md-tag md-tag--warning'>[DOCKER/SHELL CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A containerized development sandbox and workspace designed to streamline the execution of Kubespray and Ansible playbooks, ensuring dependency insulation and tool consistency across local machine environments.
#### Enterprise Playbooks

  - **(2026)** [==**Kubespray**==](https://github.com/kubernetes-sigs/kubespray) <span class='md-tag md-tag--info'>⭐ 18817</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-6edab0e1" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 9 L 10 7 L 20 11 L 30 9 L 40 8 L 50 5" fill="none" stroke="url(#spark-grad-6edab0e1)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[PYTHON/ANSIBLE CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — The industry standard Ansible automation framework for deploying enterprise-ready, production-grade clusters. Combining Kubeadm with highly flexible, battle-tested playbooks, it handles network policy deployment (CNIs like Calico/Cilium), storage classes, node lifecycle operations, and multi-distribution OS configurations.
#### Guides

  - **(2021)** [adamtheautomator.com/kubespray: Conquer Kubernetes Clusters with Ansible Kubespray](https://adamtheautomator.com/kubespray)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical troubleshooting handbook detailing how to configure Ansible inventories, override default deployment parameters, and run Kubespray deployment playbooks successfully against physical or virtual hosts.
  - **(2020)** [redhat.com: An introduction to Kubespray](https://www.redhat.com/en/blog/kubespray-deploy-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory Red Hat guide summarizing how Kubespray leverages Ansible to abstract system-level provisioning tasks, allowing teams to declare cluster configurations and scaling strategies across mixed on-premises and multi-cloud environments.
#### Media

  - **(2020)** [youtube: OpenShift Commons En Vivo - KubeInit con Maria Bracho, Scott McCarty, and Carlos Camacho (Red Hat, Spanish) 🌟](https://www.youtube.com/watch?v=9_6H7Ahsdm4&ab_channel=OpenShift) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A video presentation detailing the internal architecture of KubeInit. Red Hat engineers demonstrate dynamic provisioning of nested virtual environments to accelerate local sandbox deployments of enterprise OpenShift platforms.
#### Roles

  - **(2026)** [==Ansible Role - Kubernetes (Jeff Geerling)==](https://github.com/geerlingguy/ansible-role-kubernetes) <span class='md-tag md-tag--info'>⭐ 626</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-ba0c4ff3" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 12 L 20 7 L 30 3 L 40 9 L 50 11" fill="none" stroke="url(#spark-grad-ba0c4ff3)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="11" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Jeff Geerling's highly popular, community-standard Ansible role designed to automate core system dependencies, swap disabling, package installations, and initial Kubeadm commands on Debian and RedHat distributions, simplifying playbooks deployment.
### Bare Metal (2)

#### Comparison

  - **(2020)** [thenewstack.io: Kubernetes on Bare Metal vs. VMs: It’s Not Just Performance](https://thenewstack.io/kubernetes-on-bare-metal-vs-vms-its-not-just-performance)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — A comparative analysis dissecting the operational trade-offs of deploying Kubernetes directly on bare metal versus utilizing virtualized hypervisors. Outlines performance gains, networking simplicity, compute overhead, and isolation profiles that dictate platform selection.
#### Scale Stories

  - **(2020)** [linecorp.com: Building Large Kubernetes Clusters with **Caravan**](https://engineering.linecorp.com/en/blog/building-large-kubernetes-clusters) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — An engineering blog post by Line Corporation detailing Caravan, their proprietary bare-metal bare-metal lifecycle orchestration tool. Covers bare-metal host discovery, automated OS deployments, and high-availability operations handling thousands of production nodes.
#### Strategy

  - **(2021)** [containerjournal.com: When Kubernetes-as-a-Service Doesn’t Cut It](https://cloudnativenow.com/features/when-kubernetes-as-a-service-doesnt-cut-it)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the operational and economic conditions where off-the-shelf Kubernetes-as-a-Service platforms fall short. Highlights constraints around custom hardware drivers, performance requirements, data sovereignty, and custom routing options that force organizations toward self-managed bare-metal solutions.
  - **(2020)** [containerjournal.com: Deploying Kubernetes on Bare Metal](https://cloudnativenow.com/features/deploying-kubernetes-on-bare-metal)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An architecture-level examination of building out Kubernetes clusters directly on raw physical hardware. Explores the complexities of dynamic volume provisioning, API load balancing, manual host bootstrapping, and CNI integration compared to cloud environments.
### Bootstrapping

#### AWS

  - **(2022)** [==Kubernetes The Hard Way: AWS Edition==](https://github.com/prabhatsharma/kubernetes-the-hard-way-aws) <span class='md-tag md-tag--info'>⭐ 672</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-6a9e6015" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 9 L 20 8 L 30 12 L 40 13 L 50 7" fill="none" stroke="url(#spark-grad-6a9e6015)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="7" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An educational repository porting 'Kubernetes the Hard Way' directly onto AWS infrastructure. Step-by-step documentation on manually creating VPCs, Security Groups, EC2 nodes, and manually compiling and executing cluster daemons.
#### Container Runtimes (1)

  - **(2021)** [thenewstack.io: How to Deploy Kubernetes with Kubeadm and containerd](https://thenewstack.io/how-to-deploy-kubernetes-with-kubeadm-and-containerd)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical deployment guide focusing on initializing Kubeadm-driven clusters using containerd as the underlying Container Runtime Interface (CRI) instead of Docker. Explains config setup, namespace settings, and systemd integration.
#### Core Engine

  - **(2026)** [==Kubernetes Cluster with **Kubeadm**==](https://github.com/kubernetes/kubeadm) <span class='md-tag md-tag--info'>⭐ 4002</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-119e1510" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 12 L 20 10 L 30 3 L 40 4 L 50 2" fill="none" stroke="url(#spark-grad-119e1510)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The standard bootstrapping engine for establishing conformant clusters, maintained by Kubernetes SIG-Cluster-Lifecycle. It abstracts certificate generation, etcd cluster building, and node onboarding into simplified `kubeadm init` and `kubeadm join` commands. It serves as the foundation for higher-level platform controllers.
#### Guides (1)

  - **(2021)** [mirantis.com: How to install Kubernetes with Kubeadm: A quick and dirty guide](https://www.mirantis.com/blog/how-install-kubernetes-kubeadm)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Mirantis' architectural guide to installing Kubernetes utilizing Kubeadm. Outlines exact host configurations, networking kernel parameter modifications, and container runtime configs needed to establish a conformant control plane.
  - **(2018)** [Setting Up a Kubernetes Cluster on Ubuntu 18.04](https://loves.cloud/setting-up-a-kubernetes-cluster-on-ubuntu-18-04)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — An early tutorial detailing step-by-step master and worker initialization on legacy Ubuntu 18.04 using Kubeadm. Explains system preparation, Docker daemon runtime configuration, and initial CNI deployment steps.
#### Learning

  - **(2026)** [==**Kelsey Hightower: kubernetes the hard way**==](https://github.com/kelseyhightower/kubernetes-the-hard-way) <span class='md-tag md-tag--info'>⭐ 50607</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-94421552" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 4 L 10 2 L 20 7 L 30 4 L 40 3 L 50 5" fill="none" stroke="url(#spark-grad-94421552)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[MARKDOWN/SHELL CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kelsey Hightower's legendary guide for bootstrapping highly available clusters manually without automated installers. It details SSL/TLS certificate generation, etcd cluster builds, and control plane daemon setup (kube-apiserver, kube-scheduler, etc.), representing the gold standard for understanding low-level Kubernetes engineering.
#### Ubuntu

  - **(2021)** [blog.radwell.codes: Provisioning Single-node Kubernetes Cluster using kubeadm on Ubuntu 20.04](https://blog.radwell.codes/2021/05/provisioning-single-node-kubernetes-cluster-using-kubeadm-on-ubuntu-20-04)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A step-by-step workflow focused on configuring a single-node Kubernetes cluster on Ubuntu 20.04 using Kubeadm. Outlines how to untaint the control plane node to enable single-node scheduling for development and resource-constrained test beds.
#### Virtualbox

  - **(2020)** [kosyfrances.com: Using kubeadm to create a Kubernetes 1.20 cluster on VirtualBox with Ubuntu](https://kosyfrances.com/kubernetes-cluster)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A step-by-step local sandboxing guide describing how to set up a multi-node Kubernetes 1.20 cluster on VirtualBox using Ubuntu and Kubeadm. Valuable for local learning, CNI testing, and running sandboxed environments.
### Declarative Infrastructure

#### Core Engine (1)

  - **(2026)** [ClusterAPI](https://cluster-api.sigs.k8s.io) <span class='md-tag md-tag--warning'>[GO/MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The home page of Cluster API (CAPI), a Kubernetes SIG project that implements declarative API-driven cluster management. Utilizing custom controllers and CRDs, CAPI treats clusters, machines, and control planes as native Kubernetes resources, enabling unified multi-cloud infrastructure automation.
### Deployment Tools

#### AWS (1)

  - **(2026)** [==GitHub: Kubernetes Cluster with Kops==](https://github.com/kubernetes/kops) <span class='md-tag md-tag--info'>⭐ 16699</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-3d0a913e" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 7 L 20 10 L 30 6 L 40 4 L 50 5" fill="none" stroke="url(#spark-grad-3d0a913e)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Kubernetes Operations (kops) is a production-grade orchestration tool designed to configure, scale, and manage highly available clusters on public cloud environments. Its declarative structure manages cloud instances, security groups, route tables, and internal etcd scaling configurations directly, primarily focusing on AWS.
#### Comparison (1)

  - **(2020)** [A Comparative Analysis of Kubernetes Deployment Tools: Kubespray, kops, and conjure-up](https://www.altoros.com/blog/404-page-doesnt-exist)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight vs Live Grounding: Originally a comparative study contrasting Kubespray, Kops, and Conjure-up. Live check reveals the URL now returns a 404 error page. However, the historical significance of the comparison remains as a reference point for early multi-cloud orchestration methods.
#### Security

  - **(2020)** [blog.ivnilv.com: Rotating Kops Etcd Certificates](https://blog.ivnilv.com/posts/rotating-kops-etcd-certificates) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical troubleshooting guide mapping out the precise sequence required to rotate internal etcd client and peer certificates within a running, Kops-managed cluster. Addresses avoidance of control plane downtime and potential etcd split-brain scenarios during CA transitions.
#### Ubuntu Stack

  - **(2026)** [**Conjure up**](https://canonical.com/juju) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Curator Insight vs Live Grounding: Canonical's Conjure-up tool was originally developed to orchestrate Juju applications and configure Charmed Kubernetes dynamically. Live status confirms the tool is deprecated and retired, with Canonical directing teams to use direct Juju or MicroK8s setups.
### Gitops (2)

#### Legacy Tools

  - **(2026)** [==Weave Kubernetes System Control - wksctl==](https://github.com/weaveworks/wksctl) <span class='md-tag md-tag--info'>⭐ 387</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-edca5296" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 7 L 20 2 L 30 12 L 40 2 L 50 12" fill="none" stroke="url(#spark-grad-edca5296)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="12" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — Weaveworks' Weave Kubernetes System Control (wksctl) was a GitOps-based tool for cluster creation, configuring infrastructure directly from a declared state stored in git. Curator Insight vs Live Grounding: Following Weaveworks' operational shutdown, this tool has been archived and is considered historical legacy.
#### Media (1)

  - **(2020)** [WKSctl: a Tool for Kubernetes Cluster Management Using GitOps](https://www.infoq.com/news/2020/02/wksctl-kubernetes-gitops)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An InfoQ technical review detailing the core benefits of using WKSctl to manage host infrastructure via GitOps, analyzing how automated controllers handle node upgrades and configurations without manual ssh actions.
### Infrastructure-as-code

#### Exoscale

  - **(2020)** [Autoscalable Kubernetes cluster at Exoscale, using Packer and Terraform](https://github.com/PhilippeChepy/exoscale-kubernetes-crio) <span class='md-tag md-tag--info'>⭐ 2</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-cfa54f7d" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 7 L 20 13 L 30 13 L 40 9 L 50 9" fill="none" stroke="url(#spark-grad-cfa54f7d)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="9" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[HCL/PACKER CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — An IaC blueprint using Packer and Terraform to deploy an auto-scaling cluster on Exoscale with CRI-O. Curator Insight vs Live Grounding: The repository is now inactive, but serves as a historical example of orchestrating custom cloud pools with native container engines.
## Security (1)

### Compliance

#### Vulnerability Management

  - **(2022)** [==MicroK8s & Kubernetes security benchmark from CIS==](https://github.com/didier-durand/microk8s-kube-bench) <span class='md-tag md-tag--info'>⭐ 17</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-68087c20" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 2 L 20 7 L 30 3 L 40 5 L 50 2" fill="none" stroke="url(#spark-grad-68087c20)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An open-source tool adapted from Aqua Security's kube-bench designed to validate Canonical MicroK8s clusters against the Center for Internet Security (CIS) Kubernetes Benchmark. It provides granular compliance auditing of control plane configurations, API security settings, and node compliance profiles directly inside lightweight development or edge clusters.
## Storage

### Stateful Applications

#### Legacy Tooling (1)

  - **(2019)** [Stateful Kubernetes-In-a-Box with Kontena Pharos](https://blog.purestorage.com/stateful-kubernetes-pure-service-orchestrator-kontena-pharos) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical blog post detailing stateful storage solutions in Kubernetes using Pure Service Orchestrator on Kontena Pharos, a lightweight enterprise distribution. With Kontena Pharos discontinued and Pure Storage workflows fully migrated to standard CSI plugins (like Portworx), this remains of historical interest only.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md)

