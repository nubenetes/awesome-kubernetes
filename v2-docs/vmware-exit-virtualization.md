---
type: curation-hub
okf_version: "0.3"
name: "VMware Exit and Enterprise Virtualization"
dimension: "The Container Stack"
resource_count: 37
fresh_2025_2026_count: 35
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/vmware-exit-virtualization.md"
description: "Top VMware Exit & Enterprise Virtualization resources for 2026, AI-ranked: Harvester, kubevirt and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# VMware Exit and Enterprise Virtualization

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>37</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>35</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-vmware-vsphere-8-eogs-october-11-2027-and-enterprise-virtualization-migration">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 37 Links ↓</a><a class="v2-intel-v1" href="/v1/vmware-exit-virtualization/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [Kubernetes On Premise](kubernetes-on-premise.md) · [OCP 5 (Latest)](ocp5.md) · [OpenShift Overview](openshift.md) · [Kubernetes Storage](kubernetes-storage.md) · [Backup & Migrations](kubernetes-backup-migrations.md) · [EU Sovereign Hypervisors](eu-cloud-workloads-stack.md)

## Architectural Blueprint: VMware vSphere 8 EOGS (October 11, 2027) and Enterprise Virtualization Migration

!!! info "The Two-Decision Strategy Ahead of October 11, 2027: Separate Hypervisor Exit From Application Modernization"
    **VMware vSphere 8** (ESXi 8.x, vCenter Server 8.x, vSAN 8.x, and aligned NSX 4.x stacks) reaches **End of General Support (EOGS) on October 11, 2027** — after which standard security patches, maintenance fixes, and hardware enablement stop. Enterprise infrastructure transformations typically require **12–18 months** for assessments, PoCs, hardware/storage alignment, budget approvals, and phased waves. Adopting the **Two-Decision Strategy** — **(1) migrate VMs cleanly off vSphere first without rewriting applications**, and **(2) modernize selectively to containers/AI later on the same unified platform** — eliminates multi-year scope creep while giving teams full control over their 2027–2037 roadmap.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">vSphere 8 EOGS: Oct 11, 2027 · OpenShift Virtualization vs. VCF vs. Harvester / Proxmox / AVS · 5-Stage MTV Migration Factory</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![VMware vSphere 8 EOGS (Oct 11, 2027) and Enterprise Virtualization Migration Blueprint by Nubenetes](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-image }](images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: VMware vSphere 8 EOGS and Enterprise Virtualization Migration" }

  </div>
</div>

### Enterprise Platform Options Ahead of vSphere 8 EOGS (October 11, 2027)

