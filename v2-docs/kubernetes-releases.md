---
type: curation-hub
okf_version: "0.3"
name: "Kubernetes Releases"
dimension: "The Container Stack"
resource_count: 70
fresh_2025_2026_count: 14
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-releases.md"
description: "Top Kubernetes Releases resources for 2027, AI-ranked: Announcing etcd v3.7.0, Kubernetes v1.37: Garhwal and more — curated Cloud Native tools, guides and."
search:
  boost: 2
---
# Kubernetes Releases

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>70</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>14</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#kubernetes-138-kep-4960-container-stop-signals">📐 4 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 70 Links ↓</a><a class="v2-intel-v1" href="/v1/kubernetes-releases/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Kubernetes 1.38 (KEP-4960): Container Stop Signals

!!! info "Manifest-Level Graceful Shutdown Without Rebuilding Container Images"
    Many workloads such as NGINX treat `SIGTERM` as a fast shutdown and expect `SIGQUIT` to drain in-flight requests cleanly. **KEP-4960 (Container Stop Signals)**—alpha in Kubernetes `1.33` and graduating to beta in **`1.38`**—lets you set `lifecycle.stopSignal` directly in Pod and Deployment manifests instead of rebuilding container images.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-visual" markdown="1">

[![Kubernetes 1.38 (KEP-4960): Container Stop Signals — Manifest-Level Graceful Shutdown](images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-image .devops-stack-image--k8s-stop-signals width="1320" height="960" }](images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }

</div>
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Kubernetes 1.38 · KEP-4960 Beta · lifecycle.stopSignal · Zero-Downtime Shutdown</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_stop_signals_kep4960.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-guide" markdown="1">

### Why SIGTERM Breaks Zero-Downtime Rollouts

- **Abrupt termination during routine cluster events**: Rolling deployments, node drains, autoscaling scale-downs, and spot instance reclamations all send a shutdown signal to containers—historically defaulting to `SIGTERM`.
- **Workload mismatch (NGINX classic case)**: NGINX treats `SIGTERM` as a fast shutdown trigger instead of a graceful drain, requiring `SIGQUIT` to finish active in-flight requests cleanly; sending `SIGTERM` drops live requests and produces intermittent release errors.
- **Dockerfile `STOPSIGNAL` limits**: Baking `STOPSIGNAL` into an image fails when consuming vendor images, unmodified public base images, or sharing one image across environments that need different shutdown behavior.

### How KEP-4960 Works in Kubernetes 1.38

- **Beta graduation (`sig-node`)**: Introduced as alpha in Kubernetes `1.33` and graduating to beta in **`1.38`**, KEP-4960 adds `containers[].lifecycle.stopSignal` to the Pod specification so platform teams control shutdown behavior declaratively in YAML.
- **Signal precedence order**: **`1.` Pod manifest `lifecycle.stopSignal`** overrides **`2.` container image `STOPSIGNAL`**, which overrides **`3.` runtime default `SIGTERM`**.
- **CRI propagation and observability**: The `kubelet` passes the resolved signal over the Container Runtime Interface (CRI) to `containerd` or `CRI-O` ([Container Managers](container-managers.md)), and the active signal in use is reported back in `status.containerStatuses[].stopSignal` ([Kubernetes Troubleshooting](kubernetes-troubleshooting.md)).

### Prerequisites Before Enabling in Production

- **Set `spec.os.name` explicitly**: Required because the Kubernetes API server validates `stopSignal` against the target OS—`linux` supports standard POSIX signals (`SIGTERM`, `SIGINT`, `SIGQUIT`, etc.), whereas `windows` accepts only `SIGTERM` and `SIGKILL`.
- **Verify container runtime CRI support**: Check your `containerd` or `CRI-O` version before rollout; older runtimes ignore the new CRI field and fall back to image/default behavior.
- **Align grace periods ([Kubernetes](kubernetes.md) · [DevOps](devops.md))**: Pair `stopSignal` with an adequate `terminationGracePeriodSeconds` so in-flight connections drain cleanly before `SIGKILL` is sent.

  </div>
</div>

## Architectural Blueprint: Kubernetes 1.38 (KEP-3541) — StatefulSet Recreate Update Strategy

