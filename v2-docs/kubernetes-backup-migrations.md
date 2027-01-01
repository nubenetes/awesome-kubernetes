---
type: curation-hub
okf_version: "0.3"
name: "Kubernetes Backup and Migrations"
dimension: "The Container Stack"
resource_count: 42
fresh_2025_2026_count: 15
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-backup-migrations.md"
description: "Top Kubernetes Backup & Migrations resources for 2027, AI-ranked: PX-Backup, PX-Backup: docs and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# Kubernetes Backup and Migrations

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>42</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>15</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-kubernetes-backup-disaster-recovery-and-multi-region-resilience">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 42 Links ↓</a><a class="v2-intel-v1" href="/v1/kubernetes-backup-migrations/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: Kubernetes Backup, Disaster Recovery and Multi-Region Resilience

!!! info "Why Raw etcd Backups Are Never Enough: Reconcile Control Planes With GitOps, Protect PVCs With Velero and VolSync"
    Resilient Kubernetes platforms protect workloads across **three distinct recovery planes**: **GitOps (`Argo CD` / `Flux`)** rebuilds stateless workloads and RBAC declaratively (`RPO = 0`); **[Velero](https://velero.io/docs/)** (`CSI VolumeSnapshots` + Kopia data mover to immutable S3/GCS/Blob Object Lock) and **[VolSync](https://volsync.readthedocs.io/en/stable/)** asynchronously protect persistent volumes against node failure and ransomware; and application-native WAL/Kafka replication paired with **[ExternalDNS](https://kubernetes-sigs.github.io/external-dns/latest/)** GSLB cutover meets **EU DORA** and **NIS2** operational resilience mandates.

<center markdown="1">

[![Kubernetes Backup, Disaster Recovery and Multi-Region Resilience by Nubenetes showing GitOps Stateless Recovery, Velero + CSI Snapshots + VolSync, ExternalDNS GSLB and EU DORA RPO/RTO Tiers](/images/nubenetes_k8s_backup_dr_multi_region.svg){: width="1600" height="1120" }](/images/nubenetes_k8s_backup_dr_multi_region.svg)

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

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF SANDBOX</span><span class="v2-pick-card__meta">⭐ 10k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/velero-io/velero" target="_blank" rel="noopener noreferrer">github.com/vmware-tanzu/velero</a></div>
  <p class="v2-pick-card__desc">Velero is the standard open-source utility for safely backing up and restoring entire Kubernetes cluster structures and persistent volumes. Deeply...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2020</span></div>
  <div class="v2-pick-card__title"><a href="https://kubernetes.io/blog/2020/12/10/kubernetes-1.20-volume-snapshot-moves-to-ga" target="_blank" rel="noopener noreferrer">kubernetes.io: Kubernetes 1.20: Kubernetes Volume Snapshot Moves to GA</a></div>
  <p class="v2-pick-card__desc">Official release notes from the Kubernetes maintainers marking the promotion of CSI Volume Snapshots to General Availability in v1.20....</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://portworx.com/products/portworx-backup" target="_blank" rel="noopener noreferrer">PX-Backup</a></div>
  <p class="v2-pick-card__desc">Curator Insight presents a dedicated backup manager for stateful pods. Live Grounding validates PX-Backup&#x27;s ability to offer...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://www.baculasystems.com" target="_blank" rel="noopener noreferrer">Bacula Enterprise for OpenShift and Kubernetes 🌟</a></div>
  <p class="v2-pick-card__desc">Bacula Enterprise provides high-volume, multi-tenant physical and cloud-native backup architectures for OpenShift and Kubernetes. Implements...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">⭐ 336 · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/gardener/etcd-backup-restore" target="_blank" rel="noopener noreferrer">github.com/gardener/etcd-backup-restore</a></div>
  <p class="v2-pick-card__desc">Developed under the Gardener project, this agent automates snapshot generation, compression, and synchronization of multi-node ETCD clusters....</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/konveyor" target="_blank" rel="noopener noreferrer">github.com/konveyor 🌟</a></div>
  <p class="v2-pick-card__desc">An open-source modernization and migration suite designed to analyze, refactor, and migrate complex application workloads to Kubernetes across...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [github.com/vmware-tanzu/velero](https://github.com/velero-io/velero) | CNCF Sandbox | 10k | 2026-10 | Apache-2.0 | Velero is the standard open-source utility for safely backing up and restoring entire... |
    | [longhorn issue: Move replica to a different server](https://github.com/longhorn/longhorn/issues/292) | Enterprise-Stable | 8.1k | 2026-11 | Apache-2.0 | A critical technical discussion dealing with manual scheduling, evacuation, and relocation... |
    | [Stash](https://github.com/stashed/stash) | Enterprise-Stable | 1.4k | 2026-10 | N/A | An advanced Kubernetes-native operator utilizing Restic underneath to back up stateful... |
    | [kube-backup: Kubernetes resource state sync to git](https://github.com/pieterlange/kube-backup) | Community-Tool | 493 | 2023-05 | MIT | Automates Kubernetes resource state replication directly to target Git repositories. This... |
    | [k8s-snapshots: Automatic Volume Snapshots on Kubernetes](https://github.com/miracle2k/k8s-snapshots) | Legacy | 349 | 2026-01 | BSD-2-Clause | An early volume snapshotting manager targeting GCE Persistent Disks and AWS EBS volumes... |
    | [github.com/gardener/etcd-backup-restore](https://github.com/gardener/etcd-backup-restore) | Enterprise-Stable | 336 | 2026-10 | Apache-2.0 | Developed under the Gardener project, this agent automates snapshot generation,... |
    | [github.com/konveyor/crane: Crane 2.0 🌟](https://github.com/migtools/crane) | Enterprise-Stable | 58 | 2026-11 | Apache-2.0 | Crane 2.0 provides continuous state synchronization, target resource modifications, and... |
    | [github.com/konveyor 🌟](https://github.com/konveyor) | Enterprise-Stable | N/A | N/A | N/A | An open-source modernization and migration suite designed to analyze, refactor, and migrate... |

<div id="curated-resources" class="v2-resources-start"></div>

## Infrastructure

### Data Protection

#### Kubernetes Backup Operators

  - **(2026)** [==github.com/vmware-tanzu/velero==](https://github.com/velero-io/velero) <span class='md-tag md-tag--info'>⭐ 10k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-30'>🟢 2026-10</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-10' data-added='2026-06-12' data-stars='10366' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='sandbox' data-archived='0' data-level='intermediate' data-type='tool'></span> — Velero is the standard open-source utility for safely backing up and restoring entire Kubernetes cluster structures and persistent volumes. Deeply integrates with both raw cloud APIs and file-level utilities like Kopia and Restic.
  - **(2025)** [**k8up.io**](https://k8up.io) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='operator'></span> — K8up uses standard CRD objects to configure high-frequency Restic backups on selected persistent volumes. Offers integrated S3 exports, backup target management, and pruning policies.
  - **(2024)** [**Stash**](https://github.com/stashed/stash) <span class='md-tag md-tag--info'>⭐ 1.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-21'>🟢 2026-10</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='2026-10' data-added='2026-05-15' data-stars='1424' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='operator'></span> — An advanced Kubernetes-native operator utilizing Restic underneath to back up stateful persistent volumes. Stash implements native CSI VolumeSnapshot integrations to handle application-consistent recovery processes with automated deduplication.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [**akomljen.com: Kubernetes Backup and Restore with Velero 🌟**](https://akomljen.com/kubernetes-backup-and-restore-with-velero) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — A comprehensive configuration guide explaining how to deploy Velero, provision target S3 object storage adapters, and set up recurring scheduled backups for highly dynamic microservices.
    - **(2021)** [**cloud.redhat.com: Velero Backup and Restore of an Application Using gp2 StorageClass on ROSA**](https://www.redhat.com/en/blog/velero-backup-and-restore-of-an-application-using-gp2-storageclass-on-rosa) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — A detailed technical walkthrough describing how to deploy Velero to safeguard stateful applications running on Red Hat OpenShift Service on AWS (ROSA) using AWS gp2 and gp3 storage architectures.

#### CSI Integration

  - **(2020)** [==kubernetes.io: Kubernetes 1.20: Kubernetes Volume Snapshot Moves to GA==](https://kubernetes.io/blog/2020/12/10/kubernetes-1.20-volume-snapshot-moves-to-ga) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Official release notes from the Kubernetes maintainers marking the promotion of CSI Volume Snapshots to General Availability in v1.20. Standardized the storage-provider APIs across the entire ecosystem.
  - **(2021)** [blog.palark.com: Kubernetes snapshots: What are they and how to use them? 🌟](https://palark.com/blog/kubernetes-snaphots-usage) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — A complete layout detailing how to schedule and declare VolumeSnapshots under modern storage drivers. Details physical storage driver dependencies and resource allocation guidelines.
#### Application Consistency

  - **(2022)** [**infracloud.io: Protecting Kubernetes applications data using Kanister**](https://www.infracloud.io/blogs/protecting-kubernetes-applications-with-kanister) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Provides a comprehensive architectural analysis of utilizing Kanister blueprints to protect critical application data. Kanister maps complex application hooks directly to standard custom resource APIs, safeguarding operational states during live runs.
  - **(2021)** [thenewstack.io: DevSecOps Teams Need Application-Consistent Backups for Kubernetes Workloads](https://thenewstack.io/devsecops-teams-need-application-consistent-backups-for-kubernetes-workloads) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Advocates for implementing database-consistent backup workflows within DevSecOps delivery pipelines. Details the structural flaws of restoring crash-consistent volumes, pushing for runtime isolation during live backup sessions.
  - **(2022)** [**dev.to: Kubernetes Backup & Restore made easy! 🌟**](https://dev.to/techworld_with_nana/kubernetes-backup-restore-made-easy-2nlg) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='article'></span> — A conceptual guide simplifying disaster recovery strategies for new administrators. Compares raw etcdctl database snapshots against enterprise, metadata-aware operator workflows like Velero.
  - **(2022)** [thenewstack.io: K8s Backup and Disaster Recovery Is More Important Than Ever](https://thenewstack.io/k8s-backup-and-disaster-recovery-is-more-important-than-ever) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='article'></span> — Explores the growing ransomware threat vectors targeting cloud-native topologies. Explains how mutable container environments require highly distributed, immutable storage targets and separate configuration backups.
  - **(2023)** [kube-backup: Kubernetes resource state sync to git](https://github.com/pieterlange/kube-backup) <span class='md-tag md-tag--info'>⭐ 493</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-05-31'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='2023-05' data-added='2023-05-31' data-stars='493' data-impact='3' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Automates Kubernetes resource state replication directly to target Git repositories. This pattern acts as an early architectural precursor to fully fledged declarative GitOps platforms, maintaining a point-in-time configuration ledger.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [**percona.com: Using Volume Snapshot/Clone in Kubernetes (GKE & Percona Kubernetes Operator for XtraDB Cluster)**](https://www.percona.com/blog/using-volume-snapshot-clone-in-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — A technical case study using GKE CSI Volume Snapshots alongside the Percona Operator for MySQL XtraDB. Outlines mechanisms for zero-downtime database point-in-time synchronization and replication strategies.
    - **(2020)** [k8s-snapshots: Automatic Volume Snapshots on Kubernetes](https://github.com/miracle2k/k8s-snapshots) <span class='md-tag md-tag--info'>⭐ 349</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-01-05'>🟢 2026-01</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-2-Clause</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='2026-01' data-added='2026-01-05' data-stars='349' data-impact='2' data-lic='BSD-2-Clause' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — An early volume snapshotting manager targeting GCE Persistent Disks and AWS EBS volumes inside Kubernetes. It is largely considered legacy, superseded by standardised CSI volume driver capabilities.

### Enterprise Backup

#### Proprietary Platforms

  - **(2025)** [**Bacula Enterprise for OpenShift and Kubernetes 🌟**](https://www.baculasystems.com) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='product'></span> — Bacula Enterprise provides high-volume, multi-tenant physical and cloud-native backup architectures for OpenShift and Kubernetes. Implements specialized volume snapshotting modules with security-hardened air-gapped target integrations.
  - **(2025)** [**PX-Backup: docs**](https://docs.portworx.com/portworx-backup-on-prem) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='documentation'></span> — Official operational documentation for Portworx Backup (PX-Backup). Walks through multi-tenant metadata backups, scheduling pipelines, and application-consistent target snapshots.
  - **(2025)** [**Trillio**](https://trilio.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='product'></span> — Trilio offers a Kubernetes-native data protection software suite. Facilitates high-speed, programmatic volume and metadata replication, multi-cloud migration, and ransomware mitigation across large clusters.
  - **(2025)** [**TrillioVault for Kubernetes**](https://www.trilio.io/triliovault-for-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='product'></span> — TrilioVault for Kubernetes is a policy-driven backup manager designed for GitOps and multi-cloud container setups. Captures complete application layouts, secret configurations, and dynamic CSI volumes.
  - **(2021)** [**thenewstack.io: Kasten K10 V4.5: Grafana Observability, More Edge Support**](https://thenewstack.io/kasten-k10-v4-5-grafana-observability-more-edge-support) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Explores the Kasten K10 v4.5 software release, introducing native Prometheus-driven Grafana monitoring profiles and enhanced protection rules for decentralized Edge compute clusters.
  - **(2021)** [**cloud.google.com: Announcing Backup for GKE: the easiest way to protect GKE workloads**](https://cloud.google.com/blog/products/storage-data-transfer/google-cloud-launches-backups-for-gke) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — An announcement introducing Backup for GKE, a fully-managed Google Cloud service for GKE environments. Operates via the GCP API control plane to restore configurations and storage elements natively.
  - **(2020)** [aithority.com: Bacula Systems Announces World’s First Enterprise-Class Backup and Recovery Solution for Red Hat OpenShift](https://aithority.com/it-and-devops/cloud/bacula-systems-announces-worlds-first-enterprise-class-backup-and-recovery-solution-for-red-hat-openshift) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Highlights the integration of Bacula's backup engines within Red Hat OpenShift clusters. Offers direct bare-metal and hybrid-cloud state serialization and disaster recovery procedures compatible with traditional SANs.
### Workload Mobility

#### Migration Toolkits

  - **(2025)** [**github.com/konveyor 🌟**](https://github.com/konveyor) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2026-05-17' data-stars='0' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='product'></span> — An open-source modernization and migration suite designed to analyze, refactor, and migrate complex application workloads to Kubernetes across multiple physical and cloud ecosystems.
  - **(2024)** [**github.com/konveyor/crane: Crane 2.0 🌟**](https://github.com/migtools/crane) <span class='md-tag md-tag--info'>⭐ 58</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-04'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='2026-11' data-added='2026-06-12' data-stars='58' data-impact='4' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='advanced' data-type='tool'></span> — Crane 2.0 provides continuous state synchronization, target resource modifications, and mock-run configurations to assist operators with real-time Kubernetes cluster replatforming campaigns.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2022)** [**kubebyexample.com: Migrating to Kubernetes with Open Source Tools (Konveyor, Tackle, KubeVirt, Forklift) 🌟**](https://kubebyexample.com/community/blog/migrating-to-kubernetes-with-open-source-tools) 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — A detailed community report detailing the deployment profiles of Konveyor, Tackle, KubeVirt, and Forklift. Walks through translating legacy application profiles into clean Kubernetes blueprints.
    - **(2021)** [**containerjournal.com: Red Hat, IBM Launch Konveyor to Aggregate Kubernetes Tools**](https://cloudnativenow.com/features/red-hat-ibm-launch-konveyor-to-aggregate-kubernetes-tools) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Announces the launch of the Konveyor community workspace, bringing together migration tools under a single framework backed by Red Hat and IBM to facilitate migration paths into Kubernetes.
    - **(2021)** [youtube: Crane 2 Preview: Introduction and Demo](https://www.youtube.com/watch?v=esIZS7PVrvs) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/esIZS7PVrvs' data-yt-raw='https://www.youtube.com/watch?v=esIZS7PVrvs' data-yt-short='0' data-yt-title='youtube: Crane 2 Preview: Introduction and Demo'>▶ Watch</button> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='video'></span> — A practical walk-through demonstrating Crane's core architecture. Highlights dynamic resource mapping, metadata updates, and persistent volume sync during migration windows.

### Storage Systems

#### Openshift Ecosystem

  - **(2021)** [**thenewstack.io: Red Hat Brings Backup, Snapshots to OpenShift Container Storage**](https://thenewstack.io/red-hat-brings-backup-snapshots-to-openshift-container-storage) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Examines the native storage snapshot and restoration interfaces added to Red Hat OpenShift Container Storage (now ODF). Demonstrates policy-driven volume protection and native multi-cloud replication architectures.
  - **(2021)** [blocksandfiles.com: Red Hat OpenShift now does container storage backup 🌟](https://www.blocksandfiles.com/container-storage/2021/01/27/red-hat-openshift-now-does-container-storage-backup/1611166) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — An industry report outlining Red Hat OpenShift's container storage data protection upgrades. Evaluates backup orchestration solutions addressing scale constraints in multi-tenant enterprise data pools.
  - **(2021)** [**longhorn issue: Move replica to a different server**](https://github.com/longhorn/longhorn/issues/292) <span class='md-tag md-tag--info'>⭐ 8.1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='2026-11' data-added='2026-06-14' data-stars='8050' data-impact='4' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='advanced' data-type='issue/discussion'></span> — A critical technical discussion dealing with manual scheduling, evacuation, and relocation patterns for Longhorn storage replicas. Serves as an operational guide for maintaining state synchronization across multi-node topologies.
### Control Plane

#### ETCD Administration

  - **(2025)** [**github.com/gardener/etcd-backup-restore**](https://github.com/gardener/etcd-backup-restore) <span class='md-tag md-tag--info'>⭐ 336</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='2026-10' data-added='2026-06-14' data-stars='336' data-impact='4' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='advanced' data-type='tool'></span> — Developed under the Gardener project, this agent automates snapshot generation, compression, and synchronization of multi-node ETCD clusters. Continuously writes transactional delta logs to private S3 endpoints.
  - **(2022)** [youtube: Kubernetes.. ETCD Backup and Restore... Very Easy Steps... CKA Exam Tips..](https://www.youtube.com/watch?app=desktop&v=mODkt1OJDew) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/mODkt1OJDew' data-yt-raw='https://www.youtube.com/watch?app=desktop&amp;v=mODkt1OJDew' data-yt-short='0' data-yt-title='youtube: Kubernetes.. ETCD Backup and Restore... Very Easy Steps... CKA Exam Tips..'>▶ Watch</button> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='video'></span> — Provides step-by-step practical walk-throughs targeting control plane security and ETCD maintenance. Focuses on snapshot generation, certificates handling, and standard cluster restoration patterns.
### Disaster Recovery

  - **(2022)** [rancher.com: The No. 1 Rule of Disaster Recovery](https://www.suse.com/c/rancher_blog/the-no-1-rule-of-disaster-recovery) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='article'></span> — Establishes structural tenets of safe state replication within highly volatile container topologies. Emphasizes separating control-plane (ETCD) states from operational volume backups to enforce predictable restore behaviors.
  - **(2021)** [thenewstack.io: Cloud Native Backups, Disaster Recovery and Migrations on Kubernetes](https://thenewstack.io/cloud-native-backups-disaster-recovery-and-migrations-on-kubernetes) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='article'></span> — Examines structural paradigm shifts from VM-level backups to container-native, application-aware snapshots inside Kubernetes. Outlines how to decouple configuration matrices from underlying persistent storage objects for scalable restoration.
### Cluster Management

  - **(2024)** [RKE2 Standalone Disaster Recovery Guide](https://support.tools/post/rke2-standalone-disaster-recovery) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='' data-added='2024-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='guide'></span> — Critical disaster recovery operational manual targeting RKE2 standalone clusters. Focuses on backup restoration, etcd snapshot recovery, and certificate rotation when cluster management planes fail.
## Kubernetes Storage

  - **(2026)** [**PX-Backup**](https://portworx.com/products/portworx-backup) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-18' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='product'></span> — Curator Insight presents a dedicated backup manager for stateful pods. Live Grounding validates PX-Backup's ability to offer application-consistent backups, multi-cloud cross-cluster migrations, and instantaneous disaster recovery schedules. It is a premium product for compliance-driven stateful setups.
## Backup With Kasten K10

  - **(2026)** [Kasten](https://www.veeam.com/environments/containers/kubernetes-backup) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2027-01-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Kasten: Curated technical resource in Kubernetes Backup & Migrations.
  - [faun.pub: Kasten K10 on KubeSphere to Ensure Kubernetes Backup and Restore](https://faun.pub/kasten-k10-on-kubesphere-to-ensure-kubernetes-backup-and-restore-1bc59a0b91aa) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for faun.pub: Kasten K10 on KubeSphere to Ensure Kubernetes Backup and Restore covering Backup with Kasten K10 in Kubernetes Backup Migrations (faun.pub).
## Databases

  - **(2025)** [Automate SQL Server Backups with PowerShell](https://datacrazyworld.com/index.php/2025/03/16/automatiza-backups-de-sql-server-con-powershell) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Demonstrates native PowerShell script templates to automate Microsoft SQL Server backups. Offers a valuable guide for planning traditional database state transitions into hybrid Kubernetes clusters.
## Kubernetes

  - **(2022)** [martinheinz.dev: Backup-and-Restore of Containers with Kubernetes Checkpointing API](https://martinheinz.dev/blog/85) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog post'></span> — The Kubernetes Checkpointing API introduces the revolutionary ability to freeze and snapshot a running container's state to disk for backup or migration purposes. This technical analysis demonstrates how to leverage this API to capture memory-level states, enabling ultra-fast recovery and deep forensics of active workloads. However, as of 2026, this feature remains highly experimental and runtime-dependent.
  - **(2021)** [thenewstack.io: 5 Best Practices to Back up Kubernetes](https://thenewstack.io/5-best-practices-to-back-up-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='blog post'></span> — Ensuring disaster recovery capability in Kubernetes requires robust backup strategies for both cluster state (etcd) and persistent volume data. This reference highlights best practices including scheduling automated snapshot intervals, isolating backup storage, and regularly testing recovery procedures. Adhering to these patterns safeguards enterprise workloads against data corruption and ransomware.
## Backup With Velero

  - [blog.devgenius.io: Backup, Restore and Migrate Kubernetes Cluster resources using Velero](https://blog.devgenius.io/backup-restore-and-migrate-kubernetes-cluster-resources-using-velero-a9b6997e4b54) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for blog.devgenius.io: Backup, Restore and Migrate Kubernetes Cluster resources using Velero covering Backup with Velero in Kubernetes Backup Migrations (blog.devgenius.io).
## Cloud-native Migration

  - **(2022)** [slideshare.net: Migrating Java JBoss EAP Applications to Kubernetes With' S2I](https://www.slideshare.net/KonveyorIO/migrating-java-jboss-eap-applications-to-kubernetes-with-s2i) 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2026-06-14' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='presentation'></span> — Presentation outlining migration strategies for porting legacy Java JBoss EAP applications into Red Hat OpenShift/Kubernetes using Source-to-Image (S2I). While S2I remains an enterprise staple in traditional OpenShift pipelines, the industry in 2026 has increasingly shifted toward Cloud Native Buildpacks.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [Ansible](./ansible.md) | [AWS Backup](./aws-backup.md)

