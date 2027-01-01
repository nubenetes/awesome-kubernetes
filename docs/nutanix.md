# Nutanix Cloud Platform, AHV and Kubernetes (NKP)

Dedicated Nubenetes engineering hub for **Nutanix Cloud Platform (`AHV + AOS + Prism + Flow + NKP + NC2`)** — positioned as a **Gartner Distributed Hybrid Infrastructure (DHI) Leader** and turnkey hyperconverged alternative ahead of the **VMware vSphere 8.0 End of General Support (October 11, 2027)** milestone. Covers automated VMware exits via **Nutanix Move**, **Nutanix Kubernetes Platform (`NKP`)** and Cluster API (`CAPX`/`CAREN`), **CSI storage**, **Terraform / Ansible / Packer IaC**, **Nutanix Database Service (`NDB`)**, **Enterprise AI (`NAI`)**, and the official **Prism Central v4 MCP Server**.

1. [vSphere 8.0 EOGS (October 2027) and Nutanix Architecture Overview](#vsphere-80-eogs-october-2027-and-nutanix-architecture-overview)
2. [Prism Central, Cloud Manager (NCM) and Flow SDN Microsegmentation](#prism-central-cloud-manager-ncm-and-flow-sdn-microsegmentation)
3. [VMware vSphere Migration (Nutanix Move) and Hybrid Cloud Clusters (NC2)](#vmware-vsphere-migration-nutanix-move-and-hybrid-cloud-clusters-nc2)
4. [Nutanix Kubernetes Platform (NKP), Cluster API (CAPX) and CSI Storage](#nutanix-kubernetes-platform-nkp-cluster-api-capx-and-csi-storage)
5. [Infrastructure as Code, Prism MCP Server, NDB and Enterprise AI](#infrastructure-as-code-prism-mcp-server-ndb-and-enterprise-ai)
6. [Related Nubenetes Hubs](#related-nubenetes-hubs)

## vSphere 8.0 EOGS (October 2027) and Nutanix Architecture Overview

<center markdown="1">

[![vSphere 8.0 End of General Support (Oct 2027): VMware VCF 9.x vs Nutanix AHV vs Proxmox VE by Nubenetes](/images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg)](/images/nubenetes_vsphere8_eogs_vcf9_nutanix_ahv_proxmox_dhi.svg)

</center>

> **Architectural Blueprint ([V2 Nutanix Cloud Platform Hub](/nutanix/#architectural-blueprint-vsphere-80-end-of-support-october-2027-vmware-vcf-9x-vs-nutanix-ahv-vs-proxmox-ve-and-nutanix-cloud-platform) · [VMware Exit and Virtualization](/vmware-exit-virtualization/)):** Compares the three primary **October 2027 vSphere 8.0 EOGS** platform paths — **VMware Cloud Foundation (`VCF 9.x`)**, **Nutanix Cloud Platform (`AHV + AOS + Prism`)**, and **Proxmox VE (`KVM + LXC + Ceph`)** — across Gartner DHI positioning, storage architecture, SDN, migration tooling, Kubernetes convergence, and operational skill sets.

- **(2026)** [Nutanix AHV Enterprise Hypervisor](https://www.nutanix.com/products/ahv) 🌟 - Commercial KVM-based hypervisor included with Nutanix Cloud Infrastructure, offering native virtualization, live migration, HA/DRS, VM-centric security, and enterprise 24x7 support without separate per-hypervisor licensing.
- **(2026)** [Nutanix Acropolis Operating System (AOS) Distributed Storage](https://www.nutanix.com/products/nutanix-cloud-infrastructure?utm_medium=redirect) 🌟 - Core hyperconverged storage and compute fabric running Controller VMs (CVMs) across cluster nodes with RF2/RF3 redundancy, NVMe data locality, inline deduplication/compression, and self-healing recovery.
- **(2026)** [The Nutanix Bible (Deep Architectural Internals)](https://www.nutanixbible.com/) 🌟 - Canonical technical reference detailing AHV internals, AOS write/read paths, Curator/Stargate/Medusa services, RF2/RF3 resiliency, Flow networking, Prism Central, and hybrid cloud NC2 designs.
- **(2026)** [Nutanix Support and Documentation Portal](https://portal.nutanix.com/) 🌟 - Official Broadcom-independent Nutanix documentation hub containing compatibility matrices, AOS/AHV release notes, security advisories, upgrade paths, and validated hardware reference architectures.

## Prism Central, Cloud Manager (NCM) and Flow SDN Microsegmentation

- **(2026)** [Nutanix Prism and Prism Central](https://www.nutanix.com/products/prism) 🌟 - Unified single-pane-of-glass management plane delivering 1-click lifecycle upgrades (LCM), anomaly detection, capacity planning, RBAC, and multi-cluster orchestration across AHV and hybrid NC2 clusters.
- **(2026)** [Nutanix Cloud Manager (NCM)](https://www.nutanix.com/products/cloud-manager) 🌟 - Governance, self-service automation, intelligent operations, security compliance, and FinOps cost-metering layer built on top of Prism Central for hybrid private and public cloud estates.
- **(2026)** [Nutanix Flow Virtual Networking and Network Security](https://www.nutanix.com/products/flow) 🌟 - Software-defined networking (SDN) and distributed microsegmentation engine delivering isolated overlay VPCs, NAT/VPN gateways, and zero-trust application-centric firewall policies natively inside AHV.
- **(2026)** [GitHub: nutanix/calm-dsl](https://github.com/nutanix/calm-dsl) 🌟 - Official Python DSL enabling infrastructure and platform teams to author, version-control, test, and publish Nutanix Self-Service (Calm) application blueprints through GitOps CI/CD pipelines.

## VMware vSphere Migration (Nutanix Move) and Hybrid Cloud Clusters (NC2)

- **(2026)** [Nutanix Move Cross-Hypervisor Migration Tool](https://www.nutanix.com/products/move) 🌟 - Automated, agentless migration engine transferring VMs from VMware ESXi, Microsoft Hyper-V, and public clouds into Nutanix AHV (and NC2) with CBT incremental seeding, automatic VirtIO driver injection, IP/MAC retention, and minimal cutover downtime.
- **(2026)** [Nutanix Cloud Clusters (NC2) on AWS and Azure](https://www.nutanix.com/products/nutanix-cloud-clusters) 🌟 - Hybrid bare-metal deployment model running the exact same AOS/AHV/Prism software stack natively on AWS and Microsoft Azure, preserving unified networking, replication, and elastic burst capacity across on-premises and public cloud.

## Nutanix Kubernetes Platform (NKP), Cluster API (CAPX) and CSI Storage

- **(2026)** [Nutanix Kubernetes Platform (NKP)](https://www.nutanix.com/products/kubernetes-management-platform) 🌟 - Enterprise CNCF-conformant Kubernetes lifecycle and multi-cluster fleet management platform (built on Cluster API) providing standardized GitOps, observability, air-gapped bundles, and hybrid operations across AHV, AWS, Azure, and bare metal.
- **(2026)** [GitHub: nutanix-cloud-native/cluster-api-provider-nutanix (CAPX)](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix) 🌟 - Upstream declarative Kubernetes Cluster API infrastructure provider automating AHV tenant cluster provisioning, machine rollouts, scaling, and lifecycle management.
- **(2026)** [GitHub: nutanix-cloud-native/cluster-api-runtime-extensions-nutanix (CAREN)](https://github.com/nutanix-cloud-native/cluster-api-runtime-extensions-nutanix) 🌟 - Runtime extension framework powering composable CAPI addons, CNI/CSI bindings, registry mirrors, and automated day-1 cluster bootstrap policies for Nutanix Kubernetes clusters.
- **(2026)** [GitHub: nutanix/csi-plugin](https://github.com/nutanix/csi-plugin) 🌟 - Official Container Storage Interface (CSI) driver exposing Nutanix Volumes (`RWO` block) and Nutanix Files (`RWX` shared storage) as dynamic Kubernetes PersistentVolumes with snapshot and clone support.
- **(2026)** [GitHub: nutanix-cloud-native/cloud-provider-nutanix](https://github.com/nutanix-cloud-native/cloud-provider-nutanix) 🌟 - Official Kubernetes Cloud Controller Manager (CCM) integrating AHV node metadata, topology labels, failure-domain zones, and lifecycle synchronization with upstream Kubernetes clusters.
- **(2026)** [GitHub: nutanix/libvfio-user](https://github.com/nutanix/libvfio-user) 🌟 - Open-source userspace PCI device emulation framework maintained by Nutanix engineers enabling isolated, high-performance virtualized device backends for KVM and cloud-native hypervisors.

## Infrastructure as Code, Prism MCP Server, NDB and Enterprise AI

- **(2026)** [Terraform Registry: Nutanix Official Provider](https://registry.terraform.io/providers/nutanix/nutanix/latest/docs) 🌟 - Canonical Terraform and OpenTofu documentation covering v4/v3 resources for AHV virtual machines, subnets, VPCs, Flow security policies, storage containers, Prism categories, and NKE/NDB automation.
- **(2026)** [GitHub: nutanix/terraform-provider-nutanix](https://github.com/nutanix/terraform-provider-nutanix) 🌟 - Official source repository for the Nutanix Terraform provider with active 2026 releases supporting declarative Nutanix Cloud Platform v4 APIs and automated drift-free infrastructure delivery.
- **(2026)** [GitHub: nutanix/nutanix.ansible](https://github.com/nutanix/nutanix.ansible) 🌟 - Official `nutanix.ncp` Ansible collection delivering idempotent playbooks for Prism Central, AHV VMs, images, Flow networking, security policies, and Day-2 hyperconverged operations.
- **(2026)** [GitHub: nutanix-cloud-native/packer-plugin-nutanix](https://github.com/nutanix-cloud-native/packer-plugin-nutanix) 🌟 - Official HashiCorp Packer builder plugin for automating hardened, golden Linux and Windows VM image pipelines directly on Nutanix AHV clusters.
- **(2026)** [Nutanix Developer Portal (v4 APIs and SDKs)](https://www.nutanix.dev/) 🌟 - Official engineering portal featuring Nutanix v4 REST API references, Python/Go SDK guides, Terraform/Ansible labs, and automation tutorials updated continuously.
- **(2026)** [GitHub: nutanix/ntnx-api-mcp-server (Prism Central v4 MCP Server)](https://github.com/nutanix/ntnx-api-mcp-server) 🌟 - Open-source Apache 2.0 Model Context Protocol (MCP) server exposing 1,000+ Nutanix Prism Central v4 API operations to AI agents — resolved dynamically against live cluster schemas, read-only by default, audit-logged, and air-gap ready.
- **(2026)** [Nutanix Database Service (NDB)](https://www.nutanix.com/products/database-service) 🌟 - Hybrid Database-as-a-Service (DBaaS) control plane automating provisioning, patching, copy-data clones, and zero-data-loss snapshots for PostgreSQL, SQL Server, Oracle, MySQL, and MongoDB on AHV and NC2.
- **(2026)** [Nutanix Enterprise AI (NAI)](https://www.nutanix.com/solutions/ai?utm_medium=redirect) 🌟 - Private, sovereign GenAI inference platform deploying open-weight LLMs securely across Kubernetes (`NKP`, EKS, AKS, GKE) and GPU-accelerated AHV clusters with OpenAI-compatible endpoints and RBAC governance.

## Related Nubenetes Hubs

> **Explore Connected Virtualization, Kubernetes and IaC Blueprints:** Compare Nutanix AHV directly against VCF 9.x, Proxmox VE, Harvester, and OpenShift Virtualization in **[VMware Exit and Enterprise Virtualization](/vmware-exit-virtualization/)**, **[Kubernetes On-Premise](/kubernetes-on-premise/)** (`KubeVirt vs. KubeSwift` and `OCP 5 vs. Harvester vs. Talos`), **[OpenShift 5](/ocp5/)**, **[Rancher](/rancher/)**, **[Terraform / OpenTofu](/terraform/)**, and **[EU Cloud Workloads Stack](/eu-cloud-workloads-stack/)**.
