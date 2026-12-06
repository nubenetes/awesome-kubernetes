# Edge Computing

Operating distributed edge fleets at scale requires a clear boundary between **central zero-trust governance** and **distributed edge runtime enablement**. Unlike centralized hyperscaler regions, edge estates must survive intermittent or disconnected WAN links while maintaining strict fleet attestation and policy compliance. Separating the **Central Core Plane** from the **Edge Platform Plane** isolates signed supply-chain and identity foundations from staged over-the-air (OTA) runtime rollouts across hundreds or thousands of remote sites.

**Central Core Plane (Zero-Trust and Fleet Guardrails)** — Establishes the centralized trust anchor, policy engine, and secure backhaul governing every remote edge node:

- **Fleet Identity and Attestation**: Workload identity with [SPIFFE and SPIRE](https://spiffe.io/docs/latest/spiffe-about/overview/), mutual TLS (mTLS), and hardware root-of-trust (TPM / Secure Boot).
- **Connectivity and Mesh**: Encrypted edge-to-cloud tunnels via [WireGuard](https://www.wireguard.com/), private backhaul, and zero-trust edge access via [Cloudflare One](https://developers.cloudflare.com/cloudflare-one/).
- **Policy and Supply Chain Compliance**: Declarative admission guardrails with [Open Policy Agent (OPA)](https://www.openpolicyagent.org/docs/latest/) and [Kyverno](https://kyverno.io/docs/introduction/), signed container images, and SBOM verification.

**Edge Platform Plane (Distributed Runtime and Enablement)** — Delivers lightweight, resilient runtimes, fleet GitOps, and local AI inference capabilities across heterogeneous edge hardware:

- **Lightweight Edge Runtimes**: [K3s](https://docs.k3s.io/), [KubeEdge](https://kubeedge.io/docs/), [MicroShift](https://github.com/openshift/microshift), [Akri](https://docs.akri.sh/) for leaf-device discovery, and [WasmEdge](https://wasmedge.org/docs/) for ultra-low-footprint WebAssembly workloads.
- **Fleet GitOps and OTA Lifecycle**: Declarative fleet synchronization with [Argo CD](https://argo-cd.readthedocs.io/en/stable/), [Flux](https://fluxcd.io/flux/), and [Open Cluster Management (OCM)](https://open-cluster-management.io/docs/concepts/architecture/).
- **Store-and-Forward Observability**: Local telemetry buffering and aggregation via [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/) and [Prometheus](https://prometheus.io/docs/introduction/overview/).
- **Edge AI and Local Inference**: Hardware-accelerated local inference with [NVIDIA Embedded and Jetson](https://developer.nvidia.com/embedded-computing), [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM), and [ONNX Runtime](https://onnxruntime.ai/docs/).

**Edge Workload Sites (Autonomous Local Execution)** — Distributed retail/branch sites, industrial IoT factories, and telco 5G MEC nodes executing latency-sensitive applications locally. Because identity attestation, policy guardrails, and GitOps reconciliation are inherited from the Central Core and Edge Platform planes, site teams can deploy local applications that continue operating seamlessly even during WAN outages.

Ultimately, an enterprise edge architecture is not merely distributed hardware—it is the executable blueprint of a resilient, zero-trust fleet operating model.

| Dimension | Central Core Plane | Edge Platform Plane | Edge Workload Sites |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and attest fleets | Enable and orchestrate edge | Deliver low-latency local apps |
| **Core Scope** | SPIFFE/mTLS, Zero-Trust mesh, OPA/Kyverno, immutable OS | K3s/KubeEdge/Wasm, GitOps/OTA, OpenTelemetry, Edge AI | Retail/branch apps, Industrial IoT, 5G MEC workloads |
| **Ownership** | Security and Cloud Architecture | Edge Platform Engineering | Site / OT and Product Teams |
| **Change Cadence** | Low-frequency, signed releases | Scheduled staged OTA rollouts | Iterative local application updates |
| **Consumers** | Edge platforms and all remote sites | Edge workloads and OT teams | Local sensors, stores, and end users |

<center markdown="1">

[![Enterprise Edge Computing Architecture by Nubenetes comparing Central Core Plane, Edge Platform Plane, and Edge Workload Sites](images/nubenetes_edge_computing_core_vs_platform.jpg)](https://kubeedge.io/docs/)

</center>

- [redhat.com: Let’s monitor edge computing networks with RHEL!](https://www.redhat.com/en/blog/lets-monitor-edge-computing-networks-rhel)
- [cloudflare.com: What Is Edge Computing?](https://www.cloudflare.com/learning/serverless/glossary/what-is-edge-computing) Edge computing optimizes internet devices and web applications by bringing computing closer to the source of the data. This minimizes the need for long distance communications between client and server, which reduces latency and bandwidth usage.
- [Red Hat's approach to Edge Computing 🌟](https://www.redhat.com/en/solutions/edge-computing-approach)
- [opensource.com: Why KubeEdge is my favorite open source project of 2020 🌟](https://opensource.com/article/21/1/kubeedge) KubeEdge is a workload framework for edge computing.
- [thenewstack.io: Cloudian CTO: Kubernetes, Standardization Key to Edge](https://thenewstack.io/cloudian-cto-kubernetes-standardization-key-to-edge)
- [cncf.io: Hosted Edge vs Cloud: the battle for latency and security 🌟](https://www.cncf.io/blog/2021/12/08/hosted-edge-vs-cloud-the-battle-for-latency-and-security)
- [==developers.redhat.com: Bring your Kubernetes workloads to the edge==](https://developers.redhat.com/articles/2021/11/22/bring-your-kubernetes-workloads-edge)
- [thenewstack.io: A New Kubernetes Edge Architecture](https://thenewstack.io/a-new-kubernetes-edge-architecture)
- [betterprogramming.pub: I Worked at Microsoft Cloud and Google Mobile for 3 Years — Here Are the Differences in Ecosystems](https://betterprogramming.pub/why-working-on-cloud-vs-mobile-edge-is-so-different-e32930f1c801) Why working on cloud vs. mobile (Edge) is so different?

## WebAssembly
  - **(2026)** [How Wasmer used Codex to build Edge.js](https://openai.com/index/wasmer) 🌟 - Wasmer engineers leverage OpenAI Codex to accelerate the deployment of Edge.js, a lightweight Node.js runtime for WebAssembly.

## Edge Hardware
  - **(2026)** [How Meta Engineered Ultra-Narrow Batteries for AI Glasses](https://engineering.fb.com/2026/06/23/production-engineering/how-meta-built-ultra-narrow-batteries-for-ai-glasses-meta-tech-podcast) 🌟 - Podcast episode exploring Meta's engineering achievements in developing 7mm steel-can batteries using die-cut stacked electrodes for smart wearables.

## Edge Security
  - **(2026)** [A revisit of remote Spectre attacks on Cloudflare Workers](https://blog.cloudflare.com/revisiting-spectre-attacks-on-workers) 🌟 - Cloudflare researchers demonstrate a remote Spectre attack in production and deploy in-process isolation defenses.
  - **(2026)** [Secure all your internal vibe-coded applications — in one click](https://blog.cloudflare.com/workers-protected-by-access) 🌟 - Cloudflare Access now attaches directly to Workers, propagating zero-trust authentication across all domains and previews.

## Edge AI
  - **(2026)** [Introducing @huggingface/kernels: 200+ WebGPU Kernels for Local AI](https://huggingface.co/blog/webgpu-kernels) 🌟 - A massive release of over 200 versioned WebGPU kernels designed to standardize and accelerate local in-browser AI inference.
  - **(2026)** [Run AI Models for Edge Application Development with Just a Few Commands](https://developer.nvidia.com/blog/run-ai-models-for-edge-application-development-with-just-a-few-commands) 🌟 - How to utilize TensorRT Edge-LLM and the DGX Spark 64GB platform to rapidly prototype and deploy AI models for edge embedded applications.
  - **(2026)** [TensorRT Edge-LLM Completes the MLPerf Edge Agentic Benchmark 6.4x Faster on Jetson AGX Thor](https://developer.nvidia.com/blog/tensorrt-edge-llm-completes-the-mlperf-edge-agentic-benchmark-6-4x-faster-on-jetson-agx-thor) 🌟 - NVIDIA demonstrates a 6.4x edge inference speedup for long-context conversational AI agents using NVFP4 quantization and KV cache reuse on Jetson AGX Thor.
  - **(2026)** [Frontier Reasoning Reaches the Edge: How to Deploy and Optimize Models on NVIDIA Jetson](https://developer.nvidia.com/blog/frontier-reasoning-reaches-the-edge-how-to-deploy-and-optimize-models-on-nvidia-jetson) 🌟 - Strategies for deploying and optimizing multi-step reasoning and agentic AI models on resource-constrained NVIDIA Jetson edge devices.
  - **(2026)** [NVIDIA Space Computing Platform Expands Computing in Orbit and Accelerates Geospatial Agents](https://developer.nvidia.com/blog/nvidia-space-computing-platform-expands-computing-in-orbit-and-accelerates-geospatial-agents) 🌟 - Full-stack orbital AI infrastructure combining space-qualified Vera Rubin NVL72 (Kyber Galaxy), Jetson onboard compute, and the open GeoNeMo geospatial agent toolkit.
  - **(2026)** [Enabling Real-Time AI for Scientific Instruments with GPU-Native Data Acquisition](https://developer.nvidia.com/blog/enabling-real-time-ai-for-scientific-instruments-with-gpu-native-data-acquisition) 🌟 - Technical overview of NVIDIA DAQIRI for GPUDirect network packet ingestion, hardware reordering on ConnectX-7 NICs, and sub-5-microsecond real-time instrument inference.
  - **(2026)** [ExecuTorch-TensorRT: PyTorch Robot Policies at NVIDIA TensorRT Speed](https://pytorch.org/blog/executorch-tensorrt-pytorch-robot-policies-at-nvidia-tensorrt-speed) 🌟 - Joint NVIDIA and Meta workflow combining Torch-TensorRT 2.15 and ExecuTorch 1.6 to compile and run 3B+ parameter robotics policies on edge Jetson hardware without loading PyTorch at runtime.

  - **(2026)** [Choosing QuePaxa, an unusual consensus algorithm](https://blog.cloudflare.com/choosing-quepaxa) 🌟 - Why Cloudflare Research selected the QuePaxa consensus algorithm over Raft or Paxos to power Meerkat, its experimental global control-plane service.
