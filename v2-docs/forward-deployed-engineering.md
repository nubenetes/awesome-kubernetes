---
type: curation-hub
okf_version: "0.3"
name: "Forward Deployed Engineering (FDE)"
dimension: "AI"
resource_count: 18
fresh_2025_2026_count: 18
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/forward-deployed-engineering.md"
description: "Curated, AI-ranked Forward Deployed Engineering (FDE) resources for the 2027 Cloud Native architect: top-tier tools, guides and references (AI)."
search:
  boost: 2
---
# Forward Deployed Engineering (FDE)

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>18</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>18</strong> Fresh (2025–2027)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-forward-deployed-engineering-fde-and-ai-assisted-field-architecture-workflows">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 18 Links ↓</a><a class="v2-intel-v1" href="/v1/forward-deployed-engineering/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [AI Engineering Roadmap](ai-engineering.md) · [AI Agents & MCP](ai-agents-mcp.md) · [Open-Source Agentic AI Stack](agentic-ai-stack.md) · [RAG, OKF & Knowledge](ai-rag-okf.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [Microsoft Azure](azure.md) · [Post-Scrum & Converging Roles](project-management-methodology.md)

## Architectural Blueprint: Forward Deployed Engineering (FDE) and AI-Assisted Field Architecture Workflows

!!! info "Close the Deployment Gap Between Raw Platform Capabilities and Messy Production Reality — With an Upstream Productization Loop"
    A **[forward deployed engineer (FDE)](https://en.wikipedia.org/wiki/Forward_deployed_engineer)** — also called a forward-deployed software engineer — is a customer-facing engineer who embeds directly with a client to scope, customize, integrate, and ship a product into production. Popularized by **Palantir** starting around **2009**, the title has surged across frontier AI labs, cloud providers, and enterprise software teams closing the gap between raw model/platform capabilities and messy real-world environments. Below we pair the **4-stage embedded-to-upstream FDE operating model** with an honest evaluation of the open-source **[`roie9876/azure-fde`](https://github.com/roie9876/azure-fde)** (`MIT`, early-stage pilot) AI-assisted Azure architecture workbench.

### Role Comparison: FDE vs. Core Engineering vs. Solutions Architecture

| Dimension | Forward Deployed Engineer (`FDE`) | Core SWE / AI Engineer | Solutions Architect / Consultant |
| :--- | :--- | :--- | :--- |
| **Primary Location** | **Embedded inside the client environment** (data, cloud, SecOps constraints) | Central product lab / core engineering team | Pre-sales advisory or fixed-scope services engagement |
| **Production Ownership** | **Scopes, customizes, integrates, and ships production code and IaC** | Owns core platform APIs, SDKs, agent harness, and multi-tenant SLOs | Reference diagrams, PoCs, or bespoke handoff deliverables |
| **Upstream Feedback Loop** | **Mandatory**: feeds field friction, connectors, and guardrails back into the core product | Consumes field evidence and PRs to harden platform primitives | Rarely modifies the upstream product codebase |
| **Primary Failure Mode** | **“Spent context locally”**: one-off customer hacks never productized upstream | Shipping abstract features disconnected from real enterprise friction | Permanent vendor “rental dependency” without internal capability |
| **Key Outcome Metric** | **Time-to-Production + Upstream Reuse Ratio** | Platform reliability, latency, and multi-tenant adoption | Deals influenced or billable milestones delivered |

### Applied Open-Source Reference: `roie9876/azure-fde` (`MIT`, Early-Stage Pilot)

| Architecture Layer | Public Edition (Anonymous, Metered) | Enterprise Pilot (`Entra ID` + `Foundry IQ`) |
| :--- | :--- | :--- |
| **Access and Data Boundary** | Public Azure/AWS questions only — **never submit private data or secrets** | **`Entra ID` sign-in** with per-library reader permission checks on the gateway |
| **Knowledge and Retrieval** | **13 design skills** + **6 FDE MCP tools** + **2 Microsoft Learn MCP tools** | Persistent **[Foundry IQ](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search)** libraries in Azure AI Search; reconstructed public brief isolates private files |
| **Runtime and Grounding** | **[Microsoft Foundry Hosted Agent](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)** + **[Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)** + **[AWS comparisons](https://learn.microsoft.com/en-us/azure/architecture/aws-professional/)** | Combined authorized evidence + Microsoft Learn passages; agent holds **zero direct Search/Storage access** |
| **Outputs and Caps** | Cited answers, HTML reports, **editable Draw.io diagrams (`136` Azure icons)**; 5 full reviews/day cap | Exported HTML/Draw.io leave library access controls; treat as **trusted pilot, not production SLA** |

```json
{
  "mcpServers": {
    "fde-public": {
      "url": "https://fde-mcp.example.com/mcp",
      "tools": [
        "list_design_skills",
        "load_design_skill",
        "search_official_sources",
        "read_official_source",
        "find_azure_billing_meters",
        "check_azure_retail_prices"
      ]
    },
    "microsoft-learn": {
      "url": "https://learn.microsoft.com/api/mcp",
      "tools": [
        "microsoft_docs_search",
        "microsoft_docs_fetch"
      ]
    }
  }
}
```

*What to Notice:* First, **a retrieved citation confirms the passage existed — not that the architecture recommendation is right**; always run human design review, security threat modeling, and automated evals (**[Promptfoo](https://www.promptfoo.dev/docs/intro/)**, **[Arize Phoenix](https://arize.com/docs/phoenix)**, **[OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)**) before committing IaC or cloud spend. Second, evaluate **[`roie9876/azure-fde`](https://github.com/roie9876/azure-fde)** candidly as an **emerging MIT-licensed pilot** (low star count, created Dec 2026, active commits) — strong architectural blueprint for dual-MCP grounding and public/private isolation, but not yet a battle-tested enterprise SLA product. Third, guard against the classic FDE anti-pattern: if field deployments yield only local glue scripts and nothing improves upstream, you have consulting debt rather than platform leverage.

### Official Documentation and Open-Source References

- **[Wikipedia: Forward Deployed Engineer](https://en.wikipedia.org/wiki/Forward_deployed_engineer)**, **[DoiT: Forward Deployed Engineer](https://www.doit.com/blog/forward-deployed-engineer)**, and **[OpenAI FDE Role Specification](https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco/)**.
- **[`roie9876/azure-fde` (`MIT`)](https://github.com/roie9876/azure-fde)**, **[`rpraharaj/forward-deployed-engineer` (`MIT`)](https://github.com/rpraharaj/forward-deployed-engineer)**, **[`techmahato/forward-deployed-engineer-roadmap`](https://github.com/techmahato/forward-deployed-engineer-roadmap)**, **[`bryanyzhu/agentic-ai-system-course` (`MIT`)](https://github.com/bryanyzhu/agentic-ai-system-course)**, and **[`humanlayer/12-factor-agents`](https://github.com/humanlayer/12-factor-agents)**.
- **[Microsoft MCP Catalog (`microsoft/mcp`)](https://github.com/microsoft/mcp)**, **[Microsoft Learn MCP Server](https://learn.microsoft.com/en-us/training/support/mcp)**, **[Azure MCP Server](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview)**, **[Microsoft Foundry Agents](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)**, and **[Azure Well-Architected Framework](https://learn.microsoft.com/en-us/azure/well-architected/)**.
- **[Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)**, **[Context Engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)**, **[Agent Skills (`SKILL.md`)](https://agentskills.io/)**, **[Model Context Protocol](https://modelcontextprotocol.io/introduction)**, and **[DORA 2025](https://dora.dev/research/2025/)**.

<center markdown="1">

[![Forward Deployed Engineering (FDE) and AI-Assisted Field Workflows by Nubenetes](/images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg){: width="1600" height="1120" }](/images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg)

</center>

<center markdown="1">

[![Forward Deployed Engineering (FDE): Multi-Cloud, Kubernetes & AI Agents — 15-Minute NotebookLM Deep Dive Podcast (EN) by Nubenetes](/images/nubenetes_fde_podcast_cover.webp)](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA)

*🎙️ Click the cover to play the [15-Min Podcast (EN)](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA) · 📺 Or watch the full [32-Part FDE Masterclass Playlist (`PLYLndwQDYq9I`)](https://www.youtube.com/playlist?list=PLYLndwQDYq9I).*

</center>

<center markdown="1">

[![Ingeniería Forward Deployed (FDE): Multi-Cloud, Kubernetes y Agentes IA — Podcast NotebookLM (25 min, ES) por Nubenetes](/images/nubenetes_fde_podcast_cover_es.webp)](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU)

*🎙️ Haz clic en la portada para escuchar el [Podcast en Español (25 min)](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU) dentro de [Cloud Native Podcasts (Español)](https://www.youtube.com/playlist?list=PLB-3xSV3dAoU).*

</center>

**Companion Video Masterclass &amp; Audio Debate (`@nubenetes`)**: [⭐ **32-Part FDE Masterclass Playlist (10 Deep Dives + 2 EN/ES Podcasts + 20 Shorts)**](https://www.youtube.com/playlist?list=PLYLndwQDYq9I) · [🎙️ **15-Min Podcast (EN)**](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA) · [🎙️ **25-Min Podcast (ES)**](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU) · [🎥 **Enterprise AI Video Tracks**](/videos/#enterprise-ai-agents-agentic-sre)

*Cross-Linked Hubs: [AI Engineering Roadmap](ai-engineering.md) · [Post-Scrum and 3 Converging Roles (`AI-PM`, `AI Engineer`, `FDE`)](project-management-methodology.md#architectural-blueprint-post-scrum-methodologies-and-role-evolution-for-ai-agent-teams) · [AI Agents and MCP](ai-agents-mcp.md) · [AI RAG and OKF](ai-rag-okf.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [Microsoft Azure](azure.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">⭐ 804 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/bryanyzhu/agentic-ai-system-course" target="_blank" rel="noopener noreferrer">Agentic AI System Course — Ch. 19 Operations and Forward-Deployed Agents</a></div>
  <p class="v2-pick-card__desc">MIT-licensed open-source curriculum covering how to design, build, and operate production AI agents, including dedicated Chapter 19 coverage on...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.doit.com/blog/forward-deployed-engineer" target="_blank" rel="noopener noreferrer">DoiT: What Is a Forward Deployed Engineer?</a></div>
  <p class="v2-pick-card__desc">Practical cloud-engineering breakdown explaining how Forward Deployed Engineers differ from solutions architects, consultants, and core product...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">⭐ 51 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/rpraharaj/forward-deployed-engineer" target="_blank" rel="noopener noreferrer">Forward Deployed Engineer Playbooks (rpraharaj/forward-deployed-engineer)</a></div>
  <p class="v2-pick-card__desc">MIT-licensed open-source agent playbooks focused on onboarding to unfamiliar enterprise codebases, designing production integrations, enforcing...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco" target="_blank" rel="noopener noreferrer">OpenAI Careers: Forward Deployed Engineer (FDE) Role Specification</a></div>
  <p class="v2-pick-card__desc">Primary-source role specification from OpenAI illustrating how frontier AI labs define embedded production delivery, enterprise integration...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://en.wikipedia.org/wiki/Forward_deployed_engineer" target="_blank" rel="noopener noreferrer">Wikipedia: Forward Deployed Engineer</a></div>
  <p class="v2-pick-card__desc">Encyclopedic overview defining the Forward Deployed Engineer (FDE) role — a customer-facing engineer embedded directly with clients to scope,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 27k · 2025</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/humanlayer/12-factor-agents" target="_blank" rel="noopener noreferrer">12-Factor Agents: Patterns of reliable LLM applications</a></div>
  <p class="v2-pick-card__desc">A highly curated architectural manifest detailing twelve software engineering principles for building deterministic, production-grade LLM...</p>
</article>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## AI Agents

  - **(2025)** [**12-Factor Agents: Patterns of reliable LLM applications**](https://github.com/humanlayer/12-factor-agents) <span class='md-tag md-tag--info'>⭐ 27k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-09-21'>🟢 2025-09</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='2025-09' data-added='2025-09-21' data-stars='26940' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='repository'></span> — A highly curated architectural manifest detailing twelve software engineering principles for building deterministic, production-grade LLM applications. The guide emphasizes robust prompt and context ownership, unified execution state, and standardizing human-in-the-loop interventions through tool calls. By framing AI agents as stateless reducers in a state-machine topology, the principles ensure enterprise reliability, scaling, and reproducible debugging.
## Overview And Origins

  - **(2026)** [**DoiT: What Is a Forward Deployed Engineer?**](https://www.doit.com/blog/forward-deployed-engineer) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Practical cloud-engineering breakdown explaining how Forward Deployed Engineers differ from solutions architects, consultants, and core product engineers when embedded inside customer production cloud and AI environments.
  - **(2026)** [**Wikipedia: Forward Deployed Engineer**](https://en.wikipedia.org/wiki/Forward_deployed_engineer) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='fundamental' data-type='reference'></span> — Encyclopedic overview defining the Forward Deployed Engineer (FDE) role — a customer-facing engineer embedded directly with clients to scope, customize, integrate, and ship products into production — tracing its origins at Palantir (~2009) and expansion across modern AI labs, defense, cloud, and enterprise software.
  - **(2026)** [Soy Henry: Que es un Forward Deployed Engineer: rol, habilidades y por que exploto en un semestre](https://www.soyhenry.com/blog/que-es-un-forward-deployed-engineer-rol-habilidades-y-por-que-exploto-en-un-semestre) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='fundamental' data-type='article'></span> — Spanish-language guide explaining the Forward Deployed Engineer (FDE) role, required technical and customer-facing skills, and why hiring demand accelerated rapidly across enterprise AI teams.
## Role Model And Operating Playbooks

  - **(2026)** [**OpenAI Careers: Forward Deployed Engineer (FDE) Role Specification**](https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[CASE STUDY]</span> <span class='md-tag md-tag--primary'>[FDE]</span> <span class='md-tag v2-tag-hidden' hidden>[AI]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Primary-source role specification from OpenAI illustrating how frontier AI labs define embedded production delivery, enterprise integration ownership, and upstream product feedback loops for Forward Deployed Engineers.
  - **(2026)** [**Forward Deployed Engineer Playbooks (rpraharaj/forward-deployed-engineer)**](https://github.com/rpraharaj/forward-deployed-engineer) <span class='md-tag md-tag--info'>⭐ 51</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-23'>🟢 2026-12</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[FDE]</span> <span class='md-tag md-tag--primary'>[AI-AGENTS]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='' data-stars='51' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — MIT-licensed open-source agent playbooks focused on onboarding to unfamiliar enterprise codebases, designing production integrations, enforcing safe agent actions, and handing off deployments with verifiable evidence.
  - **(2026)** [Anthropic: Effective Context Engineering for AI Agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Core guidance on curating bounded, high-signal context across long-running tool-using agents in messy production environments.
## MCP Agent Skills And Grounded Cloud Architecture Tooling

  - **(2026)** [Microsoft MCP Server Catalog (microsoft/mcp)](https://github.com/microsoft/mcp) <span class='md-tag md-tag--info'>⭐ 4k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[MCP]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='2026-12-25' data-stars='3956' data-impact='3' data-lic='MIT' data-lic-kind='permissive' data-cncf='' data-archived='0' data-level='intermediate' data-type='tool'></span> — Official MIT-licensed catalog of Microsoft Model Context Protocol (MCP) server implementations for secure enterprise data access, cloud ops, and tool integration.
  - **(2026)** [Agent Skills Specification (agentskills.io)](https://agentskills.io) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open standard for packaging portable, reusable `SKILL.md` domain workflows loaded progressively by coding and field-deployment agents.
  - **(2026)** [Azure MCP Server Overview](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official Microsoft Learn guide to the Azure MCP Server enabling AI agents to interact with Azure resources under least-privilege identity controls.
  - **(2026)** [Microsoft Foundry Agent Service Overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Managed control plane for deploying hosted, RBAC-governed enterprise agents integrated with Foundry IQ, tools, and telemetry.
  - **(2026)** [Microsoft Learn MCP Server Documentation](https://learn.microsoft.com/en-us/training/support/mcp) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Official reference for connecting AI agents directly to live Microsoft Learn search and fetch endpoints to ground architectural recommendations in retrieved passages.
## Open-source FDE AI Agent Workbenches And Roadmaps

  - **(2026)** [**Agentic AI System Course — Ch. 19 Operations and Forward-Deployed Agents**](https://github.com/bryanyzhu/agentic-ai-system-course) <span class='md-tag md-tag--info'>⭐ 804</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-22'>🟢 2026-06</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span> <span class='md-tag v2-tag-hidden' hidden>[AI-AGENTS]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-06' data-added='' data-stars='804' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='course'></span> — MIT-licensed open-source curriculum covering how to design, build, and operate production AI agents, including dedicated Chapter 19 coverage on operations, runbook automation, and forward-deployed agent skills.
  - **(2026)** [Forward Deployed Engineer Roadmap (techmahato/forward-deployed-engineer-roadmap)](https://github.com/techmahato/forward-deployed-engineer-roadmap) <span class='md-tag md-tag--info'>⭐ 35</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-08-11'>🟢 2026-08</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-08' data-added='' data-stars='35' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='fundamental' data-type='guide'></span> — Structured open-source roadmap covering AI engineering, agentic systems, software engineering, cloud infrastructure, DevOps, SRE, system design, enterprise AI, and hands-on field projects for Forward Deployed Engineers.
  - **(2026)** [Azure FDE — Open-Source Azure Architecture Agent (roie9876/azure-fde)](https://github.com/roie9876/azure-fde) <span class='md-tag md-tag--info'>⭐ 1</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-25'>🟢 2026-12</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[FDE]</span> <span class='md-tag v2-tag-hidden' hidden>[CLOUD-AI]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='2026-12' data-added='' data-stars='1' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='cutting edge' data-type='tool'></span> — MIT-licensed early-stage open-source workbench bringing Forward Deployed Engineering workflows to Microsoft Azure using AI agents. Features 13 design skills, 8 MCP tools (6 FDE MCP + 2 Microsoft Learn MCP), Microsoft Foundry Hosted Agent, an Entra ID + Foundry IQ Enterprise pilot, Azure Retail Prices lookup, AWS comparisons, and editable Draw.io diagrams. Treat as an emerging pilot; never send private data to the anonymous public edition.
## AI Engineering Evals and Observability

  - **(2026)** [Promptfoo Official Documentation](https://www.promptfoo.dev/docs/intro) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-11-29' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open-source LLM evaluation and automated red-teaming harness built for CI/CD pipelines.
## Production Evals Guardrails And Observability For Field Agents

  - **(2026)** [Arize Phoenix Documentation](https://arize.com/docs/phoenix) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='2026-12-25' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Open-source AI observability, OpenTelemetry tracing, and evaluation platform for debugging multi-step tool calls and retrieval drift in customer environments.
## Videos And Industry Commentary

  - **(2026)** [YouTube: What Is a Forward Deployed Engineer (FDE)?](https://www.youtube.com/watch?v=cgPCgLaVafE) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/cgPCgLaVafE' data-yt-raw='https://www.youtube.com/watch?v=cgPCgLaVafE' data-yt-short='0' data-yt-title='YouTube: What Is a Forward Deployed Engineer (FDE)?'>▶ Watch</button> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[FDE]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='3' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='fundamental' data-type='video'></span> — Deep-dive video explainer covering why Forward Deployed Engineering surged across frontier AI companies, daily embedded workflows, and the tension between local customer customization and upstream productization.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md) | [AI Engineering: App Frameworks](./ai-eng-app-frameworks.md)

🔗 **See Also:** [AWS New Features](./aws-newfeatures.md) | [AWS](./aws.md)

