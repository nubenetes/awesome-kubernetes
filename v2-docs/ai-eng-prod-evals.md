---
type: curation-hub
okf_version: "0.3"
name: "Production Evals, LLMOps and Observability (AI Engineering Pillar 4)"
dimension: "AI"
resource_count: 32
fresh_2025_2026_count: 32
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-eng-prod-evals.md"
description: "Top AI Engineering: Evals & Observability resources for 2026, AI-ranked: Arize Phoenix v22.1.0, DeepEval Documentation and more — curated Cloud Native tools."
search:
  boost: 2
---
# Production Evals, LLMOps and Observability (AI Engineering Pillar 4)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>32</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>32</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 32 Links ↓</a><a class="v2-intel-v1" href="/v1/ai-eng-prod-evals/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [1. Core AI & Models](ai-eng-core-stack.md) · [2. App Frameworks](ai-eng-app-frameworks.md) · [3. Cloud, Docker & K8s](ai-eng-infra-cloud.md)

## Production Evals, LLMOps and Observability (Pillar 4)

1. [AI Engineering Pillar Navigation](#ai-engineering-pillar-navigation)
2. [Why Evals and Observability Define Senior AI Engineers in 2026](#why-evals-and-observability-define-senior-ai-engineers-in-2026)
3. [AI Evaluation Harnesses and Metrics Matrix](#ai-evaluation-harnesses-and-metrics-matrix)
4. [Distributed LLM Tracing and Observability Stack](#distributed-llm-tracing-and-observability-stack)
5. [CI/CD Prompt Regression Gates and Token FinOps](#cicd-prompt-regression-gates-and-token-finops)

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
</div>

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

<div id="curated-resources" class="v2-resources-start"></div>

## Curated References And Evals Tooling

  - **(2026)** [DeepEval Python v4.3.7 (LLM Evaluation Framework)](https://github.com/confident-ai/deepeval/releases/tag/python-v4.3.7) <span class='md-tag md-tag--info'>⭐ 20k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-12'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Latest Python release of Confident AI's Apache-2.0 LLM evaluation and agent testing framework supporting 50+ research-backed metrics and CI/CD regression gating.
  - **(2026)** [Promptfoo v0.127.0 (LLM Evaluation and Red Teaming CLI)](https://github.com/promptfoo/promptfoo/releases/tag/0.127.0) <span class='md-tag md-tag--info'>⭐ 28k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Maintenance and security-hardening release for Promptfoo updating proxy-agent behavior and enforcing modern Node.js runtime baselines.
  - **(2026)** [Agent Optimizer in Microsoft Foundry: From Evaluation to a Better Agent](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/agent-optimizer-in-microsoft-foundry-from-evaluation-to-a-better-agent/4576836) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Walkthrough of Microsoft Foundry Agent Optimizer for automated evaluation-driven tuning of agent instructions, tool descriptions, and model selection.
  - **(2026)** [Anthropic: Demystifying Evals for AI Agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Engineering patterns for designing deterministic graders, model-based judges, and agent test suites.
  - **(2026)** [AutoFA: Towards Targeted AI Improvement](https://huggingface.co/blog/nvidia/autofa) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — NVIDIA's open-source evaluation diagnostic toolkit pairing a fixed taxonomy judge with an agentic coding loop that generates reusable Python detectors to uncover root-cause model and benchmark failures.
  - **(2026)** [Catch AI brand safety risks](https://cloud.google.com/blog/topics/consulting/catch-ai-brand-safety-risks) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Production engineering blueprint from Google Cloud FDE detailing layered AI guardrails, embedding-based outlier detection, and multi-tier stratified sampling.
  - **(2026)** [CWE-bench v2: More Coverage, Quality, and Transparency](https://huggingface.co/blog/cwe-bench) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Collinear AI open-sources 100 deterministic, Docker-sandboxed audit-and-patch cybersecurity tasks spanning 91 CWEs for evaluating AI coding agents.
  - **(2026)** [DeepEval Documentation](https://deepeval.com) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Pytest-compatible evaluation framework for unit-testing RAG and agentic LLM outputs.
  - **(2026)** [Evaluating agents entirely on the Hub](https://huggingface.co/blog/agent-evals-on-the-hub) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — End-to-end architecture for running containerized, multi-turn agentic benchmarks (Google PLE) on Hugging Face Hub using Harbor sandboxes, HF Jobs, Inference Providers, and Landlock isolation.
  - **(2026)** [Fact-Checking at Scale: Building a More Accurate and Efficient Synopsis Factuality System](https://netflixtechblog.com/fact-checking-at-scale-building-a-more-accurate-and-efficient-synopsis-factuality-system-d7d85859d808) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Netflix's cascaded LLM-as-a-Judge factuality system reduces evaluation cost by 52.4% while improving Recall-FAIL from 0.77 to 0.86.
  - **(2026)** [How to build and maintain an agentic evaluation](https://huggingface.co/blog/agentic-evals) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Comprehensive guide to designing environment-grounded agent evaluations, auditing verifiers, isolating harness variance, and managing open vs gated benchmark releases.
  - **(2026)** [How we make Together AI easy for coding agents to use](https://www.together.ai/blog/how-we-do-agent-evals-at-together-ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> — Engineering case study on building an internal coding-agent evaluation suite to audit API errors, CLI references, and skill packages, lifting task completion rates from 75% to 97%.
  - **(2026)** [How we measure alignment](https://openai.com/index/how-we-measure-alignment) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — OpenAI's three-pillar technical framework combining static evals, production telemetry monitoring, and adversarial AI auditing to measure model alignment.
  - **(2026)** [Introducing Hurdle: Run agent evals on your API, skills, and docs](https://www.together.ai/blog/introducing-hurdle-run-agent-evals-on-your-api-skills-and-docs) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> — Open-source npm evaluation harness for running coding agents like Claude Code and Codex against APIs, SDKs, MCP servers, and documentation.
  - **(2026)** [LifeVal: Measuring AI progress on the tasks that matter in everyday life](https://openai.com/index/lifeval) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Evaluation benchmark and research paper (LifeVal) measuring how well personal AI agents complete real-world multi-step tasks across browsers, computer-use tools, and connectors.
  - **(2026)** [OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Vendor-neutral telemetry standard for LLM spans, token metrics, and agent traces.
  - **(2026)** [Promptfoo Official Documentation](https://www.promptfoo.dev/docs/intro) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Open-source LLM evaluation and automated red-teaming harness built for CI/CD pipelines.
  - **(2026)** [Ragas Documentation](https://docs.ragas.io/en/stable) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Open-source evaluation toolkit specifically targeting RAG retrieval and generation quality.
  - **(2026)** [Turn Agent Insights into Improvements](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/turn-agent-insights-into-improvements/4575204) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Deep dive into Microsoft Foundry Insights Optimization for converting production agent trace anomalies into evaluated instruction and tool-description proposals.
  - **(2026)** [Turn Human Feedback into a Reusable Quality Bar for AI Agents](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/turn-human-feedback-into-a-reusable-quality-bar-for-ai-agents/4574554) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Guide to Microsoft Foundry's human-in-the-loop evaluation workflow for converting reviewed production conversations into reusable golden test cases and rubrics.
  - **(2026)** [Use NVIDIA NeMo to Turn Agent Failures into Tests and Harness Fixes](https://developer.nvidia.com/blog/use-nvidia-nemo-to-turn-agent-failures-into-tests-and-harness-fixes) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Technical guide to automating AI agent reliability improvements using NeMo Relay traces, NeMo Compass issue prioritization, and NeMo Eval Author for automated harness optimization.
  - **(2026)** [Your coding agent shouldn't grade its own homework](https://stackoverflow.blog/2026/11/13/your-coding-agent-shouldn-t-grade-its-own-homework) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Empirical study by Momentic's CTO demonstrating why self-verifying coding agents fail and advocating decoupled multi-model QA verification.
## AI Evaluation Harnesses And Metrics Matrix (1)

  - **(2026)** [EVA-Bench Goes Multilingual: What English Scores Don't Tell You](https://huggingface.co/blog/ServiceNow-AI/eva-bench-goes-multilingual) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — ServiceNow AI's multilingual extension of EVA-Bench testing enterprise voice agents across 213 scenarios in nine languages, exposing significant non-English accuracy and cross-script regressions.
  - **(2026)** [How to Choose Open Models for Coding Agents](https://builders.coreweave.com/blog/how-to-choose-open-models-for-coding-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Evaluation framework for comparing open-weight LLMs in coding agent workflows across task success, tool-call accuracy, latency, and cost per task.
  - **(2026)** [Inside Artificial Analysis v5: How the AI Leaderboard Got Rebuilt — Latent Space](https://latent.space/p/inside_artificial_analysis_v5_how_the_ai_leaderboard_got_rebuilt) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Deep technical breakdown of Artificial Analysis Intelligence Index v5, private agentic benchmarks (AA-Briefcase), task-cost economics, and the Tokedex open-source token router.
  - **(2026)** [Let the LLM Judge, Let Code Do the Math: Using a Rubric to Size Work Consistently](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/let-the-llm-judge-let-code-do-the-math-using-a-rubric-to-size-work-consistently/4575343) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Architectural pattern separating qualitative LLM checklist judgment from deterministic code-based weighted scoring using Microsoft Foundry rubric evaluators.
  - **(2026)** [Same harness, new model: how Microsoft-Decision-1.1 improved our agent's decisions](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/same-harness-new-model-how-microsoft-decision-1-1-improved-our-agent%E2%80%99s-decisions/4577926) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Empirical 435-case evaluation demonstrating how upgrading to Microsoft-Decision-1.1 in a frozen agent harness improved policy gating and intent routing accuracy.
## Distributed LLM Tracing And Observability Stack (1)

  - **(2026)** [Arize Phoenix v22.1.0](https://github.com/Arize-ai/phoenix/releases/tag/arize-phoenix-v22.1.0) <span class='md-tag md-tag--info'>⭐ 13k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-13'>🟢 2026-12</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Latest minor release of the OpenTelemetry-native AI observability, tracing, and evaluation server with new span APIs and CLI diagnostics.
  - **(2026)** [Building an Agent Harness for OTel Instrumentation with GenAI Semantic Conventions and Weaver](https://opentelemetry.io/blog/2026/agent-harness-genai-instrumentation) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Multi-agent orchestration architecture that automates OpenTelemetry GenAI framework instrumentation using semantic conventions and OpenTelemetry Weaver live-check validation.
  - **(2026)** [Observe and improve agents built outside Foundry](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/observe-and-improve-agents-built-outside-foundry/4574508) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Step-by-step walkthrough for instrumenting external agents with OpenTelemetry GenAI attributes to detect production gaps and build regression tests in Microsoft Foundry.
  - **(2026)** [When AI Writes the Code, What Counts as Evidence?](https://stackoverflow.blog/2026/11/25/when-ai-writes-the-code-what-counts-as-evidence) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — SRE-driven framework for capturing immutable execution traces from AI coding-agent sessions to distinguish verified behavioral evidence from unvalidated LLM claims.
## Forward Deployed Engineering FDE

  - **(2026)** [Arize Phoenix Documentation](https://arize.com/docs/phoenix) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Open-source AI observability, OpenTelemetry tracing, and evaluation platform for debugging multi-step tool calls and retrieval drift in customer environments.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [Forward Deployed Engineering (FDE)](./forward-deployed-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md)

🔗 **See Also:** [AWS](./aws.md) | [E-Learning](./elearning.md)

