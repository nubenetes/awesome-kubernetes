# AI App Development, Agent Frameworks and Retrieval (AI Engineering Pillar 2)

Deep-dive technical guide for **Pillar 2 of the 2026 AI Engineering Stack**: agent and workflow orchestration (`LangChain` / `LangGraph`, `PydanticAI`, `Google ADK`, `Microsoft Agent Framework`, `AWS Strands`), Vector Databases (`12.7%`), REST APIs (`16.7%`), `TypeScript` (`16.6%`), and `SQL` (`10.8%`).

1. [AI Engineering Navigation Hub](#ai-engineering-navigation-hub)
2. [Agent Orchestration Frameworks Comparison (2026)](#agent-orchestration-frameworks-comparison-2026)
3. [Vector Databases, Hybrid Search and SQL](#vector-databases-hybrid-search-and-sql)
4. [Full-Stack AI APIs: FastAPI and TypeScript Streaming](#full-stack-ai-apis-fastapi-and-typescript-streaming)
5. [Curated References and Frameworks](#curated-references-and-frameworks)

## AI Engineering Navigation Hub

- **Parent Hub**: [AI Engineering: 2026 Skill Stack, Market Analysis and Roadmap](ai-engineering.md)
- **Sibling Pillars**: [Core AI and Models](ai-eng-core-stack.md) · [Production Evals and Observability](ai-eng-prod-evals.md) · [Cloud, Docker and Kubernetes](ai-eng-infra-cloud.md)
- **Dedicated Retrieval and Protocol Hubs**: [AI Knowledge and Retrieval (RAG, OKF, GraphRAG)](ai-rag-okf.md) · [Model Context Protocol (MCP) and AI Agents](ai-agents-mcp.md)

## Agent Orchestration Frameworks Comparison (2026)

| Framework / SDK | Language | Architectural Strength | Best-Fit Production Pattern |
| :--- | :--- | :--- | :--- |
| **[LangGraph](https://github.com/langchain-ai/langgraph)** | Python / JS | Cyclic stateful graphs, human-in-the-loop checkpoints, durable execution | Complex multi-step workflows needing pause/resume and explicit state machines |
| **[PydanticAI](https://github.com/pydantic/pydantic-ai)** | Python | Dependency injection, strict `Pydantic` typed outputs, OpenTelemetry native | Clean, strongly typed microservice agents integrated with `FastAPI` |
| **[Google ADK](https://github.com/google/adk-python)** | Python | Code-first deterministic and dynamic agents, native A2A and Vertex AI deploy | Portable multi-agent systems targeting Vertex AI Agent Engine or GKE |
| **[Microsoft Agent Framework](https://github.com/microsoft/agent-framework)** | Python / .NET | Unifies Semantic Kernel and AutoGen, enterprise Azure AI Foundry integration | Enterprise .NET/Python copilots with Entra ID and OTel telemetry |
| **[AWS Strands Agents SDK](https://github.com/strands-agents/harness-sdk)** | Python / TS | Model-driven lightweight agent loop with native Bedrock and MCP tooling | Serverless microVM agents on Bedrock AgentCore and Amazon EKS |
| **[Vercel AI SDK](https://ai-sdk.dev)** | TypeScript | Unified provider abstraction, React/Next.js streaming UI primitives | Full-stack TypeScript web apps and generative UI interfaces |

## Vector Databases, Hybrid Search and SQL

Enterprise AI applications rarely rely on naive vector similarity alone. Production data architectures combine:

- **Hybrid Retrieval**: Combining dense semantic embeddings with sparse keyword (`BM25` / SPLADE) scoring and cross-encoder reranking in **[Qdrant](https://github.com/qdrant/qdrant)**, **[Weaviate](https://github.com/weaviate/weaviate)**, or **[Milvus](https://github.com/milvus-io/milvus)**.
- **PostgreSQL + `pgvector`**: Keeping transactional business records, document RBAC permissions, and vector indexes in a single ACID database via **[pgvector](https://github.com/pgvector/pgvector)** (`SQL` appears in **10.8%** of AI Engineer postings).
- **Deep Retrieval Architectures**: Explore [AI Knowledge and Retrieval (RAG, OKF, GraphRAG)](ai-rag-okf.md) for GraphRAG, LightRAG, PageIndex vectorless retrieval, Cache-Augmented Generation, and persistent agent memory (`Mem0`, `Graphiti`, `Letta`).

## Full-Stack AI APIs: FastAPI and TypeScript Streaming

REST APIs (`16.7%`) and TypeScript (`16.6%`) form the application contract between LLM inference and end users:

- **Streaming UX**: Server-Sent Events (SSE) and WebSockets keep Time-To-First-Token (TTFT) responsive while emitting structured partial tool states.
- **Idempotency and Rate-Limit Resilience**: Exponential backoff with jitter, multi-provider fallbacks (`LiteLLM`), and durable job queues for long-running agent tasks.

## Curated References and Frameworks

- **(2026)** [LangChain and LangGraph Documentation](https://docs.langchain.com/oss/python/langchain/overview) 🌟 - Industry-wide Python/TypeScript framework for stateful agent graphs, tool orchestration, and RAG pipelines.
- **(2026)** [PydanticAI Official Documentation](https://pydantic.dev/docs/ai/overview) 🌟 - Model-agnostic Python agent framework built by the Pydantic team with type-safe outputs and native OTel tracing.
- **(2026)** [LlamaIndex Documentation](https://developers.llamaindex.ai/llamaparse) 🌟 - Data-framework specializing in document ingestion, agentic RAG workflows, and structured knowledge indexing.
- **(2026)** [Haystack by deepset](https://haystack.deepset.ai) 🌟 - Modular open-source orchestration framework for production hybrid search and customizable RAG pipelines.
- **(2026)** [Qdrant Vector Database Documentation](https://qdrant.tech/documentation) 🌟 - High-performance Rust vector search engine supporting hybrid dense/sparse queries and payload filtering.
- **(2026)** [Model Context Protocol (MCP) Specification](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro) 🌟 - Open standard connecting AI applications and agents to external tools, APIs, and data sources.
  - **(2026)** [LangGraph Runtime v1.2.25](https://github.com/langchain-ai/langgraph/releases/tag/1.2.25) 🌟 - Fixes live tool-event streaming via stream_mode='tools' and ensures deterministic message ID assignment prior to checkpoint persistence.
  - **(2026)** [LangGraph Runtime v1.2.24](https://github.com/langchain-ai/langgraph/releases/tag/1.2.24) 🌟 - Targeted patch fixing message-clearing sentinel handling in delta reducers and None checkpoint recovery in DeltaChannel.
  - **(2026)** [LangGraph Runtime v1.2.23](https://github.com/langchain-ai/langgraph/releases/tag/1.2.23) 🌟 - Aligns Send-dispatched tool-call state semantics with standard graph edges and eliminates race conditions in dynamic schemas.
  - **(2026)** [LangGraph Runtime v1.2.22](https://github.com/langchain-ai/langgraph/releases/tag/1.2.22) 🌟 - Fixes thread-isolated child subgraph streaming and introduces five Pregel execution-engine performance optimizations.
  - **(2026)** [LangGraph Checkpoint Postgres (v3.2.1)](https://github.com/langchain-ai/langgraph/releases/tag/checkpointpostgres%3D%3D3.2.1) 🌟 - PostgreSQL-backed checkpoint and storage saver release providing synchronous and asynchronous state persistence for LangGraph agent workflows.
  - **(2026)** [LangGraph Checkpoint Core (v4.3.2)](https://github.com/langchain-ai/langgraph/releases/tag/checkpoint%3D%3D4.3.2) 🌟 - Foundational Python package defining base checkpoint saver interfaces and in-memory persistence primitives for LangGraph state graphs.
  - **(2026)** [Pydantic AI v2.79.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.79.0) 🌟 - Major feature release introducing media size limits, file conversion, MCP lazy connections, durable CodeMode replay guards, and Pax plan/fork modes.
  - **(2026)** [Pydantic AI v2.78.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.78.0) 🌟 - Release refining capability workspace attachment order, routing agent-graph polling waits through durable sleep, and expanding Pax TUI input configuration.
  - **(2026)** [Pydantic AI v2.77.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.77.0) 🌟 - Release improving Temporal retry semantics for FallbackModel chains, adding dedicated sampling ConcurrencyLimiter support, and enforcing durable ToolReturn schemas.
  - **(2026)** [Pydantic AI v2.75.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.75.0) 🌟 - Security and control-flow release adding workspace authority isolation in RepoContext/Skills/Memory, structured fallback errors, and Temporal ExternalEventWaiter.
  - **(2026)** [Pydantic AI v2.74.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.74.0) 🌟 - Major capability release adding core ComputerTool contracts across sandbox backends, CDPBrowser harness support, GPT-6.2 prompt caching, and an OTel baggage security fix.
  - **(2026)** [Pydantic AI v2.73.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.73.0) 🌟 - Release adding DeprecatedModelWarning diagnostics, OpenAI Responses transformation telemetry, openai >= 3.50.0 floor, and Agent.override capabilities.
  - **(2026)** [Pydantic AI v2.71.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.71.0) 🌟 - Adds DeferredToolRequests.validated_args for accurate human-in-the-loop tool approvals, European StavProvider inference gateway support, Otari provider, and MCP StackOne auth alignment.
