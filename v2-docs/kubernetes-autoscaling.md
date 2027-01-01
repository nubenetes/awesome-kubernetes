---
type: curation-hub
okf_version: "0.3"
name: "Autoscaling"
dimension: "The Container Stack"
resource_count: 68
fresh_2025_2026_count: 11
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-autoscaling.md"
description: "Top Kubernetes Autoscaling resources for 2026, AI-ranked: Karpenter v1.15.2 Release, kubectl-vpa and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# Autoscaling

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>68</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>11</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-kubernetes-autoscaling-hpa-vs-vpa-vs-cluster-autoscaler">📐 3 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 68 Links ↓</a><a class="v2-intel-v1" href="/v1/kubernetes-autoscaling/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLF-sI1t2ehbs">Kubernetes Autoscaling (HPA/KEDA/Karpenter)</a> · <a href="https://www.youtube.com/playlist?list=PLZ-bpd1sEISs">Kubernetes Rightsizing &amp; FinOps</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

## Architectural Blueprint: Kubernetes Autoscaling — HPA vs. VPA vs. Cluster Autoscaler

!!! info "Pick the Right Autoscaler — Or Pay in Outages and Cloud Bills"
    Kubernetes ships three complementary autoscalers, and each scales a different dimension: **[HPA (Horizontal Pod Autoscaler)](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** adds **more pods**, **[VPA (Vertical Pod Autoscaler)](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler)** creates **bigger pods** by right-sizing requests, and **[Cluster Autoscaler (`CA`)](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler)** launches **more nodes** when Pods stall in `Pending`. Understanding how they interact prevents both cascading outages and runaway cloud spend.

| Dimension | [HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/) (Horizontal Pod Autoscaler) | [VPA](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler) (Vertical Pod Autoscaler) | [Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler) (CA) |
| :--- | :--- | :--- | :--- |
| **What It Scales** | **Pod replica count** (more/fewer pods) | **Pod `resources.requests`** (bigger/smaller pods) | **Worker node count** (more/fewer cloud VMs) |
| **Trigger &amp; Exact Mechanics** | Queries **[Metrics Server](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/)** (e.g., 90% CPU vs. 60% target) → computes `ceil(2 × 90 ÷ 60) = 3` replicas → updates Deployment/ReplicaSet | Recommender inspects usage history (e.g., `cpu: 250m → 500m`, `mem: 256Mi → 512Mi`) → Updater evicts stale pod → Admission Controller injects new spec on recreate | Detects `Pending` pods failing scheduling (`Insufficient CPU / memory`) → calls cloud VM pool (ASG/VMSS/MIG) to add a node; removes nodes idle for ~10 min |
| **Pod Disruption** | **Non-disruptive** on scale-out; graceful termination on scale-in | Evicts and restarts pod to apply changes (mitigated by **[In-Place Pod Resize](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)**) | Drains and terminates underutilized nodes during scale-down |
| **Best For** | **Spiky, stateless traffic** and queue-backed workers | Workloads with **unknown or misconfigured CPU/memory requests** | Pods stuck in **`Pending`** because existing cluster nodes are full |
| **Cloud Native Pairs** | **[KEDA](https://keda.sh/docs/latest/)** adds event/lag triggers &amp; scale-to-zero | Use `Off` recommendation mode alongside HPA or **[In-Place Pod Resize](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)** | **[Karpenter](https://karpenter.sh/docs/)** offers faster node provisioning than traditional node-group CA |

### The Rules to Remember in Production

1. **Pair HPA + Cluster Autoscaler (or Karpenter) for Spikes**:
    - Traffic spikes trigger **HPA** to add Pod replicas; once existing nodes saturate (`95%` allocated) and new Pods stall as `Pending`, **Cluster Autoscaler** (or **[Karpenter](https://karpenter.sh/docs/)**) launches nodes so those replicas actually schedule.
2. **Never Run HPA and VPA on the Same CPU or Memory Metric**:
    - Running HPA and VPA concurrently on the same CPU or memory signal causes thrashing as both controllers fight each other. Run **VPA in recommendation-only (`Off`) mode** when HPA owns CPU/memory, or drive HPA via external queue/RPS metrics (**[KEDA](https://keda.sh/docs/latest/)**) while VPA manages baseline requests.
3. **Audit Metrics Server and Explicit Resource Requests First**:
    - Both HPA utilization calculations and CA/scheduler feasibility checks rely on valid **[Metrics Server](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/)** telemetry and accurate container `resources.requests`.

<center markdown="1">

[![HPA vs. VPA vs. Cluster Autoscaler in Kubernetes — More Pods vs. Bigger Pods vs. More Nodes by Nubenetes](/images/nubenetes_kubernetes_hpa_vpa_cluster_autoscaler.svg){: width="1600" height="1130" }](/images/nubenetes_kubernetes_hpa_vpa_cluster_autoscaler.svg)

</center>

*Official References &amp; Cross-Linked Hubs: **[Kubernetes HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** · **[Kubernetes VPA](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler)** · **[Kubernetes Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler)** · **[Metrics Server &amp; Pipeline](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/)** · **[In-Place Pod Resize](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)** · **[KEDA](https://keda.sh/docs/latest/)** · **[Karpenter](https://karpenter.sh/docs/)** · [Kubernetes Pod Lifecycle](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [Kubernetes Troubleshooting](kubernetes-troubleshooting.md) · [Cloud FinOps](finops.md).*

## Architectural Blueprint: How Karpenter Scales Kubernetes Nodes (6-Step Lifecycle and FinOps Consolidation)

> **Karpenter doesn't simply add more nodes — it continuously evaluates how infrastructure capacity aligns with workload requirements.** Unlike traditional Cluster Autoscaler setups tied to fixed node groups (ASG / VMSS / MIG), **[Karpenter](https://karpenter.sh/docs/)** watches unschedulable `Pending` Pods directly, provisions right-sized cloud compute via **`NodePool`** and **`NodeClaim`** APIs, and actively consolidates underutilized nodes to cut cloud spend.

<center markdown="1">

[![How Karpenter Scales Kubernetes Nodes — 6-Step Lifecycle (Steady, Surge, Provision, Schedule, Scale Down, Consolidate) and FinOps Consolidation by Nubenetes](/images/nubenetes_karpenter_node_autoscaling_lifecycle.svg){: width="1600" height="1180" }](/images/nubenetes_karpenter_node_autoscaling_lifecycle.svg)

</center>

### The 6-Step Karpenter Scaling Lifecycle

| Stage | Cluster State | Controller &amp; Scheduler Action | Architectural &amp; FinOps Impact |
| :--- | :--- | :--- | :--- |
| **1. Steady State** | 1 Ready 4-CPU Node running 4 × 1-CPU Pods (`4/4 CPU` allocated) | All Pods are bound cleanly; no unschedulable workloads wait in queue | Baseline steady utilization with zero stranded compute slack |
| **2. Surge** | Traffic increases; 2 new Pods (`Pod 5`, `Pod 6`) created as `Pending` | `kube-scheduler` cannot fit new `resources.requests` and records `Insufficient CPU` | Pending Pod events immediately signal **[Karpenter](https://karpenter.sh/docs/)** without waiting for slow cluster metrics lags |
| **3. Provision** | Existing node saturated; 2 Pods queued | Karpenter evaluates **[Pod scheduling constraints](https://karpenter.sh/docs/concepts/scheduling/)** and **[NodePool requirements](https://karpenter.sh/docs/concepts/nodepools/)** (CPU/mem, zones, Spot/On-Demand, taints) and creates a `NodeClaim` directly against the cloud provider API | Eliminates pre-configured ASG/node-group bottlenecks by selecting the best-fitting instance type in seconds |
| **4. Schedule** | New Node joins `Ready` (`1 → 2` Nodes) | `kube-scheduler` binds `Pod 5` and `Pod 6` onto the newly provisioned Node | Workload concurrency scales smoothly (`6 Desired · 6 Scheduled · 0 Pending`) |
| **5. Scale Down** | Application traffic subsides (`6 → 2` Pods) | Node 2 becomes empty (`0/4 CPU`) and Node 1 drops to 50% idle (`2/4 CPU`) | Cluster sits at 25% utilization — triggering Karpenter's continuous disruption evaluator |
| **6. Consolidate** | Underutilized / empty nodes detected | **[Karpenter Disruption](https://karpenter.sh/docs/concepts/disruption/)** terminates empty Node 2 and replaces the 4-CPU Node 1 with a cheaper right-sized 2-CPU node (respecting `PodDisruptionBudgets` &amp; `consolidateAfter`) | Eliminates stranded compute cost while keeping workloads healthy (`100%` bin-packed onto smaller compute) |

### HPA vs. VPA vs. Karpenter vs. Cluster Autoscaler — Clear Responsibility Split

| Controller | Scaling Plane | Primary Unit Scaled | Core Responsibility |
| :--- | :--- | :--- | :--- |
| **[HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** (+ **[KEDA](https://keda.sh/docs/latest/)**) | **Application Layer** | Pod **replica count** | Scales application concurrency up/down in response to CPU, memory, RPS, or queue lag |
| **[VPA](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler)** | **Workload Spec Layer** | Pod **`resources.requests`** | Adjusts CPU and memory requests so scheduler bin-packing reflects real usage |
| **[Karpenter](https://karpenter.sh/docs/)** | **Node &amp; FinOps Layer** | Right-sized **Nodes (`NodeClaim`)** | Provisions fit-for-purpose compute directly from cloud APIs and continuously consolidates/replaces oversized or idle nodes |
| **[Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler)** | **Node Pool Layer** | Fixed **Node Groups (ASG / VMSS)** | Scales homogeneous pre-defined cloud instance groups when Pods sit `Pending` and terminates empty ~10m-idle nodes |

!!! warning "Garbage In, Expensive Nodes Out — Resource Requests Drive Every Decision"
    Even with an intelligent autoscaler like **[Karpenter](https://karpenter.sh/docs/)**, inflated or missing container **`resources.requests`** distort scheduler bin-packing and force over-provisioned VMs. Audit **[Kubernetes Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)**, use **VPA in recommendation (`Off`) mode** or workload profiling to calibrate requests, and configure `PodDisruptionBudgets` alongside **[Karpenter Disruption budgets](https://karpenter.sh/docs/concepts/disruption/)** so consolidation stays safe and cost-efficient.

### Official Documentation and References

- **[Karpenter Official Documentation](https://karpenter.sh/docs/)** — Just-in-time Kubernetes node provisioning and lifecycle architecture.
- **[Karpenter NodePools Concept](https://karpenter.sh/docs/concepts/nodepools/)** — Constraining instance categories, zones, capacities (`spot` / `on-demand`), and consolidation limits.
- **[Karpenter Scheduling Constraints](https://karpenter.sh/docs/concepts/scheduling/)** — How node selectors, affinity, topology spread, and taints/tolerations steer provisioning.
- **[Karpenter Disruption and Consolidation](https://karpenter.sh/docs/concepts/disruption/)** — Automated empty-node termination, multi-node replacement consolidation, drift, and disruption budgets.
- **[AWS EKS Best Practices for Karpenter](https://docs.aws.amazon.com/eks/latest/best-practices/karpenter.html)** — Production guidance for NodePools, Spot diversification, and interruption handling on EKS.
- **[Azure AKS Node Autoprovisioning (NAP)](https://learn.microsoft.com/en-us/azure/aks/node-autoprovision)** — Karpenter-powered managed node provisioning on Azure Kubernetes Service.
- **[Kubernetes Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)** — Defining accurate CPU and memory `requests` and `limits` for predictable autoscaling.

## Architectural Blueprint: Event-Driven and Scale-to-Zero Autoscaling (KEDA vs. HPA vs. VPA vs. Knative)

!!! info "Scale to Zero on Idle Queues and Bursty HTTP — Without Losing HPA Stability or Downstream Database Health"
    **[Kubernetes HPA](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** excels at keeping stateless HTTP Pods warm (`1 → N` on CPU/memory), whereas **[KEDA (`CNCF Graduated`)](https://keda.sh/docs/latest/)** brings **`0 → N` event-driven scaling** across `65+` queue, streaming, Prometheus, and cron triggers (`ScaledObject` &amp; batch `ScaledJob`), and **[Knative Serving (`CNCF Incubating`)](https://knative.dev/docs/)** delivers **serverless HTTP request concurrency (`0 → N`)** with `Activator` buffering and immutable `Revision` canary routing.

| Engine | Minimum Replicas | Primary Scaling Signal | Control Loop / Activation | Best Production Fit |
| :--- | :--- | :--- | :--- | :--- |
| **Native `HPA v2`** | `>= 1` (Always warm) | CPU, Memory, Custom/External Metrics | `15s` Metrics Server sync loop | Core stateless REST/gRPC APIs requiring zero cold start |
| **`KEDA` (`ScaledObject` / `ScaledJob`)** | **`0` to `N`** | `65+` Scalers (Kafka lag, SQS, Service Bus, PromQL, Cron) | `KEDA Operator` (`0↔1`) + `Metrics Adapter → HPA` (`1↔N`) | Queue workers, event consumers, batch jobs, overnight FinOps shutdown |
| **`Knative Serving` (`KPA`)** | **`0` to `N`** | In-flight HTTP/gRPC concurrency &amp; RPS per `Revision` | `Activator` holds HTTP requests during cold boot + `queue-proxy` | Burst webhooks, developer functions, internal serverless HTTP apps |
| **`VPA` (`Off` Mode) + `Karpenter`** | Pod `requests` + Nodes | Historical CPU/Mem + `Pending` Pod bin-packing | Vertical right-sizing recs + just-in-time `NodeClaim` provisioning | Pairing accurate Pod sizing with fast scale-down consolidation |

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: orders-worker-scaler
  namespace: orders-prod
spec:
  scaleTargetRef:
    name: orders-consumer
  pollingInterval: 15
  cooldownPeriod: 300
  minReplicaCount: 0
  maxReplicaCount: 20
  triggers:
    - type: kafka
      metadata:
        bootstrapServers: kafka-bootstrap.kafka.svc:9092
        consumerGroup: orders-fulfillment
        topic: orders.created
        lagThreshold: "50"
      authenticationRef:
        name: kafka-workload-auth
```

*What to Notice:* Always bind broker credentials via KEDA **`TriggerAuthentication` (Workload Identity)**, cap **`maxReplicaCount`** so consumer spikes never overload downstream PostgreSQL/RDS pools, set **`min-scale: "1"` on slow-booting JVM/AI images**, and keep VPA in **`Off` (recommendation) mode** whenever HPA or KEDA owns replicas.

### Event-Driven &amp; Serverless Autoscaling Docs

- **[KEDA Official Documentation](https://keda.sh/docs/latest/)** — Kubernetes Event-driven Autoscaling (`ScaledObject`, `ScaledJob`, and `TriggerAuthentication`).
- **[Knative Serving Documentation](https://knative.dev/docs/)** — Serverless HTTP autoscaling (`KPA`), `Activator`, and revision traffic splitting.
- **[Kubernetes Horizontal Pod Autoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)** — Core HPA v2 algorithm, stabilization windows, and scaling policies.

<center markdown="1">

[![Event-Driven and Scale-to-Zero Autoscaling on Kubernetes: KEDA vs. HPA vs. VPA vs. Knative by Nubenetes](/images/nubenetes_keda_event_driven_autoscaling_vs_hpa_knative.svg){: width="1600" height="1120" }](/images/nubenetes_keda_event_driven_autoscaling_vs_hpa_knative.svg)

</center>

*Cross-Linked Hubs: [Cloud FinOps](finops.md) · [Kubernetes Pod Lifecycle](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [AWS Landing Zones &amp; EKS](aws.md) · [Azure Landing Zones &amp; AKS](azure.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 9k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler" target="_blank" rel="noopener noreferrer">github.com/kubernetes: **Kubernetes Cluster Autoscaler**</a></div>
  <p class="v2-pick-card__desc">The official Kubernetes core component that dynamically alters cloud provider node counts based on scheduling pressures. Despite modern...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale" target="_blank" rel="noopener noreferrer">HPA: Horizontal Pod Autoscaler</a></div>
  <p class="v2-pick-card__desc">Official Kubernetes documentation detailing the Horizontal Pod Autoscaler API. It monitors workloads and dynamically scales replica counts based...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 11k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kedacore/keda/issues/2214" target="_blank" rel="noopener noreferrer">github.com/kedacore/keda/issues/2214</a></div>
  <p class="v2-pick-card__desc">Technical GitHub issue discussion within the KEDA repository, offering granular insight into community-driven debugging, performance tuning, and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2022</span></div>
  <div class="v2-pick-card__title"><a href="https://chrisedwardrego.medium.com/kubernetes-autoscaling-series-cluster-autoscaler-5d60c10c3dc1" target="_blank" rel="noopener noreferrer">chrisedrego.medium.com: Kubernetes AutoScaling Series: Cluster AutoScaler 🌟</a></div>
  <p class="v2-pick-card__desc">This deep-dive covers the Kubernetes Cluster Autoscaler, explaining how it dynamically adjusts node pool sizes based on pending pod resource...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubernetes.io/blog/2026/09/02/kubernetes-v1-37-hpa-scale-to-zero-beta" target="_blank" rel="noopener noreferrer">Kubernetes v1.37: Scale Workloads to Zero with HorizontalPodAutoscaler</a></div>
  <p class="v2-pick-card__desc">Unveils Beta API support for scaling workloads to zero replicas directly using the HorizontalPodAutoscaler in Kubernetes v1.37. This native...</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Kubernetes and Scaling

### Core Concepts

  - **(2026)** [==HPA: Horizontal Pod Autoscaler==](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Official Kubernetes documentation detailing the Horizontal Pod Autoscaler API. It monitors workloads and dynamically scales replica counts based on CPU, memory, or complex customized metric configurations.
  - **(2023)** [clickittech.com: Kubernetes Autoscaling: How to use the Kubernetes Autoscaler](https://www.clickittech.com/devops/kubernetes-autoscaling)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A hands-on implementation handbook describing metrics-server integration and base HPA configurations. Helps operational teams configure early-stage pod autoscaling deployments via standard YAML manifests.
  - **(2022)** [platform9.com: Kubernetes Autoscaling Options: Horizontal Pod Autoscaler, Vertical Pod Autoscaler and Cluster Autoscaler](https://platform9.com/blog/kubernetes-autoscaling-options-horizontal-pod-autoscaler-vertical-pod-autoscaler-and-cluster-autoscaler)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A structural side-by-side comparison of standard Kubernetes autoscaling paradigms. Serves as a great administrative overview for teams structuring unified high-availability and elastic resource profiles.
  - **(2022)** [thinksys.com: Understanding Kubernetes Autoscaling](https://thinksys.com/devops/kubernetes-autoscaling)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A conceptual guide summarizing horizontal, vertical, and cluster autoscaling systems. Explains basic mechanics, helping system administrators structure simple scale profiles without causing resource starvation.
  - **(2020)** [around25.com: Horizontal Pod Autoscaler in Kubernetes 🌟](https://www.around25.com/blog/horizontal-pod-autoscaler-in-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An easy-to-follow conceptual manual explaining the standard mathematical algorithms and feedback loops driving the HPA. Clarifies dynamic cooldown delays and stabilization intervals.
### Infrastructure Scaling

  - **(2026)** [==github.com/kubernetes: **Kubernetes Cluster Autoscaler**==](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler) <span class='md-tag md-tag--info'>⭐ 9k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official Kubernetes core component that dynamically alters cloud provider node counts based on scheduling pressures. Despite modern alternatives like Karpenter, it remains the most stable, widely deployed cluster-scaling standard across global cloud architectures.
### Metrics and Monitoring

  - **(2022)** [blog.px.dev: Horizontal Pod Autoscaling with Custom Metrics in Kubernetes 🌟](https://blog.px.dev/autoscaling-custom-k8s-metric) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — An advanced technical analysis demonstrating how to build an eBPF-driven metric gathering pipeline utilizing Pixie. Illustrates how low-level network signals can serve as precision inputs for the Kubernetes HPA scaling engine.
  - **(2022)** [sysdig.com: Trigger a Kubernetes HPA with Prometheus metrics](https://www.sysdig.com/blog/kubernetes-hpa-prometheus) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive configuration guide on employing the Prometheus Adapter to convert custom PromQL telemetry query metrics into standard Kubernetes Custom Metrics, driving granular cluster scaling behaviors.
  - **(2021)** [sysdig.com: Kubernetes pod autoscaler using custom metrics](https://www.sysdig.com/blog/kubernetes-autoscaler)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A configuration guide describing how to pipe Prometheus metrics into the Kubernetes HPA. Focuses on implementing fine-grained, application-level scaling indicators directly from live business metric telemetry to resolve demand peaks.
### Cost Optimization

  - **(2023)** [cast.ai: Guide to Kubernetes autoscaling for cloud cost optimization 🌟](https://cast.ai/blog/guide-to-kubernetes-autoscaling-for-cloud-cost-optimization) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An investigation of modern AI-driven infrastructure optimization tooling like CAST AI. Explains how automated scaling algorithms run real-time bin-packing configurations and non-disruptively swap out-of-budget spot instances.
  - **(2022)** [thenewstack.io: Reduce Kubernetes Costs Using Autoscaling Mechanisms](https://thenewstack.io/reduce-kubernetes-costs-using-autoscaling-mechanisms)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An analysis of how organizations employ automated scaling algorithms to control cloud spending. Focuses on dynamic pod scheduling, rightsizing CPU constraints, and avoiding expensive compute over-provisioning cycles.
### Advanced Scaling

  - **(2024)** [github.com/jthomperoo: Predictive Horizontal Pod Autoscaler](https://github.com/jthomperoo/predictive-horizontal-pod-autoscaler) <span class='md-tag md-tag--info'>⭐ 384</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-10-11'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An advanced horizontal pod autoscaling extension utilizing forecasting models (such as Holt-Winters and LSTM). Anticipates traffic peaks by analyzing historical system metrics, pre-allocating server compute before traffic reaches the platform.
### Advanced Scheduling

  - **(2024)** [the-gigi.github.io: Advanced Kubernetes Scheduling and Autoscaling](https://the-gigi.github.io/gigi-zone/posts/2024/05/advanced-k8s-scheduling-and-autoscaling) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An advanced technical overview discussing scheduling policies, affinity rules, and taints. Explains how architectural scheduling restraints can block or optimize cluster-scale operations and node scaling dynamics.
### Architecture and Strategy

  - **(2024)** [learnk8s.io: Architecting Kubernetes clusters — choosing the best autoscaling strategy 🌟](https://learnkube.com/kubernetes-autoscaling-strategies) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An elite architectural advisory resource reviewing the design considerations of Karpenter versus standard Cluster Autoscaler. Evaluates how rapid node provisioning impacts cluster topology, pricing optimization, and overall scheduling reliability.
### Deployment Tutorials

  - **(2024)** [cloud.ibm.com: Tutorial - Scalable webapp 🌟](https://cloud.ibm.com/docs/solution-tutorials?topic=solution-tutorials-scalable-webapp-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An IBM enterprise tutorial providing deployment patterns for resilient, horizontally autoscaling web architectures in cloud environments. Focuses on routing pipelines, managed databases, and multi-zone cluster scale configurations.
### Developer Tooling

  - **(2021)** [kubectl-vpa](https://github.com/ninlil/kubectl-vpa) <span class='md-tag md-tag--info'>⭐ 4</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-11-08'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A developer-friendly CLI plugin extension for kubectl that simplifies inspecting, auditing, and troubleshooting Vertical Pod Autoscaler recommendations and status formats directly from terminal environments.
### Microservices

  - **(2021)** [thenewstack.io: Scaling Microservices on Kubernetes 🌟](https://thenewstack.io/scaling-microservices-on-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A systematic review outlining why microservice-based applications on Kubernetes scale more efficiently than monolithic equivalents. Details patterns for isolating performance-critical application layers and scaling them horizontally without bloated infrastructure footprints.
### Production Practices

  - **(2021)** [velotio.com: Autoscaling in Kubernetes using HPA and VPA](https://www.velotio.com/engineering-blog/autoscaling-in-kubernetes-using-hpa-vpa)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A developer-focused engineering comparison analyzing the operational differences and compatibility conflicts of HPA and VPA. Instructs on configuring boundaries to ensure stable application scaling.
### Regional Language Resources

  - **(2020)** [returngis.net: Escalado vertical de tus pods en Kubernetes con VerticalPodAutoscaler](https://www.returngis.net/2020/07/escalado-vertical-de-tus-pods-en-kubernetes) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A Spanish-language guide implementing the Vertical Pod Autoscaler. Clearly describes how VPA monitors real-world resource consumption and mutates deployment manifests to align requests with live execution metrics.
### Resource Management

  - **(2023)** [thenewstack.io: K8s Resource Management: An Autoscaling Cheat Sheet 🌟](https://thenewstack.io/k8s-resource-management-an-autoscaling-cheat-sheet)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A concise, actionable reference sheet summarizing core resources limits, request definitions, and autoscaler configuration arguments. A stellar quick-guide for DevOps engineers designing production-ready workload templates.
## Cloud Native

  - **(2026)** [**Kubernetes v1.37: Scale Workloads to Zero with HorizontalPodAutoscaler**](https://kubernetes.io/blog/2026/09/02/kubernetes-v1-37-hpa-scale-to-zero-beta) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[AUTOSCALING]</span> <span class='md-tag md-tag--primary'>[FINOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[SERVERLESS]</span> — Unveils Beta API support for scaling workloads to zero replicas directly using the HorizontalPodAutoscaler in Kubernetes v1.37. This native serverless capability reduces idle compute costs and simplifies integration with event-driven architectures (like KEDA). It presents a substantial architectural upgrade for FinOps-focused platform teams.
  - **(2026)** [**Kubernetes v1.37: Scheduler Preemption for In-Place Pod Resize (Alpha)**](https://kubernetes.io/blog/2026/09/10/kubernetes-v1-37-scheduler-preemption-for-in-place-pod-resize-alpha) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[AUTOSCALING]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[RESOURCE-MANAGEMENT]</span> <span class='md-tag v2-tag-hidden' hidden>[SCHEDULING]</span> — The Kubernetes v1.37 release introduces an Alpha feature enabling scheduler preemption for in-place Pod resizing, fundamentally altering legacy static resource allocation paradigms. By allowing kube-scheduler to preempt lower-priority workloads, the control plane can now satisfy increased CPU or memory requests for critical pods without triggering disruptive container restarts.
* **Curator Insight**: This capability is particularly transformative for stateful operators and 2026-era AI/ML inference workloads, where pod termination incurs severe latency penalties due to prolonged model-weight loading into GPU memory.
* **Architectural Trade-offs**: While providing seamless vertical autoscaling integration, cluster administrators must rigorously define `PriorityClass` hierarchies and resource quotas to prevent cascading eviction storms when system-wide node utilization peaks.
## Infrastructure and Platform

### Autoscaling (1)

#### Event-driven Scaling

  - **(2024)** [==github.com/kedacore/keda/issues/2214==](https://github.com/kedacore/keda/issues/2214) <span class='md-tag md-tag--info'>⭐ 11k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Technical GitHub issue discussion within the KEDA repository, offering granular insight into community-driven debugging, performance tuning, and architectural refinement. Reflects the active, battle-tested maintenance of this vital cloud-native project.
  - **(2024)** [keda.sh: Kubernetes Event-driven Autoscaling. Application autoscaling made simple.](https://keda.sh) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — KEDA (Kubernetes Event-driven Autoscaling) is a CNCF Graduate project that brings event-driven autoscaling to Kubernetes workloads. Acting as a custom metrics adapter, it integrates seamlessly with external event sources (e.g., Kafka, RabbitMQ, Prometheus) to drive Horizontal Pod Autoscaler behaviors, including scaling down to zero.
  - **(2023)** [kedify.io: Prometheus and Kubernetes Horizontal Pod Autoscaler don’t talk, KEDA does](https://www.kedify.io/resources/blog/prometheus-and-kubernetes-horizontal-pod-autoscaler-dont-talk-keda-does)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the telemetry gap between Prometheus metrics and the Kubernetes HPA. Evaluates how Kedify and KEDA act as the unifying abstraction layers, avoiding complex native Prometheus Adapter setups and streamlining scale-to-zero configurations.
  - **(2022)** [dev.to/vinod827: Scale your apps using KEDA in Kubernetes](https://dev.to/vinod827/scale-your-apps-using-keda-in-kubernetes-4i3h)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Step-by-step tutorial on scaling microservices in a Kubernetes cluster using KEDA. Includes manifests and structural explanations for deploying ScaledObjects with popular triggers like RabbitMQ and Azure Service Bus.
  - **(2022)** [opcito.com: A guide to mastering autoscaling in Kubernetes with KEDA](https://www.opcito.com/blogs/a-guide-to-mastering-autoscaling-in-kubernetes-with-keda)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comprehensive guide on mastering KEDA autoscaling. Details architectural components like Scalers, Metrics Adapter, and Controller. Explains how KEDA intercepts traffic and translates complex telemetry into HPA scaling decisions.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2021)** [tomd.xyz: Event-driven integration on Kubernetes with Camel & KEDA 🌟](https://tomd.xyz/kubernetes-event-driven-keda) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Demonstrates how to run Apache Camel integration microservices on Kubernetes, leveraging KEDA to dynamically scale Camel routes based on incoming message rates. Synthesizes enterprise integration patterns (EIP) with modern cloud-native autoscaling.
    - **(2020)** [partlycloudy.blog: Horizontal Autoscaling in Kubernetes #3 – KEDA](https://partlycloudy.blog/2020/05/29/horizontal-autoscaling-in-kubernetes-3-keda)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed technical exploration of implementing KEDA in Kubernetes to resolve the limitations of traditional HPA metrics. Walks through real-world deployment patterns and explains the configuration of ScaledObjects. Highly useful for engineers transitioning from CPU/Memory-based scaling to queue-length metrics.
    - **(2020)** [thenewstack.io: CNCF KEDA 2.0 Scales up Event-Driven Programming on Kubernetes](https://thenewstack.io/microsoft-keda-2-0-scales-up-event-driven-programming-on-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores the architectural evolution of KEDA 2.0, emphasizing its improved integration with Kubernetes HPA, support for custom scalers, and upgraded security controls. The release solidified KEDA's status as an enterprise-grade component for event-driven serverless topologies on Kubernetes.

#### Cluster Autoscaling

  - **(2024)** [Amazon Web Services: EKS Cluster Autoscaler](https://docs.aws.amazon.com/eks/latest/userguide/autoscaling.html) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official AWS documentation for implementing Cluster Autoscaler on Amazon Elastic Kubernetes Service (EKS). Integrates with AWS Auto Scaling Groups (ASGs) to scale compute instances dynamically, providing optimal resource scheduling and EC2 cost management.
  - **(2024)** [Azure: AKS Cluster Autoscaler](https://learn.microsoft.com/en-us/azure/aks/cluster-autoscaler) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Reference guide for deploying and configuring the managed Cluster Autoscaler within Azure Kubernetes Service (AKS). Leverages Azure Virtual Machine Scale Sets (VMSS) to automatically provision or deprovision node capacity in response to application pod requirements.
  - **(2024)** [Google Cloud Platform: GKE Cluster Autoscaler](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/cluster-autoscaler) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — In-depth technical guide to Google Kubernetes Engine's (GKE) built-in Cluster Autoscaler and Node Auto-provisioning capabilities. Optimizes infrastructure spend by dynamically scaling node pools based on CPU, memory, and custom GPU/TPU resource demands.
  - **(2023)** [bitnami/cluster-autoscaler](https://hub.docker.com/r/bitnami/cluster-autoscaler)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A highly secure, enterprise-hardened container image for Kubernetes Cluster Autoscaler maintained by Bitnami. Ideal for teams requiring pre-packaged, scanned, and continuously updated container builds for their self-managed cluster deployments.
  - **(2023)** [DigitalOcean Kubernetes: DOKS Cluster Autoscaler](https://docs.digitalocean.com/products/kubernetes/how-to/autoscale) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Implementation guide for configuring the managed Cluster Autoscaler on DigitalOcean Kubernetes (DOKS). Simplifies cluster expansion and reduction, automating droplet lifecycle management based on pending workloads.
  - **(2022)** [hub.helm.sh: cluster-autoscaler](https://artifacthub.io/packages/helm/stable/cluster-autoscaler)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official Helm chart for deploying Kubernetes Cluster Autoscaler. Dynamically adjusts the size of the Kubernetes cluster by provisioning or terminating nodes based on pending pod requirements and node utilization. Serves as a fundamental operations standard across cloud provider runtimes.
  - **(2021)** [dev.to/danielepolencic: Request-based autoscaling in Kubernetes: scaling to zero](https://dev.to/danielepolencic/request-based-autoscaling-in-kubernetes-scaling-to-zero-2i73) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the mechanics of scale-to-zero capabilities in Kubernetes, focusing on HTTP request buffering and activator-driven routing. Contrasts traditional resource-metrics Horizontal Pod Autoscaler (HPA) with Knative-style Pod autoscaling. Essential reading for architects designing resource-optimized serverless architectures on Kubernetes.
  - **(2021)** [dev.to/danielepolencic: Scaling Kubernetes to multiple clusters and regions 🌟](https://dev.to/danielepolencic/scaling-kubernetes-to-multiple-clusters-and-regionss-294b) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Investigates multi-region and multi-cluster scaling architectures in Kubernetes. Details routing traffic globally, handling disaster recovery scenarios, and utilizing tools like Karpenter, Cluster API, and global DNS load balancing to manage regional failovers.
### Performance Engineering

  - **(2021)** [engineering.zalando.com: Building an End to End load test automation system on top of Kubernetes](https://engineering.zalando.com/posts/2021/03/building-an-end-to-end-load-test-automation-system-on-top-of-kubernetes.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details Zalando's architectural implementation of an end-to-end load test automation pipeline hosted natively on Kubernetes. Explains how they orchestrate distributed locust/JMeter agents to continuously validate systemic performance thresholds during deployment cycles.
## Kubernetes

  - **(2022)** [==chrisedrego.medium.com: Kubernetes AutoScaling Series: Cluster AutoScaler 🌟==](https://chrisedwardrego.medium.com/kubernetes-autoscaling-series-cluster-autoscaler-5d60c10c3dc1) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This deep-dive covers the Kubernetes Cluster Autoscaler, explaining how it dynamically adjusts node pool sizes based on pending pod resource requests and node utilization thresholds. It details integration mechanics with cloud provider auto-scaling groups and un-schedulable pod triggers. The architectural trade-off involves tuning scaling cooldown periods to prevent cluster thrashing. It is a fundamental component for cost-efficient cloud-native resource management.
## HPA And VPA

  - **(2026)** [alexandre-vazquez.com: Kubernetes HPA Best Practices: Metrics, CPU & Memory Examples](https://alexandre-vazquez.com/kubernetes-hpa-best-practices) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — How the HPA scaling algorithm works and the five metric types (Resource, ContainerResource, Pods, Object, External) with YAML examples. Explains why memory-based HPA rarely tracks load (JVM and Go runtime behaviour, request misconfiguration), when CPU-based scaling works, and better signals such as RPS, queue depth and latency. Covers stabilization windows, PodDisruptionBudgets, HPA/VPA conflicts and a decision framework for choosing between HPA, VPA and KEDA.
  - **(2026)** [cloudnatively.com: Understanding Horizontal Pod Autoscaling](https://www.cncf.io/blog/2019/10/29/kubernetes-autoscaling-101-cluster-autoscaler-horizontal-autoscaler-and-vertical-pod-autoscaler) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — cloudnatively.com: Understanding Horizontal Pod Autoscaling: Curated technical resource in Kubernetes Autoscaling.
  - [awstip.com: Kubernetes HPA](https://awstip.com/kubernetes-hpa-8b7cf54f115) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for awstip.com: Kubernetes HPA covering HPA and VPA in Kubernetes Autoscaling (awstip.com).
  - [code.egym.de: Horizontal Pod Autoscaler in Kubernetes (Part 1) — Simple Autoscaling using Metrics Server](https://code.egym.com/horizontal-pod-autoscaler-in-kubernetes-part-1-simple-autoscaling-using-metrics-server-929e96cc2ab2) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for code.egym.de: Horizontal Pod Autoscaler in Kubernetes (Part 1) — Simple Autoscaling using Metrics Server covering HPA and VPA in Kubernetes Autoscaling (code.egym.com).
  - [code.egym.de: Vertical Pod Autoscaler in Kubernetes](https://code.egym.com/vertical-pod-autoscaler-in-kubernetes-b12a5c61393f) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for code.egym.de: Vertical Pod Autoscaler in Kubernetes covering HPA and VPA in Kubernetes Autoscaling (code.egym.com).
  - [czakozoltan08.medium.com: Stupid Simple Scalability](https://itnext.io/stupid-simple-scalability-dc4a7fbe67d6) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for czakozoltan08.medium.com: Stupid Simple Scalability covering HPA and VPA in Kubernetes Autoscaling (itnext.io).
  - [faun.pub: Intelligently estimating your Kubernetes resource needs!](https://faun.pub/intelligently-estimating-your-kubernetes-resource-needs-c12a75ea3138) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Intelligently estimating your Kubernetes resource needs! covering HPA and VPA in Kubernetes Autoscaling (faun.pub).
  - [faun.pub: Scaling Your Application Using Kubernetes - Harness | Pavan Belagatti](https://faun.pub/scaling-your-application-using-kubernetes-9ad0d6bcf0d6) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Scaling Your Application Using Kubernetes - Harness | Pavan Belagatti covering HPA and VPA in Kubernetes Autoscaling (faun.pub).
  - [itnext.io: Horizontal Pod Autoscaling with Custom Metric from Different Namespace](https://itnext.io/horizontal-pod-autoscaling-with-custom-metric-from-different-namespace-f19f8446143b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Horizontal Pod Autoscaling with Custom Metric from Different Namespace covering HPA and VPA in Kubernetes Autoscaling (itnext.io).
  - [itnext.io: K8s Vertical Pod Autoscaling 🌟](https://itnext.io/k8s-vertical-pod-autoscaling-fd9e602cbf81) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: K8s Vertical Pod Autoscaling 🌟 covering HPA and VPA in Kubernetes Autoscaling (itnext.io).
  - [itnext.io: Kubernetes: vertical Pods scaling with Vertical Pod Autoscaler](https://itnext.io/kubernetes-vertical-pods-scaling-with-vertical-pod-autoscaler-e2e5a3b8e1a9) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes: vertical Pods scaling with Vertical Pod Autoscaler covering HPA and VPA in Kubernetes Autoscaling (itnext.io).
## Introduction

  - **(2026)** [openai.com: Scaling Kubernetes to 7,500 Nodes](https://openai.com/index/scaling-kubernetes-to-7500-nodes) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — openai.com: Scaling Kubernetes to 7,500 Nodes: Curated technical resource in Kubernetes Autoscaling.
  - [levelup.gitconnected.com: Effects of Docker Image Size on AutoScaling w.r.t Single and Multi-Node Kube Cluster](https://levelup.gitconnected.com/effects-of-docker-image-size-on-autoscaling-w-r-t-single-and-multi-node-kube-cluster-29c4f689cd99) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Effects of Docker Image Size on AutoScaling w.r.t Single and Multi-Node Kube Cluster covering Introduction in Kubernetes Autoscaling (levelup.gitconnected.com).
## KEDA Kubernetes Event Driven Autoscaling

  - [blog.cloudacode.com: How to Autoscale Kubernetes pods based on ingress request — Prometheus, KEDA, and K6](https://blog.cloudacode.com/how-to-autoscale-kubernetes-pods-based-on-ingress-request-prometheus-keda-and-k6-84ae4250a9f3) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.cloudacode.com: How to Autoscale Kubernetes pods based on ingress request — Prometheus, KEDA, and K6 covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (blog.cloudacode.com).
  - [blog.devops.dev: KEDA: Autoscaling Kubernetes apps using Prometheus](https://blog.devops.dev/keda-autoscaling-kubernetes-apps-using-prometheus-da037fe572cf) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.devops.dev: KEDA: Autoscaling Kubernetes apps using Prometheus covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (blog.devops.dev).
  - [faun.pub: Scaling an app in Kubernetes with KEDA (no Prometheus is needed)](https://faun.pub/keda-ec9fc7c8dd81) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Scaling an app in Kubernetes with KEDA (no Prometheus is needed) covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (faun.pub).
  - [itnext.io: Event Driven Autoscaling](https://itnext.io/event-driven-autoscaling-503b5cefaa49) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Event Driven Autoscaling covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (itnext.io).
  - [levelup.gitconnected.com: Scale your Apps using KEDA in Kubernetes](https://levelup.gitconnected.com/scale-your-apps-using-keda-in-kubernetes-a1f2142ecc20) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Scale your Apps using KEDA in Kubernetes covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (levelup.gitconnected.com).
  - [Dzone: Autoscaling Your Kubernetes Microservice with KEDA](https://dzone.com/articles/autoscaling-your-kubernetes-microservice-with-keda)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Dzone: Autoscaling Your Kubernetes Microservice with KEDA covering KEDA Kubernetes Event Driven Autoscaling in Kubernetes Autoscaling (dzone.com).
## Apache Flink Autoscaling

  - **(2026)** [A Tale of Two Flink Autoscalers](https://netflixtechblog.com/a-tale-of-two-flink-autoscalers-e9f6a1b1492b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for A Tale of Two Flink Autoscalers covering Apache Flink Autoscaling in Kubernetes Autoscaling (netflixtechblog.com).
## Cluster Autoscaler In GKE EKS AKS And DOKS

  - **(2026)** [Fast, self-service GKE scaling to 5,000 nodes](https://cloud.google.com/blog/products/containers-kubernetes/fast-self-service-gke-scaling-to-5000-nodes) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — GKE control-plane and Cluster Autoscaler engineering enhancements enabling self-service burst scaling to 5,000 nodes in under five minutes without support tickets.
## Karpenter

  - **(2026)** [Karpenter v1.15.2 Release](https://github.com/kubernetes-sigs/karpenter/releases/tag/v1.15.2) <span class='md-tag md-tag--info'>⭐ 2.3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Stability and security patch release for Kubernetes SIGs Karpenter fixing NodeClaim state healing and Go runtime CVEs.
## Cluster Autoscaler Kubernetes Tool

  - [gitconnected.com: Kubernetes Autoscaling 101: Cluster Autoscaler, Horizontal Pod Autoscaler, and Vertical Pod Autoscaler](https://levelup.gitconnected.com/kubernetes-autoscaling-101-cluster-autoscaler-horizontal-pod-autoscaler-and-vertical-pod-2a441d9ad231) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for gitconnected.com: Kubernetes Autoscaling 101: Cluster Autoscaler, Horizontal Pod Autoscaler, and Vertical Pod Autoscaler covering Cluster Autoscaler Kubernetes Tool in Kubernetes Autoscaling (levelup.gitconnected.com).
  - [itnext.io: Kubernetes Cluster Autoscaler: More than scaling out](https://itnext.io/kubernetes-cluster-autoscaler-more-than-scaling-out-7b2d97f10b27) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes Cluster Autoscaler: More than scaling out covering Cluster Autoscaler Kubernetes Tool in Kubernetes Autoscaling (itnext.io).
  - [itnext.io: Kubernetes Resources and Autoscaling — From Basics to Greatness 🌟](https://itnext.io/kubernetes-resources-and-autoscaling-from-basics-to-greatness-7cae17fbf27b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes Resources and Autoscaling — From Basics to Greatness 🌟 covering Cluster Autoscaler Kubernetes Tool in Kubernetes Autoscaling (itnext.io).
## Architecture

  - **(2023)** [thenewstack.io: Sidecars are Changing the Kubernetes Load-Testing Landscape](https://thenewstack.io/sidecars-are-changing-the-kubernetes-load-testing-landscape) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores how native sidecar containers (introduced in K8s 1.28) redefine load-testing execution. By decoupling helper utilities from core application workloads, sidecars simplify performance benchmarking and operational telemetry.
## Kubernetes Load Testing And High Load Tuning

  - [itnext.io: Kubernetes: load-testing and high-load tuning — problems and solutions](https://itnext.io/kubernetes-load-testing-and-high-load-tuning-problems-and-solutions-244d869a9791) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes: load-testing and high-load tuning — problems and solutions covering Kubernetes Load Testing and High Load Tuning in Kubernetes Autoscaling (itnext.io).
## Kubernetes Scale To Zero

  - [dzone: Scale to Zero With Kubernetes with KEDA and/or Knative](https://dzone.com/articles/scale-to-zero-with-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for dzone: Scale to Zero With Kubernetes with KEDA and/or Knative covering Kubernetes Scale to Zero in Kubernetes Autoscaling (dzone.com).

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md)

