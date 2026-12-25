# Forward Deployed Engineering (FDE)

A **forward deployed engineer (FDE)** — also called a forward-deployed software engineer — is a customer-facing engineer who embeds directly with a client to scope, customize, integrate, and ship a product into production. Popularized by Palantir starting around 2009, the title has surged across AI labs, cloud providers, and enterprise software teams as companies try to close the gap between raw capabilities and messy real-world environments.

1. [Overview and Origins](#overview-and-origins)
2. [Role Model and Operating Playbooks](#role-model-and-operating-playbooks)
3. [Open-Source FDE AI Agent Workbenches and Roadmaps](#open-source-fde-ai-agent-workbenches-and-roadmaps)
4. [MCP, Agent Skills and Grounded Cloud Architecture Tooling](#mcp-agent-skills-and-grounded-cloud-architecture-tooling)
5. [Production Evals, Guardrails and Observability for Field Agents](#production-evals-guardrails-and-observability-for-field-agents)
6. [Videos and Industry Commentary](#videos-and-industry-commentary)

## Overview and Origins

<center markdown="1">

[![Forward Deployed Engineering (FDE) and AI-Assisted Field Workflows by Nubenetes](/images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg)](/images/nubenetes_forward_deployed_engineering_fde_ai_agents.svg)

</center>

> **Architectural Blueprint ([V2 Forward Deployed Engineering Hub](/forward-deployed-engineering/#architectural-blueprint-forward-deployed-engineering-fde-and-ai-assisted-field-architecture-workflows) · [AI Engineering Roadmap](/ai-engineering/) · [Post-Scrum and Converging Roles](/project-management-methodology/)) &amp; Video Masterclass ([32-Part Playlist `PLYLndwQDYq9I`](https://www.youtube.com/playlist?list=PLYLndwQDYq9I) · [15-Min Podcast EN](https://www.youtube.com/watch?v=X6NLI82gS9A&list=PLBMAtCXWYfZA) · [25-Min Podcast ES](https://www.youtube.com/watch?v=qtbvS2NtQVQ&list=PLB-3xSV3dAoU)):** End-to-end operating model for **Forward Deployed Engineering (`FDE`)** — from Palantir's ~2009 embedded-engineering pattern to 2026 AI-assisted field workflows using `MCP`, reusable `SKILL.md` skills, upstream productization loops, and the open-source MIT-licensed **[`roie9876/azure-fde`](https://github.com/roie9876/azure-fde)** Azure architecture agent pilot.

- **(2026)** [Wikipedia: Forward Deployed Engineer](https://en.wikipedia.org/wiki/Forward_deployed_engineer) 🌟 - Encyclopedic overview of the Forward Deployed Engineer (FDE) role, tracing its origins at Palantir around 2009 and its rapid expansion across modern AI labs, defense, cloud, and enterprise software organizations.
- **(2026)** [DoiT: What Is a Forward Deployed Engineer?](https://www.doit.com/blog/forward-deployed-engineer) 🌟 - Practical cloud-engineering breakdown of how FDEs differ from traditional solutions architects, consultants, and core software engineers when embedding inside customer production environments.
- **(2026)** [Soy Henry: Qué es un Forward Deployed Engineer: rol, habilidades y por qué explotó en un semestre](https://www.soyhenry.com/blog/que-es-un-forward-deployed-engineer-rol-habilidades-y-por-que-exploto-en-un-semestre) - Guía en español que explica el rol de Forward Deployed Engineer (FDE), las habilidades técnicas y de negocio clave, y por qué la demanda creció aceleradamente en el ecosistema de IA empresarial.

## Role Model and Operating Playbooks

- **(2026)** [OpenAI Careers: Forward Deployed Engineer (FDE) Role Specification](https://openai.com/careers/forward-deployed-engineer-%28fde%29-sf-san-francisco/) 🌟 - Primary-source industry job specification illustrating how frontier AI labs define embedded production delivery, customer architecture ownership, and upstream feedback loops.
- **(2026)** [Forward Deployed Engineer Playbooks (rpraharaj/forward-deployed-engineer)](https://github.com/rpraharaj/forward-deployed-engineer) 🌟 - MIT-licensed open-source agent playbooks covering onboarding to unfamiliar enterprise codebases, designing production integrations, enforcing action safety, and handing off deployments with verifiable evidence.
- **(2026)** [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) 🌟 - Foundational architectural guide to composable agent workflows (chaining, routing, orchestrator-workers, evaluator-optimizer) that FDEs adapt for deterministic enterprise constraints.
- **(2026)** [Anthropic: Effective Context Engineering for AI Agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) 🌟 - Core guidance on curating bounded, high-signal context across long-running tool-using agents in messy production environments.
- **(2026)** [Claude Code Best Practices](https://code.claude.com/docs/en/best-practices) - Practical patterns for pairing coding agents with human verification loops, scoped instructions, and incremental PR validation in unfamiliar repositories.

## Open-Source FDE AI Agent Workbenches and Roadmaps

- **(2026)** [Azure FDE — Open-Source Azure Architecture Agent (roie9876/azure-fde)](https://github.com/roie9876/azure-fde) - MIT-licensed early-stage open-source workbench bringing Forward Deployed Engineering workflows to Azure using AI agents: 13 design skills, 8 MCP tools (FDE MCP + Microsoft Learn MCP), Microsoft Foundry Hosted Agent, Foundry IQ enterprise pilot (Entra ID RBAC + Azure AI Search), Azure Retail Prices lookup, AWS comparisons, and editable Draw.io diagrams. Treat as an emerging pilot (do not send private data to the anonymous public edition).
- **(2026)** [Forward Deployed Engineer Roadmap (techmahato/forward-deployed-engineer-roadmap)](https://github.com/techmahato/forward-deployed-engineer-roadmap) - Structured public roadmap mapping AI engineering, agentic systems, cloud infrastructure, DevOps, SRE, system design, and hands-on field projects for aspiring FDEs.
- **(2026)** [Agentic AI System Course — Ch. 19 Operations and Forward-Deployed Agents (bryanyzhu/agentic-ai-system-course)](https://github.com/bryanyzhu/agentic-ai-system-course) 🌟 - MIT-licensed curriculum covering production AI agent architecture, operator-in-the-loop patterns, runbook automation, and forward-deployed agent skills.
- **(2025)** [12-Factor Agents (humanlayer/12-factor-agents)](https://github.com/humanlayer/12-factor-agents) 🌟 - Production principles for building reliable, controllable LLM-powered software ready for real customer environments rather than fragile demos.

## MCP, Agent Skills and Grounded Cloud Architecture Tooling

- **(2026)** [Microsoft MCP Server Catalog (microsoft/mcp)](https://github.com/microsoft/mcp) 🌟 - Official MIT-licensed catalog of Microsoft Model Context Protocol (MCP) server implementations for secure enterprise data access, cloud ops, and tool integration.
- **(2026)** [Microsoft Learn MCP Server Documentation](https://learn.microsoft.com/en-us/training/support/mcp) 🌟 - Official reference for connecting AI agents directly to live Microsoft Learn search and fetch endpoints to ground architectural recommendations in retrieved passages.
- **(2026)** [Azure MCP Server Overview](https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview) - Official Microsoft Learn guide to the Azure MCP Server enabling AI agents to interact with Azure resources under least-privilege identity controls.
- **(2026)** [Microsoft Foundry Agent Service Overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) 🌟 - Managed control plane for deploying hosted, RBAC-governed enterprise agents integrated with Foundry IQ, tools, and telemetry.
- **(2026)** [Agent Skills Specification (agentskills.io)](https://agentskills.io/) - Open standard for packaging portable, reusable `SKILL.md` domain workflows loaded progressively by coding and field-deployment agents.

## Production Evals, Guardrails and Observability for Field Agents

- **(2026)** [Promptfoo Documentation](https://www.promptfoo.dev/docs/intro/) 🌟 - Open-source LLM evaluation and red-teaming framework used by FDEs to turn non-deterministic customer requirements into repeatable CI/CD regression gates.
- **(2026)** [Arize Phoenix Documentation](https://arize.com/docs/phoenix) 🌟 - Open-source AI observability, OpenTelemetry tracing, and evaluation platform for debugging multi-step tool calls and retrieval drift in customer environments.

## Videos and Industry Commentary

- **(2026)** [YouTube: What Is a Forward Deployed Engineer (FDE)?](https://www.youtube.com/watch?v=cgPCgLaVafE) - Deep-dive video explainer covering why Forward Deployed Engineering surged across frontier AI companies, daily field workflows, and the tension between customer customization and upstream productization.
