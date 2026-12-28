# Google Cloud Platform

1. [Introduction](#introduction)
2. [Google Cloud](#google-cloud)
3. [Google Landing Zone](#google-landing-zone)
4. [Dev Library](#dev-library)
5. [GCP Samples (Boilerplates)](#gcp-samples-boilerplates)
6. [Managing Cluster Level Configuration](#managing-cluster-level-configuration)
7. [Google Cloud AppSheet](#google-cloud-appsheet)
8. [Cloud Spanner](#cloud-spanner)
9. [Serverless](#serverless)
10. [Anthos. Google's Hybrid And Multi-Cloud Platform](#anthos-googles-hybrid-and-multi-cloud-platform)
11. [Python](#python)
12. [Cloud Code](#cloud-code)
13. [Google Cloud Buildpacks](#google-cloud-buildpacks)
14. [Google Cloud Deploy](#google-cloud-deploy)
15. [Cloud SQL](#cloud-sql)
16. [Apigee](#apigee)
17. [Tools](#tools)
     1. [gcloud](#gcloud)
     2. [Google Sheets](#google-sheets)
18. [Videos](#videos)
19. [Images](#images)
20. [Tweets](#tweets)
21. [Vertex AI and Agent Builder](#vertex-ai-and-agent-builder)

## Introduction

> **Flagship GKE Reference Platform ([`nubenetes/jenkins-2026`](https://github.com/nubenetes/jenkins-2026)) — GCP CAF, 34 Keyless GitHub Actions IaC Workflows &amp; GKE vs. EKS vs. AKS:** Live-validated with **Claude Code Opus 4.8** and real GCP compute (**28 guides**, **41 infographics**, **97 live screenshots**): full `Day0 → Day1 → Day2 → Decom` automation with **Dataplane V2**, **WireGuard**, **Gateway API + Google IAP**, **4 interchangeable CI engines**, **Argo CD**, **Backstage v1.52**, and **OpenTelemetry across 4 Grafana backends**. Explore the **[GCP CAF &amp; GKE vs. EKS vs. AKS Blueprint](/GoogleCloudPlatform/#architectural-blueprint-full-lifecycle-gke-reference-platform-caf-github-actions-iac-and-gke-vs-eks-vs-aks)**.

<center markdown="1">

[![Full-Lifecycle GKE Platform: Google Cloud Architecture Framework (CAF), Keyless GitHub Actions IaC Lifecycle and Objective GKE vs. EKS vs. AKS Comparison by Nubenetes](/images/nubenetes_gke_caf_iac_lifecycle_vs_eks_aks.svg)](/images/nubenetes_gke_caf_iac_lifecycle_vs_eks_aks.svg)

</center>

- [cloud.google.com](https://cloud.google.com)
- [==console.cloud.google.com/products==](https://accounts.google.com/v3/signin/identifier?continue=https%3A%2F%2Fconsole.cloud.google.com%2Fproducts&dsh=S-837258255%3A1779033921742301&followup=https%3A%2F%2Fconsole.cloud.google.com%2Fproducts&osid=1&passive=1209600&service=cloudconsole&flowName=WebLiteSignIn&flowEntry=ServiceLogin&ifkv=AWa2PavdLijoZE8HgBUBXNoU1YfsOf-olUjJ8JfmhFG_0QoTjdDv1sVmFwi8Eo6EXbpyWStjzuTRaQ)
- [==googlecloudcheatsheet.withgoogle.com: Google Cloud Developer cheat sheet==](https://cloud.google.com/products)
- [cloud.google.com: DevOps](https://cloud.google.com/devops)
- [Cloud Developer Tools](https://cloud.google.com/products/tools)
- [Google Cloud Code](https://cloud.google.com/code)
- [Google Cloud Build](https://cloud.google.com/build)
- [medium.com/google-cloud/tagged/devops](https://medium.com/google-cloud/tagged/devops)
- [Platform comparisons](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison)
    - [AWS and GCP comparison](https://cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison)
    - [Mapping of AWS services to Google Cloud](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison)
- [whizlabs.com: Introduction To Google Cloud Platform](https://www.whizlabs.com/blog/google-cloud-platform)
- [cloud.google.com: Training more than 40 million new people on Google Cloud skills](https://cloud.google.com/blog/topics/training-certifications/google-cloud-to-train-more-than-40-million-with-cloud-skills)
- [==cloud.google.com: Microservices architecture on Google Cloud==](https://cloud.google.com/blog/topics/developers-practitioners/microservices-architecture-google-cloud)
- [cloud.google.com: How to get started with Google Cloud: Introducing our new learning hub and learning benefits for Innovators](https://cloud.google.com/blog/topics/training-certifications/new-learning-hub-and-benefits-for-google-cloud-innovators)

## Google Cloud

- [New Cloud Shell Editor: Get your first cloud-native app running in minutes](https://cloud.google.com/blog/products/application-development/introducing-cloud-shell-editor)
- [techradar.com: Google Cloud is making it easier for developers to smuggle ‘secrets’ in their code](https://www.techradar.com/news/google-cloud-is-making-it-easier-for-developers-to-smuggle-secrets-in-their-code) Google Cloud wants to make building secure applications simpler
- [venturebeat.com: Google Cloud announces Network Connectivity Center to simplify hybrid cloud management](https://venturebeat.com/2021/03/23/google-cloud-announces-network-connectivity-center-to-simplify-hybrid-cloud-management)
- [cloud.google.com: Demystifying Cloud Spanner multi-region configurations](https://cloud.google.com/blog/topics/developers-practitioners/demystifying-cloud-spanner-multi-region-configurations) Cloud Spanner remains unique as a managed relational database that scales across regions while maintaining strong consistency. How does the regional and multi-regional setup differ?
- [cloud.google.com: Compare AWS and Azure services to Google Cloud](https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison)
- [cloud.google.com: Secret Manager Best Practices](https://docs.cloud.google.com/secret-manager/docs/best-practices)
- [cloud.google.com: Choose the best way to use and authenticate service accounts on Google Cloud](https://cloud.google.com/blog/products/identity-security/how-to-authenticate-service-accounts-to-help-keep-applications-secure)
- [cloud.google.com: 5 cheat sheets to help you get started on your Google Cloud journey 🌟](https://cloud.google.com/blog/products/gcp/5-google-cloud-product-cheat-sheets-2021) Sometimes a picture is worth a thousand words, and that’s where these cheat sheets come in handy. Cloud Developer Advocate Priyanka Vergadia has built a number of guides that help developers visually navigate critical decisions, whether it’s determining the best way to move to the cloud, or deciding on the best storage options. Below are five of her top cheat sheets in one handy location.
- [thenewstack.io: Configuring the Google Cloud Platform for High Availability](https://thenewstack.io/configuring-for-high-availability-in-google-cloud-platform)
- [zdnet.com: Google Cloud rolls out new security tools as threat landscape heats up](https://www.zdnet.com/article/google-cloud-rolls-out-new-security-tools-as-threat-landscape-heats-up) New tools for the public sector will help agencies comply with President Joe Biden's cybersecurity executive order, while other tools give Google Cloud customers more automated security operations and access to Palo Alto Networks' threat detection technologies.
- [cloud.google.com: Consume services faster, privately and securely - Private Service Connect now in GA](https://cloud.google.com/blog/products/networking/private-service-connect-is-now-generally-available)
- [cloud.google.com: VPN network overview](https://docs.cloud.google.com/vpc/docs/vpc) Most VPC products in the public cloud take a regional approach. If you want to interconnect a bunch of regional VPCs later on, it's tricky. Not with googlecloud. A single VPC is global with automatic communication across regions.
- [kinsta.com: Top 7 Advantages of Choosing Google Cloud Hosting](https://kinsta.com/blog/cloud-platform-for-developers)
- [cloud.google.com: Monitor and troubleshoot your VMs in context for faster resolution](https://cloud.google.com/blog/products/operations/better-access-to-observability-data-for-virtual-machines)
- [infoq.com: Google Releases Its Certificate Authority Service into General Availability](https://www.infoq.com/news/2021/08/google-cloud-cas-ga)
- [cloud.google.com: Your Google Cloud database options, explained](https://cloud.google.com/blog/topics/developers-practitioners/your-google-cloud-database-options-explained)
- [cloud.google.com: A container story - Google Kubernetes Engine](https://cloud.google.com/blog/topics/developers-practitioners/container-story-google-kubernetes-engine)
- [cloud.google.com: Save money and time with automated VM management and suspend/resume](https://cloud.google.com/blog/products/compute/guide-to-cost-optimization-through-automated-vm-management)
- [cloud.google.com: Traffic Director explained!](https://cloud.google.com/blog/topics/developers-practitioners/traffic-director-explained)
- [cloud.google.com: How to transfer your data to Google Cloud](https://cloud.google.com/blog/topics/developers-practitioners/how-transfer-your-data-google-cloud)
- [cloud.google.com: Cloud DNS explained!](https://cloud.google.com/blog/topics/developers-practitioners/cloud-dns-explained)
- [cloud.google.com: Where should I run my stuff? Choosing a Google Cloud compute option](https://cloud.google.com/blog/topics/developers-practitioners/where-should-i-run-my-stuff-choosing-google-cloud-compute-option)
- [cloud.google.com: What is Cloud Load Balancing?](https://cloud.google.com/blog/topics/developers-practitioners/what-cloud-load-balancing)
- [cloud.google.com: Google Cloud Networking overview 🌟🌟](https://cloud.google.com/blog/topics/developers-practitioners/google-cloud-networking-overview)
- [cloud.google.com: Service orchestration on Google Cloud](https://cloud.google.com/blog/topics/developers-practitioners/service-orchestration-google-cloud)
- [cloud.google.com: The next big evolution in serverless computing](https://cloud.google.com/blog/products/serverless/the-next-big-evolution-in-cloud-computing)
- [==cloud.google.com: Enabling keyless authentication from GitHub Actions==](https://cloud.google.com/blog/products/identity-security/enabling-keyless-authentication-from-github-actions)
- [cloud.google.com: Cloud IDS for network-based threat detection is now generally available](https://cloud.google.com/blog/products/identity-security/announcing-general-availability-of-google-cloud-ids)
- [cloud.google.com: DevOps and CI/CD on Google Cloud explained](https://cloud.google.com/blog/topics/developers-practitioners/devops-and-cicd-google-cloud-explained)
- [cloud.google.com: What is Cloud CDN and how does it work?](https://cloud.google.com/blog/topics/developers-practitioners/what-cloud-cdn-and-how-does-it-work)
- [==networkmanagementsoftware.com: Google Cloud Platform (GCP) Networking Fundamentals==](https://www.networkmanagementsoftware.com/google-cloud-platform-gcp-networking-fundamentals)
- [==cloud.google.com: Service Directory cheat sheet==](https://cloud.google.com/blog/topics/developers-practitioners/service-directory-cheat-sheet) Fact: Most enterprises have a large number of heterogeneous services deployed across different clouds and on-premises environments. Fact: It is complex to look up, publish, and connect these services. Fact: Service Directory can help.

## Google Landing Zone

Scaling an enterprise Google Cloud Organization requires a clear boundary between **foundational organization governance** and **shared platform enablement**. While Google Cloud's [Landing Zone Design Guide](https://cloud.google.com/architecture/landing-zones) defines the core resource hierarchy and security baselines, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Terraform repositories, CI/CD pipelines, and operational teams. Isolating low-churn, security-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on org-wide governance approvals.

**Core Landing Zone (Foundation and Guardrails)** — Establishes the organization-wide control plane, network perimeter, and compliance posture under which every GCP project operates:

- **Identity and Privileged Access**: [Cloud Identity](https://cloud.google.com/identity/docs/overview), [Google Cloud IAM](https://cloud.google.com/iam/docs/overview), and just-in-time elevation via [Privileged Access Manager (PAM)](https://cloud.google.com/iam/docs/pam-overview).
- **Organization Hierarchy and Vending**: [Resource Manager Folders](https://cloud.google.com/resource-manager/docs/creating-managing-folders), automated Project Factory provisioning, and [Cloud Billing FinOps Hub](https://cloud.google.com/billing/docs/how-to/finops-hub).
- **Policy and Compliance Baselines**: [Organization Policy Service](https://cloud.google.com/resource-manager/docs/organization-policy/overview), [Assured Workloads](https://cloud.google.com/assured-workloads/docs/overview), and data-exfiltration boundaries with [VPC Service Controls](https://cloud.google.com/vpc-service-controls/docs/overview).
- **Security Baselines**: [Security Command Center](https://cloud.google.com/security-command-center/docs/security-command-center-overview), [Cloud Audit Logs](https://cloud.google.com/logging/docs/audit), and [Cloud Key Management Service (KMS)](https://docs.cloud.google.com/kms/docs/key-management-service).
- **Core Connectivity**: [Shared VPC](https://cloud.google.com/vpc/docs/shared-vpc), [Network Connectivity Center](https://cloud.google.com/network-connectivity/docs/network-connectivity-center/concepts/overview), [Cloud Interconnect](https://cloud.google.com/network-connectivity/docs/interconnect/concepts/dedicated-overview), and [Cloud Armor](https://cloud.google.com/armor/docs/cloud-armor-overview).

**Platform Landing Zone (Shared Capabilities and Enablement)** — Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [Google Kubernetes Engine (GKE)](https://cloud.google.com/kubernetes-engine/docs/concepts/kubernetes-engine-overview), [Cloud Run](https://cloud.google.com/run/docs/overview/what-is-cloud-run), and [Artifact Registry](https://cloud.google.com/artifact-registry/docs/overview).
- **Shared Operational Services**: Centralized observability with [Cloud Monitoring](https://cloud.google.com/monitoring/docs/monitoring-overview), [Cloud DNS](https://cloud.google.com/dns/docs/overview), and [Secret Manager](https://cloud.google.com/secret-manager/docs/overview).
- **Data and AI Foundations**: Shared analytics and AI platforms including [Vertex AI](https://cloud.google.com/vertex-ai/docs/start/introduction-unified-platform), [BigQuery](https://cloud.google.com/bigquery/docs/introduction), and [Dataplex](https://cloud.google.com/dataplex/docs/introduction).
- **Developer Enablement**: Reusable Terraform blueprints via [Cloud Foundation Fabric](https://github.com/GoogleCloudPlatform/cloud-foundation-fabric), [Cloud Build](https://cloud.google.com/build/docs/overview), [Cloud Deploy](https://cloud.google.com/deploy/docs/overview), and multi-cluster governance with [GKE Fleets](https://cloud.google.com/anthos/fleet-management/docs/overview).

**Workload Landing Zones (Business Application Delivery)** — Dedicated GCP service projects attached to Shared VPCs where application teams deploy business workloads (such as ERP, customer-facing platforms, or data/AI applications). Because organization policies, VPC Service Controls, and identity guardrails are inherited from the Core and Platform layers, product teams can ship software rapidly without re-implementing foundational infrastructure.

Ultimately, a GCP landing zone is not merely a folder and project tree—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | Identity, Shared VPC, org policies, VPC-SC, FinOps | Shared compute, data/AI, observability, CI/CD, IaC | Business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all GCP projects | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise GCP Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](images/nubenetes_gcp_landing_zones_core_vs_platform.jpg)](https://cloud.google.com/architecture/landing-zones)

</center>

<center markdown="1">

[![3-Tier Architecture: GCP Security Checklist by Nubenetes](images/nubenetes_gcp_3tier_security_checklist.svg)](https://cloud.google.com/vpc-service-controls/docs/overview)

</center>

> **Architectural Blueprint — 3-Tier Architecture: GCP Security Checklist**: Unlike subnet-bound edge LBs on AWS/Azure, GCP places the **[Global External App LB](https://cloud.google.com/load-balancing/docs/https)** + **[Cloud Armor](https://cloud.google.com/armor/docs/cloud-armor-overview)** + **[Certificate Manager](https://cloud.google.com/certificate-manager/docs/overview)** at Google's Anycast edge outside your VPC; pairs the regional Envoy **[Internal App LB](https://cloud.google.com/load-balancing/docs/l7-internal)** with a dedicated **Proxy-Only Subnet**; runs private VMs (`zero external IPs`) secured by **[Service Account-targeted VPC Firewalls](https://cloud.google.com/firewall/docs/firewalls)**, **[dedicated Service Accounts](https://cloud.google.com/iam/docs/best-practices-service-accounts)** (`Metadata v1`), and zero-bastion **[IAP TCP Forwarding](https://cloud.google.com/iap/docs/using-tcp-forwarding)**; seals **Cloud Firestore** via **[Private Service Connect (PSC)](https://cloud.google.com/vpc/docs/private-service-connect)**, **[VPC Service Controls](https://cloud.google.com/vpc-service-controls/docs/overview)**, **[CMEK](https://cloud.google.com/firestore/docs/use-cmek)**, and **[PITR](https://cloud.google.com/firestore/docs/pitr)**; and monitors all tiers via **[Cloud Audit Logs](https://cloud.google.com/logging/docs/audit)**, **[VPC Flow Logs](https://cloud.google.com/vpc/docs/flow-logs)**, and **[Security Command Center](https://cloud.google.com/security-command-center/docs/concepts-security-command-center-overview)**.

- [medium.com/google-cloud: Design your Landing Zone — Design Considerations Part 4— IaC, GitOps and CI/CD (Google Cloud Adoption Series)](https://medium.com/google-cloud/design-your-landing-zone-design-considerations-part-4-iac-gitops-and-ci-cd-google-cloud-ae3f533c6dbd)

## Dev Library
  - [Level Up Your Agents: Announcing Google's Official Skills Repository](https://cloud.google.com/blog/topics/developers-practitioners/level-up-your-agents-announcing-googles-official-skills-repository) - *(Related to ai-agents-mcp topic)*

- [devlibrary.withgoogle.com 🌟](https://devlibrary.withgoogle.com) New open source content library from Google, a showcase of what developers like you have built with Google technologies.

## GCP Samples (Boilerplates)

- [github.com/GoogleCloudPlatform](https://github.com/GoogleCloudPlatform)
- [github.com/GoogleCloudPlatform/cloud-code-samples 🌟](https://github.com/GoogleCloudPlatform/cloud-code-samples)
- [kelseyhightower/cmd-tutorial](https://github.com/kelseyhightower/cmd-tutorial) This tutorial will walk you through provisioning some VMs on GCP so you can kick the tires on Cmd -- Track and Control Users in Production.

## Managing Cluster Level Configuration

- [Config Sync Overview](https://docs.cloud.google.com/kubernetes-engine/config-sync/docs/overview) One of the most challenging day two concerns for Kubernetes users is managing cluster level configuration, think namespaces, CRDs, and RBAC rules, across multiple clusters. For GKE customers Config Sync is a game changer.

## Google Cloud AppSheet

- [infoworld.com: Google Cloud AppSheet review: No-code with extras](https://www.infoworld.com/article/2270941/google-cloud-appsheet-review-no-code-with-extras.html) Google’s easy no-code app builder lets you add functionality with spreadsheet formulas and expressions, and even apply machine learning models.

## Cloud Spanner

- https://cloud.google.com/spanner
- https://github.com/cloudspannerecosystem/autoscaler
- [engineering.mercari.com: Kubernetes based autoscaler for Cloud Spanner](https://engineering.mercari.com/en/blog/entry/20211222-kubernetes-based-spanner-autoscaler)

## Serverless

- [Cloud Functions, meet VPC functionality](https://cloud.google.com/blog/products/serverless/learn-how-to-use-advanced-vpc-functionality-with-your-cloud-functions)

## Anthos. Google's Hybrid And Multi-Cloud Platform

- [Anthos 🌟](https://cloud.google.com/kubernetes-engine)
- [Everything You Want To Know About Anthos - Google's Hybrid And Multi-Cloud Platform](https://www.forbes.com/sites/janakirammsv/2019/04/14/everything-you-want-to-know-about-anthos-googles-hybrid-and-multi-cloud-platform)
- [itnext.io: Anthos — Multi-cluster Management](https://itnext.io/anthos-multi-cluster-management-aa6f2c03120d?gi=3cb3aed7aa21)
- [itnext.io: Ingress for Anthos — Multi-cluster Ingress and Global Service Load Balancing](https://itnext.io/ingress-for-anthos-multi-cluster-ingress-and-global-service-load-balancing-c56c57b97e82?gi=e5b9e8810011)
- [A hybrid cloud-native DevSecOps pipeline with JFrog Artifactory and GKE on-prem 🌟](https://docs.cloud.google.com/architecture) Running in a hybrid environment means that some of your processing happens on Google Cloud and other processing remains on-premises. Anthos helps you manage both an on-premises Kubernetes cluster and a cluster running on Google Cloud.
- [Bringing Kubernetes’ goodness to Windows Server apps with Anthos](https://cloud.google.com/blog/topics/anthos/windows-server-support-comes-to-anthos-on-prem) Windows container support to GKE on-premises through Anthos.
- [cloud.google.com: Anthos makes multi-cloud easier with new API, support for Azure](https://cloud.google.com/blog/products/containers-kubernetes/google-cloud-anthos-multicloud-api-and-gke-on-azure-ga)
- [medium.com/google-cloud: Anthos-at-Home: Spinning Up a Bare-Metal Anthos Cluster on Dumpster Servers](https://medium.com/google-cloud/anthos-at-home-spinning-up-a-bare-metal-anthos-cluster-on-dumpster-servers-5bcef301cfa5) the capabilities of Anthos on bare metal and find a detailed guide and explanation on how to do it yourself

## Python

- [anderfernandez.com: Cómo automatizar un script de Python en Google Cloud](https://anderfernandez.com/blog/automatizar-script-python-google-cloud)

## Cloud Code

- [Cloud Code 🌟](https://cloud.google.com/code) Everything you need to write, debug, and deploy your cloud-native applications.

## Google Cloud Buildpacks

- [Google Cloud Buildpacks](https://github.com/GoogleCloudPlatform/buildpacks)

## Google Cloud Deploy

- [cloud.google.com: Introducing Google Cloud Deploy: Managed continuous delivery to GKE](https://cloud.google.com/blog/products/devops-sre/google-cloud-deploy-automates-deploys-to-gke)
- [cloud.google.com: Google Cloud Deploy, now GA, makes it easier to do continuous delivery to GKE](https://cloud.google.com/blog/products/devops-sre/google-cloud-deploy-now-ga)
- [infoq.com: Google's Managed Continuous Delivery Service for Kubernetes Moves to GA](https://www.infoq.com/news/2022/02/google-cloud-deploy)

## Cloud SQL

- [Testing Cloud SQL failover: Where to begin](https://cloud.google.com/blog/topics/developers-practitioners/testing-cloud-sql-failover-where-begin)

## Apigee

- [Announcing Apigee Integration: An API-first approach for connecting data and applications](https://cloud.google.com/blog/products/api-management/google-cloud-announces-apigee-integration)

## Tools
  - [Google Agents CLI](https://github.com/google/agents-cli) - *(Related to ai topic)*
  - [Terraform Provider for Google Cloud 7.0 is now GA](https://www.hashicorp.com/en/blog/terraform-provider-for-google-cloud-7-0-is-now-ga) - *(Related to terraform topic)*

- [db-auth-gateway](https://github.com/kloeckner-i/db-auth-gateway) An authentication proxy for Google Cloud managed databases

### gcloud

- [==cloud.google.com: Declarative Export. Build your perfect Google Cloud infrastructure using Terraform and the gcloud CLI==](https://cloud.google.com/blog/products/application-development/google-cloud-cli-declarative-export-preview) **Google Cloud CLI’s preview release of Declarative Export for Terraform. Declarative Export allows you to export the current state of your Google Cloud infrastructure into a descriptive file compatible with Terraform (HCL) or Google’s KRM declarative tooling.**
- [==cloud.google.com: The gcloud tool cheat sheet==](https://docs.cloud.google.com/sdk/docs/cheatsheet?hl=en)
- [github.com/GoogleCloudPlatform/k8s-config-connector: GCP Config Connector](https://github.com/GoogleCloudPlatform/k8s-config-connector) Config Connector is a Kubernetes add-on that allows you to manage GCP resources, such as Cloud Spanner or Cloud Storage, through your Kubernetes cluster's API

### Google Sheets

- [freecodecamp.org: Web Scraping with Google Sheets – How to Scrape Web Pages with Built-in Functions](https://www.freecodecamp.org/news/web-scraping-google-sheets)

## Videos

<details>
  <summary>Click to expand!</summary>

<center markdown="1">

<iframe width="560" height="315" src="https://www.youtube.com/embed/Zztufl4mFQ4" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>

</center>
</details>

## Images

??? note "Click to expand!"

	<center markdown="1">

	[![gcp persistent disk](images/gcp_disks.jfif)](https://x.com/pvergadia)

    [![google cloud devops flow](images/google_cloud_devops_flow.jfif)](https://docs.cloud.google.com/deploy/docs/deploy-app-run)

	</center>

## Tweets

<details>
  <summary>Click to expand!</summary>

<center markdown="1">

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">🎟 You want to get a ticket to <a href="https://twitter.com/googlecloud?ref_src=twsrc%5Etfw">@googlecloud</a> networking, it&#39;s really cool!<br>🤓 I take an example company and walk trough the different networking services, take look 👉 <a href="https://t.co/tTwLp7DXH4">https://t.co/tTwLp7DXH4</a><a href="https://twitter.com/hashtag/cloudnetworking?src=hash&amp;ref_src=twsrc%5Etfw">#cloudnetworking</a> <a href="https://twitter.com/hashtag/cloudcomputing?src=hash&amp;ref_src=twsrc%5Etfw">#cloudcomputing</a> <a href="https://t.co/yFVEUpLy1g">pic.twitter.com/yFVEUpLy1g</a></p>&mdash; Priyanka Vergadia (@pvergadia) <a href="https://x.com/pvergadia/status/1455233394476998660?ref_src=twsrc%5Etfw">November 1, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Our new managed continuous service delivery, <a href="https://twitter.com/googlecloud?ref_src=twsrc%5Etfw">@googlecloud</a> Deploy, just became generally available. <br><br>I&#39;m supposed to be working on something else, but I want to check it out. Let&#39;s procrastinate on real-work together, shall we? <br><br>Quick 🧵 as I deploy a <a href="https://twitter.com/hashtag/dotnet?src=hash&amp;ref_src=twsrc%5Etfw">#dotnet</a> app to GKE. <a href="https://t.co/Ve07Gnog7q">pic.twitter.com/Ve07Gnog7q</a></p>&mdash; Richard Seroter (@rseroter) <a href="https://twitter.com/rseroter/status/1484585434432749573?ref_src=twsrc%5Etfw">January 21, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Creating a GCP service account for each running k8s deployment is ugly. Thankfully, good folks working on Workload Identity <a href="https://twitter.com/googlecloud?ref_src=twsrc%5Etfw">@googlecloud</a> have conjured up some dark magic that allows you to bind RBAC directly to Kubernetes service accounts!<br><br>Checkout a short demo 🧵 showing how…</p>&mdash; Nick Eberts (@nicholas_eberts) <a href="https://twitter.com/nicholas_eberts/status/1504860417201520643?ref_src=twsrc%5Etfw">March 18, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

</center>
</details>

## Vertex AI and Agent Builder

<center markdown="1">

[![Google Cloud Well-Architected Framework for Agentic AI Reliability: Deconstructing Monolithic Agents, Resilient State, Circuit Breakers, Non-Deterministic Evals and Deterministic Boundaries by Nubenetes](/images/nubenetes_gcp_waf_agentic_ai_reliability.svg)](/images/nubenetes_gcp_waf_agentic_ai_reliability.svg)

</center>

> **Architectural Blueprint — Google Cloud Well-Architected Framework for Agentic AI Reliability ([V2 Deep Dive: 5 Principles, 7 Components and Guardrail Contract](/GoogleCloudPlatform/#architectural-blueprint-google-cloud-well-architected-framework-for-agentic-ai-reliability-deconstructing-monolithic-agents-resilient-state-fault-tolerance-non-deterministic-evals-and-deterministic-boundaries))**: Start by **deconstructing monolithic agents into DDD-bounded specialists** over `A2A`/`MCP` and async ambient events with dedicated containers, token budgets, egress/`SNAT` bulkheads, elastic ephemeral tool sandboxes, and Saga compensating handlers; then add externalized scoped memory (`app:`/`user:`/`temp:`), WAL checkpoints and FSM `DLQ`s, dual cognitive and `TPM`/`RPM` quota circuit breakers, cache-aware inference gateway failover, mandatory `idempotency_key` deduplication, `N`-run statistical evals, **OpenTelemetry** semantic `SLIs`/`SLOs`, and rigid deterministic `FSM`, pre-/post-condition, truth-sync, and point-of-no-return HITL boundaries.

  - **(2026)** [Google Cloud Well-Architected Framework — Agentic AI Perspective: Reliability](https://docs.cloud.google.com/architecture/framework/perspectives/agentic-ai/reliability) 🌟 - Official Google Cloud Architecture Center reliability specification for production AI agents across five pillars and seven agent components: starts with deconstructing monolithic agents into DDD-bounded specialists over A2A/MCP with event-driven ambient choreography, logical/SNAT network bulkheads, elastic tool sandboxes, and Saga compensating actions so one sub-agent failure never takes down the entire platform, paired with externalized scoped memory (`app:`/`user:`/`temp:`), WAL checkpointing and FSM dead-letter queues, dual cognitive and TPM/RPM quota circuit breakers, cache-aware inference gateway failover, transactional idempotency keys, multi-attempt statistical trajectory evals (`N`-run thresholds), OpenTelemetry semantic SLIs/SLOs, and deterministic FSM, pre-/post-condition schema, truth-sync, and point-of-no-return HITL boundaries.
  - **(2026)** [Google Cloud Vertex AI and Gemini Enterprise Agent Platform](https://cloud.google.com/products/gemini-enterprise-agent-platform) 🌟 - Google Cloud's unified enterprise AI platform featuring Model Garden, Vertex AI Agent Builder, managed Agent Engine runtime, Grounding with Google Search, and seamless portability to GKE.
  - **(2026)** [Google Agent Development Kit (ADK)](https://github.com/google/adk-python) 🌟 - Google's open-source, code-first Python toolkit for building, evaluating, and deploying deterministic and dynamic multi-agent systems natively on Vertex AI Agent Engine or Google Kubernetes Engine (GKE).
  - **(2026)** [Google Cloud Generative AI Samples](https://github.com/GoogleCloudPlatform/generative-ai) 🌟 - Official repository of production notebooks, sample apps, and reference architectures for Gemini and Vertex AI on Google Cloud.
  - **(2026)** [Google Cloud Vertex AI Samples](https://github.com/GoogleCloudPlatform/vertex-ai-samples) 🌟 - Notebooks, code samples, and MLOps workflows demonstrating how to develop, train, and deploy machine learning and generative AI models on Vertex AI.
