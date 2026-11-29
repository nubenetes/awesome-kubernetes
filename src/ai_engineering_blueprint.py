"""V2 Elite blueprints for the AI Engineering Hub and its 4 specialized pillar child pages."""

from src.ai_big_picture_generator import build_ai_big_picture_section
from src.ai_engineering_generator import generate_skills_table_md, load_skills_data


def _build_parent_blueprint() -> str:
    skills_table = generate_skills_table_md(load_skills_data())
    ai_big_picture = build_ai_big_picture_section(heading_level="###", include_anchor_note=False)
    return f"""## Executive Summary: Why Python Alone Is Not Enough in 2026

1. [Specialized Deep-Dive Pillar Hubs](#specialized-deep-dive-pillar-hubs)
2. [The AI Engineering Big Picture: From Prompts to MCP Agents](#the-ai-engineering-big-picture-from-prompts-to-mcp-agents)
3. [Top Skills Mentioned in AI Engineer Job Postings (2026 Benchmark)](#top-skills-mentioned-in-ai-engineer-job-postings-2026-benchmark)
4. [2026 Industry Market Data and Macro Trends](#2026-industry-market-data-and-macro-trends)
5. [The 2026 AI Engineering Skill Stack (4 Pillars and 20 Core Competencies)](#the-2026-ai-engineering-skill-stack-4-pillars-and-20-core-competencies)
6. [AI Engineer vs ML Engineer vs Cloud-Native Platform Engineer](#ai-engineer-vs-ml-engineer-vs-cloud-native-platform-engineer)
7. [7-Step AI Engineering Learning Roadmap (Learn, Build, Ship)](#7-step-ai-engineering-learning-roadmap-learn-build-ship)
8. [Principal Tools, Model Providers and Foundation Models](#principal-tools-model-providers-and-foundation-models)

!!! info "The 2026 Production Shift: From Prompting to Full-Stack AI Systems"
    AI Engineering has solidified as one of the fastest-growing technical career paths in 2026. However, **knowing Python or experimenting with chat interfaces alone no longer qualifies an engineer for production AI roles**. Organizations hiring AI Engineers expect software engineering rigor: integrating Large Language Models (LLMs), grounding outputs with enterprise data (RAG and vector databases), orchestrating stateful tools and agents, containerizing services, and operating reliable, observable workloads in cloud and Kubernetes environments.

    The difference between *learning AI* and *becoming an AI Engineer* is the ability to **build, deploy, evaluate, and maintain real-world AI systems in production**.

### Specialized Deep-Dive Pillar Hubs

Explore each of the four focused **AI Engineering Pillar Guides** and cross-domain Nubenetes architecture hubs:

<div class="eu-hub-grid" aria-label="AI Engineering Specialized Pillar Guides">
  <a class="eu-hub-link" href="/ai-eng-core-stack/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🧠</span>
        <span class="eu-hub-title">1. Core AI and Models</span>
        <span class="eu-hub-badge">Python 68.4% · LLMs</span>
      </header>
      <p>Async Python (FastAPI, Pydantic), Frontier vs Open-Weight LLMs, PyTorch, PEFT/LoRA and Prompt Defense</p>
      <footer><span class="eu-hub-cta">Open Pillar 1 →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-app-frameworks/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">⚙️</span>
        <span class="eu-hub-title">2. App Frameworks</span>
        <span class="eu-hub-badge">LangGraph · VecDB · SQL</span>
      </header>
      <p>LangChain, PydanticAI, Google ADK, Strands, TypeScript SSE streaming, Qdrant, Weaviate and pgvector</p>
      <footer><span class="eu-hub-cta">Open Pillar 2 →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-infra-cloud/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">☁️</span>
        <span class="eu-hub-title">3. Cloud, Docker and K8s</span>
        <span class="eu-hub-badge">AWS · GCP · Azure · vLLM</span>
      </header>
      <p>Bedrock AgentCore, Azure AI Foundry, Vertex AI, Docker multi-stage builds, vLLM, llm-d and KServe</p>
      <footer><span class="eu-hub-cta">Open Pillar 3 →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-eng-prod-evals/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🚀</span>
        <span class="eu-hub-title">4. Evals and Observability</span>
        <span class="eu-hub-badge">CI/CD · OTel · FinOps</span>
      </header>
      <p>Promptfoo, DeepEval, Ragas, Arize Phoenix, LangSmith, OpenTelemetry GenAI spans and prompt gates</p>
      <footer><span class="eu-hub-cta">Open Pillar 4 →</span></footer>
    </article>
  </a>
</div>

<div class="eu-hub-grid eu-hub-grid--pillars" aria-label="Cross-Domain AI Architecture Bridges">
  <a class="eu-hub-link" href="/ai-rag-okf/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">📚</span>
        <span class="eu-hub-title">RAG, OKF and GraphRAG</span>
        <span class="eu-hub-badge">34.7% Mention Share</span>
      </header>
      <p>Hybrid search, PageIndex vectorless RAG, GraphRAG, CAG and persistent agent memory (Mem0, Letta)</p>
      <footer><span class="eu-hub-cta">Open RAG Hub →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/ai-agents-mcp/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🤖</span>
        <span class="eu-hub-title">AI Agents and MCP</span>
        <span class="eu-hub-badge">MCP · A2A Protocols</span>
      </header>
      <p>Model Context Protocol servers, tool-use harnesses, multi-agent A2A gateways and sandboxes</p>
      <footer><span class="eu-hub-cta">Open Agents Hub →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/enterprise-ai-platforms/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🏢</span>
        <span class="eu-hub-title">Enterprise AI Platforms</span>
        <span class="eu-hub-badge">Control Planes vs K8s</span>
      </header>
      <p>Decision framework across Azure AI Foundry, AWS Bedrock AgentCore, Vertex AI and OpenShift AI</p>
      <footer><span class="eu-hub-cta">Compare Platforms →</span></footer>
    </article>
  </a>
  <a class="eu-hub-link" href="/elearning/">
    <article class="eu-hub-card">
      <header>
        <span class="eu-hub-flag" aria-hidden="true">🎓</span>
        <span class="eu-hub-title">Verified AI Courses Hub</span>
        <span class="eu-hub-badge">EUR 0.00 Free Tracks</span>
      </header>
      <p>NVIDIA Academy, Hugging Face LLM Course, Anthropic Claude Academy and Google ML Crash Course</p>
      <footer><span class="eu-hub-cta">Browse Courses →</span></footer>
    </article>
  </a>
</div>

{ai_big_picture}### Top Skills Mentioned in AI Engineer Job Postings (2026 Benchmark)

Based on 2026 AI Engineer job-posting skill frequency analysis (*"Top Skills Mentioned in AI Engineer Job Postings — 2026: Skills powering production AI applications"*, credited to [Artificial Intelligence](https://www.linkedin.com/company/artificial-intelligence2026/) and [Claude AI](https://www.linkedin.com/company/claude-ai1/)), employer demand spans programming, foundation models, retrieval, cloud infrastructure, and Day-2 operations. Both the chart and table below are generated dynamically from [`data/ai_engineering_skills.yaml`](https://github.com/nubenetes/awesome-kubernetes/blob/master/data/ai_engineering_skills.yaml):

![Top Skills Mentioned in AI Engineer Job Postings - 2026](images/ai-engineering-skills-2026.svg)

{skills_table}

!!! note "Rounding Out the 2026 Top 20: Evals and Agent Protocols"
    While the 18 skills above represent the primary job-posting frequency breakdown, 2026 industry hiring benchmarks highlight two additional production differentiators that complete the 20-skill modern AI Engineering stack: **Automated Evaluation Harnesses (Evals)** ([Production Evals and Observability](/ai-eng-prod-evals/)) and **Agentic Interoperability Protocols (MCP and A2A)** ([AI Agents and MCP](/ai-agents-mcp/)).

### 2026 Industry Market Data and Macro Trends

| Industry Benchmark / Source | Key 2026 Finding | Engineering Implication |
| :--- | :--- | :--- |
| **[PwC AI Jobs Barometer](https://www.pwc.com/gx/en/issues/artificial-intelligence/job-barometer.html)** | Roles requiring generative AI skills carry an average **~56% wage premium** over comparable non-AI software roles, alongside a sharp productivity gap in AI-exposed sectors. | Employers pay for verifiable production impact, not basic API wrappers. |
| **[Stanford HAI AI Index Report](https://hai.stanford.edu/ai-index)** | Enterprise AI investment and foundation-model capability continue to outpace organizational evaluation and governance readiness. | Engineers who master **Evals, guardrails, and observability** bridge the critical enterprise trust gap. |
| **LinkedIn Workforce Insights and Tech Hiring Reports** | General AI/ML engineering roles show **142%–143% YoY growth** (with **Agentic AI Engineer** niches surging ~280% YoY) and a **3.2:1 open-role-to-qualified-candidate gap**. | Most successful AI Engineers transition from backend, full-stack, or data engineering with 3+ years of software fundamentals. |
| **[GitHub Octoverse](https://github.blog/news-insights/octoverse/)** | Over **40% of pull requests** in agent-enabled workflows start from AI-generated drafts; strongly typed languages (**TypeScript**, **Python** with **Pydantic**) act as guardrails for LLM code generation. | Developers are shifting from manual syntax writers to **architects, orchestrators, and verifiers**. |
| **[Stack Overflow Developer Survey](https://survey.stackoverflow.co/)** | High daily AI tool adoption coexists with a persistent **AI Trust Gap** — *"almost right, but not quite"* code creates verification bottlenecks. | Deep debugging, system design, and automated CI/CD testing remain irreplaceable human skills. |

### The 2026 AI Engineering Skill Stack (4 Pillars and 20 Core Competencies)

```mermaid
flowchart TD
    P1["1. Core AI and Programming<br/>Python, LLMs, ML, RAG,<br/>Prompt Eng, PyTorch"] --> P2["2. AI Application Dev<br/>LangChain, Vector DBs,<br/>REST APIs, SQL, TypeScript"]
    P2 --> P3["3. Cloud and Infrastructure<br/>AWS, GCP, Azure,<br/>Docker, Kubernetes"]
    P3 --> P4["4. Production and Ops<br/>CI/CD, Observability,<br/>Evals, MCP and Guardrails"]
```

### AI Engineer vs ML Engineer vs Cloud-Native Platform Engineer

| Dimension | AI Engineer | ML Engineer | Cloud-Native AI / Platform Engineer |
| :--- | :--- | :--- | :--- |
| **Primary Mission** | Build reliable, user-facing products powered by LLMs, RAG, and agents | Train, fine-tune, quantize, and optimize model weights and inference | Build and operate scalable GPU clusters, Kubernetes platforms, and CI/CD |
| **Core Stack** | Python (`FastAPI`, `Pydantic`), TypeScript, RAG, Vector DBs, LangGraph, Evals | PyTorch, CUDA, LoRA/QLoRA, DeepSpeed, Ray, Triton, Feature Stores | Kubernetes, Docker, Terraform/OpenTofu, GPU Operator, vLLM, `llm-d`, OpenTelemetry |
| **Model Interaction** | Frontier APIs + open-weight endpoints + prompt/tool orchestration | Custom training, pre-training, RLHF/DPO, model compression | Multi-tenant model serving gateways, autoscaling, KV-cache routing |
| **Observability Focus** | Token cost, latency, agent trace steps, hallucination/eval scores | Model drift, data drift, GPU memory, throughput (tokens/sec) | Cluster SLOs, GPU utilization/goodput, FinOps, pod reliability |

### 7-Step AI Engineering Learning Roadmap (Learn, Build, Ship)

```mermaid
flowchart LR
    subgraph M1["Stage 1: Learn Core Skills"]
        S1["1. Python and<br/>SW Fundamentals"] --> S2["2. ML and LLM<br/>Fundamentals"]
        S2 --> S3["3. RAG, Embeddings<br/>and Prompting"]
    end
    subgraph M2["Stage 2: Build Real Systems"]
        S4["4. Agent Frameworks<br/>LangChain / ADK / MCP"] --> S5["5. APIs, SQL, VecDBs<br/>and Cloud Platforms"]
    end
    subgraph M3["Stage 3: Ship to Production"]
        S6["6. Docker and<br/>Kubernetes Deploy"] --> S7["7. CI/CD, Evals<br/>and Observability"]
    end
    M1 --> M2 --> M3
```

1. **Master Python and programming fundamentals**: Async I/O, Git, testing, typing (`Pydantic`), and clean modular design.
2. **Understand Machine Learning and LLM fundamentals**: How embeddings, attention/transformers, tokenization, and inference parameters work.
3. **Learn RAG, embeddings, and prompt engineering**: Build a grounded retrieval pipeline with chunking, hybrid search, and citations.
4. **Build AI applications using frameworks**: Implement tool-calling, structured outputs, and stateful agent workflows using **LangChain/LangGraph**, **PydanticAI**, **Google ADK**, or **MCP**.
5. **Learn APIs, databases, and cloud platforms**: Wrap your agent in a streaming **FastAPI** or **TypeScript** REST service backed by **SQL**, a **Vector DB**, and **AWS/GCP/Azure**.
6. **Use Docker and Kubernetes to deploy applications**: Containerize your stack and deploy reliably with resource limits, secrets management, and autoscaling.
7. **Understand CI/CD, monitoring, and observability**: Add automated **Evals**, **OpenTelemetry / Arize Phoenix / LangSmith** tracing, cost guardrails, and CI/CD pipelines.

### Principal Tools, Model Providers and Foundation Models

| Layer | Principal Providers, Models and Tools |
| :--- | :--- |
| **Frontier Model Providers** | [OpenAI](https://openai.com) (GPT / o-series), [Anthropic](https://www.anthropic.com) (Claude), [Google DeepMind / Gemini](https://deepmind.google/technologies/gemini/), [Mistral AI](https://mistral.ai) |
| **Open-Weight Models and Inference** | [Hugging Face Hub](https://huggingface.co) (Llama, DeepSeek, Qwen, Gemma, Mistral), [vLLM](https://github.com/vllm-project/vllm), [SGLang](https://github.com/sgl-project/sglang), [LiteLLM](https://github.com/BerriAI/litellm), [Ollama](https://ollama.com) |
| **Application and Agent Frameworks** | [LangChain](https://github.com/langchain-ai/langchain), [LangGraph](https://github.com/langchain-ai/langgraph), [PydanticAI](https://github.com/pydantic/pydantic-ai), [FastAPI](https://github.com/fastapi/fastapi), [Google ADK](https://github.com/google/adk-python), [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) |
| **RAG and Vector Databases** | [Qdrant](https://github.com/qdrant/qdrant), [Weaviate](https://github.com/weaviate/weaviate), [pgvector](https://github.com/pgvector/pgvector), [LlamaIndex](https://github.com/run-llama/llama_index), [Haystack](https://github.com/deepset-ai/haystack) |
| **Evals and AI Observability** | [Arize Phoenix](https://github.com/Arize-ai/phoenix), [Promptfoo](https://github.com/promptfoo/promptfoo), [DeepEval](https://github.com/confident-ai/deepeval), [Ragas](https://github.com/explodinggradients/ragas), [LangSmith](https://www.langchain.com/langsmith), [OpenTelemetry](https://opentelemetry.io) |
| **Cloud AI and Kubernetes Runtime** | [Azure AI Foundry](https://ai.azure.com), [Amazon Bedrock](https://aws.amazon.com/bedrock), [Google Vertex AI](https://cloud.google.com/vertex-ai), [Red Hat OpenShift AI](https://www.redhat.com/en/products/ai/openshift-ai), [KServe](https://github.com/kserve/kserve), [KAITO](https://github.com/kaito-project/kaito) |
"""


