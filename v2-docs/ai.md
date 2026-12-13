---
type: curation-hub
okf_version: "0.3"
name: "Artificial Intelligence"
dimension: "AI"
resource_count: 125
fresh_2025_2026_count: 82
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai.md"
description: "Top AI resources for 2026, AI-ranked: Claude Academy (Anthropic), Claude Code Templates and more — curated Cloud Native tools, guides and references."
---
# Artificial Intelligence

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ai/).

!!! info "Architectural Context"
    Detailed reference for Artificial Intelligence in the context of AI.

!!! abstract "Deep-Dive Topic Pages"
    [Enterprise AI Platforms](enterprise-ai-platforms.md) · [AI Agents & MCP](ai-agents-mcp.md) · [RAG, OKF & Knowledge](ai-rag-okf.md) · [MLOps & GPU Scheduling](mlops.md) · [AI Courses & E-Learning](elearning.md) · [LLMs & Assistants](chatgpt.md) · [K8s Operators](kubernetes-operators-controllers.md)

## The AI Engineering Big Picture: From Prompts to MCP Agents

!!! info "Serverless, Managed Cloud, Hybrid Cloud-plus-K8s and Sovereign AI Stack"
    Every AI Engineering journey starts with a single `prompt` — and before you know it, you are operating stateful `MCP` and `A2A` agent fleets with hybrid RAG, zero-trust guardrails, and evaluation gates. Crucially, **Ring 4 (`AI Platform Layer`) is a 4-mode continuum, not an all-or-nothing Kubernetes choice**: teams can run **100% Serverless/Edge** or **Managed Cloud AI with zero Kubernetes**, attach **optional Kubernetes compute targets** to managed platforms (`Foundry + AKS`, `Bedrock/SageMaker + EKS`, `Vertex AI + GKE`, `watsonx + OpenShift`, `Snowflake SPCS`), or run **100% self-hosted sovereign Kubernetes** converging directly onto [The DevOps Big Picture](devops.md) (`Platform Layer` and `Day 2 Operations`).

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-visual" markdown="1">

