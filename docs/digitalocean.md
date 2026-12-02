# Digital Ocean

1. [Introduction](#introduction)
2. [Digital Ocean Kubernetes (DOKS)](#digital-ocean-kubernetes-doks)
3. [Migrating to Digital Ocean with CloudPlex](#migrating-to-digital-ocean-with-cloudplex)
4. [Community Tools](#community-tools)
5. [App Platform. Digital Ocean PaaS](#app-platform-digital-ocean-paas)

## Introduction

Scaling production workloads on [DigitalOcean](https://docs.digitalocean.com/) requires a clear boundary between **team governance and VPC security** and **shared developer enablement**. While DigitalOcean emphasizes developer simplicity over heavyweight enterprise hierarchies, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Terraform workspaces, CI/CD pipelines, and operational teams. Isolating low-churn, security-critical networking and access IaC in the Core layer from faster-moving managed runtimes in the Platform layer minimizes blast radius and keeps product delivery fast.

**Core Foundation (Governance and Security Guardrails)** — Establishes the team-wide access boundaries, private networking perimeter, and cost controls under which every DigitalOcean Project operates:

- **Identity and Access**: [DigitalOcean Teams](https://docs.digitalocean.com/platform/teams/) with RBAC, SSO/SAML, and least-privilege scoped API tokens.
- **Core Networking**: [VPC Networks and VPC Peering](https://docs.digitalocean.com/products/networking/vpc/), [Cloud Firewalls](https://docs.digitalocean.com/products/networking/firewalls/), and [Reserved IPs](https://docs.digitalocean.com/products/networking/reserved-ips/).
- **Governance and Hierarchy**: [DigitalOcean Projects](https://docs.digitalocean.com/products/projects/), resource tagging, and team audit logs.
- **FinOps and Controls**: [Billing Alerts, Team Budgets, and Usage Insights](https://docs.digitalocean.com/platform/billing/).

**Platform Layer (Shared Capabilities and Enablement)** — Delivers reusable managed runtimes, data services, and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [DigitalOcean Kubernetes (DOKS)](https://docs.digitalocean.com/products/kubernetes/), [App Platform](https://docs.digitalocean.com/products/app-platform/), and [DigitalOcean Container Registry (DOCR)](https://docs.digitalocean.com/products/container-registry/).
- **Shared Operational Services**: [Monitoring and Alerts](https://docs.digitalocean.com/products/monitoring/), [Load Balancers](https://docs.digitalocean.com/products/networking/load-balancers/), and [Cloud DNS](https://docs.digitalocean.com/products/networking/dns/).
- **Data and AI Foundations**: [Managed Databases](https://docs.digitalocean.com/products/databases/), [Spaces Object Storage](https://docs.digitalocean.com/products/spaces/), [GPU Droplets](https://www.digitalocean.com/products/gpu-droplets), and [DigitalOcean AI Inference](https://docs.digitalocean.com/products/inference/).
- **Developer Enablement**: Infrastructure as Code via the [DigitalOcean Terraform Provider](https://docs.digitalocean.com/reference/terraform/) and automation via [`doctl` CLI](https://docs.digitalocean.com/reference/doctl/).

**Workload Projects (Business Application Delivery)** — Dedicated DigitalOcean Projects and isolated VPCs per business domain and environment (such as SaaS web apps, customer APIs, or AI/data services). Because team RBAC, Cloud Firewalls, and private VPC routing are inherited from the Core and Platform layers, product teams can ship continuously without re-implementing foundational infrastructure.

Ultimately, a DigitalOcean cloud foundation is not merely a collection of Droplets and clusters—it is the executable blueprint of a lightweight cloud operating model.

| Dimension | Core Foundation | Platform Layer | Workload Projects |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and isolate | Enable and standardize | Deliver business value |
| **Core Scope** | Teams RBAC, VPC, Cloud Firewalls, Projects, Billing | DOKS, App Platform, Managed DBs, Spaces, GPU/AI, Terraform | SaaS applications, customer APIs, and domain data |
| **Ownership** | Cloud Ops and Security | Platform Engineering | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all Projects | Workload Projects and engineering teams | End users and business stakeholders |

<center markdown="1">

[![DigitalOcean Cloud Foundation Architecture by Nubenetes comparing Core Foundation, Platform Layer, and Workload Projects](images/nubenetes_digitalocean_core_vs_platform.jpg)](https://docs.digitalocean.com/)

</center>

- [Digital Ocean](https://www.digitalocean.com)

## Digital Ocean Kubernetes (DOKS)

- [Digital Ocean Kubernetes (DOKS)](https://www.digitalocean.com/products/kubernetes)

## Migrating to Digital Ocean with CloudPlex

- [try.digitalocean.com/cloudplex](https://try.digitalocean.com/cloudplex) CloudPlex unlocks the freedom to migrate applications to the cloud of your choice. Avoid vendor lock-in and start taking advantage of DigitalOcean's simple Managed Kubernetes. 

## Community Tools
  - [How to run Deepseek R1 LLMs on GPU Droplets](https://www.digitalocean.com/community/tutorials/deepseek-r1-gpu-droplets) - *(Related to ai topic)*

- [Community Tools 🌟](https://www.digitalocean.com/community/tools)
- [NGINXConfig](https://www.digitalocean.com/community/tools/nginx) The easiest way to configure a performant, secure, and stable NGINX server.

## App Platform. Digital Ocean PaaS

- [App Platform](https://docs.digitalocean.com/products/app-platform)
- [theregister.com: DigitalOcean decides to head rivals off at the PaaS, floats App Platform to deploy, run code without juggling servers](https://www.theregister.com/off-prem/2020/10/07/digitalocean-decides-to-head-rivals-off-at-the-paas-floats-app-platform-to-deploy-run-code-without-juggling-servers/802967)
- [thenewstack.io: DigitalOcean App Platform Eases Kubernetes Deployments for Developers](https://thenewstack.io/digitalocean-app-platform-eases-kubernetes-deployments-for-developers)