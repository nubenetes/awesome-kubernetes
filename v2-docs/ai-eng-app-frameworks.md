---
type: curation-hub
okf_version: "0.3"
name: "AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2)"
dimension: "AI"
resource_count: 8
fresh_2025_2026_count: 8
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-app-frameworks.md"
description: "Top AI Engineering: App Frameworks resources for 2026, AI-ranked: Haystack by deepset, LangGraph Runtime v1.2.25 and more — curated Cloud Native tools, guides."
---
# AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2)

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ai-eng-app-frameworks/).

!!! info "Architectural Context"
    Detailed reference for AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2) in the context of AI.

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [1. Core AI & Models](ai-eng-core-stack.md) · [3. Cloud, Docker & K8s](ai-eng-infra-cloud.md) · [4. Evals & Observability](ai-eng-prod-evals.md) · [RAG, OKF & Knowledge](ai-rag-okf.md) · [AI Agents & MCP](ai-agents-mcp.md)

## AI App Development, Agent Frameworks and Retrieval (Pillar 2)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Agent Orchestration Frameworks Comparison (2026)](#agent-orchestration-frameworks-comparison-2026)
3. [Vector Databases, Hybrid Search and SQL](#vector-databases-hybrid-search-and-sql)
4. [Full-Stack AI APIs: FastAPI and TypeScript Streaming](#full-stack-ai-apis-fastapi-and-typescript-streaming)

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


## Curated References And Frameworks

  - **(2026)** [LangGraph Runtime v1.2.25](https://github.com/langchain-ai/langgraph/releases/tag/1.2.25) <span class='md-tag md-tag--info'>⭐ 46274</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-5d04a4fd" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 6 L 20 12 L 30 13 L 40 2 L 50 5" fill="none" stroke="url(#spark-grad-5d04a4fd)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Fixes live tool-event streaming via stream_mode='tools' and ensures deterministic message ID assignment prior to checkpoint persistence.
  - **(2026)** [Pydantic AI v2.79.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.79.0) <span class='md-tag md-tag--info'>⭐ 21677</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-d53b2bd0" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 3 L 20 9 L 30 4 L 40 3 L 50 5" fill="none" stroke="url(#spark-grad-d53b2bd0)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Major feature release introducing media size limits, file conversion, MCP lazy connections, durable CodeMode replay guards, and Pax plan/fork modes.
  - **(2026)** [Haystack by deepset](https://haystack.deepset.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Modular open-source orchestration framework for production hybrid search and customizable RAG pipelines.
  - **(2026)** [LangChain and LangGraph Documentation](https://python.langchain.com) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Industry-wide Python/TypeScript framework for stateful agent graphs, tool orchestration, and RAG pipelines.
  - **(2026)** [LlamaIndex Documentation](https://docs.llamaindex.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Data-framework specializing in document ingestion, agentic RAG workflows, and structured knowledge indexing.
  - **(2026)** [Model Context Protocol (MCP) Specification](https://modelcontextprotocol.io) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Open standard connecting AI applications and agents to external tools, APIs, and data sources.
  - **(2026)** [PydanticAI Official Documentation](https://ai.pydantic.dev) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Model-agnostic Python agent framework built by the Pydantic team with type-safe outputs and native OTel tracing.
  - **(2026)** [Qdrant Vector Database Documentation](https://qdrant.tech/documentation) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — High-performance Rust vector search engine supporting hybrid dense/sparse queries and payload filtering.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md) | [AI Engineering: Cloud & Kubernetes](./ai-eng-infra-cloud.md)

🔗 **See Also:** [E-Learning](./elearning.md) | [AWS New Features](./aws-newfeatures.md)

