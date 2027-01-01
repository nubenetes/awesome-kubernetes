---
type: curation-hub
okf_version: "0.3"
name: "Chaos Engineering"
dimension: "Platform & Site Reliability"
resource_count: 35
fresh_2025_2026_count: 6
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/chaos-engineering.md"
description: "Top Chaos Engineering resources for 2027, AI-ranked: Chaos Mesh, chaosblade and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# Chaos Engineering

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Platform%20%26%20Site%20Reliability" title="Explore all Platform &amp; Site Reliability categories">Platform &amp; Site Reliability</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>35</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>6</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>3</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-cloud-native-chaos-engineering-and-resilience-testing-litmuschaos-vs-chaos-mesh-vs-cloud">📐 2 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 35 Links ↓</a><a class="v2-intel-v1" href="/v1/chaos-engineering/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: Cloud Native Chaos Engineering and Resilience Testing (LitmusChaos vs. Chaos Mesh vs. Cloud)

!!! info "Prove Steady-State SLOs, PDB Drain Safety and EU DORA Failover Targets With Automated Stop Conditions"
    Chaos experiments must never be uncontrolled outage drills. Pair **[LitmusChaos (`CNCF Incubating`)](https://litmuschaos.io/)** (GitOps/CI workflows + ChaosCenter scorecards) or **[Chaos Mesh (`CNCF Incubating`)](https://chaos-mesh.org/docs/)** (kernel/eBPF Pod, network jitter/partition, FUSE disk I/O, DNS, and clock-skew faults) with cloud-layer fault injectors (**[AWS Fault Injection Service](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** &amp; **[Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)**) behind mandatory **Prometheus / CloudWatch / Azure Monitor auto-abort stop conditions**.

| Resilience Tool | Fault Scope &amp; Mechanism | Control Plane &amp; Automation | Primary Strengths |
| :--- | :--- | :--- | :--- |
| **[LitmusChaos](https://litmuschaos.io/)** (`CNCF Incubating`) | Pod delete, CPU/mem stress, HTTP/network faults via K8s CRDs | `ChaosEngine` + `ChaosExperiment` + ChaosCenter UI + Argo CI gates | Built-in steady-state probes (`HTTP`, `PromQL`, `K8s`) &amp; resilience scorecards |
| **[Chaos Mesh](https://chaos-mesh.org/docs/)** (`CNCF Incubating`) | `PodChaos`, `NetworkChaos`, `IOChaos` (FUSE), `TimeChaos`, `DNSChaos` | `ChaosDaemon` DaemonSet + `Schedule` DAGs + Dashboard | Deep kernel/disk/clock fault fidelity for `CloudNativePG`, `Kafka`, and `etcd` |
| **[AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** &amp; **[Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)** | Full **AZ blackhole**, managed RDS/SQL failover, EBS/Disk detach, API throttle | Native IAM/RBAC scopes + CloudWatch/Azure Monitor `StopConditions` | Proves infrastructure/control-plane &amp; cloud DB failover that Pod chaos misses |

```yaml
apiVersion: litmuschaos.io/v1alpha1
kind: ChaosEngine
metadata:
  name: orders-api-pod-resilience
  namespace: orders-staging
spec:
  engineState: "active"
  chaosServiceAccount: litmus-admin-placeholder
  appinfo:
    appns: "orders-staging"
    applabel: "app=orders-api"
    appkind: "deployment"
  experiments:
    - name: pod-delete
      spec:
        probe:
          - name: orders-health-slo
            type: httpProbe
            mode: Continuous
            runProperties:
              probeTimeout: 2s
              interval: 5s
              retry: 2
            httpProbe/inputs:
              url: "http://orders-api.orders-staging.svc:8080/healthz"
              method:
                get:
                  criteria: "=="
                  responseCode: "200"
```

*What to Notice:* **Never launch fault injection without an automated abort condition** (`&lt;30s` rollback on error-budget burn), restrict **`ChaosDaemon` RBAC** to isolated SRE/chaos namespaces, and run quarterly Game Days alongside **[Velero / VolSync restore tests](kubernetes-backup-migrations.md#architectural-blueprint-kubernetes-backup-disaster-recovery-and-multi-region-resilience)** to satisfy **EU DORA** resilience audits with measured recovery numbers.

### Chaos Engineering Official References

- **[LitmusChaos Documentation](https://litmuschaos.io/)** — CNCF Incubating Kubernetes chaos workflows and resilience probes.
- **[Chaos Mesh Documentation](https://chaos-mesh.org/docs/)** — Kernel/FUSE/eBPF fault injection CRDs (`NetworkChaos`, `IOChaos`, `TimeChaos`).
- **[AWS Fault Injection Service Guide](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** &amp; **[Azure Chaos Studio Overview](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)** — Cloud-managed AZ, VM, and managed database fault simulation.

<center markdown="1">

[![Cloud Native Chaos Engineering and Resilience Testing: LitmusChaos vs. Chaos Mesh vs. AWS FIS and Azure Chaos Studio by Nubenetes](/images/nubenetes_k8s_chaos_engineering_litmus_vs_chaos_mesh_vs_cloud.svg){: width="1600" height="1120" }](/images/nubenetes_k8s_chaos_engineering_litmus_vs_chaos_mesh_vs_cloud.svg)

</center>

*Cross-Linked Hubs: [Kubernetes Backup &amp; DR](kubernetes-backup-migrations.md#architectural-blueprint-kubernetes-backup-disaster-recovery-and-multi-region-resilience) · [AKS + Istio Upgrade 503 Outage RCA](kubernetes-troubleshooting.md) · [Observability &amp; AIOps](grafana.md).*

## Architectural Blueprint: Azure Availability Zone Down Drills With Infrastructure Resiliency Manager

!!! info "Never Trust a Zone-Redundant Design Until You Have Watched It Lose a Zone"
    Generally available since Microsoft Ignite 2026, **[Azure Infrastructure Resiliency Manager (IRM)](https://learn.microsoft.com/en-us/azure/resiliency/infrastructure-resiliency-manager-overview)** unifies resiliency posture scoring with managed **[Availability Zone Down Drills](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-about)** across a workload **[Service Group](https://learn.microsoft.com/en-us/azure/resiliency/goals-recommendations-assign-goals-view-posture)**. Instead of trusting static architecture diagrams, a single drill walks your stack through the full round trip — **fault injection → failover → reprotect → reverse failback → reverse reprotect** — while measuring real application downtime and SLIs in Azure Monitor.

### The 5-Stage Managed AZ Down Drill Lifecycle and Architect Runbook

1. **Five-Stage Round-Trip Execution ([Execute a Zone-Down Drill](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drill-execute))**:
    - **Fault Injection**: Injects Azure-recommended zonal failures powered by **[Azure Chaos Studio](https://learn.microsoft.com/en-us/azure/chaos-studio/chaos-studio-overview)** (plus custom Azure Automation Runbooks for unsupported resources).
    - **Failover &amp; Reprotect**: Executes integrated **[Recovery Plans](https://learn.microsoft.com/en-us/azure/resiliency/recovery-orchestration-plan-about)** so traffic shifts cleanly and replication re-establishes zone redundancy in surviving zones.
    - **Reverse Failback &amp; Reverse Reprotect**: Once validated via manual operator stage gates (`Mark step as complete`), returns workloads to the original zone and restores steady-state protection — leaving no lopsided post-drill topology.
2. **Architect's 3-Step Adoption Playbook**:
    - **Step 1 — Scope, Hypothesis &amp; Abort Authority**: Pick **one Service Group**, write an explicit steady-state hypothesis (target detection/failover RTO and error-rate limit), and designate who holds authority to abort the drill immediately.
    - **Step 2 — Run Outside Production &amp; Measure**: Execute the first drill in pre-prod / staging and time **Fault Detection**, **Failover**, and **Full Recovery** against your SLO baseline while tracking live application downtime.
    - **Step 3 — Archive Report &amp; Harden Runbooks**: Retain the drill report (auditable proof for **EU DORA**, SOC 2, and executive reviews) and turn every surprise quota gap, probe timeout, or manual step into an IaC + runbook fix.
3. **FinOps &amp; Cost Governance ([IRM Pricing &amp; Usage Plans](https://learn.microsoft.com/en-us/azure/resiliency/infrastructure-resiliency-manager-pricing))**:
    - Posture assessments and recommendations (`Zonally Resilient %` and `Backup Enabled %`) are free, whereas **Availability Zone Down Drills are a paid capability** requiring you to enroll the Service Group into a billing **Usage Plan** ahead of recurring Game Days.

| Workload Layer | Azure IRM Built-In Zonal Fault ([Support Matrix](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-support-matrix)) | What It Validates Under AZ Loss | AWS / GCP / Kubernetes Equivalents |
| :--- | :--- | :--- | :--- |
| **Compute &amp; Containers** | **VM &amp; VMSS zone shutdown** + **AKS zonal node pool shutdown** | Surviving-AZ capacity headroom, **[AKS](https://learn.microsoft.com/en-us/azure/reliability/availability-zones-overview)** `PodDisruptionBudget` drain safety, topology spread, &amp; NAP/Karpenter scaling | **[AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** EC2/AZ power interruption · **[LitmusChaos](https://litmuschaos.io/)** / Node drain |
| **Managed Databases** | Forced zonal failover for **Azure SQL**, **PostgreSQL Flexible Server**, and **MySQL Flexible Server** | Zone-redundant standby promotion latency, DNS TTL behavior, and client connection-pool retry jitter | **[AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)** RDS failover · **CloudNativePG** switchover + **[Chaos Mesh](https://chaos-mesh.org/docs/)** |
| **Networking &amp; PaaS** | **Load Balancer** probe override · **App Service** instance stop · **Azure Cache for Redis** primary restart | Clean cross-AZ load-balancer convergence, warm worker capacity, and cache-miss resilience | **[Google Cloud Reliability Testing](https://docs.cloud.google.com/architecture/framework/reliability)** · Envoy outlier ejection |
| **Custom Workloads** | Overridable defaults via **Azure Automation Runbooks** (`Microsoft.Automation`) | Custom vendor appliances, legacy middleware, and proprietary third-party failover scripts | Custom Argo Workflows / Lambda chaos hooks |

```bash
# Prerequisites before defining an AZ Down Drill on target Azure subscriptions
for ns in Microsoft.Chaos Microsoft.Insights Microsoft.OperationalInsights Microsoft.Automation; do
  az provider register --namespace "$ns" --wait
done

# Pre-flight AKS check: confirm zonal spread and safe PDB math before triggering node pool shutdown
az aks nodepool list --resource-group rg-prod-platform --cluster-name aks-shared-eu -o table
kubectl get pdb -A
```

### What to Notice (Common AZ Drill Pitfalls and Cost Governance)

- **Forgetting a Usage Plan blocks drill execution**: Baseline `[Resiliency Overview](https://learn.microsoft.com/en-us/azure/resiliency/resiliency-overview)` posture cards work at no extra charge, but defining and executing an AZ Down Drill fails unless the Service Group is enrolled in a billing **Usage Plan**.
- **Single-zone dependencies hidden inside "zone-redundant" apps**: Drills routinely expose un-zoned NAT Gateways, single-zone LRS persistent disks pinning StatefulSets to the downed zone, or missing connection-pool retry logic after PostgreSQL/SQL failover.
- **Dangerous AKS `PodDisruptionBudget` defaults**: Setting `minAvailable: 100%` or `maxUnavailable: 0` turns a simulated single-zone node pool outage into a stalled recovery cascade (the exact pattern behind real AKS upgrade 503 outages).
- **Skipping Reverse Failback**: Stopping a drill after Stage 2 leaves your staging or production topology running in a degraded or asymmetrical zone layout; complete Stages 4–5 to validate return-to-normal RTO as well.

<center markdown="1">

[![Azure Availability Zone Down Drills Architecture Using Infrastructure Resiliency Manager by Nubenetes](/images/nubenetes_azure_az_down_drill_resiliency_manager.svg){: width="1600" height="1120" }](/images/nubenetes_azure_az_down_drill_resiliency_manager.svg)

</center>

*Official References &amp; Cross-Linked Hubs: **[Azure Resiliency Overview](https://learn.microsoft.com/en-us/azure/resiliency/resiliency-overview)** · **[About AZ Down Drills](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drills-about)** · **[Define Drill](https://learn.microsoft.com/en-us/azure/resiliency/availability-zone-down-drill-define)** · **[IRM Pricing &amp; Usage Plans](https://learn.microsoft.com/en-us/azure/resiliency/infrastructure-resiliency-manager-pricing)** · **[Azure Reliability Testing](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test)** · [Microsoft Azure](azure.md) · [Kubernetes Backup &amp; DR](kubernetes-backup-migrations.md) · [EU Cloud Resilience &amp; DORA](eu-cloud-resilience-sla.md) · [Kubernetes Troubleshooting](kubernetes-troubleshooting.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF INCUBATING</span><span class="v2-pick-card__meta">⭐ 7.7k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/chaos-mesh/chaos-mesh" target="_blank" rel="noopener noreferrer">Chaos Mesh</a></div>
  <p class="v2-pick-card__desc">A robust, CNCF-incubating chaos engineering platform designed for cloud-native ecosystems. Orchestrates extensive failure injections—spanning...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF SANDBOX</span><span class="v2-pick-card__meta">⭐ 6.4k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/chaosblade-io/chaosblade" target="_blank" rel="noopener noreferrer">chaosblade</a></div>
  <p class="v2-pick-card__desc">Alibaba&#x27;s multi-platform chaos engineering tool designed to inject faults across various levels of a system. Specifically targets OS resource...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF INCUBATING</span><span class="v2-pick-card__meta">⭐ 5.7k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/litmuschaos/litmus" target="_blank" rel="noopener noreferrer">Litmus Chaos is a toolset to do chaos engineering in a kubernetes native way. Litmus provides chaos CRDs for Cloud-Native developers and SREs to inject, orchestrate and monitor chaos to find weaknesses in Kubernetes deployments</a></div>
  <p class="v2-pick-card__desc">A CNCF-incubating Kubernetes-native chaos orchestrator. Litmus utilizes Custom Resource Definitions (CRDs) to define chaos experiments as pipeline...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 3.1k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/asobti/kube-monkey" target="_blank" rel="noopener noreferrer">GitHub: kube-monkey</a></div>
  <p class="v2-pick-card__desc">A Go-based Kubernetes implementation of Netflix&#x27;s Chaos Monkey. kube-monkey runs inside k8s clusters to systematically schedule and delete random...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 2k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/powerfulseal/powerfulseal" target="_blank" rel="noopener noreferrer">PowerfulSeal</a></div>
  <p class="v2-pick-card__desc">A Python-based chaos engine designed for Kubernetes. PowerfulSeal operates interactively or via declarative policy configurations to...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 6.7k · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/dastergon/awesome-chaos-engineering" target="_blank" rel="noopener noreferrer">Awesome Chaos Engineering</a></div>
  <p class="v2-pick-card__desc">The premier curated directory of resources, tools, and papers dedicated to the practice of Chaos Engineering. It indexes tools for simulating...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [Chaos Mesh](https://github.com/chaos-mesh/chaos-mesh) | CNCF Incubating | 7.7k | 2026-06 | Apache-2.0 | A robust, CNCF-incubating chaos engineering platform designed for cloud-native ecosystems.... |
    | [Awesome Chaos Engineering](https://github.com/dastergon/awesome-chaos-engineering) | De Facto Standard | 6.7k | 2023-12 | CC0-1.0 | The premier curated directory of resources, tools, and papers dedicated to the practice of... |
    | [chaosblade](https://github.com/chaosblade-io/chaosblade) | CNCF Sandbox | 6.4k | 2026-06 | Apache-2.0 | Alibaba's multi-platform chaos engineering tool designed to inject faults across various... |
    | [Litmus Chaos is a toolset to do chaos engineering in a kubernetes native way. Litmus provides chaos CRDs for Cloud-Native developers and SREs to inject, orchestrate and monitor chaos to find weaknesses in Kubernetes deployments](https://github.com/litmuschaos/litmus) | CNCF Incubating | 5.7k | 2026-11 | Apache-2.0 | A CNCF-incubating Kubernetes-native chaos orchestrator. Litmus utilizes Custom Resource... |
    | [GitHub: kube-monkey](https://github.com/asobti/kube-monkey) | De Facto Standard | 3.1k | 2024-06 | Apache-2.0 | A Go-based Kubernetes implementation of Netflix's Chaos Monkey. kube-monkey runs inside k8s... |
    | [PowerfulSeal](https://github.com/powerfulseal/powerfulseal) | De Facto Standard | 2k | 2023-11 | Apache-2.0 | A Python-based chaos engine designed for Kubernetes. PowerfulSeal operates interactively or... |

<div id="curated-resources" class="v2-resources-start"></div>

## Resilience

### Chaos Engineering

#### Kubernetes Tools

  - **(2025)** [==chaosblade==](https://github.com/chaosblade-io/chaosblade) <span class='md-tag md-tag--info'>⭐ 6.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-09'>🟢 2026-06</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='2026-06' data-added='2026-06-09' data-stars='6352' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='sandbox' data-archived='0' data-level='advanced' data-type='software utility'></span> — Alibaba's multi-platform chaos engineering tool designed to inject faults across various levels of a system. Specifically targets OS resource exhaustion, network degradation, disk I/O bottlenecks, and deep application-layer faults for languages like Java, Go, and C++.
  - **(2024)** [==GitHub: kube-monkey==](https://github.com/asobti/kube-monkey) <span class='md-tag md-tag--info'>⭐ 3.1k</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-06-16'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='2024-06' data-added='2024-06-16' data-stars='3064' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='software utility'></span> — A Go-based Kubernetes implementation of Netflix's Chaos Monkey. kube-monkey runs inside k8s clusters to systematically schedule and delete random Pod instances within designated namespaces, forcing development teams to architect highly redundant and self-healing services.
  - **(2024)** [==PowerfulSeal==](https://github.com/powerfulseal/powerfulseal) <span class='md-tag md-tag--info'>⭐ 2k</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-11-10'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='2023-11' data-added='2023-11-10' data-stars='1987' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='software utility'></span> — A Python-based chaos engine designed for Kubernetes. PowerfulSeal operates interactively or via declarative policy configurations to systematically delete pods, shut down infrastructure nodes, and disrupt networking to reveal platform design flaws.
  - **(2020)** [openshift.com: Introduction to Kraken, a Chaos Tool for OpenShift/Kubernetes](https://www.redhat.com/en/blog/introduction-to-kraken-a-chaos-tool-for-openshift/kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — An introduction to Kraken, Red Hat's open-source chaos engineering engine tailored for OpenShift and Kubernetes. Kraken enables automated node disruptions, namespace-level resource starvation, and API-level faults to locate architecture bottlenecks.
#### Enterprise Platforms

  - **(2025)** [==Chaos Mesh==](https://github.com/chaos-mesh/chaos-mesh) <span class='md-tag md-tag--info'>⭐ 7.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-12'>🟢 2026-06</span> <span class='md-tag md-tag--primary'>[CNCF INCUBATING]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='2026-06' data-added='2026-06-12' data-stars='7747' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='incubating' data-archived='0' data-level='advanced' data-type='saas platform / orchestrator'></span> — A robust, CNCF-incubating chaos engineering platform designed for cloud-native ecosystems. Orchestrates extensive failure injections—spanning network partitions, node failures, system call manipulations, and JVM faults—allowing developers to systematically evaluate Kubernetes stability under load.
  - **(2025)** [==Litmus Chaos is a toolset to do chaos engineering in a kubernetes native way. Litmus provides chaos CRDs for Cloud-Native developers and SREs to inject, orchestrate and monitor chaos to find weaknesses in Kubernetes deployments==](https://github.com/litmuschaos/litmus) <span class='md-tag md-tag--info'>⭐ 5.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--primary'>[CNCF INCUBATING]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='2026-11' data-added='2026-06-09' data-stars='5739' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='incubating' data-archived='0' data-level='advanced' data-type='software utility'></span> — A CNCF-incubating Kubernetes-native chaos orchestrator. Litmus utilizes Custom Resource Definitions (CRDs) to define chaos experiments as pipeline constructs, connecting directly with SRE logging and alerting structures to validate microservices resilience and performance baselines.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2021)** [blog.palark.com: Attaining harmony of chaos in Kubernetes with Chaos Mesh](https://palark.com/blog/chaos-mesh-in-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — An implementation guide for designing complex chaos schedules with Chaos Mesh. Explains how to chain multiple fault injections—such as serial, parallel, and cyclical experiments—to rigorously test system self-healing behaviors.
    - **(2020)** [chaos-mesh.org: Chaos Mesh 1.0: Chaos Engineering on Kubernetes Made Easier](https://chaos-mesh.org/blog/chaos-mesh-1.0-chaos-engineering-on-kubernetes-made-easier)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — The official product release post detailing the stability features of Chaos Mesh 1.0. Focuses on declarative API patterns, simplified helm-based cluster installations, dashboard observability metrics, and execution templates designed for enterprise adoption.
    - **(2020)** [infoq.com: Chaos Engineering on Kubernetes : Chaos Mesh Generally Available with v1.0](https://www.infoq.com/news/2020/10/kubernetes-chaos-mesh-ga)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='news release'></span> — Announces the general availability (1.0) of Chaos Mesh. Details the architectural milestone, highlighting the integration of Kubernetes Custom Resource Definitions, the Chaos Dashboard UI, security policy enforcement, and multi-tenant access controls.

#### Cloud Architecture

  - **(2021)** [aws.amazon.com: Automating and Scaling Chaos Engineering using AWS Fault Injection Simulator](https://aws.amazon.com/blogs/industries/automating-and-scaling-chaos-engineering-using-aws-fault-injection-simulator) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical article'></span> — Details structural blueprints for scaling and automating chaos engineering across multiple accounts using AWS FIS. Illustrates how to integrate fault tests with CI/CD systems and automated event alarms to prevent unintended outages.
  - **(2021)** [aws.amazon.com: Chaos Engineering with LitmusChaos on Amazon EKS](https://aws.amazon.com/blogs/containers/chaos-engineering-with-litmuschaos-on-amazon-eks) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical blog'></span> — Provides an architectural blueprint for integrating LitmusChaos with Amazon EKS. Walks through installing custom resources, setting up experiment workflows for container and node disruptions, and verifying application resilience with AWS native CloudWatch metrics.
  - **(2021)** [aws.amazon.com: Verify the resilience of your workloads using Chaos Engineering](https://aws.amazon.com/blogs/architecture/verify-the-resilience-of-your-workloads-using-chaos-engineering) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical article'></span> — An enterprise guide from AWS demonstrating resilience validation of distributed workloads using chaos principles. Maps failure injection patterns to the AWS Well-Architected Framework, emphasizing targeted, automated disruption sequences that verify high-availability topologies and recovery mechanisms.
  - **(2021)** [Azure Chaos Studio](https://azure.microsoft.com/en-us/products/chaos-studio)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='cloud service'></span> — Provides an overview of Azure Chaos Studio, Microsoft's managed chaos orchestration platform. Explains how to configure fault injection pipelines against virtual machines, AKS clusters, and key-value stores directly inside the Azure portal.
  - **(2021)** [Chaos engineering on Amazon EKS using AWS Fault Injection Simulator](https://aws.amazon.com/blogs/devops/chaos-engineering-on-amazon-eks-using-aws-fault-injection-simulator) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical blog'></span> — A technical walkthrough demonstrating how to orchestrate chaos experiments on Amazon EKS using AWS Fault Injection Simulator (FIS). Highlights configuring managed cluster actions to trigger node terminations, API failures, and container termination within isolated namespaces.
#### Operations Strategy

  - **(2021)** [opensource.com: 5 lessons I learned about chaos engineering for Kubernetes](https://opensource.com/article/21/10/chaos-engineering-kubernetes-ebook)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical article'></span> — Distills key lessons from executing chaos experiments on live Kubernetes clusters. Discusses critical parameters such as understanding container restart policies, the impact of DNS connection caching, resource limit thresholds, and balancing false alert metrics.
  - **(2021)** [thenewstack.io: Chaos Engineering Progressively Moves to Production](https://thenewstack.io/chaos-engineering-progressively-moves-to-production) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='opinion / article'></span> — Discusses the progression of chaos testing directly into production clusters. Focuses on minimizing the blast radius using progressive deployment gates, automated circuit breakers, canary releases, and deep observability to safely capture real-world dependency issues.
  - **(2021)** [thenewstack.io: Use Chaos Engineering to Strengthen Your Incident Response](https://thenewstack.io/use-chaos-engineering-to-strengthen-your-incident-response)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical article'></span> — Explores how structured chaos experiments improve an organization's incident response systems. By executing planned simulations, teams refine alert routing, on-call page distributions, incident runbooks, and cross-functional post-mortems.
#### Curated Resources

  - **(2021)** [blog.container-solutions.com: Comparing Chaos Engineering Tools for Kubernetes Workloads](https://blog.container-solutions.com/comparing-chaos-engineering-tools)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='comparative review'></span> — A comparison evaluating Litmus, Chaos Mesh, and Gremlin for Kubernetes workloads. Analyzes installation paths, custom resource capabilities, visual dashboards, access safety mechanisms, and cost factors to help enterprise teams select the right toolkit.
  - **(2021)** [blog.flant.com: Open Source solutions for chaos engineering in Kubernetes](https://palark.com/blog/chaos-engineering-in-kubernetes-open-source-tools)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='comparative review'></span> — A technical comparison of prominent open-source chaos engineering frameworks in Kubernetes, evaluating kube-monkey, chaoskube, Chaos Mesh, Litmus Chaos, Chaos Toolkit, and KubeInvaders. Provides a selection matrix mapped to deployment complexity and targeted layers.
#### DevOps Culture

  - **(2021)** [thenewstack.io: Chaos Engineering Is Not Just for Ops](https://thenewstack.io/chaos-engineering-is-not-just-for-ops)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='opinion / article'></span> — Advocates for moving failure simulation from an operational security phase directly into the developer workflow. Demonstrates how validating application response limits and fallback boundaries earlier in the software development lifecycle reduces mean-time-to-resolution (MTTR) and builds robust container services.
  - **(2021)** [thenewstack.io: Why Chaos Engineering Isn’t Just for Operations](https://thenewstack.io/why-chaos-engineering-isnt-just-for-operations)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='opinion / article'></span> — Explores why resilience engineering is a collaborative software development responsibility rather than an operational afterthought. Discusses using simulated outages to expose application logic flaws, API dependency assumptions, and downstream cascading failures in production.
  - **(2022)** [thenewstack.io: Operationalizing Chaos Engineering with GitOps](https://thenewstack.io/operationalizing-chaos-engineering-with-gitops) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical article'></span> — Proposes the paradigm of GitOps-driven chaos engineering. By declaring chaos configurations alongside standard application manifests in Git, engineering teams achieve strict auditability, versioning, automated cleanups, and predictable pipeline integration.
  - **(2021)** [thenewstack.io: Breaking Serverless on Purpose with Chaos Engineering](https://thenewstack.io/breaking-serverless-on-purpose-with-chaos-engineering) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical article'></span> — Explores the challenges and methods of injecting faults into ephemeral, serverless environments (e.g., AWS Lambda). Discusses techniques like wrapper-based latency injection, API response mocking, and runtime variable tampering to validate failure paths.
  - **(2021)** [thenewstack.io: Chaos Engineering Made Simple](https://thenewstack.io/chaos-engineering-made-simple)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='beginner' data-type='introductory article'></span> — Simplifies chaos engineering for development teams, presenting an incremental approach to failure testing. Details how minimal disruption sequences in staging help debug configuration fallbacks before attempting large-scale production game days.
  - **(2021)** [thenewstack.io: Develop a Daily Reporting System for Chaos Mesh to Improve System Resilience](https://thenewstack.io/develop-a-daily-reporting-system-for-chaos-mesh-to-improve-system-resilience)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical article'></span> — Details the development of a daily scheduled reporting workflow for Chaos Mesh. Explains how to parse and visualize test experiment outcomes, providing automated resilience scores and history charts for technical stakeholders.
  - **(2021)** [thenewstack.io: Using Chaos Engineering to Improve the Resilience of Stateful Applications on Kubernetes](https://thenewstack.io/using-chaos-engineering-to-improve-the-resilience-of-stateful-applications-on-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical article'></span> — Analyzes specific failure paradigms and risk mitigation patterns when practicing chaos engineering on stateful Kubernetes applications. Evaluates how databases, storage queues, and shared volumes respond to network latency, node crashes, and storage attachment failures.
## Curated Playbooks

  - **(2023)** [==Awesome Chaos Engineering==](https://github.com/dastergon/awesome-chaos-engineering) <span class='md-tag md-tag--info'>⭐ 6.7k</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-12-28'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC0-1.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='2023-12' data-added='2023-12-28' data-stars='6686' data-impact='5' data-lic='CC0-1.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='repository'></span> — The premier curated directory of resources, tools, and papers dedicated to the practice of Chaos Engineering. It indexes tools for simulating network latency, injecting resource stress, and terminating instances across various platforms, with a strong focus on cloud-native environments. This is a must-have reference for engineering teams building self-healing, fault-tolerant distributed systems.
## Chaos Engineering For Kubernetesopenshift

  - **(2026)** [BuggyApp: Simulate performance problems](https://ycrash.io/bg-index.jsp) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2027-01-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — BuggyApp can simulate various performance problems like Memory Leak, OutOfMemoryError, CPU spike, thread leak StackOverflowError, deadlock, unresponsiveness and so on. [youtube: BuggyApp Demo](https://www.youtube.com/watch?v=exsv-RUrUFY&ab_channel=yCrash)
  - **(2026)** [GitHub: monkey-ops, Openshift compliant, no cluster-admin required](https://github.com/joshmsmith/monkey-ops) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2027-01-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — GitHub: monkey-ops, Openshift compliant, no cluster-admin required: Curated technical resource in Chaos Engineering.
  - [awstip.com: Kubernetes Chaos Monkey: A Scheduled Random Pod Deletion Python Script for Testing Cluster Resilience](https://awstip.com/kubernetes-chaos-monkey-a-scheduled-random-pod-deletion-python-script-for-testing-cluster-6eac429554b2) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for awstip.com: Kubernetes Chaos Monkey: A Scheduled Random Pod Deletion Python Script for Testing Cluster Resilience covering Chaos Engineering for kubernetesOpenshift in Chaos Engineering (awstip.com).
  - [pingcap.com: chaos-mesh-action: Integrate Chaos Engineering into Your CI](https://chaos-mesh.org/blog/chaos-mesh-action-integrate-chaos-engineering-into-your-ci) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for pingcap.com: chaos-mesh-action: Integrate Chaos Engineering into Your CI covering Chaos Engineering for kubernetesOpenshift in Chaos Engineering (chaos-mesh.org).
  - [reddit: Help with Kube Monkey setup](https://www.reddit.com/r/openshift/comments/e1j5qzrbac_for_container_access_to_destroy_other)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='2026-06-18' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for reddit: Help with Kube Monkey setup covering Chaos Engineering for kubernetesOpenshift in Chaos Engineering (reddit.com).
## Infrastructure Chaos Engineering

  - **(2026)** [Lights Out, Systems On: Validating Instant Power Loss Readiness](https://engineering.fb.com/2026/06/03/data-center-engineering/lights-out-systems-on-validating-instant-power-loss-readiness) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Lights Out, Systems On: Validating Instant Power Loss Readiness covering Infrastructure Chaos Engineering in Chaos Engineering (engineering.fb.com).
## Introduction

  - [faun.pub: What is Chaos Engineering?](https://faun.pub/what-is-chaos-engineering-a89b64db9af0) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for faun.pub: What is Chaos Engineering? covering Introduction in Chaos Engineering (faun.pub).
## Platform Engineering

  - **(2023)** [Platform Democracy: Rethinking Who Builds and Consumes Your Internal Platform](https://www.syntasso.io/post/platform-democracy-rethinking-who-builds-and-consumes-your-internal-platform) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog post'></span> — Explores the shift from top-down platform imposition to a collaborative platform democracy model where users actively influence platform features. Focuses on Kratix-style platform design that co-creates platform capabilities to better align with actual developer workflows and organizational requirements.

---
💡 **Explore Related:** [SRE](./sre.md) | [DevOps](./devops.md) | [Monitoring](./monitoring.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

