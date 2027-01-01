---
type: curation-hub
okf_version: "0.3"
name: "OpenShift Container Platform"
dimension: "The Container Stack"
resource_count: 76
fresh_2025_2026_count: 34
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/openshift.md"
description: "Top OpenShift resources for 2026, AI-ranked: Amazon Red Hat OpenShift, ARO and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# OpenShift Container Platform

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>76</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>34</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh">📐 2 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 76 Links ↓</a><a class="v2-intel-v1" href="/v1/openshift/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLXDBfnEd7RX8">Red Hat OpenShift 5 Guide</a> · <a href="https://www.youtube.com/playlist?list=PLU_tovQ-veEc">ARO with Hosted Control Planes (HCP)</a> · <a href="https://www.youtube.com/playlist?list=PLDbL5Dh24a5g">OpenShift 4.20 (Day 0 to Day 2)</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [OCP 5 (Latest)](ocp5.md) · [OCP 4](ocp4.md) · [OCP 3 (Legacy)](ocp3.md) · [OpenShift Pipelines](openshift-pipelines.md) · [VMware Exit & Virtualization](vmware-exit-virtualization.md) · [OpenShift AI (RHOAI)](enterprise-ai-platforms.md)

## Architectural Blueprint: Red Hat OpenShift 4.20 Data Plane Evolution (OVN-Kubernetes, Gateway API and Istio Ambient Mesh)

