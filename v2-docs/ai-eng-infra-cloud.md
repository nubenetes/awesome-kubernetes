---
type: curation-hub
okf_version: "0.3"
name: "Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3)"
dimension: "AI"
resource_count: 6
fresh_2025_2026_count: 6
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-infra-cloud.md"
description: "Curated, AI-ranked AI Engineering: Cloud & Kubernetes resources for the 2026 Cloud Native architect: top-tier tools, guides and references (AI)."
---
# Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3)

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ai-eng-infra-cloud/).

!!! info "Architectural Context"
    Detailed reference for Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3) in the context of AI.

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [1. Core AI & Models](ai-eng-core-stack.md) · [2. App Frameworks](ai-eng-app-frameworks.md) · [4. Evals & Observability](ai-eng-prod-evals.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [MLOps & GPU Scheduling](mlops.md)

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


## AI Agents And MCP

### Cloud AI Platforms

#### Amazon Bedrock And Sagemaker AI

  - **(2026)** [==AI on EKS (AWS Labs)==](https://github.com/awslabs/ai-on-eks) <span class='md-tag md-tag--info'>⭐ 228</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-f5d148c4" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 11 L 20 6 L 30 6 L 40 9 L 50 4" fill="none" stroke="url(#spark-grad-f5d148c4)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="4" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> — Curator Insight: Official AWS Labs infrastructure-as-code blueprints for running high-scale GenAI and ML workloads on Amazon EKS. Live Grounding: Provides production-tested Terraform and Argo CD templates for vLLM, Ray (KubeRay), Kueue, NVIDIA GPU/AWS Trainium/Inferentia scheduling, and hybrid integration with Amazon SageMaker HyperPod and Bedrock.
#### Azure AI Foundry

  - **(2026)** [==KAITO (Kubernetes AI Toolchain Operator)==](https://github.com/kaito-project/kaito) <span class='md-tag md-tag--info'>⭐ 1037</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-c91c41be" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 13 L 20 6 L 30 13 L 40 8 L 50 5" fill="none" stroke="url(#spark-grad-c91c41be)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> — Curator Insight: CNCF Sandbox operator originally created by Microsoft Azure that automates open-weight LLM/SLM inference and fine-tuning on Kubernetes. Live Grounding: Provisions right-sized GPU nodes automatically via Karpenter, serves models with vLLM using pre-built container images, and serves as the native bridge between Azure AI Foundry model catalogs and self-hosted AKS clusters.
## Curated References And Deployment Guides

  - **(2026)** [Docker GenAI and LLM Guides](https://www.docker.com/solutions/docker-for-ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Official Docker patterns for containerizing LLM stacks, local Model Runner workflows, and Compose agent templates.
  - **(2026)** [Kubernetes Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Official Kubernetes SIGs standard for LLM-aware routing, LoRA adapter selection, and KV-cache load balancing.
  - **(2026)** [LiteLLM Proxy Documentation](https://docs.litellm.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Unified OpenAI-compatible AI gateway supporting 100+ providers, budget limits, and fallbacks.
  - **(2026)** [vLLM Official Documentation](https://docs.vllm.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — High-throughput, memory-efficient LLM inference and serving engine for Kubernetes and GPU clusters.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md) | [AI Engineering: App Frameworks](./ai-eng-app-frameworks.md)

🔗 **See Also:** [AWS](./aws.md) | [Azure](./azure.md)

