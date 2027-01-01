---
type: curation-hub
okf_version: "0.3"
name: "Edge Computing"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 19
fresh_2025_2026_count: 12
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/edge-computing.md"
description: "Curated, AI-ranked Edge Computing resources for the 2027 Cloud Native architect: top-tier tools, guides and references (Cloud Providers (Hyperscalers))."
---
# Edge Computing

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Cloud%20Providers%20%28Hyperscalers%29" title="Explore all Cloud Providers (Hyperscalers) categories">Cloud Providers (Hyperscalers)</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>19</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>12</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/edge-computing/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Architectural Blueprint: Edge Computing (Core vs. Platform)

!!! info "Operating Model Boundary (Cloud Control Plane vs. Distributed Edge)"
    Operating distributed edge fleets at scale requires a clear boundary between **central zero-trust governance** and **distributed edge runtime enablement**. Unlike centralized hyperscaler regions, edge estates must survive intermittent or disconnected WAN links while maintaining strict fleet attestation and policy compliance. Separating the **Central Core Plane** from the **Edge Platform Plane** isolates signed supply-chain and identity foundations from staged over-the-air (OTA) runtime rollouts across hundreds or thousands of remote sites.

### Central Core Plane (Zero-Trust and Fleet Guardrails)

Establishes the centralized trust anchor, policy engine, and secure backhaul governing every remote edge node:

