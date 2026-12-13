---
type: curation-hub
okf_version: "0.3"
name: "Kubernetes Backup and Migrations"
dimension: "The Container Stack"
resource_count: 41
fresh_2025_2026_count: 14
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-backup-migrations.md"
description: "Top Kubernetes Backup & Migrations resources for 2026, AI-ranked: Kasten, PX-Backup: docs and more — curated Cloud Native tools, guides and references."
---
# Kubernetes Backup and Migrations

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/kubernetes-backup-migrations/).

!!! info "Architectural Context"
    Detailed reference for Kubernetes Backup and Migrations in the context of The Container Stack.

## Architectural Blueprint: Kubernetes Backup, Disaster Recovery and Multi-Region Resilience

!!! info "Why Raw etcd Backups Are Never Enough: Reconcile Control Planes With GitOps, Protect PVCs With Velero and VolSync"
    Resilient Kubernetes platforms protect workloads across **three distinct recovery planes**: **GitOps (`Argo CD` / `Flux`)** rebuilds stateless workloads and RBAC declaratively (`RPO = 0`); **[Velero](https://velero.io/docs/)** (`CSI VolumeSnapshots` + Kopia data mover to immutable S3/GCS/Blob Object Lock) and **[VolSync](https://volsync.readthedocs.io/en/stable/)** asynchronously protect persistent volumes against node failure and ransomware; and application-native WAL/Kafka replication paired with **[ExternalDNS](https://kubernetes-sigs.github.io/external-dns/latest/)** GSLB cutover meets **EU DORA** and **NIS2** operational resilience mandates.

<center markdown="1">

[![Kubernetes Backup, Disaster Recovery and Multi-Region Resilience by Nubenetes showing GitOps Stateless Recovery, Velero + CSI Snapshots + VolSync, ExternalDNS GSLB and EU DORA RPO/RTO Tiers](/images/nubenetes_k8s_backup_dr_multi_region.svg)](/images/nubenetes_k8s_backup_dr_multi_region.svg)

</center>

### Disaster Recovery Topology Tiers (Cost vs. RPO and RTO)

| Recovery Tier | Target `RPO` | Target `RTO` | Standby Multiplier | Architecture Stack |
| :--- | :--- | :--- | :--- | :--- |
| **Tier A: Backup and Cold Restore** | `1 – 24 hours` | `1 – 4 hours` | `1.0x` (backup storage only) | Terraform / CAPI spins fresh DR cluster + **[Velero](https://velero.io/docs/)** restores PVCs from cross-region **Object Lock (WORM)** buckets + GitOps resyncs apps |
| **Tier B: Pilot Light / Warm Standby** | `5 – 15 mins` | `15 – 30 mins` | `~1.3 – 1.5x` | Minimal live DR cluster synced continuously via GitOps + **[VolSync](https://volsync.readthedocs.io/en/stable/)** async PVC replication + DB streaming replicas + `Karpenter` burst scale |
| **Tier C: Active-Active Multi-Region** | `~0` (sync/sharded) | `&lt; 60 sec` | `2.0 – 2.4x` | Multi-region GSLB / **[ExternalDNS](https://kubernetes-sigs.github.io/external-dns/latest/)** Geo routing + globally distributed DBs / sharded writes + Kafka MirrorMaker 2 |

### 4 Operational Guardrails for Verified DR (EU DORA Readiness)

1. **Ransomware Isolation (`WORM` Object Lock)**: Replicate Velero backup buckets to a **separate cloud account/subscription** with immutable Object Lock retention enabled and zero delete permissions from workload clusters.
2. **Database Consistency Over Raw Snapshots**: Crash-consistent `CSI VolumeSnapshots` do not replace transaction-log backups; pair **[CloudNativePG](databases.md#architectural-blueprint-databases-on-kubernetes-cloudnativepg-vs-managed-cloud-dbaas)** WAL archiving (`PITR`) or managed DB cross-region replicas with `fsfreeze` hooks where legacy filesystems remain.
3. **Never Restore Stateful `etcd` Across Heterogeneous Clusters**: Rebuild clusters cleanly with IaC + Cluster API and let GitOps + Velero rehydrate workloads and volumes.
4. **Automate Quarterly Restore Game Days**: Untested backups fail silently under pressure — schedule automated restore drills into isolated namespaces verifying checksums, Ingress/TLS, and actual `RTO` end-to-end.

### Minimal Production Manifests: Velero Schedule and VolSync ReplicationSource

```yaml
# 1. Velero: cross-region CSI Snapshot + Kopia data mover into immutable WORM storage
apiVersion: velero.io/v1
kind: Schedule
metadata:
  name: prod-daily-worm-backup
  namespace: velero
spec:
  schedule: "0 2 * * *"
  template:
    includedNamespaces: ["payments", "orders"]
    snapshotMoveData: true
    storageLocation: dr-immutable-worm.example
    ttl: 720h0m0s
---
# 2. VolSync: asynchronous every-15m PVC replication for Warm Standby clusters (RPO <= 15m)
apiVersion: volsync.backube/v1alpha1
kind: ReplicationSource
metadata:
  name: orders-cache-sync
spec:
  sourcePVC: orders-redis-data
  trigger:
    schedule: "*/15 * * * *"
  rclone:
    copyMethod: Snapshot
    rcloneConfigSection: dr-bucket-example
    rcloneDestPath: /volsync/orders-redis
    rcloneConfig: volsync-rclone-placeholder
```

*What to Notice:* Setting **`snapshotMoveData: true`** in Velero pushes volume bytes off-cluster into separate WORM buckets so regional outages or compromised worker storage cannot destroy your backups, while **VolSync** minimizes standby lag (`5–15m` RPO) for stateful PVCs in Pilot Light clusters.

### Official Documentation and References

- **[Velero Documentation](https://velero.io/docs/)** — Kubernetes backup, restore, CSI `VolumeSnapshot` orchestration, and Kopia file-level movers.
- **[VolSync Documentation](https://volsync.readthedocs.io/en/stable/)** — Asynchronous Kubernetes `PersistentVolumeClaim` replication across clusters.
- **[Kubernetes ExternalDNS Documentation](https://kubernetes-sigs.github.io/external-dns/latest/)** — Automated multi-region DNS and traffic endpoint synchronization.

*Cross-Linked Hubs: [Container Storage: Rook-Ceph vs. Longhorn](kubernetes-storage.md#architectural-blueprint-container-storage-on-kubernetes-rook-ceph-cncf-graduated-and-longhorn-cncf-incubating) · [CloudNativePG vs. Managed DBaaS](databases.md#architectural-blueprint-databases-on-kubernetes-cloudnativepg-vs-managed-cloud-dbaas) · [Cluster API Infrastructure Providers](kubernetes-operators-controllers.md).*


## Cloud-native Migration

### Application Modernization

#### Source-to-image

  - **(2022)** [slideshare.net: Migrating Java JBoss EAP Applications to Kubernetes With' S2I](https://www.slideshare.net/KonveyorIO/migrating-java-jboss-eap-applications-to-kubernetes-with-s2i) 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Presentation outlining migration strategies for porting legacy Java JBoss EAP applications into Red Hat OpenShift/Kubernetes using Source-to-Image (S2I). While S2I remains an enterprise staple in traditional OpenShift pipelines, the industry in 2026 has increasingly shifted toward Cloud Native Buildpacks.
## Databases

### SQL Server

#### Backup Administration

  - **(2025)** [Automate SQL Server Backups with PowerShell](https://datacrazyworld.com/index.php/2025/03/16/automatiza-backups-de-sql-server-con-powershell) <span class='md-tag md-tag--warning'>[POWERSHELL CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Demonstrates native PowerShell script templates to automate Microsoft SQL Server backups. Offers a valuable guide for planning traditional database state transitions into hybrid Kubernetes clusters.
## Infrastructure

### Cluster Management

#### RKE2

  - **(2024)** [RKE2 Standalone Disaster Recovery Guide](https://support.tools/post/rke2-standalone-disaster-recovery) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Critical disaster recovery operational manual targeting RKE2 standalone clusters. Focuses on backup restoration, etcd snapshot recovery, and certificate rotation when cluster management planes fail.
### Control Plane

#### ETCD Administration

  - **(2025)** [**github.com/gardener/etcd-backup-restore**](https://github.com/gardener/etcd-backup-restore) <span class='md-tag md-tag--info'>⭐ 336</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-0e9692b3" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 3 L 10 10 L 20 12 L 30 12 L 40 8 L 50 10" fill="none" stroke="url(#spark-grad-0e9692b3)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="10" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Developed under the Gardener project, this agent automates snapshot generation, compression, and synchronization of multi-node ETCD clusters. Continuously writes transactional delta logs to private S3 endpoints.
  - **(2022)** [youtube: Kubernetes.. ETCD Backup and Restore... Very Easy Steps... CKA Exam Tips..](https://www.youtube.com/watch?app=desktop&v=mODkt1OJDew&ab_channel=AlokKumar) <span class='md-tag md-tag--warning'>[BASH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Provides step-by-step practical walk-throughs targeting control plane security and ETCD maintenance. Focuses on snapshot generation, certificates handling, and standard cluster restoration patterns.
### Data Protection

#### Application Consistency

  - **(2022)** [**infracloud.io: Protecting Kubernetes applications data using Kanister**](https://www.infracloud.io/blogs/protecting-kubernetes-applications-with-kanister) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Provides a comprehensive architectural analysis of utilizing Kanister blueprints to protect critical application data. Kanister maps complex application hooks directly to standard custom resource APIs, safeguarding operational states during live runs.
  - **(2021)** [thenewstack.io: DevSecOps Teams Need Application-Consistent Backups for Kubernetes Workloads](https://thenewstack.io/devsecops-teams-need-application-consistent-backups-for-kubernetes-workloads) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Advocates for implementing database-consistent backup workflows within DevSecOps delivery pipelines. Details the structural flaws of restoring crash-consistent volumes, pushing for runtime isolation during live backup sessions.
#### Beginner Guides

  - **(2022)** [**dev.to: Kubernetes Backup & Restore made easy! 🌟**](https://dev.to/techworld_with_nana/kubernetes-backup-restore-made-easy-2nlg) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A conceptual guide simplifying disaster recovery strategies for new administrators. Compares raw etcdctl database snapshots against enterprise, metadata-aware operator workflows like Velero.
#### CSI Integration

  - **(2020)** [==kubernetes.io: Kubernetes 1.20: Kubernetes Volume Snapshot Moves to GA==](https://kubernetes.io/blog/2020/12/10/kubernetes-1.20-volume-snapshot-moves-to-ga) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Official release notes from the Kubernetes maintainers marking the promotion of CSI Volume Snapshots to General Availability in v1.20. Standardized the storage-provider APIs across the entire ecosystem.
  - **(2021)** [blog.palark.com: Kubernetes snapshots: What are they and how to use them? 🌟](https://palark.com/blog/kubernetes-snaphots-usage) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A complete layout detailing how to schedule and declare VolumeSnapshots under modern storage drivers. Details physical storage driver dependencies and resource allocation guidelines.
#### Database Snapshots

  - **(2021)** [**percona.com: Using Volume Snapshot/Clone in Kubernetes (GKE & Percona Kubernetes Operator for XtraDB Cluster)**](https://www.percona.com/blog/using-volume-snapshot-clone-in-kubernetes) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A technical case study using GKE CSI Volume Snapshots alongside the Percona Operator for MySQL XtraDB. Outlines mechanisms for zero-downtime database point-in-time synchronization and replication strategies.
#### Gitops Synchronizers

  - **(2023)** [kube-backup: Kubernetes resource state sync to git](https://github.com/pieterlange/kube-backup) <span class='md-tag md-tag--info'>⭐ 493</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-631d607c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 9 L 20 6 L 30 7 L 40 9 L 50 10" fill="none" stroke="url(#spark-grad-631d607c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="10" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Automates Kubernetes resource state replication directly to target Git repositories. This pattern acts as an early architectural precursor to fully fledged declarative GitOps platforms, maintaining a point-in-time configuration ledger.
#### Industry Analysis

  - **(2022)** [thenewstack.io: K8s Backup and Disaster Recovery Is More Important Than Ever](https://thenewstack.io/k8s-backup-and-disaster-recovery-is-more-important-than-ever) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores the growing ransomware threat vectors targeting cloud-native topologies. Explains how mutable container environments require highly distributed, immutable storage targets and separate configuration backups.
#### Kubernetes Backup Operators

  - **(2026)** [==github.com/vmware-tanzu/velero==](https://github.com/velero-io/velero) <span class='md-tag md-tag--info'>⭐ 10366</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-1fef8e38" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 13 L 10 10 L 20 5 L 30 12 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-1fef8e38)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Velero is the standard open-source utility for safely backing up and restoring entire Kubernetes cluster structures and persistent volumes. Deeply integrates with both raw cloud APIs and file-level utilities like Kopia and Restic.
  - **(2025)** [**k8up.io**](https://k8up.io) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — K8up uses standard CRD objects to configure high-frequency Restic backups on selected persistent volumes. Offers integrated S3 exports, backup target management, and pruning policies.
  - **(2024)** [**Stash**](https://github.com/stashed/stash) <span class='md-tag md-tag--info'>⭐ 1424</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-e454a632" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 8 L 10 4 L 20 7 L 30 9 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-e454a632)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An advanced Kubernetes-native operator utilizing Restic underneath to back up stateful persistent volumes. Stash implements native CSI VolumeSnapshot integrations to handle application-consistent recovery processes with automated deduplication.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [**akomljen.com: Kubernetes Backup and Restore with Velero 🌟**](https://akomljen.com/kubernetes-backup-and-restore-with-velero) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A comprehensive configuration guide explaining how to deploy Velero, provision target S3 object storage adapters, and set up recurring scheduled backups for highly dynamic microservices.
    - **(2021)** [**cloud.redhat.com: Velero Backup and Restore of an Application Using gp2 StorageClass on ROSA**](https://www.redhat.com/en/blog/velero-backup-and-restore-of-an-application-using-gp2-storageclass-on-rosa) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A detailed technical walkthrough describing how to deploy Velero to safeguard stateful applications running on Red Hat OpenShift Service on AWS (ROSA) using AWS gp2 and gp3 storage architectures.

#### Legacy Snapshots

  - **(2020)** [k8s-snapshots: Automatic Volume Snapshots on Kubernetes](https://github.com/miracle2k/k8s-snapshots) <span class='md-tag md-tag--info'>⭐ 349</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-2db3f986" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 10 L 20 2 L 30 13 L 40 7 L 50 2" fill="none" stroke="url(#spark-grad-2db3f986)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-2-Clause</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — An early volume snapshotting manager targeting GCE Persistent Disks and AWS EBS volumes inside Kubernetes. It is largely considered legacy, superseded by standardised CSI volume driver capabilities.
### Disaster Recovery

#### Best Practices

  - **(2022)** [rancher.com: The No. 1 Rule of Disaster Recovery](https://www.suse.com/c/rancher_blog/the-no-1-rule-of-disaster-recovery) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Establishes structural tenets of safe state replication within highly volatile container topologies. Emphasizes separating control-plane (ETCD) states from operational volume backups to enforce predictable restore behaviors.
#### Industry Analysis (1)

  - **(2021)** [thenewstack.io: Cloud Native Backups, Disaster Recovery and Migrations on Kubernetes](https://thenewstack.io/cloud-native-backups-disaster-recovery-and-migrations-on-kubernetes) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines structural paradigm shifts from VM-level backups to container-native, application-aware snapshots inside Kubernetes. Outlines how to decouple configuration matrices from underlying persistent storage objects for scalable restoration.
### Enterprise Backup

#### Cloud-native Integration

  - **(2021)** [**cloud.google.com: Announcing Backup for GKE: the easiest way to protect GKE workloads**](https://cloud.google.com/blog/products/storage-data-transfer/google-cloud-launches-backups-for-gke) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An announcement introducing Backup for GKE, a fully-managed Google Cloud service for GKE environments. Operates via the GCP API control plane to restore configurations and storage elements natively.
#### Openshift Integration

  - **(2020)** [aithority.com: Bacula Systems Announces World’s First Enterprise-Class Backup and Recovery Solution for Red Hat OpenShift](https://aithority.com/it-and-devops/cloud/bacula-systems-announces-worlds-first-enterprise-class-backup-and-recovery-solution-for-red-hat-openshift) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Highlights the integration of Bacula's backup engines within Red Hat OpenShift clusters. Offers direct bare-metal and hybrid-cloud state serialization and disaster recovery procedures compatible with traditional SANs.
#### Proprietary Platforms

  - **(2025)** [==Kasten==](https://www.veeam.com/products/cloud/kubernetes-data-protection.html) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Kasten K10 by Veeam is the preeminent data protection and disaster recovery platform built natively for Kubernetes. Simplifies metadata protection, block-level persistent backup, and migration via direct cloud storage drivers.
  - **(2025)** [**Bacula Enterprise for OpenShift and Kubernetes 🌟**](https://www.baculasystems.com) <span class='md-tag md-tag--warning'>[C++ CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Bacula Enterprise provides high-volume, multi-tenant physical and cloud-native backup architectures for OpenShift and Kubernetes. Implements specialized volume snapshotting modules with security-hardened air-gapped target integrations.
  - **(2025)** [**PX-Backup: docs**](https://docs.portworx.com/portworx-backup-on-prem) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Official operational documentation for Portworx Backup (PX-Backup). Walks through multi-tenant metadata backups, scheduling pipelines, and application-consistent target snapshots.
  - **(2025)** [**Trillio**](https://trilio.io) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Trilio offers a Kubernetes-native data protection software suite. Facilitates high-speed, programmatic volume and metadata replication, multi-cloud migration, and ransomware mitigation across large clusters.
  - **(2025)** [**TrillioVault for Kubernetes**](https://www.trilio.io/triliovault-for-kubernetes) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — TrilioVault for Kubernetes is a policy-driven backup manager designed for GitOps and multi-cloud container setups. Captures complete application layouts, secret configurations, and dynamic CSI volumes.
  - **(2021)** [**thenewstack.io: Kasten K10 V4.5: Grafana Observability, More Edge Support**](https://thenewstack.io/kasten-k10-v4-5-grafana-observability-more-edge-support) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Explores the Kasten K10 v4.5 software release, introducing native Prometheus-driven Grafana monitoring profiles and enhanced protection rules for decentralized Edge compute clusters.
### Storage Systems

#### Openshift Ecosystem

  - **(2021)** [**thenewstack.io: Red Hat Brings Backup, Snapshots to OpenShift Container Storage**](https://thenewstack.io/red-hat-brings-backup-snapshots-to-openshift-container-storage) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Examines the native storage snapshot and restoration interfaces added to Red Hat OpenShift Container Storage (now ODF). Demonstrates policy-driven volume protection and native multi-cloud replication architectures.
  - **(2021)** [blocksandfiles.com: Red Hat OpenShift now does container storage backup 🌟](https://www.blocksandfiles.com/container-storage/2021/01/27/red-hat-openshift-now-does-container-storage-backup/1611166) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An industry report outlining Red Hat OpenShift's container storage data protection upgrades. Evaluates backup orchestration solutions addressing scale constraints in multi-tenant enterprise data pools.
#### Replica Scheduling

  - **(2021)** [**longhorn issue: Move replica to a different server**](https://github.com/longhorn/longhorn/issues/292) <span class='md-tag md-tag--info'>⭐ 8050</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-2b7ae06c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 7 L 20 9 L 30 6 L 40 9 L 50 5" fill="none" stroke="url(#spark-grad-2b7ae06c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A critical technical discussion dealing with manual scheduling, evacuation, and relocation patterns for Longhorn storage replicas. Serves as an operational guide for maintaining state synchronization across multi-node topologies.
### Workload Mobility

#### Migration Toolkits

  - **(2025)** [**github.com/konveyor 🌟**](https://github.com/konveyor) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An open-source modernization and migration suite designed to analyze, refactor, and migrate complex application workloads to Kubernetes across multiple physical and cloud ecosystems.
  - **(2024)** [**github.com/konveyor/crane: Crane 2.0 🌟**](https://github.com/migtools/crane) <span class='md-tag md-tag--info'>⭐ 58</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-552f272c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 8 L 10 5 L 20 4 L 30 5 L 40 12 L 50 3" fill="none" stroke="url(#spark-grad-552f272c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Crane 2.0 provides continuous state synchronization, target resource modifications, and mock-run configurations to assist operators with real-time Kubernetes cluster replatforming campaigns.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2022)** [**kubebyexample.com: Migrating to Kubernetes with Open Source Tools (Konveyor, Tackle, KubeVirt, Forklift) 🌟**](https://kubebyexample.com/community/blog/migrating-to-kubernetes-with-open-source-tools) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — A detailed community report detailing the deployment profiles of Konveyor, Tackle, KubeVirt, and Forklift. Walks through translating legacy application profiles into clean Kubernetes blueprints.
    - **(2021)** [**containerjournal.com: Red Hat, IBM Launch Konveyor to Aggregate Kubernetes Tools**](https://cloudnativenow.com/features/red-hat-ibm-launch-konveyor-to-aggregate-kubernetes-tools) <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Announces the launch of the Konveyor community workspace, bringing together migration tools under a single framework backed by Red Hat and IBM to facilitate migration paths into Kubernetes.
    - **(2021)** [youtube: Crane 2 Preview: Introduction and Demo](https://www.youtube.com/watch?v=esIZS7PVrvs&ab_channel=Konveyor) <span class='md-tag md-tag--warning'>[BASH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical walk-through demonstrating Crane's core architecture. Highlights dynamic resource mapping, metadata updates, and persistent volume sync during migration windows.

## Kubernetes

### Data Management

#### Backup

  - **(2021)** [thenewstack.io: 5 Best Practices to Back up Kubernetes](https://thenewstack.io/5-best-practices-to-back-up-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Ensuring disaster recovery capability in Kubernetes requires robust backup strategies for both cluster state (etcd) and persistent volume data. This reference highlights best practices including scheduling automated snapshot intervals, isolating backup storage, and regularly testing recovery procedures. Adhering to these patterns safeguards enterprise workloads against data corruption and ransomware.
#### Checkpointing API

  - **(2022)** [martinheinz.dev: Backup-and-Restore of Containers with Kubernetes Checkpointing API](https://martinheinz.dev/blog/85) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — The Kubernetes Checkpointing API introduces the revolutionary ability to freeze and snapshot a running container's state to disk for backup or migration purposes. This technical analysis demonstrates how to leverage this API to capture memory-level states, enabling ultra-fast recovery and deep forensics of active workloads. However, as of 2026, this feature remains highly experimental and runtime-dependent.
## Kubernetes Backup Migrations

### Backup With Kasten K10

  - [faun.pub: Kasten K10 on KubeSphere to Ensure Kubernetes Backup and Restore](https://faun.pub/kasten-k10-on-kubesphere-to-ensure-kubernetes-backup-and-restore-1bc59a0b91aa?gi=42a89428618b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Kasten K10 on KubeSphere to Ensure Kubernetes Backup and Restore covering Backup with Kasten K10 in Kubernetes Backup Migrations (faun.pub).
### Backup With Velero

  - [blog.devgenius.io: Backup, Restore and Migrate Kubernetes Cluster resources using Velero](https://blog.devgenius.io/backup-restore-and-migrate-kubernetes-cluster-resources-using-velero-a9b6997e4b54?gi=9264b52f5513) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Technical documentation and implementation reference for blog.devgenius.io: Backup, Restore and Migrate Kubernetes Cluster resources using Velero covering Backup with Velero in Kubernetes Backup Migrations (blog.devgenius.io).

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [Ansible](./ansible.md) | [AWS Backup](./aws-backup.md)

