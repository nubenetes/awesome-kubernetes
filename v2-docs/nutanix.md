---
type: curation-hub
okf_version: "0.3"
name: "Nutanix Cloud Platform, AHV and Kubernetes (NKP)"
dimension: "The Container Stack"
resource_count: 19
fresh_2025_2026_count: 19
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/nutanix.md"
description: "Curated, AI-ranked Nutanix Cloud Platform, AHV & NKP resources for the 2027 Cloud Native architect: top-tier tools, guides and references (The Container Stack)."
search:
  boost: 2
---
# Nutanix Cloud Platform, AHV and Kubernetes (NKP)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>19</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>19</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-vsphere-80-end-of-support-october-2027-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve-and-nutanix-cloud-platform">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 19 Links ↓</a><a class="v2-intel-v1" href="/v1/nutanix/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [VMware Exit & Virtualization](vmware-exit-virtualization.md) · [Kubernetes On Premise](kubernetes-on-premise.md) · [OCP 5 (Latest)](ocp5.md) · [Rancher](rancher.md) · [Terraform / OpenTofu](terraform.md) · [EU Sovereign Hypervisors](eu-cloud-workloads-stack.md)

## Architectural Blueprint: vSphere 8.0 End of Support (October 2027) — VMware VCF 9.x vs. Nutanix AHV vs. Proxmox VE and Nutanix Cloud Platform

!!! info "No One-Size-Fits-All Answer Ahead of October 2027: Match Platform to Storage, SDN and Operational Skills"
    **VMware vSphere 8.0** reaches **End of General Support on October 11, 2027**. Based on **Gartner Distributed Hybrid Infrastructure (DHI)** positioning and core technical capabilities, the top three non-disruptive/mainstream paths are **VMware Cloud Foundation (`VCF 9.x`)**, **Nutanix Cloud Platform (`AHV + AOS + Prism + NKP`)**, and **Proxmox Virtual Environment (`KVM + LXC + Ceph/ZFS`)** — complemented by Kubernetes-converged **Red Hat OpenShift Virtualization 5 (`KubeVirt`)**. Your best choice depends on **existing storage architecture**, **SDN/microsegmentation needs**, **Kubernetes/AI roadmap**, and **operational skill sets**.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">vSphere 8.0 EOGS: Oct 11, 2027 · Gartner DHI: VCF 9.x vs. Nutanix AHV vs. Proxmox VE · Move / NKP / CAPX / Prism MCP</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![vSphere 8.0 End of General Support (Oct 2027): VMware VCF 9.x vs Nutanix AHV vs Proxmox VE by Nubenetes](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-image width="1600" height="1120" }](images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: vSphere 8.0 EOGS Next-Gen DHI Platform Comparison" }

  </div>
</div>

### Gartner DHI and Next-Gen Technical Architecture Matrix (October 2027 Roadmap)