- **Fleet Identity and Attestation**: Workload identity with [SPIFFE and SPIRE](https://spiffe.io/docs/latest/spiffe-about/overview/), mutual TLS (mTLS), and hardware root-of-trust (TPM / Secure Boot).
- **Connectivity and Mesh**: Encrypted edge-to-cloud tunnels via [WireGuard](https://www.wireguard.com/), private backhaul, and zero-trust edge access via [Cloudflare One](https://developers.cloudflare.com/cloudflare-one/).
- **Policy and Supply Chain Compliance**: Declarative admission guardrails with [Open Policy Agent (OPA)](https://www.openpolicyagent.org/docs/latest/) and [Kyverno](https://kyverno.io/docs/introduction/), signed container images, and SBOM verification.

### Edge Platform Plane (Distributed Runtime and Enablement)

Delivers lightweight, resilient runtimes, fleet GitOps, and local AI inference capabilities across heterogeneous edge hardware:

- **Lightweight Edge Runtimes**: [K3s](https://docs.k3s.io/), [KubeEdge](https://kubeedge.io/docs/), [MicroShift](https://github.com/openshift/microshift), [Akri](https://docs.akri.sh/) for leaf-device discovery, and [WasmEdge](https://wasmedge.org/docs/) for ultra-low-footprint WebAssembly workloads.
- **Fleet GitOps and OTA Lifecycle**: Declarative fleet synchronization with [Argo CD](https://argo-cd.readthedocs.io/en/stable/), [Flux](https://fluxcd.io/flux/), and [Open Cluster Management (OCM)](https://open-cluster-management.io/docs/concepts/architecture/).
- **Store-and-Forward Observability**: Local telemetry buffering and aggregation via [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) and [Prometheus](https://prometheus.io/docs/introduction/overview/).
- **Edge AI and Local Inference**: Hardware-accelerated local inference with [NVIDIA Embedded and Jetson](https://developer.nvidia.com/embedded-computing), [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM), and [ONNX Runtime](https://onnxruntime.ai/docs/).

### Edge Workload Sites (Autonomous Local Execution)

Distributed retail/branch sites, industrial IoT factories, and telco 5G MEC nodes executing latency-sensitive applications locally. Because identity attestation, policy guardrails, and GitOps reconciliation are inherited from the Central Core and Edge Platform planes, site teams can deploy local applications that continue operating seamlessly even during WAN outages.

Ultimately, an enterprise edge architecture is not merely distributed hardware—it is the executable blueprint of a resilient, zero-trust fleet operating model.

| Dimension | Central Core Plane | Edge Platform Plane | Edge Workload Sites |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and attest fleets | Enable and orchestrate edge | Deliver low-latency local apps |
| **Core Scope** | SPIFFE/mTLS, Zero-Trust mesh, OPA/Kyverno, immutable OS | K3s/KubeEdge/Wasm, GitOps/OTA, OpenTelemetry, Edge AI | Retail/branch apps, Industrial IoT, 5G MEC workloads |
| **Ownership** | Security and Cloud Architecture | Edge Platform Engineering | Site / OT and Product Teams |
| **Change Cadence** | Low-frequency, signed releases | Scheduled staged OTA rollouts | Iterative local application updates |
| **Consumers** | Edge platforms and all remote sites | Edge workloads and OT teams | Local sensors, stores, and end users |

<center markdown="1">

[![Enterprise Edge Computing Architecture by Nubenetes comparing Central Core Plane, Edge Platform Plane, and Edge Workload Sites](/images/nubenetes_edge_computing_core_vs_platform.jpg)](https://kubeedge.io/docs/)

</center>

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://developer.nvidia.com/blog/frontier-reasoning-reaches-the-edge-how-to-deploy-and-optimize-models-on-nvidia-jetson" target="_blank" rel="noopener noreferrer">Frontier Reasoning Reaches the Edge: How to Deploy and Optimize Models on NVIDIA Jetson</a></div>
  <p class="v2-pick-card__desc">Curator Insight: Extending agentic multi-step reasoning to edge devices requires aggressive optimization to overcome strict memory and compute...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://huggingface.co/blog/webgpu-kernels" target="_blank" rel="noopener noreferrer">Introducing @huggingface/kernels: 200+ WebGPU Kernels for Local AI</a></div>
  <p class="v2-pick-card__desc">Hugging Face has launched a formidable repository of over 200 standalone WebGPU kernels to serve as a shared architectural foundation for the...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://developer.nvidia.com/blog/run-ai-models-for-edge-application-development-with-just-a-few-commands" target="_blank" rel="noopener noreferrer">Run AI Models for Edge Application Development with Just a Few Commands</a></div>
  <p class="v2-pick-card__desc">This NVIDIA engineering guide accelerates edge AI prototyping by utilizing TensorRT Edge-LLM on high-memory platforms like the 64GB Jetson Orin....</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## In-browser Inference

  - **(2026)** [**Introducing @huggingface/kernels: 200+ WebGPU Kernels for Local AI**](https://huggingface.co/blog/webgpu-kernels) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[IN-BROWSER-INFERENCE]</span> <span class='md-tag v2-tag-hidden' hidden>[KERNEL-OPTIMIZATION]</span> <span class='md-tag v2-tag-hidden' hidden>[WEBGPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Hugging Face has launched a formidable repository of over 200 standalone WebGPU kernels to serve as a shared architectural foundation for the WebAI ecosystem. By treating each kernel as an independently versioned software artifact with verifiable contracts and isolated shaders, the project eliminates the need for monolithic runtimes to manage low-level operations. This transparent decoupling massively accelerates the development of in-browser inference engines and local edge AI architectures.
## Artificial Intelligence

### Edge AI

  - **(2026)** [**TensorRT Edge-LLM Completes the MLPerf Edge Agentic Benchmark 6.4x Faster on Jetson AGX Thor**](https://developer.nvidia.com/blog/tensorrt-edge-llm-completes-the-mlperf-edge-agentic-benchmark-6-4x-faster-on-jetson-agx-thor) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[EDGE-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[MLPERF]</span> <span class='md-tag v2-tag-hidden' hidden>[TENSORRT]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Delivering robust, multi-turn AI agent capabilities to edge devices requires aggressive inference optimization to handle long-context conversational histories within strict power envelopes. NVIDIA TensorRT Edge-LLM demonstrated a 6.4x speedup over reference implementations in the MLPerf Inference v6.1 Edge Agentic benchmark by leveraging NVFP4 quantization and KV cache reuse on the Jetson AGX Thor. Furthermore, the integration of tree-based multi-token prediction (MTP) dramatically accelerated decoding throughput, solidifying this stack as a foundational pattern for embedded robotic reasoning.
### Embedded Systems

  - **(2026)** [**Run AI Models for Edge Application Development with Just a Few Commands**](https://developer.nvidia.com/blog/run-ai-models-for-edge-application-development-with-just-a-few-commands) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[AI-PLATFORM]</span> <span class='md-tag v2-tag-hidden' hidden>[EDGE-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[INFERENCE]</span> <span class='md-tag v2-tag-hidden' hidden>[TENSORRT]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — This NVIDIA engineering guide accelerates edge AI prototyping by utilizing TensorRT Edge-LLM on high-memory platforms like the 64GB Jetson Orin. It reduces the operational friction of compiling and serving quantized models at the edge by abstracting complex GPU memory management and engine building into a few declarative commands. For Cloud-Native platform teams, orchestrating these pre-optimized inference containers via Kubernetes (using the NVIDIA GPU Operator) ensures high-performance, localized agentic AI capabilities, though it inherently couples the architecture to a proprietary hardware and software stack.
## Edge AI

  - **(2026)** [Choosing QuePaxa, an unusual consensus algorithm](https://blog.cloudflare.com/choosing-quepaxa) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Why Cloudflare Research selected the QuePaxa consensus algorithm over Raft or Paxos to power Meerkat, its experimental global control-plane service.
  - **(2026)** [Enabling Real-Time AI for Scientific Instruments with GPU-Native Data Acquisition](https://developer.nvidia.com/blog/enabling-real-time-ai-for-scientific-instruments-with-gpu-native-data-acquisition) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical overview of NVIDIA DAQIRI for GPUDirect network packet ingestion, hardware reordering on ConnectX-7 NICs, and sub-5-microsecond real-time instrument inference.
  - **(2026)** [ExecuTorch-TensorRT: PyTorch Robot Policies at NVIDIA TensorRT Speed](https://pytorch.org/blog/executorch-tensorrt-pytorch-robot-policies-at-nvidia-tensorrt-speed) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Joint NVIDIA and Meta workflow combining Torch-TensorRT 2.15 and ExecuTorch 1.6 to compile and run 3B+ parameter robotics policies on edge Jetson hardware without loading PyTorch at runtime.
  - **(2026)** [NVIDIA Space Computing Platform Expands Computing in Orbit and Accelerates Geospatial Agents](https://developer.nvidia.com/blog/nvidia-space-computing-platform-expands-computing-in-orbit-and-accelerates-geospatial-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Full-stack orbital AI infrastructure combining space-qualified Vera Rubin NVL72 (Kyber Galaxy), Jetson onboard compute, and the open GeoNeMo geospatial agent toolkit.
## Hardware Acceleration

  - **(2026)** [**Frontier Reasoning Reaches the Edge: How to Deploy and Optimize Models on NVIDIA Jetson**](https://developer.nvidia.com/blog/frontier-reasoning-reaches-the-edge-how-to-deploy-and-optimize-models-on-nvidia-jetson) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[EDGE-AI]</span> <span class='md-tag v2-tag-hidden' hidden>[JETSON]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM-OPTIMIZATION]</span> <span class='md-tag v2-tag-hidden' hidden>[ROBOTICS]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — **Curator Insight**: Extending agentic multi-step reasoning to edge devices requires aggressive optimization to overcome strict memory and compute constraints. **Live Grounding**: This architectural deep-dive explores deployment strategies for large-scale reasoning models on the NVIDIA Jetson platform, highlighting techniques to maximize memory efficiency. By leveraging agent skills and specialized runtime optimizations, developers can deploy robust generative AI and Foundation Models directly into physical robotics and autonomous systems without relying on cloud connectivity.
## Edge Security

  - **(2026)** [A revisit of remote Spectre attacks on Cloudflare Workers](https://blog.cloudflare.com/revisiting-spectre-attacks-on-workers) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for A revisit of remote Spectre attacks on Cloudflare Workers covering Edge Security in Edge Computing (blog.cloudflare.com).
  - **(2026)** [Secure all your internal vibe-coded applications — in one click](https://blog.cloudflare.com/workers-protected-by-access) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Secure all your internal vibe-coded applications — in one click covering Edge Security in Edge Computing (blog.cloudflare.com).
## Edge Hardware

  - **(2026)** [How Meta Engineered Ultra-Narrow Batteries for AI Glasses](https://engineering.fb.com/2026/06/23/production-engineering/how-meta-built-ultra-narrow-batteries-for-ai-glasses-meta-tech-podcast) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for How Meta Engineered Ultra-Narrow Batteries for AI Glasses covering Edge Hardware in Edge Computing (engineering.fb.com).
## Webassembly

  - **(2026)** [How Wasmer used Codex to build Edge.js](https://openai.com/index/wasmer) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for How Wasmer used Codex to build Edge.js covering WebAssembly in Edge Computing (openai.com).
## Kubernetes Edge

### Architecture

  - **(2021)** [thenewstack.io: A New Kubernetes Edge Architecture](https://thenewstack.io/a-new-kubernetes-edge-architecture) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — An exploratory piece mapping out cutting-edge architectural patterns for multi-cluster edge configurations, comparing unified central control plane models with highly autonomous, decoupled local cluster patterns.
### Kubeedge

  - **(2021)** [opensource.com: Why KubeEdge is my favorite open source project of 2020 🌟](https://opensource.com/article/21/1/kubeedge)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — An open-source profile detailing KubeEdge. The article outlines how KubeEdge extends the standard Kubernetes control plane to remote systems, ensuring offline local node execution and MQTT-driven IoT connectivity.
### Microshift

  - **(2021)** [developers.redhat.com: Bring your Kubernetes workloads to the edge](https://developers.redhat.com/articles/2021/11/22/bring-your-kubernetes-workloads-edge) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — A guide on scaling down and adapting standard containerized workloads to small, resource-constrained edge computing environments. It outlines storage optimizations and minimized memory footprint topologies.
## Architecture

  - **(2022)** [Red Hat's approach to Edge Computing 🌟](https://www.redhat.com/en/solutions/edge-computing-approach) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span><span class='v2-item-meta' hidden data-year='2022' data-pushed='' data-added='2026-06-14' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='whitepaper'></span> — Analyzes Red Hat's edge computing framework using lightweight OpenShift single-node configurations and MicroShift. It details how the architecture addresses low-latency processing, disconnected operations, and remote automated lifecycle management. This framework enables enterprise microservices to deploy seamlessly from core data centers to resource-constrained IoT gateways.
## Monitoring

  - **(2021)** [redhat.com: Let’s monitor edge computing networks with RHEL!](https://www.redhat.com/en/blog/lets-monitor-edge-computing-networks-rhel) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — This Red Hat article focuses on implementing low-overhead system monitoring for Red Hat Enterprise Linux (RHEL) Edge nodes. It details collecting system state telemetry over thin, low-bandwidth connections.
## Standards

  - **(2021)** [thenewstack.io: Cloudian CTO: Kubernetes, Standardization Key to Edge](https://thenewstack.io/cloudian-cto-kubernetes-standardization-key-to-edge)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — An executive perspective from Cloudian highlighting Kubernetes standardization as the foundational component of modern edge architecture. It analyzes strategies to coordinate hybrid storage clusters safely across remote zones.
## Standard Reference

  - **(2021)** [cncf.io: Hosted Edge vs Cloud: the battle for latency and security 🌟](https://www.cncf.io/blog/2021/12/08/hosted-edge-vs-cloud-the-battle-for-latency-and-security)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2026-06-18' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and architectural reference for cncf.io: Hosted Edge vs Cloud: the battle for latency and security 🌟 in the Edge Computing ecosystem (cncf.io).

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [MLOps](./mlops.md)