def _child_nav_cards(active_slug: str) -> str:
    cards = [
        ("ai-engineering", "🗺️", "Overview and Chart", "2026 Skills & Market", "Job benchmarks, 7-step roadmap and role matrix"),
        ("ai-eng-core-stack", "🧠", "1. Core AI and Models", "Python · LLMs · PyTorch", "Async Python, Frontier vs Open-Weight LLMs and LoRA"),
        ("ai-eng-app-frameworks", "⚙️", "2. App Frameworks", "LangGraph · VecDB · SQL", "Agent SDKs, FastAPI/TS streaming and hybrid search"),
        ("ai-eng-infra-cloud", "☁️", "3. Cloud and K8s", "AWS · GCP · Azure · vLLM", "Managed control planes, Docker and K8s serving"),
        ("ai-eng-prod-evals", "🚀", "4. Evals and Obs", "Promptfoo · OTel · CI/CD", "LLM-as-a-judge harnesses, tracing and FinOps"),
    ]
    items = ['<div class="eu-hub-grid" aria-label="AI Engineering Pillar Navigation">']
    for slug, icon, title, badge, desc in cards:
        if slug == active_slug:
            continue
        cta = "Back to Hub →" if slug == "ai-engineering" else "Explore Pillar →"
        items.append(
            f'  <a class="eu-hub-link" href="/{slug}/">\n'
            f'    <article class="eu-hub-card">\n'
            f'      <header>\n'
            f'        <span class="eu-hub-flag" aria-hidden="true">{icon}</span>\n'
            f'        <span class="eu-hub-title">{title}</span>\n'
            f'        <span class="eu-hub-badge">{badge}</span>\n'
            f'      </header>\n'
            f'      <p>{desc}</p>\n'
            f'      <footer><span class="eu-hub-cta">{cta}</span></footer>\n'
            f'    </article>\n'
            f'  </a>'
        )
    items.append("</div>")
    return "\n".join(items)


