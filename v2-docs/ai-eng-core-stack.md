---
type: curation-hub
okf_version: "0.3"
name: "Core AI, Python and Foundation Models Stack (AI Engineering Pillar 1)"
dimension: "AI"
resource_count: 13
fresh_2025_2026_count: 13
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-core-stack.md"
description: "Top AI Engineering: Core AI & Models resources for 2027, AI-ranked: Hugging Face LLM Course, LLMs-from-scratch and more — curated Cloud Native tools, guides and."
search:
  boost: 2
---
# Core AI, Python and Foundation Models Stack (AI Engineering Pillar 1)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>13</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>13</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/ai-eng-core-stack/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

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

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://huggingface.co/learn/llm-course/chapter1/1" target="_blank" rel="noopener noreferrer">Hugging Face LLM Course</a></div>
  <p class="v2-pick-card__desc">Free ($0 / €0.00). Comprehensive open-source LLM engineering course covering Hugging Face Transformers, tokenizers, datasets, PEFT/LoRA...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 107k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/rasbt/LLMs-from-scratch" target="_blank" rel="noopener noreferrer">LLMs-from-scratch</a></div>
  <p class="v2-pick-card__desc">Curator Insight highlights this acclaimed resource for building a fully functional PyTorch Transformer from scratch. Live Grounding verifies it is...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 74k · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/openai/openai-cookbook" target="_blank" rel="noopener noreferrer">github.com/openai/openai-cookbook: OpenAI Cookbook</a></div>
  <p class="v2-pick-card__desc">The official, highly detailed cookbook of integration patterns and code recipes from OpenAI. Live Grounding and Curator Insight rate this as the...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 105k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/fastapi/fastapi/releases/tag/0.165.2" target="_blank" rel="noopener noreferrer">FastAPI 0.165.2</a></div>
  <p class="v2-pick-card__desc">Fixes OpenTelemetry 1.46 logging compatibility and documents CSRF security considerations when using Pydantic&#x27;s Json type.</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Artificial Intelligence

### Deep Learning

  - **(2024)** [==LLMs-from-scratch==](https://github.com/rasbt/LLMs-from-scratch) <span class='md-tag md-tag--info'>⭐ 107k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-02'>🟢 2026-10</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='2026-10' data-added='2026-06-02' data-stars='107277' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='codebase &amp; book'></span> — Curator Insight highlights this acclaimed resource for building a fully functional PyTorch Transformer from scratch. Live Grounding verifies it is an indispensable textbook for AI engineers, laying bare tokenization, self-attention calculations, optimization loops, and model loading mechanics without library abstractions.
### Generative AI Engineering

  - **(2023)** [==github.com/openai/openai-cookbook: OpenAI Cookbook==](https://github.com/openai/openai-cookbook) <span class='md-tag md-tag--info'>⭐ 74k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2023' data-pushed='2026-06' data-added='2026-06-14' data-stars='74150' data-impact='5' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='advanced' data-type='repository'></span> — The official, highly detailed cookbook of integration patterns and code recipes from OpenAI. Live Grounding and Curator Insight rate this as the definitive reference for engineering structured JSON model outputs, semantic embedding databases, low-latency streaming endpoints, and high-throughput bulk operations.
## Career and Industry

  - **(2026)** [==Hugging Face LLM Course==](https://huggingface.co/learn/llm-course/chapter1/1) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-25' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='course'></span> — Free ($0 / €0.00). Comprehensive open-source LLM engineering course covering Hugging Face Transformers, tokenizers, datasets, PEFT/LoRA fine-tuning, and Hub evaluation.
## Production Python For AI Systems

  - **(2026)** [FastAPI 0.165.2](https://github.com/fastapi/fastapi/releases/tag/0.165.2) <span class='md-tag md-tag--info'>⭐ 105k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-11'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='105366' data-impact='3' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Fixes OpenTelemetry 1.46 logging compatibility and documents CSRF security considerations when using Pydantic's Json type.
## GPU Programming And CUDA Kernels

  - **(2026)** [Combine Tile Code and SIMT Library Calls in One Kernel with NVIDIA CUDA Tile](https://developer.nvidia.com/blog/combine-tile-code-and-simt-library-calls-in-one-kernel-with-nvidia-cuda-tile) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical guide to CUDA 13.5 Tile/SIMT interoperability, enabling tile-based GPU kernels to invoke cuFFTDx and NVSHMEM device libraries inside a single kernel.
  - **(2026)** [TLX.ops: Bridging Kernel Research and Real-World Performance](https://pytorch.org/blog/tlx-ops-bridging-kernel-research-and-real-world-performance) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — First-principles engineering guide to TLX.ops, a reusable PyTorch/Triton GPU kernel catalog for GEMM, Flash Attention, MoE, and normalization achieving up to 1.4x speedups over cuBLAS and hipBLASLt.
  - **(2026)** [TorchTLX: Architecture-Specific TLX Kernels and Fusion in TorchInductor](https://pytorch.org/blog/torchtlx) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Joint Meta and AMD compiler integration exposing low-level Triton extension (TLX) kernels and advanced fusion templates inside PyTorch 2 TorchInductor for Hopper, Blackwell, and Instinct GPUs.
## Pytorch Embeddings And Fine-tuning PEFT And Lora

  - **(2026)** [DaisyRose-27B: Pushing the Frontier of Post-Training Efficiency](https://huggingface.co/blog/RadixArk/daisyrose-27b-pushing-the-frontier-of-post-trainin) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Pure-RL post-training of Qwen3.8-27B on 1,200 long-horizon agent tasks using RadixArk's Miles framework, hitting 37% MFU and doubling Terminal-Bench 4.1 pass@1 (5.6% to 12.0%).
  - **(2026)** [Palette: Teaching a Small Model to Build Decks in Your Design Language](https://huggingface.co/blog/ibm-research/palette-deck-building) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — IBM Research fine-tunes a 20B open-weight model with a dual-role LoRA adapter and render-repair loop to generate brand-compliant slide decks.
  - **(2026)** [TorchCodec 1.0: The Media Layer of PyTorch](https://pytorch.org/blog/torchcodec-1-0-the-media-layer-of-pytorch) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — GA release of PyTorch's unified video, audio, and image decoding/encoding library featuring hardware-accelerated NVDEC GPU support and stable, GIL-releasing low-level pipeline APIs.
## Curated References And Learning Resources

  - **(2026)** [PyTorch Official Tutorials](https://pytorch.org/tutorials) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Foundational tensor, autograd, distributed training, and model optimization tutorials.
## Prompt Engineering Structured Outputs And Defense

  - **(2026)** [Decision Models in Hugging Face](https://huggingface.co/blog/decision) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-06' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Hugging Face introduces the Decision Model interface (`DecisionPipeline`, `AutoModelForDecision`, `/v1/systemone`) to replace slow generative JSON routing with single-pass calibrated probabilities.
## Software Engineering

  - **(2026)** [FastAPI 🌟](https://fastapi.tiangolo.com) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-06-01' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='documentation'></span> — Official technical specifications for FastAPI, Python's leading ASGI-compliant framework for building low-latency endpoints. Evaluates native async execution loops, automated Pydantic schema validation, and high-performance routing layouts.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [Forward Deployed Engineering (FDE)](./forward-deployed-engineering.md) | [AI Engineering: App Frameworks](./ai-eng-app-frameworks.md)

🔗 **See Also:** [API](./api.md) | [AWS New Features](./aws-newfeatures.md)