| Architectural Dimension | Red Hat OpenShift Virtualization (`OCP 4/5`) | VMware Cloud Foundation (`VCF`) | SUSE Harvester (`RKE2`) / Talos + KubeVirt | Proxmox VE + Ceph / `PBS` | Cloud Bridges (`AVS` / `GCVE`) &amp; Nutanix AHV |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lifecycle and Support** | Commercial Red Hat SLA; `OCP 5` adds **24-mo standard + up to 5-yr ELC** | Broadcom full-stack subscription renewal (in-ecosystem continuity) | Apache 2.0 OSS (+ optional **Harvester Prime** / Sidero Omni SLA) | AGPLv3 OSS (+ low-cost per-socket Proxmox Enterprise support) | Hyperscaler-managed SDDC SLA (`AVS`/`GCVE`) or Nutanix commercial SLA |
| **VMs and Containers Unified** | **Native single control plane** (`KubeVirt` CNCF Graduated + Pods + AI); optional *Virtualization Engine* SKU | Separate Tanzu/VKS layer atop vSphere/NSX/vSAN | **Native unified** (`RKE2` + `Longhorn` or `Talos` + `Rook-Ceph` + `Kamaji`) | Hypervisor-first KVM/LXC (`CAPMOX` adds K8s declaratively on VMs) | `AVS`/`GCVE`: classic vSphere; `AHV`: Prism + NKP Kubernetes option |
| **Migration Tooling** | **[`MTV` / Konveyor Forklift](https://kubev2v.github.io/forklift-documentation/)** (cold + warm **CBT/VDDK**, `virt-v2v`, OPA preflight) + [`migration-planner`](https://github.com/kubev2v/migration-planner) | In-place vLCM / VCF upgrade (lowest migration effort) | `vm-import-controller` (Harvester) or upstream `Forklift` / `CDI` | Native Proxmox ESXi live import wizard + `ovftool` | HCX / vMotion (`AVS`/`GCVE`, near-zero downtime) or Nutanix Move |
| **Storage and L2 Networking** | `ODF` / `Rook-Ceph` or SAN CSI (**`RWX` raw block** for live migration) + `OVN-K` / `Multus` / `NMState` | vSAN / existing FC &amp; iSCSI SAN + NSX-T | `Longhorn` / `Rook-Ceph` + `Kube-OVN` / `Multus` VLAN trunks | Native ZFS / Ceph / NFS + Linux Bridge / OVS / Proxmox SDN | Managed vSAN (`AVS`/`GCVE`) or Nutanix AOS distributed fabric |
| **Day-2 Automation** | **Ansible Automation Platform**, **Red Hat ACM**, `OADP` + `kubevirt-velero-plugin`, Descheduler | vCenter, VCF Operations/Automation, existing backup ISVs | Rancher UI / Fleet GitOps or `Talos` gRPC API / Terraform | Web UI, `bpg/proxmox` Terraform, `CAPMOX`, native `PBS` backups | Azure/GCP control planes (`AVS`/`GCVE`) or Nutanix Prism Central |
| **Best-Fit Enterprise Profile** | **Regulated enterprises &amp; hybrid estates** unifying VMs, containers, and AI while cutting Broadcom lock-in | Zero-retraining priority when full-stack VCF bundle TCO justifies renewal | Edge, mid-market, EU sovereign DCs &amp; API-first bare-metal teams | SMB / mid-market private DCs seeking maximum hypervisor TCO reduction | Time-boxed `12–36 mo` DC exit bridge or Nutanix-standardized HCI |

### 5-Phase Migration Factory Runway (`12–18 Months` to October 11, 2027)

| Phase | Core Objective | Primary Tooling | Exit Gate |
| :--- | :--- | :--- | :--- |
| **1. Assess and Wave Plan** (`Mo 1–3`) | Discover VM fleet, OS compatibility, vCPU/RAM/IOPS, VLANs, and app dependencies | `RVTools` `.xlsx`, **[`kubev2v/migration-planner`](https://github.com/kubev2v/migration-planner)** (OVA agent) | Signed TCO model, target platform choice, Wave 0/1/2 inventory |
| **2. Target Landing Zone** (`Mo 3–5`) | Stand up bare-metal OpenShift + KubeVirt (`HCO`), storage, and VLAN trunks | `RHCOS`, **[`HCO`](https://github.com/kubevirt/hyperconverged-cluster-operator)**, `ODF` (`RWX`), **[`NMState`](https://github.com/nmstate/kubernetes-nmstate)**, **[`Multus`](https://github.com/k8snetworkplumbingwg/multus-cni)** | Successful live migration, failover, and L2 VLAN smoke tests |
| **3. Pilot and Bulk Waves** (`Mo 5–12+`) | Execute phased cold and warm migrations with automated pre/post hooks | **[`MTV` / `Forklift`](https://github.com/kubev2v/forklift)** (`Provider`, `NetworkMap`, `StorageMap`, `Plan`), **Ansible** | Cutover rollback verified, DNS/IPAM/CMDB synced, app owner sign-off |
| **4. Unified Day-2 Ops** (`Ongoing`) | Operationalize backup, DR, multi-cluster policy, and live-migration balance | **[`OADP`](https://github.com/openshift/oadp-operator)**, **[`kubevirt-velero-plugin`](https://github.com/kubevirt/kubevirt-velero-plugin)**, **ACM**, **[Descheduler](https://github.com/openshift/cluster-kube-descheduler-operator)** | Tested VM restore drill (RPO/RTO met) and fleet alerts live |
| **5. Progressive Modernization** (`Post-Exit`) | Containerize high-change workloads selectively on the **same cluster** | OpenShift GitOps, Gateway API, `OVN-K`, OpenShift AI | Separate ROI business case approved per refactored service |

### Minimal Placeholder Konveyor Forklift / MTV Warm Migration `Plan` Manifest

```yaml
apiVersion: forklift.konveyor.io/v1beta1
kind: Plan
metadata:
  name: wave-1-billing-warm
  namespace: openshift-mtv
spec:
  warm: true # CBT/VDDK incremental precopy minimizes cutover downtime
  targetNamespace: app-billing-prod
  provider:
    source:
      name: vsphere-dc-eu
      namespace: openshift-mtv
    destination:
      name: host
      namespace: openshift-mtv
  map:
    network:
      name: prod-vlan-netmap
      namespace: openshift-mtv
    storage:
      name: odf-rwx-storagemap
      namespace: openshift-mtv
  vms:
    - name: app-billing-vm-01 # Placeholder VM inventory entry
    - name: app-billing-vm-02
```

### What to Notice: Production Pitfalls

- **Do Not Start in Q3 2027:** Enterprise assessments, bare-metal/SAN procurement, budget approvals, PoCs, and maintenance-window cutover waves routinely take **12–18 months**. Treat the next VMware renewal before **October 11, 2027** as the architectural decision gate.
- **`RWX` Raw Block Storage Is Mandatory for Live Migration:** KubeVirt live migration across nodes requires `ReadWriteMany` (`RWX`) raw block CSI (`ODF` / `Rook-Ceph` or validated enterprise SAN CSI). Validate performance and failover behavior in Wave 0 before moving stateful databases or ERP VMs.
- **Pre-Validate L2 VLANs, Windows `virtio`, and VM Backups:** Test `NMState`/`Multus` trunking, VDDK/CBT throughput, `virt-v2v` Windows `virtio` driver injection, and full `OADP` + `kubevirt-velero-plugin` restores **before** Wave 1 cutovers.
- **Never Bundle Hypervisor Exit With Full App Rewrites:** Forcing legacy VM workloads into microservices simultaneously multiplies risk and delays EOGS compliance. Migrate VMs as-is first, then modernize selectively where business velocity justifies containerization.

### Official Documentation and References

- **[Broadcom VMware Product Interoperability and Lifecycle Matrix](https://interopmatrix.broadcom.com/)** · **[Broadcom TechDocs](https://techdocs.broadcom.com/)** · **[VMware Cloud Foundation (VCF)](https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation)** — Official Broadcom lifecycle alignments, vSphere 8 / VCF documentation, and continuity path.
- **[Red Hat OpenShift Virtualization](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization)** · **[Red Hat Virtualization Solutions](https://www.redhat.com/en/solutions/virtualization)** · **[OpenShift 5 Overview](https://www.redhat.com/en/technologies/cloud-computing/openshift-5)** · **[What is New in OpenShift Virtualization 5](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5)** — Official Red Hat platform, Autopilot Day-1, lifecycle, and migration guides.
- **[KubeVirt Official Website](https://kubevirt.io/)** · **[User Guide](https://kubevirt.io/user-guide/)** · **[CNCF Graduated Project](https://www.cncf.io/projects/kubevirt/)** · **[`kubevirt/kubevirt`](https://github.com/kubevirt/kubevirt)** · **[`CDI`](https://github.com/kubevirt/containerized-data-importer)** · **[`HCO`](https://github.com/kubevirt/hyperconverged-cluster-operator)** — Upstream CNCF Graduated virtualization runtime and operators.
- **[Konveyor Forklift (`MTV`) Docs](https://kubev2v.github.io/forklift-documentation/)** · **[`kubev2v/forklift`](https://github.com/kubev2v/forklift)** · **[`forklift-console-plugin`](https://github.com/kubev2v/forklift-console-plugin)** · **[`migration-planner`](https://github.com/kubev2v/migration-planner)** — Open-source RVTools/OVA assessment and bulk migration factory.
- **[Ansible Automation Platform](https://www.redhat.com/en/technologies/management/ansible)** · **[Red Hat ACM](https://www.redhat.com/en/technologies/management/advanced-cluster-management)** · **[OpenShift Data Foundation (`ODF`)](https://www.redhat.com/en/technologies/cloud-computing/openshift-data-foundation)** · **[`oadp-operator`](https://github.com/openshift/oadp-operator)** · **[`kubevirt-velero-plugin`](https://github.com/kubevirt/kubevirt-velero-plugin)** · **[`kubernetes-nmstate`](https://github.com/nmstate/kubernetes-nmstate)** · **[`multus-cni`](https://github.com/k8snetworkplumbingwg/multus-cni)** · **[`cluster-kube-descheduler-operator`](https://github.com/openshift/cluster-kube-descheduler-operator)** — Day-2 operations, `RWX` storage, L2 VLAN networking, live-migration rebalancing, and VM backup/DR.
- **[SUSE Harvester HCI](https://harvesterhci.io/)** · **[Proxmox VE Migration Guide](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE)** · **[Talos Linux](https://www.talos.dev/)** · **[Cozystack](https://cozystack.io/)** · **[Nutanix AHV](https://www.nutanix.com/products/ahv)** · **[Azure VMware Solution (`AVS`)](https://learn.microsoft.com/en-us/azure/azure-vmware/introduction)** · **[Google Cloud VMware Engine (`GCVE`)](https://cloud.google.com/vmware-engine)** — Balanced open-source HCI, KVM, and managed cloud bridge alternatives.

*Cross-Linked Hubs: [Kubernetes On-Premise (`KubeVirt` and Enterprise HCI)](kubernetes-on-premise.md) · [OpenShift 5 Resource Hub](ocp5.md) · [OpenShift Overview](openshift.md) · [Kubernetes Storage (`Rook-Ceph` vs. `Longhorn`)](kubernetes-storage.md) · [Kubernetes Backup and Migrations (`Velero` and `VolSync`)](kubernetes-backup-migrations.md) · [EU Cloud Workloads Stack](eu-cloud-workloads-stack.md).*



## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://interopmatrix.broadcom.com" target="_blank" rel="noopener noreferrer">Broadcom VMware Product Interoperability and Lifecycle Matrix</a></div>
  <p class="v2-pick-card__desc">Official Broadcom/VMware compatibility matrix verifying upgrade paths, component interoperability, and lifecycle alignments across vSphere,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 220 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubev2v/forklift" target="_blank" rel="noopener noreferrer">GitHub: kubev2v/forklift</a></div>
  <p class="v2-pick-card__desc">Core Kubernetes operator controller orchestrating bulk VMware vSphere, Hyper-V, OpenStack, and oVirt VM migrations into KubeVirt / OpenShift...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 11 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubev2v/forklift-console-plugin" target="_blank" rel="noopener noreferrer">GitHub: kubev2v/forklift-console-plugin</a></div>
  <p class="v2-pick-card__desc">OpenShift Web Console UI plugin enabling guided migration planning, real-time VM disk-transfer telemetry, and wave cutover management.</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 12 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubev2v/migration-planner" target="_blank" rel="noopener noreferrer">GitHub: kubev2v/migration-planner</a></div>
  <p class="v2-pick-card__desc">Open-source assessment engine ingesting RVTools .xlsx exports or lightweight OVA collector agents to produce compatibility findings and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubev2v.github.io/forklift-documentation" target="_blank" rel="noopener noreferrer">Konveyor Forklift (Upstream MTV) Official Documentation</a></div>
  <p class="v2-pick-card__desc">Official documentation for the upstream Migration Toolkit for Virtualization (MTV) covering Provider, NetworkMap, StorageMap, and Plan CRDs plus...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubevirt.io/user-guide" target="_blank" rel="noopener noreferrer">KubeVirt Official User Guide</a></div>
  <p class="v2-pick-card__desc">Authoritative upstream documentation covering VirtualMachine / VirtualMachineInstance APIs, live migration, storage/network attachments, hot-plug...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [kubevirt](https://github.com/kubevirt/kubevirt) | CNCF Graduated | 7.2k | 2026-11 | Apache-2.0 | KubeVirt is a graduated CNCF project that allows virtual machines to run natively alongside... |
    | [Harvester](https://github.com/harvester/harvester) | De Facto Standard | 5.2k | 2026-10 | Apache-2.0 | Curator Insight showcases Harvester as a modern open-source HCI built on KubeVirt and... |
    | [multus-cni 🌟](https://github.com/k8snetworkplumbingwg/multus-cni) | Enterprise-Stable | 3k | 2026-11 | Apache-2.0 | A Container Network Interface (CNI) plugin that enables attaching multiple network... |
    | [GitHub: kubevirt/containerized-data-importer (CDI)](https://github.com/kubevirt/containerized-data-importer) | Enterprise-Stable | 545 | 2026-12 | Apache-2.0 | Declarative persistent-storage import, clone, and upload controller ingesting `VMDK`,... |
    | [GitHub: nmstate/kubernetes-nmstate](https://github.com/nmstate/kubernetes-nmstate) | Enterprise-Stable | 294 | 2026-12 | Apache-2.0 | Declarative Kubernetes operator configuring Linux host bridges, NIC bonds, MTU, and L2 VLAN... |
    | [GitHub: kubev2v/forklift](https://github.com/kubev2v/forklift) | De Facto Standard | 220 | 2026-12 | Apache-2.0 | Core Kubernetes operator controller orchestrating bulk VMware vSphere, Hyper-V, OpenStack,... |
    | [GitHub: kubevirt/hyperconverged-cluster-operator (HCO)](https://github.com/kubevirt/hyperconverged-cluster-operator) | Enterprise-Stable | 193 | 2026-12 | Apache-2.0 | Umbrella operator simplifying single-CR installation, upgrades, and lifecycle alignment... |
    | [GitHub: openshift/oadp-operator (OADP)](https://github.com/openshift/oadp-operator) | Enterprise-Stable | 95 | 2026-12 | Apache-2.0 | OpenShift API for Data Protection operator built on Velero providing enterprise backup,... |

<div id="curated-resources" class="v2-resources-start"></div>

## Assessment And Phased Migration Factory MTV And Konveyor Forklift

  - **(2026)** [==Konveyor Forklift (Upstream MTV) Official Documentation==](https://kubev2v.github.io/forklift-documentation) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official documentation for the upstream Migration Toolkit for Virtualization (MTV) covering `Provider`, `NetworkMap`, `StorageMap`, and `Plan` CRDs plus cold and warm CBT/VDDK migration workflows.
  - **(2026)** [==GitHub: kubev2v/forklift==](https://github.com/kubev2v/forklift) <span class='md-tag md-tag--info'>⭐ 220</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Core Kubernetes operator controller orchestrating bulk VMware vSphere, Hyper-V, OpenStack, and oVirt VM migrations into KubeVirt / OpenShift Virtualization with parallel conversions and OPA preflight checks.
  - **(2026)** [==GitHub: kubev2v/migration-planner==](https://github.com/kubev2v/migration-planner) <span class='md-tag md-tag--info'>⭐ 12</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Open-source assessment engine ingesting RVTools `.xlsx` exports or lightweight OVA collector agents to produce compatibility findings and migration-readiness reports (powering OpenShift Migration Advisor).
  - **(2026)** [==GitHub: kubev2v/forklift-console-plugin==](https://github.com/kubev2v/forklift-console-plugin) <span class='md-tag md-tag--info'>⭐ 11</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — OpenShift Web Console UI plugin enabling guided migration planning, real-time VM disk-transfer telemetry, and wave cutover management.
## Red Hat Openshift Virtualization And Kubevirt Core Stack

  - **(2026)** [==KubeVirt Official User Guide==](https://kubevirt.io/user-guide) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span> — Authoritative upstream documentation covering `VirtualMachine` / `VirtualMachineInstance` APIs, live migration, storage/network attachments, hot-plug devices, and GPU passthrough.
  - **(2026)** [==Red Hat OpenShift Virtualization Official Portal==](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official product hub for running Linux and Windows virtual machines side-by-side with containers on a single Kubernetes platform backed by CNCF Graduated KubeVirt, live migration, and unified RBAC.
  - **(2026)** [**CNCF Graduated Project: KubeVirt**](https://www.cncf.io/projects/kubevirt) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Cloud Native Computing Foundation project listing documenting KubeVirt's Graduated maturity status, governance, and third-party security audit posture.
  - **(2026)** [**Red Hat OpenShift Official Blog Channel**](https://www.redhat.com/en/blog/channel/red-hat-openshift) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Continuously updated Red Hat OpenShift engineering blog publishing OpenShift Virtualization architecture guides, release deep dives, and enterprise migration patterns.
  - **(2026)** [**GitHub: kubevirt/containerized-data-importer (CDI)**](https://github.com/kubevirt/containerized-data-importer) <span class='md-tag md-tag--info'>⭐ 545</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-22'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Declarative persistent-storage import, clone, and upload controller ingesting `VMDK`, `qcow2`, `raw`, and OCI containerDisk images directly into Kubernetes PVCs.
  - **(2026)** [**GitHub: kubevirt/hyperconverged-cluster-operator (HCO)**](https://github.com/kubevirt/hyperconverged-cluster-operator) <span class='md-tag md-tag--info'>⭐ 193</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Umbrella operator simplifying single-CR installation, upgrades, and lifecycle alignment across KubeVirt, CDI, networking, and SSP components.
## Vsphere 8 EOGS Timeline And Strategic Decision Framework

  - **(2026)** [==Broadcom VMware Product Interoperability and Lifecycle Matrix==](https://interopmatrix.broadcom.com) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Broadcom/VMware compatibility matrix verifying upgrade paths, component interoperability, and lifecycle alignments across vSphere, vCenter, ESXi, vSAN, NSX, and VCF deployments.
  - **(2026)** [**Broadcom TechDocs for vSphere, vSAN, NSX and VCF**](https://techdocs.broadcom.com) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Broadcom technical documentation portal covering vSphere 8 administration, vLCM desired-state lifecycle management, VCF architecture, and upgrade procedures ahead of October 11, 2027 EOGS.
  - **(2026)** [**Red Hat Virtualization Modernization and VMware Migration Solutions**](https://www.redhat.com/en/solutions/virtualization) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Red Hat strategy hub framing phased VMware workload reassessment, vendor-dependency reduction, and separating VM migration from cloud-native application modernization.
  - **(2026)** [**VMware Cloud Foundation (VCF) Official Product Portal**](https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official overview of Broadcom's full-stack private cloud renewal path unifying vSphere, vSAN, NSX, and Aria operations for organizations choosing in-ecosystem continuity.
## Balanced Platform Alternatives VCF Harvester Proxmox Nutanix And Cloud Bridges

  - **(2026)** [**Cozystack Open-Source Cloud and KubeVirt PaaS**](https://cozystack.io) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Open-source Kubernetes cloud platform combining Talos Linux, KubeVirt, Rook-Ceph, and Kamaji hosted control planes for license-free private cloud infrastructure.
  - **(2026)** [**Google Cloud VMware Engine (GCVE)**](https://cloud.google.com/vmware-engine) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official portal for fully managed VMware private clouds on Google Cloud infrastructure for lifting and shifting existing vSphere estates without immediate refactoring.
  - **(2026)** [**Microsoft Azure VMware Solution (AVS) Introduction**](https://learn.microsoft.com/en-us/azure/azure-vmware/introduction) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official documentation for running managed VMware SDDC clusters natively on Azure bare metal as a rapid data-center exit or time-boxed bridge.
  - **(2026)** [**Proxmox VE Official Migrate to Proxmox VE Guide**](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official wiki documenting direct ESXi storage import wizard, `ovftool`, Windows `virtio` driver steps, and cutover checklists for VMware migrations.
  - **(2026)** [**SUSE Harvester HCI Documentation**](https://docs.harvesterhci.io) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official installation, VLAN networking, Longhorn storage, VM import, and Rancher integration documentation for Harvester HCI clusters.
## Day-2 Operations Networking Storage And Backup

  - **(2026)** [**Red Hat Ansible Automation Platform**](https://www.redhat.com/en/technologies/management/ansible) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Enterprise automation plane integrating pre/post migration hooks (DNS, IPAM, CMDB, ServiceNow, firewall rules) and unified Day-2 lifecycle management across VMs and containers.
  - **(2026)** [**GitHub: nmstate/kubernetes-nmstate**](https://github.com/nmstate/kubernetes-nmstate) <span class='md-tag md-tag--info'>⭐ 294</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-02'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Declarative Kubernetes operator configuring Linux host bridges, NIC bonds, MTU, and L2 VLAN trunks across bare-metal worker nodes for VM network continuity.
  - **(2026)** [**GitHub: openshift/oadp-operator (OADP)**](https://github.com/openshift/oadp-operator) <span class='md-tag md-tag--info'>⭐ 95</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-23'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — OpenShift API for Data Protection operator built on Velero providing enterprise backup, restore, and disaster recovery scheduling for OpenShift workloads and persistent volumes.
  - **(2026)** [**GitHub: openshift/cluster-kube-descheduler-operator**](https://github.com/openshift/cluster-kube-descheduler-operator) <span class='md-tag md-tag--info'>⭐ 84</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-27'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Cluster rebalancing operator that triggers automated KubeVirt live migrations across nodes to maintain balanced CPU, memory, and topology utilization.
  - **(2026)** [**GitHub: kubevirt/kubevirt-velero-plugin**](https://github.com/kubevirt/kubevirt-velero-plugin) <span class='md-tag md-tag--info'>⭐ 50</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-21'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span> — Velero plugin enabling crash-consistent VM and PVC backup/restore orchestration for KubeVirt and OpenShift Virtualization clusters.
## Platform Engineering

### Hyperconverged Infrastructure

  - **(2025)** [==Harvester==](https://github.com/harvester/harvester) <span class='md-tag md-tag--info'>⭐ 5.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-31'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Curator Insight showcases Harvester as a modern open-source HCI built on KubeVirt and Longhorn. Live grounding in 2026 confirms Harvester has fully matured into an enterprise-stable alternative to VMware ESXi, enabling seamless co-habitation of VM and container environments under unified Kubernetes control planes.
### Kubernetes Distributions

  - **(2026)** [**OpenShift blog 🌟**](https://www.redhat.com/en/blog/channel/hybrid-cloud-infrastructure) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official blog sharing product updates, strategies, and engineering insights on hybrid cloud infrastructures. It details native integrations, security baselines, and virtualization upgrades. Essential reading for platform architects designing multi-cluster, multi-cloud enterprise footprints in 2026.
## European Sovereign Cloud and Private Dcs

### Hypervisors Iaas Kubernetes and Sovereign AI

#### Traditional Hypervisors And Post-vmware Modernization

  - **(2026)** [Nutanix AHV Enterprise Hypervisor](https://www.nutanix.com/products/ahv) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Turnkey enterprise KVM-based hyperconverged platform providing Prism Central automation and VMware ESXi migration tooling for risk-averse enterprise private data centers.
  - **(2026)** [Proxmox Virtual Environment (Proxmox VE)](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Open-source European KVM and LXC enterprise virtualization platform (Vienna, Austria) featuring Ceph HCI storage, Software-Defined Networking, live migration, and zero per-core Broadcom lock-in.
  - **(2026)** [SUSE Harvester Hyperconverged Infrastructure](https://harvesterhci.io) 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Kubernetes-native open-source HCI built on KubeVirt and Longhorn, running legacy VMs and modern containers side-by-side in Rancher-managed private data centers.
  - **(2026)** [Talos Linux by Sidero Labs](https://www.talos.dev) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span> — Immutable, API-driven Kubernetes OS eliminating SSH and mutable Linux packages — the gold standard for running secure, declarative Kubernetes on Hetzner bare metal, OVH/Scaleway metal, Proxmox, or colocation.
## Networking

  - **(2025)** [**multus-cni 🌟**](https://github.com/k8snetworkplumbingwg/multus-cni) <span class='md-tag md-tag--info'>⭐ 3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — A Container Network Interface (CNI) plugin that enables attaching multiple network interfaces to a single Kubernetes pod, delegating individual networks to auxiliary CNIs (such as Calico, Flannel, or SR-IOV). It remains the absolute standard in 2026 for high-performance networks, telecom applications, and dual-homed containers.
## Virtualization

  - **(2026)** [**kubevirt**](https://github.com/kubevirt/kubevirt) <span class='md-tag md-tag--info'>⭐ 7.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--success'>[CNCF GRADUATED]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — KubeVirt is a graduated CNCF project that allows virtual machines to run natively alongside standard container workloads on Kubernetes. By utilizing KVM virtualization inside Pods, it helps enterprises transition legacy virtual machine applications to modern cloud-native platforms. It has become the de facto standard for hyperconverged infrastructure setups, allowing unified management of containers and VMs.
## OCP 5

### Openshift Container Platform 5 Overview

  - **(2026)** [Red Hat OpenShift 5 Product Overview](https://www.redhat.com/en/technologies/cloud-computing/openshift-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Red Hat product portal for OpenShift 5 covering agentic operations, zero-trust post-quantum security, unified container/VM/AI workloads, and predictable multi-year lifecycles.
### Openshift Virtualization 5 And Unified Workloads

  - **(2026)** [What is New in Red Hat OpenShift Virtualization 5](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official Red Hat deep dive into OpenShift Virtualization 5, introducing Virtualization Autopilot Day-1 baselines, native VM templates, natural-language VM provisioning via Lightspeed, and direct migration from Microsoft Hyper-V.
## Compute and Runtime

  - **(2026)** [kubevirt.io 🌟](https://kubevirt.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — The home page of KubeVirt, a CNCF-graduating project that enables orchestration of VMs and containers within the same Kubernetes engine.
## Platforms

  - **(2024)** [Red Hat Advanced Cluster Management for Kubernetes 🌟](https://www.redhat.com/en/technologies/management/advanced-cluster-management) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Red Hat Advanced Cluster Management (RHACM) for Kubernetes is the premier tool for multi-cluster fleet administration. Based on the open-source Open Cluster Management (OCM) project, it automates bare-metal or cloud provisioned cluster lifecycles, enforces strict declarative security policies (via GitOps), and simplifies cross-cluster networking. It is the enterprise benchmark for orchestrating massive edge, hybrid, or multi-cloud deployments.
## Storage

  - **(2023)** [Red Hat OpenShift Container Storage 4](https://www.redhat.com/en/technologies/cloud-computing/openshift-data-foundation) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Red Hat OpenShift Data Foundation (formerly OpenShift Container Storage 4) delivers software-defined persistent storage engineered for containerized environments. Built on Ceph, Rook, and NooBaa, ODF provides unified block, file, and object storage interfaces directly inside Kubernetes. This architecture simplifies lifecycle operations and enables dynamic provisioning, snapshotting, and disaster recovery across hybrid cloud footprints.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md) | [Demos](./demos.md)

