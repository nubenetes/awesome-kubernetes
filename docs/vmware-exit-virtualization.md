# VMware Exit and Enterprise Virtualization

**VMware vSphere 8** (ESXi 8.x, vCenter Server 8.x, vSAN 8.x, and aligned NSX 4.x stacks) reaches **End of General Support (EOGS) on October 11, 2027**. After that milestone, standard vendor maintenance patches, security updates, and hardware enablement cease. This hub is the dedicated Nubenetes reference for platform architects evaluating renewal vs. exit strategies — centered on the **Two-Decision Strategy** (*migrate VMs first, modernize applications later*) and continuously updated by automated Nubenetes curation workflows with official public documentation, migration tooling, and release feeds.

1. [vSphere 8 EOGS Timeline and Strategic Decision Framework](#vsphere-8-eogs-timeline-and-strategic-decision-framework)
2. [Red Hat OpenShift Virtualization and KubeVirt Core Stack](#red-hat-openshift-virtualization-and-kubevirt-core-stack)
3. [Assessment and Phased Migration Factory (MTV and Konveyor Forklift)](#assessment-and-phased-migration-factory-mtv-and-konveyor-forklift)
4. [Day-2 Operations, Networking, Storage and Backup](#day-2-operations-networking-storage-and-backup)
5. [Balanced Platform Alternatives (VCF, Harvester, Proxmox, Nutanix and Cloud Bridges)](#balanced-platform-alternatives-vcf-harvester-proxmox-nutanix-and-cloud-bridges)
6. [Related Nubenetes Hubs](#related-nubenetes-hubs)

## vSphere 8 EOGS Timeline and Strategic Decision Framework

<center markdown="1">

[![VMware vSphere 8 EOGS (Oct 11, 2027) and Enterprise Virtualization Migration Blueprint by Nubenetes](/images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg)](/images/nubenetes_vmware_vsphere8_eogs_openshift_virtualization.svg)

</center>

> **Architectural Blueprint ([V2 VMware Exit and Virtualization Hub](/vmware-exit-virtualization/#architectural-blueprint-vmware-vsphere-8-eogs-october-11-2027-and-enterprise-virtualization-migration) · [Nutanix Cloud, AHV and NKP](/nutanix/) · [Kubernetes On-Premise](/kubernetes-on-premise/) · [OpenShift 5](/ocp5/)):** Compares four validated strategic paths ahead of the October 11, 2027 vSphere 8 EOGS milestone — **Red Hat OpenShift Virtualization**, **VMware Cloud Foundation (`VCF 9.x`)**, **Nutanix Cloud Platform (`AHV + AOS + NKP`)**, **Open-Source HCI / KVM (`Proxmox VE`, `Harvester`, `Talos + KubeVirt`)**, and **Cloud Bridges (`AVS`, `GCVE`)** — paired with a 5-stage phased migration factory built on `RVTools`, `migration-planner`, `MTV` / `Konveyor Forklift`, `ODF` (`RWX`), `NMState`/`Multus`, `Ansible`, and `OADP`.

- **(2026)** [Broadcom VMware Product Interoperability and Lifecycle Matrix](https://interopmatrix.broadcom.com/) 🌟 - Official Broadcom/VMware compatibility matrix verifying upgrade paths, component interoperability, and lifecycle alignments across vSphere, vCenter, ESXi, vSAN, NSX, and VCF deployments.
- **(2026)** [Broadcom TechDocs for vSphere, vSAN, NSX and VCF](https://techdocs.broadcom.com/) 🌟 - Official Broadcom technical documentation portal covering vSphere 8 administration, vLCM desired-state lifecycle management, VCF architecture, and upgrade procedures ahead of October 11, 2027 EOGS.
- **(2026)** [VMware Cloud Foundation (VCF) Official Product Portal](https://www.vmware.com/products/cloud-infrastructure/vmware-cloud-foundation) 🌟 - Official overview of Broadcom's full-stack private cloud renewal path unifying vSphere, vSAN, NSX, and Aria operations for organizations choosing in-ecosystem continuity.
- **(2026)** [Red Hat Virtualization Modernization and VMware Migration Solutions](https://www.redhat.com/en/solutions/virtualization) 🌟 - Official Red Hat strategy hub framing phased VMware workload reassessment, vendor-dependency reduction, and separating VM migration from cloud-native application modernization.

## Red Hat OpenShift Virtualization and KubeVirt Core Stack

- **(2026)** [Red Hat OpenShift Virtualization Official Portal](https://www.redhat.com/en/technologies/cloud-computing/openshift/virtualization) 🌟 - Official product hub for running Linux and Windows virtual machines side-by-side with containers on a single Kubernetes platform backed by CNCF Graduated KubeVirt, live migration, and unified RBAC.
- **(2026)** [Red Hat OpenShift 5 Official Overview](https://www.redhat.com/en/technologies/cloud-computing/openshift-5) 🌟 - Official platform overview for OpenShift 5 built on Kubernetes 1.36 and RHCOS 10 (RHEL 10.2), featuring predictable 24-month lifecycles, up to 5-year Extended Lifecycle Support (ELC), PQC security, and OpenShift Virtualization 5.
- **(2026)** [What is New in Red Hat OpenShift Virtualization 5](https://www.redhat.com/en/blog/unlocking-next-generation-workloads-whats-new-red-hat-openshift-virtualization-5) 🌟 - Official engineering blog detailing Virtualization Autopilot Day-1 baselines, native VM templates, natural-language VM operations via Lightspeed, and expanded migration support from vSphere and Hyper-V.
- **(2026)** [Red Hat OpenShift Official Blog Channel](https://www.redhat.com/en/blog/channel/red-hat-openshift) 🌟 - Continuously updated Red Hat OpenShift engineering blog publishing OpenShift Virtualization architecture guides, release deep dives, and enterprise migration patterns.
- **(2026)** [Red Hat Hybrid Cloud Infrastructure Blog Channel](https://www.redhat.com/en/blog/channel/hybrid-cloud-infrastructure) 🌟 - Official Red Hat channel tracking hybrid cloud virtualization strategy, RHEL/KVM updates, and VMware transition customer case studies.
- **(2026)** [KubeVirt Official Website](https://kubevirt.io/) 🌟 - Canonical home of CNCF Graduated KubeVirt, the upstream Kubernetes virtualization engine powering Red Hat OpenShift Virtualization and SUSE Harvester HCI.
- **(2026)** [KubeVirt Official User Guide](https://kubevirt.io/user-guide/) 🌟 - Authoritative upstream documentation covering `VirtualMachine` / `VirtualMachineInstance` APIs, live migration, storage/network attachments, hot-plug devices, and GPU passthrough.
- **(2026)** [CNCF Graduated Project: KubeVirt](https://www.cncf.io/projects/kubevirt/) 🌟 - Official Cloud Native Computing Foundation project listing documenting KubeVirt's Graduated maturity status, governance, and third-party security audit posture.
- **(2026)** [GitHub: kubevirt/kubevirt](https://github.com/kubevirt/kubevirt) 🌟 - Upstream open-source repository for KubeVirt's `virt-api`, `virt-controller`, `virt-handler`, and `virt-launcher` QEMU/KVM runtime components.
- **(2026)** [GitHub: kubevirt/containerized-data-importer (CDI)](https://github.com/kubevirt/containerized-data-importer) 🌟 - Declarative persistent-storage import, clone, and upload controller ingesting `VMDK`, `qcow2`, `raw`, and OCI containerDisk images directly into Kubernetes PVCs.
- **(2026)** [GitHub: kubevirt/hyperconverged-cluster-operator (HCO)](https://github.com/kubevirt/hyperconverged-cluster-operator) 🌟 - Umbrella operator simplifying single-CR installation, upgrades, and lifecycle alignment across KubeVirt, CDI, networking, and SSP components.

## Assessment and Phased Migration Factory (MTV and Konveyor Forklift)

- **(2026)** [Konveyor Forklift (Upstream MTV) Official Documentation](https://kubev2v.github.io/forklift-documentation/) 🌟 - Official documentation for the upstream Migration Toolkit for Virtualization (MTV) covering `Provider`, `NetworkMap`, `StorageMap`, and `Plan` CRDs plus cold and warm CBT/VDDK migration workflows.
- **(2026)** [GitHub: kubev2v/forklift](https://github.com/kubev2v/forklift) 🌟 - Core Kubernetes operator controller orchestrating bulk VMware vSphere, Hyper-V, OpenStack, and oVirt VM migrations into KubeVirt / OpenShift Virtualization with parallel conversions and OPA preflight checks.
- **(2026)** [GitHub: kubev2v/forklift-console-plugin](https://github.com/kubev2v/forklift-console-plugin) 🌟 - OpenShift Web Console UI plugin enabling guided migration planning, real-time VM disk-transfer telemetry, and wave cutover management.
- **(2026)** [GitHub: kubev2v/migration-planner](https://github.com/kubev2v/migration-planner) 🌟 - Open-source assessment engine ingesting RVTools `.xlsx` exports or lightweight OVA collector agents to produce compatibility findings and migration-readiness reports (powering OpenShift Migration Advisor).

## Day-2 Operations, Networking, Storage and Backup

- **(2026)** [Red Hat Ansible Automation Platform](https://www.redhat.com/en/technologies/management/ansible) 🌟 - Enterprise automation plane integrating pre/post migration hooks (DNS, IPAM, CMDB, ServiceNow, firewall rules) and unified Day-2 lifecycle management across VMs and containers.
- **(2026)** [Red Hat Advanced Cluster Management (ACM) for Kubernetes](https://www.redhat.com/en/technologies/management/advanced-cluster-management) 🌟 - Multi-cluster governance, GitOps policy enforcement, observability, and fleet lifecycle control spanning hybrid on-premises and cloud OpenShift Virtualization clusters.
- **(2026)** [Red Hat OpenShift Data Foundation (ODF)](https://www.redhat.com/en/technologies/cloud-computing/openshift-data-foundation) 🌟 - Enterprise software-defined storage built on Rook-Ceph delivering `RWX` raw block volumes required for KubeVirt live migration, POSIX shared files, and S3 object storage.
- **(2026)** [GitHub: openshift/oadp-operator (OADP)](https://github.com/openshift/oadp-operator) 🌟 - OpenShift API for Data Protection operator built on Velero providing enterprise backup, restore, and disaster recovery scheduling for OpenShift workloads and persistent volumes.
- **(2026)** [GitHub: kubevirt/kubevirt-velero-plugin](https://github.com/kubevirt/kubevirt-velero-plugin) 🌟 - Velero plugin enabling crash-consistent VM and PVC backup/restore orchestration for KubeVirt and OpenShift Virtualization clusters.
- **(2026)** [GitHub: nmstate/kubernetes-nmstate](https://github.com/nmstate/kubernetes-nmstate) 🌟 - Declarative Kubernetes operator configuring Linux host bridges, NIC bonds, MTU, and L2 VLAN trunks across bare-metal worker nodes for VM network continuity.
- **(2026)** [GitHub: k8snetworkplumbingwg/multus-cni](https://github.com/k8snetworkplumbingwg/multus-cni) 🌟 - Meta-CNI enabling virtual machines and pods to attach multiple secondary L2 VLAN, SR-IOV, and macvlan network interfaces alongside the default pod SDN.
- **(2026)** [GitHub: openshift/cluster-kube-descheduler-operator](https://github.com/openshift/cluster-kube-descheduler-operator) 🌟 - Cluster rebalancing operator that triggers automated KubeVirt live migrations across nodes to maintain balanced CPU, memory, and topology utilization.

## Balanced Platform Alternatives (VCF, Harvester, Proxmox, Nutanix and Cloud Bridges)

- **(2026)** [SUSE Harvester HCI Official Website](https://harvesterhci.io/) 🌟 - Open-source Apache 2.0 hyperconverged infrastructure platform built on RKE2, KubeVirt, and Longhorn for unified VM and Kubernetes operations under Rancher.
- **(2026)** [SUSE Harvester HCI Documentation](https://docs.harvesterhci.io/) 🌟 - Official installation, VLAN networking, Longhorn storage, VM import, and Rancher integration documentation for Harvester HCI clusters.
- **(2026)** [GitHub: harvester/harvester](https://github.com/harvester/harvester) 🌟 - Upstream SUSE Harvester repository tracking releases, `vm-import-controller` enhancements, and security fixes.
- **(2026)** [Proxmox Virtual Environment (PVE) Official Overview](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 🌟 - Open-source AGPLv3 enterprise virtualization platform combining KVM, LXC, native Ceph/ZFS HCI, and Proxmox Backup Server (PBS) with low per-socket support options.
- **(2026)** [Proxmox VE Official Migrate to Proxmox VE Guide](https://pve.proxmox.com/wiki/Migrate_to_Proxmox_VE) 🌟 - Official wiki documenting direct ESXi storage import wizard, `ovftool`, Windows `virtio` driver steps, and cutover checklists for VMware migrations.
- **(2026)** [Talos Linux Official Website](https://www.talos.dev/) 🌟 - Immutable, zero-SSH, gRPC-API-driven Linux OS engineered for bare-metal Kubernetes and sovereign KubeVirt HCI platforms.
- **(2026)** [Cozystack Open-Source Cloud and KubeVirt PaaS](https://cozystack.io/) 🌟 - Open-source Kubernetes cloud platform combining Talos Linux, KubeVirt, Rook-Ceph, and Kamaji hosted control planes for license-free private cloud infrastructure.
- **(2026)** [Nutanix AHV Enterprise Hypervisor](https://www.nutanix.com/products/ahv) 🌟 - Commercial KVM-based enterprise HCI hypervisor (Gartner DHI Leader) offering Prism centralized management, AOS distributed storage, Flow microsegmentation, and mature 24x7 enterprise support outside Broadcom VCF licensing.
- **(2026)** [Nutanix Move Cross-Hypervisor Migration Tool](https://www.nutanix.com/products/move) 🌟 - Automated, agentless migration engine transferring ESXi, Hyper-V, and cloud VMs to Nutanix AHV and NC2 using CBT incremental precopy, automatic VirtIO driver injection, and minimal cutover downtime.
- **(2026)** [Nutanix Kubernetes Platform (NKP)](https://www.nutanix.com/products/kubernetes-management-platform) 🌟 - CNCF-conformant Kubernetes lifecycle and multi-cluster fleet platform running natively across Nutanix AHV, hybrid NC2, AWS, Azure, and bare-metal clusters.
- **(2026)** [GitHub: nutanix-cloud-native/cluster-api-provider-nutanix (CAPX)](https://github.com/nutanix-cloud-native/cluster-api-provider-nutanix) 🌟 - Declarative Cluster API infrastructure provider automating Kubernetes tenant cluster provisioning, scaling, and upgrades on Nutanix AHV.
- **(2026)** [Proxmox Backup Server (PBS) Official Overview](https://www.proxmox.com/en/products/proxmox-backup-server/overview) 🌟 - Enterprise open-source client-server backup solution delivering incremental deduplicated VM/LXC backups, client-side encryption, and fast live-restore verification for Proxmox VE clusters.
- **(2026)** [GitHub: bpg/terraform-provider-proxmox](https://github.com/bpg/terraform-provider-proxmox) 🌟 - Actively maintained Terraform and OpenTofu provider automating Proxmox VE VMs, LXC containers, storage pools, SDN bridges, and cluster resources via declarative IaC.
- **(2026)** [Microsoft Azure VMware Solution (AVS) Introduction](https://learn.microsoft.com/en-us/azure/azure-vmware/introduction) 🌟 - Official documentation for running managed VMware SDDC clusters natively on Azure bare metal as a rapid data-center exit or time-boxed bridge.
- **(2026)** [Google Cloud VMware Engine (GCVE)](https://cloud.google.com/vmware-engine) 🌟 - Official portal for fully managed VMware private clouds on Google Cloud infrastructure for lifting and shifting existing vSphere estates without immediate refactoring.

## Related Nubenetes Hubs

> **Explore Connected Blueprints Across Nubenetes:** Pair this VMware exit and lifecycle strategy hub with **[Nutanix Cloud Platform, AHV and NKP](/nutanix/)** (`VCF 9.x` vs. `Nutanix AHV` vs. `Proxmox VE` DHI comparison, `Move`, `NKP`/`CAPX`, and Prism MCP Server), **[Kubernetes On-Premise](/kubernetes-on-premise/)** (`KubeVirt vs. KubeSwift` and `OCP 5 vs. Harvester vs. Talos` HCI deep dives), **[OpenShift 5](/ocp5/)** (`RHCOS 10`, `OLM v1`, `Lightspeed`, and 5-year ELC), **[OpenShift Overview](/openshift/)**, **[Kubernetes Storage](/kubernetes-storage/)** (`Rook-Ceph` vs. `Longhorn` `RWX`), **[Kubernetes Backup and Migrations](/kubernetes-backup-migrations/)** (`Velero`, `VolSync`, and EU DORA tiers), and **[EU Cloud Workloads Stack](/eu-cloud-workloads-stack/)** (sovereign hypervisor TCO and EU MSP alternatives).
