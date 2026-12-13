---
type: curation-hub
okf_version: "0.3"
name: "Core AI, Python and Foundation Models Stack (AI Engineering Pillar 1)"
dimension: "AI"
resource_count: 15
fresh_2025_2026_count: 15
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-core-stack.md"
description: "Top AI Engineering: Core AI & Models resources for 2026, AI-ranked: Hugging Face LLM Course, LLMs-from-scratch and more — curated Cloud Native tools, guides and."
---
# Core AI, Python and Foundation Models Stack (AI Engineering Pillar 1)

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ai-eng-core-stack/).

!!! info "Architectural Context"
    Detailed reference for Core AI, Python and Foundation Models Stack (AI Engineering Pillar 1) in the context of AI.

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [2. App Frameworks](ai-eng-app-frameworks.md) · [3. Cloud, Docker & K8s](ai-eng-infra-cloud.md) · [4. Evals & Observability](ai-eng-prod-evals.md) · [AI Courses Hub](elearning.md)

## Core AI, Python and Foundation Models Stack (Pillar 1)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Production Python for AI Systems](#production-python-for-ai-systems)
3. [Frontier vs Open-Weight Foundation Models (2026)](#frontier-vs-open-weight-foundation-models-2026)
4. [Prompt Engineering, Structured Outputs and Defense](#prompt-engineering-structured-outputs-and-defense)
5. [PyTorch, Embeddings and Fine-Tuning (PEFT and LoRA)](#pytorch-embeddings-and-fine-tuning-peft-and-lora)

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
  <a class="eu-hub-link" href="/ai-eng-infra-cloud/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">☁️</span>
        <span class="eu-hub-title">3. Cloud and K8s</span>
        <span class="eu-hub-badge">AWS · GCP · Azure · vLLM</span>
      </header>
      <p>Managed control planes, Docker and K8s serving</p>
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

### Production Python for AI Systems

Python appears in **68.4%** of 2026 AI Engineer job postings, but production teams filter out notebook-only scripting:

- **Asynchronous Concurrency (`asyncio`)**: Non-blocking parallel tool calls, concurrent LLM streaming, connection pooling (`httpx`), and bounded semaphores.
- **Type-Safe Contracts ([Pydantic](https://docs.pydantic.dev) v2)**: Enforcing strict JSON schemas on LLM structured outputs, tool arguments, and runtime configuration.
- **High-Throughput APIs ([FastAPI](https://fastapi.tiangolo.com))**: Server-Sent Events (SSE) token streaming, dependency injection, and OpenAPI schemas.

### Frontier vs Open-Weight Foundation Models (2026)

| Model Family / Provider | Primary Strengths in 2026 | Typical Production Use Cases |
| :--- | :--- | :--- |
| **[OpenAI](https://openai.com) (GPT and o-series)** | Multimodal tool calling, reasoning models, broad ecosystem SDK support | Complex planning agents, coding assistants, structured extraction |
| **[Anthropic](https://www.anthropic.com) (Claude)** | Long-context instruction adherence, coding, tool use, MCP native ecosystem | Software engineering agents, document synthesis, deterministic workflows |
| **[Google DeepMind](https://deepmind.google/technologies/gemini/) (Gemini)** | Massive context windows (1M+ tokens), native multimodal video/audio, Search grounding | Full-repo analysis, Cache-Augmented Generation (CAG), multimodal RAG |
| **[Mistral AI](https://mistral.ai)** | European sovereignty, compact high-efficiency models, enterprise VPC deployment | EU-regulated deployments, edge/private VPC inference |
| **[Meta Llama](https://www.llama.com) / [DeepSeek](https://www.deepseek.com) / [Qwen](https://qwenlm.github.io)** | Open weights (`Apache-2.0` / permissive), self-hostable via [vLLM](https://github.com/vllm-project/vllm) / [SGLang](https://github.com/sgl-project/sglang), fine-tunable with LoRA | High-volume 24/7 inference, air-gapped sovereign clusters, distilled domain models |

### Prompt Engineering, Structured Outputs and Defense

- **Structured Output Guarantees**: Using JSON Schema / [Pydantic](https://docs.pydantic.dev) response formats and constrained decoding rather than regex parsing.
- **Prompt Caching and KV Reuse**: Placing static instructions at the prompt prefix to cut latency and input token cost by 50–90%.
- **Prompt Injection Defense**: Isolating untrusted retrieved text from control prompts and enforcing least-privilege tool schemas ([Anthropic Prompt Guide](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview)).

### PyTorch, Embeddings and Fine-Tuning (PEFT and LoRA)

While 80%+ of AI applications start with prompting and [RAG](/ai-rag-okf/), **[PyTorch](https://pytorch.org/tutorials/) (`18.6%`)** remains critical for embeddings and domain adaptation via **PEFT / LoRA / QLoRA** ([Hugging Face LLM Course](https://huggingface.co/learn/llm-course/chapter1/1), [LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch), [OpenAI Cookbook](https://github.com/openai/openai-cookbook)).


## Artificial Intelligence

### Deep Learning

#### Large Language Models

  - **(2024)** [==LLMs-from-scratch==](https://github.com/rasbt/LLMs-from-scratch) <span class='md-tag md-tag--info'>⭐ 107277</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-5746f3ae" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 12 L 20 2 L 30 2 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-5746f3ae)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Curator Insight highlights this acclaimed resource for building a fully functional PyTorch Transformer from scratch. Live Grounding verifies it is an indispensable textbook for AI engineers, laying bare tokenization, self-attention calculations, optimization loops, and model loading mechanics without library abstractions.
### Generative AI Engineering

#### API Integration Patterns

  - **(2023)** [==github.com/openai/openai-cookbook: OpenAI Cookbook==](https://github.com/openai/openai-cookbook) <span class='md-tag md-tag--info'>⭐ 74150</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-e9870985" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 13 L 20 13 L 30 11 L 40 12 L 50 5" fill="none" stroke="url(#spark-grad-e9870985)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official, highly detailed cookbook of integration patterns and code recipes from OpenAI. Live Grounding and Curator Insight rate this as the definitive reference for engineering structured JSON model outputs, semantic embedding databases, low-latency streaming endpoints, and high-throughput bulk operations.
## Career and Industry

### Elearning

#### Leading Open And Multi-cloud AI Alternatives

  - **(2026)** [==Hugging Face LLM Course==](https://huggingface.co/learn/llm-course/chapter1/1) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Free ($0 / €0.00). Comprehensive open-source LLM engineering course covering Hugging Face Transformers, tokenizers, datasets, PEFT/LoRA fine-tuning, and Hub evaluation.
## Curated References And Learning Resources

  - **(2026)** [Anthropic Prompt Engineering Overview](https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/overview) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official technical guide covering XML structuring, chain-of-thought, tool schemas, and evaluation-driven prompting.
  - **(2026)** [Pydantic Documentation and Validation Guide](https://docs.pydantic.dev) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Industry-standard Python type validation and JSON schema generation library powering modern LLM structured outputs.
  - **(2026)** [PyTorch Official Tutorials](https://pytorch.org/tutorials) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Foundational tensor, autograd, distributed training, and model optimization tutorials.
## GPU Programming And CUDA Kernels

  - **(2026)** [Combine Tile Code and SIMT Library Calls in One Kernel with NVIDIA CUDA Tile](https://developer.nvidia.com/blog/combine-tile-code-and-simt-library-calls-in-one-kernel-with-nvidia-cuda-tile) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Technical guide to CUDA 13.5 Tile/SIMT interoperability, enabling tile-based GPU kernels to invoke cuFFTDx and NVSHMEM device libraries inside a single kernel.
  - **(2026)** [TLX.ops: Bridging Kernel Research and Real-World Performance](https://pytorch.org/blog/tlx-ops-bridging-kernel-research-and-real-world-performance) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — First-principles engineering guide to TLX.ops, a reusable PyTorch/Triton GPU kernel catalog for GEMM, Flash Attention, MoE, and normalization achieving up to 1.4x speedups over cuBLAS and hipBLASLt.
  - **(2026)** [TorchTLX: Architecture-Specific TLX Kernels and Fusion in TorchInductor](https://pytorch.org/blog/torchtlx) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Joint Meta and AMD compiler integration exposing low-level Triton extension (TLX) kernels and advanced fusion templates inside PyTorch 2 TorchInductor for Hopper, Blackwell, and Instinct GPUs.
## Production Python For AI Systems (1)

  - **(2026)** [FastAPI 0.165.2](https://github.com/fastapi/fastapi/releases/tag/0.165.2) <span class='md-tag md-tag--info'>⭐ 105366</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-a0f95d2b" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 2 L 20 10 L 30 11 L 40 11 L 50 5" fill="none" stroke="url(#spark-grad-a0f95d2b)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Fixes OpenTelemetry 1.46 logging compatibility and documents CSRF security considerations when using Pydantic's Json type.
## Prompt Engineering Structured Outputs And Defense

  - **(2026)** [Decision Models in Hugging Face](https://huggingface.co/blog/decision) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Hugging Face introduces the Decision Model interface (`DecisionPipeline`, `AutoModelForDecision`, `/v1/systemone`) to replace slow generative JSON routing with single-pass calibrated probabilities.
## Pytorch Embeddings And Fine-tuning PEFT And Lora

  - **(2026)** [DaisyRose-27B: Pushing the Frontier of Post-Training Efficiency](https://huggingface.co/blog/RadixArk/daisyrose-27b-pushing-the-frontier-of-post-trainin) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Pure-RL post-training of Qwen3.8-27B on 1,200 long-horizon agent tasks using RadixArk's Miles framework, hitting 37% MFU and doubling Terminal-Bench 4.1 pass@1 (5.6% to 12.0%).
  - **(2026)** [Palette: Teaching a Small Model to Build Decks in Your Design Language](https://huggingface.co/blog/ibm-research/palette-deck-building) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — IBM Research fine-tunes a 20B open-weight model with a dual-role LoRA adapter and render-repair loop to generate brand-compliant slide decks.
  - **(2026)** [TorchCodec 1.0: The Media Layer of PyTorch](https://pytorch.org/blog/torchcodec-1-0-the-media-layer-of-pytorch) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — GA release of PyTorch's unified video, audio, and image decoding/encoding library featuring hardware-accelerated NVDEC GPU support and stable, GIL-releasing low-level pipeline APIs.
## Software Engineering

### Web Frameworks

#### Asynchronous Frameworks

  - **(2026)** [FastAPI 🌟](https://fastapi.tiangolo.com) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official technical specifications for FastAPI, Python's leading ASGI-compliant framework for building low-latency endpoints. Evaluates native async execution loops, automated Pydantic schema validation, and high-performance routing layouts.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [AI Engineering: App Frameworks](./ai-eng-app-frameworks.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

🔗 **See Also:** [API](./api.md) | [AWS New Features](./aws-newfeatures.md)