| Criterion | VMware Cloud Foundation (`VCF 9.x`) | Nutanix Cloud Platform (`AHV + AOS + NKP`) | Proxmox VE (`KVM + LXC + Ceph`) | Red Hat OpenShift Virtualization 5 (`KubeVirt`) |
| :--- | :--- | :--- | :--- | :--- |
| **Market Standing** | **Gartner DHI Leader** · Full Private Cloud; deep enterprise footprint &amp; Private AI | **Gartner DHI Leader** · Unified Enterprise HCI; top-rated customer satisfaction | **Top Open-Source Challenger** (`AGPLv3`) · Strong Peer Insights &amp; community | Converged K8s-native virtualization leader (`CNCF Graduated KubeVirt`) |
| **Core Architecture** | `ESXi 9 + vSAN ESA + NSX + NVMe Memory Tiering` + `vCenter 9` | **`AHV` (KVM) + `AOS` CVM Storage (RF2/RF3) + `Prism Central` + `Flow` SDN** | Debian Linux **KVM + LXC + Native Ceph / ZFS** + EVPN/VXLAN SDN | `RHCOS 10` + `KubeVirt` + `ODF` (`Rook-Ceph`) + `OVN-Kubernetes` |
| **Storage and FC SAN Reuse** | `vSAN ESA` **and** existing 3-tier FC/iSCSI SAN arrays | Greenfield NVMe HCI (`AOS`, `Volumes`, `Files`); plan external SAN transition | Ceph/ZFS HCI, NFS, and iSCSI (*verify HA multipath for FC SAN*) | `ODF` / `Rook-Ceph` **or** enterprise FC/iSCSI SAN CSI (`RWX`) |
| **SDN and Security** | Mature **NSX** L2–L7 overlay SDN, microsegmentation &amp; gateways | **[Nutanix Flow](https://www.nutanix.com/products/flow)** overlay VPCs &amp; distributed microsegmentation | Native Proxmox **SDN** (VLAN, VXLAN, BGP EVPN) &amp; datacenter firewall | `OVN-Kubernetes`, `Multus`, `NMState`, NetworkPolicies |
| **Upgrade and Migration** | **In-place upgrade from `vSphere 8.0 U3`** (`vLCM` / VCF Installer) | **Automated [Nutanix Move](https://www.nutanix.com/products/move)** (CBT precopy, auto `VirtIO`, IP retention) | **Built-in native ESXi Import Wizard** + `ovftool` + [`PBS`](https://www.proxmox.com/en/products/proxmox-backup-server/overview) | **[`MTV` / Konveyor Forklift](https://kubev2v.github.io/forklift-documentation/)** (warm CBT/VDDK) |
| **Kubernetes, IaC and AI** | `VKS` (Tanzu), `CAPV`, `vcf`/`vsphere` Terraform, Private AI Foundation | **[`NKP`](https://www.nutanix.com/products/kubernetes-management-platform)**, **[`CAPX`](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix)**, `CSI`/`CCM`, Terraform/Ansible, **`ntnx-api-mcp-server`**, `NAI` | `bpg/proxmox` Terraform/OpenTofu, `CAPMOX`, Talos/RKE2 guest clusters | Single K8s API for VMs + Pods + OpenShift AI + up to `5-yr ELC` |
| **Best Technical Fit** | Zero-disruption continuity, deep `NSX` SDN &amp; Private AI estates | **1-click turnkey HCI + hybrid `NC2`** (AWS/Azure) without Broadcom lock-in | Lightweight Linux/Windows fleets, EU sovereign DCs &amp; DevOps labs | Regulated enterprises consolidating VMs, containers &amp; AI onto one K8s plane |

### 4-Filter Architecture Decision Matrix (Why There Is No One-Size-Fits-All Answer)

| Decision Filter | Choose `VCF 9.x` When | Choose `Nutanix AHV` When | Choose `Proxmox VE` When | Choose `OpenShift Virt 5` When |
| :--- | :--- | :--- | :--- | :--- |
| **1. Storage Architecture** | Retaining large amortized 3-tier FC/iSCSI SAN arrays with zero hardware refresh | Refreshing onto greenfield NVMe HCI nodes with self-healing RF2/RF3 locality | Running flexible ZFS/Ceph/NFS clusters where hardware cost efficiency dominates | Unifying `RWX` SAN CSI or `ODF` (`Rook-Ceph`) across both VMs and Pods |
| **2. SDN Requirements** | Dependent on advanced NSX L4–L7 routing, federation, and audited rule parity | Needing turnkey overlay VPCs and microsegmentation via **Flow** inside Prism | Team prefers open Linux bridges, VXLAN, or BGP EVPN SDN | Running Kubernetes-native `OVN-K` + `Multus` L2 VLAN trunks |
| **3. Operational Skill Sets** | Deep VMware/NSX specialists; zero appetite for retraining before Oct 2027 | Generalist infra ops valuing **1-click Prism** lifecycle upgrades + 24x7 SLA | Strong Debian Linux, KVM, Ceph, and OpenTofu/Terraform automation skills | Platform/GitOps engineers already operating OpenShift / Kubernetes |
| **4. Hybrid and AI Trajectory** | Existing VMware Private AI Foundation and multi-site VCF automation | Hybrid bare-metal **`NC2` on AWS/Azure**, `NKP` (`CAPX`), and `NDB`/`NAI` | Sovereign private DCs, lab/dev fleets, and lightweight guest Kubernetes | Single-API convergence of legacy VMs, microservices, and GPU AI workloads |

### Minimal Placeholder Nutanix IaC (`Terraform` + Cluster API `CAPX`)

```hcl
# Placeholder Terraform reference — nutanix/nutanix provider (v4 API ready)
terraform {
  required_providers {
    nutanix = {
      source  = "nutanix/nutanix"
      version = "~> 2.0"
    }
  }
}

resource "nutanix_virtual_machine" "app_node_01" {
  name                 = "app-worker-01"
  cluster_uuid         = "00000000-0000-0000-0000-000000000001" # Placeholder cluster UUID
  num_vcpus_per_socket = 4
  num_sockets          = 1
  memory_size_mib      = 16384
  nic_list {
    subnet_uuid = "00000000-0000-0000-0000-000000000002" # Placeholder VLAN / Flow VPC UUID
  }
}
```

```yaml
# Placeholder Cluster API Provider Nutanix (CAPX) cluster identity
apiVersion: infrastructure.cluster.x-k8s.io/v1beta1
kind: NutanixCluster
metadata:
  name: prod-nkp-eu-01
  namespace: default
spec:
  prismCentral:
    address: "10.240.0.10" # Placeholder Prism Central VIP
    port: 9440
    credentialRef:
      kind: Secret
      name: nutanix-prism-creds
```

### What to Notice: Production Pitfalls

- **Do Not Buy Nutanix Assuming Full 3-Tier FC SAN Reuse:** Nutanix shines when **compute and `AOS` distributed storage** scale together as turnkey HCI. If you must keep multi-million-euro Fibre Channel arrays for `3–5` more years, benchmark `VCF 9.x` or `OpenShift Virtualization 5` (`SAN CSI RWX`) instead.
- **Pre-Test `Nutanix Move` Drivers, UEFI Secure Boot and Static IPs:** Validate guest `VirtIO` drivers, Windows BitLocker/Secure Boot handling, and CBT throughput inside a Wave 0 pilot cluster before cutting over ERP or domain-controller VMs.
- **Plan `Prism Central`, `Flow` and `Nutanix CSI` Access Modes Early:** Size `Prism Central` HA ahead of `NKP`/`NCM`/`Flow` adoption, and pair **Nutanix Volumes** (`RWO` block for databases) with **Nutanix Files** (`RWX` shared storage) where Kubernetes pods need concurrent mounts.
- **Keep AI Operations Read-Only First:** When connecting AI SRE assistants to Prism Central via **[`nutanix/ntnx-api-mcp-server`](https://github.com/nutanix/ntnx-api-mcp-server)**, keep the default read-only mode enabled with audit logging and RBAC scoping before allowing any mutating automation.

### Official Documentation and References

- **[Nutanix AHV](https://www.nutanix.com/products/ahv)** · **[AOS Distributed Storage](https://www.nutanix.com/products/acropolis)** · **[Prism &amp; Prism Central](https://www.nutanix.com/products/prism)** · **[Nutanix Cloud Manager (`NCM`)](https://www.nutanix.com/products/cloud-manager)** · **[Flow SDN &amp; Microsegmentation](https://www.nutanix.com/products/flow)** · **[The Nutanix Bible](https://www.nutanixbible.com/)** · **[Support &amp; Docs Portal](https://portal.nutanix.com/)** — Core AHV/AOS/Prism architecture and internals.
- **[Nutanix Move](https://www.nutanix.com/products/move)** · **[Nutanix Cloud Clusters (`NC2`)](https://www.nutanix.com/products/nutanix-cloud-clusters)** · **[Nutanix Database Service (`NDB`)](https://www.nutanix.com/products/database-service)** · **[Nutanix Enterprise AI (`NAI`)](https://www.nutanix.com/enterprise-ai)** — VMware migration, hybrid AWS/Azure bare metal, DBaaS, and private GenAI inference.
- **[Nutanix Kubernetes Platform (`NKP`)](https://www.nutanix.com/products/kubernetes-management-platform)** · **[`CAPX`](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix)** · **[`CAREN`](https://github.com/nutanix-cloud-native/cluster-api-runtime-extensions-nutanix)** · **[`csi-plugin`](https://github.com/nutanix/csi-plugin)** · **[`cloud-provider-nutanix`](https://github.com/nutanix-cloud-native/cloud-provider-nutanix)** — Declarative Kubernetes lifecycle, storage, and cloud controller repos.
- **[Terraform Registry (`nutanix/nutanix`)](https://registry.terraform.io/providers/nutanix/nutanix/latest/docs)** · **[`terraform-provider-nutanix`](https://github.com/nutanix/terraform-provider-nutanix)** · **[`nutanix.ansible`](https://github.com/nutanix/nutanix.ansible)** · **[`packer-plugin-nutanix`](https://github.com/nutanix-cloud-native/packer-plugin-nutanix)** · **[`calm-dsl`](https://github.com/nutanix/calm-dsl)** · **[`ntnx-api-mcp-server`](https://github.com/nutanix/ntnx-api-mcp-server)** · **[Nutanix Developer Portal](https://www.nutanix.dev/)** — Multi-IaC, golden image pipelines, and Prism Central v4 MCP Server.
- **[VMware Cloud Foundation (`VCF`)](https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation)** · **[Broadcom TechDocs](https://techdocs.broadcom.com/)** · **[Broadcom Lifecycle Matrix](https://interopmatrix.broadcom.com/)** · **[Proxmox VE Overview](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview)** · **[Proxmox Backup Server (`PBS`)](https://www.proxmox.com/en/products/proxmox-backup-server/overview)** · **[Proxmox ESXi Migration Guide](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE)** · **[`bpg/terraform-provider-proxmox`](https://github.com/bpg/terraform-provider-proxmox)** — Direct VCF 9.x and Proxmox VE peer references.

*Cross-Linked Hubs: [VMware Exit and Enterprise Virtualization](vmware-exit-virtualization.md) · [Kubernetes On-Premise (`KubeVirt` and Enterprise HCI)](kubernetes-on-premise.md) · [OpenShift 5 Resource Hub](ocp5.md) · [Rancher](rancher.md) · [Terraform / OpenTofu](terraform.md) · [EU Cloud Workloads Stack](eu-cloud-workloads-stack.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix-cloud-native/cloud-provider-nutanix" target="_blank" rel="noopener noreferrer">GitHub: nutanix-cloud-native/cloud-provider-nutanix</a></div>
  <p class="v2-pick-card__desc">Official Kubernetes Cloud Controller Manager (CCM) integrating AHV node metadata, topology labels, failure-domain zones, and lifecycle sync with...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix" target="_blank" rel="noopener noreferrer">GitHub: nutanix-cloud-native/cluster-api-provider-nutanix (CAPX)</a></div>
  <p class="v2-pick-card__desc">Upstream declarative Kubernetes Cluster API infrastructure provider automating AHV tenant cluster provisioning, machine rollouts, scaling, and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix-cloud-native/cluster-api-runtime-extensions-nutanix" target="_blank" rel="noopener noreferrer">GitHub: nutanix-cloud-native/cluster-api-runtime-extensions-nutanix (CAREN)</a></div>
  <p class="v2-pick-card__desc">Runtime extension framework powering composable CAPI addons, CNI/CSI bindings, registry mirrors, and automated day-1 cluster bootstrap policies...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix-cloud-native/packer-plugin-nutanix" target="_blank" rel="noopener noreferrer">GitHub: nutanix-cloud-native/packer-plugin-nutanix</a></div>
  <p class="v2-pick-card__desc">Official HashiCorp Packer builder plugin for automating hardened, golden Linux and Windows VM image pipelines directly on Nutanix AHV clusters.</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix/calm-dsl" target="_blank" rel="noopener noreferrer">GitHub: nutanix/calm-dsl</a></div>
  <p class="v2-pick-card__desc">Official Python DSL enabling teams to author, version-control, test, and publish Nutanix Self-Service (Calm) application blueprints through GitOps...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/nutanix/csi-plugin" target="_blank" rel="noopener noreferrer">GitHub: nutanix/csi-plugin</a></div>
  <p class="v2-pick-card__desc">Official Container Storage Interface (CSI) driver exposing Nutanix Volumes (RWO block) and Nutanix Files (RWX shared storage) as dynamic...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [GitHub: nutanix-cloud-native/cloud-provider-nutanix](https://github.com/nutanix-cloud-native/cloud-provider-nutanix) | De Facto Standard | N/A | N/A | N/A | Official Kubernetes Cloud Controller Manager (CCM) integrating AHV node metadata, topology... |
    | [GitHub: nutanix-cloud-native/cluster-api-provider-nutanix (CAPX)](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix) | De Facto Standard | N/A | N/A | N/A | Upstream declarative Kubernetes Cluster API infrastructure provider automating AHV tenant... |
    | [GitHub: nutanix-cloud-native/cluster-api-runtime-extensions-nutanix (CAREN)](https://github.com/nutanix-cloud-native/cluster-api-runtime-extensions-nutanix) | De Facto Standard | N/A | N/A | N/A | Runtime extension framework powering composable CAPI addons, CNI/CSI bindings, registry... |
    | [GitHub: nutanix-cloud-native/packer-plugin-nutanix](https://github.com/nutanix-cloud-native/packer-plugin-nutanix) | De Facto Standard | N/A | N/A | N/A | Official HashiCorp Packer builder plugin for automating hardened, golden Linux and Windows... |
    | [GitHub: nutanix/calm-dsl](https://github.com/nutanix/calm-dsl) | De Facto Standard | N/A | N/A | N/A | Official Python DSL enabling teams to author, version-control, test, and publish Nutanix... |
    | [GitHub: nutanix/csi-plugin](https://github.com/nutanix/csi-plugin) | De Facto Standard | N/A | N/A | N/A | Official Container Storage Interface (CSI) driver exposing Nutanix Volumes (RWO block) and... |
    | [GitHub: nutanix/libvfio-user](https://github.com/nutanix/libvfio-user) | De Facto Standard | N/A | N/A | N/A | Open-source userspace PCI device emulation framework maintained by Nutanix enabling... |
    | [GitHub: nutanix/ntnx-api-mcp-server (Prism Central v4 MCP Server)](https://github.com/nutanix/ntnx-api-mcp-server) | De Facto Standard | N/A | N/A | N/A | Open-source Apache 2.0 Model Context Protocol (MCP) server exposing 1,000+ Nutanix Prism... |

<div id="curated-resources" class="v2-resources-start"></div>

## Vmware Vsphere 8 EOGS Alternatives

  - **(2026)** [==GitHub: nutanix-cloud-native/cloud-provider-nutanix==](https://github.com/nutanix-cloud-native/cloud-provider-nutanix) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Kubernetes Cloud Controller Manager (CCM) integrating AHV node metadata, topology labels, failure-domain zones, and lifecycle sync with upstream Kubernetes.
  - **(2026)** [==GitHub: nutanix-cloud-native/cluster-api-provider-nutanix (CAPX)==](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CAPI]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Upstream declarative Kubernetes Cluster API infrastructure provider automating AHV tenant cluster provisioning, machine rollouts, scaling, and lifecycle management.
  - **(2026)** [==GitHub: nutanix-cloud-native/cluster-api-runtime-extensions-nutanix (CAREN)==](https://github.com/nutanix-cloud-native/cluster-api-runtime-extensions-nutanix) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CAPI]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Runtime extension framework powering composable CAPI addons, CNI/CSI bindings, registry mirrors, and automated day-1 cluster bootstrap policies for Nutanix Kubernetes clusters.
  - **(2026)** [==GitHub: nutanix-cloud-native/packer-plugin-nutanix==](https://github.com/nutanix-cloud-native/packer-plugin-nutanix) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official HashiCorp Packer builder plugin for automating hardened, golden Linux and Windows VM image pipelines directly on Nutanix AHV clusters.
  - **(2026)** [==GitHub: nutanix/calm-dsl==](https://github.com/nutanix/calm-dsl) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GITOPS]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Python DSL enabling teams to author, version-control, test, and publish Nutanix Self-Service (Calm) application blueprints through GitOps CI/CD pipelines.
  - **(2026)** [==GitHub: nutanix/csi-plugin==](https://github.com/nutanix/csi-plugin) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[STORAGE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Container Storage Interface (CSI) driver exposing Nutanix Volumes (RWO block) and Nutanix Files (RWX shared storage) as dynamic Kubernetes PersistentVolumes.
  - **(2026)** [==GitHub: nutanix/libvfio-user==](https://github.com/nutanix/libvfio-user) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open-source userspace PCI device emulation framework maintained by Nutanix enabling isolated, high-performance virtualized device backends for KVM and cloud-native hypervisors.
  - **(2026)** [==GitHub: nutanix/ntnx-api-mcp-server (Prism Central v4 MCP Server)==](https://github.com/nutanix/ntnx-api-mcp-server) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[AI]</span> <span class='md-tag v2-tag-hidden' hidden>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open-source Apache 2.0 Model Context Protocol (MCP) server exposing 1,000+ Nutanix Prism Central v4 API operations to AI agents with live schema resolution, read-only default, audit logging, and air-gap support.
  - **(2026)** [==GitHub: nutanix/nutanix.ansible==](https://github.com/nutanix/nutanix.ansible) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[ANSIBLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official nutanix.ncp Ansible collection delivering idempotent playbooks for Prism Central, AHV VMs, images, Flow networking, security policies, and Day-2 HCI operations.
  - **(2026)** [==GitHub: nutanix/terraform-provider-nutanix==](https://github.com/nutanix/terraform-provider-nutanix) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official source repository for the Nutanix Terraform provider supporting declarative Nutanix Cloud Platform v4 APIs and drift-free infrastructure delivery.
  - **(2026)** [==Nutanix Cloud Clusters (NC2) on AWS and Azure==](https://www.nutanix.com/products/nutanix-cloud-clusters) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYBRID-CLOUD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Hybrid bare-metal deployment model running AOS/AHV/Prism natively on AWS and Microsoft Azure with unified networking, replication, and elastic burst capacity.
  - **(2026)** [==Nutanix Cloud Manager (NCM)==](https://www.nutanix.com/products/cloud-manager) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[FINOPS]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Governance, self-service automation, intelligent operations, security compliance, and FinOps cost-metering layer atop Prism Central for hybrid private and public clouds.
  - **(2026)** [==Nutanix Database Service (NDB)==](https://www.nutanix.com/products/database-service) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DATABASES]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Hybrid DBaaS control plane automating provisioning, patching, copy-data clones, and snapshots for PostgreSQL, SQL Server, Oracle, MySQL, and MongoDB on AHV and NC2.
  - **(2026)** [==Nutanix Flow Virtual Networking and Network Security==](https://www.nutanix.com/products/flow) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[NETWORKING]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[SECURITY]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Software-defined networking (SDN) and distributed microsegmentation engine delivering overlay VPCs, NAT/VPN gateways, and zero-trust application-centric firewall policies inside AHV.
  - **(2026)** [==Nutanix Kubernetes Platform (NKP)==](https://www.nutanix.com/products/kubernetes-management-platform) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — CNCF-conformant Kubernetes lifecycle and multi-cluster fleet management platform built on Cluster API providing GitOps, observability, air-gapped bundles, and hybrid operations across AHV, AWS, Azure, and bare metal.
  - **(2026)** [==Nutanix Move Cross-Hypervisor Migration Tool==](https://www.nutanix.com/products/move) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[MIGRATION]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Automated, agentless migration engine transferring VMs from VMware ESXi, Microsoft Hyper-V, and public clouds into Nutanix AHV and NC2 with CBT incremental precopy, automatic VirtIO driver injection, and minimal cutover downtime.
  - **(2026)** [==Nutanix Prism and Prism Central==](https://www.nutanix.com/products/prism) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Unified control plane for 1-click lifecycle management (LCM), anomaly detection, capacity planning, RBAC, and multi-cluster orchestration across AHV and hybrid NC2 clusters.
  - **(2026)** [==Terraform Registry: Nutanix Official Provider==](https://registry.terraform.io/providers/nutanix/nutanix/latest/docs) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-27' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Canonical Terraform and OpenTofu docs covering v4/v3 resources for AHV VMs, subnets, VPCs, Flow security policies, storage containers, Prism categories, and NDB automation.
## European Sovereign Cloud and Private Dcs

  - **(2026)** [==Nutanix AHV Enterprise Hypervisor==](https://www.nutanix.com/products/ahv) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--primary'>[NUTANIX]</span> <span class='md-tag v2-tag-hidden' hidden>[VIRTUALIZATION]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-22' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Commercial KVM-based enterprise HCI hypervisor (Gartner DHI Leader) included with Nutanix Cloud Infrastructure, offering live migration, HA/DRS, VM-centric security, and 24x7 support outside Broadcom VCF licensing.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [Terraform](./terraform.md) | [AI Agents & MCP](./ai-agents-mcp.md)