[![From Prompts to MCP Agents: The AI Engineering Big Picture — click to view full-page diagram](images/ai-big-picture.svg){: .devops-stack-image .devops-stack-image--ai }](images/ai-big-picture.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram" }

  </div>
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Serverless · Managed Cloud · Hybrid Cloud+K8s · Sovereign K8s · 5 Layers</span>

[🔍 Open Full-Page Diagram ↗](images/ai-big-picture.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-guide" markdown="1">

<details class="devops-stack-details" markdown="1">
<summary class="devops-stack-summary">📋 Layer-by-Layer AI Production Breakdown (Click to expand all 5 layers)</summary>

- 🧠 **Ring 1 — LLM Core** ([Core AI and Models](ai-eng-core-stack.md) · [Artificial Intelligence](ai.md) · [LLMs and Assistants](chatgpt.md)) — *“It worked in the playground.”*
    - **Frontier API Models**: `OpenAI` (`GPT` / `o-series`), `Anthropic` (`Claude`), `Google DeepMind` (`Gemini`), `Mistral AI`, and `xAI` (`Grok`).
    - **Open-Weight & Local Models**: `Meta Llama`, `DeepSeek`, `Qwen`, `Google Gemma`, `Mistral / Mixtral`, `IBM Granite`, `Microsoft Phi`, and local runtimes (`Ollama`, `llama.cpp`).
    - **Structured Contracts & Streaming**: Tokenization and long-context management, system prompt design, `Pydantic` / JSON Schema constrained decoding, embeddings, `SSE` / WebSocket token streaming, prompt/KV caching, and native function/tool calling.
- 📚 **Ring 2 — RAG & Memory** ([RAG, OKF and GraphRAG](ai-rag-okf.md) · [App Frameworks and Vector DBs](ai-eng-app-frameworks.md)) — *“Why did RAG retrieve the 2021 policy?”*
    - **Ingestion & Hybrid Search**: Layout-aware PDF/document parsing (`Docling`, `Unstructured`, `LlamaParse`), semantic chunking, `BM25` lexical + dense vector hybrid retrieval, and cross-encoder rerankers (`Cohere Rerank`, `BGE`).
    - **Vector & Hybrid Databases**: `Qdrant`, `Weaviate`, `Milvus`, `Pinecone`, `Chroma`, `PostgreSQL pgvector` (`Supabase`, `Neon`, `CloudSQL`, `RDS`), `Elasticsearch / OpenSearch`, and `Redis` ([Databases](databases.md)).
    - **Advanced Grounding & Stateful Memory**: `GraphRAG` and `LightRAG` (`Neo4j`), vectorless hierarchical `PageIndex`, Cache-Augmented Generation (`CAG`), `Open Knowledge Format (OKF)`, and persistent agent memory (`Mem0`, `Graphiti`, `Letta`).
- 🤖 **Ring 3 — AI & MCP Agents** ([AI Agents and MCP](ai-agents-mcp.md) · [AI Engineering Hub](ai-engineering.md)) — *“The agent called the tool 47 times.”*
    - **Model Context Protocol (`MCP`) & `A2A`**: `MCP` tool/resource servers, remote Streamable-HTTP `MCP` gateways, typed OpenAPI/JSON tool schemas, and cross-vendor `Agent2Agent (A2A)` discovery and delegation.
    - **Agent Orchestration SDKs**: `LangGraph` / `LangChain`, `PydanticAI`, `Google Agent Development Kit (ADK)`, `AWS Strands Agents`, `Microsoft Agent Framework` (`AutoGen` + `Semantic Kernel`), `LlamaIndex Workflows`, `CrewAI`, and `OpenAI Agents SDK`.
    - **Sandboxes, HITL & Durable Execution**: Isolated code/browser sandboxes (`E2B`, `Modal Sandboxes`, `Cloudflare Sandboxes`, `Firecracker` MicroVMs, K8s `Agent Sandboxes`), human-in-the-loop approval gates, and durable workflow engines (`Temporal`, `Inngest`, `Restate`, `Dapr`).
- 🏛️ **Ring 4 — AI Platform Layer: The 4-Mode Execution Continuum** ([Enterprise AI Platforms](enterprise-ai-platforms.md) · [Cloud, Docker and K8s AI](ai-eng-infra-cloud.md)) — *“Serverless API, Hybrid, or Full K8s? Pick per workload.”*
    - **Mode 1 — Pure Serverless, Edge & Inference API Clouds *(Zero Kubernetes)***: Instant pay-per-token or scale-to-zero execution with zero cluster ops — **`Cloudflare Agents Platform`** (`Workers AI` + `Durable Objects`), **`Vercel AI`** (`AI SDK` + `Fluid Compute`), **`Modal`**, **`Baseten`**, **`Together AI`**, **`Fireworks AI`**, **`Groq`**, **`Replicate`**, **`DeepInfra`**, **`RunPod Serverless`**, **`Supabase` / `Neon`**, and **`Firebase Genkit / AI Logic`** ([Serverless](serverless.md) · [Neoclouds](neoclouds.md)).
    - **Mode 2 — Managed Cloud & Lakehouse AI in Serverless Mode *(Zero Kubernetes — Default for 80% of Enterprise Apps)***: Fully managed model catalogs, RAG indexing, agent state/memory, and guardrails with zero cluster management — **`Microsoft Azure AI Foundry`** (`Foundry Agent Service` + `Foundry IQ`), **`Amazon Bedrock`** (`Bedrock AgentCore` + `Knowledge Bases`), **`Google Cloud Vertex AI`** (`Vertex AI Agent Engine` + `Gemini Enterprise`), **`IBM watsonx` SaaS**, **`OCI Generative AI`**, **`Databricks Mosaic AI`**, **`Snowflake Cortex AI`**, **`BigQuery / AlloyDB AI`**, and **`Palantir AIP`**.
    - **Mode 3 — Hybrid Managed Control Plane + Optional Kubernetes Compute *(Best of Both Worlds)***: Keep centralized governance, evals, guardrails, and model routing in the managed cloud platform while attaching **Kubernetes clusters** for private VPC data, open-weight GPU economics, or co-located internal microservices:
        - **Microsoft Azure (`Foundry` + `AKS` / `Azure Arc` / `KAITO`)**: Attach **`AKS`** or **`Azure Arc-enabled Kubernetes`** (on-prem / edge / multi-cloud) as Foundry/Azure ML compute targets, serve open weights via **`KAITO`** (CNCF Sandbox), or run `Microsoft Agent Framework` / `kagent` pods in AKS calling Foundry endpoints.
        - **AWS (`Bedrock` / `SageMaker` + `Amazon EKS`)**: Run **`SageMaker HyperPod on EKS`** (AWS-managed resilient GPU nodes inside your EKS control plane), deploy **`Strands Agents`** portably across `Bedrock AgentCore` or `EKS`, and expose private EKS services to Bedrock agents via **`AgentCore MCP Gateway`** and **`ACK`**.
        - **Google Cloud (`Vertex AI` + `GKE`)**: Deploy **`Google ADK`** agents to `Vertex AI Agent Engine`, `Cloud Run`, or **`GKE`** (`Autopilot` / `Standard` + Workload Identity), and pair self-hosted `vLLM` / `llm-d` on **`GKE Inference Gateway`** (KV-cache-aware routing) with Vertex **`Model Armor`** guardrails.
        - **IBM, Snowflake, Databricks & Cohere Hybrid Options**: **`IBM watsonx`** runs natively on **Red Hat OpenShift** (`IBM Software Hub`) on-prem or cloud; **`Snowflake Snowpark Container Services (SPCS)`** runs managed Kubernetes-backed GPU containers (`vLLM` / `Ray`) next to `Cortex AI`; **`Cohere North`** and **`Baseten Self-Hosted`** deploy directly into private customer Kubernetes VPCs.
    - **Mode 4 — Full Self-Hosted & Sovereign Kubernetes AI *(100% K8s — Bridges Directly to [The DevOps Big Picture](devops.md) Ring 4)***: Zero cloud-control-plane dependency for air-gapped, defense, financial, EU sovereign, or 24/7 high-saturation GPU fleets — **`Red Hat OpenShift AI (RHOAI)`** ([OpenShift 5](ocp5.md)), **`Kubeflow`**, **`KubeRay`**, **[Kubernetes](kubernetes.md) Gateway API Inference Extension**, disaggregated serving (`vLLM`, `llm-d`, `SGLang`, `KServe`, `NVIDIA NIM / Dynamo`), and K8s GPU scheduling (`DRA`, `Kueue`, `Volcano`, `GPU Operator`, `KAI Scheduler`) ([MLOps](mlops.md) · [Neoclouds Stack](neoclouds-architecture-stack.md)).
    - **Cross-Cutting AI Gateways & Zero-Trust Agent IAM *(Spans Modes 1–4)***: Multi-provider routing, semantic fallbacks, and budget enforcement (`LiteLLM`, `Portkey`, `Kong AI Gateway`, `Envoy AI Gateway`, `Cloudflare AI Gateway`) + agent identities and document-level RAG RBAC (`Microsoft Entra Agent ID`, `AWS IAM Identity Center`, `GCP IAM`, `OPA` / `Kyverno`).
- 🛡️ **Ring 5 — LLMOps & Evals** ([Production Evals and Observability](ai-eng-prod-evals.md) · [Monitoring and OpenTelemetry](monitoring.md) · [FinOps](finops.md) · [EU Sovereign Cloud](eu-sovereign-cloud.md)) — *“Who burned €40k in tokens overnight?”*
    - **Automated Evals & CI Regression Gates**: Dataset-driven LLM-as-a-judge, RAG triad, and tool-trajectory testing in CI/CD via `Promptfoo`, `DeepEval`, `Ragas`, `Braintrust`, and `Inspect AI`.
    - **GenAI Observability & Distributed Tracing**: `OpenTelemetry` GenAI semantic conventions, trace/span inspection, and prompt versioning with `Arize Phoenix`, `LangSmith`, `Langfuse`, `Helicone`, and `Datadog LLM Observability`.
    - **Guardrails, Compliance & Token FinOps *(Extends [The DevOps Big Picture](devops.md) Day 2 Operations)***: Real-time PII redaction and prompt-injection shields (`NeMo Guardrails`, `Llama Guard`, `Guardrails AI`, `Lakera`), red teaming (`Garak`, `PyRIT`), semantic caching, provider failover, `EU AI Act` audit trails, and per-tenant token / GPU FinOps (`OpenCost`, `LiteLLM` budgets).

??? tip "Decision Guide: Why and When to Combine Managed AI Platforms with Kubernetes (Mode 2 vs Mode 3 Hybrid vs Mode 4)"
    Almost every major managed AI platform (`Azure AI Foundry`, `AWS Bedrock + SageMaker`, `Google Vertex AI`, `IBM watsonx`, `Snowflake Cortex`, `Cohere North`) deliberately offers **both** a Zero-K8s Serverless runtime **and** a Kubernetes execution target:

    - **Stay in Mode 1 / Mode 2 (Zero Kubernetes)** when shipping fast with frontier APIs, variable/spiky traffic, standard RAG, and lean application teams — managing GPU drivers and K8s operators adds undifferentiated overhead.
    - **Step into Mode 3 (Hybrid Managed Platform + Kubernetes Compute)** when you want turnkey cloud governance, evals, and model catalogs **plus** one or more of these five production requirements:
        1. **Data Sovereignty, Private VPCs & Edge/On-Premises (`Foundry + Azure Arc`, `watsonx + OpenShift`, `Cohere North`)**: Sensitive prompts, weights, or regulated healthcare/financial/EU datasets cannot traverse multi-tenant public endpoints.
        2. **40–70% Lower Unit Cost at Sustained 24/7 Token Volume (`AKS + KAITO`, `GKE Inference Gateway + llm-d`, `EKS + vLLM`)**: Keep spiky frontier reasoning on pay-per-token APIs while offloading high-volume steady open-weight inference (`Llama`, `Qwen`, `DeepSeek`, `Mistral`) onto dedicated GPU node pools.
        3. **Low-Latency Co-Location with Internal Microservices & `MCP` Tool Servers**: Run agents (`ADK`, `Strands`, `Microsoft Agent Framework`) and internal `MCP` servers inside the exact same `AKS` / `EKS` / `GKE` / `OpenShift` cluster as private gRPC services, Kafka streams, and databases without public egress.
        4. **Custom Hardware, Fine-Tuning & Distributed GPU Fault Recovery (`SageMaker HyperPod on EKS`, `DRA`, `Kueue`)**: Multi-node training/RLHF, MIG/time-sliced GPUs, custom CUDA kernels, or KV-cache-aware prefix routing.
        5. **Long-Running Stateful Sandboxes & Custom Runtimes**: Agentic coding, browser automation, or container workloads exceeding serverless memory, network, or session-timeout limits.
    - **Choose Mode 4 (100% Self-Hosted Sovereign K8s)** for disconnected/air-gapped defense and sovereign clouds (`OpenShift AI`, Euro/Neocloud bare-metal K8s) requiring zero public cloud control-plane dependency.

</details>

  </div>
</div>


## Architectural Blueprint: The 48-Concept AI Atlas (AI-Agnostic Map from Foundations to Production)

!!! info "Interactive Source and Vendor-Neutral Expansion (Inspired by Mapa de la IA)"
    This canonical reference adapts and expands the interactive 48-concept hexagonal atlas **[Mapa de la IA (`claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq`)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)** into a **100% AI-agnostic, multi-cloud, and Kubernetes-ready architecture guide**. While the original artifact foregrounds selected Claude/Anthropic (`Contextual Retrieval`, `Skills`, `Claude Code`, `Prompt Caching`) and Microsoft Azure (`Azure Container Apps`, `Azure AI Foundry`) implementations, every layer below provides **vendor-neutral primitives alongside equivalents across OpenAI, Google Gemini, Mistral, open-weight models (`Llama`, `DeepSeek`, `Qwen`), AWS, GCP, and Kubernetes**. Watch the companion **[27-Part Video Masterclass on `@nubenetes`](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw)** or listen to the **[26-Minute Deep Dive Podcast](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA)**.

<div class="ai-atlas-app" data-atlas-default="orq" data-svg-href="/images/nubenetes_ai_concept_atlas_48_hexagons.svg" markdown="1">
  <div class="ai-atlas-fallback" markdown="1">

[![The 48-Concept AI Atlas — AI-Agnostic Map from Foundations to Production by Nubenetes](/images/nubenetes_ai_concept_atlas_48_hexagons.svg)](/images/nubenetes_ai_concept_atlas_48_hexagons.svg)

*Interactive Inspiration: [Mapa de la IA (`#orq` Multi-Agent Orchestration)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq) · Expanded AI-Agnostic &amp; Cloud Native Synthesis by Nubenetes.*

  </div>
</div>

<center markdown="1">

[![Hardening Enterprise AI Beyond the Demo — 26-Minute NotebookLM Deep Dive Podcast covering The 48-Concept AI Atlas by Nubenetes](/images/nubenetes_ai_atlas_podcast_cover.svg){: .devops-stack-image .devops-stack-image--16x9 }](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA){: .devops-stack-link .devops-stack-link--video target="_blank" rel="noopener noreferrer" title="Listen to the 26-Min Deep Dive Podcast on YouTube (@nubenetes)" }

*Click the cover above to listen to the 26-minute NotebookLM Deep Dive Podcast on YouTube (`@nubenetes`).*

</center>

**Companion Video Masterclass &amp; Audio Debate (`@nubenetes`)**: [⭐ **27-Part AI Concept Atlas Playlist (1 Podcast + 6 Deep Dives + 20 Shorts)**](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw) · [🎙️ **26-Min Deep Dive Podcast**](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA) · [🎥 **All Nubenetes Tracks**](/videos/)

??? note "Expand Printable Full-Text Reference (10-Step Learning Route and All 48 Concepts)"

    **The 10-Step Learning Route from Fundamentals to Production**

    The dashed path across the hexagonal continent defines a recommended progressive sequence from core mechanics to hardened APIs:

    1. **Machine Learning (`ML`)** — Statistical pattern learning from labeled/unlabeled datasets before deep neural architectures.
    2. **Large Language Models (`LLM`)** — Foundation autoregressive/transformer models predicting next tokens at web scale.
    3. **Tokens and Context (`Tok`)** — Subword billing/compute units and finite working-memory windows (`128k`–`2M` tokens) with attention-dilution limits.
    4. **Prompt Engineering (`Pr`)** — System instructions, few-shot examples, delimiters, and explicit task decomposition.
    5. **Retrieval-Augmented Generation (`RAG`)** — Injecting verified, timely domain documents into inference time instead of baking facts into weights.
    6. **Tool Use (`Tool`)** — Schema-validated function calling enabling models to query databases, APIs, and internal workflows.
    7. **Agents (`Ag`) and Multi-Agent Orchestration (`Orq` / `#orq`)** — Autonomous Observe→Plan→Act loops scaling into coordinated specialist graphs when single-context loops saturate.
    8. **Evaluations (`Eval`)** — Automated regression datasets, assertion suites, and LLM-as-a-judge gates before and after shipping prompts.
    9. **Prompt Injection Defense (`Inj`)** — Untrusted-data isolation, least-privilege tool scoping, and OWASP guardrails against hijacked instructions.
    10. **APIs, Caching, Containers and Production (`API`)** — Hardened REST/SSE gateways, prompt/KV caching, container packaging, and serverless or Kubernetes orchestration.

    **Complete 8-Region, 48-Concept AI-Agnostic Reference**

    **Region 1 — Foundations (6 Concepts)**

    1. **`ML` — Machine Learning**: Supervised, unsupervised, and reinforcement learning algorithms that extract statistical decision boundaries from data ([Google ML Crash Course](https://developers.google.com/machine-learning/crash-course)). Deep dive: [Artificial Intelligence](ai.md) and [MLOps](mlops.md).
    2. **`NN` — Neural Networks**: Multi-layer weighted graphs trained via backpropagation and gradient descent that learn non-linear representations across text, vision, and telemetry.
    3. **`Tr` — Transformers**: Self-attention sequence architecture introduced in *Attention Is All You Need* replacing sequential RNN bottlenecks with parallel GPU context modeling ([Hugging Face Transformers](https://huggingface.co/docs/transformers/index)).
    4. **`LLM` — Large Language Models**: Billion-parameter transformer models pretrained on internet corpora and aligned via SFT/RLHF/DPO for general reasoning, coding, and synthesis.
    5. **`Tok` — Tokens and Context Windows**: Tokenizers split text into ~0.75-word pieces driving API cost and latency; longer context windows do not eliminate "lost-in-the-middle" degradation, motivating deliberate context curation.
    6. **`Emb` — Embeddings**: Dense floating-point vectors (`768`–`3072` dims) encoding semantic similarity so search systems match intent rather than exact keywords ([OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings), [Gemini Embeddings](https://ai.google.dev/gemini-api/docs/embeddings)).

    **Region 2 — Models and Selection (6 Concepts)**

    1. **`Cla` — Claude (Anthropic)**: Opus, Sonnet, and Haiku family known for strong software engineering, instruction adherence, extended thinking, and long-horizon agentic coding ([Anthropic Docs](https://docs.anthropic.com/en/docs/welcome)).
    2. **`Gem` — Gemini (Google DeepMind)**: Natively multimodal frontier models (`Pro`, `Flash`, `Flash-Lite`) with multi-million-token context windows and native audio/video understanding ([Gemini API Docs](https://ai.google.dev/gemini-api/docs)).
    3. **`GPT` — GPT and o-Series (OpenAI)**: General-purpose multimodal frontier models paired with test-time reasoning `o`-series / reasoning-effort tiers ([OpenAI API Docs](https://platform.openai.com/docs/overview)).
    4. **`Mis` — Mistral AI**: European frontier and open-weight models (`Mistral Large`, `Codestral`, `Pixtral`, `Mixtral`) balancing multilingual strength and sovereign hosting ([Mistral Docs](https://docs.mistral.ai/)).
    5. **`Open` — Open-Weight and Local Models**: Transparent-weight models (`Meta Llama`, `DeepSeek`, `Qwen`, `Gemma`, `Phi`, `IBM Granite`) runnable on private GPUs via [vLLM](https://docs.vllm.ai/en/latest/), [SGLang](https://docs.sglang.ai/), or [Ollama](https://ollama.com/) for zero external data egress.
    6. **`Pick` — Model Routing and Selection**: Tiered routing sending classification/extraction to fast small models, complex architecture/coding to frontier models, and bulk steady-state workloads to quantized open weights via [LiteLLM](https://docs.litellm.ai/docs/) or Envoy AI Gateway.

    **Region 3 — Model Interaction and Reasoning (5 Concepts)**

    1. **`Pr` — Prompt Engineering**: Writing unambiguous system roles, constraints, negative examples, and verification criteria ([Anthropic Prompt Library](https://docs.anthropic.com/en/prompt-library/library), [OpenAI Prompt Engineering](https://platform.openai.com/docs/guides/prompt-engineering)).
    2. **`Ctx` — Context Engineering**: Treating the entire prompt payload (system prompt, memory, retrieved chunks, tool definitions, history compaction) as scarce runtime RAM rather than ad-hoc chat text.
    3. **`JSON` — Structured Outputs**: Enforcing strict JSON Schema / grammar-constrained decoding (`Pydantic`, `response_format`) so downstream microservices never break on prose wrapper text.
    4. **`Rsn` — Reasoning (Extended Thinking)**: Allocating explicit hidden scratchpad/test-time compute tokens (`Claude Extended Thinking`, `OpenAI Reasoning Effort`, `Gemini Thinking`) for multi-step math, code refactoring, and architecture reviews.
    5. **`MM` — Multimodal**: Single-pass inference over interleaved text, codebases, diagrams, PDFs, audio, and video streams without fragile OCR pre-pipelines.

    **Region 4 — Knowledge and RAG (5 Concepts)**

    1. **`RAG` — Retrieval-Augmented Generation**: Grounding answers on private, auditable enterprise corpora with inline source citations; explore full patterns in [AI RAG, OKF and GraphRAG](ai-rag-okf.md).
    2. **`Vec` — Vector Search**: Approximate Nearest Neighbor (`HNSW`, `IVF-PQ`) similarity lookups inside dedicated or converged engines ([Qdrant](https://qdrant.tech/documentation/), [Weaviate](https://weaviate.io/developers/weaviate), [Milvus](https://milvus.io/docs), [pgvector](https://github.com/pgvector/pgvector)).
    3. **`Hyb` — Hybrid Search**: Merging dense vector semantics with sparse `BM25` lexical matching (plus Reciprocal Rank Fusion and cross-encoder rerankers) so exact SKUs, error codes, and YAML keys never get missed.
    4. **`Chk` — Chunking**: Structure-aware document segmentation preserving Markdown headings, code blocks, tables, and hierarchical parent context (`Docling`, `LlamaParse`, `Unstructured`).
    5. **`CR` — Contextual Retrieval (and GraphRAG / OKF)**: Prepending document-level situational context to each chunk before indexing (pioneered by Anthropic's [Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)), complemented vendor-neutrally by **GraphRAG**, hierarchical vectorless indexes, and **Open Knowledge Format (`OKF`)** metadata envelopes.

    **Region 5 — Agents and Multi-Agent Orchestration (9 Concepts)**

    1. **`Ag` — What Is an Agent?**: Unlike static workflow chains, an agent autonomously perceives environment state, reasons over a goal, invokes tools, inspects errors, and iterates until completion criteria pass ([Anthropic: Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)).
    2. **`Tool` — Tool Use (Function Calling)**: Declarative JSON schemas bridging model reasoning to deterministic read/write APIs with explicit validation and human-in-the-loop (HITL) approvals for mutating calls.
    3. **`MCP` — Model Context Protocol**: Open client-server protocol ([modelcontextprotocol.io](https://modelcontextprotocol.io/introduction)) standardizing how *any* host (`Claude`, `Gemini CLI`, `Antigravity`, `Cursor`, `VS Code`, `LangGraph`, `ADK`) connects securely to external tools, prompts, and resources.
    4. **`Orq` (`#orq` Spotlight) — Multi-Agent Orchestration**: Multiple specialist agents splitting a complex workflow under an orchestrator agent or deterministic state graph. **Key Trade-off (`Mapa de la IA #orq`)**: multi-agent architectures consume *significantly more tokens* and latency than a single well-tooled agent. They are only justified when hitting **context window saturation**, true **parallel exploration**, or **domain/permission isolation** — and systems should be split **by context boundary, not by arbitrary task type** ([Claude Multi-Agent Systems](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them), [Anthropic Multi-Agent Research System](https://www.anthropic.com/engineering/multi-agent-research-system)). Deep dive: [AI Agents and MCP](ai-agents-mcp.md).
    5. **`LG` — LangGraph (and Graph Orchestrators)**: Stateful cyclic graph frameworks ([LangGraph](https://langchain-ai.github.io/langgraph/)) adding durable checkpoints, human pause/resume interrupts, and deterministic branching — alongside `PydanticAI`, `AWS Strands Agents`, `Microsoft Agent Framework`, and `Temporal`.
    6. **`ADK` — Google Agent Development Kit (and Vendor SDKs)**: Modular multi-agent frameworks like [Google ADK](https://google.github.io/adk-docs/), `OpenAI Agents SDK`, and `Claude Agent SDK` supporting `Agent2Agent (A2A)` delegation, streaming audio/video, and portable Cloud Run / GKE / Vertex deployment.
    7. **`Sk` — Skills (`SKILL.md` and `AGENTS.md`)**: Reusable, lazy-loaded procedural instruction bundles (Anthropic Agent Skills, Antigravity `SKILL.md`, cross-agent `AGENTS.md`) injecting domain runbooks on demand without permanently bloating the system prompt.
    8. **`Mem` — Agent Memory**: Separating short-term scratchpad/session state (`Redis`, checkpoints) from persistent episodic, semantic, and procedural memory (`PostgreSQL`, `Mem0`, `Graphiti`, `Letta`) with explicit retention and tenant isolation.
    9. **`Code` — Coding Agents**: Terminal and IDE agents (`Claude Code`, `Gemini CLI`, `Antigravity`, `OpenAI Codex CLI`, `GitHub Copilot`, `Cursor`) operating inside isolated sandboxes (`Docker`, `gVisor`, `E2B`) with repo tools, test runners, and PR gates.

    **Region 6 — Evaluation and Observability (4 Concepts)**

    1. **`Eval` — Automated Evaluations**: Versioned golden datasets measuring functional accuracy, schema validity, tool-call trajectories, latency, and cost on every PR via [Promptfoo](https://www.promptfoo.dev/docs/intro/), [DeepEval](https://docs.confident-ai.com/), [Ragas](https://docs.ragas.io/en/stable/), and [Inspect AI](https://inspect.ai-safety-institute.org.uk/). See [Production Evals and Observability](ai-eng-prod-evals.md).
    2. **`Jdg` — LLM as a Judge**: Calibrated rubric-based grading using an independent evaluator model (validated periodically against human golden labels to curb length and self-preference bias).
    3. **`Obs` — Observability and Tracing**: Capturing hierarchical prompt, retrieval, tool-call, latency, and token-cost spans via [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/), [Langfuse](https://langfuse.com/docs), [Arize Phoenix](https://docs.arize.com/phoenix), or [LangSmith](https://docs.smith.langchain.com/).
    4. **`Hal` — Hallucinations**: Mitigating ungrounded fabrication via strict citation constraints, hybrid RAG + reranking, abstention ("I don't know") calibration, and automated faithfulness checks.

    **Region 7 — Security, Risk and Ethics (6 Concepts)**

    1. **`Inj` — Prompt Injection**: Direct and *indirect* instruction hijacking embedded inside web pages, emails, tickets, or retrieved RAG chunks; mitigated by untrusted-content boundaries, dual-LLM checks, and deterministic permission policies.
    2. **`T10` — OWASP Top 10 for LLM Applications**: Industry vulnerability taxonomy covering Prompt Injection (`LLM01`), Sensitive Information Disclosure, Supply Chain Risks, Data Poisoning, and Excessive Agency ([OWASP GenAI Security](https://genai.owasp.org/llm-top-10/)).
    3. **`ASI` — Agentic AI Risks and Sandboxing**: Constraining blast radius when agents gain write/shell/network tools using [gVisor](https://gvisor.dev/docs/)/Firecracker sandboxes, scoped OAuth2/OIDC tokens (`SPIFFE`), and human approval for irreversible actions ([OWASP Agentic Security](https://genai.owasp.org/)).
    4. **`RMF` — NIST AI Risk Management Framework**: Govern, Map, Measure, and Manage lifecycle controls for continuous enterprise AI risk posture ([NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)).
    5. **`EU` — EU AI Act**: Risk-tiered European regulation (prohibited uses, high-risk conformity, GPAI transparency, synthetic-media disclosure, and compute/audit obligations) shaping sovereign deployments ([EU AI Act Service Desk](https://artificialintelligenceact.eu/)).
    6. **`Eth` — AI Ethics and Responsible Governance**: Fairness, bias auditing, transparency, copyright provenance, environmental compute awareness, and meaningful human oversight ([UNESCO Ethics of AI](https://www.unesco.org/en/artificial-intelligence/recommendation-ethics)).

    **Region 8 — Production, FinOps and Cloud Native Runtime (7 Concepts)**

    1. **`API` — AI Gateways and Inference APIs**: Centralized authentication, rate limits, fallback routing, token budgets, and audit logs across providers via [Envoy AI Gateway](https://aigateway.envoyproxy.io/), [LiteLLM Proxy](https://docs.litellm.ai/docs/proxy/quick_start), [Kong AI Gateway](https://docs.konghq.com/gateway/latest/ai-gateway/), or managed gateways.
    2. **`Cch` — Prompt and KV Caching**: Reusing static prefixes (long system prompts, schemas, repos) via Anthropic `cache_control`, OpenAI/Gemini automatic prefix caching, or self-hosted `vLLM` Automatic Prefix Caching (`APC`) to cut TTFT and input token costs by `50–90%`.
    3. **`Bat` — Asynchronous Batch Processing**: Offloading non-interactive bulk workloads (evals, catalog classification, overnight summarization) to asynchronous Batch APIs (`Anthropic`, `OpenAI`, `Gemini`, `Vertex`, `Bedrock`) at ~`50%` lower token cost.
    4. **`OCI` — Containers**: Immutable [Docker](https://docs.docker.com/) / OCI packaging bundling Python/Node orchestrators, MCP servers, and CUDA/vLLM engines consistently from laptop to cluster.
    5. **`CI` — CI/CD and Eval Gates**: Shipping prompt templates, schemas, and agent graphs with automated lint, unit, security, and eval regression gates before canary promotion ([GitHub Actions](https://docs.github.com/en/actions), [Argo CD](https://argo-cd.readthedocs.io/en/stable/)).
    6. **`Srv` — Serverless Containers**: Running APIs and webhook agents cleanly with scale-to-zero using [Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/overview) (highlighted in *Mapa de la IA*), [Google Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run), or [AWS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html).
    7. **`K8s` — Managed AI Platforms and Kubernetes Fleet Runtime**: Moving from [Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry) serverless agents to hybrid or full **Kubernetes** ([AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks), [EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html), [GKE](https://cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview), [OpenShift AI](https://www.redhat.com/en/technologies/cloud-computing/openshift/openshift-ai)) when private VPCs, GPU fleets (`vLLM`, `KServe`, `Karpenter`), or `MCP` service co-location justify full orchestration. See [Enterprise AI Platforms](enterprise-ai-platforms.md).

### Claude and Anthropic vs. AI-Agnostic Multi-Vendor Equivalents

Use this architectural translation table to adopt every concept from **[Mapa de la IA (`#orq`)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)** without vendor lock-in:

| Capability or Concept | Claude and Anthropic Ecosystem | OpenAI and Google Gemini Equivalents | Open-Weight, Multi-Cloud and Kubernetes Alternatives |
| :--- | :--- | :--- | :--- |
| **Frontier and Reasoning Models (`Cla`, `Rsn`)** | [Claude Opus / Sonnet / Haiku](https://docs.anthropic.com/en/docs/welcome) with Extended Thinking | [OpenAI GPT / o-series](https://platform.openai.com/docs/overview); [Google Gemini Pro / Flash Thinking](https://ai.google.dev/gemini-api/docs) | [Llama](https://www.llama.com/), [DeepSeek](https://github.com/deepseek-ai), [Qwen](https://qwenlm.github.io/), [Mistral](https://docs.mistral.ai/) served on [vLLM](https://docs.vllm.ai/en/latest/) / [SGLang](https://docs.sglang.ai/) |
| **RAG Context Enrichment (`CR`)** | [Anthropic Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (chunk contextualization + BM25) | OpenAI Responses File Search; [Gemini Semantic / Grounding APIs](https://ai.google.dev/gemini-api/docs) | [GraphRAG](https://microsoft.github.io/graphrag/), [OKF](ai-rag-okf.md), [Qdrant Hybrid](https://qdrant.tech/documentation/) + `BGE` / `Cohere` rerankers |
| **Tools and Reusable Skills (`MCP`, `Sk`)** | [Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction) &amp; Claude `SKILL.md` | OpenAI Responses Tools / MCP; [Google ADK Tools](https://google.github.io/adk-docs/) &amp; MCP | Universal [`AGENTS.md`](https://agents.md/), OpenAPI schemas, CNCF/K8s-hosted `MCP` servers |
| **Multi-Agent Orchestration (`#orq`)** | [Claude Agent SDK](https://docs.anthropic.com/en/docs/agent-sdk/overview) &amp; Anthropic Multi-Agent patterns | [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/); [Google ADK](https://google.github.io/adk-docs/) &amp; [A2A](https://a2a-protocol.org/latest/) | [LangGraph](https://langchain-ai.github.io/langgraph/), [AWS Strands](https://strandsagents.com/latest/), [Microsoft Agent Framework](https://github.com/microsoft/agent-framework), [Temporal](https://docs.temporal.io/) |
| **Coding Agents (`Code`)** | [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) (`CLI` / IDE) | [OpenAI Codex](https://openai.com/codex/), [Gemini CLI](https://github.com/google-gemini/gemini-cli), Antigravity | [GitHub Copilot](https://docs.github.com/en/copilot), [Cursor](https://cursor.com/docs), [OpenHands](https://docs.all-hands.dev/) inside Docker/gVisor sandboxes |
| **Prompt Caching and Batch (`Cch`, `Bat`)** | Explicit `cache_control` breakpoints; Anthropic Message Batches | Automatic prefix caching (`OpenAI` &amp; `Gemini` implicit/explicit); Batch APIs | `vLLM` Automatic Prefix Caching (`APC`), `llm-d` KV-cache routing, [Kueue](https://kueue.sigs.k8s.io/docs/overview/) batch queues |
| **Serverless and Managed Agent Runtime (`Srv`, `K8s`)** | Direct Anthropic API, [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html), [Vertex AI](https://cloud.google.com/vertex-ai/docs) | [Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry) &amp; [ACA](https://learn.microsoft.com/en-us/azure/container-apps/overview); Vertex Agent Engine | [Google Cloud Run](https://cloud.google.com/run/docs), [AWS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html), [AKS](https://learn.microsoft.com/en-us/azure/aks/what-is-aks) / [EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html) / [GKE](https://cloud.google.com/kubernetes-engine/docs) / [OpenShift AI](https://www.redhat.com/en/technologies/cloud-computing/openshift/openshift-ai) |

*External Source &amp; Credit: **[Mapa de la IA (`https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq`)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)** · Cross-linked Hubs: [AI Engineering Roadmap](ai-engineering.md) · [AI Agents and MCP](ai-agents-mcp.md) · [AI RAG and OKF](ai-rag-okf.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [Production Evals](ai-eng-prod-evals.md) · [MLOps](mlops.md).*


## AI and Agents

### Environments

#### Cloud Agents

  - **(2025)** [Development Environments for Cloud Agents](https://cursor.com/blog/cloud-agent-development-environments) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Analysis of building custom sandboxes and isolated development runtimes for LLM-based autonomous cloud agents. Discusses secure API mocking, resource isolation, and state rollbacks.
## AI and Orchestration

### Agentic Workflows

#### Command-line Tools

  - **(2025)** [**Google Agents CLI**](https://github.com/google/agents-cli) <span class='md-tag md-tag--info'>⭐ 6272</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-f7881b53" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 8 L 20 2 L 30 3 L 40 9 L 50 5" fill="none" stroke="url(#spark-grad-f7881b53)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[TYPESCRIPT CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — An official command-line tool from Google built to design, test, and deploy agentic AI workflows. Leveraging the Model Context Protocol (MCP) and Google LLM APIs, it facilitates automated task orchestration across local filesystems and remote cloud APIs.
## AI and Platform Engineering

### AI Assistants

#### Developer Productivity

  - **(2024)** [Google Launches Gemini Code Assist, Challenging GitHub Copilot with Generous Free Tier](https://www.xataka.com/robotica-e-ia/google-lanza-misil-github-copilot-su-asistente-programacion-ofrece-mucho-uso-gratuito-que-microsoft) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details Google's launch of Gemini Code Assist, leveraging a vast token context window. Emphasizes integration within internal IDEs and Google Cloud Platform services to challenge the GitHub Copilot ecosystem.
## AI Engineering

### Model Context Protocol

#### Awesome Lists

  - **(2025)** [==Awesome MCP Servers==](https://github.com/punkpeye/awesome-mcp-servers) <span class='md-tag md-tag--info'>⭐ 96865</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-396cb5e3" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 2 L 20 7 L 30 8 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-396cb5e3)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Curator Insight: A community-curated collection of servers implementing the Model Context Protocol. Live Grounding: Aggregates verified integrations linking AI models to tools like relational databases, enterprise APIs, version control providers, and local execution runtimes.
## AWS And AI

  - **(2026)** [AWS builds for more ambitious agents](https://aws.amazon.com/blogs/aws/aws-builds-for-more-ambitious-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — re:Invent 2026 platform announcement introducing Amazon Ergo open-weight model, AWS Greenlight deterministic agent policy enforcement, Bedrock Gateway, Agent IAM, and Graviton5/Trainium3SR agent infrastructure.
  - **(2026)** [AWS incorpora controles de gasto y enrutamiento inteligente en Bedrock para abaratar la inferencia](https://www.datacentermarket.es/inteligencia-artificial/aws-incorpora-controles-de-gasto-y-enrutamiento-inteligente-en-bedrock-para-abaratar-la-inferencia) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Lanzamiento de Amazon Bedrock Gateway y Smart Routing (en gated preview) para gobernar el consumo impredecible de agentes de IA mediante presupuestos estrictos previos a la inferencia por usuario o rol (Okta, Entra ID, IAM) y enrutamiento dinámico por complejidad que reduce el coste de inferencia entre un 40% y un 50%.
  - **(2026)** [AWS lleva los modelos de Anthropic y OpenAI a los centros de datos de sus clientes con AI Factories](https://www.datacentermarket.es/datacenter-infrastructure/aws-lleva-los-modelos-de-anthropic-y-openai-a-los-centros-de-datos-de-sus-clientes-con-ai-factories) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Cobertura de los anuncios de AWS re:Invent 2026 que amplían las alianzas con Anthropic y OpenAI para desplegar modelos avanzados y capacidades agénticas directamente en los centros de datos de los clientes mediante AWS AI Factories y las APIs de Amazon Bedrock, con aislamiento Nitro.
  - **(2026)** [ChatGPT Enterprise now available in AWS Marketplace](https://openai.com/index/chatgpt-enterprise-aws-marketplace) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — OpenAI launches ChatGPT Enterprise (including Chat, ChatGPT Work, Codex, Dots, and Healthcare/Financial Services SKUs) on AWS Marketplace for unified cloud procurement and EDP commitment drawdown.
  - **(2026)** [OpenAI and AWS Expand Partnership at re:Invent 2026](https://openai.com/index/openai-aws-reinvent-2026) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — OpenAI and AWS expand Amazon Bedrock integration with GPT-6 Cyber/Sol/Luna models, Managed Agents, AWS Continuum vulnerability prioritization, and on-prem AWS AI Factories.
## Architecture and Visualization

### Interactive Diagramming

#### AI Integration

  - **(2025)** [Draw.io MCP for Diagram Generation: Why It’s Worth Using](https://thomasthornton.cloud/draw-io-mcp-for-diagram-generation-why-its-worth-using) <span class='md-tag md-tag--warning'>[TYPESCRIPT CONTENT]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Implements the Model Context Protocol (MCP) to dynamically generate and modify Draw.io structures directly via conversational AI interfaces. Seamlessly links large language models with visual blueprint execution, allowing real-time canvas updates and automated layout formatting based on conversational technical specs.
## Artificial Intelligence (1)

### AI Strategy

#### Business Alignment

  - **(2021)** [technologyreview.com: Andrew Ng: Forget about building an AI-first business. Start with a mission 🌟](https://www.technologyreview.com/2021/03/26/1021258/ai-pioneer-andrew-ng-machine-learning-business)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — An interview with AI pioneer Andrew Ng discussing how to correctly align AI investments with business goals. Instead of building superficial 'AI-first' corporate structures, Ng argues for target-driven AI missions that address specific organizational pain points. This framework helps platform engineers and software architects focus tooling on high-impact business systems.
#### Ecosystem Landscapes

  - **(2024)** [mad.firstmark.com: The MAD (ML/AI/Data) Landscape](https://mad.firstmark.com)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The definitive interactive map outlining the modern Machine Learning, AI, and Big Data landscape (MAD). Built and updated regularly, this portal segments thousands of open-source packages and cloud vendors. It is an indispensable dashboard for architects analyzing toolchain consolidation and technology selection.
#### Ecosystem Partnerships

  - **(2024)** [xataka.com: Microsoft no quiere poner todos los huevos en la misma cesta: anuncia una asociación con Mistral AI, la OpenAI de Europa](https://www.xataka.com/robotica-e-ia/microsoft-no-quiere-poner-todos-huevos-cesta-anuncia-asociacion-mistral-ai-openai-europa) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details Microsoft's strategic alliance with French AI startup Mistral AI, expanding model choices on Azure Cloud. It details how the partnership offers developers alternative foundation models like Mistral Large, decreasing vendor lock-in. It illustrates the shifting geopolitical dynamics and cloud distribution wars of foundation models.
#### Hybrid Cloud Infrastructure

  - **(2020)** [cio.com: Make Better AI Infrastructure Decisions: Why Hybrid Cloud is a Solid Fit 🌟](https://www.cio.com/article/350337/make-better-ai-infrastructure-decisions-why-hybrid-cloud-is-a-solid-fit.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — This article evaluates hybrid cloud configurations as the optimal topology for running complex AI and ML workloads. By pairing on-premises GPU compute resources (minimizing high data transfer costs) with public cloud scalability for distributed inference, enterprises optimize their infrastructure spending. It acts as an essential decision framework for infrastructure architects.
#### Socio-technical Impact

  - **(2023)** [businessinsider.es: Los ingenieros de software están aterrorizados ante la posibilidad de ser sustituidos por la IA](https://www.businessinsider.es/tecnologia/ingenieros-software-estan-aterrorizados-posibilidad-ser-sustituidos-ia-1238112) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Investigates the sociotechnical impact and anxieties surrounding the deployment of automated coding assistants within software engineering. It argues that while generative models displace routine syntax boilerplate generation, they elevate the engineer's role to that of a system orchestrator and architectural validator. It defines critical perspectives on long-term developer training.
### Deep Learning

#### Large Language Models

  - **(2024)** [==LLMs-from-scratch==](https://github.com/rasbt/LLMs-from-scratch) <span class='md-tag md-tag--info'>⭐ 107277</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-5746f3ae" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 12 L 20 2 L 30 2 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-5746f3ae)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Curator Insight highlights this acclaimed resource for building a fully functional PyTorch Transformer from scratch. Live Grounding verifies it is an indispensable textbook for AI engineers, laying bare tokenization, self-attention calculations, optimization loops, and model loading mechanics without library abstractions.
### Generative AI Engineering

#### API Integration Patterns

  - **(2023)** [==github.com/openai/openai-cookbook: OpenAI Cookbook==](https://github.com/openai/openai-cookbook) <span class='md-tag md-tag--info'>⭐ 74150</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-e9870985" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 13 L 20 13 L 30 11 L 40 12 L 50 5" fill="none" stroke="url(#spark-grad-e9870985)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official, highly detailed cookbook of integration patterns and code recipes from OpenAI. Live Grounding and Curator Insight rate this as the definitive reference for engineering structured JSON model outputs, semantic embedding databases, low-latency streaming endpoints, and high-throughput bulk operations.
#### Architecture Patterns

  - **(2023)** [youtube: AWS re:Invent 2023 - From hype to impact: Building a generative AI architecture (ARC217)](https://www.youtube.com/watch?v=1Lat8dP7Eq0) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--warning'>[EMERGING]</span> — An advanced AWS architecture session detailing patterns to transition generative AI from experimental concepts to secure, cost-optimized, and low-latency production applications. It covers vector search performance, model endpoint caching, and distributed multi-tenant API routing. This reference is crucial for system engineers designing robust enterprise AI portals.
#### Audio and Speech Synthesis

  - **(2024)** [amazon.science/base-tts-samples](https://www.amazon.science/base-tts-samples) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines Amazon's advanced research in large-scale text-to-speech (TTS) foundation models, presenting audio samples and technical parameters. The system demonstrates emergent properties in synthetic voice naturalness, prosody control, and emotive expression. It outlines the state of the art in developing hyper-realistic speech interfaces.
#### Transformer Implementations

  - **(2023)** [**github.com/NielsRogge/Transformers-Tutorials**](https://github.com/NielsRogge/Transformers-Tutorials) <span class='md-tag md-tag--info'>⭐ 11638</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-f52608f0" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 4 L 10 4 L 20 3 L 30 11 L 40 4 L 50 5" fill="none" stroke="url(#spark-grad-f52608f0)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A robust repository of detailed Jupyter notebooks demonstrating how to fine-tune, optimize, and deploy Hugging Face Transformers. Spanning multiple sensory modalities, it includes code for computer vision, natural language processing, and multimodal tasks. It serves as a go-to code library for enterprise machine learning engineers.
### Large Language Models (1)

#### Evaluation and Safety

  - **(2024)** [Ignore Prior Instructions: AI Still Befuddled by Basic Reasoning](https://thenewstack.io/ignore-prior-instructions-ai-still-befuddled-by-basic-reasoning)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyses the logical and mathematical limitations of current autoregressive transformers, exploring why basic reasoning and prompt injection vulnerability remain major hurdles. It advises deploying robust system-level validation checks and structured orchestration frameworks (e.g., semantic gateways) to mitigate risk in user-facing production systems.
#### Industry Use Cases

  - **(2023)** [forbesargentina.com: Por qué Nvidia, Google y Microsoft apuestan miles de millones en modelos LLM de IA Generativa para biotecnología](https://www.forbesargentina.com/innovacion/por-nvidia-google-microsoft-apuestan-miles-millones-modelos-llm-ia-generativa-biotecnologia-n49278) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Analyzes the massive strategic investments from major hyper-scalers (Google, Microsoft, Nvidia) in training LLMs for computational biology and drug discovery. It details how biological sequences (DNA, proteins) are modeled similarly to language tokens, unlocking rapid protein fold predictions. It illustrates the expanding paradigm of specialized generative domain modeling.
#### LLM Primers

  - **(2023)** [aman.ai/primers/ai/LLM: Primers - Overview of Large Language Models](https://aman.ai/primers/ai/LLM) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — A structured primer exploring the foundational architectures, training phases, and evaluation cycles of Large Language Models (LLMs). It maps out causal language modeling, masking methodologies, and reinforcement learning from human feedback (RLHF). This overview equips engineers with deep insights into how massive neural networks interpret context.
#### Structured Curriculums

  - **(2023)** [==github.com/mlabonne/llm-course==](https://github.com/mlabonne/llm-course) <span class='md-tag md-tag--info'>⭐ 80120</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-dc69b86c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 3 L 10 5 L 20 5 L 30 3 L 40 10 L 50 5" fill="none" stroke="url(#spark-grad-dc69b86c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Maxime Labonne's stellar curriculum for mastering Large Language Model engineering. Curator Insight and Live Grounding confirm its value, providing code-driven notebooks covering quantization (bitsandbytes, AWQ, GGUF), LoRA fine-tuning, direct preference optimization (DPO), and advanced retrieval-augmented generation (RAG) paradigms.
#### Transformer Architecture

  - **(2023)** [aman.ai: Primers • Bidirectional Encoder Representations from Transformers (BERT)](https://aman.ai/primers/ai/bert) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Dissects BERT (Bidirectional Encoder Representations from Transformers), detailing its bidirectional training paradigm via Masked Language Modeling (MLM). By processing left and right contexts simultaneously, BERT excels at semantic search, sentence classification, and named entity recognition. This guide is ideal for engineers deploying advanced information extraction models.
  - **(2023)** [aman.ai: Primers • Generative Pre-trained Transformer (GPT)](https://aman.ai/primers/ai/gpt) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical overview of the Generative Pre-trained Transformer (GPT) lineage, explaining decoder-only autoregressive pre-training. It highlights how next-token prediction and casual masking techniques scale predictably over billions of parameters. This documentation helps platform engineers understand parameter scaling trends and memory requirements.
  - **(2023)** [aman.ai: Transformers](https://aman.ai/primers/ai/transformers) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An elegant architectural blueprint dissecting the mathematical design of the Attention is All You Need transformer model. It provides clear examinations of multi-head attention blocks, residual connections, feed-forward sublayers, and positional embeddings. Reading this is necessary for developers seeking to optimize model inference latency.
### Llmops and MLOps

#### Curated Ecosystems

  - **(2023)** [github.com/tensorchord/Awesome-LLMOps: Awesome LLMOps](https://github.com/tensorchord/Awesome-LLMOps) <span class='md-tag md-tag--info'>⭐ 5967</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-6eb12657" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 13 L 10 5 L 20 3 L 30 7 L 40 4 L 50 3" fill="none" stroke="url(#spark-grad-6eb12657)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC0-1.0</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — An expansive, curated catalog of leading open-source LLMOps tooling, libraries, and frameworks. Curator Insight and Live Grounding validate this repository as a comprehensive roadmap for configuring production vector databases, distributed training trackers, model testing beds, and low-latency inference gateways.
#### Strategy and Pipelines

  - **(2023)** [valohai.com/blog/llmops/](https://valohai.com/blog/llmops)  <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[MLOPS]</span> — A detailed structural analysis mapping out the critical differences between classical MLOps pipelines and the emerging LLMOps domain. It addresses unique lifecycle challenges such as prompt versioning, parameter-efficient fine-tuning (PEFT), and the RAG validation triad. It helps platform teams adapt CI/CD tools to AI lifecycles.
### Machine Learning and Deep Learning Fundamentals

#### AI Primer

  - **(2023)** [aman.ai/primers/ai: Distilled AI](https://aman.ai/primers/ai) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An elite reference manual summarizing core concepts in modern machine learning and deep learning architectures. It distills deep neural net mechanics, loss functions, optimizer designs, and regularization frameworks into actionable technical digests. Ideal for software architects who require high-density cheat sheets on machine learning theory.
#### Career Strategy

  - **(2021)** [freecodecamp.org: Ace Your Deep Learning Job Interview](https://www.freecodecamp.org/news/ace-your-deep-learning-job-interview)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical preparation handbook mapping out the essential mathematical and conceptual pillars required for deep learning technical interviews. It covers topics ranging from linear algebra, neural network architectures (like CNNs and RNNs), activation functions, to hyperparameter optimization. This guide is highly effective for engineers targeting deep-tech infrastructure roles.
#### Foundational Handbook

  - **(2023)** [freecodecamp.org: Deep Learning Fundamentals Handbook – What You Need to Know to Start Your Career in AI](https://www.freecodecamp.org/news/deep-learning-fundamentals-handbook-start-a-career-in-ai)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed handbook covering the fundamental mathematics and algorithms behind deep learning systems. It reviews basic perceptrons, gradient descent variations, backpropagation formulas, and methods to mitigate overfitting (such as dropout and weight decay). It serves as a necessary theoretical manual for building a comprehensive understanding of AI systems.
#### Neural Network Architectures

  - **(2020)** [poloclub.github.io: What is a Convolutional Neural Network?](https://poloclub.github.io/cnn-explainer) <span class='md-tag md-tag--warning'>[JAVASCRIPT CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An interactive, visual demonstration of Convolutional Neural Networks (CNNs) designed to demystify mathematical operations like convolution, pooling, and activation functions. The tool lets engineers inspect intermediate layers of active models, mapping visual inputs to numerical transformations. This is a vital resource for platform engineers seeking a deep conceptual understanding of computer vision workloads.
#### Structured Curriculums (1)

  - **(2023)** [==github.com/microsoft/ML-For-Beginners: Machine Learning for Beginners' - A Curriculum==](https://github.com/microsoft/ML-For-Beginners) <span class='md-tag md-tag--info'>⭐ 92020</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-857c0691" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 9 L 20 13 L 30 2 L 40 7 L 50 5" fill="none" stroke="url(#spark-grad-857c0691)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Microsoft's 12-week, 26-lesson classical machine learning curriculum focused heavily on hands-on project-based execution using Scikit-learn. It purposely isolates foundational ML patterns—such as regression, clustering, and basic NLP—from deep learning complexities. It is a premier learning journey for developers seeking to deploy robust predictive systems.
## Artificial Intelligence and LLMs

### Prompt Engineering

#### Developer Productivity (1)

  - **(2024)** [**Awesome NotebookLM Slide Prompts**](https://github.com/serenakeyitan/awesome-notebookLM-prompts) <span class='md-tag md-tag--info'>⭐ 4764</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-1f241f0c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 3 L 20 6 L 30 4 L 40 8 L 50 5" fill="none" stroke="url(#spark-grad-1f241f0c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A master curation of system-level prompt templates specifically optimized for Google NotebookLM. It accelerates complex source material ingestions, contextual extractions, and structured summarizing processes for technical architects. (Live Grounding: Highlights the 2026 intersection of AI workflow orchestration and engineering documentation maintenance).
## Artificial Intelligence and Machine Learning

### LLM Deployment

#### Deepseek R1

  - **(2025)** [How to run Deepseek R1 LLMs on GPU Droplets](https://www.digitalocean.com/community/tutorials/deepseek-r1-gpu-droplets) <span class='md-tag md-tag--warning'>[PYTHON/SHELL CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — A cutting-edge deployment guide illustrating execution profiles of the revolutionary DeepSeek R1 reasoning models inside newly provisioned high-performance DigitalOcean GPU Droplets. Addresses architectural configurations for model weights and CUDA drivers.
## CICD

### AI and Automation

#### AI PR Automation

  - **(2025)** [Automate Pull Request Descriptions in Azure DevOps with Azure OpenAI](https://johnlokerse.dev/2025/02/10/automate-pull-request-descriptions-in-azure-devops-with-azure-openai) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A tutorial showing how to automate the generation of pull request descriptions within Azure DevOps pipelines using Azure OpenAI APIs. Streamlines developer velocity and documentation standards.
#### Model Context Protocol (1)

  - **(2025)** [Azure DevOps MCP Server Public Preview](https://devblogs.microsoft.com/devops/azure-devops-mcp-server-public-preview)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Official Microsoft announcement outlining the preview release of the Azure DevOps MCP Server. Details how developer agents leverage safe API contexts to build and deploy complex assets.
## Career and Industry

### Elearning

#### Leading Open And Multi-cloud AI Alternatives

  - **(2026)** [==Claude Academy (Anthropic)==](https://academy.claude.com) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Free ($0 / €0.00) with free Skilljar certificates. Official Anthropic developer education portal hosting tracks on Claude Code, Model Context Protocol (MCP), and agentic tool use.
  - **(2026)** [==Hugging Face LLM Course==](https://huggingface.co/learn/llm-course/chapter1/1) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Free ($0 / €0.00). Comprehensive open-source LLM engineering course covering Hugging Face Transformers, tokenizers, datasets, PEFT/LoRA fine-tuning, and Hub evaluation.
#### NVIDIA Free And Open-source AI Courses

  - **(2026)** [==AI for All: From Basics to GenAI Practice (NVIDIA Academy)==](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15139849) <span class='md-tag md-tag--info'>⏱️ 03:19</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Free ($0 / €0.00), 3h 19m active NVIDIA Academy course with completion certificate covering AI fundamentals, neural networks, GenAI/LLMs, Agentic AI, Physical AI, and AI factory stacks.
  - **(2026)** [==NVDLI: Fundamentals of Deep Learning (Open-Source)==](https://github.com/NVDLI/fundamentals-of-deep-learning) <span class='md-tag md-tag--info'>⭐ 289</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-2c1790f8" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 13 L 20 4 L 30 5 L 40 5 L 50 4" fill="none" stroke="url(#spark-grad-2c1790f8)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="4" r="2" fill="var(--md-accent-fg-color)" /></svg> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Free ($0 / €0.00), Apache-2.0 / CC BY 4.0 open-source NVIDIA DLI Jupyter lab repository with NVIDIA Brev launchables covering CNNs, data augmentation, transfer learning, and Transformers.
  - **(2026)** [**Agentic AI Explained (NVIDIA DLI S-FX-39)**](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-39+V1) <span class='md-tag md-tag--info'>⏱️ 01:00</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Free ($0 / €0.00), 1h self-paced NVIDIA DLI conceptual successor to the retired Generative AI Explained module, covering autonomous perception, reasoning, planning, and action loops.
  - **(2026)** [**NVDLI: Building LLM Applications With Prompt Engineering (Open-Source)**](https://github.com/NVDLI/llm-applications-with-prompt-engineering) <span class='md-tag md-tag--info'>⭐ 1</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-bc9bcfd6" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 5 L 20 7 L 30 11 L 40 12 L 50 3" fill="none" stroke="url(#spark-grad-bc9bcfd6)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Free ($0 / €0.00) open-source NVIDIA DLI workshop teaching LangChain structured-output pipelines, custom tool calling, agent scaffolding, and OpenAI-compatible NVIDIA API workflows.
#### NVIDIA Infrastructure Kubernetes And Paid Courses

  - **(2026)** [**The Art of Compressing LLMs: Pruning, Distillation, and Quantization Demystified (DLI S-FX-24)**](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-24+V1) <span class='md-tag md-tag--info'>⏱️ 08:00</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — $90 (~€82.80), 8h deep technical lab on structured pruning, knowledge distillation, quantization, and accuracy-latency benchmarking to cut GPU inference footprint and TCO.
## Cloud Finops

### Cost Optimization

#### LLM Pricing Calculator

  - **(2024)** [CIOQuest LLM Cost Calculator](https://cioquest.com/llm-cost-calculator) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — The CIOQuest LLM Cost Calculator serves as an essential financial planning instrument for organizations integrating large language models into enterprise cloud architectures. It maps out token-based consumption costs against varying model parameters and hosting topologies. In production, teams weigh exact per-token billing against private deployment overhead, utilizing such tools to budget inference at scale. Fully compatible with cloud-native FinOps practices, it aids Kubernetes-hosted AI gateway analytics and rate-limiting strategies.
## Cloud Infrastructure

### CICD and DevOps

#### Devsecops

  - **(2023)** [infoworld.com: 5 best practices for securing CI/CD pipelines](https://www.infoworld.com/article/2336728/5-best-practices-for-securing-cicd-pipelines.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Synthesizes five critical best practices for hardening modern deployment pipelines. Covers automated static analysis (SAST), software bill-of-materials (SBOM) generation, container signing, secrets management, and least-privilege runtimes.
### Infrastructure As Code

#### Compliance Auditing

  - **(2026)** [AWS Well-Architected IaC Analyzer](https://github.com/aws-samples/well-architected-iac-analyzer) <span class='md-tag md-tag--info'>⭐ 483</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-1f73eea1" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 4 L 20 9 L 30 11 L 40 9 L 50 5" fill="none" stroke="url(#spark-grad-1f73eea1)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT-0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — An AWS-backed auditing analyzer designed to inspect CloudFormation and Terraform designs against the AWS Well-Architected standard. Evaluates infrastructure-as-code deployments for security vulnerabilities and reliability issues before runtime provisioning.
## Cloud Native Operations

### AI Aiops

#### Kubernetes Troubleshooting

  - **(2025)** [HolmesGPT (Robusta)](https://github.com/HolmesGPT/holmesgpt) <span class='md-tag md-tag--info'>⭐ 3738</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-892577ed" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 7 L 20 8 L 30 3 L 40 13 L 50 5" fill="none" stroke="url(#spark-grad-892577ed)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Curator Insight: An AI-driven troubleshooting assistant for Kubernetes clusters by Robusta. Live Grounding: Utilizes LLM agents to autonomously parse Prometheus alerts, collect pod logs, inspect live status, and deliver actionable remediation steps for infrastructure incidents.
### Ai-powered Operations aiops

#### Kubernetes Troubleshooting (1)

  - **(2023)** [collabnix.com: The Rise of Kubernetes and AI – Kubectl OpenAI plugin](https://collabnix.com/the-rise-of-kubernetes-and-ai-kubectl-openai-plugin) <span class='md-tag md-tag--warning'>[GO CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Focuses on the Kubectl OpenAI plugin, showing how natural language commands can be compiled directly into active Kubernetes cluster API calls. It simplifies YAML definition generation and debugging workflows, lowering barrier-to-entry. A great case study in operations-focused developer tooling.
  - **(2023)** [k8sgpt.ai](https://k8sgpt.ai) <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — An innovative, community-driven tool that integrates LLMs directly with Kubernetes diagnostic commands. By parsing cluster states, configuration anomalies, and system logs, k8sgpt provides clear explanations and automated remediation commands. It is a premier tool in the shift towards AI-powered autonomous operations (AIOps).
### Infrastructure As Code (1)

#### Ai-assisted IaC

  - **(2023)** [IDE extension for AWS Application Composer enhances visual modern applications development with AI-generated IaC](https://aws.amazon.com/blogs/aws/ide-extension-for-aws-application-composer-enhances-visual-modern-applications-development-with-ai-generated-iac)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines how the AWS Application Composer IDE extension leverages AI to dynamically draft modern serverless IaC templates from a visual layout canvas. As developers design, the system generates clean CloudFormation or SAM patterns. This tool merges direct visual feedback with automated infrastructure generation.
## Cloud Platform

### Enterprise Solutions

#### AI and Infrastructure

  - **(2024)** [**aws.amazon.com/blogs/industries: BMW Group Develops a GenAI Assistant to Accelerate Infrastructure Optimization on AWS**](https://aws.amazon.com/blogs/industries/bmw-group-develops-a-genai-assistant-to-accelerate-infrastructure-optimization-on-aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — This case study highlights BMW Group's deployment of a generative AI assistant on AWS designed to automate and optimize cloud infrastructure operations. By synthesizing telemetry data and AWS resource metrics, the assistant accelerates infrastructure diagnostics, reduces operational overhead, and drives cost-efficient resource provisioning. It demonstrates how LLMs can be integrated into enterprise cloud operations (AIOps) to simplify complex architectural decision-making.
## Cloud Providers

### AWS

#### Containers and Orchestration

  - **(2026)** [**Introducing Amazon ECS Gateway: A fully-managed ingress solution for ECS services**](https://aws.amazon.com/blogs/aws/introducing-amazon-ecs-gateway-a-fully-managed-ingress-solution-for-ecs-services) <span class='md-tag md-tag--warning'>[EN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[CONTAINERS]</span> <span class='md-tag md-tag--primary'>[ECS]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[INGRESS]</span> <span class='md-tag md-tag--primary'>[NETWORKING]</span> — Curator Insight: Simplifying ingress routing for containerized workloads drastically reduces architectural complexity and operational overhead. Live Grounding: Amazon ECS Gateway introduces a fully-managed, native ingress solution specifically tailored for ECS services, deprecating the need to manually provision and configure Application Load Balancers (ALBs) or complex API Gateways for simple container traffic routing. This represents a major leap in ECS developer experience and network automation.
## Computer Vision

### Deep Learning Research

#### CVPR

  - **(2023)** [==github.com/SkalskiP/top-cvpr-2023-papers==](https://github.com/SkalskiP/top-cvpr-2023-papers) <span class='md-tag md-tag--info'>⭐ 647</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-5c5a5b99" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 12 L 20 5 L 30 9 L 40 2 L 50 2" fill="none" stroke="url(#spark-grad-5c5a5b99)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC0-1.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — A curated reference hub detailing top-performing papers and breakthroughs from CVPR 2023. Synthesizes vital engineering advancements across object detection, visual language models, zero-shot segmentation libraries, and advanced neural representations.
#### Generative AI

  - **(2023)** [==github.com/XingangPan/DragGAN==](https://github.com/XingangPan/DragGAN) <span class='md-tag md-tag--info'>⭐ 35825</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-11907d5c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 8 L 10 12 L 20 4 L 30 7 L 40 11 L 50 3" fill="none" stroke="url(#spark-grad-11907d5c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An interactive GAN-based image manipulation system. Users drag specific control points of an image to dynamically alter object dimensions, poses, and facial structures.
#### ML Notebooks

  - **(2023)** [==github.com/jupyterlab/jupyter-ai==](https://github.com/jupyterlab/jupyter-ai) <span class='md-tag md-tag--info'>⭐ 4434</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-9bc86074" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 10 L 20 4 L 30 4 L 40 10 L 50 5" fill="none" stroke="url(#spark-grad-9bc86074)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-3-Clause</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An official JupyterLab extension that brings generative AI capabilities to interactive notebooks. It supports inline code synthesis, explanation, and error correction across multiple model APIs.
## Container Orchestration

### Azure Kubernetes Service

#### AKS Fleet Manager

  - **(2025)** [Limitless Kubernetes Scaling for AI and Data-intensive Workloads: The AKS Fleet Strategy](https://blog.aks.azure.com/2025/04/02/Scaling-Kubernetes-for-AI-and-Data-intensive-Workloads) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Focuses on utilizing Azure Kubernetes Service (AKS) Fleet Manager to coordinate multi-cluster scaling for modern AI and data-heavy services. It details multi-cluster updates, global load balancing, and orchestration patterns that bypass single-cluster scaling bottlenecks, supporting highly distributed deep learning and large-scale analytical runtimes.
## DevOps

### Automation

#### Education Tooling

  - **(2023)** [Quiz Grader](https://github.com/ned1313/quiz-grader) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A lightweight utility engineered to automate the grading and feedback of quizzes and programming assignments. Processes markdown-based inputs to generate structured performance assessments, supporting classroom and self-assessment operations.
### Infrastructure As Code (2)

#### AI Integration (1)

##### Terraform

  - **(2024)** [Terraform 2.0 in Practice: Using AI to Generate Infrastructure as Code](https://markaicode.com/terraform-ai-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Examines workflow improvements, automated code validation, and prompt-to-infrastructure engineering using modern LLM integrations in Terraform development lifecycles.
## Developer Experience

### Ai-assisted Coding

#### Claude Code

  - **(2025)** [==Claude Code Best Practice==](https://github.com/shanraisshan/claude-code-best-practice) <span class='md-tag md-tag--info'>⭐ 68250</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-26ea52d5" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 3 L 10 2 L 20 3 L 30 13 L 40 3 L 50 2" fill="none" stroke="url(#spark-grad-26ea52d5)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Curator Insight: Curated collection of best practices, system prompts, and architecture layouts for Claude Code. Live Grounding: Explores advanced CLI-driven agent workflows, highlighting configuration optimizations, shell integration strategies, and secure execution configurations in local and remote environments.
  - **(2025)** [Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An official hands-on tutorial and demonstration course by Anthropic showing the real-world utility of Claude Code. It covers basic terminal setups, interactive file refactoring, automated git commit orchestration, and contextual testing loops. Highly valuable for teams integrating terminal-based AI agents directly into daily engineering pipelines.
#### Cursor IDE

  - **(2025)** [Cursor AI Fundamentals Course](https://cursor.com/es/learn)  <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — An educational program designed to train engineers on utilizing the Cursor AI code editor effectively. The curriculum covers foundational concepts of context inclusion, codebase indexing, and multi-file code transformations. It teaches developers how to write highly optimized prompts to synthesize software architecture and debug legacy systems directly inside the IDE.
## Developer Productivity (2)

### Ides

#### Cursor

  - **(2025)** [==cursor.com: Cursor AI Code Editor==](https://cursor.com) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The premier AI-first code editor, built as a fork of VS Code, offering features like Cursor Tab (smart autocomplete), Cmd+K (inline edits), Composer (multi-file agentic code generation), and deep codebase indexing.
## Developer Tooling

### AI Code Assistants

#### Effort Frameworks

  - **(2026)** [Cursor Bugbot Effort Levels Documentation](https://cursor.com/docs/bugbot) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This reference document outlines the effort metrics and execution paradigms utilized by Cursor's Bugbot tool inside the editor context. It guides development teams in managing priority levels for automated debugging routines across repositories.
#### Prompt Templates

  - **(2026)** [==Claude Code Templates==](https://github.com/davila7/claude-code-templates) <span class='md-tag md-tag--info'>⭐ 33028</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-95ae7120" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 2 L 20 11 L 30 13 L 40 3 L 50 5" fill="none" stroke="url(#spark-grad-95ae7120)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Claude Code Templates is an extensive community library containing structured system designs, context guidelines, and prompt schemas optimized for Anthropic's Claude Code and CLI. It helps teams configure context-aware coding agents that integrate smoothly into microservice development cycles.
## Document AI

  - **(2026)** [Announcing Amazon Textract Insights: Verifiable generative AI for documents](https://aws.amazon.com/blogs/machine-learning/announcing-amazon-textract-insights-verifiable-generative-ai-for-documents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Extract, split, classify, and ground structured data from up to 3,000-page mixed document packets using Amazon Textract Insights' zero-shot generative AI blueprints.
## Emerging Technology

### Machine Learning

#### Course

  - **(2024)** [Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course?hl=es-419) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Google's structured technical course on ML foundations. Covers gradient descent, model loss, deep neural networks, and scalable tensor processing, serving as an entry point for engineers integrating ML systems into modern APIs.
## Enterprise Architecture

### Aiops and Observability

#### Incident Response

  - **(2023)** [thenewstack.io: Intelligent Automation: What’s the Missing Piece of AIOps?](https://thenewstack.io/intelligent-automation-whats-the-missing-piece-of-aiops)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Pinpoints the missing component of modern AIOps tools: closing the gap between diagnostic analytics and actual infrastructure remediation. Argues for event-driven, programmatic automation frameworks to bypass manual engineering cycles.
#### Site Reliability Engineering

  - **(2023)** [infoq.com: AIOps: Site Reliability Engineering at Scale](https://www.infoq.com/articles/aiops-reliability-engineering) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operational guide illustrating how AIOps can scale Site Reliability Engineering. Demonstrates how machine learning helps teams prioritize incidents, predict SLO failures, and handle large-scale alert volume.
#### Strategic IT Ops

  - **(2023)** [apmdigest.com: What Can AIOps Do For IT Ops? - Part 1](https://www.apmdigest.com/aiops-itops-1)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive five-part industry series highlighting how AIOps restructures modern IT Operations. Explores the migration from reactive monitoring to predictive modeling, showing how cognitive analytics can prevent systemic downtime.
  - **(2023)** [thenewstack.io: The Urgency Driving AIOps into Your Enterprise](https://thenewstack.io/the-urgency-driving-aiops-into-your-enterprise)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the business and technology drivers forcing rapid enterprise integration of AIOps platforms. Addresses the challenge of telemetry overload and details how automated correlation engines optimize modern cloud networks.
## Finops and Cloud Cost

### Azure Optimization

#### AI Cost Management

  - **(2025)** [**Learn to Manage Investments and Cost Efficiency of Azure and AI Workloads**](https://techcommunity.microsoft.com/blog/finopsblog/learn-to-manage-investments-and-cost-efficiency-of-azure-and-ai-workloads/4396862) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Addresses cost-optimization techniques for AI and large language model (LLM) workloads running on Azure. Discusses GPU node autoprovisioning, vector database optimization, and Azure OpenAI API consumption pricing models.
### IaC Finops

#### AI Optimization

  - **(2024)** [**OpenOps: No-Code FinOps Automation Platform with AI**](https://github.com/openops-cloud/openops) <span class='md-tag md-tag--info'>⭐ 1035</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-b1fe04f8" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 13 L 10 11 L 20 8 L 30 2 L 40 8 L 50 5" fill="none" stroke="url(#spark-grad-b1fe04f8)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An open-source, no-code platform utilizing AI to identify and automate cloud cost optimizations. Connects directly with Kubernetes metrics to suggest sizing adjustments and automatically remove unused resources.
### Kubernetes Finops

#### Automated Optimization

  - **(2025)** [==CAST AI==](https://cast.ai) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Introduces CAST AI, an automated cost-reduction system for EKS, AKS, and GKE. Highlights how its real-time algorithms adjust cluster sizing, configure spot instances, and scale down resources without manual developer effort.
## Google Cloud And AI

  - **(2026)** [Google Cloud Gemini for Healthcare Agentic Platform](https://blog.google/innovation-and-ai/infrastructure-and-cloud/google-cloud/gemini-for-healthcare) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Enterprise AI orchestration layer on Gemini Enterprise unifying clinical EHRs, claims, and OMOP data via RBAC-preserving connectors.
## IaC Terraform And AI

  - [Discussion: Where is AI Still Completely Useless?](https://www.reddit.com/r/Terraform/comments/1l7my1x/where_is_ai_still_completely_useless_for)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Discussion: Where is AI Still Completely Useless? covering IaC Terraform and AI in AI (reddit.com).
## Infrastructure

### Artificial Intelligence (2)

#### Hardware Acceleration

  - **(2025)** [Cerebras AI](https://www.cerebras.ai) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Dedicated AI computer systems utilizing Wafer-Scale Engine (WSE) technology. Delivers unprecedented compute density and memory bandwidth to train large-scale neural networks without the distributed communication overhead of traditional GPU clusters.
### Containers

#### Workload Isolation

  - **(2026)** [**Single-Tenant Titus: VM-Level Isolation on a Multi-Tenant Container Platform**](https://netflixtechblog.com/single-tenant-titus-vm-level-isolation-on-a-multi-tenant-container-platform-6d8b1909d163?source=rss----2615bd06b42e---4) <span class='md-tag md-tag--warning'>[EN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[AWS-EC2]</span> <span class='md-tag md-tag--primary'>[CONTAINERS]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[ISOLATION]</span> — To guarantee predictable performance for critical streaming workloads, Netflix introduced single-tenant VM-level isolation on its multi-tenant Titus container platform. Moving past the limitations of shared-kernel isolation, this implementation utilizes dedicated EC2 instances per task to ensure absolute boundary separation. The architecture successfully balances the resource efficiency of multi-tenant systems with the strict security and performance guarantees of single-tenant environments.
## Infrastructure As Code (3)

### AI Integrations

#### Validation and Testing

  - **(2024)** [AI Meets Terraform: Prompt Strategies for Test Generation](https://masterpoint.io/blog/ai-meets-tf-prompt-strategies-for-test-generation) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Explores LLM prompting strategies designed to automatically generate high-quality integration testing assertions for Terraform infrastructure codebases. Outlines systematic framework specifications to minimize manual testing overhead.
## Introduction

  - **(2026)** [AI Courses, NVIDIA DLI/Academy and Alternatives Hub](https://nubenetes.com/elearning/#ai-courses) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Full verified 2026 course matrix with EUR/USD pricing, retired course warnings, and comparisons against Hugging Face, Anthropic Academy, Microsoft, Google, and DeepLearning.AI.
  - **(2026)** [AI Engineering: 2026 Skill Stack, Market Analysis and Career Roadmap](https://nubenetes.com/ai-engineering) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — 2026 job-posting skill benchmarks (Python 68.4%, LLMs 52.8%, RAG 34.7%), 4-pillar technical stack, role comparisons (AI Engineer vs ML Engineer vs Platform Engineer), 7-step production learning roadmap, and industry market data.
  - [guru99.com: Artificial Intelligence Tutorial for Beginners: Learn Basics' of AI 🌟🌟🌟](https://www.guru99.com/ai-tutorial.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for guru99.com: Artificial Intelligence Tutorial for Beginners: Learn Basics' of AI 🌟🌟🌟 covering Introduction in AI (guru99.com).
## Kubernetes

  - **(2026)** [AWS Elastic Beanstalk introduces Cluster Mode](https://aws.amazon.com/blogs/aws/aws-elastic-beanstalk-introduces-cluster-mode) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for AWS Elastic Beanstalk introduces Cluster Mode covering Kubernetes in AI (aws.amazon.com).
  - **(2026)** [Upgrade Amazon EKS clusters with confidence using Kubernetes version rollbacks](https://aws.amazon.com/blogs/aws/upgrade-amazon-eks-clusters-with-confidence-using-kubernetes-version-rollbacks) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Upgrade Amazon EKS clusters with confidence using Kubernetes version rollbacks covering Kubernetes in AI (aws.amazon.com).
## Kubernetes and Platform Engineering

### Platform Engineering Trends

#### AI Integration (2)

  - **(2024)** [platformengineering.org: AI is changing the future of platform engineering. Are you ready?](https://platformengineering.org/blog/ai-is-changing-the-future-of-platform-engineering-are-you-ready)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses how generative AI is shifting internal developer platform (IDP) dynamics. Details how AI assistance simplifies configuration management, infrastructure provisioning, and self-service portals for developer teams.
## Kubernetes And AI

  - **(2026)** [Prove it in the region, run it in the enclave: 4 questions for sovereign AI](https://www.redhat.com/en/blog/prove-it-region-run-it-enclave-4-questions-sovereign-ai) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural case study from Codvo and Red Hat detailing how to validate sovereign AI agent pipelines on Red Hat OpenShift AI (ROSA) with in-cluster IBM Granite models before migrating to air-gapped on-premises enclaves.
  - **(2026)** [Securing the autonomous enterprise: Zero-trust for agentic AI with Red Hat AI, Red Hat OpenShift, and NVIDIA BlueField as part of Red Hat AI Factory with NVIDIA](https://www.redhat.com/en/blog/securing-autonomous-enterprise-zero-trust-agentic-ai-red-hat-ai-red-hat-openshift-and-nvidia-bluefield-part-red-hat-ai-factory-nvidia) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Reference architecture combining Red Hat OpenShift, Kata Containers, OpenShell, and NVIDIA BlueField DPUs to enforce hardware-isolated zero-trust boundaries for multi-tenant agentic AI.
## Llmops

  - **(2026)** [Amazon Bedrock AgentCore harness adds Strands harness defaults, built-in tools, and lifecycle hooks](https://aws.amazon.com/blogs/machine-learning/amazon-bedrock-agentcore-harness-adds-strands-harness-defaults-built-in-tools-and-lifecycle-hooks) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural upgrade integrating the open-source Strands harness into Amazon Bedrock AgentCore's managed microVM runtime with built-in subagent tools, prompt caching, and deterministic lifecycle hooks.
  - **(2026)** [Amazon SageMaker AI now detects latency drift, idle GPUs, and missed optimizations on your inference endpoints](https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-ai-now-detects-latency-drift-idle-gpus-and-missed-optimizations-on-your-inference-endpoints) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Technical overview of default-on continuous inference monitoring in Amazon SageMaker AI that surfaces latency drift, underutilized GPUs, and vLLM optimization gaps via AWS Health.
  - **(2026)** [Build trusted autonomous agents for your team with Microsoft Foundry](https://devblogs.microsoft.com/foundry/build-trusted-autonomous-agents-for-your-team-with-microsoft-foundry) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architecture for deploying autonomous enterprise agents in Microsoft Foundry with native Microsoft 365 identities, Entra/Purview/Defender governance, and Agent 365 fleet controls.
  - **(2026)** [Continuous improvement comes to Microsoft Foundry](https://azure.microsoft.com/en-us/blog/continuous-improvement-comes-to-microsoft-foundry) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Introduces closed-loop agent evaluation, production trace clustering, versioned skill optimization, cost optimization, and intelligent model routing in Microsoft Foundry.
  - **(2026)** [External agents in Microsoft Foundry are now generally available](https://techcommunity.microsoft.com/blog/-/external-agents-in-microsoft-foundry-are-now-generally-available/4572630) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — GA announcement for registering third-party or self-hosted AI agents in Microsoft Foundry via OpenTelemetry GenAI traces exported to Application Insights.
  - **(2026)** [FinOps in Microsoft Foundry: see your token spend, hit your quality bar for less, and set limits](https://techcommunity.microsoft.com/blog/-/finops-in-microsoft-foundry-see-your-token-spend-hit-your/4570010) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — End-to-end FinOps walkthrough for Microsoft Foundry covering AI agent cost forecasting, token spend attribution, model optimization, and automated budget guardrails.
  - **(2026)** [Gulf Air's Continuous Improvement Journey with Microsoft Foundry](https://techcommunity.microsoft.com/blog/-/gulf-air-s-continuous-improvement-journey-with-microsoft-foundry/4574913) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Enterprise case study detailing how Gulf Air scaled voice and chat AI agents for its Falcon Eye application using ~10,000 evaluation scenarios in Microsoft Foundry.
  - **(2026)** [Hosted agents in Foundry Agent Service at Ignite 2026: from pilot to production inside your enterprise boundaries](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Production-grade runtime enhancements for Foundry Hosted Agents including shared subnet IPs, egress controls, private CA trust, BYO-AKS deployment, resilient execution, and memory snapshots.
  - **(2026)** [Hosted agents in your own virtual network: five checks when the Agents page times out](https://devblogs.microsoft.com/foundry/hosted-agents-private-network-setup) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Deep technical troubleshooting guide for isolating and resolving DNS, TLS inspection, routing, and subnet-delegation failures in BYO-VNet Microsoft Foundry hosted agents.
  - **(2026)** [Introducing the Amazon Bedrock Trusted Access API, with Enterprise Frontier Safeguards and Enterprise Data Controls for Claude models](https://aws.amazon.com/blogs/machine-learning/introducing-the-amazon-bedrock-trusted-access-api-with-anthropics-enterprise-frontier-safeguards-and-enterprise-data-controls) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Manage frontier model safety governance and customer-owned encrypted prompt retention on Amazon Bedrock using the Trusted Access API and Anthropic EFS/EDC.
  - **(2026)** [Model router in Foundry Models: start in one line, route intelligently, evaluate cost and quality](https://techcommunity.microsoft.com/blog/-/model-router-in-foundry-models-start-in-one-line-route/4573543) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural guide to Microsoft Foundry's ML-driven Model Router, covering per-prompt dynamic routing across 45+ frontier and open models, session affinity, and AI Gateway governance.
  - **(2026)** [Monitor AWS Quick and Kiro usage and adoption across your organization](https://aws.amazon.com/blogs/machine-learning/monitor-aws-quick-and-kiro-usage-and-adoption-across-your-organization) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Level 300 guide to building organization-wide telemetry, cost allocation, and IAM-governed dashboards for AWS Quick and Kiro agent usage.
  - **(2026)** [Navigating EU AI Act requirements for LLM fine-tuning on Amazon SageMaker AI](https://aws.amazon.com/blogs/machine-learning/navigating-eu-ai-act-requirements-for-llm-fine-tuning-on-amazon-sagemaker-ai) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Implement EU AI Act training compute (FLOPs) tracking for LLM fine-tuning jobs on Amazon SageMaker AI using the open-source Fine-Tuning FLOPs Meter toolkit.
  - **(2026)** [NoctHost LLM VRAM and RAM Calculator](https://nocthost.com/tools/llm-memory-calculator) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Free web calculator that estimates the VRAM or RAM a local LLM needs from model size, quantization and context length, and which GPU or CPU servers fit it; inputs stay in the browser.
  - **(2026)** [One Invoice Workflow, Three Ways to Run It in Microsoft Foundry](https://techcommunity.microsoft.com/blog/-/one-invoice-workflow-three-ways-to-run-it-in-microsoft-foundry/4576431) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural comparison of three Microsoft Foundry agent harnesses—default prompt agent, Microsoft Copilot harness, and custom hosted agent—on an invoice validation workflow.
  - **(2026)** [OVHcloud AI Summit 2026: 55 launches to take AI into production](https://blog.ovhcloud.com/en/posts/ai-summit-2026-announcements) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Comprehensive technical catalog of 55 cloud and AI launches bridging private network isolation, confidential computing, open-weight MoE models, and agentic orchestration.
  - **(2026)** [Stop treating agents as one-off projects and start running them as a continuous discipline](https://azure.microsoft.com/en-us/blog/stop-treating-agents-as-one-off-projects-and-start-running-them-as-a-continuous-discipline) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural blueprint for transitioning enterprise AI agents from isolated pilots to governed, cost-instrumented production systems using Microsoft Foundry.
  - **(2026)** [What's new in Microsoft Foundry | Ignite 2026](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-ignite-2026) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Comprehensive Ignite 2026 release roundup for Microsoft Foundry covering Insights GA, Agent Optimizer preview, Managed Compute GA, expanded frontier/open models, and cost governance.
  - [itnext.io: Deploy Flexible and Custom Setups with Anything LLM on Kubernetes](https://itnext.io/deploy-flexible-and-custom-setups-with-anything-llm-on-kubernetes-a2b5687f2bcc?gi=6ae60398d669) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Technical documentation and implementation reference for itnext.io: Deploy Flexible and Custom Setups with Anything LLM on Kubernetes covering LLMOps in AI (itnext.io).
  - [Docker for LLMs](https://www.docker.com/llm)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Technical documentation and implementation reference for Docker for LLMs covering LLMOps in AI (docker.com).
## Machine Learning (1)

  - **(2026)** [Amazon SageMaker Inference: 2026 launches in review, part 2](https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-inference-2026-launches-in-review-part-2) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Architectural retrospective of 14 Amazon SageMaker AI and HyperPod Inference capabilities shipped in H2 2026 covering GPU partitioning, disaggregated serving, and multi-Region routing.
## Openai

  - **(2026)** [Content Understanding adds GPT-6.1, 6, and 5.6: Choose the right model for your workload](https://devblogs.microsoft.com/foundry/content-understanding-adds-gpt-5-6-gpt-6-and-gpt-6-1-choose-the-right-model-for-your-workload) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Benchmark-backed model selection guide for Azure Content Understanding across GPT-5.6, GPT-6 (Astra, Sol, Luna), and GPT-6.1 Sol for document, speech, and video extraction.
## Other Tools

  - **(2026)** [Introducing the new Microsoft IQ: Putting your organization's intelligence to work in every agent](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Announces Microsoft IQ, an enterprise context management platform unifying Work IQ, Fabric IQ, Foundry IQ, Web IQ, 350+ connectors, and MCP-reusable Business Plugins.
## Programming

  - [Tech companies cutting devs for AI](https://www.reddit.com/r/ProgrammerHumor/comments/1tbzih8/techcompaniescuttingdevsforai)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Tech companies cutting devs for AI covering Programming in AI (reddit.com).
## Software Architecture and .NET Development

### Artificial Intelligence (3)

#### Agent Integration

  - **(2024)** [Extend your coding agent with .NET Skills](https://devblogs.microsoft.com/dotnet/extend-your-coding-agent-with-dotnet-skills) <span class='md-tag md-tag--warning'>[C# CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Examines methods for extending autonomous AI coding agents with direct .NET skill injection. Uses Semantic Kernel to build tools enabling LLMs to execute C# compilations, format files, and interact natively with code bases.
## Software Engineering

### AI Tools

#### Developer Productivity (3)

  - **(2024)** [**Programming with GitHub Copilot Agent Mode**](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/programming-with-github-copilot-agent-mode/4400630) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A deep dive into the engineering capabilities of GitHub Copilot's 'Agent Mode.' It details how the agent acts autonomously to analyze workspace dependencies, generate multi-file modifications, run localized compilations, and iterate on test suites based on natural language prompts.
### Ai-assisted Development

#### CLI Tools

  - **(2026)** [GitHub Copilot CLI for Beginners: Getting Started](https://github.blog/ai-and-ml/github-copilot/github-copilot-cli-for-beginners-getting-started-with-github-copilot-cli)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Highlights setup and early integration techniques for GitHub Copilot CLI, translating natural language prompts into executable terminal and shell scripts. Enhances sysadmin and shell workflow automation while maintaining a human-in-the-loop review step for safety and correctness.
#### Github Copilot

  - **(2026)** [Best Practices for Using GitHub Copilot](https://docs.github.com/en/copilot/get-started/best-practices) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Authoritative guidelines from GitHub designed to optimize interaction with Copilot. Covers prompt engineering tactics (such as context-setting files and comments), managing AI security and license compliance, and verifying generated output.
#### Industry Impact

  - **(2023)** [xataka.com: https://www.xataka.com/servicios/copilot-chatgpt-gpt-4-han-cambiado-para-siempre-mundo-programacion-esto-que-opinan-expertos](https://www.xataka.com/servicios/copilot-chatgpt-gpt-4-han-cambiado-para-siempre-mundo-programacion-esto-que-opinan-expertos) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — A comprehensive expert-driven review of how GPT-4 and Copilot have structurally altered the software engineering lifecycle. Evaluates productivity shifts, risks of cognitive offloading, and structural changes in junior developer onboarding processes.
#### LLM Prompting

  - **(2025)** [Claude 101: Free Guides to Master Claude](https://claude101.com)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A curated reference hub containing structured tutorials, system prompting templates, and context optimization strategies for leveraging Anthropic's Claude models. Focuses on maximizing the quality of complex reasoning pipelines and architectural code reviews.
#### Multi-repository Architecture

  - **(2025)** [Using Workspaces for AI Changes Across Multiple Repos](https://ettema.dev/posts/ai-multi-repo-workspaces) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details advanced patterns for orchestrating automated codebase modifications across distributed multi-repository environments using AI workspaces. Evaluates dependency resolution, unified context indexing, and coordinate git-commit strategies during systemic API breaking updates.
### Command-line Utilities

#### Terminal Emulators

  - **(2026)** [Warp: The Agentic Development Environment](https://www.warp.dev)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — A modern, Rust-based terminal emulator incorporating AI agent assistance directly into the command-line interface. Reimagines input fields like text editors, supports real-time workspace collaboration, and native context-sharing for accelerated platform ops troubleshooting.
### Professional Development

#### Core Architectures

  - **(2025)** [==Skills for Real Engineers==](https://github.com/mattpocock/skills) <span class='md-tag md-tag--info'>⭐ 314857</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-1ae169fb" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 7 L 20 2 L 30 7 L 40 11 L 50 5" fill="none" stroke="url(#spark-grad-1ae169fb)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An exceptionally popular repository detailing the foundational principles, design philosophies, and architectural protocols required for master-level software delivery. While the curator focuses on career advancement, live engineering practice indicates that mastering these fundamentals is vital to surviving rapid AI development shifts. It represents an elite reference for engineering standardizations.
## Sovereign Cloud And AI

  - **(2026)** [Exoscale impulsa su nube soberana en España con IA bajo demanda y soporte para Cloudera](https://www.datacentermarket.es/datacenter-infrastructure/exoscale-impulsa-su-nube-soberana-en-espana-con-ia-bajo-demanda-y-soporte-para-cloudera) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Lanzamiento de la nueva región cloud soberana de Exoscale (ES-MAD-1) en Madrid junto a Adam Data Center, ofreciendo latencia inferior a 1 ms, Kubernetes gestionado (SKS), PostgreSQL con pgvector, inferencia de IA bajo demanda en Concrete AI y soporte para Cloudera for Digital Sovereignty.
## Specialized AI Applications

### Healthcare Systems

#### Voice Assistants

  - **(2025)** [Microsoft Dragon Copilot: Unified Voice AI Assistant for Healthcare](https://news.microsoft.com/source/2025/03/03/microsoft-dragon-copilot-provides-the-healthcare-industrys-first-unified-voice-ai-assistant-that-enables-clinicians-to-streamline-clinical-documentation-surface-information-and-automate-task)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines Microsoft's Dragon Copilot, the healthcare industry's first unified voice AI assistant. It streamlines clinical documentation, automates repetitive administrative tasks, and securely surfaces critical patient records within strict HIPAA compliance parameters.
## Speech And Audio

  - **(2026)** [MAI-Transcribe-2.5: #1 on multilingual accuracy and speed, at $0.10 per hour of audio](https://techcommunity.microsoft.com/blog/-/mai-transcribe-2-5-1-on-multilingual-accuracy-and-speed-at-0-10/4578746) 🌟🌟🌟 <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> — Public preview launch of Microsoft AI's MAI-Transcribe-2.5 speech-to-text model in Microsoft Foundry, featuring 65 languages, 10,000-word keyword biasing, and sub-6-second hourly transcription.
## Videos

  - **(2026)** [Amazon ECS introduces new high-resolution metrics for faster service auto scaling](https://aws.amazon.com/blogs/aws/amazon-ecs-introduces-new-high-resolution-metrics-for-faster-service-auto-scaling) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Amazon ECS introduces new high-resolution metrics for faster service auto scaling covering Videos in AI (aws.amazon.com).

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md) | [AI Engineering: App Frameworks](./ai-eng-app-frameworks.md)

🔗 **See Also:** [Azure](./azure.md) | [Kubernetes Tools](./kubernetes-tools.md)