!!! info "KEP-3541 Graduates to Beta in Kubernetes 1.38 (`StatefulSetRecreateStrategy` Enabled by Default)"
    **[Kubernetes 1.38](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek)** promotes **[KEP-3541 (`StatefulSet` Recreate Update Strategy)](https://github.com/kubernetes/enhancements/issues/3541)** from Alpha to **Beta**, enabling the [`StatefulSetRecreateStrategy`](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/) feature gate by default. Just like `Deployment` `Recreate` rollouts, setting `spec.updateStrategy.type: Recreate` on a **[`StatefulSet`](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)** forces the controller to delete **every pod** from the old revision, wait until all old pods have fully terminated, and only then launch the new revision—eliminating mixed-version overlap and unblocking pods stuck in `ImagePullBackOff` or `Pending` while leaving every **`PersistentVolumeClaim` (`PVC`)** untouched.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Kubernetes 1.38 Beta · KEP-3541 · StatefulSet Recreate · Zero Version Overlap · PVCs Preserved · LeaderWorkerSet</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![Kubernetes 1.38 KEP-3541 StatefulSet Recreate Update Strategy Architecture by Nubenetes](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-image width="1600" height="1160" }](images/nubenetes_k8s_statefulset_recreate_kep3541.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: Kubernetes 1.38 KEP-3541 StatefulSet Recreate Update Strategy" }

  </div>
</div>

### StatefulSet Update Strategies Compared

| Strategy (`spec.updateStrategy.type`) | Rollout Execution Flow | Mixed-Version Overlap | Stuck Pod Recovery (`ImagePullBackOff` / `Pending`) | Supported Fine-Tuning Knobs | Availability Trade-Off |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`RollingUpdate`** *(Default)* | Replaces pods one ordinal at a time (reverse ordinal order) or batched via `maxUnavailable`. | **Yes** — old and new pod revisions run side by side briefly during transition. | **Stalls rollout** — a broken/unready pod can block remaining ordinals until manually deleted. | `partition`, `maxUnavailable` | Continuous partial availability (no full cluster stop). |
| **`OnDelete`** *(Manual)* | Controller creates new revision pods only after an operator or script manually deletes old pods. | Avoidable **only via custom scripts** orchestrating full manual teardown first. | Requires manual `kubectl delete pod` intervention. | Manual operator/script control | Depends on operator runbook. |
| **`Recreate`** *(Beta in K8s 1.38, KEP-3541)* | Deletes **all** old pods, waits for complete termination, then creates new pods cleanly. | **Zero (`0%`)** — controller guarantees old and new revisions never overlap. | **Automatic** — controller deletes pods regardless of state; push a fixed template to recover. | **None** (`partition` and `maxUnavailable` do not apply) | **Intentional downtime** between deletion and recreation phases. |

### How StatefulSet Recreate Executes and Key Operational Rules

1. **Full Termination Barrier Before New Pods Start**: Once triggered, the `StatefulSet` controller deletes every pod belonging to the old revision and waits until all of them have exited completely (respecting `terminationGracePeriodSeconds`) before creating a single new pod.
2. **Fixes the `RollingUpdate` Stuck-Pod Deadlock**: Under `RollingUpdate`, a pod stuck in `ImagePullBackOff` or `Pending` can halt a `StatefulSet` rollout indefinitely until someone deletes it manually. Under `Recreate`, the controller deletes old pods regardless of their current phase, so teams recover cleanly simply by pushing a corrected Pod template.
3. **`podManagementPolicy` Governs Creation Order**: Once every old pod is gone, new pods are created according to `spec.podManagementPolicy`: sequentially in ordinal order (`OrderedReady`, `0 -> 1 -> 2`) or simultaneously (`Parallel`).
4. **`PersistentVolumeClaims` (`PVCs`) Remain Untouched**: Volume claims created via `volumeClaimTemplates` are **never deleted** during a `Recreate` rollout; each newly created ordinal pod reattaches automatically to its existing persistent disk.
5. **Explicit Trigger Semantics**: Updating `spec.updateStrategy.type` from `RollingUpdate` to `Recreate` by itself is a **no-op**. A `Recreate` rollout runs only when `spec.template` changes or when you explicitly execute `kubectl rollout restart statefulset/<name>`.

### Production Manifest Example (`apps/v1` StatefulSet)

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: web
spec:
  serviceName: web
  replicas: 3
  podManagementPolicy: Parallel
  updateStrategy:
    type: Recreate # Graduating to Beta in KEP-3541 (Kubernetes 1.38)
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: nginx
          image: nginx:1.27
          ports:
            - name: http
              containerPort: 80
          volumeMounts:
            - name: data
              mountPath: /usr/share/nginx/html
  volumeClaimTemplates:
    - metadata:
        name: data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 1Gi
```

### Target Workloads and Availability Trade-Off

- **Databases With Incompatible On-Disk Format Changes**: Storage engines or clustered data stores where upgrading across releases modifies on-disk layouts and mixed revisions cannot safely share replication or WAL formats.
- **Protocol-Uniform Distributed Systems**: Stateful consensus or coordination clusters whose members must agree on one strict wire or protocol version across every replica at startup.
- **Coupled Pod Groups ([LeaderWorkerSet / LWS](https://lws.sigs.k8s.io/docs/overview/))**: Distributed AI inference serving and gang-scheduled worker groups that must terminate and come up together as a single synchronized unit without ad-hoc `OnDelete` wrapper scripts.

!!! warning "Clean Cutover vs. Continuous Availability Trade-Off"
    **`Recreate` guarantees zero mixed-version overlap at the cost of a full downtime window** between deleting all old pods and bringing new pods to `Ready`. Choose `Recreate` only when a clean cutover matters more than zero-downtime rolling availability; keep `RollingUpdate` for stateless-compatible upgrades that tolerate brief mixed versions.

### Official Documentation and References

- **[KEP-3541 Tracking Issue (`kubernetes/enhancements#3541`)](https://github.com/kubernetes/enhancements/issues/3541)** &amp; **[KEP-3541 SIG-Apps Design Specification](https://github.com/kubernetes/enhancements/tree/master/keps/sig-apps/3541-add-recreate-strategy-to-statefulset)** — Enhancement proposal, graduation criteria, and controller semantics.
- **[Kubernetes StatefulSets Concepts](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)** &amp; **[StatefulSet Basics Tutorial](https://kubernetes.io/docs/tutorials/stateful-application/basic-stateful-set/)** — Official documentation for `updateStrategy`, `podManagementPolicy`, and `volumeClaimTemplates`.
- **[Kubernetes Feature Gates Reference](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/)** — Reference for the `StatefulSetRecreateStrategy` feature gate (enabled by default in Beta in Kubernetes 1.38).
- **[Kubernetes v1.38 Sneak Peek](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek)** — Official Kubernetes 1.38 release overview.
- **[LeaderWorkerSet (LWS) Documentation](https://lws.sigs.k8s.io/docs/overview/)** &amp; **[`kubernetes-sigs/lws` Repository](https://github.com/kubernetes-sigs/lws)** — Coupled multi-pod AI inference group orchestration that benefits from atomic `Recreate` cutovers.

*Cross-Linked Hubs: [KEP-4960 Container Stop Signals (`kubernetes-releases.md`)](kubernetes-releases.md#kubernetes-138-kep-4960-container-stop-signals) · [Kubernetes Pod Lifecycle](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [Kubernetes Troubleshooting](kubernetes-troubleshooting.md#architectural-blueprint-mapping-pod-failures-across-the-kubernetes-pod-lifecycle).*

## Architectural Blueprint: Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs — DRA, Gang-Scheduled Deployments, In-Place Resize and Dynamic Pods

!!! info "Your Agent Doesn't Need a New Pod per Task — and Your Model Doesn't Need a Full GPU"
    **[Kubernetes v1.38 (“The Lotus of the Heart”)](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/)**, released **December 16, 2026**, ships **69 enhancements** (`12` **Stable**, `28` **Beta**, `29` **Alpha**) — and for the first time, the official release notes explicitly name **AI agents** as the motivation for a core Pod API feature (**Dynamic Pods**, `Alpha`). For years, teams adapted AI agents to Kubernetes; now Kubernetes is beginning to adapt its hardware, scheduling, and Pod primitives to AI agents and shared accelerators.

### 1. Core Terminology Explained

- **[DRA (Dynamic Resource Allocation)](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/)**: The modern Kubernetes API (`resource.k8s.io`) for requesting GPUs, TPUs, FPGAs, and specialized NICs flexibly, replacing rigid integer device-plugin counts.
- **[NVIDIA MIG (Multi-Instance GPU)](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/index.html)**: Hardware partitioning that divides one physical GPU into multiple isolated instances with dedicated compute slices and HBM memory.
- **Gang Scheduling**: All-or-nothing scheduling that places a coupled group of Pods together — or none at all — so partially placed multi-GPU jobs never waste accelerator capacity.
- **[Feature Gate](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/)**: A control-plane / kubelet switch toggling `Alpha` (disabled by default, API may break) or `Beta` (enabled by default in recent releases) capabilities.

### 2. What Is New in v1.38 for Platform Engineering and AI Workloads (8 Core Capabilities)

| # | Capability | Maturity | KEP(s) and Feature Gate(s) | What It Solves | Where to Use It |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | **Partitioned GPUs** (`DRA Partitionable Devices`) | **Stable (GA)** | **`KEP-4815`** · `DRAPartitionableDevices` (locked ON) | A DRA driver advertises overlapping physical slices (on-demand **NVIDIA MIG** instances, multi-host **TPUs**); `kube-scheduler` guarantees no conflicting partitions are allocated simultaneously. | **Plan for staging/prod** |
| **2** | **Shared Capacity** (`DRA Consumable Capacity`) | **Stable (GA)** | **`KEP-5075`** | Multiple independent `ResourceClaims` (even across unrelated Pods or Namespaces) share one physical device's capacity under driver `requestPolicy` limits and distinct-attribute constraints. | **Plan for staging/prod** |
| **3** | **Wait for Hardware** (`DRA Device Binding Conditions`) | **Stable (GA)** | **`KEP-5007`** | `kube-scheduler` holds Pod binding in `PreBind` until fabric-attached GPUs or reprogrammed FPGAs report `BindingConditions` ready (clearing and rescheduling if `BindingFailureConditions` triggers). | **Plan for staging/prod** |
| **4** | **Pod-Level Resources and In-Place Resize** | **Stable (GA)** | **`KEP-2837`** and **`KEP-5419`** | Shared CPU/memory/hugepages budget via `spec.resources` across sidecars (`model-server` + `tokenizer` + `otel-collector`), plus live `--subresource=resize` without recreating warm GPU Pods (`containerd` / `CRI-O`). | **Evaluate in staging** |
| **5** | **Streaming Lists for Informers** (`WatchList`) | **Stable (GA)** | **[`KEP-3157`](https://github.com/kubernetes/enhancements/issues/3157)** · `WatchList`, `WatchListClient` (locked ON) | Replaces paginated `etcd` lists with API watch-cache streams ending in a `bookmark` event — cuts `kube-apiserver` memory spikes when GitOps, training, and worker-pool controllers restart together (`5,000-node` P99 Pod list `60 s → ~30 s`). | **Evaluate in staging** |
| **6** | **WebSocket Streaming in `kubectl`** | **Stable (GA)** | **[`KEP-4006`](https://github.com/kubernetes/enhancements/issues/4006)** · `v5.channel.k8s.io`, `v2.portforward.k8s.io` (locked ON) | Moves `kubectl exec`, `attach`, `cp`, and `port-forward` off deprecated `SPDY/3.1` onto WebSockets for reliable traversal through modern corporate proxies, L7 load balancers, and gateways. | **Evaluate in staging** |
| **7** | **All-or-Nothing Replica Groups** (`Workload-Aware Deployments`) | **Alpha** | **`KEP-6276`** · `WorkloadWithDeployment` + `GenericWorkload` | Native `spec.scheduling` gang scheduling for `Deployments` targeting multi-GPU model servers and disaggregated **prefill/decode** pipelines. **In Alpha, requires `Recreate` strategy** (`RollingUpdate` rejected). | **Isolated lab only** |
| **8** | **Dynamic Containers and Dynamic Ephemeral Volumes** | **Alpha** | **[`KEP-5972`](https://github.com/kubernetes/enhancements/issues/5972)** (`DynamicContainers`) and **[`KEP-6395`](https://github.com/kubernetes/enhancements/issues/6395)** (`DynamicNodeLocalEphemeralVolumes`) | New `pods/dynamic` subresource adds/removes short-lived tool containers inside a running Linux Pod (**Dynamic Containers**) and creates on-demand temporary workspaces (`emptyDir`, `configMap`, `secret`) (**Dynamic Ephemeral Volumes**) — explicitly motivated by **AI agents**. | **Isolated lab only** |

### 3. Platform Engineering Field Playbook (Staging vs. Isolated Lab Verification)

- **Warm Inference Pod Sizing (`KEP-2837` + `KEP-5419` — Staging)**:
    - Cap small helper sidecars (such as an **OpenTelemetry Collector**) individually while letting the **tokenizer** and **model-server** share the aggregate `spec.resources` CPU/memory pool so bursty prompt preprocessing stops hitting isolated container throttling.
    - Patch a single warm replica live without unloading GPU weights, then verify both `spec.resources` (requested) and `status.resources` / `status.allocatedResources` (applied), checking `PodResizePending` for `Deferred` or `Infeasible`:

```bash
kubectl -n ai-staging patch pod inference-0 --subresource=resize   --type=merge -p '{"spec":{"resources":{"requests":{"cpu":"3"},"limits":{"cpu":"6"}}}}'
kubectl -n ai-staging get pod inference-0 -o yaml
```

    - **4 Operational Nuances to Check Before Rolling Out**:
        - **Deferred-Resize Preemption (Beta, ON by default in v1.38)**: Resizing a high-`PriorityClass` inference Pod on a full node can evict lower-priority Pods to make room.
        - **`resizePolicy` and Runtime Thread Pools**: Confirm `resizePolicy` is `NotRequired` so CPU patches do not restart the model server, and verify whether user-space libraries (such as tokenizers that size thread pools once at startup) actually utilize newly added cores.
        - **Persistence and HPA Denominator**: A live `--subresource=resize` patch mutates only one Pod (persist winning sizes back into the `Deployment` template), and changes the `spec.resources.requests.cpu` denominator used by Pod CPU `HPA` targets.
        - **NUMA Alignment**: `CPU`, `Memory`, and `Topology Managers` read Pod-level resources only when `PodLevelResourceManagers` is enabled (Beta, OFF by default).
- **Control-Plane and Proxy Resilience (`KEP-3157` + `KEP-4006` — Staging)**:
    - Test simultaneous restarts of GitOps, training, and worker-pool controllers on clusters hosting thousands of short-lived evaluation `Jobs` to verify reduced `kube-apiserver` memory spikes under `WatchList`.
    - Validate `kubectl exec`, `attach`, `cp`, and `port-forward` WebSocket traffic through corporate L7 proxies and gateways.
- **Strict Lab Governance for `pods/dynamic` (`KEP-5972` + `KEP-6395` — Isolated Lab)**:
    - Run `DynamicContainers` and `DynamicNodeLocalEphemeralVolumes` strictly on a dedicated lab cluster/node pool with minimal RBAC restricting which identities may mutate `pods/dynamic`.

### 3. Official Release Data, Evidence Discipline and Extreme-Scale Context

- **Release Breakdown (`69` Enhancements Total)**:
    - **`12` graduated to Stable (GA)** — ready to plan for production upgrades.
    - **`28` graduated to Beta** — including `KEP-4960` Container Stop Signals, `KEP-3541` StatefulSet `Recreate`, `KEP-4939` gRPC probe TLS mode, `KEP-5825` CRI List streaming, and `KEP-6404` `ConsistentGetFromCache` API write throughput.
    - **`29` entered Alpha** — **disabled by default**, APIs may change or be removed; **never enable on production clusters**.
- **Benchmark Hygiene**: The official Kubernetes v1.38 release blog intentionally publishes **no GPU cost-savings percentages or generic performance-speedup claims** — validate any utilization win against your own inference and agent telemetry.
- **Extreme-Scale Ecosystem Signal (Dec 17, 2026)**: One day after v1.38 shipped, Google Cloud demonstrated **[Agent Substrate on GKE](https://cloud.google.com/blog/topics/ai-infrastructure/scaling-agent-substrate-on-gke-1m-rl-sandboxes-in-28s)** launching **`1,000,000` concurrent RL/agent sandboxes in under `28 seconds`** on a single cluster (first-party vendor benchmark without external third-party audit).

### 4. Comparing 3 Patterns for Short-Lived AI Agent Tasks

| Execution Pattern | Startup Latency | Isolation Boundary | Maturity in 2026–2027 | Best Fit |
| :--- | :--- | :--- | :--- | :--- |
| **1. New Pod / Job per Task** | Slowest (API + scheduling + image pull) | Full Pod / container namespace | **GA (Production)** | Infrequent async batch tasks (`10s+` duration) |
| **2. Pre-Warmed Sandbox Pool** (`agent-sandbox`, Kata, GKE Agent Substrate) | Fast (sub-second to `~2 s` claim) | Hard guest-kernel / microVM or gVisor boundary | **Recommended Production Boundary** | Untrusted LLM-generated code, shell tools, multi-tenant sandboxes |
| **3. Long-Lived Pod + `pods/dynamic`** (`DynamicContainers`) | Fastest (zero Pod recreation) | **Shared Pod kernel &amp; netns** unless sandboxed | **Alpha in v1.38 (Lab Only)** | Trusted, short-lived sub-task containers inside lab evaluation clusters |

### 5. Minimal Placeholder-Only YAML (Stable v1.38 Pod-Level Resources + DRA Claim)

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: inference-worker-example
spec:
  # KEP-2837 & KEP-5419 (Stable in v1.38): shared Pod budget, resizable in-place
  resources:
    requests:
      cpu: "2"
      memory: "8Gi"
    limits:
      cpu: "4"
      memory: "16Gi"
  resourceClaims:
    - name: shared-gpu
      # KEP-4815 / KEP-5075 (Stable in v1.38): partitioned or consumable-capacity DRA claim
      resourceClaimName: mig-slice-example
  containers:
    - name: worker
      image: registry.example.com/ai/agent-worker:1.0.0
      resources:
        claims:
          - name: shared-gpu
```

*What to Notice (Production Pitfalls and Architectural Reflection):*

1. **Keep Alpha Features Strictly in Lab Clusters**: `DynamicContainers` (`KEP-5972`), `DynamicNodeLocalEphemeralVolumes` (`KEP-6395`), and `WorkloadWithDeployment` (`KEP-6276`) are **off by default** and their APIs can change across minor versions.
2. **Alpha Gang Deployments Require `Recreate`**: Under `KEP-6276`, combining `spec.scheduling` gang scheduling with `RollingUpdate` is **rejected at admission** — only `spec.strategy.type: Recreate` is supported in Alpha.
3. **Verify Runtime and `LimitedSwap` Before Rolling Out In-Place Pod Resize**: `KEP-2837`/`KEP-5419` require a runtime implementing `UpdatePodSandboxResources` (**`containerd`** or **`CRI-O`**). Review the v1.38 **`LimitedSwap` behavior change** before upgrading Linux nodes that run swap.
4. **Do Not Confuse `DynamicContainers` With Sandboxing**: Adding a container via `pods/dynamic` shares the parent Pod's kernel and network namespace unless wrapped inside a microVM or gVisor runtime (`Kata`, `agent-sandbox`, `Agent Substrate`).

<center markdown="1">

[![Kubernetes v1.38 (The Lotus of the Heart) for AI Agents and Shared GPUs — DRA Partitioning, Gang-Scheduled Deployments, In-Place Resize and Dynamic Pods by Nubenetes](/images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg){: width="1600" height="1120" }](/images/nubenetes_kubernetes_v1_38_ai_agents_gpu_dra_dynamic_pods.svg)

</center>

*Official References (HTTP-200 Verified Documentation):* [Kubernetes v1.38: The Lotus of the Heart (Dec 16, 2026)](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/) · [Dynamic Resource Allocation (`DRA`)](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/) · [Resize Container Resources In-Place](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/) · [Kubernetes Feature Gates Reference](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/) · [KEP-3157 Streaming Lists (`WatchList`)](https://github.com/kubernetes/enhancements/issues/3157) · [KEP-4006 WebSocket Streaming](https://github.com/kubernetes/enhancements/issues/4006) · [KEP-5972 Dynamic Containers](https://github.com/kubernetes/enhancements/issues/5972) · [KEP-6395 Dynamic Ephemeral Volumes](https://github.com/kubernetes/enhancements/issues/6395) · [NVIDIA MIG User Guide](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/index.html) · [Google Cloud Blog: Scaling Agent Substrate on GKE — 1M RL Sandboxes in 28s (Dec 17, 2026)](https://cloud.google.com/blog/topics/ai-infrastructure/scaling-agent-substrate-on-gke-1m-rl-sandboxes-in-28s) · [Kubernetes v1.38 Platform Engineering Field Guide for AI Workloads (Nikila Fernando)](https://nikila.dev/devops/kubernetes-v1-38-field-guide/).

*Cross-Linked Hubs:* [KEP-4960 Container Stop Signals](kubernetes-releases.md#kubernetes-138-kep-4960-container-stop-signals) · [KEP-3541 StatefulSet Recreate Strategy](kubernetes-releases.md#architectural-blueprint-kubernetes-138-kep-3541-statefulset-recreate-update-strategy) · [Complete Kubernetes Pod Lifecycle](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [Microsoft Foundry Hosted Agents on BYO AKS (Kata MicroVMs)](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-hosted-agents-on-bring-your-own-aks-kata-microvms-private-mcp-tools-egress-proxy-and-dual-layer-governance).

## Architectural Blueprint: Kubernetes 1.35 cgroup v2 Gate and In-Place Pod Resize GA (Two Doors, Node-Pool Preflight and JVM Gotchas)

!!! info "Kubernetes 1.35+ Has Two Doors — cgroup v2 Unlocks Zero-Restart In-Place Pod Resize GA While Legacy cgroup v1 Nodes Fail Kubelet Boot"
    **[Kubernetes v1.35](https://kubernetes.io/blog/2025/12/17/kubernetes-v1-35-release/)** promotes **[In-Place Pod Resize (`KEP-1287`)](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)** to **General Availability (`GA`)** and enables **`failCgroupV1: true`** by default in upstream `kubelet` (*managed cloud providers may differ*). One command run across **every node pool** before your upgrade window — **`stat -fc %T /sys/fs/cgroup`** — decides whether you are performing a routine upgrade (**`cgroup2fs`**) or an **OS / node-pool migration** (**`tmpfs`**).

<center markdown="1">

[![Kubernetes 1.35+ cgroup v2 Gate and In-Place Pod Resize GA — Two Doors, Node-Pool Preflight and JVM Gotchas by Nubenetes](/images/nubenetes_k8s_135_cgroup_v2_in_place_pod_resize_two_doors.svg){: width="1600" height="1120" }](/images/nubenetes_k8s_135_cgroup_v2_in_place_pod_resize_two_doors.svg)

</center>

### 1. Door 1 (`cgroup v2`) vs. Door 2 (Legacy `cgroup v1`) in Kubernetes 1.35+

| Dimension | Door 1: Live `cgroup v2` Node | Door 2: Legacy `cgroup v1` Node |
| :--- | :--- | :--- |
| **`stat -fc %T /sys/fs/cgroup`** | **`cgroup2fs`** | **`tmpfs`** |
| **Common Node OS Images** | Ubuntu 22.04/24.04 LTS, **[Amazon Linux 2023](https://docs.aws.amazon.com/eks/latest/userguide/al2023.html)**, RHEL 9, Bottlerocket | Amazon Linux 2, CentOS 7, Oracle Linux 7 |
| **Kubelet and `kubeadm` Behavior** | Normal boot; `InPlacePodVerticalScaling` active by default | `failCgroupV1: true` blocks `kubelet` boot (`Active: failed`); `kubeadm` join/upgrade emits a **hard preflight error** |
| **Pod Resize Experience** | Patch `--subresource resize` → direct write to `memory.max` / `cpu.max` → **`restartCount: 0`**, same PID &amp; IP (`≈ seconds`) | Must recreate pod (delete → reschedule → pull → cold start → readiness probe, `≈ minutes`) or node never enters `Ready` |
| **Required Action** | Validate container runtime (`containerd` 2.x / `CRI-O`) and configure JVM `resizePolicy` | **Perform an OS / node-pool migration** before upgrading; use `failCgroupV1: false` only as a temporary bridge |

### 2. Kubernetes `cgroup v2` and In-Place Pod Resize Timeline (`v1.25` to `v1.38`)

| Version | Milestone | Operational Impact |
| :--- | :--- | :--- |
| **`v1.25`** | **`cgroup v2` Stable / Default** | Unified hierarchy reached GA across Linux worker nodes |
| **`v1.27`** | **In-Place Pod Resize Alpha** | `KEP-1287` introduced `--subresource resize` behind feature gate |
| **`v1.31`** | **`cgroup v1` Maintenance Mode** | Upstream stopped investing in new `cgroup v1` features |
| **`v1.33`** | **[In-Place Pod Resize Beta](https://kubernetes.io/blog/2025/05/16/kubernetes-v1-33-in-place-pod-resize-beta/)** | Enabled by default on `cgroup v2` clusters for testing &amp; staging |
| **`v1.35`** | **Resize GA + `failCgroupV1: true`** | Zero-restart pod resize GA; upstream `kubelet` refuses `cgroup v1` boot by default |
| **`v1.38`** | **Pod-Level In-Place Resize GA** | Shared Pod-level CPU/memory budgets resize in place (see **[v1.38 blueprint](kubernetes-releases.md#architectural-blueprint-kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-gang-scheduled-deployments-in-place-resize-and-dynamic-pods)**) |

### 3. Placeholder-Only Preflight CLI, Resize Patch and JVM-Safe YAML

```bash
# 1. Run across EVERY node pool (oldest AND newest autoscaled AMIs) before upgrading to 1.35+
stat -fc %T /sys/fs/cgroup
# Expected: cgroup2fs   (if tmpfs -> migrate that node pool off AL2 / CentOS 7 / OL7 first)

# 2. Resize a running Pod in place (zero restart for CPU; memory depends on resizePolicy)
kubectl patch pod payments-api   --subresource resize   -p '{"spec":{"containers":[{"name":"app","resources":{"limits":{"memory":"2Gi"}}}]}}'

# 3. Confirm completion (same PID, same Pod IP, restartCount: 0 when NotRequired)
kubectl get pod payments-api -o jsonpath='{.status.resize}{"
"}{.status.containerStatuses[0].restartCount}{"
"}'
```

```yaml
# 1. JVM-safe resizePolicy: live CPU resize / startup boost, restart cleanly on memory changes
apiVersion: v1
kind: Pod
metadata:
  name: payments-api
spec:
  containers:
    - name: app
      image: registry.example.com/payments/api:1.4.0
      resources:
        requests:
          cpu: "500m"
          memory: "1Gi"
        limits:
          cpu: "2"
          memory: "1Gi"
      resizePolicy:
        - resourceName: cpu
          restartPolicy: NotRequired       # Live cpu.max update (ideal for startup CPU boost)
        - resourceName: memory
          restartPolicy: RestartContainer  # Recalculates JVM -Xmx cleanly at container boot
---
# 2. Temporary escape hatch ONLY — buy time during OS migration, never a permanent state
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
failCgroupV1: false
```

*What to Notice (Production Upgrade and JVM Pitfalls):*

1. **Audit Every Node Pool — Not Just the Oldest Node:** Checking only one legacy node misses mixed fleets where a newer autoscaled node group or Karpenter `EC2NodeClass` still launches an older `Amazon Linux 2` (`tmpfs`) AMI. Run `stat -fc %T /sys/fs/cgroup` once per node pool/template.
2. **Older JVMs (`< 8u372` / `< 11.0.16`) OOMKill Under `cgroup v2`:** Pre-fix JDK builds cannot read `cgroup v2` `memory.max`, fall back to full physical host memory for heap ergonomics, and get `OOMKilled` right after migrating off `cgroup v1`. Upgrade container base JDK images before switching node OSes.
3. **`-Xmx` Is Fixed at JVM Boot:** Increasing `memory.max` in place does not expand an already-initialized Java heap. Set `resizePolicy` → `RestartContainer` for `memory` on JVM workloads, and reserve restart-free in-place resize for `cpu` (e.g., **[GKE CPU startup boost](https://cloud.google.com/blog/products/containers-kubernetes/gke-cpu-startup-boost-faster-pod-starts-lower-costs)** patterns).
4. **Do Not Leave `failCgroupV1: false` Permanently:** It is strictly a short-lived migration bridge. Plan node-pool replacement to **[Amazon Linux 2023](https://docs.aws.amazon.com/eks/latest/userguide/al2023.html)**, Ubuntu 22.04/24.04 LTS, RHEL 9, or Bottlerocket ahead of subsequent 1.36–1.38 upgrades.
5. **Check Managed Provider Overrides and Runtime Compatibility:** Upstream defaults (`failCgroupV1: true`) can differ from managed control planes (EKS, AKS, GKE). Verify runtime (`containerd` 2.x / `CRI-O`), CNI, and `iptables`/nftables compatibility (especially on newer host LTS images) in staging first.

### Official Documentation and References

- **[Kubernetes v1.35 Release Blog](https://kubernetes.io/blog/2025/12/17/kubernetes-v1-35-release/)** — Official announcement covering In-Place Pod Resize GA and `cgroup v1` default failure behavior.
- **[About cgroups v2 (Kubernetes Docs)](https://kubernetes.io/docs/concepts/architecture/cgroups/)** — Unified hierarchy requirements, detection command (`stat -fc %T /sys/fs/cgroup`), and runtime prerequisites.
- **[Resize CPU and Memory Resources Assigned to Containers](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/)** · **[KEP-1287: In-Place Update of Pod Resources](https://github.com/kubernetes/enhancements/tree/master/keps/sig-node/1287-in-place-update-pod-resources)** — Official `--subresource resize` task guide, `resizePolicy`, and design spec.
- **[Kubelet Configuration (`v1beta1`)](https://kubernetes.io/docs/reference/config-api/kubelet-config.v1beta1/)** · **[`kubelet` CLI Reference](https://kubernetes.io/docs/reference/command-line-tools-reference/kubelet/)** — `failCgroupV1` configuration semantics and migration flags.
- **[Kubernetes v1.33: In-Place Pod Resize Beta](https://kubernetes.io/blog/2025/05/16/kubernetes-v1-33-in-place-pod-resize-beta/)** — Beta graduation history leading into v1.35 GA.
- **[Amazon EKS — Amazon Linux 2023 Guide](https://docs.aws.amazon.com/eks/latest/userguide/al2023.html)** · **[GKE CPU Startup Boost: Faster Pod Starts, Lower Costs](https://cloud.google.com/blog/products/containers-kubernetes/gke-cpu-startup-boost-faster-pod-starts-lower-costs)** — Managed node-OS migration and startup CPU burst patterns for JVM workloads.

*Cross-Linked Hubs:* [Kubernetes v1.38 (The Lotus of the Heart) — Pod-Level In-Place Resize and DRA](kubernetes-releases.md#architectural-blueprint-kubernetes-v138-the-lotus-of-the-heart-for-ai-agents-and-shared-gpus-dra-gang-scheduled-deployments-in-place-resize-and-dynamic-pods) · [Kubernetes Autoscaling — HPA vs. VPA vs. Cluster Autoscaler](kubernetes-autoscaling.md#architectural-blueprint-kubernetes-autoscaling-hpa-vs-vpa-vs-cluster-autoscaler) · [Complete Kubernetes Pod Lifecycle](kubernetes.md#architectural-blueprint-the-complete-kubernetes-pod-lifecycle-manifest-to-termination) · [KEP-3541 StatefulSet Recreate Strategy](kubernetes-releases.md#architectural-blueprint-kubernetes-138-kep-3541-statefulset-recreate-update-strategy).

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2021</span></div>
  <div class="v2-pick-card__title"><a href="https://blog.runx.dev/will-that-kubernetes-v1-22-upgrade-break-my-application-cc339dc2e2c7" target="_blank" rel="noopener noreferrer">blog.runx.dev: Will That Kubernetes v1.22 Upgrade Break My Application?</a></div>
  <p class="v2-pick-card__desc">Examines the impact of Kubernetes API deprecations, specifically focusing on breaking changes introduced in version 1.22 such as the removal of...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubernetes.io/blog/2026/07/08/announcing-etcd-3.7" target="_blank" rel="noopener noreferrer">Announcing etcd v3.7.0</a></div>
  <p class="v2-pick-card__desc">The release of etcd v3.7.0 marks a significant milestone for the foundational key-value store underpinning Kubernetes cluster state. Grounded...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://kubernetes.io/blog/2026/05/15/kubernetes-1-36-feature-mixed-version-proxy-beta" target="_blank" rel="noopener noreferrer">Kubernetes v1.36: Mixed Version Proxy Graduates to Beta</a></div>
  <p class="v2-pick-card__desc">Architectural breakdown of the Mixed Version Proxy (KEP-4020) graduating to Beta and becoming enabled by default in Kubernetes 1.36. The mechanism...</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Cloud Native

### Kubernetes

#### Releases

  - **(2026)** [**Kubernetes v1.37: Garhwal**](https://kubernetes.io/blog/2026/08/26/kubernetes-v1-37-release) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[ARCHITECTURE]</span> <span class='md-tag md-tag--primary'>[RELEASE]</span> <span class='md-tag v2-tag-hidden' hidden>[UPGRADE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Official announcement for Kubernetes v1.37, codenamed Garhwal. This release introduces significant API stabilizations and security primitives, emphasizing control plane resilience and enhanced operator capabilities. Serves as the definitive reference for cluster administrators planning enterprise upgrade cycles.
  - **(2026)** [**Kubernetes v1.37: Introducing Node Lifecycle Conditions**](https://kubernetes.io/blog/2026/09/09/kubernetes-v1-37-node-lifecycle-conditions) 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[ARCHITECTURE]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[NODE-MANAGEMENT]</span> <span class='md-tag v2-tag-hidden' hidden>[SRE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Kubernetes v1.37 introduces Node Lifecycle Conditions, providing a standardized, highly granular state machine for node health that consolidates legacy Readiness, Taint, and Pod state mechanisms. From an architectural curation perspective, this shift empowers SRE teams to construct more deterministic auto-remediation and workload eviction pipelines during Day-2 operations. Grounding this feature in the current cloud-native ecosystem, it natively enhances Dynamic Resource Allocation (DRA) awareness, serving as a critical infrastructure primitive for maintaining high availability in GPU-heavy and agentic AI clusters.
  - **(2026)** [**Kubernetes v1.37: Memory QoS Graduates to Beta**](https://kubernetes.io/blog/2026/09/14/kubernetes-v1-37-memory-qos-graduates-to-beta) 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[CGROUPV2]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[QOS]</span> <span class='md-tag v2-tag-hidden' hidden>[SRE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Memory QoS has reached Beta in Kubernetes v1.37, fundamentally shifting node-level resource management by natively leveraging Linux cgroup v2 to enforce sophisticated memory throttling instead of relying on abrupt OOM kills. This architectural evolution allows Site Reliability Engineers to maximize node utilization for spiky workloads, such as LLM inference and data processing pipelines, without jeopardizing the stability of co-located agents or system daemons. While enabled by default, production clusters must ensure underlying node OS compatibility with cgroup v2, transitioning legacy memory limit strategies toward dynamic, intent-based Quality of Service parameters.
  - **(2026)** [**Kubernetes v1.37 Sneak Peek**](https://kubernetes.io/blog/2026/07/31/kubernetes-v1-37-sneak-peek) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[ARCHITECTURE]</span> <span class='md-tag v2-tag-hidden' hidden>[DEPRECATIONS]</span> <span class='md-tag v2-tag-hidden' hidden>[RELEASE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — The Kubernetes v1.37 release sneak peek outlines critical API transitions, deprecations, and core architectural shifts necessary for maintaining Day-2 cluster health. From a Curator Insight perspective, early visibility into removed features allows SREs to proactively refactor Helm charts and Operators before control plane upgrades. Live grounding confirms that this release cycle heavily matures Dynamic Resource Allocation (DRA) for GPU-intensive AI workloads and solidifies Gateway API implementations, acting as a mandatory preparation guide for platform engineering teams.
  - **(2026)** [**Kubernetes v1.37: etcd RangeStream Cuts Memory Use on Large List Reads**](https://kubernetes.io/blog/2026/09/01/kubernetes-v1-37-etcd-range-stream) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[ETCD]</span> <span class='md-tag md-tag--primary'>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[PERFORMANCE]</span> <span class='md-tag v2-tag-hidden' hidden>[SRE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — The RangeStream feature in etcd transitions to beta in Kubernetes v1.37, addressing the historical architectural bottleneck of memory exhaustion during massive, unpaginated `LIST` operations. By implementing native server-side streaming for range requests, it drastically reduces the peak memory footprint across both the API server and underlying etcd storage nodes. While requiring updated client-side configurations to maximize throughput, this optimization is foundational for scaling volatile 2026 AI scheduling workloads and establishes a highly resilient baseline for control plane Day-2 High Availability.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2026)** [**Kubernetes v1.37: Advancing Workload-Aware Scheduling**](https://kubernetes.io/blog/2026/09/08/kubernetes-v1-37-advancing-workload-aware-scheduling) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[AI]</span> <span class='md-tag v2-tag-hidden' hidden>[DRA]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[SCHEDULING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — The release of Kubernetes v1.37 marks a definitive architectural shift from pod-centric placement to holistic workload-aware scheduling, specifically targeting the complexities of distributed AI/ML training and batch processing. Live web grounding confirms that foundational primitives—such as Dynamic Resource Allocation (DRA) Extended Resources, `PodGroup`, and the new `CompositePodGroup` API—have matured, enabling hierarchical gang scheduling and native GPU topology constraints directly within the upstream scheduler. While this native integration reduces the need for external batch schedulers like Volcano, it introduces a transition cost, requiring platform teams to adopt new workload APIs and update legacy deployment patterns. Ultimately, by natively combining HPA scale-to-zero capabilities with advanced DRA device taints, v1.37 establishes a highly efficient, enterprise-stable control plane for modern agentic and LLM inference workloads.
    - **(2026)** [**Kubernetes v1.37: DRA Updates**](https://kubernetes.io/blog/2026/09/03/kubernetes-v1-37-dra-updates) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[DRA]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Curator Insight: Kubernetes v1.37 fundamentally modernizes heterogeneous resource management, elevating Dynamic Resource Allocation (DRA) to a production-grade standard for enterprise AI platforms. Live Grounding: Official release telemetry confirms that DRA's extended resource support allows operators to transition GPU workloads incrementally without modifying existing Pod manifests.
      * **Architectural Role:** Replaces brittle legacy device plugins with a declarative, API-driven scheduling model engineered specifically for allocating scarce TPUs and accelerators across agentic LLM workloads.
      * **Production Trade-offs:** While DRA drastically improves hardware utilization, platform SREs must rigorously enforce `ResourceQuota` boundaries, as cross-namespace hardware contention resolves on a strict first-come, first-served basis without native capacity borrowing.

## Lifecycle

  - **(2021)** [==blog.runx.dev: Will That Kubernetes v1.22 Upgrade Break My Application?==](https://blog.runx.dev/will-that-kubernetes-v1-22-upgrade-break-my-application-cc339dc2e2c7) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='guide'></span> — Examines the impact of Kubernetes API deprecations, specifically focusing on breaking changes introduced in version 1.22 such as the removal of beta Ingress and PodSecurityPolicy APIs. It provides methodologies for auditing cluster manifests and Helm charts prior to execution. Proactive migration strategies prevent catastrophic deployment failures during control plane upgrades.
## Kubernetes

  - **(2026)** [**Kubernetes v1.36: Mixed Version Proxy Graduates to Beta**](https://kubernetes.io/blog/2026/05/15/kubernetes-1-36-feature-mixed-version-proxy-beta) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-02' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog'></span> — Architectural breakdown of the Mixed Version Proxy (KEP-4020) graduating to Beta and becoming enabled by default in Kubernetes 1.36. The mechanism prevents false 404 errors during mixed-version control plane rolling upgrades by proxying unrecognized resource requests to a newer peer API server. Enforces peer-aggregated discovery data flows, allowing operators to build and upgrade highly available control planes with zero client disruption.
  - **(2026)** [**Kubernetes v1.36: New Metric for Route Sync in the Cloud Controller Manager**](https://kubernetes.io/blog/2026/05/15/ccm-new-metric-route-sync-total) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-02' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog'></span> — Analysis of the new alpha metric 'route_controller_route_sync_total' introduced in the Kubernetes v1.36 Cloud Controller Manager (CCM). Designed to facilitate A/B validation of the 'CloudControllerManagerWatchBasedRoutesReconciliation' feature gate, transitioning cloud routing loops from fixed polling intervals to reactive, watch-based reconciliation. Drastically reduces redundant control plane queries to underlying hyperscaler APIs, preventing rate-limiting blocks in large-scale cluster architectures.
## Kubernetes Core

### Release Lifecycle

#### V1.22

  - **(2021)** [acloudguru.com: What’s new with Kubernetes 1.22?](https://www.pluralsight.com/resources/blog/cloud/whats-new-with-kubernetes-1-22)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='low' data-type='article'></span> — Curator Insight points to Pluralsight's educational summary of 1.22. In 2026, it serves as a baseline tutorial explaining the transition to cgroups v2, which has since become standard in all production distros.
  - **(2021)** [kubernetes.io: Kubernetes 1.22: Reaching New Peaks](https://kubernetes.io/blog/2021/08/04/kubernetes-1-22-release-announcement) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight presents the 1.22 release announcement 'Reaching New Peaks'. In 2026, this represents the definitive documentation on client credential plugins and early server-side apply stabilization.
  - **(2021)** [sysdig.com: Kubernetes 1.22 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-22-whats-new)  <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight highlights Sysdig's review of Kubernetes 1.22. Live grounding in 2026 views 1.22 as the milestone where major legacy APIs (like v1beta1 Ingress) were fully removed, causing teams to aggressively update Helm charts.
  - **(2021)** [thenewstack.io: Less Is More with Kubernetes 1.22](https://thenewstack.io/less-is-more-with-kubernetes-1-22)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight analyzes the 'Less Is More' paradigm of 1.22. Live grounding in 2026 reflects on how API cleanliness made the control plane leaner, decreasing memory footprint and etcd payload overhead.
#### V1.21

  - **(2021)** [devopscube.com: Kubernetes v1.21 Released: Here is What you should know](https://devopscube.com/kubernetes-v1-21-released)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight offers an overview of Kubernetes 1.21. In 2026, we track this release as a major evolution that brought CronJobs to GA and introduced PodDisruptionBudget stability.
  - **(2021)** [kubernetes.io: Kubernetes 1.21: Power to the Community](https://kubernetes.io/blog/2021/04/08/kubernetes-1-21-release-announcement) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight presents the official 1.21 release announcement 'Power to the Community'. From a 2026 perspective, 1.21 initiated the long-awaited deprecation of PodSecurityPolicy, shifting the community towards Pod Security Standards.
  - **(2021)** [openshift.com: Kubernetes 1.21 Grows Innovative New Features](https://www.redhat.com/en/blog/kubernetes-1.21-grows-innovative-new-features)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight presents Red Hat's analysis of 1.21 features. Live grounding in 2026 reviews this for enterprise adaptation paths, specifically outlining how OpenShift clients prepared for eventual PSP deprecations.
#### V1.23

  - **(2021)** [kubernetes.io: Kubernetes 1.23: The Next Frontier](https://kubernetes.io/blog/2021/12/07/kubernetes-1-23-release-announcement) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight highlights the official Kubernetes 1.23 announcement 'The Next Frontier'. In 2026, this announcement marks the stabilization of ephemeral containers for interactive debugging.
  - **(2021)** [sysdig.com: Kubernetes 1.23 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-23-whats-new)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight presents Sysdig's assessment of Kubernetes 1.23. Live review in 2026 shows this release solidified Dual-stack IPv4/IPv6 services to GA and introduced Ephemeral Volumes.
  - **(2021)** [thenewstack.io: Kubernetes 1.23: Dual Stack IPv4/IPv6, CronJobs, Ephemeral Volumes](https://thenewstack.io/kubernetes-1-23-dual-stack-ipv4-ipv6-cronjobs-ephemeral-volumes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight summarizes the GA of Dual-stack and CronJobs in 1.23. Live engineering analysis in 2026 verifies these features are highly mature, having stabilized completely during the 1.23 release cycle.
  - **(2026)** [relnotes.k8s.io: Kubernetes Release Notes](https://relnotes.k8s.io) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight highlights the official Kubernetes Release Notes portal. Live grounding in 2026 demonstrates this tool's constant utility for DevOps engineers running automated deprecation pipelines and tracking version-to-version API mutations.
  - **(2022)** [sysdig.com: Kubernetes 1.24 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-24-whats-new)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight presents Sysdig's review of 1.24. Live analysis in 2026 reminds us that 1.24 removed Dockershim, introduced Beta volume expansion, and made gRPC probes standard.
  - **(2022)** [sysdig.com: Kubernetes 1.25 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-25-whats-new)  <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight reviews what is new in 1.25. In 2026, this is remembered for bringing Pod Security Admission to GA, KMS v2 alpha, and cgroups v2 enhancements.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [kubernetes.io: Kubernetes Release Cadence Change: Here’s What You Need To Know](https://kubernetes.io/blog/2021/07/20/new-kubernetes-release-cadence) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='low' data-type='documentation'></span> — Curator Insight addresses the Kubernetes Release Cadence shift from 4 to 3 releases per year. Live grounding in 2026 confirms this release model has brought predictability and stability to platform teams everywhere.
    - **(2020)** [thenewstack.io: Kubernetes 1.20 Lands with 44 Enhancements](https://thenewstack.io/kubernetes-1-20-lands-with-44-enhancements)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight focuses on the 44 enhancements landing with Kubernetes 1.20. In 2026, this resource provides historic data on the stabilization of volume snapshots, PID limits, and early steps toward API deprecation tracking.

### Releases

  - **(2023)** [armosec.io: Kubernetes 1.27 Release: Enhancements and Security Updates](https://www.armosec.io/blog/kubernetes-1-27-release)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — An in-depth security analysis detailing the security updates and modifications introduced in Kubernetes 1.27. It discusses shifts in default container security profiles, RBAC configurations, and validation tools, providing actionable guidelines for compliance and cluster hardening.
  - **(2023)** [kubernetes.io: Kubernetes v1.27: Chill Vibes](https://kubernetes.io/blog/2023/04/11/kubernetes-v1-27-release) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='release notes'></span> — The official documentation for the Kubernetes 1.27 release ('Chill Vibes'). Featuring 40 enhancement proposals, this release emphasizes security posture hardening, scheduling optimizations, and resource isolation. Prominent updates include the graduation of SeccompDefault to GA and the introduction of in-place container resource resizing.
  - **(2023)** [sysdig.com: Kubernetes 1.27 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-27-whats-new)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — An analytical overview of Kubernetes 1.27's flagship updates. Features evaluated include the stabilization of SeccompDefault, container image signature verification workflows, and advancements in dynamic resource allocation. This serves as a vital blueprint for enterprise platform teams coordinating upcoming cluster upgrades.
  - **(2023)** [thenewstack.io: Kubernetes 1.27 Arrives](https://thenewstack.io/kubernetes-1-27-arrives)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='news article'></span> — Industry reporting on the release of Kubernetes 1.27, detailing the major developer and operator benefits. It focuses on how security stabilization, API cleanup, and enhanced cluster control interfaces enable enterprise systems to scale more safely and cost-effectively.
  - **(2023)** [thenewstack.io: Kubernetes 1.28 Accommodates the Service Mesh, Sudden Outages](https://thenewstack.io/kubernetes-1-28-accommodates-the-service-mesh-sudden-outages)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical article'></span> — An industry report covering Kubernetes 1.28's key updates, notably native support for sidecar container lifecycles to aid service mesh deployments, and automated recovery controls for sudden node failures. These updates greatly reduce the coordination code needed for robust, multi-tenant microservices clusters.
  - **(2022)** [armosec.io: Kubernetes Version 1.26: Everything You Should Know](https://www.armosec.io/blog/kubernetes-1-26-everything-you-should-know)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — A security-focused architectural assessment of Kubernetes 1.26. The paper highlights the deprecation of non-CSI storage plugins, the expansion of dynamic security standards, and the introduction of CEL validations in admission controllers. This analysis provides key insights for security engineers seeking to implement finer control policies directly within API servers.
  - **(2022)** [kubernetes.io: Kubernetes v1.25: Combiner](https://kubernetes.io/blog/2022/08/23/kubernetes-v1-25-release) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='release notes'></span> — Kubernetes v1.25, dubbed 'Combiner', represents a major milestone in core stability and API maturation. The release is architecturally significant for the formal removal of PodSecurityPolicy (PSP) in favor of Pod Security Admission (PSA) and the promotion of several storage features to General Availability. Operators must adapt to these security and storage modifications to ensure workload compatibility.
  - **(2022)** [sysdig.com: Kubernetes 1.26 – What’s new?](https://www.sysdig.com/blog/kubernetes-1-26-whats-new)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='technical blog'></span> — A detailed technical review of the architectural enhancements shipped in Kubernetes 1.26. Key features highlighted include Common Expression Language (CEL) validation in CustomResourceDefinitions (CRDs), improvements to Pod Scheduling Readiness, and container registry migrations. This summary acts as an essential checklist for systems engineering teams coordinating scheduled cluster upgrades.
### Container Runtimes

#### Dockershim Deprecation

  - **(2021)** [kubernetes.io: Dockershim removal is coming. Are you ready?](https://kubernetes.io/blog/2021/11/12/are-you-ready-for-dockershim-removal) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight focuses on Dockershim removal readiness. In 2026, this remains a valuable reference artifact for migrating air-gapped systems or old enterprise clusters from Docker to containerd.
  - **(2020)** [openshift.com: Kubernetes is Removing Docker Support, Kubernetes is Not Removing Docker Support](https://www.redhat.com/en/blog/kubernetes-is-removing-docker-support-kubernetes-is-not-removing-docker-support)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight identifies Red Hat's explanatory guide on the nuance of Docker support removal. Live grounding in 2026 verifies this piece as a classic, helping teams comprehend that standard OCI-compliant Docker containers remained compatible despite runtime changes.
  - **(2020)** [zdnet.com: Kubernetes dropping Docker is not that big of a deal](https://www.zdnet.com/article/kubernetes-dropping-docker-is-not-that-big-of-a-deal)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='low' data-type='article'></span> — Curator Insight notes ZDNet's perspective that removing Dockershim is not a disruptive disaster. Live grounding in 2026 confirms this prediction was correct, as the ecosystem successfully migrated to containerd and CRI-O without massive developer friction.
#### V1.24

  - **(2022)** [infoq.com: Kubernetes Proceeding with Deprecation of Dockershim in Upcoming 1.24 Release](https://www.infoq.com/news/2022/01/kubernetes-dockershim-removal)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight outlines InfoQ's coverage of Dockershim's imminent demise in 1.24. Live grounding in 2026 records this as the definitive end of direct Docker Engine support within the kubelet codebase.
  - **(2022)** [kubernetes.io: Updated: Dockershim Removal FAQ](https://kubernetes.io/blog/2022/02/17/dockershim-faq) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight provides the updated Dockershim FAQ. In 2026, it serves as an excellent reference troubleshooting tool for understanding CRI-dockerd shims and standard CRI integrations.
### API Evolution

  - **(2019)** [Kubernetes v1.16 API deprecation testing](https://gist.github.com/jimangel/0014770713cdca8b363816930ef2520f) 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2019' data-pushed='' data-added='2026-06-18' data-stars='0' data-impact='2' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='code repository'></span> — Curator Insight features a test script for identifying deprecated Kubernetes v1.16 APIs. Live engineering truth in 2026 finds this script outdated, though historically valuable for understanding the mechanics of migrating extensions/v1beta1 API resources.
  - **(2022)** [kubernetes.io: Kubernetes Removals and Major Changes In 1.25](https://kubernetes.io/blog/2022/08/04/upcoming-changes-in-kubernetes-1-25) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight highlights the upcoming removals in 1.25. Live grounding in 2026 registers 1.25 as the ultimate removal point for PodSecurityPolicy (PSP), finalizing the modern security validation ecosystem.
  - **(2021)** [kubernetes.io: Kubernetes API and Feature Removals In 1.22: Here’s What You Need To Know](https://kubernetes.io/blog/2021/07/14/upcoming-changes-in-kubernetes-1-22) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight points to the critical official guide regarding upcoming 1.22 API removals. In 2026, this remains the historical checklist template used by platform engineers to design deprecation checklists.
### Cluster Security

  - **(2021)** [blog.aquasec.com: Kubernetes Version 1.23: What's New for Security?](https://blog.aquasec.com/kubernetes-version-1.23-security-features)  <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='high' data-type='article'></span> — Curator Insight duplicates security focuses in 1.23. In 2026, it remains useful for security compliance audits when checking clusters against legacy security postures.
  - **(2021)** [devclass.com: Kubernetes 1.21 unloads pod security, adds dual IPv4/IPv6 networking, and shuts down gracefully](https://www.devclass.com/containers/2021/04/09/kubernetes-121-unloads-pod-security-adds-dual-ipv4/ipv6-networking-and-shuts-down-gracefully/1623619)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='high' data-type='article'></span> — Curator Insight discusses Kubernetes 1.21 dropping PodSecurityPolicy, adding dual IPv4/IPv6 networking, and implementing graceful shutdowns. In 2026, dual-stack networking is highly standard, having originated from these architectural changes.
### Job Scheduling

#### V1.21

  - **(2021)** [kubernetes.io: Introducing Suspended Jobs in Kubernetes 1.21](https://kubernetes.io/blog/2021/04/12/introducing-suspended-jobs) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight introduces suspended jobs in 1.21. Live grounding in 2026 indicates this feature was a crucial building block for modern external batch orchestrators like Kueue to control execution pauses.
  - **(2021)** [kubernetes.io: kubernetes 1.21: CronJob Reaches GA](https://kubernetes.io/blog/2021/04/09/kubernetes-release-1.21-cronjob-ga) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='low' data-type='documentation'></span> — Curator Insight provides the official blog announcement of CronJob reaching GA in Kubernetes 1.21. Live analysis in 2026 acknowledges this as the milestone that finalized the performance and controller upgrades for batch scheduling.
### Node Management

  - **(2022)** [kubernetes.io: Kubernetes 1.26: Non-Graceful Node Shutdown Moves to Beta](https://kubernetes.io/blog/2022/12/16/kubernetes-1-26-non-graceful-node-shutdown-beta) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Introduces the promotion of Non-Graceful Node Shutdown capabilities to Beta in Kubernetes 1.26. This feature enables stateful workloads (such as databases on StatefulSets) to recover gracefully on active nodes when a cluster host crashes abruptly without a proper shutdown path. This addresses a common issue where volume attachments remained locked to failed instances indefinitely.
  - **(2021)** [kubernetes.io: Graceful Node Shutdown Goes Beta](https://kubernetes.io/blog/2021/04/21/graceful-node-shutdown-beta) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight highlights Graceful Node Shutdown transitioning to Beta in 1.22. Live grounding in 2026 confirms this functionality prevents database corruption and packet drops on spot instances by coordinating termination steps with systemd.
### Resource Allocation

  - **(2021)** [kubernetes.io: Kubernetes Memory Manager moves to beta](https://kubernetes.io/blog/2021/08/11/kubernetes-1-22-feature-memory-manager-moves-to-beta) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='high' data-type='documentation'></span> — Curator Insight explains the Kubernetes Memory Manager moving to Beta. Live engineering in 2026 points to this as the genesis of modern NUMA alignment for performance-sensitive low-latency microservices.
  - **(2021)** [thenewstack.io: Kubernetes 1.21 Brings a New Memory Manager, More Flexible Scheduling](https://thenewstack.io/kubernetes-1-21-brings-a-new-memory-manager-more-flexible-scheduling)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='high' data-type='article'></span> — Curator Insight highlights the introduction of a new Memory Manager and flexible scheduling in 1.21. Live grounding in 2026 shows these scheduling frameworks laid the groundwork for modern NUMA-aware multi-core resource allocation in HPC/AI setups.
### Resource Management

  - **(2023)** [kubernetes.io: Kubernetes 1.27: In-place Resource Resize for Kubernetes Pods (alpha)](https://kubernetes.io/blog/2023/05/12/in-place-pod-resize-alpha) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Reviews the highly anticipated alpha feature in Kubernetes 1.27: In-place Resource Resize for Pods. This allows engineers to dynamically scale CPU and memory resources allocated to running containers without requiring a pod restart. This capability drastically improves availability and operational costs for scaling-heavy stateful applications and microservices.
  - **(2022)** [kubernetes.io: Kubernetes v1.26: CPUManager goes GA](https://kubernetes.io/blog/2022/12/27/cpumanager-ga) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Celebrates the General Availability (GA) of the CPUManager in Kubernetes 1.26. This sub-system allows high-performance workloads to pin CPU cores, offering deterministic scheduling profiles by enforcing NUMA node alignment. Architects can exploit these improvements to drastically reduce latency in database pipelines, streaming engines, and high-frequency trading workloads.
### Infrastructure

  - **(2022)** [kubernetes.io: registry.k8s.io: faster, cheaper and Generally Available (GA)](https://kubernetes.io/blog/2022/11/28/registry-k8s-io-faster-cheaper-ga)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='release announcement'></span> — Announces the transition of the primary Kubernetes container registry from 'k8s.gcr.io' to the community-owned, CDN-backed 'registry.k8s.io'. This infrastructural pivot reduces data egress costs and latency by intelligently routing traffic to regional cloud storage providers near the client nodes. Engineers must audit existing configuration files and pipelines to refer to the new endpoint to avoid build failures.
### Observability

  - **(2021)** [kubernetes.io: Kubernetes 1.21: Metrics Stability hits GA](https://kubernetes.io/blog/2021/04/23/kubernetes-release-1.21-metrics-stability-ga) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='documentation'></span> — Curator Insight records the GA of Metrics Stability in 1.21. Live analysis in 2026 confirms this stabilization framework remains critical for maintaining backwards-compatible prometheus exporters without breaking monitoring dashboards.
### Operator Framework

  - **(2020)** [thenewstack.io: Kubernetes 1.20 Enhances the Operator Experience and Brings New Features to the Container Runtime](https://thenewstack.io/kubernetes-1-20-enhances-the-operator-experience-and-brings-new-features-to-the-container-runtime)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2020' data-pushed='' data-added='2020-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight highlights the operator and container runtime interface advancements in 1.20. Live engineering review in 2026 uses this context to study early attempts to standardize execution metrics for operational tooling.
### Scheduling

  - **(2022)** [kubernetes.io: Kubernetes 1.26: Pod Scheduling Readiness](https://kubernetes.io/blog/2022/12/26/pod-scheduling-readiness-alpha) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Explores the newly introduced Pod Scheduling Readiness feature in Kubernetes 1.26. This allows external controllers to declare scheduling gates on a pod, signaling the scheduler to ignore the resource until specific dependencies are resolved (e.g., custom network setups or resource pre-allocation). This significantly reduces scheduler queue overhead in dynamic, automated environments.
## Kubernetes Ecosystem

  - **(2026)** [**Announcing etcd v3.7.0**](https://kubernetes.io/blog/2026/07/08/announcing-etcd-3.7) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[DATA-STORE]</span> <span class='md-tag md-tag--primary'>[ETCD]</span> <span class='md-tag v2-tag-hidden' hidden>[RELEASE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — The release of etcd v3.7.0 marks a significant milestone for the foundational key-value store underpinning Kubernetes cluster state. Grounded analysis of the release details indicates advancements in performance and operational stability for high-scale environments. From a curator's perspective, staying current with etcd versions is critical to maintain consensus reliability and leverage upstream security enhancements within modern platform engineering architectures.
## Kubernetes Operators And Controllers

  - **(2026)** [oreonit.com: Kubernetes Version Support Calendar for EKS, GKE and AKS](https://www.oreonit.com/kubernetes-version-support-calendar-eks-gke-aks) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-24' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — End-of-standard-support and end-of-extended-support dates for each Kubernetes version on the three managed services.
  - [analyticsindiamag.com: Kubernetes v1.21 Released: Major Updates & Latest Features](https://analyticsindiamag.com/ai-trends/kubernetes-v1-21-released-major-updates-latest-features) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for analyticsindiamag.com: Kubernetes v1.21 Released: Major Updates & Latest Features covering Kubernetes Operators and Controllers in Kubernetes Releases (analyticsindiamag.com).
  - [inder-devops.medium.com: It’s Time to Migrate your Container Runtime, Kubernetes 1.24 is coming](https://inders-ai.medium.com/its-time-to-migrate-your-container-runtime-kubernetes-1-24-is-coming-f0c0b6b9bb90) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for inder-devops.medium.com: It’s Time to Migrate your Container Runtime, Kubernetes 1.24 is coming covering Kubernetes Operators and Controllers in Kubernetes Releases (inders-ai.medium.com).
  - [itnext.io: Unleashing the Power of Kubernetes 1.26: Exploring the New ValidatingAdmissionPolicy Feature with CEL](https://itnext.io/unleashing-the-power-of-kubernetes-1-26-56979ee667fd) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for itnext.io: Unleashing the Power of Kubernetes 1.26: Exploring the New ValidatingAdmissionPolicy Feature with CEL covering Kubernetes Operators and Controllers in Kubernetes Releases (itnext.io).
  - [levelup.gitconnected.com: Kubernetes Planternetes v1.28: Non-Graceful Node Shutdown Feature](https://levelup.gitconnected.com/kubernetes-planternetes-v1-28-non-graceful-node-shutdown-feature-8608d5073519) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for levelup.gitconnected.com: Kubernetes Planternetes v1.28: Non-Graceful Node Shutdown Feature covering Kubernetes Operators and Controllers in Kubernetes Releases (levelup.gitconnected.com).
## Etcd Releases

  - **(2026)** [Kubernetes v1.38 Sneak Peek](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Kubernetes v1.38 Release Team preview detailing breaking removals, CRI cgroup driver discovery, mandatory WebSockets, and key KEP graduations.
## Kubevirt Releases

  - **(2026)** [KubeVirt v1.10.0 Release Changelog](https://kubevirt.io//2026/changelog-v1.10.0.html) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official release notes for KubeVirt v1.10.0 featuring Beta promotion of IncrementalBackup, UtilityVolumes, and NetworkDevicesWithDRA, external VM snapshots, and rolling-upgrade fixes.
## Kubernetes Security

  - **(2022)** [kubernetes.io: PodSecurityPolicy: The Historical Context 🌟](https://kubernetes.io/blog/2022/08/23/podsecuritypolicy-the-historical-context) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical blog'></span> — A detailed post-mortem on PodSecurityPolicy (PSP) providing the architectural context behind its deprecation and eventual removal in v1.25. The publication details structural flaws in PSP's design, including complex API authorization models and the lack of a dry-run capability. This serves as critical foundational reading for security architects migrating clusters to modern Pod Security Standards (PSS) or third-party engines.
  - **(2022)** [macchaffee.com: The Fumbled Deprecation of PodSecurityPolicies](https://www.macchaffee.com/blog/2022/psp-deprecation) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='blog post'></span> — This architectural critique analyzes the friction caused by the rapid deprecation of PodSecurityPolicies (PSP). The author highlights gaps in transition paths and the operational challenges encountered by platform engineering teams moving legacy workloads to alternative admission controllers like Gatekeeper or Kyverno. It serves as an informative case study on upstream platform stewardship and API migration management.
## Cloud Integrations

  - **(2023)** [Private Access to the AWS Management Console is generally available](https://aws.amazon.com/about-aws/whats-new/2023/05/aws-management-console-private-access)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='' data-added='2023-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='product release'></span> — Details the general availability of Private Access to the AWS Management Console. This feature allows enterprise customers to limit console access to connections originating from specific network endpoints or VPCs, drastically reducing potential attack surfaces and ensuring secure administration paths.
## Kubernetes Networking

  - **(2022)** [kubernetes.io: Kubernetes v1.26: Advancements in Kubernetes Traffic Engineering](https://kubernetes.io/blog/2022/12/30/advancements-in-kubernetes-traffic-engineering) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Highlights advancements in Kubernetes Traffic Engineering during the 1.26 release lifecycle, focusing on Service Internal Traffic Policy and Topology Aware Routing. These adjustments allow clusters to minimize latency and cross-AZ data transfer fees by dynamically routing traffic closer to the requesting endpoint. Excellent resource for networking engineers designing large-scale cloud topologies.
## Kubernetes Orchestration

  - **(2022)** [kubernetes.io: Kubernetes 1.26: Job Tracking, to Support Massively Parallel Batch Workloads, Is Generally Available](https://kubernetes.io/blog/2022/12/29/scalable-job-tracking-ga) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Details the GA milestone of Scalable Job Tracking in Kubernetes 1.26. By offloading job tracking from querying all remaining pods to an optimized finalizer architecture, the API server can efficiently orchestrate massively parallel processing workloads. This enhancement dramatically lowers memory consumption and API server load in large-scale machine learning and batch-processing frameworks.
## Kubernetes Storage

  - **(2022)** [kubernetes.io: Kubernetes 1.26: Support for Passing Pod fsGroup to CSI Drivers At Mount Time](https://kubernetes.io/blog/2022/12/23/kubernetes-12-06-fsgroup-on-mount) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='technical feature'></span> — Details the Kubernetes 1.26 enhancement enabling Pod fsGroup parameters to be passed directly to CSI drivers during volume mounting operations. By delegating directory permissions and ownership shifts to the underlying storage provider rather than executing local chown recursions, this update dramatically speeds up pod boot times on massive datasets. This optimization represents a major advancement in storage management efficiency.
## Managed Kubernetes

  - **(2022)** [aws.amazon.com: Amazon EKS now supports Kubernetes 1.22](https://aws.amazon.com/blogs/containers/amazon-eks-now-supports-kubernetes-1-22)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2022-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='medium' data-type='article'></span> — Curator Insight covers EKS supporting Kubernetes 1.22. Live grounding in 2026 treats this as historical information; modern EKS runs vastly newer versions, but this article highlights EKS migration paths and deprecation management.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [CI/CD Kubernetes Plugins](./cicd-kubernetes-plugins.md) | [AI Agents & MCP](./ai-agents-mcp.md)

