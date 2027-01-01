---
type: curation-hub
okf_version: "0.3"
name: "AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2)"
dimension: "AI"
resource_count: 7
fresh_2025_2026_count: 7
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-app-frameworks.md"
description: "Top AI Engineering: App Frameworks resources for 2027, AI-ranked: Haystack by deepset, LangGraph Runtime v1.2.25 and more — curated Cloud Native tools, guides."
search:
  boost: 2
---
# AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>7</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>7</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/ai-eng-app-frameworks/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [1. Core AI & Models](ai-eng-core-stack.md) · [3. Cloud, Docker & K8s](ai-eng-infra-cloud.md) · [4. Evals & Observability](ai-eng-prod-evals.md) · [RAG, OKF & Knowledge](ai-rag-okf.md) · [AI Agents & MCP](ai-agents-mcp.md) · [Open-Source Agentic AI Stack](agentic-ai-stack.md)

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

<div id="curated-resources" class="v2-resources-start"></div>

## Curated References And Frameworks

  - **(2026)** [LangGraph Runtime v1.2.25](https://github.com/langchain-ai/langgraph/releases/tag/1.2.25) <span class='md-tag md-tag--info'>⭐ 46k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='46274' data-impact='3' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Fixes live tool-event streaming via stream_mode='tools' and ensures deterministic message ID assignment prior to checkpoint persistence.
  - **(2026)** [Pydantic AI v2.79.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.79.0) <span class='md-tag md-tag--info'>⭐ 22k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-06' data-stars='21677' data-impact='3' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Major feature release introducing media size limits, file conversion, MCP lazy connections, durable CodeMode replay guards, and Pax plan/fork modes.
  - **(2026)** [Haystack by deepset](https://haystack.deepset.ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Modular open-source orchestration framework for production hybrid search and customizable RAG pipelines.
  - **(2026)** [LangChain and LangGraph Documentation](https://docs.langchain.com/oss/python/langchain/overview) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2027-01-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Industry-wide Python/TypeScript framework for stateful agent graphs, tool orchestration, and RAG pipelines.
  - **(2026)** [LlamaIndex Documentation](https://developers.llamaindex.ai/llamaparse) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2027-01-01' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Data-framework specializing in document ingestion, agentic RAG workflows, and structured knowledge indexing.
  - **(2026)** [Qdrant Vector Database Documentation](https://qdrant.tech/documentation) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — High-performance Rust vector search engine supporting hybrid dense/sparse queries and payload filtering.
## AI Agents MCP

  - **(2026)** [modelcontextprotocol.io: MCP Official Documentation](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[MCP]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for modelcontextprotocol.io: MCP Official Documentation covering Introduction in AI Agents MCP (modelcontextprotocol.io).

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [Forward Deployed Engineering (FDE)](./forward-deployed-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md)

🔗 **See Also:** [E-Learning](./elearning.md) | [AWS New Features](./aws-newfeatures.md)