!!! info "From Legacy HAProxy Routes and Envoy Sidecars to a Converged, Sidecarless OpenShift Data Plane"
    In **[Red Hat OpenShift](https://www.redhat.com/en/technologies/cloud-computing/openshift) 4.20**, platform networking converges across three complementary layers: **[OVN-Kubernetes](https://ovn-kubernetes.io/)** (adding native BGP pod and User-Defined Network announcements, deterministic `EgressIP` / `EgressFirewall`, and multivendor **[OPI DPU](https://opiproject.org/)** hardware offload over Geneve), **[Kubernetes Gateway API v1](https://gateway-api.sigs.k8s.io/)** (tri-persona RBAC via `GatewayClass` → `Gateway` → `HTTPRoute` / `GRPCRoute` / `TLSRoute` paired with **[Kuadrant](https://docs.kuadrant.io/)** policy attachment and **[cert-manager](https://cert-manager.io/docs/)**), and **[Red Hat OpenShift Service Mesh 3.x](https://www.redhat.com/en/technologies/cloud-computing/openshift/service-mesh)** powered by sidecarless **[Istio Ambient Mesh](https://istio.io/latest/docs/ambient/overview/)** (per-node Rust **[`ztunnel`](https://istio.io/latest/docs/ambient/architecture/data-plane/)** at `~15 MB`/node over **[HBONE](https://istio.io/latest/docs/ambient/architecture/hbone/)** TCP `15008` plus on-demand Envoy **[Waypoint proxies](https://istio.io/latest/docs/ambient/usage/waypoint/)**).

### 3-Way OpenShift 4.20 Data Plane Comparison

| Capability or Dimension | Legacy OpenShift `Route` (`route.openshift.io`) | Kubernetes Gateway API (`gateway.networking.k8s.io`) | Istio Ambient Mesh (`OSSM 3.x`) |
| :--- | :--- | :--- | :--- |
| **Primary Traffic Scope** | **North-South Only**: External cluster edge ingress | **North-South and Cross-Namespace**: Ingress, egress, multi-cloud | **East-West and North-South**: Zero-trust pod/VM/AI mesh + ingress |
| **Proxy Data Plane Engine** | HAProxy managed by cluster Ingress Operator | Envoy proxies or cloud-native Gateways (**[AWS VPC Lattice](https://docs.aws.amazon.com/vpc-lattice/latest/ug/what-is-vpc-lattice.html)**, **[Azure AGC](https://learn.microsoft.com/en-us/azure/application-gateway/for-containers/overview)**, **[GKE Gateway](https://cloud.google.com/kubernetes-engine/docs/concepts/gateway-api)**) | **[`ztunnel`](https://istio.io/latest/docs/ambient/architecture/data-plane/)** (Rust L4 DaemonSet) + on-demand Envoy L7 **[Waypoints](https://istio.io/latest/docs/ambient/usage/waypoint/)** |
| **mTLS and Identity** | `edge`, `reencrypt`, `passthrough` (no pod-to-pod mTLS) | Listener TLS and backend validation via **[TLS / Backend TLS](https://gateway-api.sigs.k8s.io/guides/tls/)** | Automated full-mesh **[SPIFFE](https://spiffe.io/docs/latest/spiffe-about/overview/)** X.509 mTLS (`24h` cert rotation) |
| **Per-Pod Overhead and Restarts** | Negligible (central HAProxy router pods only) | Low (dedicated Envoy pods scaled per edge gateway) | **0 MB pod sidecars** (`~15 MB/node` L4); zero pod restarts on enrollment |
| **Persona RBAC Separation** | Monolithic host-bound `Route` in developer namespace | **Tri-Persona Separation**: Platform (`GatewayClass`) → Admin (`Gateway`) → Dev (`Route`) | Infra owns `ztunnel`; app teams bind `HTTPRoute` via **[Cross-Namespace `ReferenceGrant`](https://gateway-api.sigs.k8s.io/guides/multiple-ns/)** |
| **Advanced Workloads and Protocols** | HTTP/HTTPS/WebSockets; brittle HAProxy snippets | **[HTTP](https://gateway-api.sigs.k8s.io/guides/http-routing/)**, **[Canary Splits](https://gateway-api.sigs.k8s.io/guides/traffic-splitting/)**, **[gRPC (`vLLM`)](https://gateway-api.sigs.k8s.io/guides/grpc-routing/)** and `TLSRoute` (`KubeVirt`) | Full L7 policies via Waypoints + agentless **[KubeVirt](https://kubevirt.io/user-guide/)** VMs and streaming **[`vLLM`](https://docs.vllm.ai/en/latest/)** gRPC |

### Architectural Decision Guide: When to Adopt Istio Ambient vs. Alternatives

| Operational Scenario | Recommended Data Plane Choice | Engineering Rationale |
| :--- | :--- | :--- |
| **Brownfield Enterprise Microservices, Batch Jobs, Databases** | **Adopt Istio Ambient (`OSSM 3.x`)** | Namespace label (`istio.io/dataplane-mode=ambient`) enables immediate SPIFFE mTLS with zero YAML edits, zero pod restarts, and eliminates legacy Envoy sidecar `Job` exit deadlocks. |
| **Converged KubeVirt VMs, `vLLM` AI Inference, Single Node OpenShift (`SNO`)** | **Adopt Istio Ambient (`OSSM 3.x`)** | Agentless encryption across **[OVN-Kubernetes](https://docs.okd.io/latest/networking/ovn_kubernetes_network_provider/about-ovn-kubernetes.html)** Geneve tunnels, zero-copy L4 streaming for gRPC without L7 proxy buffering, and `~15 MB` edge footprint. |
| **Pure North-South API Ingress, Canaries and Multi-Cloud Parity** | **Standalone [Gateway API v1](https://gateway-api.sigs.k8s.io/)** | Delivers `90/10` weighted splits, header overrides, **[Kuadrant](https://docs.kuadrant.io/)** OIDC/rate-limits, and cross-cloud portability without East-West mesh operational scope. |
| **Hostile Untrusted Multi-Tenancy or Custom In-Pod `Wasm` Filters** | **Retain Legacy Sidecar Mesh** | When tenants on shared worker nodes cannot share a node-level `ztunnel` cryptographic trust boundary or require in-pod localhost `EnvoyFilter` / `Wasm` hooks. |
| **Secondary CNI Interfaces (`Multus`, `SR-IOV`, `DPDK`, `IPVLAN`)** | **OVN `NetworkPolicy` or App TLS** | Istio CNI intercepts primary `eth0` only; traffic traversing secondary telco interfaces bypasses `ztunnel` unencrypted and requires CNI or application TLS controls. |

<center markdown="1">

[![Red Hat OpenShift 4.20 Data Plane Evolution by Nubenetes showing OVN-Kubernetes CNI, Gateway API v1 and Sidecarless Istio Ambient Mesh](/images/nubenetes_openshift_420_data_plane_evolution.svg){: width="1600" height="1120" }](/images/nubenetes_openshift_420_data_plane_evolution.svg)

</center>

*Cross-Linked Hubs: **Reference Repo [`nubenetes/openshift-4-20-installation-day0-day2`](https://github.com/nubenetes/openshift-4-20-installation-day0-day2)** · [Unified FQDN and 6-Engine Ingress/Mesh Showdown](servicemesh.md#architectural-blueprint-unified-fqdn-the-dual-plane-boundary-trap-and-6-engine-ingress-and-service-mesh-showdown) · [Traefik Proxy v3 vs. Kubernetes Gateway API](kubernetes-networking.md#architectural-blueprint-traefik-proxy-v3-vs-kubernetes-gateway-api-on-red-hat-openshift-and-multi-cloud) · [Istio Service Mesh](istio.md) · [Kubernetes Security in 9 Layers](kubernetes-security.md#architectural-blueprint-kubernetes-security-in-9-layers-defense-in-depth).*

## Architectural Blueprint: Self-Hosted AI Software Factory on Kubernetes and OpenShift (Per-Epic Agent Sandboxes, OpenShell Egress Policy, Tekton and vLLM)

!!! info "100% In-Cluster AI Software Factory (`v1.1.0`) — Per-Epic Persistent Sandboxes, Shared PVC Memory, Default-Deny OpenShell Egress and Zero Agent GitHub Tokens"
    **[`ai-software-factory` v1.1.0](https://github.com/piomin/ai-software-factory)** (live **[showcase repository](https://github.com/piomin/ai-software-factory-showcase)**) turns GitHub issues, comments, and PR reviews into verified pull requests running entirely inside a **Kubernetes / [OpenShift](https://docs.openshift.com/)** cluster using **[Tekton Triggers](https://tekton.dev/docs/triggers/)**, **[OpenCode](https://opencode.ai/)** (or optional Claude Code), **[vLLM](https://docs.vllm.ai/en/latest/)** on GPU nodes, and **[OpenShell](https://docs.nvidia.com/openshell/about/overview)** sandboxes managed by the **[Agent Sandbox operator](https://github.com/kubernetes-sigs/agent-sandbox)**. Its `v1.1.0` architecture upgrades from ephemeral per-run sandboxes to **one persistent sandbox pod and shared `/sandbox` PVC per Epic issue** — keeping sessions, notes, and Maven/npm caches warm across retries and parallel sub-tasks while strictly isolating separate Epics.

<center markdown="1">

[![Self-Hosted AI Software Factory v1.1.0 on Kubernetes and OpenShift: Per-Epic Persistent Sandboxes, OpenShell Egress Policy, Tekton and vLLM by Nubenetes](/images/nubenetes_ai_software_factory_k8s_openshift_openshell_tekton_vllm.svg){: width="1600" height="1120" }](/images/nubenetes_ai_software_factory_k8s_openshift_openshell_tekton_vllm.svg)

</center>

### 1. Before (`v1.0`) vs. Now (`v1.1.0`) — Per-Epic Persistent Sandbox Evolution

| Capability | Before (`v1.0` Ephemeral Runs) | Now (`v1.1.0` Per-Epic Persistent Sandbox) |
| :--- | :--- | :--- |
| **Sandbox Scope** | Every pipeline run spawned a brand-new sandbox pod and destroyed it on exit | **One persistent sandbox pod per `requirements` Epic issue** shared by all its child task runs |
| **Agent Memory and Notes** | Sessions and task notes were discarded whenever a run timed out or finished | Stored on the Epic's **[PersistentVolumeClaim](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)** at `/sandbox` (`sessions/` + shared `notes/`) |
| **Build Dependency Cache** | Cold `Maven` / `npm` downloads on every single task run | Warm shared `cache/` directory on `/sandbox` cuts build/verify latency across retries and sub-tasks |
| **Cross-Epic Isolation** | Isolated per run | **Hard isolation per Epic** — separate sandbox pod and separate `ReadWriteOnce` PVC; nothing shared between Epics |
| **Idle Resource Control** | Pods exited immediately after each run | **Hourly scan `CronJob`** scales/stops idle sandboxes while keeping the Epic's PVC intact until Epic closure |

### 2. Four Event-Driven Tekton Pipelines and Security Gates

| Pipeline | Trigger Event | 7-Stage Flow and Automation Scope | Hard Trust Gate |
| :--- | :--- | :--- | :--- |
| **`issue-agent`** | `issues` / `opened` | `print-event → fetch-skills (OCI) → prepare → plan → agent → verify → publish` (posts plan comment, opens PR) | `author_association` in `OWNER` / `MEMBER` / `COLLABORATOR` or the factory GitHub App; skips `manual` / `requirements` labels |
| **`issue-comment-agent`** | Issue comment starting with `@ai` | Answers technical questions or plans, branches, implements, verifies, and opens a PR | Ignores bots, forks, and closed issues; human approval required for merge |
| **`pr-comment-agent`** | PR review or review comment | Reads full PR conversation, applies requested fixes to the PR branch, verifies, and replies | Same CEL `author_association` filter + Tekton `publish` holds the short-lived GitHub App token |
| **`requirements-agent`** | Hourly `requirements-scan` `CronJob` | Compares open `requirements` Epic issues against repo code and creates dependency-ordered task issues (**max 3 open**) | Paired with `agent-retry` and `pr-conflict-scan` CronJobs for resilient unattended orchestration |

### 3. OpenShell Sandbox Egress Policy (Default-Deny Boundary)

| Destination | Policy Decision | Operational Purpose |
| :--- | :--- | :--- |
| **Model on `vLLM` (`ns: ai`, GPU node)** | **ALLOWED** | Private in-cluster LLM inference with continuous batching — zero external LLM API traffic |
| **Maven Central** | **ALLOWED** | Read-only Java/Spring Boot library resolution into `/sandbox/cache` |
| **npm Registry (Read-Only)** | **ALLOWED** | Read-only frontend dependency resolution into `/sandbox/cache` |
| **GitHub (`api.github.com` / `git`)** | **BLOCKED** | Coding agent holds **zero GitHub token**; only Tekton's `publish` step pushes branches and opens PRs |
| **Everything Else (Internet / Internal Services)** | **BLOCKED** | Enforced on the network connection outside the agent config — even prompt-injected commands fail closed |

### 4. Placeholder-Only Manifests (Per-Epic PVC, OpenShell Egress and Tekton CEL Gate)

```yaml
# 1. Per-Epic persistent volume (separate PVC per Epic — zero cross-Epic sharing)
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: sandbox-epic-100
  namespace: openshell
  labels:
    app.kubernetes.io/part-of: ai-software-factory
    factory.example.com/epic-issue: "100"
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
---
# 2. Illustrative OpenShell default-deny egress allow-list (identical across sandboxes; GitHub omitted)
apiVersion: openshell.example.com/v1alpha1
kind: SandboxEgressPolicy
metadata:
  name: coding-agent-default-deny
  namespace: openshell
spec:
  defaultAction: deny
  allow:
    - host: vllm-service.ai.svc.cluster.local
      port: 8000
      protocol: http
    - host: repo.maven.apache.org
      port: 443
      protocol: https
      methods: ["GET", "HEAD"]
    - host: registry.npmjs.org
      port: 443
      protocol: https
      methods: ["GET", "HEAD"]
```

```yaml
# 3. Tekton EventListener CEL interceptor blocking forks, strangers, and unauthorized labels
apiVersion: triggers.tekton.dev/v1beta1
kind: EventListener
metadata:
  name: github-factory-listener
  namespace: agents
spec:
  triggers:
    - name: issue-opened-trigger
      interceptors:
        - ref:
            name: github
          params:
            - name: secretRef
              value:
                secretName: github-webhook-secret-placeholder
                secretKey: secretToken
            - name: eventTypes
              value: ["issues"]
        - ref:
            name: cel
          params:
            - name: filter
              value: >-
                body.action == 'opened' &&
                body.issue.state == 'open' &&
                body.sender.type != 'Bot' &&
                body.issue.author_association in ['OWNER', 'MEMBER', 'COLLABORATOR'] &&
                !body.issue.labels.exists(l, l.name in ['manual', 'requirements'])
```

*What to Notice (Production Pitfalls and Guardrails):*

1. **Public Repo Prompt Injection via Issue Triggers:** Never wire a webhook straight into an agent without HMAC validation and a strict CEL `author_association` allow-list (`OWNER`, `MEMBER`, `COLLABORATOR`) — otherwise any stranger opening an issue on a public repo can execute tasks on your GPU nodes.
2. **Cross-Epic State Bleed and Orphaned PVCs:** Sharing one giant PVC across unrelated Epics leaks context, notes, and conflicting branch artifacts between workstreams. Keep one PVC per Epic and automate PVC cleanup when the Epic closes.
3. **Unbounded Cache Bloat on Long-Lived Epics:** Persistent `Maven`/`npm` caches save minutes per run, but long-lived Epics with multiple dependency upgrades can fill small `ReadWriteOnce` volumes. Cap quotas and alert above `80%` PVC usage.
4. **Never Give the Coding Agent a GitHub Push Token:** Agent-level deny rules only match command prefixes. Enforce network-level **OpenShell** default-deny egress (`GitHub` blocked) and keep the short-lived **GitHub App** installation token strictly inside Tekton's `publish` step.
5. **GPU Starvation Without Concurrency Caps:** Running parallel coding agents against one GPU node saturates VRAM quickly. Combine **[vLLM](https://docs.vllm.ai/en/latest/)** continuous batching with a `ResourceQuota` on `ns: agents` and the max-3-open-tasks rule in `requirements-agent`.

### Official Documentation and Reference Repositories

- **[`piomin/ai-software-factory` (GitHub)](https://github.com/piomin/ai-software-factory)** — Self-hosted AI Software Factory (`v1.1.0`) source repository: Tekton pipelines, CronJobs, OpenShell policies, OCI skills, and sandbox operator wiring.
- **[`piomin/ai-software-factory-showcase` (GitHub)](https://github.com/piomin/ai-software-factory-showcase)** — Live multi-module Spring Boot + Vue 3 showcase repository demonstrating issue-to-PR delivery with `AGENTS.md` and `kubeconform` validation.
- **[NVIDIA OpenShell Overview](https://docs.nvidia.com/openshell/about/overview)** · **[Kubernetes Agent Sandbox (`kubernetes-sigs/agent-sandbox`)](https://github.com/kubernetes-sigs/agent-sandbox)** — Isolated sandbox pod lifecycle and network-enforced egress control.
- **[Tekton Documentation](https://tekton.dev/docs/)** · **[Tekton Triggers](https://tekton.dev/docs/triggers/)** — Kubernetes-native CI pipelines, HMAC verification, and CEL webhook interceptors.
- **[vLLM Documentation](https://docs.vllm.ai/en/latest/)** · **[OpenCode](https://opencode.ai/)** — High-throughput continuous-batching GPU inference and terminal coding agent runtime.
- **[Red Hat OpenShift Documentation](https://docs.openshift.com/)** · **[Kubernetes Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)** — Cluster platform, Routes, RBAC, and `ReadWriteOnce` PVC persistence.

*Cross-Linked Hubs:* [Post-Scrum Methodologies and AI Software Factories](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams) · [From Agile SDLC to ADLC](project-management-methodology.md#architectural-blueprint-from-agile-sdlc-to-agentic-development-lifecycle-adlc-the-5-level-progression-closed-loop-artifact-chain-and-risk-tiered-autonomy) · [AI Inference Serving and GPU Scheduling on Kubernetes](ai-eng-infra-cloud.md#architectural-blueprint-ai-inference-serving-and-gpu-scheduling-on-kubernetes) · [Human-in-the-Loop PR Review With GitHub Copilot CLI](git.md#architectural-blueprint-human-in-the-loop-pr-review-with-github-copilot-cli-agents-review-first-humans-verify-last) · [Red Hat OpenShift 4.20 Data Plane Evolution](openshift.md#architectural-blueprint-red-hat-openshift-420-data-plane-evolution-ovn-kubernetes-gateway-api-and-istio-ambient-mesh).

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.redhat.com/en/technologies/cloud-computing/openshift/aws" target="_blank" rel="noopener noreferrer">Amazon Red Hat OpenShift</a></div>
  <p class="v2-pick-card__desc">Production landing page for ROSA (Red Hat OpenShift on AWS), a fully-managed, jointly-supported Kubernetes service. Offloads platform...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.redhat.com/en/technologies/cloud-computing/openshift/azure" target="_blank" rel="noopener noreferrer">ARO</a></div>
  <p class="v2-pick-card__desc">Direct landing point for Azure Red Hat OpenShift (ARO). It details co-engineered support networks, integrated billing mechanics, and seamless...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://developers.redhat.com/developer-sandbox" target="_blank" rel="noopener noreferrer">Developer Sandbox</a></div>
  <p class="v2-pick-card__desc">Provides immediate, zero-cost developer access to an active, shared OpenShift cluster environment pre-populated with cloud-native tooling....</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://developers.redhat.com" target="_blank" rel="noopener noreferrer">developers.redhat.com 🌟</a></div>
  <p class="v2-pick-card__desc">Red Hat&#x27;s dedicated developer portal providing comprehensive access to tools, sandboxes, and cloud-native frameworks like Quarkus and Spring on...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.ibm.com/products/watsonx" target="_blank" rel="noopener noreferrer">IBM watsonx</a></div>
  <p class="v2-pick-card__desc">Curator Insight: Enterprise AI and data platform (watsonx.ai, watsonx.data, watsonx.governance) architected on Red Hat OpenShift. Live Grounding:...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF SANDBOX</span><span class="v2-pick-card__meta">⭐ 5.2k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/llm-d/llm-d" target="_blank" rel="noopener noreferrer">llm-d (Kubernetes-Native Distributed LLM Inference)</a></div>
  <p class="v2-pick-card__desc">Curator Insight: Co-engineered by Red Hat, Google, IBM, and NVIDIA, llm-d is a Kubernetes-native distributed LLM inference framework built on vLLM...</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Platform Engineering

### Managed Services

  - **(2026)** [==Amazon Red Hat OpenShift==](https://www.redhat.com/en/technologies/cloud-computing/openshift/aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Production landing page for ROSA (Red Hat OpenShift on AWS), a fully-managed, jointly-supported Kubernetes service. Offloads platform installation, control plane management, and upgrade logic to AWS and Red Hat. In 2026, it is a dominant architecture model for enterprises scaling workloads across hybrid AWS environments.
  - **(2026)** [==ARO==](https://www.redhat.com/en/technologies/cloud-computing/openshift/azure) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Direct landing point for Azure Red Hat OpenShift (ARO). It details co-engineered support networks, integrated billing mechanics, and seamless networking topologies with Azure virtual networks. Highly optimized for fast migration of enterprise Java and .NET workloads in 2026.
  - **(2026)** [**OpenShift on Google Cloud**](https://docs.cloud.google.com/compute/docs/containers) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Integration blueprints and managed architecture patterns for deploying Red Hat OpenShift on Google Cloud Platform. Merges Google Cloud's analytics, compute, and AI services with OpenShift's structured runtime platform. Highly relevant for enterprises operating unified hybrid GCP workloads.
  - **(2026)** [**Red Hat OpenShift on IBM Cloud**](https://www.ibm.com/products/openshift) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Architectural landing page for running Red Hat OpenShift as a managed service on IBM Cloud. Delivers bare-metal cluster deployments and extreme security compliance protocols. Frequently deployed in 2026 for mainframe migrations, WebSphere modernizations, and high-security financial applications.
  - **(2025)** [**docs.microsoft.com: JBoss deployment with Red Hat on Azure 🌟**](https://learn.microsoft.com/en-us/azure/developer/java/ee/jboss-eap-on-aro) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Vetted deployment patterns for running clustered JBoss Enterprise Application Platform (EAP) workloads directly on Azure Red Hat OpenShift (ARO). Explains state replication, database persistence, and network topology translation. It represents a vital migration playbook for enterprise Java EE workloads moving to cloud-native platforms.
### Architectural Insights

#### Red Hat Ecosystem

  - **(2026)** [==Red Hat's approach to Kubernetes 🌟==](https://www.redhat.com/en/solutions/kubernetes-approach) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Strategic whitepaper framing Red Hat's platform-centric philosophy towards Kubernetes, prioritizing automated host systems (RHCOS) and lifecycle operations via custom operators. Offers deep architectural reasoning for selecting unified platforms over highly fragmented DIY setups. Essential reading for system architects.
  - **(2025)** [==Portfolio Architecture WorkShops 🌟==](https://redhatdemocentral.gitlab.io/portfolio-architecture-workshops) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Comprehensive architectural workshops presenting verified blueprints for complex hybrid cloud systems, retail edge strategies, and AI/ML model deployment operations. It serves as a highly detailed blueprint catalog for modern enterprise architects.
  - **(2025)** [**gitlab.com: Portfolio Architecture Examples**](https://gitlab.com/redhatdemocentral/portfolio-architecture-examples) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Code repository hosting deployment configurations, GitOps profiles, and infrastructure-as-code scripts matching Red Hat's standardized portfolio architectures. Ideal for platform administrators looking to stand up robust multi-cloud environments rapidly.
  - **(2025)** [**Portfolio Architecture Tooling**](https://redhatdemocentral.gitlab.io/portfolio-architecture-tooling) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A technical toolset and mapping library designed to programmatically generate clean, unified, and compliant architectural diagrams for hybrid cloud deployments. Enables platform teams to model complex networking, storage, and cluster connections cleanly.
  - **(2020)** [schabell.org: Cloud-native development - A blueprint 🌟](https://www.schabell.org/2020/05/cloud-native-development-a-blueprint.html) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Architectural blueprints and patterns focusing on constructing container-native applications using modern microservices and API gateways. Written by a Red Hat technology evangelist. Extremely useful for understanding how early microservices evolved to cloud-native setups in 2026.
### Developer Experience

#### Red Hat Ecosystem (1)

  - **(2026)** [==Developer Sandbox==](https://developers.redhat.com/developer-sandbox) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Provides immediate, zero-cost developer access to an active, shared OpenShift cluster environment pre-populated with cloud-native tooling. Eliminates complex infrastructure bootstrapping for developers, letting them deploy containers instantly. In 2026, it is the standard starting sandbox for assessing OpenShift APIs.
  - **(2026)** [==developers.redhat.com 🌟==](https://developers.redhat.com) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Red Hat's dedicated developer portal providing comprehensive access to tools, sandboxes, and cloud-native frameworks like Quarkus and Spring on Kubernetes. It bridges the gap between raw cluster endpoints and developer workflows. In 2026, it serves as a cornerstone educational hub for enterprise software engineers.
### Resources and Ebooks

  - **(2020)** [==O’Reilly: Free ebook: **Kubernetes Operators: Automating the Container Orchestration Platform**==](https://www.redhat.com/en/resources/oreilly-kubernetes-operators-automation-ebook) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Definitive O'Reilly ebook on building custom Kubernetes Operators using Go, Ansible, and Helm SDKs. Walks through reconciling controllers, writing CRDs, and managing custom states. Live 2026 analysis indicates this text remains the absolute standard for engineering platform automation layers.
  - **(2025)** [**Kubernetes e-Books**](https://awesome-kubernetes.readthedocs.io/kubernetes) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Vast repository of free high-quality Kubernetes ebooks, configuration sheets, and security manuals curated by the open-source community. Covers container security hardening, network topology routing, and scale limits. Highly recommended for continuous self-guided study.
  - **(2018)** [Manning: **Openshift in action**](https://www.manning.com/books/openshift-in-action) 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Step-by-step Manning publication covering the legacy OpenShift 3 infrastructure model, focusing on Ansible deployments and local Docker engines. Since OpenShift 4 shifted entirely to an Operator-driven CoreOS model, the book is considered deprecated for modern cluster administration, but excellent for conceptual history.
### Community and Collaboration

#### Media and Streaming

  - **(2026)** [**OpenShift.tv**](https://www.redhat.com/en/livestreaming) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Curated video stream ecosystem featuring deep-dives, live installations, and architectural Q&As hosted by Red Hat engineers. It acts as a visual guide for engineers tackling complex network topologies, operator lifecycles, and cluster management with ACM (Advanced Cluster Management).
  - **(2026)** [twitch.tv/redhatopenshift](https://www.twitch.tv/redhatopenshift) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Interactive Twitch channel showing weekly live engineering sessions, cluster debugging, and community architecture discussions. Allows platform engineers to interact directly with Red Hat designers, offering a unique venue for informal, high-fidelity technical Q&A.
  - **(2026)** [**OpenShift Commons**](https://commons.openshift.org) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — OpenShift Commons acts as a central ecosystem accelerator, connecting partners, upstream developers, and enterprise end-users. It hosts targeted working groups on virtualization, AI integrations, and infrastructure automation, ensuring real-world operational feedback loops directly influence product engineering.
  - **(2026)** [twitter.com/openshift](https://x.com/openshift) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official social feed for Red Hat OpenShift announcements, real-time event updates, and community alerts. While lacking deep structural code, it provides immediate telemetry on the ecosystem's public releases, events, and security bulletins.
### Kubernetes Distributions

#### OKD Core Legacy

  - **(2018)** [blog.openshift.com: Installing OKD 3.10 on a Single Host 🌟](https://www.redhat.com/en/blog/installing-okd-3-10-on-a-single-host) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Archival tutorial explaining the setup of OKD version 3.10 on a single server. Because modern OKD 4 uses Fedora CoreOS (FCOS) and Operator-based installers, the manual playbooks and Docker engine guidelines described in this post are deprecated and of historical interest only.
  - **(2018)** [youtube.com: OpenShift Origin is now OKD. Installation of OKD 3.10 from start to finish](https://www.youtube.com/watch?v=ZkFIozGY0IA) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/ZkFIozGY0IA' data-yt-raw='https://www.youtube.com/watch?v=ZkFIozGY0IA' data-yt-short='0' data-yt-title='youtube.com: OpenShift Origin is now OKD. Installation of OKD 3.10 from start to finish'>▶ Watch</button> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Archival video guide covering OKD 3.10 deployment and initial cluster operations. Demonstrates legacy host preparation and manual setup steps. Obsolete in 2026, where OKD relies entirely on automated cluster-api bootstrapping via CoreOS.
  - **(2018)** [Install RedHat OKD 3.10 on your development box:](https://github.com/gshipley/installcentos) <span class='md-tag md-tag--info'>⭐ 418</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Community script repository designed to install CentOS-based OKD 3.10 on local workstations. These routines are entirely non-functional for modern platform operations in 2026, where local development is managed via OpenShift Local (CRC) or single-node (SNO) profiles.
#### Vsphere Deployments

  - **(2020)** [youtube: Deploy OpenShift 4 to vSphere using OpenShift's UPI](https://www.youtube.com/watch?v=DLB9m17aGus) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/DLB9m17aGus' data-yt-raw='https://www.youtube.com/watch?v=DLB9m17aGus' data-yt-short='0' data-yt-title='youtube: Deploy OpenShift 4 to vSphere using OpenShift&#x27;s UPI'>▶ Watch</button> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Video guide focusing on User-Provisioned Infrastructure (UPI) installations of OpenShift on VMware vSphere. UPI remains a viable option for heavily restricted networks requiring custom storage/network bindings, although modern Installer-Provisioned Infrastructure (IPI) has become the de-facto standard.
  - **(2019)** [blog.openshift.com: OpenShift 4.2 vSphere Install Quickstart](https://www.redhat.com/en/blog/openshift-4-2-vsphere-install-quickstart) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An early quickstart guide detailing the deployment of OpenShift 4.2 on VMware vSphere environments. Although the VMware integration remains a highly active enterprise deployment pattern, the technical versions and procedures listed here have been superseded by advanced, automated CPI/CSI integrations in 2026.
  - **(2019)** [blog.openshift.com: OpenShift 4.2 vsphere install with static IPs 🌟](https://www.redhat.com/en/blog/openshift-4-2-vsphere-install-with-static-ips) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Detailed technical guide for implementing VMware vSphere installations of OpenShift 4.2 utilizing static IP configurations. Because modern OpenShift 4 installers support robust automated network allocation, these legacy manual configuration workflows are obsolete.
  - **(2026)** [**OpenShift blog 🌟**](https://www.redhat.com/en/blog/channel/hybrid-cloud-infrastructure) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[VIRTUALIZATION]</span> — Official blog sharing product updates, strategies, and engineering insights on hybrid cloud infrastructures. It details native integrations, security baselines, and virtualization upgrades. Essential reading for platform architects designing multi-cluster, multi-cloud enterprise footprints in 2026.
  - **(2026)** [**try.openshift.com 🌟**](https://www.redhat.com/en/technologies/cloud-computing/openshift/try-it) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Unified gateway for trialing OpenShift deployments across public clouds, virtualization platforms, and local developer workstations (via OpenShift Local). Enables architects to evaluate operational complexity and developer tooling. Continually updated in 2026 to reflect the latest stable 4.x features.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [github.com/redhatdemocentral: OpenShift Container Platform Install Demo' 🌟](https://github.com/redhatdemocentral/ocp-install-demo) <span class='md-tag md-tag--info'>⭐ 81</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — A repository of scripts for quick deployment demonstrations of the OpenShift Container Platform. Useful for sandboxing and architecture demos. However, 2026 production automation pipelines strictly favor the official OpenShift Installer (IPI) commands directly.
    - **(2022)** [OpenShift Online](https://www.redhat.com/en/technologies/cloud-computing/openshift) 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Historically the first multi-tenant public cloud developer platform provided by Red Hat. In modern architectures, this service is fully deprecated and replaced by the modern Developer Sandbox and managed public cloud instances. Retained strictly for historical context.

### Security and Compliance

  - **(2026)** [**redhatgov.io**](https://redhatgov.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Specialized platform engineering portal with focused guides on locking down OpenShift infrastructure to meet strict military, intelligence, and federal government security benchmarks (DISA STIG, FIPS, NIST). A mandatory reference for architects building air-gapped, zero-trust container setups.
### Kubernetes Gitops and Packaging

  - **(2025)** [Red Hat Training & Certification Community](https://access.redhat.com/community/learn)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Red Hat's official training ecosystem community. It offers platform operators, architects, and developers verified learning pathways, course materials, and labs covering OpenShift administration and cloud-native practices.
### Ecosystem

  - **(2024)** [Red Hat Marketplace](https://marketplace.redhat.com/sunset) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Originally a portal dedicated to discovering, buying, and provisioning certified operators and third-party software on OpenShift. While the standalone portal has transitioned, the actual operational flow has been assimilated directly into the internal OpenShift OperatorHub interface.
### Legacy Sandboxes

  - **(2022)** [katacoda.com 🌟](https://www.katacoda.com) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Katacoda was a widely used interactive browser platform for practicing Kubernetes and container administration. The platform was officially terminated by O'Reilly in 2022. Platform engineers in 2026 utilize alternatives like Killercoda for sandbox exercises.
## AI Agents And MCP

### Cloud AI Platforms

#### Red Hat Openshift AI

  - **(2026)** [==Red Hat OpenShift AI (RHOAI)==](https://www.redhat.com/en/products/ai/openshift-ai) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> — Curator Insight: Enterprise Kubernetes-native AI and MLOps platform built on Red Hat OpenShift. Live Grounding: Unifies vLLM, llm-d, KServe, Kubeflow Pipelines, KubeRay, Kueue, and InstructLab into an operator-managed turnkey stack for hybrid cloud, sovereign cloud, and air-gapped on-premises GPU deployments.
  - **(2026)** [==llm-d (Kubernetes-Native Distributed LLM Inference)==](https://github.com/llm-d/llm-d) <span class='md-tag md-tag--info'>⭐ 5.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> — Curator Insight: Co-engineered by Red Hat, Google, IBM, and NVIDIA, llm-d is a Kubernetes-native distributed LLM inference framework built on vLLM and the Kubernetes Gateway API Inference Extension. Live Grounding: Delivers disaggregated prefill/decode serving, KV-cache-aware intelligent routing, and elastic multi-host GPU scaling on OpenShift AI and standard Kubernetes clusters.
  - **(2026)** [**OpenDataHub Operator**](https://github.com/opendatahub-io/opendatahub-operator) <span class='md-tag md-tag--info'>⭐ 110</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> — Curator Insight: Upstream open-source Kubernetes operator that powers Red Hat OpenShift AI (RHOAI). Live Grounding: Orchestrates the full lifecycle of enterprise AI/ML components on OpenShift and Kubernetes, including KServe model serving, vLLM inference runtimes, Data Science Pipelines, KubeRay distributed computing, Kueue quota scheduling, and TrustyAI observability.
  - **(2026)** [==IBM watsonx==](https://www.ibm.com/products/watsonx) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[AI]</span> — Curator Insight: Enterprise AI and data platform (watsonx.ai, watsonx.data, watsonx.governance) architected on Red Hat OpenShift. Live Grounding: Delivers hybrid-cloud portability, open-source Granite foundation models, agentic workflows, and automated EU AI Act and regulatory model risk compliance.
## AI

  - **(2026)** [==Red Hat OpenShift AI Official Documentation==](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[DOCUMENTATION]</span> — Official engineering and operations documentation for Red Hat OpenShift AI (RHOAI) self-managed deployments. Covers architectural topology, NVIDIA/AMD GPU operator prerequisites, OpenDataHub pipeline configurations, KServe model mesh serving, distributed Ray/Kueue training, and air-gapped sovereign cloud installation.
## Cloud Providers

### Openshift

  - **(2026)** [**InstructLab**](https://github.com/instructlab/instructlab) <span class='md-tag md-tag--info'>⭐ 1.4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-03-30'>🟢 2026-03</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> — Curator Insight: Open-source model alignment and synthetic data generation framework co-created by Red Hat and IBM Research and integrated natively into Red Hat OpenShift AI. Live Grounding: Enables enterprise teams to incrementally add domain knowledge and skills to open-source Granite and Llama foundation models using taxonomy-driven synthetic data generation.
### AWS

  - **(2020)** [openshift.com: Introducing Red Hat OpenShift Service on AWS](https://www.redhat.com/en/blog/introducing-red-hat-openshift-service-on-aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Seminal release article introducing ROSA (Red Hat OpenShift Service on AWS). Features direct API integration with AWS, fully managed lifecycle operations, unified billing, and robust hybrid connectivity.
  - **(2018)** [blog.openshift.com: AWS and red hat quickstart workshop](https://www.redhat.com/en/blog/aws-and-red-hat-quickstart-workshop) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Historical workshop manual detailing early CloudFormation blueprints for hosting OpenShift instances on AWS. Replaced entirely by contemporary ROSA (Red Hat OpenShift Service on AWS) implementations.
### Finops

  - **(2021)** [Red Hat OpenShift Dedicated price reduction: Price lowered by 75% on average, SLA improved to 99.95% 🌟](https://www.redhat.com/en/blog/red-hat-openshift-dedicated-price-reduction)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the significant 75% pricing reduction and SLA upgrade to 99.95% for OpenShift Dedicated. Analyzes cloud licensing cost implications and enterprise planning strategies for multi-cloud deployments.
## Infrastructure

### Artifact Repositories

  - **(2026)** [hub.docker.com/r/sonatype/nexus3/](https://hub.docker.com/r/sonatype/nexus3)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official Docker repository containing Sonatype Nexus Repository Manager 3. Essential for hosting private software artifacts, dependency proxy caches (npm, NuGet, Maven), and localized container registries in enterprise platforms.
### Container Registries

  - **(2026)** [DockerHub OpenShift](https://hub.docker.com/u/openshift)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Public Docker Hub repository hosting community-built images for OpenShift. While still containing useful base reference tools, current 2026 best practices dictate migrating critical dependencies to secure, enterprise-scanned registries.
### Kubernetes Distributions (1)

  - **(2026)** [OKD](https://okd.io) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — The community-backed, open-source upstream counterpart to Red Hat OpenShift. OKD integrates Kubernetes with core Linux container tools (like Fedora CoreOS) to offer a complete self-managing, multi-tenant container platform designed for declarative applications, CI/CD, and simplified enterprise operations.
### Enterprise Applications

  - **(2021)** [Atlassian Confluence6](https://github.com/nubenetes/confluence6-atlassian)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Open-source Dockerization template and configuration manifest designed for self-hosting Atlassian Confluence 6.x within containerized environments. Relies on legacy baseline system configurations, serving as an interesting historical pattern for monolithic application containerization before Helm charts and operators became standard.
## Performance Engineering

  - **(2025)** [**How Kruize Optimizes OpenShift Workloads**](https://developers.redhat.com/articles/2025/06/25/how-kruize-optimizes-openshift-workloads) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Technical review explaining how the Kruize Autotune project leverages prometheus metrics to autonomously profile and adjust microservices allocations on enterprise OpenShift clusters.
## Data and AI

  - **(2024)** [**Red Hat Build of Kueue**](https://docs.redhat.com/en/documentation/openshift_container_platform/4.21/html/ai_workloads/red-hat-build-of-kueue) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> — Focuses on Red Hat's enterprise integration of Kueue, a Kubernetes-native job queueing system designed to manage resource quotas, tenant isolation, and fair-share scheduling for high-performance AI/ML and batch workloads. Live Grounding confirms Kueue is crucial in 2026 for orchestrating GPU and CPU cluster resource allocation dynamically across large-scale enterprise clusters.
## Orchestration and Packaging

  - **(2024)** [**Accessing External Services Using Egress Router**](https://www.redhat.com/en/blog/accessing-external-services-using-egress-router) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Deep-dive into configuring Red Hat OpenShift Egress Router pods to map outbound traffic to dedicated public IPs. This facilitates firewalled external resources (like legacy DBs) to authorize connections from fluid Kubernetes pods securely.
## Openshift (1)

### Openshift 4 Deployment On Vmware Vsphere

  - [Deploying OpenShift 4.4 to VMware vSphere 7 🌟](https://www.redhat.com/en/blog/deploying-openshift-4.4-to-vmware-vsphere-7)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Deploying OpenShift 4.4 to VMware vSphere 7 🌟 covering OpenShift 4 deployment on VMWare vSphere in Openshift (redhat.com).
  - [reddit](https://www.reddit.com/r/openshift/comments/e1kw48/openshift_42_vsphere_install)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for reddit covering OpenShift 4 deployment on VMWare vSphere in Openshift (reddit.com).
### Openshift Egress

  - [dzone: OpenShift Egress Options](https://dzone.com/articles/openshift-egress-options)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for dzone: OpenShift Egress Options covering OpenShift Egress in Openshift (dzone.com).
  - [How to Enable Static Egress IP in OCP](https://www.redhat.com/en/blog/how-to-enable-static-egress-ip-in-ocp)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for How to Enable Static Egress IP in OCP covering OpenShift Egress in Openshift (redhat.com).
### Network Security Zones

  - [stackoverflow.com: Is that possible to deploy an openshift or kubernetes' in DMZ zone? 🌟](https://stackoverflow.com/questions/59518363/is-that-possible-to-deploy-an-openshift-or-kubernetes-in-dmz-zone)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for stackoverflow.com: Is that possible to deploy an openshift or kubernetes' in DMZ zone? 🌟 covering Network Security Zones in Openshift (stackoverflow.com).
### Openshift Network Model And Network Policy

  - [NetworkPolicies and Microsegmentation](https://www.redhat.com/en/blog/networkpolicies-and-microsegmentation) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for NetworkPolicies and Microsegmentation covering OpenShift Network Model and Network Policy in Openshift (redhat.com).
### Openshift On Public Cloud

  - [OpenShift Dedicated](https://www.redhat.com/en/technologies/cloud-computing/openshift/dedicated)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for OpenShift Dedicated covering OpenShift on Public Cloud in Openshift (redhat.com).
### Openshift Route And Openshift Ingress

  - [openshift.com: Kubernetes Ingress vs OpenShift Route](https://www.redhat.com/en/blog/kubernetes-ingress-vs-openshift-route)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for openshift.com: Kubernetes Ingress vs OpenShift Route covering OpenShift Route and OpenShift Ingress in Openshift (redhat.com).
### Security

  - [itnext.io: Adding security layers to your App on OpenShift — Part 1: Deployment and TLS Ingress 🌟](https://itnext.io/adding-security-layers-to-your-app-on-openshift-part-1-deployment-and-tls-ingress-9ef752835599) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — ### How is OpenShift Container Platform Secured?
### Security Context Constraints

  - [ref3](https://dzone.com/articles/understanding-openshift-security-context-constrain)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for ref3 covering Security Context Constraints in Openshift (dzone.com).
## Kubernetes and Openshift

### Networking

  - **(2022)** [Fully Automated Management of Egress IPs with the egressip-ipam-operator 🌟](https://www.redhat.com/en/blog/fully-automated-management-of-egress-ips-with-the-egressip-ipam-operator) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the egressip-ipam-operator, which automates and orchestrates the allocation of static Egress IPs for outbound Kubernetes traffic. Double-evidence synthesis shows this is critical for integrating cloud-native workloads with enterprise firewalls that require predictable IP whitelists.
  - **(2020)** [blog.openshift.com: Troubleshooting OpenShift network performance with a netperf DaemonSet](https://www.redhat.com/en/blog/troubleshooting-openshift-network-performance-with-a-netperf-daemonset) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — This resource outlines how to run a netperf DaemonSet on Red Hat OpenShift to measure network throughput and latency boundaries between nodes. Double-evidence synthesis highlights its long-term diagnostic utility, though 2026 platforms favor automated eBPF-based instrumentation (like Cilium) for real-time latency mapping.
  - **(2020)** [developers.redhat.com: Skupper.io: Let your services communicate across Kubernetes clusters](https://developers.redhat.com/blog/2020/01/01/skupper-io-let-your-services-communicate-across-kubernetes-clusters) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Skupper.io enables cross-cluster microservice communications through an application-level Virtual Application Network (VAN). Contrasting original claims of simple setups, live engineering consensus in 2026 demonstrates Skupper's high architectural value in enterprise hybrid clouds, routing traffic via AMQP without complex VPNs or firewall modifications.
  - **(2019)** [redhat.com: Network traffic control for containers in Red Hat OpenShift 🌟](https://www.redhat.com/en/blog/network-traffic-control-containers-red-hat-openshift) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines ingress/egress bandwidth shaping, container rate-limiting, and packet prioritization within OpenShift's SDN. Live grounding shows that while basic Linux TC limits apply, contemporary architectures utilize service meshes to execute complex L7 rate-limiting policies.
  - **(2019)** [Using sidecars to analyze and debug network traffic in OpenShift and Kubernetes pods](https://developers.redhat.com/blog/2019/02/27/sidecars-analyze-debug-network-traffic-kubernetes-pod) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This architectural guide demonstrates how to deploy sidecar containers utilizing tcpdump and Wireshark inside a pod's network namespace. Curator Insight highlights this as a primary debugging mechanism, while Live Grounding validates that injecting ephemeral debug containers via native Kubernetes primitives has become the 2026 standard, drastically reducing runtime overhead.
### Security (1)

  - **(2020)** [GitHub: redhat-cop OpenShift Toolkit Network Policy 🌟](https://github.com/redhat-cop/openshift-toolkit/tree/master/networkpolicy) <span class='md-tag md-tag--info'>⭐ 236</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Developed by the Red Hat Community of Practice, this repository provides highly standardized, reusable NetworkPolicy templates. While early implementations relied on basic IP blocks, live engineering practices in 2026 demand these profiles for enforcing zero-trust namespaces.
  - **(2018)** [OpenShift and Network Security Zones: Coexistence Approaches 🌟🌟🌟](https://www.redhat.com/en/blog/openshift-and-network-security-zones-coexistence-approaches) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> — This seminal architectural analysis details patterns for deploying OpenShift across physical and logical enterprise network security zones. Contrasts legacy perimeter firewall zoning models with flat cloud-native Software-Defined Networks (SDNs), providing proven coexistence topologies.
### Platform Engineering (1)

  - **(2021)** [blog.openshift.com: Advanced Network customizations for OpenShift Install](https://www.redhat.com/en/blog/advanced-network-customizations-for-openshift-install) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — A deep-dive engineering blueprint outlining custom network CIDR sizing, MTU size tuning, and DNS overrides during OpenShift core installations. Essential for platform architects designing multi-tenant clusters within stringent corporate networks.
### Resources

  - **(2020)** [Awesome Openshift 2](https://github.com/oscp/awesome-openshift3) <span class='md-tag md-tag--info'>⭐ 27</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC-BY-4.0</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A curated directory cataloging administration guides, tools, operators, and integration scripts specialized for Red Hat OpenShift 3.x cluster topologies.
## Software Engineering

### Base Images

  - **(2026)** [github.com/sclorg/](https://github.com/sclorg) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Alternative entry point for the SCLOrg software development group, driving standardization of the Source-to-Image (S2I) build methodology inside Red Hat container engines, abstracting Dockerfile creation for frontend and backend developers.
### Collaboration

  - **(2022)** [opensource.com: Why choose Rocket.Chat for your open source chat tool](https://opensource.com/article/22/1/rocketchat-data-privacy)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical review advocating for Rocket.Chat as a privacy-focused, scalable, open-source communication application. Provides design concepts for self-hosting chat infrastructure inside sandboxed container platforms.
## Architectural Foundations

  - **(2026)** [Rcarrata's blog](https://rcarrata.github.io) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Rcarrata's blog: Curated technical resource in Demos.
## Cloud Providers hyperscalers

  - **(2026)** [IBM Cloud Pak Playbook: cloudpak8s.io](https://www.ibm.com/products/cloud-paks) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — IBM Cloud Pak Playbook: cloudpak8s.io: Curated technical resource in IBM Cloud.
## Databases

  - **(2026)** [github.com/sclorg/mariadb-container](https://github.com/sclorg/mariadb-container) <span class='md-tag md-tag--info'>⭐ 34</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-13'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official SCLOrg MariaDB container image optimized specifically for Kubernetes platforms. Includes integrated security scripts, support for arbitrary non-root UID execution, and custom database initialization configurations.
## Career and Industry

### Newsfeeds

#### Subreddits

  - [reddit.com/r/openshift](https://www.reddit.com/r/openshift)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for reddit.com/r/openshift covering Subreddits in Newsfeeds (reddit.com).
  - [reddit.com/r/redhat](https://www.reddit.com/r/redhat)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for reddit.com/r/redhat covering Subreddits in Newsfeeds (reddit.com).
## CICD

  - **(2017)** [Get started with OpenShift Origin 3 and GitLab](https://about.gitlab.com/blog/get-started-with-openshift-origin-3-and-gitlab)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Historical tutorial tracking early integration patterns between GitLab CI/CD and OpenShift Origin 3. Demonstrates pipeline orchestration, runner allocation, and deployment tasks. Replaced by GitOps-driven pipelines in contemporary architectures.

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [Azure](./azure.md)

