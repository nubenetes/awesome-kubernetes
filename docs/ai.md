# Artificial Intelligence

1. [Introduction](#introduction)
2. [Machine Learning](#machine-learning)
3. [Transformers Library](#transformers-library)
4. [LLMOps](#llmops)
5. [The MAD (ML/AI/Data) Landscape](#the-mad-mlaidata-landscape)
6. [OpenAI](#openai)
7. [Kubernetes and AI](#kubernetes-and-ai)
8. [IaC Terraform and AI](#iac-terraform-and-ai)
9. [IaC CloudFormation and AI](#iac-cloudformation-and-ai)
10. [Programming](#programming)
11. [Medical Imaging](#medical-imaging)
12. [Computer Vision](#computer-vision)
13. [AIOps](#aiops)
14. [Other Tools](#other-tools)
15. [Videos](#videos)

## Introduction

<center markdown="1">

[![The 48-Concept AI Atlas — AI-Agnostic Map from Foundations to Production by Nubenetes](images/nubenetes_ai_concept_atlas_48_hexagons.svg)](images/nubenetes_ai_concept_atlas_48_hexagons.svg)

</center>

<center markdown="1">

[![Hardening Enterprise AI Beyond the Demo — 26-Minute NotebookLM Deep Dive Podcast covering The 48-Concept AI Atlas by Nubenetes](images/nubenetes_ai_atlas_podcast_cover.svg)](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA){: target="_blank" rel="noopener noreferrer" title="Listen to the 26-Min Deep Dive Podcast on YouTube (@nubenetes)" }

*Click the cover above to listen to the 26-minute Deep Dive Podcast on YouTube (`@nubenetes`).*

</center>

**AI Concept Atlas (48 Concepts, 8 Regions — Vendor-Neutral Synthesis of [`Mapa de la IA (#orq)`](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq))**:

- **8 Continental Domains (`48` Concepts)**: **Foundations (`6`)**, **Models (`6`)**, **Model Interaction (`5`)**, **Knowledge and RAG (`5`)**, **Agents (`9`, spotlighting `#orq` Multi-Agent Orchestration)**, **Evaluation (`4`)**, **Security and Ethics (`6`, `OWASP Top 10`, `NIST AI RMF`, `EU AI Act`)**, and **Production (`7`, Gateways, Caching, Batch, Containers, CI/CD, Serverless, Kubernetes)**.
- **Multi-Agent Design Principle (`#orq`)**: Multi-agent coordination burns significantly more tokens than a single scoped agent; adopt it only for context-window limits, parallel execution, or strict isolation, and split agents **by context boundary rather than arbitrary task type**.
- **AI-Agnostic &amp; Cloud-Neutral**: Read the complete 48-concept breakdown, 10-step learning path, and **Claude/Anthropic vs. OpenAI/Gemini/Open-Weight &amp; Kubernetes** translation matrix in the **[V2 AI Concept Atlas Guide](/ai/#architectural-blueprint-the-48-concept-ai-atlas-ai-agnostic-map-from-foundations-to-production)** or explore the interactive **[`Mapa de la IA` (`#orq`)](https://claude.ai/artifact/1NNKkLX4aoLFEdoDVH41V1#orq)**.
- **Companion Video Masterclass &amp; Podcast (`@nubenetes`)**: Watch the **[27-Part AI Concept Atlas Playlist (1 Podcast + 6 Deep Dives + 20 Shorts)](https://www.youtube.com/playlist?list=PLaeTtfcGN1dw)** or listen to the **[26-Min Deep Dive Podcast](https://www.youtube.com/watch?v=9O1hM2fqfvI&list=PLBMAtCXWYfZA)**.

<center markdown="1">

[![NVIDIA Garak: Open-Source LLM Vulnerability Scanner and Automated Red-Teaming Architecture by Nubenetes](images/nubenetes_nvidia_garak_llm_vulnerability_scanner.svg)](images/nubenetes_nvidia_garak_llm_vulnerability_scanner.svg)

</center>

> **Architectural Blueprint — NVIDIA Garak (Open-Source LLM Vulnerability Scanner, 190+ Probes)**: Test AI applications for **jailbreaks**, **prompt injection**, **data leakage**, **package hallucination**, and **toxicity** before launch using **[NVIDIA Garak](https://github.com/NVIDIA/garak)** (`Apache-2.0`, free `$0` / `€0.00`). Explore the **[V2 NVIDIA Garak Threat-to-Probe Matrix, CLI and CI Gate YAML](/ai/#architectural-blueprint-nvidia-garak-llm-vulnerability-scanner-and-automated-red-teaming)** and **[Official Garak Docs](https://docs.garak.ai/garak)**.

  - **(2026)** [==AI for All: From Basics to GenAI Practice (NVIDIA Academy)==](https://www.nvidia.com/en-us/training/academy/course-detail/?id=course:15139849) 🌟 - **Free (`$0` / `€0.00`)**, `3h 19m`, Certificate. Active self-paced NVIDIA Academy flagship introducing AI fundamentals, generative models, Agentic AI, Physical AI, and AI factory compute stacks (replaces retired infographics listings with verified live access).
  - **(2026)** [Agentic AI Explained (NVIDIA DLI)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-39+V1) 🌟 - **Free (`$0` / `€0.00`)**, `1h`. Active 2026 NVIDIA DLI course superseding the retired *Generative AI Explained* module, explaining how autonomous agents perceive, reason, invoke tools, and act reliably.
  - **(2026)** [==NVDLI: Fundamentals of Deep Learning (Open-Source)==](https://github.com/NVDLI/fundamentals-of-deep-learning) 🌟 - **Free (`$0` / `€0.00`)**, Apache-2.0 / CC BY 4.0. Open-source NVIDIA DLI Jupyter curriculum (`★289`, Brev-ready) covering neural networks, CNNs, transfer learning, and Transformers — the maintained open successor to *Building A Brain in 10 Minutes*.
  - **(2026)** [AI Courses, NVIDIA DLI/Academy and Alternatives Hub](elearning.md#ai-courses) 🌟 - Full verified 2026 course matrix with EUR/USD pricing, retired course warnings, and comparisons against Hugging Face, Anthropic Academy, Microsoft, Google, and DeepLearning.AI.
  - **(2026)** [AI Engineering: 2026 Skill Stack, Market Analysis and Career Roadmap](ai-engineering.md) 🌟 - 2026 job-posting skill benchmarks (Python 68.4%, LLMs 52.8%, RAG 34.7%), 4-pillar technical stack, role comparisons (AI Engineer vs ML Engineer vs Platform Engineer), 7-step production learning roadmap, and industry market data.

- [==guru99.com: Artificial Intelligence Tutorial for Beginners: Learn Basics of AI== 🌟🌟🌟](https://www.guru99.com/ai-tutorial.html)
- [==technologyreview.com: Andrew Ng: Forget about building an AI-first business. Start with a mission== 🌟](https://www.technologyreview.com/2021/03/26/1021258/ai-pioneer-andrew-ng-machine-learning-business) An AI pioneer reflects on how companies can use machine learning to transform their operations and solve critical problems.
    - [==technologyreview.es: "Las empresas que empiezan a lo grande con la IA fracasan más"== 🌟](https://www.technologyreview.es/article/las-empresas-que-empiezan-lo-grande-con-la-ia-fracasan-mas) El pionero de la inteligencia artificial Andrew Ng asegura que es más importante tener buenos datos, aunque sean escasos, que muchos, pero mal etiquetados. Cree que todas las empresas deben empezar a pensar en la tecnología con proyectos rápidos, pero pequeños, y escalarlos si resulta que funcionan.
    - [cio.com: Make Better AI Infrastructure Decisions: Why Hybrid Cloud is a Solid Fit 🌟](https://www.cio.com/article/350337/make-better-ai-infrastructure-decisions-why-hybrid-cloud-is-a-solid-fit.html) The unique demands of AI workloads drive increasing popularity of pairing on-premises infrastructure with cloud.
- [hipertextual.com: Diferencias entre Inteligencia Artificial, Machine Learning y Deep Learning](https://hipertextual.com/2023/02/diferencias-ia-machine-learning)
- [businessinsider.es: Los ingenieros de software están aterrorizados ante la posibilidad de ser sustituidos por la IA](https://www.businessinsider.es/tecnologia/ingenieros-software-estan-aterrorizados-posibilidad-ser-sustituidos-ia-1238112)
- [poloclub.github.io: What is a Convolutional Neural Network?](https://poloclub.github.io/cnn-explainer)
- [freecodecamp.org: Ace Your Deep Learning Job Interview](https://www.freecodecamp.org/news/ace-your-deep-learning-job-interview)
- [freecodecamp.org: Deep Learning Fundamentals Handbook – What You Need to Know to Start Your Career in AI](https://www.freecodecamp.org/news/deep-learning-fundamentals-handbook-start-a-career-in-ai)
- [==aman.ai/primers/ai: Distilled AI==](https://aman.ai/primers/ai) Here’s a hand-picked selection of articles on AI fundamentals/concepts that cover the entire process of building neural nets to training them to evaluating results.
    - [==aman.ai/primers/ai/LLM: Primers - Overview of Large Language Models==](https://aman.ai/primers/ai/LLM)
- [forbesargentina.com: Por qué Nvidia, Google y Microsoft apuestan miles de millones en modelos LLM de IA Generativa para biotecnología](https://www.forbesargentina.com/innovacion/por-nvidia-google-microsoft-apuestan-miles-millones-modelos-llm-ia-generativa-biotecnologia-n49278)
- [youtube: AWS re:Invent 2023 - From hype to impact: Building a generative AI architecture (ARC217)](https://www.youtube.com/watch?v=1Lat8dP7Eq0) Generative AI represents a paradigm shift for how companies operate today. Generative AI is empowering developers to reimagine customer experiences and applications while transforming virtually every industry. Organizations are rapidly innovating to create the right architecture for scaling generative AI securely, economically, and responsibly to deliver business value. In this talk, learn how leaders are modernizing their data foundation, selecting industry-leading foundation models, and deploying purpose-built accelerators to unlock the possibilities of generative AI.

## Machine Learning
  - [Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course?hl=es-419) 🌟 - A practical and accelerated introduction to Google's machine learning, featuring a series of animated videos, interactive visualizations, and hands-on exercises. This course covers foundational concepts like regression and classification models, linear regression, loss, gradient descent, and hyperparameter tuning.

- [==github.com/microsoft/ML-For-Beginners: Machine Learning for Beginners - A Curriculum==](https://github.com/microsoft/ML-For-Beginners)
- [==amazon.science/base-tts-samples==](https://www.amazon.science/base-tts-samples) BASE TTS: Audio samples. Audio samples for the paper [BASE TTS: Lessons from building a billion-parameter text-to-speech model on 100K hours of data](https://www.amazon.science/publications/base-tts-lessons-from-building-a-billion-parameter-text-to-speech-model-on-100k-hours-of-data).
  - **(2026)** [Amazon SageMaker Inference: 2026 launches in review, part 2](https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-inference-2026-launches-in-review-part-2) 🌟 - Architectural retrospective of 14 Amazon SageMaker AI and HyperPod Inference capabilities shipped in H2 2026 covering GPU partitioning, disaggregated serving, and multi-Region routing.

## Transformers Library

- [github.com/NielsRogge/Transformers-Tutorials](https://github.com/NielsRogge/Transformers-Tutorials)
- [aman.ai: Transformers](https://aman.ai/primers/ai/transformers)
- [aman.ai: Primers • Bidirectional Encoder Representations from Transformers (BERT)](https://aman.ai/primers/ai/bert)
- [aman.ai: Primers • Generative Pre-trained Transformer (GPT)](https://aman.ai/primers/ai/gpt)

## LLMOps
  - **(2026)** [NVIDIA Garak (LLM Vulnerability Scanner)](https://github.com/NVIDIA/garak) 🌟 - **Free (`$0` / `€0.00`, Apache-2.0)**. Open-source LLM red-teaming and vulnerability scanner ("Nmap for LLMs") with 190+ probes to detect jailbreaks (`dan`, `encoding`), prompt injection (`promptinject`), data leakage (`leakreplay`), hallucinated packages, and toxic outputs aligned with the OWASP Top 10 for LLM Applications; relevant because it shifts AI security left into CI/CD pipelines before models or agentic apps reach production.
  - **(2026)** [NVDLI: Building LLM Applications With Prompt Engineering (Open-Source)](https://github.com/NVDLI/llm-applications-with-prompt-engineering) 🌟 - **Free (`$0` / `€0.00`)**. Open-source NVIDIA DLI hands-on workshop teaching LangChain structured outputs, tool calling, agent loops, and OpenAI-compatible NIM API workflows.
  - **(2026)** [==Hugging Face LLM Course==](https://huggingface.co/learn/llm-course/chapter1/1) 🌟 - **Free (`$0` / `€0.00`)**. Leading open-source course covering Transformers, tokenizers, fine-tuning (PEFT/LoRA), model evaluation, and Hub deployment — a stronger free alternative to `$90` (`~€82.80`) intro LLM courses.
  - **(2026)** [The Art of Compressing LLMs: Pruning, Distillation, and Quantization Demystified (`S-FX-24`)](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-24+V1) - **`$90` (~`€82.80`)**, `8h`. Hands-on NVIDIA DLI lab teaching structured pruning, knowledge distillation, quantization, and inference benchmarking for production cost reduction.
  - **(2026)** [==Claude Academy (Anthropic)==](https://academy.claude.com) 🌟 - **Free (`$0` / `€0.00`)** with certificates. Official Anthropic Academy portal hosting developer tracks on Claude Code, MCP integration, and tool-use engineering.
  - [Development Environments for Cloud Agents](https://cursor.com/blog/cloud-agent-development-environments) 🌟 -Cursor's new tools for configuring development environments for cloud agents. It highlights the importance of robust environments for agents to perform end-to-end engineering tasks, including accessing codebases, dependencies, credentials, and build systems. The feature supports multi-repo environments, allowing agents to reason across multiple codebases, which is crucial for microservice architectures.
  - [Cursor AI Fundamentals Course](https://docs.grok.com/build/agents-window/learn) - Official tutorials for Cursor, covering AI fundamentals including models, tokens, hallucinations, agents, MCP, skills, and context. The course is in Spanish and consists of 13 modules.
  - [Cursor Bugbot Effort Levels Documentation](https://docs.grok.com/build/agents-window/bugbot) - Documentation for Cursor's Bugbot, introducing 'effort levels' for users on usage-based plans. These levels can be configured via the Bugbot dashboard.
  - [Claude Code in Action](https://anthropic.skilljar.com/claude-code-in-action) - *(Related to ai-agents-mcp topic)*
  - [LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch) 🌟 - A GitHub repository that provides a step-by-step implementation of a ChatGPT-like Large Language Model (LLM) using PyTorch, covering development, pretraining, and finetuning.
  - [Claude Code Best Practice](https://github.com/shanraisshan/claude-code-best-practice) - *(Related to ai-agents-mcp topic)*
  - [Docker for LLMs](https://www.docker.com/llm) - *(Related to docker topic)*
  - [Learn to Manage Investments and Cost Efficiency of Azure and AI Workloads](https://techcommunity.microsoft.com/blog/finopsblog/learn-to-manage-investments-and-cost-efficiency-of-azure-and-ai-workloads/4396862) - *(Related to finops topic)*
  - [How to run Deepseek R1 LLMs on GPU Droplets](https://www.digitalocean.com/community/tutorials/deepseek-r1-gpu-droplets) 🌟 - This tutorial guides users on deploying the Deepseek R1 series of open-source Large Language Models (LLMs) on DigitalOcean's GPU Droplets. It leverages Ollama for easy model execution, focusing on the reasoning capabilities of these new LLMs and their potential to match proprietary alternatives.
  - [Automate Pull Request Descriptions in Azure DevOps with Azure OpenAI](https://johnlokerse.dev/2025/02/10/automate-pull-request-descriptions-in-azure-devops-with-azure-openai) - *(Related to cicd topic)*
  - [CIOQuest LLM Cost Calculator](https://cioquest.com/llm-cost-calculator) - Free web calculator that estimates monthly LLM API cost, including cached input and retry overhead; inputs stay in the browser.
  - [NoctHost LLM VRAM and RAM Calculator](https://nocthost.com/tools/llm-memory-calculator) - Free web calculator that estimates the VRAM or RAM a local LLM needs from model size, quantization and context length, and which GPU or CPU servers fit it; inputs stay in the browser.

- [github.com/tensorchord/Awesome-LLMOps: Awesome LLMOps](https://github.com/tensorchord/Awesome-LLMOps) An awesome & curated list of best LLMOps tools for developers
- [valohai.com/blog/llmops/](https://valohai.com/blog/llmops) LLMOps: MLOps for Large Language Models
- [github.com/mlabonne/llm-course](https://github.com/mlabonne/llm-course) Course to get into Large Language Models (LLMs) with roadmaps and Colab notebooks.
- [itnext.io: Deploy Flexible and Custom Setups with Anything LLM on Kubernetes](https://itnext.io/deploy-flexible-and-custom-setups-with-anything-llm-on-kubernetes-a2b5687f2bcc?gi=6ae60398d669) Step-by-Step Guide to Deploy Anything LLM with OpenAI, Azure AI, and Ollama
  - **(2026)** [Continuous improvement comes to Microsoft Foundry](https://azure.microsoft.com/en-us/blog/continuous-improvement-comes-to-microsoft-foundry) 🌟 - Introduces closed-loop agent evaluation, production trace clustering, versioned skill optimization, cost optimization, and intelligent model routing in Microsoft Foundry.
  - **(2026)** [Stop treating agents as one-off projects and start running them as a continuous discipline](https://azure.microsoft.com/en-us/blog/stop-treating-agents-as-one-off-projects-and-start-running-them-as-a-continuous-discipline) 🌟 - Architectural blueprint for transitioning enterprise AI agents from isolated pilots to governed, cost-instrumented production systems using Microsoft Foundry.
  - **(2026)** [What's new in Microsoft Foundry | Ignite 2026](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-ignite-2026) 🌟 - Comprehensive Ignite 2026 release roundup for Microsoft Foundry covering Insights GA, Agent Optimizer preview, Managed Compute GA, expanded frontier/open models, and cost governance.
  - **(2026)** [Hosted agents in your own virtual network: five checks when the Agents page times out](https://devblogs.microsoft.com/foundry/hosted-agents-private-network-setup) 🌟 - Deep technical troubleshooting guide for isolating and resolving DNS, TLS inspection, routing, and subnet-delegation failures in BYO-VNet Microsoft Foundry hosted agents.
  - **(2026)** [Build trusted autonomous agents for your team with Microsoft Foundry](https://devblogs.microsoft.com/foundry/build-trusted-autonomous-agents-for-your-team-with-microsoft-foundry) 🌟 - Architecture for deploying autonomous enterprise agents in Microsoft Foundry with native Microsoft 365 identities, Entra/Purview/Defender governance, and Agent 365 fleet controls.
  - **(2026)** [Hosted agents in Foundry Agent Service at Ignite 2026: from pilot to production inside your enterprise boundaries](https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026) 🌟 - Production-grade runtime enhancements for Foundry Hosted Agents including shared subnet IPs, egress controls, private CA trust, BYO-AKS deployment, resilient execution, and memory snapshots.
  - **(2026)** [One Invoice Workflow, Three Ways to Run It in Microsoft Foundry](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/one-invoice-workflow-three-ways-to-run-it-in-microsoft-foundry/4576431) 🌟 - Architectural comparison of three Microsoft Foundry agent harnesses—default prompt agent, Microsoft Copilot harness, and custom hosted agent—on an invoice validation workflow.
  - **(2026)** [Hosted agents in your own virtual network: five checks when the Agents page times out](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/hosted-agents-in-your-own-virtual-network-five-checks-when-the-agents-page-times/4575468) 🌟 - Production troubleshooting guide detailing five Azure VNet, DNS, TLS inspection, and subnet delegation checks for private Microsoft Foundry hosted agents.
  - **(2026)** [Gulf Air's Continuous Improvement Journey with Microsoft Foundry](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/gulf-airs-continuous-improvement-journey-with-microsoft-foundry/4574913) 🌟 - Enterprise case study detailing how Gulf Air scaled voice and chat AI agents for its Falcon Eye application using ~10,000 evaluation scenarios in Microsoft Foundry.
  - **(2026)** [External agents in Microsoft Foundry are now generally available](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/external-agents-in-microsoft-foundry-are-now-generally-available/4572630) 🌟 - GA announcement for registering third-party or self-hosted AI agents in Microsoft Foundry via OpenTelemetry GenAI traces exported to Application Insights.
  - **(2026)** [FinOps in Microsoft Foundry: see your token spend, hit your quality bar for less, and set limits](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/finops-in-microsoft-foundry-see-your-token-spend-hit-your-quality-bar-for-less-a/4570010) 🌟 - End-to-end FinOps walkthrough for Microsoft Foundry covering AI agent cost forecasting, token spend attribution, model optimization, and automated budget guardrails.
  - **(2026)** [Model router in Foundry Models: start in one line, route intelligently, evaluate cost and quality](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/model-router-in-foundry-models-start-in-one-line-route-intelligently-evaluate-co/4573543) 🌟 - Architectural guide to Microsoft Foundry's ML-driven Model Router, covering per-prompt dynamic routing across 45+ frontier and open models, session affinity, and AI Gateway governance.
  - **(2026)** [Monitor AWS Quick and Kiro usage and adoption across your organization](https://aws.amazon.com/blogs/machine-learning/monitor-aws-quick-and-kiro-usage-and-adoption-across-your-organization) 🌟 - Level 300 guide to building organization-wide telemetry, cost allocation, and IAM-governed dashboards for AWS Quick and Kiro agent usage.
  - **(2026)** [Navigating EU AI Act requirements for LLM fine-tuning on Amazon SageMaker AI](https://aws.amazon.com/blogs/machine-learning/navigating-eu-ai-act-requirements-for-llm-fine-tuning-on-amazon-sagemaker-ai) 🌟 - Implement EU AI Act training compute (FLOPs) tracking for LLM fine-tuning jobs on Amazon SageMaker AI using the open-source Fine-Tuning FLOPs Meter toolkit.
  - **(2026)** [Introducing the Amazon Bedrock Trusted Access API, with Enterprise Frontier Safeguards and Enterprise Data Controls for Claude models](https://aws.amazon.com/blogs/machine-learning/introducing-the-amazon-bedrock-trusted-access-api-with-anthropics-enterprise-frontier-safeguards-and-enterprise-data-controls) 🌟 - Manage frontier model safety governance and customer-owned encrypted prompt retention on Amazon Bedrock using the Trusted Access API and Anthropic EFS/EDC.
  - **(2026)** [Amazon SageMaker AI now detects latency drift, idle GPUs, and missed optimizations on your inference endpoints](https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-ai-now-detects-latency-drift-idle-gpus-and-missed-optimizations-on-your-inference-endpoints) 🌟 - Technical overview of default-on continuous inference monitoring in Amazon SageMaker AI that surfaces latency drift, underutilized GPUs, and vLLM optimization gaps via AWS Health.
  - **(2026)** [Amazon Bedrock AgentCore harness adds Strands harness defaults, built-in tools, and lifecycle hooks](https://aws.amazon.com/blogs/machine-learning/amazon-bedrock-agentcore-harness-adds-strands-harness-defaults-built-in-tools-and-lifecycle-hooks) 🌟 - Architectural upgrade integrating the open-source Strands harness into Amazon Bedrock AgentCore's managed microVM runtime with built-in subagent tools, prompt caching, and deterministic lifecycle hooks.
  - **(2026)** [OVHcloud AI Summit 2026: 55 launches to take AI into production](https://blog.ovhcloud.com/en/posts/ai-summit-2026-announcements) 🌟 - Comprehensive technical catalog of 55 cloud and AI launches bridging private network isolation, confidential computing, open-weight MoE models, and agentic orchestration.

## The MAD (ML/AI/Data) Landscape
  - [Ignore Prior Instructions: AI Still Befuddled by Basic Reasoning](https://thenewstack.io/ignore-prior-instructions-ai-still-befuddled-by-basic-reasoning) - An article discussing the limitations of current AI models, particularly their struggles with understanding and acting upon explicit instructions and basic reasoning, even when the instructions are clear. It highlights how AI can still be 'befuddled' by simple logical tasks.

- [mad.firstmark.com: The MAD (ML/AI/Data) Landscape](https://mad.firstmark.com)

## OpenAI
  - [Claude 101: Free Guides to Master Claude](https://claude101.com) - A comprehensive collection of free guides for learning and mastering Anthropic's Claude AI model, covering beginner to expert levels. The content includes guides on basic usage, prompting techniques, certification, team collaboration, design integration, skill creation, advanced techniques for avoiding AI limitations and biases, and using Claude for coding and computer interaction.

- [github.com/openai/openai-cookbook: OpenAI Cookbook](https://github.com/openai/openai-cookbook) Examples and guides for using the OpenAI API
- [xataka.com: Microsoft no quiere poner todos los huevos en la misma cesta: anuncia una asociación con Mistral AI, la OpenAI de Europa](https://www.xataka.com/robotica-e-ia/microsoft-no-quiere-poner-todos-huevos-cesta-anuncia-asociacion-mistral-ai-openai-europa)
    - Mistral AI accederá a la infraestructura en la nube de Azure AI para desarrollar sus modelos y ofrecerlos comercialmente
    - La startup, con sede en París, acaba de lanzar su modelo de lenguaje Mistral Large y su chatbot conversacional Le Chat
  - **(2026)** [Content Understanding adds GPT-6.1, 6, and 5.6: Choose the right model for your workload](https://devblogs.microsoft.com/foundry/content-understanding-adds-gpt-5-6-gpt-6-and-gpt-6-1-choose-the-right-model-for-your-workload) 🌟 - Benchmark-backed model selection guide for Azure Content Understanding across GPT-5.6, GPT-6 (Astra, Sol, Luna), and GPT-6.1 Sol for document, speech, and video extraction.

## Kubernetes and AI
  - [Introducing Kiro: AWS Agentic AI-Based IDE](https://markrosscloud.medium.com/introducing-kiro-aws-agentic-ai-based-ide-cded711b1409) -Kiro, an AI-based IDE designed to leverage agentic AI for cloud development, specifically mentioning its integration with AWS and potential for Kubernetes environments.
  - [Limitless Kubernetes Scaling for AI and Data-intensive Workloads: The AKS Fleet Strategy](https://blog.aks.azure.com/2025/04/02/Scaling-Kubernetes-for-AI-and-Data-intensive-Workloads) - *(Related to kubernetes topic)*
  - [Warp: The Agentic Development Environment](https://www.warp.dev) - *(Related to kubernetes-tools topic)*

- [==k8sgpt.ai==](https://k8sgpt.ai) K8sGPT is a tool for scanning your kubernetes clusters, diagnosing and triaging issues in simple english. It has SRE experience codified into its analyzers and helps to pull out the most relevant information to enrich it with AI.
- [collabnix.com: The Rise of Kubernetes and AI – Kubectl OpenAI plugin](https://collabnix.com/the-rise-of-kubernetes-and-ai-kubectl-openai-plugin)
  - **(2026)** [Prove it in the region, run it in the enclave: 4 questions for sovereign AI](https://www.redhat.com/en/blog/prove-it-region-run-it-enclave-4-questions-sovereign-ai) 🌟 - Architectural case study from Codvo and Red Hat detailing how to validate sovereign AI agent pipelines on Red Hat OpenShift AI (ROSA) with in-cluster IBM Granite models before migrating to air-gapped on-premises enclaves.
  - **(2026)** [Securing the autonomous enterprise: Zero-trust for agentic AI with Red Hat AI, Red Hat OpenShift, and NVIDIA BlueField as part of Red Hat AI Factory with NVIDIA](https://www.redhat.com/en/blog/securing-autonomous-enterprise-zero-trust-agentic-ai-red-hat-ai-red-hat-openshift-and-nvidia-bluefield-part-red-hat-ai-factory-nvidia) 🌟 - Reference architecture combining Red Hat OpenShift, Kata Containers, OpenShell, and NVIDIA BlueField DPUs to enforce hardware-isolated zero-trust boundaries for multi-tenant agentic AI.
  - **(2026)** [OpenDataHub Operator v3.6.0](https://github.com/opendatahub-io/opendatahub-operator/releases/tag/v3.6.0) 🌟 - Kubernetes and OpenShift operator managing Open Data Hub (upstream Red Hat OpenShift AI) via DataScienceCluster CRDs, delivering OGX module handling, AI Gateway integration, and Trainer operator updates.

## IaC Terraform and AI
  - [Terraform 2.0 in Practice: Using AI to Generate Infrastructure as Code](https://markaicode.com/terraform-ai-infrastructure-as-code) - *(Related to terraform topic)*
  - [Discussion: Where is AI Still Completely Useless?](https://www.reddit.com/r/Terraform/comments/1l7my1x/where_is_ai_still_completely_useless_for) - A Reddit discussion exploring the current limitations of AI and identifying areas where it remains ineffective or completely useless. The conversation touches on various domains and tasks.
  - [AI Meets Terraform: Prompt Strategies for Test Generation](https://masterpoint.io/blog/ai-meets-tf-prompt-strategies-for-test-generation) 🌟 - This article details the experience of developing and refining an LLM prompt using Cursor and Claude Code to generate meaningful Terraform tests. It explores various experimental approaches, emphasizes strategies for creating "durable prompts," and shares the final prompt in a GitHub repository. The content highlights the value of AI in Infrastructure as Code (IaC) workflows, specifically for writing tests for Terraform child modules, and provides takeaways for crafting effective prompts.
  - [AWS Well-Architected IaC Analyzer](https://github.com/aws-samples/well-architected-iac-analyzer) - *(Related to aws-architecture topic)*

- [hashicorp.com: Accelerate your Terraform development with Amazon CodeWhisperer](https://www.hashicorp.com/blog/accelerate-your-terraform-development-with-amazon-codewhisperer)

## IaC CloudFormation and AI

- [IDE extension for AWS Application Composer enhances visual modern applications development with AI-generated IaC](https://aws.amazon.com/blogs/aws/ide-extension-for-aws-application-composer-enhances-visual-modern-applications-development-with-ai-generated-iac)

## Programming
  - **(2025)** [cursor.com: Cursor AI Code Editor](https://cursor.com) 🌟 - The premier AI-first code editor, built as a fork of VS Code, offering features like Cursor Tab (smart autocomplete), Cmd+K (inline edits), Composer (multi-file agentic code generation), and deep codebase indexing.
  - [Tech companies cutting devs for AI](https://www.reddit.com/r/ProgrammerHumor/comments/1tbzih8/techcompaniescuttingdevsforai) - A Reddit post from r/ProgrammerHumor discussing the trend of tech companies reducing their developer workforce in favor of AI.
  - [Extend your coding agent with .NET Skills](https://devblogs.microsoft.com/dotnet/extend-your-coding-agent-with-dotnet-skills) 🌟 - This blog post introduces the dotnet/skills repository, a collection of agent skills designed to enhance coding agents for .NET developers. These skills provide specialized knowledge and context that coding agents can discover and utilize, improving their ability to solve tasks with less trial and error. The post explains the concept of agent skills and their adherence to the Agent Skills specification, which is supported by various coding agents like GitHub Copilot CLI, Visual Studio, and VS Code.
  - [Best Practices for Using GitHub Copilot](https://docs.github.com/en/copilot/get-started/best-practices) 🌟 - A guide detailing the strengths, weaknesses, and optimal usage scenarios for GitHub Copilot, differentiating between inline suggestions and Copilot Chat for various coding tasks, including writing tests, debugging, code generation, and explanation.
  - [Programming with GitHub Copilot Agent Mode](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/programming-with-github-copilot-agent-mode/4400630) 🌟 - This article explores the capabilities of GitHub Copilot's agent mode, detailing how it can assist developers in various programming tasks. It highlights its potential to streamline workflows and enhance productivity within development environments.
  - [Google Launches Gemini Code Assist, Challenging GitHub Copilot with Generous Free Tier](https://www.xataka.com/robotica-e-ia/google-lanza-misil-github-copilot-su-asistente-programacion-ofrece-mucho-uso-gratuito-que-microsoft) - Google has introduced Gemini Code Assist, an AI-powered programming assistant that aims to compete with GitHub Copilot. A key differentiator is its significantly larger free usage tier, offering 180,000 queries per month compared to GitHub Copilot's 2,000, making it a more accessible option for developers to explore and adopt.

- [xataka.com: https://www.xataka.com/servicios/copilot-chatgpt-gpt-4-han-cambiado-para-siempre-mundo-programacion-esto-que-opinan-expertos](https://www.xataka.com/servicios/copilot-chatgpt-gpt-4-han-cambiado-para-siempre-mundo-programacion-esto-que-opinan-expertos)

## Medical Imaging
  - [Microsoft Dragon Copilot: Unified Voice AI Assistant for Healthcare](https://news.microsoft.com/source/2025/03/03/microsoft-dragon-copilot-provides-the-healthcare-industrys-first-unified-voice-ai-assistant-that-enables-clinicians-to-streamline-clinical-documentation-surface-information-and-automate-task) - Microsoft announces Dragon Copilot, a voice AI assistant for the healthcare industry that combines Dragon Medical One and DAX Copilot. It aims to streamline clinical documentation, improve information retrieval, and automate tasks for clinicians, ultimately enhancing well-being, efficiency, and patient experiences.


## Computer Vision

- [github.com/SkalskiP/top-cvpr-2023-papers](https://github.com/SkalskiP/top-cvpr-2023-papers) This repository is a curated collection of the most exciting and influential CVPR 2023 papers.

## AIOps
  - [OpenOps: No-Code FinOps Automation Platform with AI](https://github.com/openops-cloud/openops) - *(Related to finops topic)*
- [HolmesGPT (Robusta)](https://github.com/HolmesGPT/holmesgpt) - Agentic alert investigation for Kubernetes.
- [CAST AI](https://cast.ai) - AI-driven Kubernetes cost optimization and autonomous rightsizing.
- [apmdigest.com: What Can AIOps Do For IT Ops? - Part 1](https://www.apmdigest.com/aiops-itops-1)
    - [apmdigest.com: What Can AIOps Do For IT Ops? - Part 2](https://www.apmdigest.com/aiops-itops-2)
    - [apmdigest.com: What Can AIOps Do For IT Ops? - Part 3](https://www.apmdigest.com/aiops-itops-3)
    - [apmdigest.com: What Can AIOps Do For IT Ops? - Part 4](https://www.apmdigest.com/aiops-itops-4)
    - [apmdigest.com: What Can AIOps Do For IT Ops? - Part 5](https://www.apmdigest.com/aiops-itops-5)
- [thenewstack.io: The Urgency Driving AIOps into Your Enterprise](https://thenewstack.io/the-urgency-driving-aiops-into-your-enterprise)
- [thenewstack.io: Intelligent Automation: What’s the Missing Piece of AIOps?](https://thenewstack.io/intelligent-automation-whats-the-missing-piece-of-aiops)
- [infoworld.com: 5 best practices for securing CI/CD pipelines](https://www.infoworld.com/article/2336728/5-best-practices-for-securing-cicd-pipelines.html) Build in
security from the beginning with continuous testing, automation, zero trust, and AIops.
- [infoq.com: AIOps: Site Reliability Engineering at Scale](https://www.infoq.com/articles/aiops-reliability-engineering)
- [hashicorp.com: Accelerating AI adoption on Azure with Terraform](https://www.hashicorp.com/blog/accelerating-ai-adoption-on-azure-with-terraform)
- [hashicorp.com: AI for infrastructure management](https://www.hashicorp.com/solutions/ai-infrastructure-management) Accelerate your IT operations and support AIOps implementation with HashiCorp.
- [platformengineering.org: AI is changing the future of platform engineering. Are you ready?](https://platformengineering.org/blog/ai-is-changing-the-future-of-platform-engineering-are-you-ready) AI is changing the future of platform engineering. And the future is much closer than you might think.
- [aws.amazon.com/blogs/industries: BMW Group Develops a GenAI Assistant to Accelerate Infrastructure Optimization on AWS](https://aws.amazon.com/blogs/industries/bmw-group-develops-a-genai-assistant-to-accelerate-infrastructure-optimization-on-aws)

## Other Tools
  - [Cerebras AI](https://www.cerebras.ai) - Cerebras offers an AI platform with a free API providing access to various large language models like GPT OSS, Qwen, GLM, and Llama. The service boasts high request limits, fast inference, and options for cloud serving, dedicated scaling, and on-premise deployment. Their hardware, the Wafer-Scale Engine, is designed for ultra-fast AI workloads.
  - [GitHub Copilot CLI for Beginners: Getting Started](https://blog.github.com/ai-and-ml/github-copilot/github-copilot-cli-for-beginners-getting-started-with-github-copilot-cli) - A beginner's guide to GitHub Copilot CLI, introducing its capabilities for bringing AI assistance directly into the terminal for faster workflow and code generation. Covers installation, authentication, and initial prompt usage.
  - [Using Workspaces for AI Changes Across Multiple Repos](https://ettema.dev/posts/ai-multi-repo-workspaces) - This article explores a workflow for using AI development tools, like GitHub Copilot, when changes span multiple repositories. It proposes creating feature-specific multi-root workspaces in IDEs (e.g., VS Code) to provide AI agents with comprehensive context across different codebases, improving efficiency compared to single-repo operations.
  - [Awesome NotebookLM Slide Prompts](https://github.com/serenakeyitan/awesome-notebookLM-prompts) - A curated collection of NotebookLM and Kael.im slide prompts, sourced from various creative platforms like WeChat, blogs, RED creators, and Twitter/X power users. These prompts are designed to be used with AI tools for generating presentations from documents, notes, and transcripts.
  - [Tabularis: Open Source Desktop Client for Modern Databases with AI and MCP Integration](https://github.com/TabularisDB/tabularis) - *(Related to kubernetes-tools topic)*
  - [Skills for Real Engineers](https://github.com/mattpocock/skills) - A GitHub repository containing a collection of agent skills designed for real engineering tasks, focusing on composability, adaptability, and ease of use. These skills aim to assist in developing real applications by providing a more controlled and debuggable approach compared to other development methodologies.
  - [Google Agents CLI](https://github.com/google/agents-cli) 🌟 - The CLI and skills that turn any coding assistant into an expert at creating, evaluating, and deploying AI agents on Google Cloud. It integrates with Gemini CLI, Claude Code, and Codex.
  - [Draw.io MCP for Diagram Generation: Why It’s Worth Using](https://thomasthornton.cloud/draw-io-mcp-for-diagram-generation-why-its-worth-using) - *(Related to cloud-arch-diagrams topic)*
  - [Claude Code Templates](https://github.com/davila7/claude-code-templates) - A GitHub repository containing a CLI tool for configuring and monitoring Claude Code, a project potentially related to AI-driven code generation or assistance.
  - [Quiz Grader](https://github.com/ned1313/quiz-grader) - A GitHub repository containing a certification quiz application and question generator with prompt creator, designed to assist users in studying for technology certification exams through AI-generated practice questions.
  - [Azure DevOps MCP Server Public Preview](https://devblogs.microsoft.com/devops/azure-devops-mcp-server-public-preview) - This blog post announces the public preview of Azure DevOps MCP Server, a local tool that enhances AI assistants like GitHub Copilot by providing them with rich, real-time context from Azure DevOps environments. It enables AI to access and interact with work items, pull requests, test plans, builds, releases, and wiki pages, offering more tailored and accurate responses without data leaving the user's system. The post includes an example of generating test cases from user stories and links to setup instructions.
  - [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers) - *(Related to ai-agents-mcp topic)*

- [github.com/jupyterlab/jupyter-ai](https://github.com/jupyterlab/jupyter-ai) A generative AI extension for JupyterLab
- [github.com/XingangPan/DragGAN](https://github.com/XingangPan/DragGAN) Drag Your GAN: Interactive Point-based Manipulation on the Generative Image Manifold
  - **(2026)** [Introducing the new Microsoft IQ: Putting your organization's intelligence to work in every agent](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent) 🌟 - Announces Microsoft IQ, an enterprise context management platform unifying Work IQ, Fabric IQ, Foundry IQ, Web IQ, 350+ connectors, and MCP-reusable Business Plugins.

## Videos

??? note "Click to expand!"

    <center markdown="1">

    <iframe width="560" height="315" src="https://www.youtube.com/embed/oypdocrbTOE?si=MGkt9GFgQqGvE7Na" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    <iframe width="560" height="315" src="https://www.youtube.com/embed/MRIv2IwFTPg?si=F07g869i6yIfqRdg" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    <iframe width="560" height="315" src="https://www.youtube.com/embed/uwbHOpp9xkc?si=Qyql35WTedGaOsxs" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    <iframe width="560" height="315" src="https://www.youtube.com/embed/eNIqz_noix8?si=PDx7Xqu4bJocLdao" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    <iframe width="560" height="315" src="https://www.youtube.com/embed/M5QHwkkHgAA?si=yoygGsgi0QL4N8Ul" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

    </center>

  - **(2026)** [Amazon ECS introduces new high-resolution metrics for faster service auto scaling](https://aws.amazon.com/blogs/aws/amazon-ecs-introduces-new-high-resolution-metrics-for-faster-service-auto-scaling) 🌟 - Amazon ECS adds 20-second high-resolution metrics for Target Tracking policies, decreasing scale-out trigger delay by 76% and end-to-end task provisioning time by 72%.

## Kubernetes
  - **(2026)** [Upgrade Amazon EKS clusters with confidence using Kubernetes version rollbacks](https://aws.amazon.com/blogs/aws/upgrade-amazon-eks-clusters-with-confidence-using-kubernetes-version-rollbacks) 🌟 - AWS introduces native Kubernetes version rollbacks for Amazon EKS clusters to mitigate upgrade risks.

  - **(2026)** [AWS Elastic Beanstalk introduces Cluster Mode](https://aws.amazon.com/blogs/aws/aws-elastic-beanstalk-introduces-cluster-mode) 🌟 - AWS Elastic Beanstalk introduces Cluster Mode for improved workload management.
  - **(2026)** [Single-Tenant Titus: VM-Level Isolation on a Multi-Tenant Container Platform](https://netflixtechblog.com/single-tenant-titus-vm-level-isolation-on-a-multi-tenant-container-platform-6d8b1909d163?source=rss----2615bd06b42e---4) 🌟 - An overview of how Netflix achieved single-tenant VM-level isolation on Titus using dedicated EC2 instances for performance-sensitive workloads.

## Amazon ECS
  - **(2026)** [Introducing Amazon ECS Gateway: A fully-managed ingress solution for ECS services](https://aws.amazon.com/blogs/aws/introducing-amazon-ecs-gateway-a-fully-managed-ingress-solution-for-ecs-services) 🌟 - Amazon ECS Gateway provides a fully-managed, native ingress routing solution tailored specifically for ECS workloads.

## Speech and Audio
  - **(2026)** [MAI-Transcribe-2.5: #1 on multilingual accuracy and speed, at $0.10 per hour of audio](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/mai-transcribe-2-5-1-on-multilingual-accuracy-and-speed-at-0-10-per-hour-of-audi/4578746) 🌟 - Public preview launch of Microsoft AI's MAI-Transcribe-2.5 speech-to-text model in Microsoft Foundry, featuring 65 languages, 10,000-word keyword biasing, and sub-6-second hourly transcription.

## Document AI
  - **(2026)** [Announcing Amazon Textract Insights: Verifiable generative AI for documents](https://aws.amazon.com/blogs/machine-learning/announcing-amazon-textract-insights-verifiable-generative-ai-for-documents) 🌟 - Extract, split, classify, and ground structured data from up to 3,000-page mixed document packets using Amazon Textract Insights' zero-shot generative AI blueprints.

## AWS and AI
  - **(2026)** [AWS lleva los modelos de Anthropic y OpenAI a los centros de datos de sus clientes con AI Factories](https://www.datacentermarket.es/datacenter-infrastructure/aws-lleva-los-modelos-de-anthropic-y-openai-a-los-centros-de-datos-de-sus-clientes-con-ai-factories) 🌟 - Cobertura de los anuncios de AWS re:Invent 2026 que amplían las alianzas con Anthropic y OpenAI para desplegar modelos avanzados y capacidades agénticas directamente en los centros de datos de los clientes mediante AWS AI Factories y las APIs de Amazon Bedrock, con aislamiento Nitro.
  - **(2026)** [AWS incorpora controles de gasto y enrutamiento inteligente en Bedrock para abaratar la inferencia](https://www.datacentermarket.es/inteligencia-artificial/aws-incorpora-controles-de-gasto-y-enrutamiento-inteligente-en-bedrock-para-abaratar-la-inferencia) 🌟 - Lanzamiento de Amazon Bedrock Gateway y Smart Routing (en gated preview) para gobernar el consumo impredecible de agentes de IA mediante presupuestos estrictos previos a la inferencia por usuario o rol (Okta, Entra ID, IAM) y enrutamiento dinámico por complejidad que reduce el coste de inferencia entre un 40% y un 50%.
  - **(2026)** [OpenAI and AWS Expand Partnership at re:Invent 2026](https://openai.com/index/openai-aws-reinvent-2026) 🌟 - OpenAI and AWS expand Amazon Bedrock integration with GPT-6 Cyber/Sol/Luna models, Managed Agents, AWS Continuum vulnerability prioritization, and on-prem AWS AI Factories.
  - **(2026)** [ChatGPT Enterprise now available in AWS Marketplace](https://openai.com/index/chatgpt-enterprise-aws-marketplace) 🌟 - OpenAI launches ChatGPT Enterprise (including Chat, ChatGPT Work, Codex, Dots, and Healthcare/Financial Services SKUs) on AWS Marketplace for unified cloud procurement and EDP commitment drawdown.
  - **(2026)** [AWS builds for more ambitious agents](https://aws.amazon.com/blogs/aws/aws-builds-for-more-ambitious-agents) 🌟 - re:Invent 2026 platform announcement introducing Amazon Ergo open-weight model, AWS Greenlight deterministic agent policy enforcement, Bedrock Gateway, Agent IAM, and Graviton5/Trainium3SR agent infrastructure.

## Sovereign Cloud and AI
  - **(2026)** [Exoscale impulsa su nube soberana en España con IA bajo demanda y soporte para Cloudera](https://www.datacentermarket.es/datacenter-infrastructure/exoscale-impulsa-su-nube-soberana-en-espana-con-ia-bajo-demanda-y-soporte-para-cloudera) 🌟 - Lanzamiento de la nueva región cloud soberana de Exoscale (ES-MAD-1) en Madrid junto a Adam Data Center, ofreciendo latencia inferior a 1 ms, Kubernetes gestionado (SKS), PostgreSQL con pgvector, inferencia de IA bajo demanda en Concrete AI y soporte para Cloudera for Digital Sovereignty.

## Google Cloud and AI
  - **(2026)** [Google Cloud Gemini for Healthcare Agentic Platform](https://blog.google/innovation-and-ai/infrastructure-and-cloud/google-cloud/gemini-for-healthcare) 🌟 - Enterprise AI orchestration layer on Gemini Enterprise unifying clinical EHRs, claims, and OMOP data via RBAC-preserving connectors.
  - **(2026)** [Google ADK Python v2.16.0](https://github.com/google/adk-python/releases/tag/v2.16.0) 🌟 - Google Agent Development Kit (ADK) Python v2.16.0 introducing grounding verification, multi-objective agent optimization, Gemini Decisions API classification, and google-genai 3.x compatibility.
  - **(2026)** [Google ADK Python v2.15.1](https://github.com/google/adk-python/releases/tag/v2.15.1) 🌟 - Maintenance release for Google ADK Python delivering cross-version Anthropic SDK compatibility, RemoteA2aAgent streaming persistence fixes, and Apigee tool diagnostics.
  - **(2026)** [Google ADK Python v2.15.0](https://github.com/google/adk-python/releases/tag/v2.15.0) 🌟 - Feature release of Google ADK Python delivering up to 6x faster RAG memory search, per-session sandbox isolation, MCP prompt state-access hardening, and GoogleMapsToolset.
