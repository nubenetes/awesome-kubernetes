---
type: curation-hub
okf_version: "0.3"
name: "Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3)"
dimension: "AI"
resource_count: 53
fresh_2025_2026_count: 53
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-infra-cloud.md"
description: "Top AI Engineering: Cloud & Kubernetes resources for 2027, AI-ranked: AI on EKS (AWS Labs), LiteLLM v1.108.26 (LTS) and more — curated Cloud Native tools, guides."
search:
  boost: 2
---
# Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>53</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>53</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-ai-inference-serving-and-gpu-scheduling-on-kubernetes">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 53 Links ↓</a><a class="v2-intel-v1" href="/v1/ai-eng-infra-cloud/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [1. Core AI & Models](ai-eng-core-stack.md) · [2. App Frameworks](ai-eng-app-frameworks.md) · [4. Evals & Observability](ai-eng-prod-evals.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [MLOps & GPU Scheduling](mlops.md)

## Architectural Blueprint: AI Inference Serving and GPU Scheduling on Kubernetes

!!! info "Moving Beyond Round-Robin Inference: Model-Aware Routing, Kueue Quotas and Kubernetes DRA"
    Deploying open-weight LLMs on Kubernetes fails in production when treated like standard stateless REST containers. High-efficiency inference fleets unify four layers: **[Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/)** (`InferencePool` routing by KV-cache prefix &amp; live queue depth), **[vLLM](https://docs.vllm.ai/en/latest/)** / **[KServe](https://kserve.github.io/website/)** / `llm-d` engines with decoupled weights and `LeaderWorkerSet` multi-node orchestration, **[Kueue](https://kueue.sigs.k8s.io/docs/overview/)** fair-share GPU queueing, and **[Dynamic Resource Allocation (`DRA`)](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)** for structured VRAM, NVLink topology, and dynamic MIG slicing.

<center markdown="1">

[![AI Inference Serving and GPU Scheduling on Kubernetes by Nubenetes showing Gateway API Inference Extension, vLLM, KServe, llm-d, LeaderWorkerSet, Kueue and DRA](/images/nubenetes_k8s_ai_inference_gpu_serving.svg){: width="1600" height="1120" }](/images/nubenetes_k8s_ai_inference_gpu_serving.svg)

</center>

### Four-Layer Kubernetes AI Inference and Scheduling Stack

| Layer | Core Cloud Native Components | Operational Problem Solved |
| :--- | :--- | :--- |
| **1. Model-Aware Routing** | **[Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/)** (`InferencePool`, `EndpointPicker`) | Replaces blind round-robin HTTP balancing with **KV-cache prefix affinity**, LoRA-adapter awareness, and priority load shedding |
| **2. Inference Runtimes &amp; Multi-Node** | **[vLLM](https://docs.vllm.ai/en/latest/)** (`PagedAttention`) · **[KServe](https://kserve.github.io/website/)** · `llm-d` · `LeaderWorkerSet (LWS)` | Maximizes token throughput via continuous batching, disaggregated Prefill/Decode pools, and atomic multi-node tensor parallelism |
| **3. GPU Queueing &amp; Device Selection** | **[Kueue](https://kueue.sigs.k8s.io/docs/overview/)** + **[Kubernetes `DRA`](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)** (`DeviceClass`, `ResourceClaim`) | Stops multi-node Pending deadlocks via gang quotas &amp; upgrades rigid `nvidia.com/gpu` counts into topology/MIG-aware allocation |
| **4. GPU Observability &amp; FinOps** | `DCGM` metrics + `TTFT`, `TPOT`, `KV-Cache %` &amp; `KEDA` / `Karpenter` | Scales replicas on live waiting-queue &amp; KV-cache saturation and spins down idle GPU nodes in seconds |

### Production SLO Signals and Decision Matrix

- **Scale on `KV-Cache Usage` and `TTFT`/`TPOT`, Not CPU%**: Traditional CPU-based HPAs fail completely for LLMs. Autoscale prefill capacity when **Time To First Token (`TTFT`)** rises, and tune tensor parallelism / FP8 quantization when **Time Per Output Token (`TPOT`)** degrades.
- **Hybrid Golden Rule**: Route frontier reasoning models and unpredictable bursts through managed API gateways (`LiteLLM` → Bedrock / Vertex AI / Azure AI Foundry), and self-host predictable open-weight traffic on Kubernetes (`vLLM` + `KServe` + `DRA`) once sustained GPU utilization lowers unit token cost.

### Minimal Production Manifest: InferencePool and DRA ResourceClaimTemplate

```yaml
# 1. Gateway API Inference Extension: KV-cache & queue-depth aware model routing
apiVersion: inference.networking.x-k8s.io/v1alpha2
kind: InferencePool
metadata:
  name: llama-instruct-pool
spec:
  targetPortNumber: 8000
  selector:
    app: vllm-llama-instruct
  extensionRef:
    name: vllm-epp-picker
---
# 2. Kubernetes DRA: request structured GPU VRAM & MIG/NVLink topology instead of raw counts
apiVersion: resource.k8s.io/v1beta1
kind: ResourceClaimTemplate
metadata:
  name: llm-h100-claim
spec:
  spec:
    devices:
      requests:
        - name: gpu
          deviceClassName: gpu.nvidia.com
          selectors:
            - cel:
                expression: 'device.attributes["gpu.nvidia.com"].memory >= 80Gi'
```

*What to Notice:* The `InferencePool` Endpoint Picker (`EPP`) prevents thundering-herd prefill stalls by steering matching prompt prefixes to warm KV-caches, while **`DRA` (`ResourceClaimTemplate`)** expresses exact VRAM/topology constraints cleanly without hardcoding node-specific resource names.

### Official Documentation and References

- **[vLLM Documentation](https://docs.vllm.ai/en/latest/)** &amp; **[KServe Documentation](https://kserve.github.io/website/)** — PagedAttention continuous batching and Kubernetes-native model serving control plane.
- **[Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io/)** — Model-aware Kubernetes Gateway routing (`InferencePool` &amp; `InferenceObjective`).
- **[Kueue Overview](https://kueue.sigs.k8s.io/docs/overview/)** &amp; **[Kubernetes Dynamic Resource Allocation (`DRA`)](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)** — Job queueing, GPU borrowing, and next-generation structured hardware allocation.

*Cross-Linked Hubs: [Enterprise AI Platforms](enterprise-ai-platforms.md) · [AI Agents and MCP (AI Gateway and Zero-Trust)](ai-agents-mcp.md#architectural-blueprint-zero-trust-agentic-request-path-finops-and-autonomy-spectrum) · [Neoclouds and GPU AI Clouds](neoclouds.md) · [Agentic MLOps](mlops.md).*

## Cloud AI, Containers and Kubernetes Deployment (Pillar 3)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Cloud AI Control Planes: AWS vs GCP vs Azure](#cloud-ai-control-planes-aws-vs-gcp-vs-azure)
3. [Docker Best Practices for AI Workloads](#docker-best-practices-for-ai-workloads)
4. [Kubernetes Inference Serving and Gateway Routing](#kubernetes-inference-serving-and-gateway-routing)

### AI Engineering Pillar Navigation

<div class="eu-hub-grid" aria-label="AI Engineering Pillar Navigation">
  <a class="eu-hub-link" href="/ai-engineering/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🗺️</span>
        <span class="eu-hub-title">Overview and Chart</span>
        <span class="eu-hub-badge">2026 Skills & Market</span>
      </header>
      <p>Job benchmarks, 7-step roadmap and role matrix</p>
      <footer><span class="eu-hub-cta">Back to Hub →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-core-stack/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🧠</span>
        <span class="eu-hub-title">1. Core AI and Models</span>
        <span class="eu-hub-badge">Python · LLMs · PyTorch</span>
      </header>
      <p>Async Python, Frontier vs Open-Weight LLMs and LoRA</p>
      <footer><span class="eu-hub-cta">Explore Pillar →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-app-frameworks/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">⚙️</span>
        <span class="eu-hub-title">2. App Frameworks</span>
        <span class="eu-hub-badge">LangGraph · VecDB · SQL</span>
      </header>
      <p>Agent SDKs, FastAPI/TS streaming and hybrid search</p>
      <footer><span class="eu-hub-cta">Explore Pillar →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-prod-evals/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🚀</span>
        <span class="eu-hub-title">4. Evals and Obs</span>
        <span class="eu-hub-badge">Promptfoo · OTel · CI/CD</span>
      </header>
      <p>LLM-as-a-judge harnesses, tracing and FinOps</p>
      <footer><span class="eu-hub-cta">Explore Pillar →</span></footer>
    </article>
  </a>
</div>

### Cloud AI Control Planes: AWS vs GCP vs Azure

| Cloud Platform | Posting Share (2026) | Managed AI Control Plane | Kubernetes Hybrid Execution |
| :--- | :--- | :--- | :--- |
| **[Amazon Web Services (AWS)](https://aws.amazon.com/bedrock)** | **27.2%** | **Amazon Bedrock** + **Bedrock AgentCore** | **Amazon EKS** + **SageMaker HyperPod** + **[AWS Strands](https://github.com/strands-agents/harness-sdk)** |
| **[Google Cloud Platform (GCP)](https://cloud.google.com/vertex-ai)** | **16.6%** | **Vertex AI Model Garden** + **Vertex AI Agent Builder** | **GKE** + **[llm-d](https://github.com/llm-d/llm-d)** + **[Google ADK](https://github.com/google/adk-python)** |
| **[Microsoft Azure](https://ai.azure.com)** | **15.9%** | **Azure AI Foundry** + **Foundry Agent Service** | **AKS** + **[KAITO](https://github.com/kaito-project/kaito)** + **[Microsoft Agent Framework](https://github.com/microsoft/agent-framework)** |

See [Enterprise AI Platforms](/enterprise-ai-platforms/), [MLOps](/mlops/), and [Neoclouds and GPU AI Clouds](/neoclouds/) for full control-plane vs bare-metal GPU TCO analysis.

### Docker Best Practices for AI Workloads

Containerizing AI services (`11.5%`, [Docker for AI](https://www.docker.com/solutions/docker-for-ai)) requires multi-stage slim builds with `uv` lockfiles, decoupling multi-gigabyte model weights from application images, and signing containers (`cosign`).

### Kubernetes Inference Serving and Gateway Routing

When unit economics, privacy, or sovereignty require self-hosted models on **Kubernetes (`14.9%`)**, AI Engineers deploy **[vLLM](https://docs.vllm.ai)**, **[SGLang](https://github.com/sgl-project/sglang)**, **[llm-d](https://github.com/llm-d/llm-d)**, **[KServe](https://github.com/kserve/kserve)**, **[KAITO](https://github.com/kaito-project/kaito)**, **[AI on EKS](https://github.com/awslabs/ai-on-eks)**, **[Kubernetes Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io)**, and **[LiteLLM](https://docs.litellm.ai)** unified model gateways.

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 228 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/awslabs/ai-on-eks" target="_blank" rel="noopener noreferrer">AI on EKS (AWS Labs)</a></div>
  <p class="v2-pick-card__desc">Curator Insight: Official AWS Labs infrastructure-as-code blueprints for running high-scale GenAI and ML workloads on Amazon EKS. Live Grounding:...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">CNCF SANDBOX</span><span class="v2-pick-card__meta">⭐ 1k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kaito-project/kaito" target="_blank" rel="noopener noreferrer">KAITO (Kubernetes AI Toolchain Operator)</a></div>
  <p class="v2-pick-card__desc">Curator Insight: CNCF Sandbox operator originally created by Microsoft Azure that automates open-weight LLM/SLM inference and fine-tuning on...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 65k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/BerriAI/litellm/releases/tag/v1.108.26" target="_blank" rel="noopener noreferrer">LiteLLM v1.108.26 (LTS)</a></div>
  <p class="v2-pick-card__desc">Cosign-signed Long-Term Support (LTS) patch release of the LiteLLM AI Gateway fixing AWS Bedrock service tier billing, case-insensitive Bearer...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 40k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/sgl-project/sglang/releases/tag/v1.0.0" target="_blank" rel="noopener noreferrer">SGLang v1.0.0</a></div>
  <p class="v2-pick-card__desc">Landmark 1.0 production release of the high-performance LLM and multimodal inference framework featuring strict config validation, sgl-router...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [LiteLLM v1.108.26 (LTS)](https://github.com/BerriAI/litellm/releases/tag/v1.108.26) | De Facto Standard | 65k | 2026-12 | N/A | Cosign-signed Long-Term Support (LTS) patch release of the LiteLLM AI Gateway fixing AWS... |
    | [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0) | De Facto Standard | 40k | 2026-12 | Apache-2.0 | Landmark 1.0 production release of the high-performance LLM and multimodal inference... |
    | [SkyPilot v1.0.0.dev20261124](https://github.com/skypilot-org/skypilot/releases/tag/v1.0.0.dev20261124) | Enterprise-Stable | 11k | 2026-12 | Apache-2.0 | Development iteration incorporating cloud credential validator enhancements and distributed... |
    | [KAITO (Kubernetes AI Toolchain Operator)](https://github.com/kaito-project/kaito) | CNCF Sandbox | 1k | 2026-11 | Apache-2.0 | Curator Insight: CNCF Sandbox operator originally created by Microsoft Azure that automates... |
    | [AI on EKS (AWS Labs)](https://github.com/awslabs/ai-on-eks) | De Facto Standard | 228 | 2026-11 | Apache-2.0 | Curator Insight: Official AWS Labs infrastructure-as-code blueprints for running high-scale... |

<div id="curated-resources" class="v2-resources-start"></div>

## AI Inference Serving Engines And Optimization

  - **(2026)** [SGLang v1.0.0](https://github.com/sgl-project/sglang/releases/tag/v1.0.0) <span class='md-tag md-tag--info'>⭐ 40k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='39789' data-impact='3' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Landmark 1.0 production release of the high-performance LLM and multimodal inference framework featuring strict config validation, sgl-router integration, and an experimental Rust server.
  - **(2026)** [180B Parameters, 32GB of RAM: Pushing MoE Inference to the Limit with Transformers](https://huggingface.co/blog/moe-expert-streaming) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Streaming Mixture-of-Experts weights from SSD using a preallocated LRU slot pool in Hugging Face Transformers to run a 180B-parameter model on 32GB unified memory.
  - **(2026)** [Amazon Ergo 1.1T-A55B: new US Open Weights Leader... beating Thinky? — Latent Space](https://latent.space/p/ainews-amazon-ergo-1-1t-a55b-new-us-open-weights-leader-beating-thinky) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical analysis of Amazon Ergo-1.0 (1.1T/55B active MoE, 1M context), Hugging Face MXFP4/MXFP8 checkpoints, vLLM/SGLang recipes, and Bedrock Trainium3 inference.
  - **(2026)** [Hill-climbing Inkling 2 Mini inference on one RTX PRO 6000](https://huggingface.co/blog/inkling-2-mini-inference-hillclimb) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Methodical inference optimization playbook pushing Inkling 2 Mini to ~190 tok/s on a single 96 GB RTX PRO 6000 using bracketed controls, vLLM DSpark speculation, and strict acceptance gates.
  - **(2026)** [How NVIDIA NIM Tuning Delivers 2x Throughput for Open Models](https://developer.nvidia.com/blog/how-nvidia-nim-tuning-delivers-2x-throughput-for-open-models) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Deep-dive into NVIDIA's automated Nsight-guided agentic tuning loop for NIM serving profiles across Hopper and Blackwell GPUs, delivering up to 2x output-token throughput.
  - **(2026)** [How to Run NVIDIA Cosmos 3 on Local AI Devices Using Hugging Face Diffusers](https://developer.nvidia.com/blog/how-to-run-nvidia-cosmos-3-on-local-ai-devices-using-hugging-face-diffusers) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Guide to running the 16B NVIDIA Cosmos 3 Nano world model on 12 GB VRAM GPUs using FP8 checkpoints and Hugging Face Diffusers CPU group offloading.
  - **(2026)** [NVIDIA Vera Rubin NVL72 Leads Agentic Inference Performance on MLPerf Endpoints v1.0](https://developer.nvidia.com/blog/nvidia-vera-rubin-nvl72-leads-agentic-inference-performance-on-mlperf-endpoints-v1-0) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural and performance breakdown of multi-turn agentic AI serving on Vera Rubin NVL72 under MLPerf Endpoints v1.0 using prefix caching, state reuse, and NVIDIA Dynamo routing.
  - **(2026)** [Polymorphic Inference: self-tuning inference for open models](https://www.together.ai/blog/polymorphic-inference) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural blueprint for adaptive AI serving infrastructure that continuously retunes kernels, routing, and speculative decoding as model architectures and agentic traffic shift.
  - **(2026)** [Reducing Rollout Bottlenecks in Reinforcement Learning with NVIDIA Dynamo](https://developer.nvidia.com/blog/reducing-rollout-bottlenecks-in-reinforcement-learning-with-nvidia-dynamo) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Deep dive into using NVIDIA Dynamo's KV-aware routing, ModelExpress delta weight transfers, and fault recovery to accelerate RL post-training rollouts.
  - **(2026)** [Start and Restore GPU Workloads in Seconds with NVIDIA Snapshot](https://developer.nvidia.com/blog/start-and-restore-gpu-workloads-in-seconds-with-nvidia-snapshot) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Introduces NVIDIA Snapshot, an open-source DSX AI Factory component using CRIU and CUDA checkpointing to restore initialized LLM inference engines in seconds.
  - **(2026)** [vLLM Singapore Meetup: Faster Prefill, Agent-Written Kernels and the Road to Vera Rubin](https://pytorch.org/blog/vllm-singapore-meetup-faster-prefill-agent-written-kernels-and-the-road-to-vera-rubin) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical recap from Inferact, NVIDIA, and Alibaba Cloud covering pipeline parallelism for faster LLM prefill, agent-written GPU kernels, vLLM-Omni multimodal serving, and NVIDIA Vera Rubin readiness.
  - **(2026)** [When One GPU Isn't Enough: Serving GLM-5.3 Across Two NVIDIA DGX Stations with vLLM](https://developer.nvidia.com/blog/when-one-gpu-isnt-enough-serving-glm-5-3-across-two-nvidia-dgx-stations-with-vllm) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Production deployment recipe for serving the 753B-parameter NVFP4 GLM-5.3 MoE model across two RDMA-linked GB300 DGX Stations using vLLM tensor parallelism and KV-cache tuning.
  - **(2026)** [Your Experts Have Partners. There's HOPE for Keeping Them Together](https://huggingface.co/blog/amazon/higher-order-pruning-experts) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Amazon releases HOPE (Higher-Order Pruning of Experts), a second-order quadratic-programming pruning method that shrinks MoE models by 50% without retraining or vLLM/SGLang runtime changes.
## AI Agents And MCP

  - **(2026)** [==KAITO (Kubernetes AI Toolchain Operator)==](https://github.com/kaito-project/kaito) <span class='md-tag md-tag--info'>⭐ 1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-11' data-added='2026-11-05' data-stars='1037' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='sandbox' data-archived='0' data-level='advanced' data-type='software'></span> — Curator Insight: CNCF Sandbox operator originally created by Microsoft Azure that automates open-weight LLM/SLM inference and fine-tuning on Kubernetes. Live Grounding: Provisions right-sized GPU nodes automatically via Karpenter, serves models with vLLM using pre-built container images, and serves as the native bridge between Azure AI Foundry model catalogs and self-hosted AKS clusters.
  - **(2026)** [==AI on EKS (AWS Labs)==](https://github.com/awslabs/ai-on-eks) <span class='md-tag md-tag--info'>⭐ 228</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-03'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[MLOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[DRP-RESILIENCE]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-11' data-added='2026-11-05' data-stars='228' data-impact='5' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='advanced' data-type='software'></span> — Curator Insight: Official AWS Labs infrastructure-as-code blueprints for running high-scale GenAI and ML workloads on Amazon EKS. Live Grounding: Provides production-tested Terraform and Argo CD templates for vLLM, Ray (KubeRay), Kueue, NVIDIA GPU/AWS Trainium/Inferentia scheduling, and hybrid integration with Amazon SageMaker HyperPod and Bedrock.
## Curated References And Deployment Guides

  - **(2026)** [Building the Open Intelligence Layer: Quarterly Progress Across PyTorch Foundation Projects](https://pytorch.org/blog/building-the-open-intelligence-layer-quarterly-progress-across-pytorch-foundation-projects) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Q3 2026 engineering report detailing major runtime, serving, and checkpoint-loading upgrades across PyTorch 2.15, vLLM, Ray, Safetensors, Helion, and DeepSpeed.
  - **(2026)** [Cut self-hosted LLM cost and latency with the distributed KV caching agent skill](https://aws.amazon.com/blogs/machine-learning/cut-self-hosted-llm-cost-and-latency-with-the-distributed-kv-caching-agent-skill) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Eliminate redundant LLM prefill compute across GPU fleets using distributed KV caching on Amazon ElastiCache over EFA RDMA and an automated coding-agent skill.
  - **(2026)** [Docker GenAI and LLM Guides](https://www.docker.com/solutions/docker-for-ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Docker patterns for containerizing LLM stacks, local Model Runner workflows, and Compose agent templates.
  - **(2026)** [Hosting an open-source LLM: how to choose the right option](https://blog.ovhcloud.com/en/posts/open-source-llm-hosting-options) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural decision guide comparing on-demand inference APIs, serverless GPU containers, and managed Kubernetes for open-weight LLM workloads.
  - **(2026)** [How iFood Scales Coding Agents Across 15,000 Repositories](https://openai.com/business/customer-stories/ifood) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Production architecture for iFood's Remote Agents Platform executing isolated GPT-5.6 Luna coding tasks via REST API across 15,000+ repositories at $0.04 average inference cost.
  - **(2026)** [How to Validate an AI Factory Software Stack Ahead of Hardware Delivery](https://developer.nvidia.com/blog/how-to-validate-an-ai-factory-software-stack-ahead-of-hardware-delivery) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Walkthrough of using open-source NVIDIA Mokka on CPU Kubernetes clusters and NVIDIA DSX Air to validate GPU Operator, DRA drivers, NVLink topology, and Xid fault handling before hardware arrives.
  - **(2026)** [Introducing CoreWeave Physical AI Launchables: Run Workloads With One Command](https://wf.coreweave.com/blog/introducing-coreweave-physical-ai-launchables-run-workloads-with-one-command) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Catalog of pre-tested, single-command workload Templates for robotics and autonomous vehicle simulation, synthetic data, and closed-loop evaluation.
  - **(2026)** [Kubernetes Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Kubernetes SIGs standard for LLM-aware routing, LoRA adapter selection, and KV-cache load balancing.
  - **(2026)** [LiteLLM Proxy Documentation](https://docs.litellm.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Unified OpenAI-compatible AI gateway supporting 100+ providers, budget limits, and fallbacks.
  - **(2026)** [PyTorch Foundation Projects Featured in the Cloud Native AI Stack at KubeCon + CloudNativeCon North America 2026](https://pytorch.org/blog/pytorch-foundation-projects-featured-in-the-cloud-native-ai-stack-at-kubecon-cloudnativecon-north-america-2026) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural recap of how PyTorch, DeepSpeed, KubeRay, vLLM, and llm-d integrate with CNCF projects like graduated Kubeflow to power production Kubernetes AI training and agentic inference.
  - **(2026)** [Redact secrets from LLM prompts: inside Pookie's design](https://blog.ovhcloud.com/en/posts/redact-secrets-llm-proxy-design) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Deep architectural dive into OVHcloud's Pookie LLM redaction proxy covering keyed HMAC placeholders, key splitting, AEAD-bound Redis caching, and streaming re-hydration.
## Cloud AI Hardware And Silicon Infrastructure

  - **(2026)** [First-Ever Measured Vera Rubin NVL72 Silicon Performance Stats](https://wf.coreweave.com/blog/nvidia-vera-rubin-nvl72-on-coreweave-10x-more-tokens-per-megawatt-than-blackwell) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Live silicon benchmarks showing NVIDIA Vera Rubin NVL72 delivering 10x tokens-per-second per megawatt over GB200 NVL72 on DeepSeek R1.
  - **(2026)** [Five Ways NVIDIA Co-Design Maximizes the Value of Every Byte in the AI Factory](https://developer.nvidia.com/blog/five-ways-nvidia-co-design-maximizes-the-value-of-every-byte-in-the-ai-factory) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Breaks down five hardware-software co-design strategies—NVFP4, Wide-EP, NVIDIA Dynamo, Vera CPU memory, and CMX storage—to eliminate wasted HBM and KV-cache recomputation in AI factories.
  - **(2026)** [How Google Cloud Uses AI to Diagnose and Repair Hardware Faster](https://cloud.google.com/blog/topics/ai-infrastructure/how-google-cloud-uses-ai-to-diagnose-and-repair-hardware-faster) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural deep dive into HardwareDx, Google's NeurIPS 2026 GNN and LLM diagnostic system for isolating faults across TPU and NVIDIA GPU fleets.
  - **(2026)** [Introducing NVIDIA HGX B300 on the Essential Cloud for AI](https://wf.coreweave.com/blog/engineered-for-agentic-ai-nvidia-hgx-b300-on-coreweave-cloud) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — General availability and inference benchmarks of NVIDIA HGX B300 clusters engineered for long-context agentic AI workloads.
  - **(2026)** [Manage Liquid-Cooled AI Factories with NVIDIA Mission Control](https://developer.nvidia.com/blog/manage-liquid-cooled-ai-factories-with-nvidia-mission-control) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural guide to unifying IT cluster management and OT building management systems with NVIDIA Mission Control for liquid-cooled rack-scale AI infrastructure.
  - **(2026)** [Matt Garman: AWS desplegará dos millones de GPU NVIDIA y acelera la inferencia con Trainium3SR](https://www.datacentermarket.es/inteligencia-artificial/matt-garman-aws-desplegara-dos-millones-de-gpu-nvidia-y-acelera-la-inferencia-con-trainium3sr) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Resumen de la keynote de Matt Garman en AWS re:Invent 2026 centrada en la infraestructura de silicio para IA agéntica: despliegue de dos millones de GPUs NVIDIA, arquitectura híbrida Trainium3SR con chip SRAM para decodificación rápida, hoja de ruta de Trainium4, Graviton5 y Nitro v7.
  - **(2026)** [NVIDIA Vera Rubin NVL72 Achieves up to 2x Blackwell Ultra Performance in MLPerf Training v6.1](https://developer.nvidia.com/blog/nvidia-vera-rubin-nvl72-achieves-up-to-2x-blackwell-ultra-performance-in-mlperf-training-v6-1) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Benchmark analysis of the rack-scale NVIDIA Vera Rubin NVL72 platform debuting in MLPerf Training v6.1 across large-scale LLM pre-training, post-training, and recommender workloads.
  - **(2026)** [Run Low-Latency Quantum Workloads on NVIDIA Groq 3 LPX](https://developer.nvidia.com/blog/run-low-latency-quantum-workloads-on-nvidia-groq-3-lpx) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Benchmarking deterministic microsecond quantum error correction decoding on 256-LPU NVIDIA Groq 3 LPX racks using TCBP+UF and Correlated X+Z Relay-BP decoders.
## Kubernetes Inference Serving And Gateway Routing

  - **(2026)** [LiteLLM v1.108.26 (LTS)](https://github.com/BerriAI/litellm/releases/tag/v1.108.26) <span class='md-tag md-tag--info'>⭐ 65k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='65036' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Cosign-signed Long-Term Support (LTS) patch release of the LiteLLM AI Gateway fixing AWS Bedrock service tier billing, case-insensitive Bearer auth, and Vertex function-call streaming.
  - **(2026)** [Introducing Amazon SageMaker HyperPod Global Inference Gateway: One endpoint across Regions and clusters](https://aws.amazon.com/blogs/machine-learning/introducing-amazon-sagemaker-hyperpod-global-inference-gateway-one-endpoint-across-regions-and-clusters) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Route LLM inference traffic across multiple HyperPod clusters and AWS Regions via a single managed endpoint with automatic failover, SigV4 auth, and PrivateLink.
  - **(2026)** [Tensormesh Platform Achieves Red Hat OpenShift Certification for Distributed KV-Cache Reuse](https://www.redhat.com/en/blog/optimizing-enterprise-ai-inference-tensormesh-platform-achieves-red-hat-openshift-certification) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Red Hat OpenShift certification for Tensormesh Platform, a Kubernetes-native distributed KV-cache reuse layer (built on LMCache) for LLM inference optimization.
## GPU Kernels And AI Compilers

  - **(2026)** [Co-Designing Sparse Attention for Efficient Long-Context Inference](https://developer.nvidia.com/blog/co-designing-sparse-attention-for-efficient-long-context-inference) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Hardware-software co-design guide optimizing sparse attention indexers, Top-k selection, and block-level core attention kernels on NVIDIA GPUs for 100k+ token agentic workloads.
  - **(2026)** [How to Optimize NVFP4 Attention on NVIDIA RTX Blackwell Through Register Recycling](https://developer.nvidia.com/blog/how-to-optimize-nvfp4-attention-on-nvidia-rtx-blackwell-through-register-recycling) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Low-level SM120 kernel optimization splitting SageAttention3 score tiles to overlap QK and PV work via register recycling, upstreamed to FlashInfer.
  - **(2026)** [How We Built TLX: A Hardware-Native GPU Compiler for Production ML at Scale](https://engineering.fb.com/2026/11/10/open-source/tlx-a-hardware-native-gpu-compiler-for-production-ml) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Meta's open-source Triton Low-Level Extensions (TLX) add explicit warp-group orchestration, TMA/TMEM access, and cluster control to Triton for NVIDIA Hopper/Blackwell and AMD GPUs.
  - **(2026)** [Last year we built megakernels. This year we deleted them: The road to Together Compiler](https://www.together.ai/blog/road-to-together-compiler) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Systems engineering retrospective explaining why hand-written GPU megakernels were replaced by CUDA Graphs, PDL, and agent-driven continual compilation (TKCC).
  - **(2026)** [NVIDIA CUDA 13.5 Brings NVIDIA Vera Rubin GA Support](https://developer.nvidia.com/blog/nvidia-cuda-13-5-brings-nvidia-vera-rubin-ga-support) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Release overview of CUDA Toolkit 13.5 introducing general availability support for NVIDIA Vera Rubin GPUs, granular SM locality partitioning, MPS v3 weighted timeslicing, and CUDA Tile NVLink multicast.
  - **(2026)** [Together Compiler: Continual Compilation for AI inference](https://www.together.ai/blog/together-compiler-continual-compilation-for-ai-inference) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architecture of Together Compiler (TKCC), a continual agentic optimization loop with a Tiered Persistent Engine that hot-reloads LLM forward passes in production.
## Cloud AI Storage And Data Caching

  - **(2026)** [AI training and KV Cache inference on GKE with Managed Lustre](https://cloud.google.com/blog/products/containers-kubernetes/ai-training-and-kv-cache-inference-on-gke-with-managed-lustre) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Kubernetes AI infrastructure deep dive on eliminating GPU/TPU I/O stalls using Google Cloud Managed Lustre CSI for burst checkpointing and shared KV-cache offloading.
  - **(2026)** [Introducing Together Storage Accelerator: fast, free data caching for your GPU cluster](https://www.together.ai/blog/introducing-together-storage-accelerator) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Distributed NVMe peer-mesh caching layer (ASTRA) for S3 and Hugging Face Hub objects on Together GPU Clusters delivering up to 20x faster warm reads.
  - **(2026)** [Scaling Data Processing for Agentic Workloads with NVIDIA Reference Architecture](https://developer.nvidia.com/blog/scaling-data-processing-for-agentic-workloads-with-nvidia-reference-architecture) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Reference architecture unifying compute and shared storage traffic onto high-speed scale-out networks to eliminate GPU I/O starvation in enterprise agentic workloads.
## AI Infrastructure Control Planes And Workload Governance

  - **(2026)** [Control Room: A central system to track and stop model workloads across our research infrastructure](https://openai.com/index/control-room) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural deep dive into OpenAI's out-of-band, fail-closed control plane that tracks distributed research inference workloads and halts unsafe or misaligned jobs within 35 seconds.
  - **(2026)** [Sandboxes, secure inference, and keeping agents from going rogue](https://stackoverflow.blog/2026/11/27/sandboxes-secure-inference-and-rogue-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Two-part technical podcast with Daytona and Blackbox AI covering sub-second multi-OS agent sandboxes, massive RL post-training concurrency, and end-to-end encrypted LLM inference.
## Cloud AI Control Planes AWS Vs GCP Vs Azure

  - **(2026)** [SkyPilot v1.0.0.dev20261124](https://github.com/skypilot-org/skypilot/releases/tag/v1.0.0.dev20261124) <span class='md-tag md-tag--info'>⭐ 11k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='10968' data-impact='3' data-lic='Apache-2.0' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Development iteration incorporating cloud credential validator enhancements and distributed logging cleanups.
  - **(2026)** [Serve open models in production with Foundry Managed Compute](https://devblogs.microsoft.com/foundry/managed-compute-ga) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — General availability announcement and deployment walkthrough for serving 150+ open-weight Hugging Face models and custom LoRA weights on dedicated NVIDIA and AMD GPUs in Microsoft Foundry.
## Kubernetes GPU Cluster Lifecycle And Operations

  - **(2026)** [Configure, Certify, and Operate Kubernetes GPU Clusters with NVIDIA DSX OS](https://developer.nvidia.com/blog/configure-certify-and-operate-kubernetes-gpu-clusters-with-nvidia-dsx-os) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Outlines the open-source NVIDIA DSX OS closed-loop GPU cluster lifecycle combining AICR for version-locked configuration, NVCRE for workload certification, and NVSentinel for fault remediation.
## Kubernetes Training Orchestration And Slurm

  - **(2026)** [Why SUNK Redefines the AI Research Cluster for Production-Grade Training](https://wf.coreweave.com/blog/why-sunk-redefines-the-ai-research-cluster-for-production-grade-training) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Architectural deep dive into CoreWeave SUNK (Slurm on Kubernetes), unifying Slurm scheduling with K8s operators, guided self-service, and straggler detection.
## Serverless Inference Apis And Benchmarks

  - **(2026)** [StepFun Step 5 API on Together AI: Pricing, Context Window & Code](https://www.together.ai/blog/step-5-api) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Serverless API guide and empirical caching/cost benchmark for StepFun Step 5 (`stepfun-ai/Step-5`, 1M context window) on Together AI.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [Forward Deployed Engineering (FDE)](./forward-deployed-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md)

🔗 **See Also:** [AWS](./aws.md) | [Azure](./azure.md)