def get_ai_engineering_blueprints() -> dict[str, str]:
    """Return V2 blueprints for the AI Engineering parent hub and all 4 pillar child pages."""
    return {
        "ai-engineering.md": _build_parent_blueprint(),
        "ai-eng-core-stack.md": f"""## Core AI, Python and Foundation Models Stack (Pillar 1)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Production Python for AI Systems](#production-python-for-ai-systems)
3. [Frontier vs Open-Weight Foundation Models (2026)](#frontier-vs-open-weight-foundation-models-2026)
4. [Prompt Engineering, Structured Outputs and Defense](#prompt-engineering-structured-outputs-and-defense)
5. [PyTorch, Embeddings and Fine-Tuning (PEFT and LoRA)](#pytorch-embeddings-and-fine-tuning-peft-and-lora)

### AI Engineering Pillar Navigation

{_child_nav_cards("ai-eng-core-stack")}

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
""",
        "ai-eng-app-frameworks.md": f"""## AI App Development, Agent Frameworks and Retrieval (Pillar 2)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Agent Orchestration Frameworks Comparison (2026)](#agent-orchestration-frameworks-comparison-2026)
3. [Vector Databases, Hybrid Search and SQL](#vector-databases-hybrid-search-and-sql)
4. [Full-Stack AI APIs: FastAPI and TypeScript Streaming](#full-stack-ai-apis-fastapi-and-typescript-streaming)

### AI Engineering Pillar Navigation

{_child_nav_cards("ai-eng-app-frameworks")}

### Agent Orchestration Frameworks Comparison (2026)

| Framework / SDK | Language | Architectural Strength | Best-Fit Production Pattern |
| :--- | :--- | :--- | :--- |
| **[LangGraph](https://github.com/langchain-ai/langgraph)** | Python / JS | Cyclic stateful graphs, human-in-the-loop checkpoints, durable execution | Complex multi-step workflows needing pause/resume and explicit state |
| **[PydanticAI](https://ai.pydantic.dev)** | Python | Dependency injection, strict typed outputs, OpenTelemetry native | Strongly typed microservice agents integrated with [FastAPI](https://fastapi.tiangolo.com) |
| **[Google ADK](https://github.com/google/adk-python)** | Python | Code-first deterministic and dynamic agents, native A2A and Vertex AI deploy | Portable multi-agent systems targeting Vertex AI Agent Engine or GKE |
| **[Microsoft Agent Framework](https://github.com/microsoft/agent-framework)** | Python / .NET | Unifies Semantic Kernel and AutoGen, Azure AI Foundry integration | Enterprise .NET/Python copilots with Entra ID and OTel telemetry |
| **[AWS Strands Agents SDK](https://github.com/strands-agents/harness-sdk)** | Python / TS | Model-driven lightweight agent loop with native Bedrock and MCP tooling | Serverless microVM agents on Bedrock AgentCore and Amazon EKS |
| **[Vercel AI SDK](https://sdk.vercel.ai)** | TypeScript | Unified provider abstraction, React/Next.js streaming UI primitives | Full-stack TypeScript web apps and generative UI interfaces |

### Vector Databases, Hybrid Search and SQL

Enterprise AI applications combine dense semantic embeddings, sparse keyword scoring (`BM25`), and cross-encoder reranking across **[Qdrant](https://qdrant.tech/documentation)**, **[Weaviate](https://github.com/weaviate/weaviate)**, **[LlamaIndex](https://docs.llamaindex.ai)**, **[Haystack](https://haystack.deepset.ai)**, and PostgreSQL **[pgvector](https://github.com/pgvector/pgvector)** (`SQL` `10.8%`). Explore [RAG, OKF and GraphRAG](/ai-rag-okf/) and [Model Context Protocol (MCP)](https://modelcontextprotocol.io) ([AI Agents and MCP](/ai-agents-mcp/)).

### Full-Stack AI APIs: FastAPI and TypeScript Streaming

REST APIs (`16.7%`) and TypeScript (`16.6%`) form the application contract between LLM inference and end users: Server-Sent Events (SSE) token streaming, exponential backoff, multi-provider fallbacks ([LiteLLM](https://docs.litellm.ai)), and durable job queues.
""",
        "ai-eng-prod-evals.md": f"""## Production Evals, LLMOps and Observability (Pillar 4)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Why Evals and Observability Define Senior AI Engineers in 2026](#why-evals-and-observability-define-senior-ai-engineers-in-2026)
3. [AI Evaluation Harnesses and Metrics Matrix](#ai-evaluation-harnesses-and-metrics-matrix)
4. [Distributed LLM Tracing and Observability Stack](#distributed-llm-tracing-and-observability-stack)
5. [CI/CD Prompt Regression Gates and Token FinOps](#cicd-prompt-regression-gates-and-token-finops)

### AI Engineering Pillar Navigation

{_child_nav_cards("ai-eng-prod-evals")}

### Why Evals and Observability Define Senior AI Engineers in 2026

Traditional software engineering relies on deterministic unit tests. Because LLMs are stochastic, changing a single prompt line, chunk size, or model snapshot can silently degrade accuracy in production. Both the **[Stanford HAI AI Index](https://hai.stanford.edu/ai-index)** and **[Stack Overflow Developer Survey](https://survey.stackoverflow.co/)** confirm that verification — not raw code generation — is the primary bottleneck to production trust.

### AI Evaluation Harnesses and Metrics Matrix

| Tool / Framework | Core Capabilities | Primary Evaluation Dimensions |
| :--- | :--- | :--- |
| **[Promptfoo](https://www.promptfoo.dev/docs/intro)** | CLI and CI/CD matrix testing across prompts, models, and red-teaming probes | Prompt regressions, JSON schema validity, jailbreak/injection defense |
| **[DeepEval](https://docs.confident-ai.com)** | Pytest-style unit testing framework for LLMs with synthetic dataset generation | Faithfulness, answer relevancy, hallucination rate, tool-call accuracy |
| **[Ragas](https://docs.ragas.io)** | Reference-free RAG evaluation pipelines | Context precision, context recall, groundedness |
| **[Arize Phoenix](https://docs.arize.com/phoenix)** | Open-source OpenTelemetry/OpenInference tracing + LLM-as-a-Judge evals | Trace-level span grading, retrieval drift, embedding clustering |
| **[LangSmith](https://www.langchain.com/langsmith)** | Managed tracing, dataset curation, online evaluators, and prompt playground | End-to-end agent trajectory debugging, A/B prompt experiments |

### Distributed LLM Tracing and Observability Stack

AI Observability (`13.3%`) captures semantic spans via **[OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)**: separating **TTFT**, **TPOT**, retrieval latency, and MCP tool execution, while recording every prompt, chunk ID, and guardrail check ([Anthropic: Demystifying Evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).

### CI/CD Prompt Regression Gates and Token FinOps

Integrating AI into **CI/CD (`16.7%`)** means running automated golden-dataset evals on every PR touching prompts, chunking logic, or model versions, while tracking **cost per task** and prompt-cache hit rates.
""",
        "ai-eng-infra-cloud.md": f"""## Cloud AI, Containers and Kubernetes Deployment (Pillar 3)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Cloud AI Control Planes: AWS vs GCP vs Azure](#cloud-ai-control-planes-aws-vs-gcp-vs-azure)
3. [Docker Best Practices for AI Workloads](#docker-best-practices-for-ai-workloads)
4. [Kubernetes Inference Serving and Gateway Routing](#kubernetes-inference-serving-and-gateway-routing)

### AI Engineering Pillar Navigation

{_child_nav_cards("ai-eng-infra-cloud")}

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
""",
    }


AI_ENGINEERING_BLUEPRINTS: dict[str, str] = get_ai_engineering_blueprints()
AI_ENGINEERING_BLUEPRINT: str = AI_ENGINEERING_BLUEPRINTS["ai-engineering.md"]
