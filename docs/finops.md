# Cloud FinOps. Collaborative, Real-Time Cloud Financial Management (CFM)

1. [Introduction](#introduction)
2. [Compute Cost Calculator](#compute-cost-calculator)
3. [AWS Cost Optimizations](#aws-cost-optimizations)
4. [Azure Cost Governance](#azure-cost-governance)
5. [Kubernetes Cost Optimization](#kubernetes-cost-optimization)
6. [Licence Managers](#licence-managers)
7. [EKS](#eks)
8. [Books](#books)
9. [Kubernetes Governance and Cost Management for the Cloud-Native Enterprise](#kubernetes-governance-and-cost-management-for-the-cloud-native-enterprise)
    1. [Replex](#replex)
10. [Cost Optimization Tools](#cost-optimization-tools)
11. [Tweets](#tweets)

## Introduction

Scaling cloud financial management across multi-cloud, Kubernetes, and AI/GPU estates requires a clear boundary between **centralized billing governance and rate commitments** and **automated engineering enablement**. Grounded in the [FinOps Foundation Framework](https://www.finops.org/framework/) and the open [FOCUS Billing Specification](https://focus.finops.org/), explicitly separating **Core FinOps Governance** from **FinOps Platform Enablement** ensures Finance and the FinOps CoE govern commitments and budgets while Platform Engineering automates real-time cost attribution, elastic scaling, and shift-left PR cost checks.

**Core FinOps Governance (Taxonomy, Policy and Commitments)** — Establishes the financial taxonomy, rate optimization strategy, and executive visibility governing the entire cloud estate:

- **Open Billing and Taxonomy**: Standardized multi-cloud schemas via [FOCUS](https://focus.finops.org/), mandatory cost-allocation tagging, and enterprise account/namespace hierarchies.
- **Rate Optimization**: Centralized commitment portfolios covering [AWS Savings Plans](https://docs.aws.amazon.com/savingsplans/latest/userguide/what-is-savings-plans.html), Reserved Instances, and [Google Cloud Committed Use Discounts (CUDs)](https://cloud.google.com/docs/cuds).
- **Budgets, Anomalies and Chargeback**: Automated budget thresholds, real-time anomaly alerts, and showback/chargeback alignment across business units.
- **AI and GPU Economics**: GPU quota ceilings, token unit-cost benchmarks, and multi-cloud inference/training spend transparency.

**FinOps Platform Enablement (Allocation, Autoscaling and Shift-Left)** — Delivers real-time cost visibility, automated Kubernetes rightsizing, and CI/CD guardrails directly inside engineering workflows:

- **Kubernetes Cost Allocation**: Namespace, label, and pod-level attribution using CNCF [OpenCost](https://www.opencost.io/docs/) and [Kubecost](https://www.kubecost.com/).
- **Cloud-Native FinOps Hubs**: [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html), [Microsoft FinOps Framework](https://learn.microsoft.com/en-us/cloud-computing/finops/framework/finops-framework) and [FinOps Toolkit](https://learn.microsoft.com/en-us/cloud-computing/finops/toolkit/finops-toolkit-overview), [Google Cloud FinOps Hub](https://cloud.google.com/billing/docs/how-to/finops-hub), and [OCI Cost Analysis](https://docs.oracle.com/en-us/iaas/Content/Billing/Concepts/costanalysisoverview.htm).
- **Elastic Compute and Rightsizing**: Automated node provisioning and pod scaling via [Karpenter](https://karpenter.sh/docs/), [Horizontal Pod Autoscaler (HPA)](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/), [Vertical Pod Autoscaler (VPA)](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler), and [KEDA](https://keda.sh/docs/latest/).
- **Shift-Left CI/CD Controls**: Pull-request cost estimation with [Infracost](https://www.infracost.io/docs/) and policy-as-code cost guardrails via [OPA](https://www.openpolicyagent.org/docslatest/) and [Kyverno](https://kyverno.io/docs/introduction/).

**Engineering and Product Workloads (Unit-Cost Ownership)** — SaaS/API teams, data and analytics teams, and AI/GPU engineering teams owning unit-economics KPIs (cost per request, per tenant, or per 1M LLM tokens). Because billing normalization, commitment coverage, and automated rightsizing are handled by the Core and Platform layers, engineering teams can optimize architecture efficiency continuously without manual spreadsheet reconciliation.

Ultimately, enterprise FinOps is not merely cost cutting—it is the executable operating model that connects cloud engineering decisions directly to business unit economics.

| Dimension | Core FinOps Governance | FinOps Platform Enablement | Product and Eng Workloads |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern rates and budgets | Enable visibility and automation | Optimize unit economics |
| **Core Scope** | FOCUS spec, tagging, Savings Plans/CUDs, chargeback, AI quotas | OpenCost/Kubecost, Cloud FinOps Hubs, Karpenter/HPA/VPA, Infracost | SaaS/API efficiency, data pipelines, LLM/GPU unit cost |
| **Ownership** | FinOps CoE and Finance | Platform Engineering | Application and Product Teams |
| **Change Cadence** | Monthly / quarterly reviews | Continuous tooling releases | Daily PR and runtime tuning |
| **Consumers** | Executives, Finance, and BUs | Engineering and SRE teams | Business stakeholders |

<center markdown="1">

[![Enterprise Cloud FinOps Architecture by Nubenetes comparing Core FinOps Governance, FinOps Platform Enablement, and Product Workloads](images/nubenetes_finops_core_vs_platform.svg)](https://www.finops.org/framework/)

</center>

- [FinOps Foundation: FinOps.org](https://www.finops.org) Collaborative, Real-Time Cloud Financial Management
- [medium: DevOps, NoOps, and Now FinOps?](https://medium.com/better-programming/devops-noops-finops-64e0df91bcb8) Why do we need an accountant in IT?
- [padok.fr: FinOps, or the Culture of Cloud Cost Optimization](https://www.theodo.com/en-fr/blog/what-is-finops-and-what-are-its-best-practices)
- [slideshare: FinOps: A Culture Transformation to Bring DevOps, Finance and the Business Together - AWS Summit Sydney](https://www.slideshare.net/AmazonWebServices/finops-a-culture-transformation-to-bring-devops-finance-and-the-business-together-sponsored-by-cloudability-aws-summit-sydney)
- [aws.amazon.com: Introducing FinOps—Excuse Me, DevSecFinBizOps](https://aws.amazon.com/es/blogs/enterprise-strategy/introducing-finops-excuse-me-devsecfinbizops)
- [devops.com: FinOps Foundation to Help Rein in Cloud Costs](https://devops.com/finops-foundation-to-help-rein-in-cloud-costs)
- [infoq.com: Why Every DevOps Team Needs A FinOps Lead](https://www.infoq.com/articles/every-devops-team-needs-finops-lead)
- [cncf.io: FinOps for Kubernetes: Insufficient – or nonexistent – Kubernetes cost monitoring is causing overspend](https://www.cncf.io/blog/2021/06/29/finops-for-kubernetes-insufficient-or-nonexistent-kubernetes-cost-monitoring-is-causing-overspend)
- [loft.sh: The Cost of Managed Kubernetes - A Comparison 🌟](https://www.vcluster.com/blog/the-cost-of-managed-kubernetes-a-comparison)
- [thenewstack.io: 4 Reasons Your Cloud Operations Need a FinOps Team](https://thenewstack.io/4-reasons-your-cloud-operations-need-a-finops-team)
- [faun.pub: FinOps – introduction, origins and next steps](https://faun.pub/finops-introduction-origins-and-next-steps-bcdaa8b82417?gi=a308c8ddacb6) Financial Operations (FinOps) is a culture that will help you creating cost awareness in your organisation!
- [cloud.google.com: 5 key metrics to measure Cloud FinOps impact in your organization in 2022 and beyond](https://cloud.google.com/blog/topics/cloud-first/key-metrics-to-measure-impact-of-cloud-finops)
- [thenewstack.io: Cloud Cost Management for DevOps](https://thenewstack.io/cloud-cost-management-for-devops)
- [zdnet.com: As cloud costs spiral upward, enterprises turn to a thing called FinOps](https://www.zdnet.com/article/as-cloud-costs-spiral-upward-enterprises-turn-to-a-thing-called-finops) Organizations waste 32% of cloud spend, up from 30% a year ago. 'More and more users are swimming in the FinOps side of the pool, even if they may not know it - or call it FinOps yet.'
- [thenewstack.io: Tricks for Cloud Cost Optimization | Pavan Belagatti](https://thenewstack.io/tricks-for-cloud-cost-optimization)
- [venturebeat.com: Cloud costs are unmanageable: It’s time we standardize billing](https://venturebeat.com/datadecisionmakers/cloud-costs-are-unmanageable-its-time-we-standardize-billing)
- [medium.com/@pratzy99: Adoption of FinOps for Kubernetes Cost Optimization 🌟](https://medium.com/@pratzy99/adoption-of-finops-for-kubernetes-cost-optimization-6263bc7b3f57)
- AWS Tip 💛 Avoid billing surprises:
    - Avoid billing surprises 💸
    - 𝗿𝗲𝘃𝗶𝗲𝘄 𝗰𝗼𝘀𝘁𝘀 (bi-)weekly
    - get familiar with 𝗔𝗪𝗦 𝗖𝗼𝘀𝘁 𝗲𝘅𝗽𝗹𝗼𝗿𝗲𝗿
    - set up 𝗯𝗶𝗹𝗹𝗶𝗻𝗴 𝗮𝗹𝗲𝗿𝘁𝘀
    - understand your cost 𝘀𝘁𝗿𝘂𝗰𝘁𝘂𝗿𝗲: which services contribute significantly to your costs?
- [hystax.com: The difference between cloud cost management and FinOps](https://hystax.com/the-difference-between-cloud-cost-management-and-finops)
- [infoworld.com: Are we experiencing cloudflation?](https://www.infoworld.com/article/2336761/are-we-experiencing-cloudflation.html) The sticker shock of cloud computing bills has many in the C-suite looking for answers. A solid finops program can close the budget holes and pay for itself.
- [edgebricks.com: Why Public Clouds Get So Expensive Over Time 🌟](https://edgebricks.com/why-public-clouds-get-so-expensive-over-time)
- [aws.amazon.com: Four Principles of Cloud Financial Management Small and Medium Business Owners Need to Know](https://aws.amazon.com/smart-business/resources-for-smb/cloud-financial-management)
- [logz.io: FinOps Observability: Monitoring Kubernetes Cost](https://logz.io/blog/finops-observability-monitoring-kubernetes-cost)
- [medium.com/adeo-tech: How to save money fast with Kubernetes — Do FinOps](https://medium.com/adeo-tech/how-to-save-money-fast-with-kubernetes-do-finops-3a9cafc9beba) how to reduce your cloud bill and some tips on cloud infrastructure optimization
- [infoworld.com: Kubernetes cost management for the real world](https://www.infoworld.com/article/2338428/kubernetes-cost-management-for-the-real-world.html) How much will Kubernetes cost to run? That question has become much easier to answer for Azure Kubernetes Service, thanks to OpenCost integration.
- [infoworld.com: When finops costs you more in the end](https://www.infoworld.com/article/2338012/when-finops-costs-you-more-in-the-end.html) Cloud finops can save you tons of money on cloud spending and return more value to the business. Unfortunately, mistakes are costing companies big time.
- [infoworld.com: Kubernetes costs less, but less than what?](https://www.infoworld.com/article/2338474/kubernetes-costs-less-but-less-than-what.html) Sure, compared to traditional IT, Kubernetes is great, but not much will beat public cloud in the long run.
- [bitsand.cloud: Slashing Data Transfer Costs in AWS by 99%](https://www.bitsand.cloud/posts/slashing-data-transfer-costs)

## Compute Cost Calculator

- https://compute-cost.com 🌟
- This tool finds the lowest price of compute resources from different services (currently just in AWS). To balance simplicity and utility, only the most common features are available as filters.
- "As an AWS user, I often want to know the cheapest options for compute resources given some project-specific criteria. So, I made a tool to show me that data in a way that is useful to me. Maybe it will be useful to you" @ericwastl
- [GPU Price Index: observed GPU cloud prices across providers](https://gpu-cloud-prices.pages.dev) - Free, independent price finder for GPU instances on AWS, Azure, OVHcloud, Scaleway, Verda (DataCrunch) and other GPU clouds: about 3,900 on-demand and Spot offers for 138 GPU models in 143 regions, normalized to USD per GPU-hour. Every price links to its source page and shows when it was observed. Data refreshes about every 15 minutes and is published as JSON exports, an RSS feed and a daily CC-BY-4.0 dataset on Hugging Face. Useful for picking a provider and region before sizing a GPU node pool for training or inference.

## AWS Cost Optimizations
  - [Cloudburn: An Open-Source Policy Engine for AWS Spending](https://github.com/towardsthecloud/cloudburn) - *(Related to aws topic)*

- [medium.com/@tarunbehal02: AWS Cost Optimizations : My Learnings](https://medium.com/@tarunbehal02/aws-cost-optimizations-my-learnings-fcdc14da1f58)
- [aws.amazon.com/blogs/architecture: Overview of Data Transfer Costs for Common Architectures](https://aws.amazon.com/blogs/architecture/overview-of-data-transfer-costs-for-common-architectures)

## Azure Cost Governance
  - [Which Azure Network is Cheaper?](https://blog.cloudtrooper.net/2026/01/16/which-azure-network-is-cheaper) - *(Related to azure topic)*
  - [Building a FinOps-Ready Azure Landing Zone: Infrastructure Foundations for Cost Optimization](https://techcommunity.microsoft.com/blog/AzureInfrastructureBlog/building-a-finops-ready-azure-landing-zone-infrastructure-foundations-for-cost-o/4411706) 🌟 - This blog post explores how to design and automate a FinOps-ready Azure Landing Zone by embedding cost governance, tagging, and budgets from the initial setup using infrastructure-as-code and Azure-native services. It details core infrastructure components for FinOps enablement, including management groups, subscriptions, resource tags, budgets, alerts, Azure Policy, and Log Analytics. The post also provides a walkthrough of automating FinOps controls with PowerShell and ARM templates.
  - [Learn to Manage Investments and Cost Efficiency of Azure and AI Workloads](https://techcommunity.microsoft.com/blog/finopsblog/learn-to-manage-investments-and-cost-efficiency-of-azure-and-ai-workloads/4396862) 🌟 - This blog post from the Microsoft Community Hub's FinOps Blog introduces a new self-paced training plan on Microsoft Learn, 'Manage Azure and AI investments for Cost Efficiency.' It aims to equip teams with the skills to manage cloud spending, build financial best practices into AI and cloud computing, and foster a culture of cost efficiency. The post highlights how Azure savings plans and FinOps principles can lead to significant cost savings, using The Carlsberg Group as a case study.
  - [Azure Functions Cost Considerations and Optimization](https://build5nines.com/azure-functions-cost-considerations-and-optimization) - *(Related to serverless topic)*
  - [A Guide to Azure Data Transfer Pricing](https://techcommunity.microsoft.com/blog/AzureNetworkingBlog/a-guide-to-azure-data-transfer-pricing/4374538) - *(Related to azure topic)*

- [==github.com/dolevshor/azure-finops-guide: The Azure FinOps Guide== 🌟](https://github.com/dolevshor/azure-finops-guide) Centralizes Azure FinOps information and tools to enabling a better understanding and optimization of cloud costs
- [info.microsoft.com: The Road to Azure Cost Governance](https://info.microsoft.com/ww-landing-the-road-to-azure-cost-governance-e-book.html) Learn how to gain full control of your Azure costs by creating a continuous cost governance and optimization process. This comprehensive Packt e-book covers essential topics like cloud cost management and sustainable modeling of cloud expenses.
- [==github.com/mivano/azure-cost-cli==](https://github.com/mivano/azure-cost-cli) CLI tool to perform cost analysis on your Azure subscription
    - [github.com/mivano/azure-cost-cli: Cost by tag](https://github.com/mivano/azure-cost-cli)
- [==techcommunity.microsoft.com: Azure Savings Dashboard== 🌟](https://techcommunity.microsoft.com/blog/coreinfrastructureandsecurityblog/azure-savings-dashboard/3816131)
- [https://learn.microsoft.com: View Kubernetes costs (AKS)](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/view-kubernetes-costs)
- [techcommunity.microsoft.com: Azure Pricing: How to navigate Azure pricing options and resources 🌟](https://techcommunity.microsoft.com/blog/azuregovernanceandmanagementblog/azure-pricing-how-to-navigate-azure-pricing-options-and-resources/4166276)
- [techcommunity.microsoft.com: Azure Pricing: How to estimate Azure project costs 🌟](https://techcommunity.microsoft.com/blog/azuregovernanceandmanagementblog/azure-pricing-how-to-estimate-azure-project-costs/4166297)
- [techcommunity.microsoft.com: Identify your savings potential in Azure 🌟](https://techcommunity.microsoft.com/blog/finopsblog/identify-your-savings-potential-in-azure/4131194)

## Kubernetes Cost Optimization

- [medium.com/armory: Continuous Cost Optimization for Kubernetes](https://medium.com/armory/continuous-cost-optimization-for-kubernetes-4361045f0215)
- [==learnk8s/xlskubectl==](https://github.com/learnk8s/xlskubectl) A spreadsheet to control your Kubernetes cluster. xlskubectl integrates Google Spreadsheet with Kubernetes. You can finally administer your cluster from the same spreadsheet that you use to track your expenses.
- [==medium.com/empathyco: Cloud FinOps — Part 4: Kubernetes Cost Report==](https://medium.com/empathyco/cloud-finops-part-4-kubernetes-cost-report-b4964be02dc3) how to build your own Kubernetes cost explorer dashboard using Prometheus and Grafana.
- [==medium.com/@danielepolencic: In Kubernetes, are there hidden costs to running many cluster nodes?==](https://medium.com/@danielepolencic/reserved-cpu-and-memory-in-kubernetes-nodes-65aee1946afd) Yes, since not all CPU and memory in your Kubernetes nodes can be used to run Pods.
- [medium.com/develeap: Cutting down Kubernetes Costs: Cast.ai vs. Karpenter](https://medium.com/develeap/cutting-down-kubernetes-costs-cast-ai-vs-karpenter-20f6788b4c67)
- [engineering.razorpay.com: The Culture of Cost Optimization — Reducing Kubernetes cost by $300,000](https://engineering.razorpay.com/the-culture-of-cost-optimization-reducing-kubernetes-cost-by-300-000-32611cdd19d9?gi=9d9ff792e945)
- [infoworld.com: 5 steps to bringing Kubernetes costs in line](https://www.infoworld.com/article/2338303/5-steps-to-bringing-kubernetes-costs-in-line.html)
- [medium.com/@suleimanabualrob: Kubernetes cost optimisation](https://medium.com/@suleimanabualrob/kubernetes-cost-optimisation-9e81b76814f6) you'll discuss resource over-provisioning in Kubernetes and learn some tips to improve utilisation to save money and have a well-architected workload
- [thenewstack.io: Grafana Wants to Help You Avoid Getting Dinged by Kubernetes Costs](https://thenewstack.io/grafana-wants-to-help-you-avoid-getting-dinged-by-kubernetes-costs) Grafana introduces new infrastructure and cost monitoring capabilities in Grafana Cloud.
  - **(2026)** [OpenCost v1.121.5](https://github.com/opencost/opencost/releases/tag/v1.121.5) 🌟 - Latest stable CNCF OpenCost release remedying CVE-2025-30204 by updating golang-jwt/jwt/v4 to v4.5.2.
  - **(2026)** [OpenCost Collector Source Module v1.121.5](https://github.com/opencost/opencost/releases/tag/modules%2Fcollector-source%2Fv1.121.5) 🌟 - Go submodule release for OpenCost's lightweight Collector Datasource enabling Promless Kubernetes cost monitoring.
  - **(2026)** [OpenCost Core Module v1.121.5](https://github.com/opencost/opencost/releases/tag/core%2Fv1.121.5) 🌟 - Go module release for OpenCost's core cost-model, allocation, and cloud billing abstractions.
  - **(2026)** [OpenCost v1.121.4 Release](https://github.com/opencost/opencost/releases/tag/v1.121.4) 🌟 - CNCF Incubating Kubernetes and multi-cloud cost allocation and FinOps monitoring release.
  - **(2026)** [OpenCost Prometheus Source Module v1.121.4](https://github.com/opencost/opencost/releases/tag/modules%2Fprometheus-source%2Fv1.121.4) 🌟 - Decoupled Go module providing Prometheus metric ingestion and query abstractions for OpenCost.
  - **(2026)** [OpenCost Public Pricing Module v1.0.10 (CVE-2026-111943 Fix)](https://github.com/opencost/opencost/releases/tag/modules%2Fpricing%2Fpublic%2Fv1.0.10) 🌟 - OpenCost public cloud pricing Go module updated to Go 1.26.10 to remediate CVE-2026-111943.
  - **(2026)** [OpenCost Core Go Module v1.121.4](https://github.com/opencost/opencost/releases/tag/core%2Fv1.121.4) 🌟 - Foundational Go domain models and cost-allocation calculation primitives for OpenCost v1.121.4.

## Licence Managers

- [marketplace.atlassian.com:  License Manager - Easily track your software licenses](https://marketplace.atlassian.com/apps/1227641/license-manager-domain-and-ssl-cert-expiration-monitoring) Unified view of software usage, SaaS, cloud resources, domains, SSL certificates info across the enterprise from one place in Jira.

<center markdown="1">

[![Microsoft On-Premises Volume-Discount Removal (March 1, 2027), Strategic FinOps Response and Cloud TCO Reality Check by Nubenetes](/images/nubenetes_microsoft_volume_licensing_removal_2027_finops_tco.svg)](/images/nubenetes_microsoft_volume_licensing_removal_2027_finops_tco.svg)

</center>

> **Architectural Blueprint — Microsoft Volume-Licensing Removal (March 1, 2027) and Strategic FinOps Response ([V2 Deep Dive: 3-Wave Timeline, 5 Actions and Cloud TCO Reality Check](/finops/#architectural-blueprint-microsoft-volume-licensing-removal-march-1-2027-strategic-finops-response-and-cloud-tco-reality-check))**: Following the **Nov 1, 2025** Online Services volume-tier removal and **Jul 1, 2026** Microsoft 365 price updates, Microsoft announced on **Dec 4, 2026** that effective **March 1, 2027** it will eliminate `Levels B–D` volume pricing for on-premises software across **[EA / SCE](https://www.microsoft.com/en-us/licensing/licensing-programs/enterprise)**, MPSA, Select Plus, and **[Open Value / OVS](https://www.microsoft.com/en-us/licensing/licensing-programs/open-license)** (**Gartner est.: `+18% to +61%`**, active contracts protected until renewal, **[CSP](https://learn.microsoft.com/en-us/partner-center/enroll/csp-overview)** excluded). Audit renewal dates, evaluate validated pre-March 2027 purchases (no shelfware), benchmark `CSP` vs. `EA` + **[Azure Hybrid Benefit](https://azure.microsoft.com/en-us/pricing/hybrid-benefit/)**, recalculate 3–5 yr EUR (`€`) TCO under **[FOCUS](https://focus.finops.org/)** / **[FinOps Licensing and SaaS](https://www.finops.org/framework/capabilities/licensing-saas/)** (remembering blind cloud lift-and-shift rarely cuts cost), and reduce lock-in with Linux, Kubernetes, `.NET` on Linux, and **[PostgreSQL](https://www.postgresql.org/docs/)** / **[CloudNativePG](https://cloudnative-pg.io/documentation/current/)**. Monitor official updates at **[Microsoft Licensing News](https://www.microsoft.com/en-us/licensing/news)**.

<center markdown="1">

[![Azure February 1, 2027 Price Changes — Legacy VMs, 7-Region Hikes, Reservation Exchange Rules and 6-Step FinOps Checklist by Nubenetes](/images/nubenetes_azure_feb_2027_price_changes_vm_regions_reservations.svg)](/images/nubenetes_azure_feb_2027_price_changes_vm_regions_reservations.svg)

</center>

> **Architectural Blueprint — Azure February 1, 2027 Price Changes ([V2 Deep Dive: KQL Audit Queries and 6-Step Checklist](/finops/#architectural-blueprint-azure-february-1-2027-price-changes-legacy-vm-increases-7-region-hikes-reservation-exchange-limits-and-6-step-finops-checklist) · [Reservation Exchange Policy](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations) · [Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices))**: Summarizes three converging **Feb 1, 2027** Azure shifts (`Service Health JGW1-KG0`): **`~+25%`** reported worldwide increase on retiring legacy VM series (check `28 GiB` temp disk before resizing `DS3 v2 → D4s/D4ds v5`), **`+8%–17%`** uplift across **7 regions** (North Europe `+17%`, France `+11%`, West Europe/Norway `+9%`, Southeast Asia `+8%`; `Dsv7`/`Esv7` and retiring VMs excluded), and tighter Reservation exchange rules (multi-exchanges open through **Jan 31, 2027**; **1 final exchange** for pre-Feb 1; **0** for new purchases and `auto-renew` renewals).

## EKS

- [dev.to: FinOps EKS: 10 tips to reduce the bill up to 90% on AWS managed Kubernetes clusters](https://dev.to/zenika/eks-10-tips-to-reduce-the-bill-up-to-90-on-aws-managed-kubernetes-clusters-epe)
- [aws.amazon.com: Understanding and Cost Optimizing Amazon EKS Control Plane Logs](https://aws.amazon.com/blogs/containers/understanding-and-cost-optimizing-amazon-eks-control-plane-logs) This post describes different EKS log types and ways to optimize costs. Understanding the levers available for consuming logs not only helps you in optimizing costs but also allows you to focus on the root causes analysis and attribution.
- [oreonit.com: Extended Support Cost Calculator for EKS, GKE and AKS](https://www.oreonit.com/extended-support-cost-calculator-for-eks-gke-aks/) Calculates the extra control-plane cost of clusters left on a Kubernetes version past standard support, with end-of-support dates per version.

## Books

## Kubernetes Governance and Cost Management for the Cloud-Native Enterprise
  - [ServerlessHorrors: A Web Compiling Nightmares in the Serverless World](https://revistacloud.com/serverlesshorrors-la-web-que-recoge-las-peores-pesadillas-del-mundo-serverless) - *(Related to serverless topic)*

- [medium.com/compass-true-north: Halving Kubernetes Compute Costs With Vertical Pod Autoscaler](https://medium.com/compass-true-north/halving-kubernetes-compute-costs-with-vertical-pod-autoscaler-df658c043301) you'll learn how the team at Compass managed to reduce the need for over 50 per cent of the total nodes in each cluster (halving their compute costs) by using the vertical pod autoscaler

### Replex

- [replex.io](https://www.splunk.com/en_us/appdynamics-joins-splunk.html?301=appdynamics)

## Cost Optimization Tools
  - [Scale with Confidence Using Terraform: Better Cost Visibility, Stronger Governance, and Less Operational Overhead](https://t.co/y414rbxM7l) - *(Related to terraform topic)*
  - [InfraCost + Terraform PRs: Making Cost Awareness Effortless](https://www.linkedin.com/pulse/infracost-terraform-prs-making-cost-awareness-martin-jackson-a6sge) - *(Related to terraform topic)*
  - [OpenOps: No-Code FinOps Automation Platform with AI](https://github.com/openops-cloud/openops) - OpenOps is a no-code platform designed for FinOps automation, integrating AI capabilities to manage cloud costs and operations efficiently. It aims to simplify financial operations in cloud environments.

- [CAST AI](https://cast.ai) cuts your cloud bill automatically so engineers can focus on building a better product
- [cremich/cdk-bill-bot: Welcome to Bill - the cost optimization bot](https://github.com/cremich/cdk-bill-bot) The serverless cost optimization bot. Bill enables AWS customers to proactively monitor their infrastructure costs and identify unforeseen expenses in a timely manner. Bill wants to prevent AWS customers from receiving bad surprises in their monthly bill. Therefore he addresses two primary problem areas:
    - Cost history is not monitored on a regular basis
    - Basic cost optimization best practices are not setup
- [thenewstack.io: Finout Gets a Handle on Kubernetes Costs](https://thenewstack.io/finout-gets-a-handle-on-kubernetes-costs) Finout has expanded its cost analysis platform for enterprise software to Kubernetes, providing a way to understand the costs of running the open source orchestration tool.
  - **(2026)** [Infracost v0.10.52 Security Patch Release (CVE-2026-144570)](https://github.com/infracost/infracost/releases/tag/v0.10.52) 🌟 - Mandatory security release of Infracost remediating CVE-2026-144570, an app-mode path traversal vulnerability via Terraform variable files and local module sources.

## Tweets

??? note "Click to expand!"

	<center markdown="1">

	<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Q: What is FinOps Architect job in Cloud?<br>This has got very popular on Public cloud to manage companies - Cloud Financial Management. <br><br>Here&#39;s how you can be a Cloud FinOps Consultant<br>🧵1/?<br>1. Learn architecture well</p>&mdash; Satyen Kumar (@SatyenKumar) <a href="https://twitter.com/SatyenKumar/status/1498705725874483205?ref_src=twsrc%5Etfw">March 1, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

	<blockquote class="twitter-tweet"><p lang="en" dir="ltr">🏗 AWS Tip 💛<br><br>Avoid billing surprises 💸<br><br>• 𝗿𝗲𝘃𝗶𝗲𝘄 𝗰𝗼𝘀𝘁𝘀 (bi-)weekly<br>• get familiar with 𝗔𝗪𝗦 𝗖𝗼𝘀𝘁 𝗲𝘅𝗽𝗹𝗼𝗿𝗲𝗿<br>• set up 𝗯𝗶𝗹𝗹𝗶𝗻𝗴 𝗮𝗹𝗲𝗿𝘁𝘀<br>• understand your cost 𝘀𝘁𝗿𝘂𝗰𝘁𝘂𝗿𝗲: which services contribute significantly to your costs?</p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1551934589945450501?ref_src=twsrc%5Etfw">July 26, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

    <blockquote class="twitter-tweet"><p lang="en" dir="ltr">In Kubernetes, are there hidden costs to running many cluster nodes?<br><br>Let me explain… (spoiler: yes) <a href="https://t.co/ErYdu8JR5E">pic.twitter.com/ErYdu8JR5E</a></p>&mdash; Daniele Polencic (@danielepolencic) <a href="https://twitter.com/danielepolencic/status/1584893971544915968?ref_src=twsrc%5Etfw">October 25, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

    </center>

## Articles
  - **(2026)** [What building an AI-native finance function taught me](https://openai.com/index/building-an-ai-native-finance-function) 🌟 - OpenAI CFO Sarah Friar shares five lessons for building an AI-native finance function, from automated forecasting to stronger controls.
  - **(2026)** [A scorecard for the AI age](https://openai.com/index/a-scorecard-for-the-ai-age) 🌟 - A new FinOps framework proposing 'Useful Intelligence per Dollar' to evaluate the true enterprise ROI of AI models.
  - **(2026)** [How to manage AI investments in the agentic era](https://openai.com/index/managing-ai-investments-in-agentic-era) 🌟 - Strategic guidance on managing ROI, infrastructure, and deployment costs for agentic AI solutions in enterprise environments.
  - **(2026)** [How to connect AI usage to business value](https://openai.com/index/how-to-connect-ai-usage-to-business-value) 🌟 - A strategic guide to utilizing ChatGPT Work and Codex analytics to track AI adoption ROI and business outcomes.
  - **(2026)** [Developers want more efficient software. Here’s what over 1,000 GitHub users told us they need.](https://blog.github.com/news-insights/research/developers-want-more-efficient-software-heres-what-over-1000-github-users-told-us-they-need) 🌟 - New research from GitHub and Yale Program on Climate Change Communication finds strong demand for guidance that can help developers reduce wasted compute.
  - **(2026)** [GPU Management: Why Idle GPUs Are the New Grounded Aircraft](https://huggingface.co/blog/Dharma-AI/gpu-management) 🌟 - Explores why idle compute clusters waste significant capacity, arguing that specialization and strict orchestration must replace raw scale to solve modern bottleneck challenges.
  - **(2026)** [How to Size GPUs for AI Inference and TCO Without Overspending](https://developer.nvidia.com/blog/how-to-size-gpus-for-ai-inference-and-tco-without-overspending) 🌟 - Strategic guidance on properly sizing GPU allocations for AI inference workloads to optimize Total Cost of Ownership (TCO) and maximize throughput.
  - **(2026)** [When You Can't Cancel the GPU Reservations, Put Them to Work](https://www.finops.org/insights/put-ai-gpu-reservations-to-work) 🌟 - A FinOps Foundation practitioner case study on monetizing and scheduling idle CPU and memory on reserved GPU nodes for secondary internal workloads without distorting team billing.
  - **(2026)** [CoreWeave Tops NVIDIA Blackwell Inference Throughput, Cuts TCO Up to 65%](https://wf.coreweave.com/blog/coreweave-tops-nvidia-blackwell-inference-throughput-cuts-tco-up-to-65) 🌟 - Signal65 economic and throughput analysis of a 5,000-GPU NVIDIA Blackwell deployment comparing CoreWeave against traditional hyperscalers.

  - **(2026)** [Terraform Provider for Nscale v1.8.0](https://github.com/nscaledev/terraform-provider-nscale/releases/tag/v1.8.0) 🌟 - Official Terraform provider release v1.8.0 for Nscale, enabling automated management of European GPU instances, AI networking, and S3-compatible storage endpoints.

  - **(2026)** [Terraform Provider for Crusoe Cloud v1.9.1](https://github.com/crusoecloud/terraform-provider-crusoe/releases/tag/v1.9.1) 🌟 - Patch release v1.9.1 for the Crusoe Cloud Terraform provider, delivering bug fixes for GPU VM management and API communication reliability.

  - **(2026)** [Terraform Provider for Crusoe Cloud v1.9.0](https://github.com/crusoecloud/terraform-provider-crusoe/releases/tag/v1.9.0) 🌟 - Minor feature release v1.9.0 for the Crusoe Cloud Terraform provider, expanding resource schema coverage and Kubernetes integration support.

  - **(2026)** [Terraform Provider for Vultr v2.34.0](https://github.com/vultr/terraform-provider-vultr/releases/tag/v2.34.0) 🌟 - Official Terraform provider v2.34.0 for Vultr, introducing new VPN resources, bare metal server status attributes, and VPC-only Kubernetes node pool fixes.
  - **(2026)** [Introducing Spend Management: Spending limits and alerts for Cloudflare](https://blog.cloudflare.com/spend-management) 🌟 - Architecture of Cloudflare's opt-in spending caps for Workers and Durable Objects, powered by a two-stage streaming metering pipeline.
