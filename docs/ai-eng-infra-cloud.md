# Cloud AI, Containers and Kubernetes Deployment (AI Engineering Pillar 3)

Deep-dive technical guide for **Pillar 3 of the 2026 AI Engineering Stack**: Managed Hyperscaler AI Platforms (`AWS 27.2%`, `GCP 16.6%`, `Azure 15.9%`), containerization (`Docker 11.5%`), and production orchestration (`Kubernetes 14.9%`) for LLM inference and agent backends.

1. [AI Engineering Navigation Hub](#ai-engineering-navigation-hub)
2. [Cloud AI Control Planes: AWS vs GCP vs Azure](#cloud-ai-control-planes-aws-vs-gcp-vs-azure)
3. [Docker Best Practices for AI Workloads](#docker-best-practices-for-ai-workloads)
4. [Kubernetes Inference Serving and Gateway Routing](#kubernetes-inference-serving-and-gateway-routing)
5. [Curated References and Deployment Guides](#curated-references-and-deployment-guides)

## AI Engineering Navigation Hub

- **Parent Hub**: [AI Engineering: 2026 Skill Stack, Market Analysis and Roadmap](ai-engineering.md)
- **Sibling Pillars**: [Core AI and Models](ai-eng-core-stack.md) · [App Frameworks and Agents](ai-eng-app-frameworks.md) · [Production Evals and Observability](ai-eng-prod-evals.md)
- **Dedicated Infrastructure Hubs**: [Enterprise AI Platforms](enterprise-ai-platforms.md) · [MLOps](mlops.md) · [Neoclouds and GPU AI Clouds](neoclouds.md) · [Kubernetes](kubernetes.md)

## Cloud AI Control Planes: AWS vs GCP vs Azure

| Cloud Platform | Posting Share (2026) | Managed AI Control Plane | Kubernetes Hybrid Execution |
| :--- | :--- | :--- | :--- |
| **[Amazon Web Services (AWS)](https://aws.amazon.com/bedrock)** | **27.2%** | **Amazon Bedrock** + **Bedrock AgentCore** (microVM agent runtime) | **Amazon EKS** + **SageMaker HyperPod** + **[AWS Strands](https://github.com/strands-agents/harness-sdk)** |
| **[Google Cloud Platform (GCP)](https://cloud.google.com/vertex-ai)** | **16.6%** | **Vertex AI Model Garden** + **Vertex AI Agent Builder** | **GKE** + **`llm-d`** + **[Google ADK](https://github.com/google/adk-python)** |
| **[Microsoft Azure](https://ai.azure.com)** | **15.9%** | **Azure AI Foundry** + **Foundry Agent Service** + **Entra Agent ID** | **AKS** + **[KAITO](https://github.com/kaito-project/kaito)** + **[Microsoft Agent Framework](https://github.com/microsoft/agent-framework)** |

See [Enterprise AI Platforms: Cloud AI Control Planes vs Kubernetes](enterprise-ai-platforms.md) for the full 7-dimension architectural matrix and TCO decision framework.

## Docker Best Practices for AI Workloads

Containerizing AI services (`11.5%`) requires balancing image size, security, and GPU compatibility:

- **Multi-Stage Builds and Lockfiles**: Using `uv` or Poetry lockfiles in slim Python base images (`python:3.12-slim`) for CPU-bound agent/API services keeps container images small and CVE-free.
- **Weight Decoupling**: Never bake multi-gigabyte model weights into application Docker images; mount weights from object storage (`S3`/`GCS`/`OCI` volumes) or shared NVMe cache at startup.
- **Non-Root and Supply-Chain Hardening**: Minimal distroless/Chainguard images and container image signing (`cosign`).

## Kubernetes Inference Serving and Gateway Routing

When unit economics, privacy, or air-gapped sovereignty require self-hosted models on **Kubernetes (`14.9%`)**, AI Engineers deploy:

- **High-Throughput Inference Engines**: **[vLLM](https://github.com/vllm-project/vllm)** (PagedAttention, continuous batching) and **[SGLang](https://github.com/sgl-project/sglang)** (RadixAttention KV-cache reuse).
- **Distributed Serving and Routing**: **[llm-d](https://github.com/llm-d/llm-d)** (disaggregated prefill/decode), **[KServe](https://github.com/kserve/kserve)**, and **[Kubernetes Gateway API Inference Extension](https://github.com/kubernetes-sigs/gateway-api-inference-extension)** for KV-cache-aware load balancing.
- **Unified Model Proxy**: **[LiteLLM](https://github.com/BerriAI/litellm)** providing a single OpenAI-compatible gateway across OpenAI, Anthropic, Gemini, Bedrock, Azure, and internal vLLM pods with per-team budgets.

## Curated References and Deployment Guides

- **(2026)** [vLLM Official Documentation](https://docs.vllm.ai) 🌟 - High-throughput, memory-efficient LLM inference and serving engine for Kubernetes and GPU clusters.
- **(2026)** [LiteLLM Proxy Documentation](https://docs.litellm.ai) 🌟 - Unified OpenAI-compatible AI gateway supporting 100+ providers, budget limits, and fallbacks.
- **(2026)** [Kubernetes Gateway API Inference Extension](https://gateway-api-inference-extension.sigs.k8s.io) 🌟 - Official Kubernetes SIGs standard for LLM-aware routing, LoRA adapter selection, and KV-cache load balancing.
- **(2026)** [Docker GenAI and LLM Guides](https://www.docker.com/solutions/docker-for-ai) 🌟 - Official Docker patterns for containerizing LLM stacks, local Model Runner workflows, and Compose agent templates.
- **(2026)** [KAITO: Kubernetes AI Toolchain Operator](https://github.com/kaito-project/kaito) 🌟 - CNCF Sandbox operator automating GPU node provisioning and open-weight LLM inference on Kubernetes.
- **(2026)** [AI on EKS Blueprints](https://github.com/awslabs/ai-on-eks) 🌟 - Official AWS Labs Terraform/Helm blueprints for vLLM, Ray, KServe, and GPU inference on Amazon EKS.
