/* Nubenetes Interactive 48-Concept AI Atlas (AI-Agnostic & Cloud Native)
 * Inspires from Mapa de la IA (#orq) with vendor-neutral equivalents across
 * Claude, OpenAI, Google Gemini, Mistral, Open Weights (vLLM), and Kubernetes.
 * Uses pure DOM creation APIs (no unsafe innerHTML) and Material document$ SPA hooks.
 */
(function () {
    "use strict";

    var STORAGE_KEY = "nubenetes_ai_atlas_mastered_v1";
    var SVG_NS = "http://www.w3.org/2000/svg";
    var ORIGIN_URL = "https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq";
    var PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLaeTtfcGN1dw";
    var PODCAST_URL = "https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA";

    var REGIONS = [
        { id: "F", name: "Foundations", count: 6, colorVar: "--ai-atlas-rF" },
        { id: "M", name: "Models", count: 6, colorVar: "--ai-atlas-rM" },
        { id: "P", name: "Interaction", count: 5, colorVar: "--ai-atlas-rP" },
        { id: "R", name: "Knowledge & RAG", count: 5, colorVar: "--ai-atlas-rR" },
        { id: "A", name: "Agents", count: 9, colorVar: "--ai-atlas-rA" },
        { id: "E", name: "Evaluation", count: 4, colorVar: "--ai-atlas-rE" },
        { id: "S", name: "Security & Ethics", count: 6, colorVar: "--ai-atlas-rS" },
        { id: "D", name: "Production", count: 7, colorVar: "--ai-atlas-rD" }
    ];

    var ROUTE_STEPS = [
        { step: 1, id: "ml", short: "ML", hint: "Basics" },
        { step: 2, id: "llm", short: "LLMs", hint: "Language" },
        { step: 3, id: "tok", short: "Tokens", hint: "& Context" },
        { step: 4, id: "prompt", short: "Prompting", hint: "Instructions" },
        { step: 5, id: "rag", short: "RAG", hint: "Grounding" },
        { step: 6, id: "tools", short: "Tool Use", hint: "APIs / MCP" },
        { step: 7, id: "agente", short: "Agents", hint: "& #orq" },
        { step: 8, id: "evals", short: "Evals", hint: "Judges & OTel" },
        { step: 9, id: "inj", short: "Prompt Inj", hint: "OWASP / EU" },
        { step: 10, id: "api", short: "APIs & K8s", hint: "Prod & FinOps" }
    ];

    // 48 concepts matching exact continental hexagon layout (x: 53..718, y: 58.7..442.7)
    var NODES = [
        // --- FOUNDATIONS (6) ---
        {
            id: "ml", sym: "ML", reg: "F", x: 53.0, y: 122.7,
            title: "Machine Learning",
            shortLabel: "Machine Learning",
            what: "Algorithms that extract statistical decision boundaries from labeled, unlabeled, or reward-driven data instead of executing hand-coded if/else rules.",
            why: "Not every prediction problem needs a generative LLM. Classic boosted trees, logistic regression, and anomaly detectors remain orders of magnitude faster, cheaper, and deterministic for tabular scoring and AIOps alerts.",
            agnostic: "Cloud Native stack: scikit-learn, XGBoost, PyTorch on Kubeflow Trainer, KubeRay, Vertex AI, SageMaker, or Azure ML.",
            connects: ["rn", "emb", "llm", "elegir"],
            video: { label: "Deep Dive: AI Atlas & 10-Step Learning Route", url: "https://www.youtube.com/watch?v=6zYTEQXKTFA&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Google Machine Learning Crash Course", url: "https://developers.google.com/machine-learning/crash-course" },
                { label: "Nubenetes Artificial Intelligence Hub", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "rn", sym: "NN", reg: "F", x: 126.9, y: 122.7,
            title: "Neural Networks",
            shortLabel: "Neural Nets",
            what: "Layered graphs of parameterized weights trained via backpropagation and gradient descent to learn non-linear representations across text, audio, images, and telemetry.",
            why: "Deep networks unlock unstructured modalities (vision, speech, embeddings) where manual feature engineering fails, at the cost of GPU/TPU compute and opaque internal activations.",
            agnostic: "Vendor-neutral frameworks: PyTorch and JAX compiled with CUDA, Triton, or ONNX Runtime across any cloud or bare-metal GPU fleet.",
            connects: ["ml", "tr", "emb", "vision"],
            video: { label: "Deep Dive: Foundations, Models & Context", url: "https://www.youtube.com/watch?v=OXcadlF6308&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "PyTorch Official Documentation", url: "https://pytorch.org/docs/stable/index.html" },
                { label: "NVDLI Open Deep Learning Curriculum", url: "https://github.com/NVDLI/fundamentals-of-deep-learning" }
            ]
        },
        {
            id: "tr", sym: "Tr", reg: "F", x: 89.9, y: 58.7,
            title: "Transformers",
            shortLabel: "Transformers",
            what: "Self-attention neural architecture introduced in 'Attention Is All You Need' that evaluates relationships across all tokens in parallel rather than step-by-step.",
            why: "Parallel training unlocked web-scale pretraining, while key-value (KV) attention matrices explain both quadratic prefill cost and why KV/prompt caching cuts production spend so dramatically.",
            agnostic: "Powers every major closed and open frontier model: Claude, GPT/o-series, Gemini, Mistral, Llama, DeepSeek, and Qwen served via Transformers, vLLM, or SGLang.",
            connects: ["rn", "llm", "tok", "cache"],
            video: { label: "Deep Dive: Foundations, Models & Context", url: "https://www.youtube.com/watch?v=OXcadlF6308&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Hugging Face Transformers Docs", url: "https://huggingface.co/docs/transformers/index" },
                { label: "vLLM Serving Documentation", url: "https://docs.vllm.ai/en/latest/" }
            ]
        },
        {
            id: "llm", sym: "LLM", reg: "F", x: 163.8, y: 58.7,
            title: "Large Language Models",
            shortLabel: "LLMs",
            what: "Billion-parameter transformer models pretrained to predict next tokens across corpora and aligned via SFT, RLHF, or DPO for synthesis, coding, and tool calling.",
            why: "LLMs act as probabilistic reasoning engines, not factual databases. Unchecked weights hallucinate post-cutoff or internal enterprise facts unless grounded via RAG and verifiable tools.",
            agnostic: "Treat LLMs as swappable commodities behind OpenAI-compatible gateways (LiteLLM, Envoy AI GW) spanning Claude, Gemini, GPT, Mistral, and open weights.",
            connects: ["tr", "tok", "claude", "gemini", "gpt"],
            video: { label: "Deep Dive: Foundations, Models & Context", url: "https://www.youtube.com/watch?v=OXcadlF6308&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "OpenAI API Overview", url: "https://platform.openai.com/docs/overview" },
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" }
            ]
        },
        {
            id: "tok", sym: "Tok", reg: "F", x: 200.8, y: 122.7,
            title: "Tokens and Context Window",
            shortLabel: "Tokens & Ctx",
            what: "Subword units (~0.75 English words) billed per input/output million alongside the finite working-memory window a model inspects on a single call.",
            why: "Giant 200K–2M windows still suffer 'lost-in-the-middle' attention dilution, slow Time-to-First-Token (TTFT), and ballooning multi-turn cost when raw dumps aren't curated.",
            agnostic: "Applies uniformly across Anthropic 200K–1M, OpenAI 128K–1M, Gemini 1M–2M, and self-hosted vLLM KV-cache memory limits.",
            connects: ["llm", "contexto", "cache", "elegir"],
            video: { label: "Short: Why 2M-Token Context Windows Still Fail", url: "https://www.youtube.com/watch?v=PfHp3mmzEe4&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" }
            ]
        },
        {
            id: "emb", sym: "Emb", reg: "F", x: 89.9, y: 186.7,
            title: "Embeddings",
            shortLabel: "Embeddings",
            what: "Dense floating-point vectors (typically 768–3,072 dimensions) encoding semantic meaning so conceptually similar passages sit close together in vector space.",
            why: "Embeddings enable semantic search and clustering beyond literal keywords, though pure dense similarity misses exact identifiers like CVEs, SKUs, and Kubernetes error strings.",
            agnostic: "Provider choices include OpenAI text-embedding-3, Gemini embeddings, Cohere Embed, Mistral Embed, or self-hosted BGE/Qwen models on Kubernetes.",
            connects: ["rn", "vec", "rag", "hib"],
            video: { label: "Short: Why Vector Search Fails on Error Codes", url: "https://www.youtube.com/watch?v=SqL8d_pUIiM&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OpenAI Embeddings Guide", url: "https://platform.openai.com/docs/guides/embeddings" },
                { label: "Google Gemini Embeddings Docs", url: "https://ai.google.dev/gemini-api/docs/embeddings" }
            ]
        },

        // --- MODELS (6) ---
        {
            id: "claude", sym: "Cla", reg: "M", x: 237.7, y: 58.7,
            title: "Claude (Anthropic)",
            shortLabel: "Claude",
            what: "Anthropic's frontier model family (Opus, Sonnet, Haiku) recognized for coding precision, disciplined instruction following, MCP support, and Extended Thinking.",
            why: "Available natively via Anthropic API as well as multi-cloud VPCs on Amazon Bedrock and Google Vertex AI for enterprise compliance and Private Link isolation.",
            agnostic: "Comparable frontier peers: OpenAI GPT/o-series and Google Gemini Pro/Flash; lighter triage tasks should route to Haiku, Gemini Flash-Lite, or GPT-mini.",
            connects: ["llm", "elegir", "cc", "think"],
            video: { label: "Podcast: Hardening Enterprise AI Beyond the Demo", url: PODCAST_URL },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "Amazon Bedrock Docs", url: "https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html" }
            ]
        },
        {
            id: "gemini", sym: "Gem", reg: "M", x: 311.6, y: 58.7,
            title: "Gemini (Google DeepMind)",
            shortLabel: "Gemini",
            what: "Google DeepMind's natively multimodal model family (Pro, Flash, Flash-Lite) offering up to 2M-token contexts, native audio/video ingestion, and search grounding.",
            why: "Multi-million-token native multimodal processing excels at full-repo audits, video/PDF synthesis, and high-throughput low-cost routing via Flash and Flash-Lite.",
            agnostic: "Accessible via Gemini API, Google Cloud Vertex AI, LiteLLM, and ADK; pairs directly with Claude or GPT via gateway routing.",
            connects: ["llm", "vision", "elegir", "adk"],
            video: { label: "Short: Tiered Model Routing FinOps", url: "https://www.youtube.com/watch?v=50bN3fLq38I&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" },
                { label: "Google Vertex AI Docs", url: "https://cloud.google.com/vertex-ai/docs" }
            ]
        },
        {
            id: "gpt", sym: "GPT", reg: "M", x: 385.5, y: 58.7,
            title: "GPT and o-Series (OpenAI)",
            shortLabel: "GPT / o-series",
            what: "OpenAI's flagship multimodal and test-time reasoning models powering Responses API, structured JSON decoding, Realtime audio, and Azure OpenAI Service.",
            why: "Defined the de facto REST API wire format copied across almost every gateway and open-weight runtime (vLLM, Ollama, LiteLLM).",
            agnostic: "Consumed via OpenAI API, Azure AI Foundry, or abstracted seamlessly behind Envoy AI Gateway / LiteLLM alongside Claude, Gemini, and Mistral.",
            connects: ["llm", "json", "think", "elegir"],
            video: { label: "Short: Extended Thinking & Reasoning Models", url: "https://www.youtube.com/watch?v=M3z_I2I8MJc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OpenAI API Overview", url: "https://platform.openai.com/docs/overview" },
                { label: "Azure AI Foundry Overview", url: "https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry" }
            ]
        },
        {
            id: "mistral", sym: "Mis", reg: "M", x: 422.4, y: 122.7,
            title: "Mistral AI",
            shortLabel: "Mistral",
            what: "European frontier and open-weight model family (Mistral Large, Codestral, Pixtral, Mixtral) built for multilingual accuracy, code generation, and EU sovereignty.",
            why: "Offers strong European regulatory posture, Apache-2.0 open weights for air-gapped clusters, and competitive latency-to-quality economics.",
            agnostic: "Deployable via La Plateforme SaaS, Azure/Bedrock/Vertex managed catalogs, or self-hosted on Kubernetes GPUs via vLLM and OpenShift AI.",
            connects: ["abiertos", "euai", "elegir", "api"],
            video: { label: "Deep Dive: Foundations, Models & Context", url: "https://www.youtube.com/watch?v=OXcadlF6308&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Mistral AI Documentation", url: "https://docs.mistral.ai/" },
                { label: "vLLM Serving Documentation", url: "https://docs.vllm.ai/en/latest/" }
            ]
        },
        {
            id: "abiertos", sym: "Open", reg: "M", x: 348.6, y: 122.7,
            title: "Open-Weight and Local Models",
            shortLabel: "Open Weights",
            what: "Downloadable model weights (Meta Llama, DeepSeek, Qwen, Gemma, Phi, Mistral) runnable inside your private VPC, Kubernetes cluster, or laptop.",
            why: "Eliminates third-party token egress for regulated workloads and cuts unit cost by 40–70% on sustained 24/7 inference—provided GPU fleet utilization is high enough.",
            agnostic: "Serve uniformly via vLLM, SGLang, NVIDIA NIM, or Ollama behind KServe / Kubernetes Gateway API Inference Extension.",
            connects: ["mistral", "elegir", "foundry", "docker"],
            video: { label: "Short: Serverless vs Kubernetes for Production AI", url: "https://www.youtube.com/watch?v=o48DreBhnsc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "vLLM Serving Documentation", url: "https://docs.vllm.ai/en/latest/" },
                { label: "Ollama Documentation", url: "https://ollama.com/" }
            ]
        },
        {
            id: "elegir", sym: "Pick", reg: "M", x: 274.7, y: 122.7,
            title: "Model Selection and Tiered Routing",
            shortLabel: "Model Routing",
            what: "Matching each workload to the smallest, cheapest model that clears your eval threshold rather than defaulting every call to an expensive flagship tier.",
            why: "Routing simple classification, extraction, and guardrail checks to small/fast models (Haiku, Flash-Lite, GPT-mini, Qwen) typically cuts inference bills by 60–85%.",
            agnostic: "Enforce routing declaratively via LiteLLM Proxy, Envoy AI Gateway, or cloud model routers using automated evals before changing weights.",
            connects: ["claude", "gemini", "gpt", "abiertos", "api", "evals"],
            video: { label: "Short: Tiered Model Routing FinOps", url: "https://www.youtube.com/watch?v=50bN3fLq38I&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "LiteLLM Proxy Routing", url: "https://docs.litellm.ai/docs/" },
                { label: "Envoy AI Gateway", url: "https://aigateway.envoyproxy.io/" }
            ]
        },

        // --- INTERACTION (5) ---
        {
            id: "prompt", sym: "Pr", reg: "P", x: 311.6, y: 186.7,
            title: "Prompt Engineering",
            shortLabel: "Prompting",
            what: "Designing unambiguous system instructions, output formats, few-shot examples, clear XML/Markdown delimiters, and explicit uncertainty/abstention rules.",
            why: "Clear prompts establish deterministic behavioral guardrails, but wording tweaks alone fail once agents manage multi-step state, retrieved context, and tools.",
            agnostic: "Version-control prompts in Git and regression-test them across Claude, Gemini, GPT, and open models using Promptfoo or Ragas.",
            connects: ["contexto", "json", "think", "evals"],
            video: { label: "Short: Prompt Engineering vs Context Engineering", url: "https://www.youtube.com/watch?v=IUh4NZGtYWc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Prompt Engineering", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "OpenAI Prompt Engineering", url: "https://platform.openai.com/docs/guides/prompt-engineering" }
            ]
        },
        {
            id: "contexto", sym: "Ctx", reg: "P", x: 385.5, y: 186.7,
            title: "Context Engineering",
            shortLabel: "Context Eng",
            what: "Curating the entire token payload sent at inference—system instructions, retrieved chunks, memory, tool schemas, and compacted history—as scarce runtime RAM.",
            why: "Most production agent failures are context failures: stale docs, 60 unused tool definitions, or raw error logs overflowing signal quality long before model IQ limits.",
            agnostic: "Universal principle across every vendor: lazy-load SKILL.md/AGENTS.md, isolate subagent contexts (#orq), and prune tool outputs before storing turns.",
            connects: ["tok", "prompt", "orq", "skills", "mem"],
            video: { label: "Short: Prompt Engineering vs Context Engineering", url: "https://www.youtube.com/watch?v=IUh4NZGtYWc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic: Building Effective Agents", url: "https://www.anthropic.com/engineering/building-effective-agents" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "json", sym: "JSON", reg: "P", x: 459.4, y: 186.7,
            title: "Structured Outputs",
            shortLabel: "Structured",
            what: "Grammar-constrained decoding enforcing an exact JSON Schema or Pydantic contract on every model completion.",
            why: "Eliminates fragile regex extraction, Markdown code-fence surprises, and silent pipeline crashes whenever downstream databases or APIs consume LLM outputs.",
            agnostic: "Natively supported across Claude Tool Use/Structured Outputs, OpenAI response_format, Gemini response_schema, and vLLM guided decoding.",
            connects: ["prompt", "tools", "api"],
            video: { label: "Short: Never Parse LLM Prose With Regex", url: "https://www.youtube.com/watch?v=-lmODwav-g4&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OpenAI Structured Outputs / API", url: "https://platform.openai.com/docs/overview" },
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" }
            ]
        },
        {
            id: "think", sym: "Rsn", reg: "P", x: 348.6, y: 250.7,
            title: "Reasoning and Extended Thinking",
            shortLabel: "Reasoning",
            what: "Test-time compute allocating hidden scratchpad reasoning steps before emitting final answers or tool calls.",
            why: "Dramatically improves multi-file debugging, Kubernetes root-cause triage, and math accuracy—but adds latency and hidden thinking-token cost on trivial requests.",
            agnostic: "Map per route across Claude Extended Thinking, OpenAI o-series reasoning_effort, Gemini Thinking Budget, and open-weight DeepSeek-R1/Qwen thinking.",
            connects: ["claude", "gpt", "gemini", "elegir"],
            video: { label: "Short: Extended Thinking & Reasoning Models", url: "https://www.youtube.com/watch?v=M3z_I2I8MJc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" }
            ]
        },
        {
            id: "vision", sym: "MM", reg: "P", x: 496.3, y: 122.7,
            title: "Multimodal Processing",
            shortLabel: "Multimodal",
            what: "Processing interleaved text, UI screenshots, architecture diagrams, PDFs, audio, and video natively in a single foundation model pass.",
            why: "Replaces brittle OCR + captioning glue pipelines when inspecting invoices, Grafana dashboards, Kubernetes manifests, or voice telemetry.",
            agnostic: "Native across Gemini (including audio/video), Claude Vision/PDFs, GPT Vision/Realtime, and Pixtral / Qwen-VL open-weight models.",
            connects: ["rn", "gemini", "claude", "chunk"],
            video: { label: "Deep Dive: Foundations, Models & Context", url: "https://www.youtube.com/watch?v=OXcadlF6308&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Google Gemini Multimodal Docs", url: "https://ai.google.dev/gemini-api/docs" },
                { label: "Mistral AI Documentation", url: "https://docs.mistral.ai/" }
            ]
        },

        // --- KNOWLEDGE & RAG (5) ---
        {
            id: "rag", sym: "RAG", reg: "R", x: 274.7, y: 250.7,
            title: "Retrieval-Augmented Generation",
            shortLabel: "RAG",
            what: "Fetching relevant, access-controlled snippets from private corpora at query time and injecting them as verifiable evidence before generation.",
            why: "Keeps answers fresh without expensive retraining, cuts hallucinations, preserves source citations, and honors per-user document ACL permissions.",
            agnostic: "Build portably with LlamaIndex/LangGraph + Qdrant/pgvector, or use managed Foundry IQ, Bedrock Knowledge Bases, or Vertex RAG Engine.",
            connects: ["vec", "hib", "chunk", "ctxret", "aluc"],
            video: { label: "Deep Dive: Enterprise Knowledge & RAG Mastery", url: "https://www.youtube.com/watch?v=DqS6hJWRCbI&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" },
                { label: "Ragas RAG Evaluation", url: "https://docs.ragas.io/en/stable/" }
            ]
        },
        {
            id: "vec", sym: "Vec", reg: "R", x: 163.8, y: 186.7,
            title: "Vector Search",
            shortLabel: "Vector Search",
            what: "Indexing embeddings via HNSW or IVF-PQ structures to retrieve the top-k semantically nearest chunks in milliseconds.",
            why: "Vector similarity handles synonyms and natural phrasing gracefully, yet fails on exact error codes, SKUs, and version numbers when used alone.",
            agnostic: "Vendor-neutral engines: Qdrant, Weaviate, Milvus, PostgreSQL pgvector, Redis, OpenSearch, or managed Azure AI Search / Pinecone.",
            connects: ["emb", "rag", "hib"],
            video: { label: "Short: Why Vector Search Fails on Error Codes", url: "https://www.youtube.com/watch?v=SqL8d_pUIiM&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Qdrant Vector Database Docs", url: "https://qdrant.tech/documentation/" },
                { label: "OpenAI Embeddings Guide", url: "https://platform.openai.com/docs/guides/embeddings" }
            ]
        },
        {
            id: "hib", sym: "Hyb", reg: "R", x: 200.8, y: 250.7,
            title: "Hybrid Search & Reranking",
            shortLabel: "Hybrid Search",
            what: "Combining dense vector retrieval with sparse BM25 keyword search via Reciprocal Rank Fusion (RRF), rescored by a cross-encoder reranker.",
            why: "Production default for technical RAG: catches exact Kubernetes error flags ('CrashLoopBackOff'), CVE IDs, and semantic intent simultaneously.",
            agnostic: "Supported natively in Qdrant, Weaviate, Elastic/OpenSearch, PostgreSQL pgvector + tsvector, paired with BGE or Cohere rerankers.",
            connects: ["vec", "rag", "ctxret"],
            video: { label: "Short: Hybrid BM25 + Reranking Fix", url: "https://www.youtube.com/watch?v=SqL8d_pUIiM&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Qdrant Hybrid Search Docs", url: "https://qdrant.tech/documentation/" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "chunk", sym: "Chk", reg: "R", x: 126.9, y: 250.7,
            title: "Document Chunking",
            shortLabel: "Chunking",
            what: "Splitting PDFs, wikis, and codebases along structural boundaries (headings, tables, functions) rather than blind fixed token counts.",
            why: "Naive 500-token slices sever table headers and orphan pronouns, causing top retrieval hits to lose all meaning before reaching the model.",
            agnostic: "Use layout-aware open parsers such as Docling, Unstructured, or LlamaParse feeding any downstream vector or graph index.",
            connects: ["rag", "ctxret", "hib", "vision"],
            video: { label: "Short: Fixing Broken RAG Chunk Context", url: "https://www.youtube.com/watch?v=CcjFDvCdxfk&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Contextual Retrieval", url: "https://www.anthropic.com/news/contextual-retrieval" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "ctxret", sym: "CR", reg: "R", x: 237.7, y: 186.7,
            title: "Contextual Retrieval (and GraphRAG / OKF)",
            shortLabel: "Ctx Retrieval",
            what: "Prepending LLM-generated situational context (doc title, section, entity scope) to every chunk before embedding + BM25 indexing.",
            why: "Cuts top retrieval failures dramatically (~49–67% in Anthropic benchmarks) by preserving parent document provenance on every isolated snippet.",
            agnostic: "Pioneered by Anthropic's Contextual Retrieval; vendor-neutral complements include GraphRAG (Neo4j), LightRAG, and Open Knowledge Format (OKF).",
            connects: ["chunk", "hib", "rag", "cache"],
            video: { label: "Short: Contextual Retrieval vs GraphRAG & OKF", url: "https://www.youtube.com/watch?v=CcjFDvCdxfk&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Contextual Retrieval", url: "https://www.anthropic.com/news/contextual-retrieval" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },

        // --- AGENTS (9) ---
        {
            id: "agente", sym: "Ag", reg: "A", x: 496.3, y: 250.7,
            title: "What Is an Agent?",
            shortLabel: "Agents",
            what: "Systems where an LLM dynamically decides next actions in an Observe-Plan-Act loop with tools until completion or guardrail stop criteria fire.",
            why: "Reserve autonomous loops for open-ended tasks where steps cannot be enumerated upfront; deterministic workflows beat agents on cost and repeatability.",
            agnostic: "Vendor-neutral pattern implementable in plain Python loops, LangGraph, Google ADK, OpenAI Agents SDK, Claude Agent SDK, or AWS Strands.",
            connects: ["tools", "mcp", "orq", "lg", "asi"],
            video: { label: "Short: Workflows vs Autonomous Agents", url: "https://www.youtube.com/watch?v=HUvO6fx9_6s&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic: Building Effective Agents", url: "https://www.anthropic.com/engineering/building-effective-agents" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "tools", sym: "Tool", reg: "A", x: 422.4, y: 250.7,
            title: "Tool Use (Function Calling)",
            shortLabel: "Tool Use",
            what: "Passing typed JSON tool definitions so models emit structured invocations executed by deterministic backend code.",
            why: "Clean parameter descriptions and explicit input validation matter as much as model quality—never expose raw destructive shell or SQL power without scoping.",
            agnostic: "Standardized across Claude, OpenAI, Gemini, and Mistral APIs, or portable externally via Model Context Protocol (MCP).",
            connects: ["json", "agente", "mcp", "asi"],
            video: { label: "Deep Dive: AI Agents, MCP & #orq Orchestration", url: "https://www.youtube.com/watch?v=VTGXzf77Jn0&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Model Context Protocol (MCP)", url: "https://modelcontextprotocol.io/introduction" },
                { label: "Anthropic: Building Effective Agents", url: "https://www.anthropic.com/engineering/building-effective-agents" }
            ]
        },
        {
            id: "mcp", sym: "MCP", reg: "A", x: 570.3, y: 250.7,
            title: "Model Context Protocol (MCP)",
            shortLabel: "MCP",
            what: "Open client-server protocol ('USB-C for AI') standardizing how any model host connects safely to tools, data resources, and prompt templates.",
            why: "Replaces brittle N-by-M custom API glue with reusable servers over stdio or Streamable HTTP with centralized auth, RBAC, and gateway governance.",
            agnostic: "Adopted broadly across Anthropic Claude, Google Gemini CLI/ADK, OpenAI, Cursor, VS Code, LangGraph, and Kubernetes-hosted enterprise gateways.",
            connects: ["tools", "agente", "orq", "skills", "cc"],
            video: { label: "Short: MCP in 60s — The USB-C Standard for AI", url: "https://www.youtube.com/watch?v=W3Dp91U6RiI&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Model Context Protocol (MCP)", url: "https://modelcontextprotocol.io/introduction" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "orq", sym: "Orq", reg: "A", x: 533.3, y: 186.7,
            title: "Multi-Agent Orchestration (#orq)",
            shortLabel: "Multi-Agent",
            what: "Multiple specialist subagents dividing complex work, coordinated either by a supervisor lead agent or a deterministic orchestration graph.",
            why: "CRITICAL TRADE-OFF (#orq): Multi-agent systems burn 4–15x more tokens and add latency vs. 1 well-tooled agent. Justified ONLY for context-window saturation, parallel exploration, or isolation—and ALWAYS split by CONTEXT boundary, NOT superficial task type.",
            agnostic: "Build vendor-neutrally with LangGraph, Google ADK + A2A, AWS Strands, Microsoft Agent Framework, OpenAI Agents SDK, or Claude Agent SDK.",
            connects: ["agente", "lg", "adk", "contexto", "evals"],
            video: { label: "Short: The #orq Golden Rule (Split by Context)", url: "https://www.youtube.com/watch?v=X6QFbm5Q3Ug&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Building Multi-Agent Systems (Jan 2026)", url: "https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them" },
                { label: "How We Built Our Multi-Agent Research System", url: "https://www.anthropic.com/engineering/multi-agent-research-system" },
                { label: "Original Interactive Mapa de la IA (#orq)", url: ORIGIN_URL }
            ]
        },
        {
            id: "lg", sym: "LG", reg: "A", x: 607.2, y: 186.7,
            title: "LangGraph (and Graph Orchestrators)",
            shortLabel: "LangGraph",
            what: "Stateful cyclic graph orchestration framework supporting durable Postgres checkpoints, conditional routing, and clean human-in-the-loop (HITL) interrupts.",
            why: "Prevents fragile recursive while-loops by giving production teams inspectable state transitions, pause/resume recovery, and deterministic control planes.",
            agnostic: "Model-agnostic Python/JS framework working identically with Claude, GPT, Gemini, Mistral, or vLLM; complements Temporal and PydanticAI.",
            connects: ["orq", "agente", "mem", "adk"],
            video: { label: "Short: LangGraph vs ADK vs OpenAI vs Claude SDK", url: "https://www.youtube.com/watch?v=S6B-JfKPzz8&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "LangGraph Official Documentation", url: "https://langchain-ai.github.io/langgraph/" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "adk", sym: "ADK", reg: "A", x: 644.1, y: 250.7,
            title: "Google ADK (and A2A Multi-Agent SDKs)",
            shortLabel: "Google ADK",
            what: "Google's open modular Agent Development Kit supporting hierarchical subagents, bidirectional audio/video streams, MCP, and Agent2Agent (A2A) discovery.",
            why: "Pairs code-first local testing cleanly with Cloud Run, GKE, or Vertex AI Agent Engine deployment while talking across vendor stacks via LiteLLM and A2A.",
            agnostic: "Direct peers include OpenAI Agents SDK, Claude Agent SDK, AWS Strands Agents, and Microsoft Agent Framework (AutoGen + Semantic Kernel).",
            connects: ["gemini", "orq", "lg", "mcp"],
            video: { label: "Short: LangGraph vs ADK vs OpenAI vs Claude SDK", url: "https://www.youtube.com/watch?v=S6B-JfKPzz8&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Google ADK Documentation", url: "https://google.github.io/adk-docs/" },
                { label: "Agent2Agent (A2A) Protocol", url: "https://a2a-protocol.org/latest/" }
            ]
        },
        {
            id: "skills", sym: "Sk", reg: "A", x: 311.6, y: 314.7,
            title: "Skills (SKILL.md & AGENTS.md)",
            shortLabel: "Skills",
            what: "Modular Markdown instruction packages and runbooks lazy-loaded on demand only when a user task matches a skill's domain trigger.",
            why: "Prevents bloating root system prompts with dozens of specialized workflows and CLI recipes, preserving token headroom and instruction accuracy.",
            agnostic: "Standardized via open AGENTS.md and SKILL.md formats across Claude Code, Antigravity, Gemini CLI, Codex, Copilot, and Cursor.",
            connects: ["contexto", "mcp", "cc", "prompt"],
            video: { label: "Short: Lazy-Loading Runbooks Without Bloat", url: "https://www.youtube.com/watch?v=-SNaEpRkP58&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "AGENTS.md Open Standard", url: "https://agents.md/" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "mem", sym: "Mem", reg: "A", x: 385.5, y: 314.7,
            title: "Agent Memory",
            shortLabel: "Memory",
            what: "Separating ephemeral working session state from persistent cross-session episodic (past fixes), semantic (facts/prefs), and procedural memory.",
            why: "Without explicit schema boundaries, tenant scoping, and TTL pruning, stale or corrupted agent memories poison future runs silently.",
            agnostic: "Implement with Redis for low-latency checkpoints and PostgreSQL + pgvector, Mem0, Graphiti, or Letta for governed long-term memory.",
            connects: ["contexto", "lg", "rag", "inj"],
            video: { label: "Short: Short-Term Redis vs Episodic Memory", url: "https://www.youtube.com/watch?v=plkBmgerG54&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "LangGraph Persistence Docs", url: "https://langchain-ai.github.io/langgraph/" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },
        {
            id: "cc", sym: "Code", reg: "A", x: 459.4, y: 314.7,
            title: "Coding Agents",
            shortLabel: "Coding Agents",
            what: "Terminal and IDE agents capable of searching multi-file repositories, editing code, running test suites, invoking linters, and opening pull requests.",
            why: "Require deterministic guardrails: isolated container/microVM sandboxes, strict test gates, branch protection, and human code review.",
            agnostic: "Claude Code pairs with vendor-neutral equivalents including Gemini CLI, Google Antigravity, OpenAI Codex, GitHub Copilot, Cursor, and OpenHands.",
            connects: ["claude", "mcp", "skills", "docker", "ci"],
            video: { label: "Short: Coding Agents Compared", url: "https://www.youtube.com/watch?v=7MVCUY9wda0&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },

        // --- EVALUATION (4) ---
        {
            id: "evals", sym: "Eval", reg: "E", x: 533.3, y: 314.7,
            title: "Automated Evaluations (Evals)",
            shortLabel: "Evals",
            what: "Versioned golden input/output datasets and assertions scoring task accuracy, groundedness, latency, and token cost across code and prompt changes.",
            why: "Without repeatable eval gates in CI, changing a single line in a system prompt or swapping models introduces silent regressions in production.",
            agnostic: "Open multi-provider tools: Promptfoo, DeepEval, Ragas, and UK AISI Inspect AI integrate cleanly with GitHub Actions.",
            connects: ["juez", "obs", "ci", "orq", "elegir"],
            video: { label: "Deep Dive: Evals, Security & EU AI Act", url: "https://www.youtube.com/watch?v=R_pNABgf5vs&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Ragas Evaluation Docs", url: "https://docs.ragas.io/en/stable/" },
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" }
            ]
        },
        {
            id: "juez", sym: "Jdg", reg: "E", x: 607.2, y: 314.7,
            title: "LLM as a Judge",
            shortLabel: "LLM Judge",
            what: "Using a strong rubric-guided model to grade open-ended clarity, policy adherence, faithfulness, and tool trajectories when exact string diffs fall short.",
            why: "Always calibrate judges against human-labeled golden sets to eliminate verbosity bias, position bias, and self-preference for a vendor's own model outputs.",
            agnostic: "Pair an independent judge provider (e.g., evaluate OpenAI/Llama responses with Claude or Gemini) using Ragas or Langfuse evaluators.",
            connects: ["evals", "aluc", "obs"],
            video: { label: "Short: LLM-as-a-Judge & CI Eval Gates", url: "https://www.youtube.com/watch?v=mhDlRwRAAiY&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Ragas Evaluation Docs", url: "https://docs.ragas.io/en/stable/" },
                { label: "Langfuse Evaluation Docs", url: "https://langfuse.com/docs" }
            ]
        },
        {
            id: "obs", sym: "Obs", reg: "E", x: 718.0, y: 250.7,
            title: "GenAI Observability & Tracing",
            shortLabel: "Observability",
            what: "Distributed trace trees capturing prompts, retrieved chunks, MCP tool latency, retries, token spend, and model errors across every turn.",
            why: "Essential to diagnose multi-agent token explosions (#orq), slow vector queries, and guardrail triggers before they violate SLA or FinOps budgets.",
            agnostic: "Instrument once with OpenTelemetry GenAI semantic conventions exporting to Langfuse, Arize Phoenix, LangSmith, Grafana, or Datadog.",
            connects: ["evals", "orq", "api", "ci"],
            video: { label: "Deep Dive: Evals, Security & EU AI Act", url: "https://www.youtube.com/watch?v=R_pNABgf5vs&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OpenTelemetry GenAI Conventions", url: "https://opentelemetry.io/docs/specs/semconv/gen-ai/" },
                { label: "Langfuse Documentation", url: "https://langfuse.com/docs" }
            ]
        },
        {
            id: "aluc", sym: "Hal", reg: "E", x: 681.1, y: 314.7,
            title: "Hallucinations",
            shortLabel: "Hallucinations",
            what: "Confidently fabricated facts, non-existent API flags, or ungrounded claims arising when probabilistic next-token models lack verified context.",
            why: "Mitigated only via layered controls: hybrid RAG + reranking, strict citation schemas, low temperature/reasoning verification, and abstention policies.",
            agnostic: "Universal failure mode across all LLMs; enforce continuous faithfulness scoring via Ragas and NeMo Guardrails.",
            connects: ["rag", "evals", "juez", "prompt"],
            video: { label: "Deep Dive: Enterprise Knowledge & RAG Mastery", url: "https://www.youtube.com/watch?v=DqS6hJWRCbI&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Ragas Faithfulness Metrics", url: "https://docs.ragas.io/en/stable/" },
                { label: "Nubenetes 48-Concept AI Atlas", url: "https://nubenetes.com/ai/" }
            ]
        },

        // --- SECURITY & ETHICS (6) ---
        {
            id: "inj", sym: "Inj", reg: "S", x: 496.3, y: 378.7,
            title: "Prompt Injection",
            shortLabel: "Prompt Inj",
            what: "Adversarial instructions hidden in user prompts or untrusted external content (HTML, PDFs, Jira issues, logs) to hijack model behavior.",
            why: "Indirect injection turns autonomous agents with email, SQL, or shell access into exfiltration proxies unless external data is strictly isolated.",
            agnostic: "Defend at architecture level with structural data-instruction separation, prompt shields (Lakera, NeMo Guardrails), and least-privilege scopes.",
            connects: ["owasp", "asi", "rag", "mcp"],
            video: { label: "Short: Stop Prompt Injection & Agent Hijacking", url: "https://www.youtube.com/watch?v=COuF-ptWzVk&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OWASP Top 10 for LLMs", url: "https://genai.owasp.org/llm-top-10/" },
                { label: "gVisor Container Sandbox", url: "https://gvisor.dev/docs/" }
            ]
        },
        {
            id: "owasp", sym: "T10", reg: "S", x: 570.3, y: 378.7,
            title: "OWASP Top 10 for LLM Applications",
            shortLabel: "OWASP LLM",
            what: "Standard enterprise threat catalog spanning Prompt Injection (LLM01), Sensitive Data Disclosure, Supply Chain, Data Poisoning, and Excessive Agency.",
            why: "Gives AppSec teams, CISO reviewers, and DevSecOps pipelines a common vendor-neutral threat model prior to production approval.",
            agnostic: "Applies equally to SaaS frontier APIs (Claude, OpenAI, Gemini) and self-hosted open-weight endpoints (vLLM, AKS, EKS, OpenShift AI).",
            connects: ["inj", "asi", "nist", "euai"],
            video: { label: "Deep Dive: Evals, Security & EU AI Act", url: "https://www.youtube.com/watch?v=R_pNABgf5vs&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OWASP LLM Top 10 Project", url: "https://genai.owasp.org/llm-top-10/" },
                { label: "NIST AI Risk Management Framework", url: "https://www.nist.gov/itl/ai-risk-management-framework" }
            ]
        },
        {
            id: "asi", sym: "ASI", reg: "S", x: 422.4, y: 378.7,
            title: "Agentic AI Risks and Sandboxing",
            shortLabel: "Agentic Risks",
            what: "Compound vulnerabilities emerging when models hold real credentials, run code, or delegate across multi-agent networks (privilege escalation, RCE, loops).",
            why: "Minimize blast radius: execute generated code/tools inside gVisor or Firecracker microVMs, bind SPIFFE workload IDs, and require HITL gates on mutations.",
            agnostic: "Deploy cross-vendor zero-trust controls via gVisor, Kata Containers, SPIFFE/SPIRE, OAuth2 OBO, and Kubernetes NetworkPolicies.",
            connects: ["inj", "owasp", "tools", "cc", "docker"],
            video: { label: "Short: Stop Agent Hijacking With gVisor & SPIFFE", url: "https://www.youtube.com/watch?v=COuF-ptWzVk&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "gVisor Sandbox Docs", url: "https://gvisor.dev/docs/" },
                { label: "SPIFFE Workload Identity", url: "https://spiffe.io/docs/latest/spiffe-about/overview/" }
            ]
        },
        {
            id: "nist", sym: "RMF", reg: "S", x: 459.4, y: 442.7,
            title: "NIST AI Risk Management Framework",
            shortLabel: "NIST AI RMF",
            what: "Structured lifecycle governance framework built around four continuous functions—Govern, Map, Measure, and Manage—for trustworthy AI systems.",
            why: "Bridges executive compliance with concrete CI/CD engineering artifacts: system cards, threat models, continuous evals, and incident playbooks.",
            agnostic: "Vendor-neutral standard used globally alongside ISO/IEC 42001 across cloud providers and regulated Kubernetes estates.",
            connects: ["owasp", "euai", "etica", "evals"],
            video: { label: "Short: EU AI Act & NIST AI RMF in 60s", url: "https://www.youtube.com/watch?v=0fc9QxMQmqA&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "NIST AI RMF Official Portal", url: "https://www.nist.gov/itl/ai-risk-management-framework" },
                { label: "EU AI Act Service Desk", url: "https://artificialintelligenceact.eu/" }
            ]
        },
        {
            id: "euai", sym: "UE", reg: "S", x: 533.3, y: 442.7,
            title: "EU AI Act",
            shortLabel: "EU AI Act",
            what: "Binding European regulation classifying AI systems into Unacceptable, High-Risk, Limited-Transparency (synthetic media disclosure), and Minimal risk tiers.",
            why: "Mandates data provenance, synthetic media tagging, audit logs, human oversight, and FLOPs/safety reporting—directly favoring sovereign EU regions and open audit trails.",
            agnostic: "Affects all providers operating in Europe (Anthropic, OpenAI, Google, Mistral, enterprise self-hosted models on EU clouds/Kubernetes).",
            connects: ["nist", "etica", "obs", "mistral"],
            video: { label: "Short: EU AI Act & NIST AI RMF in 60s", url: "https://www.youtube.com/watch?v=0fc9QxMQmqA&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "EU AI Act Service Desk", url: "https://artificialintelligenceact.eu/" },
                { label: "NIST AI RMF Official Portal", url: "https://www.nist.gov/itl/ai-risk-management-framework" }
            ]
        },
        {
            id: "etica", sym: "Et", reg: "S", x: 607.2, y: 442.7,
            title: "AI Ethics & Responsible Governance",
            shortLabel: "AI Ethics",
            what: "Operational commitments to fairness, non-discrimination, explainability, intellectual-property provenance, environmental sustainability, and human agency.",
            why: "Embedding human accountability and bias audits upfront protects users and avoids costly legal or reputational rollbacks after launch.",
            agnostic: "Guided internationally by UNESCO Recommendation on the Ethics of AI and implemented through model cards, audit logs, and HITL gates.",
            connects: ["euai", "nist", "evals"],
            video: { label: "Deep Dive: Evals, Security & EU AI Act", url: "https://www.youtube.com/watch?v=R_pNABgf5vs&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "UNESCO Recommendation on AI Ethics", url: "https://www.unesco.org/en/artificial-intelligence/recommendation-ethics" },
                { label: "EU AI Act Service Desk", url: "https://artificialintelligenceact.eu/" }
            ]
        },

        // --- PRODUCTION (7) ---
        {
            id: "api", sym: "API", reg: "D", x: 348.6, y: 378.7,
            title: "APIs and AI Gateways",
            shortLabel: "APIs / GW",
            what: "Centralizing provider keys, OIDC auth, token rate limits, cost attribution, fallback routing, and guardrails behind a unified gateway layer.",
            why: "Calling SaaS LLM endpoints with hardcoded keys in microservices guarantees outage vulnerability, quota surprises, and zero FinOps chargeback.",
            agnostic: "Standardize on Envoy AI Gateway, LiteLLM Proxy, Kong AI Gateway, Azure APIM GenAI, or Cloudflare AI Gateway across any cloud.",
            connects: ["cache", "batch", "elegir", "obs", "aca"],
            video: { label: "Deep Dive: Production AI & Cloud Native FinOps", url: "https://www.youtube.com/watch?v=G3YfNSjLidw&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Envoy AI Gateway", url: "https://aigateway.envoyproxy.io/" },
                { label: "LiteLLM Proxy Docs", url: "https://docs.litellm.ai/docs/" }
            ]
        },
        {
            id: "cache", sym: "Cch", reg: "D", x: 274.7, y: 378.7,
            title: "Prompt and KV Caching",
            shortLabel: "Prompt Cache",
            what: "Pinning static prefixes (long system instructions, tool schemas, repo maps, reference docs) so inference servers reuse precomputed KV tensors.",
            why: "Slashes input token billing by 50–90% and drastically reduces Time-to-First-Token—keep dynamic user queries strictly at the tail of the prompt.",
            agnostic: "Available via Anthropic explicit cache_control, OpenAI & Gemini automatic/context caching, and self-hosted vLLM Automatic Prefix Caching (APC).",
            connects: ["tr", "tok", "api", "batch"],
            video: { label: "Short: Cut LLM Costs 50–90% With Prompt Caching", url: "https://www.youtube.com/watch?v=VyLXyZRoQ6c&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Anthropic Documentation", url: "https://docs.anthropic.com/en/docs/welcome" },
                { label: "vLLM Serving Documentation", url: "https://docs.vllm.ai/en/latest/" }
            ]
        },
        {
            id: "batch", sym: "Bat", reg: "D", x: 200.8, y: 378.7,
            title: "Asynchronous Batch Processing",
            shortLabel: "Batch API",
            what: "Submitting thousands of non-interactive prompts (evals, document classification, catalog enrichment) for asynchronous 24-hour completion.",
            why: "Batch endpoints cut token costs by ~50% across major labs while insulating real-time interactive APIs from rate-limit (429) starvation.",
            agnostic: "Offered identically by Anthropic Message Batches, OpenAI Batch API, Gemini Batch, Bedrock/Vertex batch jobs, or Kubernetes Kueue GPU queues.",
            connects: ["cache", "api", "evals", "ci"],
            video: { label: "Short: Prompt Caching & Batch API Savings", url: "https://www.youtube.com/watch?v=VyLXyZRoQ6c&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "OpenAI API Overview", url: "https://platform.openai.com/docs/overview" },
                { label: "Google Gemini API Docs", url: "https://ai.google.dev/gemini-api/docs" }
            ]
        },
        {
            id: "docker", sym: "OCI", reg: "D", x: 237.7, y: 442.7,
            title: "Containers (Docker & OCI)",
            shortLabel: "Containers",
            what: "Packaging orchestrator APIs, MCP servers, vector workers, and CUDA/vLLM engines into immutable OCI container images.",
            why: "Guarantees bit-for-bit parity from laptop development through CI evaluation sandboxes to Serverless Containers or multi-node Kubernetes GPU pools.",
            agnostic: "Built with Docker / BuildKit / Podman, scanned via Trivy/Cosign, and deployed identically on ACA, Cloud Run, Fargate, or AKS/EKS/GKE.",
            connects: ["ci", "aca", "foundry", "asi"],
            video: { label: "Deep Dive: Production AI & Cloud Native FinOps", url: "https://www.youtube.com/watch?v=G3YfNSjLidw&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Docker Official Documentation", url: "https://docs.docker.com/" },
                { label: "Kubernetes Components", url: "https://kubernetes.io/docs/concepts/overview/components/" }
            ]
        },
        {
            id: "ci", sym: "CI", reg: "D", x: 163.8, y: 442.7,
            title: "CI/CD and Eval Gates",
            shortLabel: "Eval CI/CD",
            what: "Automated pipelines linting schemas, running security scanners, executing LLM eval datasets, and promoting canary releases via GitOps.",
            why: "Production AI blends code + prompts + tool manifests; GitOps rollbacks and pre-merge eval gates prevent broken agent graphs from hitting users.",
            agnostic: "Orchestrate via GitHub Actions, GitLab CI, Bitbucket Pipelines, and Argo CD progressive rollouts across cloud or Kubernetes.",
            connects: ["evals", "docker", "aca", "foundry"],
            video: { label: "Deep Dive: Production AI & Cloud Native FinOps", url: "https://www.youtube.com/watch?v=G3YfNSjLidw&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Argo CD GitOps Documentation", url: "https://argo-cd.readthedocs.io/en/stable/" },
                { label: "Ragas Evaluation Docs", url: "https://docs.ragas.io/en/stable/" }
            ]
        },
        {
            id: "aca", sym: "Srv", reg: "D", x: 311.6, y: 442.7,
            title: "Serverless Containers (ACA / Cloud Run / Fargate)",
            shortLabel: "Serverless",
            what: "Managed scale-to-zero container platforms hosting stateless AI APIs, webhook handlers, and lightweight agents with zero Kubernetes cluster operations.",
            why: "Cuts idle compute spend by 40–70% for bursty workloads and avoids premature ~€450+/mo Kubernetes control-plane, NAT, and multi-AZ baseline overhead.",
            agnostic: "Azure Container Apps (featured in Mapa de la IA) maps directly to Google Cloud Run and AWS Fargate across hyperscalers.",
            connects: ["docker", "api", "foundry"],
            video: { label: "Short: Serverless Containers vs Kubernetes AI", url: "https://www.youtube.com/watch?v=o48DreBhnsc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Azure Container Apps Overview", url: "https://learn.microsoft.com/en-us/azure/container-apps/overview" },
                { label: "Google Cloud Run Docs", url: "https://cloud.google.com/run/docs/overview/what-is-cloud-run" },
                { label: "AWS Fargate Documentation", url: "https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html" }
            ]
        },
        {
            id: "foundry", sym: "K8s", reg: "D", x: 385.5, y: 442.7,
            title: "Managed AI Platforms & Kubernetes Fleet Runtime",
            shortLabel: "Cloud / K8s",
            what: "Enterprise agent control planes (Azure AI Foundry, Vertex AI, Bedrock) paired optionally or fully with Kubernetes (AKS, EKS, GKE, OpenShift AI).",
            why: "Adopt Kubernetes when strict private-VPC boundaries, low-latency co-location with internal MCP/Kafka microservices, or 24/7 GPU vLLM/Kueue fleets beat pay-per-token SaaS pricing.",
            agnostic: "Bridges Azure AI Foundry + AKS cleanly with AWS Bedrock/HyperPod + EKS, Google Vertex/ADK + GKE, and Red Hat OpenShift AI.",
            connects: ["aca", "docker", "abiertos", "api", "euai"],
            video: { label: "Short: Serverless vs Kubernetes for Production AI", url: "https://www.youtube.com/watch?v=o48DreBhnsc&list=PLaeTtfcGN1dw" },
            refs: [
                { label: "Azure AI Foundry Overview", url: "https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry" },
                { label: "Kubernetes Components", url: "https://kubernetes.io/docs/concepts/overview/components/" },
                { label: "Red Hat OpenShift AI", url: "https://www.redhat.com/en/technologies/cloud-computing/openshift/openshift-ai" }
            ]
        }
    ];

    var BY_ID = Object.create(null);
    NODES.forEach(function (n) { BY_ID[n.id] = n; });

    var REGION_BY_ID = Object.create(null);
    REGIONS.forEach(function (r) { REGION_BY_ID[r.id] = r; });

    function loadMastered() {
        try {
            var raw = window.localStorage.getItem(STORAGE_KEY);
            if (!raw) return {};
            var arr = JSON.parse(raw);
            var out = {};
            if (Array.isArray(arr)) {
                arr.forEach(function (id) {
                    if (BY_ID[id]) out[id] = true;
                });
            }
            return out;
        } catch (_e) {
            return {};
        }
    }

    function saveMastered(map) {
        try {
            window.localStorage.setItem(STORAGE_KEY, JSON.stringify(Object.keys(map)));
        } catch (_e) {
            // Private browsing / restricted storage: degrade silently
        }
    }

    function el(tag, className, text) {
        var node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined && text !== null) node.textContent = text;
        return node;
    }

    function svgEl(tag, attrs) {
        var node = document.createElementNS(SVG_NS, tag);
        if (attrs) {
            Object.keys(attrs).forEach(function (k) {
                node.setAttribute(k, String(attrs[k]));
            });
        }
        return node;
    }

    function hexPoints(cx, cy, r) {
        var pts = [];
        for (var k = 0; k < 6; k++) {
            var ang = (Math.PI / 180) * (30 + 60 * k);
            pts.push((cx + r * Math.cos(ang)).toFixed(1) + "," + (cy + r * Math.sin(ang)).toFixed(1));
        }
        return pts.join(" ");
    }

    function initialIdFromHash(defaultId) {
        var h = (window.location.hash || "").replace(/^#/, "");
        if (!h) return defaultId;
        if (h.indexOf("atlas-") === 0) {
            var sub = h.slice(6);
            if (BY_ID[sub]) return sub;
        }
        if (BY_ID[h]) return h;
        return defaultId;
    }

    function buildAtlasInstance(mount, idx) {
        var fallback = mount.querySelector(".ai-atlas-fallback");
        var fallbackHref = mount.getAttribute("data-svg-href") || "/images/nubenetes_ai_concept_atlas_48_hexagons.svg";
        var defaultId = mount.getAttribute("data-atlas-default") || "orq";

        var state = {
            selectedId: initialIdFromHash(defaultId),
            activeRegion: null,
            searchQuery: "",
            routeOn: true,
            mastered: loadMastered()
        };

        // Keep fallback visually hidden once JS widget mounts cleanly (preserved for zero-JS / tests)
        if (fallback) fallback.hidden = true;

        var root = el("section", "ai-atlas-shell");
        root.setAttribute("aria-label", "Interactive 48-Concept AI Atlas");

        // --- TOP CONTROL BAR ---
        var header = el("div", "ai-atlas-controls");
        var searchBox = el("div", "ai-atlas-search-wrap");
        var inputId = "ai-atlas-search-" + idx;
        var searchLbl = el("label", "visually-hidden", "Search all 48 AI concepts");
        searchLbl.setAttribute("for", inputId);
        var searchInput = el("input", "ai-atlas-search");
        searchInput.id = inputId;
        searchInput.type = "search";
        searchInput.placeholder = "Search: #orq, RAG, MCP, K8s, EU AI Act...";
        searchInput.autocomplete = "off";

        var clearBtn = el("button", "ai-atlas-clear", "\u00d7");
        clearBtn.type = "button";
        clearBtn.hidden = true;
        clearBtn.setAttribute("aria-label", "Clear AI Atlas search");

        searchBox.appendChild(searchLbl);
        searchBox.appendChild(searchInput);
        searchBox.appendChild(clearBtn);

        var rightControls = el("div", "ai-atlas-toolbar-btns");
        var routeBtn = el("button", "ai-atlas-btn", "Hide 10-Step Route");
        routeBtn.type = "button";
        routeBtn.setAttribute("aria-pressed", "true");

        var staticLink = el("a", "ai-atlas-btn ai-atlas-btn--link", "Static SVG \u2197");
        staticLink.href = fallbackHref;
        staticLink.target = "_blank";
        staticLink.rel = "noopener noreferrer";

        var originLink = el("a", "ai-atlas-btn ai-atlas-btn--link", "Mapa de la IA (#orq) \u2197");
        originLink.href = ORIGIN_URL;
        originLink.target = "_blank";
        originLink.rel = "noopener noreferrer";

        rightControls.appendChild(routeBtn);
        rightControls.appendChild(staticLink);
        rightControls.appendChild(originLink);

        header.appendChild(searchBox);
        header.appendChild(rightControls);

        // Progress Bar + Live Counter
        var progRow = el("div", "ai-atlas-progress");
        var barTrack = el("div", "ai-atlas-progress-track");
        var barFill = el("div", "ai-atlas-progress-fill");
        barTrack.appendChild(barFill);
        var progText = el("span", "ai-atlas-progress-text", "");
        progText.setAttribute("aria-live", "polite");
        var matchStatus = el("span", "ai-atlas-match-status", "");
        matchStatus.setAttribute("aria-live", "polite");
        progRow.appendChild(barTrack);
        progRow.appendChild(progText);
        progRow.appendChild(matchStatus);

        // Region Filter Chips
        var regionBar = el("div", "ai-atlas-regions");
        regionBar.setAttribute("role", "group");
        regionBar.setAttribute("aria-label", "Filter concepts by continent region");

        var regionBtns = {};
        var allRegBtn = el("button", "ai-atlas-chip active", "All 48");
        allRegBtn.type = "button";
        allRegBtn.setAttribute("aria-pressed", "true");
        regionBar.appendChild(allRegBtn);

        REGIONS.forEach(function (r) {
            var b = el("button", "ai-atlas-chip", "");
            b.type = "button";
            b.setAttribute("aria-pressed", "false");
            var sw = el("span", "ai-atlas-swatch");
            sw.style.background = "var(" + r.colorVar + ")";
            var lbl = el("span", null, r.name + " ");
            var cnt = el("strong", null, String(r.count));
            b.appendChild(sw);
            b.appendChild(lbl);
            b.appendChild(cnt);
            regionBar.appendChild(b);
            regionBtns[r.id] = b;
        });

        // --- MAIN 2-COLUMN WORKSPACE ---
        var workspace = el("div", "ai-atlas-workspace");

        // Left: Interactive SVG Hexagon Map
        var mapWrap = el("div", "ai-atlas-map-card");
        var svg = svgEl("svg", {
            viewBox: "0 0 772 504",
            role: "group",
            "aria-label": "Interactive 48-concept AI hexagon map across 8 regions",
            "class": "ai-atlas-svg"
        });

        var hexGroups = Object.create(null);
        var ringPoly = null;

        // Subtle sea ring halo
        var bgLayer = svgEl("g", { "aria-hidden": "true" });
        NODES.forEach(function (n) {
            bgLayer.appendChild(svgEl("polygon", {
                points: hexPoints(n.x, n.y, 40.2),
                "class": "ai-atlas-hex-halo"
            }));
        });
        svg.appendChild(bgLayer);

        // Hexagon polygons layer
        var hexLayer = svgEl("g", {});
        NODES.forEach(function (n) {
            var reg = REGION_BY_ID[n.reg];
            var g = svgEl("g", {
                "class": "ai-atlas-node",
                "data-id": n.id,
                role: "button",
                tabindex: "0",
                "aria-label": n.title + " (" + reg.name + ")",
                "aria-pressed": "false"
            });
            var poly = svgEl("polygon", {
                points: hexPoints(n.x, n.y, 37.6),
                "class": "ai-atlas-hex",
                style: "fill: var(" + reg.colorVar + ")"
            });
            var symText = svgEl("text", {
                x: n.x.toFixed(1),
                y: (n.y - 4.0).toFixed(1),
                "class": "ai-atlas-sym"
            });
            symText.textContent = n.sym;

            var subText = svgEl("text", {
                x: n.x.toFixed(1),
                y: (n.y + 11.5).toFixed(1),
                "class": "ai-atlas-lbl"
            });
            subText.textContent = n.shortLabel;

            var ck = svgEl("path", {
                "class": "ai-atlas-check",
                d: "M" + (n.x + 15).toFixed(1) + "," + (n.y - 23).toFixed(1) + " l3.8,3.6 l6.6,-7.2"
            });

            g.appendChild(poly);
            g.appendChild(symText);
            g.appendChild(subText);
            g.appendChild(ck);

            if (n.id === "orq") {
                var orqTag = svgEl("text", {
                    x: n.x.toFixed(1),
                    y: (n.y - 19.5).toFixed(1),
                    "class": "ai-atlas-orq-pill"
                });
                orqTag.textContent = "#orq";
                g.appendChild(orqTag);
            }

            hexLayer.appendChild(g);
            hexGroups[n.id] = g;
        });
        svg.appendChild(hexLayer);

        // Route dashed polyline + step circles
        var routeGroup = svgEl("g", { "class": "ai-atlas-route-svg", "aria-hidden": "true" });
        var ptsStr = ROUTE_STEPS.map(function (st) {
            var nd = BY_ID[st.id];
            return nd.x.toFixed(1) + "," + (nd.y + 21.5).toFixed(1);
        }).join(" ");
        routeGroup.appendChild(svgEl("polyline", { points: ptsStr, "class": "ai-atlas-route-casing" }));
        routeGroup.appendChild(svgEl("polyline", { points: ptsStr, "class": "ai-atlas-route-line" }));
        ROUTE_STEPS.forEach(function (st) {
            var nd = BY_ID[st.id];
            var bx = nd.x;
            var by = nd.y + 21.5;
            routeGroup.appendChild(svgEl("circle", { cx: bx.toFixed(1), cy: by.toFixed(1), r: "8.2", "class": "ai-atlas-step-dot" }));
            var stTxt = svgEl("text", { x: bx.toFixed(1), y: (by + 3.0).toFixed(1), "class": "ai-atlas-step-num" });
            stTxt.textContent = String(st.step);
            routeGroup.appendChild(stTxt);
        });
        svg.appendChild(routeGroup);

        // Selected highlight ring on top
        ringPoly = svgEl("polygon", {
            "class": "ai-atlas-ring",
            points: hexPoints(BY_ID[state.selectedId].x, BY_ID[state.selectedId].y, 40.5)
        });
        svg.appendChild(ringPoly);

        var mapHint = el("p", "ai-atlas-map-hint", "Click, tap, or focus + Enter/Space on any hexagon to inspect trade-offs, AI-agnostic alternatives, and official docs.");
        mapWrap.appendChild(svg);
        mapWrap.appendChild(mapHint);

        // Right: Sticky Detail Panel
        var detail = el("aside", "ai-atlas-panel");
        detail.setAttribute("aria-live", "polite");

        workspace.appendChild(mapWrap);
        workspace.appendChild(detail);

        // Bottom Swipeable 10-Step Onboarding Strip
        var stripWrap = el("div", "ai-atlas-route-strip");
        var stripTitle = el("div", "ai-atlas-route-title", "10-Step Guided Path (Foundations \u2192 Production)");
        var stripList = el("div", "ai-atlas-route-steps");
        stripList.setAttribute("role", "region");
        stripList.setAttribute("aria-label", "10-Step AI Learning Path");
        stripList.tabIndex = 0;

        var routeStepBtns = {};
        ROUTE_STEPS.forEach(function (st) {
            var b = el("button", "ai-atlas-step-btn", "");
            b.type = "button";
            var num = el("span", "ai-atlas-step-badge", String(st.step));
            var txt = el("span", "ai-atlas-step-text", st.short);
            b.appendChild(num);
            b.appendChild(txt);
            b.addEventListener("click", function () {
                selectNode(st.id, true);
            });
            stripList.appendChild(b);
            routeStepBtns[st.id] = b;
        });

        stripWrap.appendChild(stripTitle);
        stripWrap.appendChild(stripList);

        root.appendChild(header);
        root.appendChild(progRow);
        root.appendChild(regionBar);
        root.appendChild(workspace);
        root.appendChild(stripWrap);

        mount.appendChild(root);

        function matchesFilters(node) {
            if (state.activeRegion && node.reg !== state.activeRegion) return false;
            if (!state.searchQuery) return true;
            var q = state.searchQuery;
            var regName = REGION_BY_ID[node.reg].name;
            var hay = (node.id + " " + node.sym + " " + node.title + " " + regName + " " + node.what + " " + node.why + " " + node.agnostic).toLowerCase();
            return hay.indexOf(q) !== -1;
        }

        function renderDetail() {
            var n = BY_ID[state.selectedId] || BY_ID["orq"];
            var reg = REGION_BY_ID[n.reg];
            var isDone = Boolean(state.mastered[n.id]);

            while (detail.firstChild) detail.removeChild(detail.firstChild);

            var topMeta = el("div", "ai-atlas-panel-top");
            var regBadge = el("span", "ai-atlas-reg-pill", "");
            var sw = el("span", "ai-atlas-swatch");
            sw.style.background = "var(" + reg.colorVar + ")";
            regBadge.appendChild(sw);
            regBadge.appendChild(document.createTextNode(reg.name));

            var codeTag = el("span", "ai-atlas-code-pill", "#" + n.id + " \u00b7 " + n.sym);
            topMeta.appendChild(regBadge);
            topMeta.appendChild(codeTag);

            var titleEl = el("h3", "ai-atlas-panel-title", n.title);

            var masterBtn = el("button", "ai-atlas-master-btn", isDone ? "\u2713 Mastered" : "Mark as mastered");
            masterBtn.type = "button";
            masterBtn.setAttribute("aria-pressed", isDone ? "true" : "false");
            masterBtn.addEventListener("click", function () {
                if (state.mastered[n.id]) {
                    delete state.mastered[n.id];
                } else {
                    state.mastered[n.id] = true;
                }
                saveMastered(state.mastered);
                updateVisualState();
            });

            var hWhat = el("h4", "ai-atlas-sec-head", "What It Is");
            var pWhat = el("p", "ai-atlas-sec-body", n.what);

            var hWhy = el("h4", "ai-atlas-sec-head", "Why It Matters & Production Trade-Offs");
            var pWhy = el("p", "ai-atlas-sec-body", n.why);

            var hAgn = el("h4", "ai-atlas-sec-head", "AI-Agnostic & Cloud Native Parity");
            var pAgn = el("p", "ai-atlas-sec-body ai-atlas-agnostic-box", n.agnostic);

            detail.appendChild(topMeta);
            detail.appendChild(titleEl);
            detail.appendChild(masterBtn);
            detail.appendChild(hWhat);
            detail.appendChild(pWhat);
            detail.appendChild(hWhy);
            detail.appendChild(pWhy);
            detail.appendChild(hAgn);
            detail.appendChild(pAgn);

            if (n.video) {
                var hVid = el("h4", "ai-atlas-sec-head", "Companion @nubenetes Video");
                var vidBox = el("div", "ai-atlas-video-row");
                var vidLink = el("a", "ai-atlas-video-link", "\u25b6 " + n.video.label + " \u2197");
                vidLink.href = n.video.url;
                vidLink.target = "_blank";
                vidLink.rel = "noopener noreferrer";
                var plLink = el("a", "ai-atlas-pl-link", "27-Video Playlist \u2197");
                plLink.href = PLAYLIST_URL;
                plLink.target = "_blank";
                plLink.rel = "noopener noreferrer";
                vidBox.appendChild(vidLink);
                vidBox.appendChild(plLink);
                detail.appendChild(hVid);
                detail.appendChild(vidBox);
            }

            if (n.refs && n.refs.length) {
                var hRefs = el("h4", "ai-atlas-sec-head", "Official References");
                var ul = el("ul", "ai-atlas-ref-list");
                n.refs.forEach(function (ref) {
                    var li = el("li", null);
                    var a = el("a", null, ref.label + " \u2197");
                    a.href = ref.url;
                    a.target = "_blank";
                    a.rel = "noopener noreferrer";
                    li.appendChild(a);
                    ul.appendChild(li);
                });
                detail.appendChild(hRefs);
                detail.appendChild(ul);
            }

            if (n.connects && n.connects.length) {
                var hConn = el("h4", "ai-atlas-sec-head", "Connects With");
                var connWrap = el("div", "ai-atlas-conn-wrap");
                n.connects.forEach(function (cid) {
                    var target = BY_ID[cid];
                    if (!target) return;
                    var creg = REGION_BY_ID[target.reg];
                    var cb = el("button", "ai-atlas-conn-btn", "");
                    cb.type = "button";
                    var csw = el("span", "ai-atlas-swatch");
                    csw.style.background = "var(" + creg.colorVar + ")";
                    cb.appendChild(csw);
                    cb.appendChild(document.createTextNode(target.title));
                    cb.addEventListener("click", function () {
                        selectNode(cid, true);
                    });
                    connWrap.appendChild(cb);
                });
                detail.appendChild(hConn);
                detail.appendChild(connWrap);
            }
        }

        function updateVisualState() {
            var visibleCount = 0;
            NODES.forEach(function (n) {
                var g = hexGroups[n.id];
                var vis = matchesFilters(n);
                var isSel = n.id === state.selectedId;
                var isDone = Boolean(state.mastered[n.id]);
                if (vis) visibleCount++;
                g.classList.toggle("is-dimmed", !vis);
                g.classList.toggle("is-selected", isSel);
                g.classList.toggle("is-mastered", isDone);
                g.setAttribute("aria-pressed", isSel ? "true" : "false");
            });

            var selNode = BY_ID[state.selectedId];
            if (selNode && ringPoly) {
                ringPoly.setAttribute("points", hexPoints(selNode.x, selNode.y, 40.5));
            }

            routeGroup.style.display = state.routeOn ? "" : "none";
            routeBtn.setAttribute("aria-pressed", state.routeOn ? "true" : "false");
            routeBtn.textContent = state.routeOn ? "Hide 10-Step Route" : "Show 10-Step Route";

            Object.keys(routeStepBtns).forEach(function (rid) {
                routeStepBtns[rid].classList.toggle("is-active", rid === state.selectedId);
            });

            var doneCount = Object.keys(state.mastered).length;
            var pct = Math.round((doneCount / NODES.length) * 100);
            barFill.style.width = pct + "%";
            progText.textContent = doneCount + " of " + NODES.length + " concepts mastered (saved locally)";

            if (state.searchQuery || state.activeRegion) {
                matchStatus.textContent = visibleCount + " of " + NODES.length + " matching";
            } else {
                matchStatus.textContent = "";
            }

            renderDetail();
        }

        function selectNode(id, syncHash) {
            if (!BY_ID[id]) return;
            state.selectedId = id;
            if (syncHash && window.history && window.history.replaceState) {
                try {
                    window.history.replaceState(null, "", "#atlas-" + id);
                } catch (_e) {
                    // ignore
                }
            }
            updateVisualState();
        }

        // Bind Hexagon click & keyboard (Enter on keydown, Space on keyup per WCAG/Modern Web Guidance)
        NODES.forEach(function (n) {
            var g = hexGroups[n.id];
            g.addEventListener("click", function () {
                selectNode(n.id, true);
            });
            g.addEventListener("keydown", function (e) {
                if (e.key === "Enter") {
                    e.preventDefault();
                    selectNode(n.id, true);
                } else if (e.key === " ") {
                    e.preventDefault();
                }
            });
            g.addEventListener("keyup", function (e) {
                if (e.key === " ") {
                    e.preventDefault();
                    selectNode(n.id, true);
                }
            });
        });

        // Search handler
        searchInput.addEventListener("input", function () {
            state.searchQuery = searchInput.value.trim().toLowerCase();
            clearBtn.hidden = !state.searchQuery;
            updateVisualState();
        });
        clearBtn.addEventListener("click", function () {
            searchInput.value = "";
            state.searchQuery = "";
            clearBtn.hidden = true;
            updateVisualState();
            searchInput.focus();
        });

        // Region chips
        function setActiveRegion(regId) {
            state.activeRegion = regId;
            allRegBtn.classList.toggle("active", regId === null);
            allRegBtn.setAttribute("aria-pressed", regId === null ? "true" : "false");
            REGIONS.forEach(function (r) {
                var active = regId === r.id;
                regionBtns[r.id].classList.toggle("active", active);
                regionBtns[r.id].setAttribute("aria-pressed", active ? "true" : "false");
            });
            updateVisualState();
        }

        allRegBtn.addEventListener("click", function () {
            setActiveRegion(null);
        });
        REGIONS.forEach(function (r) {
            regionBtns[r.id].addEventListener("click", function () {
                setActiveRegion(state.activeRegion === r.id ? null : r.id);
            });
        });

        // Route toggle
        routeBtn.addEventListener("click", function () {
            state.routeOn = !state.routeOn;
            updateVisualState();
        });

        // Sync across multiple mounted widgets on hashchange
        window.addEventListener("hashchange", function () {
            var next = initialIdFromHash(null);
            if (next && next !== state.selectedId) {
                state.selectedId = next;
                updateVisualState();
            }
        });

        updateVisualState();
    }

    function initAllAtlases() {
        var mounts = document.querySelectorAll(".ai-atlas-app");
        for (var i = 0; i < mounts.length; i++) {
            var m = mounts[i];
            if (m.dataset.atlasMounted === "1") continue;
            m.dataset.atlasMounted = "1";
            buildAtlasInstance(m, i);
        }
    }

    window.__nbAiAtlasLoaded = true;
    if (typeof document$ !== "undefined" && document$.subscribe) {
        document$.subscribe(initAllAtlases);
        if (document.readyState !== "loading") {
            initAllAtlases();
        }
    } else if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initAllAtlases);
    } else {
        initAllAtlases();
    }
})();
