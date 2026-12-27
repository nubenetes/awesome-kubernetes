# Public Cloud Provider. Amazon Web Services

<br/>
<p align="center">
  <img src="https://raw.githubusercontent.com/donnemartin/data-science-ipython-notebooks/master/images/aws.png" alt="AWS Logo">
</p>
<br/>

1. [Introduction](#introduction)
2. [AWS Reference Archigtecture](#aws-reference-archigtecture)
3. [AWS Application Services](#aws-application-services)
4. [Blogs](#blogs)
5. [AWS Free Resources](#aws-free-resources)
6. [Containers on AWS](#containers-on-aws)
7. [AWS Startup Collection. For startups building on AWS](#aws-startup-collection-for-startups-building-on-aws)
8. [AWS on Twitter](#aws-on-twitter)
9. [AWS Youtube channel and Podcasts](#aws-youtube-channel-and-podcasts)
10. [AWS Developer Blog](#aws-developer-blog)
11. [AWS Patterns](#aws-patterns)
12. [AWS configuration files](#aws-configuration-files)
13. [AWS Config Rules](#aws-config-rules)
14. [AWS Management Console](#aws-management-console)
15. [Resource Hierarchies](#resource-hierarchies)
16. [AWS Tags](#aws-tags)
17. [AWS Systems Manager Explorer](#aws-systems-manager-explorer)
     1. [AWS Systems Manager Incident Manager](#aws-systems-manager-incident-manager)
18. [AWS Cloud Adoption Framework (AWS CAF)](#aws-cloud-adoption-framework-aws-caf)
19. [AWS re:Post](#aws-repost)
20. [Bunch of Images](#bunch-of-images)
21. [Videos](#videos)
22. [Tweets](#tweets)
23. [Amazon Bedrock and SageMaker AI](#amazon-bedrock-and-sagemaker-ai)

## Introduction

- [AWS Cloud Products](https://aws.amazon.com/products)
- [AWS Local Zones locations](https://aws.amazon.com/about-aws/global-infrastructure/localzones/locations)
- [status.aws.amazon.com: Service Health Dashboard](https://health.aws.amazon.com/health/status)
- [aws.amazon.com/new: What's New with AWS?](https://aws.amazon.com/new)
- [aws.amazon.com/releasenotes](https://aws.amazon.com/new)
- [AWS Forums](https://repost.aws)
- [AWS Knowledge Center](https://repost.aws/knowledge-center)
- [AWS Glossary](https://docs.aws.amazon.com/glossary/latest/reference/glos-chap.html)
- [Awesome AWS 🌟](https://github.com/donnemartin/awesome-aws)
- [AWS Marketplace](https://aws.amazon.com/marketplace)
- [AWS Support](https://aws.amazon.com/premiumsupport)
- [github.com/awslabs](https://github.com/awslabs)
- [slideshare.net/AmazonWebServices](https://www.slideshare.net/AmazonWebServices)
- [AWS 10-Minute Tutorials](https://aws.amazon.com/getting-started/hands-on)
- [How do I create and activate a new Amazon Web Services account?](https://repost.aws/knowledge-center/create-and-activate-aws-account)
- [onlineitguru.com: AWS Services [ARCHIVED]](http://web.archive.org/web/20210119012455/https://onlineitguru.com/tutorial/aws-services)
- [The Open Guide to Amazon Web Services](https://github.com/open-guides/og-aws)
- [AWS Ramp-Up Guides](https://aws.amazon.com/es/training/ramp-up-guides) Your guides to learning the AWS Cloud. Build Your AWS Cloud Knowledge with Ramp-Up Guides.
- [serverlessland.com](https://serverlessland.com) This site brings together all the latest blogs, videos, and training for AWS Serverless. Learn to use and build apps that scale automatically on low-cost, fully-managed serverless architecture.
    - [serverlessland.com/patterns: Serverless Patterns Collection](https://serverlessland.com/patterns) Use serverless patterns to quickly build integrations using AWS SAM and CDK templates. Filter by pattern and copy the template directly into your application.
    - [AWS SAM Pipelines](https://serverlessland.com/explore/sam-pipelines) Video tutorials: Learn how to generate CI/CD pipelines and deployment templates for serverless applications with AWS’ best practices for CloudBees, JenkinsCI, GitLab, GitHub using AWS SAM Pipelines.
- [AWS Activate](https://aws.amazon.com/startups) AWS Activate offers startups free tools, resources, and more to quickly get started on AWS. Build and scale with up to $100,000 in AWS Activate credits
- [aws/containers-roadmap: AWS Containers Roadmap](https://github.com/aws/containers-roadmap) This is the public roadmap for AWS container services (ECS, ECR, Fargate, and EKS).
- [dashbird.io: Get started and keep using AWS for free](https://dashbird.io/blog/use-aws-free)
- [dzone: AWS Basics](https://dzone.com/articles/aws-basics)
- [dzone: AWS Basics: Bastion Hosts and NAT](https://dzone.com/articles/aws-basics-bastian-hosts-and-nat) we will set up Bastion Host and NAT instances in our VPC. We will learn why we need those and some of the options available to us.
- [acloudguru.com: The Cloud Dictionary of Pain: Five Of AWS’s Toughest Cloud Topics](https://www.pluralsight.com/resources/blog/cloud/the-cloud-dictionary-of-pain-five-of-awss-toughest-cloud-topics)
- [dannys.cloud: 10 Best Free AWS Learning Resources for Beginners](https://dannys.cloud/10-best-free-aws-learning-resources-for-beginners) This blogpost provides free resources for beginners to get started with AWS through videos, whitepapers, labs, and certification guides.
- [linkedin pulse: Listado de todos los Servicios de AWS (actualizado 1 de Enero 2021)](https://www.linkedin.com/pulse/listado-de-todos-los-servicios-amazon-web-services-daniel-pe%25C3%25B1a-silva)
- [towardsaws.com: A Gentle Introduction to Amazon Web Services (AWS)](https://towardsaws.com/a-gentle-introduction-to-amazon-web-services-aws-50f18c7c57dc?gi=a9a049b96b9c)
- [docs.aws.amazon.com: The AWS Security Reference Architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/architecture.html)
- [thenewstack.io: The AWS Shared Responsibility Model for Kubernetes](https://thenewstack.io/understand-the-aws-shared-responsibility-model-for-kubernetes)
- [medium: AWS Services Every Developer Should Be Aware Of](https://medium.com/@ashish_fagna/aws-services-every-developer-should-be-aware-of-f7c48aaa854f)
- [blog.cloudyali.io: The Absolute minimum every developer must know about AWS security!](https://blog.cloudyali.io/absolute-minimum-every-developer-must-know-about-aws-security)
- [acloudguru.com: 12 AWS Config rules that every account should have](https://www.pluralsight.com/resources/blog/cloud/12-aws-config-rules-that-every-account-should-have)
- [cloudonaut.io: EC2 Checklist: 7 things to do after launching an instance](https://cloudonaut.io/ec2-checklist-seven-things-to-do-after-launching-an-instance)
- [medium: 6 Lessons Learned - Migrating Application on Production](https://medium.com/swlh/6-lessons-learned-from-migrating-web-application-on-production-ce9add8e63f3)
- [lastweekinaws.com: 17 More Ways to Run Containers on AWS](https://www.lastweekinaws.com/blog/17-more-ways-to-run-containers-on-aws)
- [What is Streaming Data?](https://aws.amazon.com/what-is/streaming-data)
- [dzone: Five Different Ways to Build AWS Infrastructure](https://dzone.com/articles/five-different-ways-to-build-aws-infrastructure) Before deciding on how to create your production platform, learn about the benefits and drawbacks of different ways to build your AWS infrastructure.
- [AWS Architecture Blog: What to Consider when Selecting a Region for your Workloads](https://aws.amazon.com/blogs/architecture/what-to-consider-when-selecting-a-region-for-your-workloads)
- [ben11kehoe.medium.com: Never put AWS temporary credentials in the credentials file (or env vars) — there’s a better way](https://ben11kehoe.medium.com/never-put-aws-temporary-credentials-in-env-vars-or-credentials-files-theres-a-better-way-25ec45b4d73e) **Stop putting AWS temporary credentials in ~/.aws/credentials or environment variables!**
- [Implementing Microservices on AWS 🌟](https://docs.aws.amazon.com/whitepapers/latest/microservices-on-aws/microservices-on-aws.html)
- [intellipaat.com: What is AWS?](https://intellipaat.com/blog/what-is-amazon-web-services-aws)
- [tech.twenix.com: Securiza tu infraestructura cloud sin arruinarte](https://tech.twenix.com/securiza-tu-infraestructura-cloud-sin-arruinarte-d9d2e2d5302c)
- [==amazon.qwiklabs.com/catalog==](https://amazon.qwiklabs.com/catalog) **One of the best ways to learn AWS services is to use them. If you want to grow your skills this year check out these AWS quicklabs. Free and paid quests to get you started and gaining experience.**
- [==freecodecamp.org/news/tag/aws==](https://www.freecodecamp.org/news/tag/aws) Are you looking to get into cloud? Check out all the amazing free content available on freecodecamp under the AWS tag.
- [==paigeshin1991.medium.com: Drop Nuclear Bomb on your AWS account. How to clear your entire AWS services in 3 seconds==](https://paigeshin1991.medium.com/drop-nuclear-bomb-on-your-aws-services-how-to-clear-your-entire-aws-account-in-3-seconds-53f28928e09c)
- [medium.com/gargee-bhatnagar: How to Create a Custom AMI with Image Pipeline and Automate its Creation Using EC2 Image Builder](https://medium.com/gargee-bhatnagar/how-to-create-a-custom-ami-with-image-pipeline-and-automate-its-creation-using-ec2-image-builder-7e194e39c8e9)
- [==docs.aws.amazon.com: Actions, resources, and condition keys for AWS services== 🌟🌟🌟](https://docs.aws.amazon.com/service-authorization/latest/reference/reference_policies_actions-resources-contextkeys.html) There's a Reference for all 𝗜𝗔𝗠 𝗔𝗰𝘁𝗶𝗼𝗻𝘀, 𝗿𝗲𝘀𝗼𝘂𝗿𝗰𝗲𝘀, 𝗮𝗻𝗱 𝗰𝗼𝗻𝗱𝗶𝘁𝗶𝗼𝗻 𝗸𝗲𝘆𝘀 𝗳𝗼𝗿 𝗮𝗹𝗹 𝗔𝗪𝗦 𝘀𝗲𝗿𝘃𝗶𝗰𝗲𝘀 🔐 Bookmark it! 🔖
- [medium.com/@imaze.enabulele: Autoscaling EC2 Instances for High Availability and Stress Testing 🌟](https://medium.com/@imaze.enabulele/autoscaling-ec2-instances-for-high-availability-and-stress-testing-946b41f229e2)
- [awstip.com: How to list all resources in your AWS account](https://awstip.com/how-to-list-all-resources-in-your-aws-account-c3f18061f71b?gi=34fb1d007762)
- [Building highly resilient applications with on-premises interdependencies using AWS Local Zones](https://aws.amazon.com/blogs/compute/building-highly-resilient-applications-with-on-premises-interdependencies-using-aws-local-zones) AWS Local Zones are a type of infrastructure deployment that places compute, storage, database, and other select AWS services close to large population and industry centers.
- [dev.to: Disaster Recovery Cheat-sheet/Write-up 🌟](https://dev.to/aws-builders/disaster-recovery-cheat-sheetwrite-up-o62)
- [terminalsandcoffee.com: Setting Up the AWS CLI & IAM User API Keys 🌟](https://terminalsandcoffee.com/setting-up-the-aws-cli-iam-user-api-keys-b83554e314e4)
- [dev.to: Best Practices When Designing AWS Architecture 🌟🌟](https://dev.to/aws-builders/best-practices-when-designing-aws-architecture-4c8d) AWSArchitecture is the way you design & implement your cloud apps using AWS services & resources. A well-designed architecture help to achieve business goals 👉 scalability, reliability, etc.
- [infoworld.com: Amazon’s quiet open source revolution](https://www.infoworld.com/article/2338356/amazon-s-quiet-open-source-revolution.html) After years of getting a free ride from open source projects, the company is developing its own obsession with contributing.
- [==mrdevops.hashnode.dev: How to Create EC2 Instance in AWS: Step by Step Tutorial==](https://mrdevops.hashnode.dev/how-to-create-ec2-instance-in-aws-step-by-step-tutorial)

## AWS Reference Archigtecture

- [infoq.com: AWS Publishes Reference Architecture and Implementations for Deployment Pipelines](https://www.infoq.com/news/2023/02/aws-deployment-pipelines) - [New - Deployment Pipelines Reference Architecture and Reference Implementations](https://aws.amazon.com/blogs/aws/new_deployment_pipelines_reference_architecture_and_-reference_implementations)

## AWS Application Services

- [k21academy.com: AWS Application Services: Lambda, SES, SNS, SQS, SWF](https://k21academy.com/aws-cloud/aws-application-services)

## Blogs
  - [Introducing Kiro: AWS Agentic AI-Based IDE](https://markrosscloud.medium.com/introducing-kiro-aws-agentic-ai-based-ide-cded711b1409) - *(Related to ai topic)*
  - [AWS Organizations: The Key to Managing Your Cloud Infrastructure Effectively](https://awsfundamentals.com/blog/aws-organizations-the-key-to-managing-your-cloud-infrastructure-effectively) - A comprehensive guide to AWS Organizations, explaining its importance for managing multiple AWS accounts, including account management, consolidated billing, and policy enforcement for security and compliance. It highlights the benefits of separating resources into distinct accounts for production, non-production, and other organizational units.
  - [DevOps Made Easy: Install AWS CLI, ECS CLI, Docker & Terraform Using Chocolatey](https://dev.to/aws-builders/devops-made-easy-install-aws-cli-ecs-cli-docker-terraform-using-chocolatey-2lld) - *(Related to devops topic)*

- [Jayendra's Blog 🌟🌟](https://jayendrapatil.com)
- [aws.plainenglish.io](https://aws.plainenglish.io/?gi=30861b9c7fb9)
- [AWStip.com](https://awstip.com/?gi=84ab3bb4f49a) Community of passionate AWS builders.

## AWS Free Resources

- https://aws.amazon.com/architecture
- https://aws.amazon.com/whitepapers
- https://docs.aws.amazon.com
- https://www.aws.training
- [skillbuilder.aws: AWS Skill Builder](https://skillbuilder.aws) - AWS's official digital learning center with free and paid courses, hands-on labs, and learning paths for cloud certifications
- https://aws.amazon.com/solutions/case-studies
- https://www.youtube.com/user/amazonWebServices
- https://repost.aws
- https://aws.amazon.com/blogs
- https://www.slideshare.net/AmazonWebServices
- https://www.twitch.tv/aws
- [Everything AWS | Search and discover 6K+ quality AWS repositories](https://app.polymersearch.com/discover/aws)
- [workshops.aws: AWS Workshops](https://builder.aws.com/build/workshops?trk=265ae1c7-2dfc-44c6-bc73-a4d991b8bd7f&sc_channel=el) This website lists workshops created by the teams at Amazon Web Services (AWS). Workshops are hands-on events designed to teach or introduce practical skills, techniques, or concepts which you can use to solve business problems.
You can filter by topic using the toolbar above.
- [dev.to: Many free and useful AWS official Dev and User guides!](https://dev.to/aws-builders/many-free-and-useful-aws-official-dev-and-user-guides-54ci)
- [medium.com/towards-cloud-computing: 7 Free AWS Practice Labs and AWS Workshops resources](https://medium.com/towards-cloud-computing/7-free-aws-practice-labs-and-aws-workshops-resources-d0a861f05d3)

## Containers on AWS
  - [RunsOn: Self-hosted GitHub Actions Runners in AWS](https://runs-on.com) - *(Related to cicd topic)*

- [==vladionescu.me: Scaling containers on AWS in 2022 (comparison)==](https://www.vladionescu.me/posts/scaling-containers-on-aws-in-2022)

<center markdown="1">

[![Gold-Standard Production Kubernetes on AWS — EKS Auto Mode Reference Architecture by Nubenetes](images/nubenetes_aws_eks_auto_mode_gold_standard_architecture.svg)](https://docs.aws.amazon.com/eks/latest/userguide/automode.html)

</center>

> **Architectural Blueprint ([V2 AWS Hub — Dual Diagrams & Nested Guide](/aws/#architectural-blueprint-gold-standard-production-kubernetes-on-aws-eks-auto-mode-karpenter-keda-argo-cd-and-self-managed-lgtm-2026-to-2027) · [EKS Auto Mode Docs](https://docs.aws.amazon.com/eks/latest/userguide/automode.html) · [Karpenter Docs](https://karpenter.sh/docs/)):** Gold-standard December 2026 production Kubernetes on AWS combining **Global Accelerator + WAF + ALB/Gateway API**, **EKS Auto Mode** (built-in Karpenter, Bottlerocket OS, Pod Identity, `~12%` fee breakeven math), **KEDA** latency/RPS scaling, **Argo CD v3.6**, **Kyverno + native CEL**, **self-managed LGTM + Grafana Alloy** backed by S3 VPC Gateway Endpoints (`€0.00` NAT tax), **RDS Proxy**, and the **2027 roadmap** (K8s `1.38/1.39` In-Place Resize & DRA, VPC Lattice, Graviton4/5).

## AWS Startup Collection. For startups building on AWS

- [bitmovin: Improving Video Quality on the Web](https://medium.com/aws-activate-startup-blog/bitmovin-improving-video-quality-on-the-web-8670039c4334)
- [What Startups Should Know about Amazon VPC — Part 1](https://medium.com/aws-activate-startup-blog/what-startups-should-know-about-amazon-vpc-part-1-bebe94b7f228)
- [Scaling on AWS (Part 3): >500K Users](https://medium.com/aws-activate-startup-blog/scaling-on-aws-part-3-500k-users-3750b227b761)
- [medium.com: Building a Serverless Dynamic DNS System with AWS](https://medium.com/aws-activate-startup-blog/building-a-serverless-dynamic-dns-system-with-aws-a32256f0a1d8)
- [medium.com: The Top 10 AWS Startup Blog Posts of 2015](https://medium.com/aws-activate-startup-blog/the-top-10-aws-startup-blog-posts-of-2015-d2975e3778bb)

## AWS on Twitter

- [twitter.com/awscloud](https://x.com/awscloud)
- [twitter.com/AWSreInvent](https://x.com/AWSreInvent)
- [twitter.com/jeffbarr](https://x.com/jeffbarr)
- [twitter.com/AWSstartups](https://x.com/AWSstartups)
- [twitter.com/AWS_Partners](https://x.com/AWS_Partners)

## AWS Youtube channel and Podcasts

- [Amazon Web Services Youtube](https://www.youtube.com/user/AmazonWebServices)
- [AWS Tutorial Series](https://www.youtube.com/user/awstutorialseries)
- [AWS Webinar Channel](https://www.youtube.com/user/AWSwebinars)
- [AWS Podcasts](https://aws.amazon.com/podcasts/aws-podcast)
- [AWS Techchat](https://aws.amazon.com/podcasts/aws-techchat)
- [Stitcher AWS Podcasts](https://www.stitcher.com/podcast/amazon-web-services/aws-podcast)

## AWS Developer Blog
  - [Enhanced Local IDE Experience for AWS Step Functions](https://aws.amazon.com/blogs/compute/introducing-an-enhanced-local-ide-experience-for-aws-step-functions) 🌟 - This blog post introduces an enhanced local Integrated Development Environment (IDE) experience for AWS Step Functions, integrating Workflow Studio directly into Visual Studio Code (VS Code) via the AWS Toolkit extension. This allows developers to visually author and edit state machines locally, mirroring the AWS Console experience. The integration simplifies the development of distributed applications, process automation, microservice orchestration, and data/ML pipelines by providing a seamless workflow authoring experience within the developer's preferred IDE, synchronizing visual changes with the Amazon States Language (ASL) definition.

- [The AWS Developer Blog now includes Python & GoLang](https://aws.amazon.com/blogs/developer)
- [Create an API Using the Swagger Specification and the API Gateway Extensions](https://docs.aws.amazon.com/apigateway/latest/developerguide)

## AWS Patterns
  - [Terraform for Standardizing AWS Deployments](https://t.co/5E4FLUyh98) - *(Related to terraform topic)*
  - [Cloudburn: An Open-Source Policy Engine for AWS Spending](https://github.com/towardsthecloud/cloudburn) - Cloudburn is an open-source policy engine designed to prevent and remediate inefficient AWS spending patterns. It aims to block 'bad AWS spending patterns before they ship' and actively remediates existing 'burning' costs.

- [medium: Top 4 AWS Patterns of Highly Available API](https://medium.com/greenm/top-4-aws-patterns-of-highly-available-api-d34599bfbb96) We want to tell you about a few common patterns that can be used to build highly available APIs on top of AWS infrastructure. We will highlight each of them and briefly describe the pros and cons.

## AWS configuration files

- [medium: AWS configuration files, explained](https://medium.com/@ben11kehoe/aws-configuration-files-explained-9a7ea7a5b42e)

## AWS Config Rules

- [AWS Config Rules now available in 4 new regions: US West (Oregon), EU (Ireland), EU (Frankfurt) and Asia Pacific (Tokyo)](https://aws.amazon.com/about-aws/whats-new/2016/04/aws-config-rules-now-available-in-4-new-regions-us-west-oregon-eu-ireland-eu-frankfurt-and-asia-pacific-tokyo)
- [medium.com/swlh: AWS Config — Compliance as Code](https://medium.com/swlh/aws-config-compliance-as-code-9621eb3b7ac7)

## AWS Management Console

- [Working with the AWS Management Console](https://docs.aws.amazon.com/awsconsolehelpdocs/latest/gsg)

## Resource Hierarchies

- [AWS, Azure, GCP: Resource Hierarchies](https://levelup.gitconnected.com/aws-azure-gcp-resource-hierarchies-25b829127511?gi=0e46520abcd5)

## AWS Tags

- [bridgecrew.io: Best practices for AWS tagging with Yor](https://bridgecrew.io/blog/best-practices-for-aws-tagging-with-yor)

## AWS Systems Manager Explorer

- [Multi-account AWS Trusted Advisor summaries now available in AWS Systems Manager Explorer](https://aws.amazon.com/blogs/mt/multi-account-aws-trusted-advisor-summaries-now-available-aws-systems-manager-explorer)

### AWS Systems Manager Incident Manager

- [How to automate incident response to security events with AWS Systems Manager Incident Manager](https://aws.amazon.com/blogs/security/how-to-automate-incident-response-to-security-events-with-aws-systems-manager-incident-manager)

## AWS Cloud Adoption Framework (AWS CAF)

Scaling an enterprise AWS Organization requires a clear boundary between **multi-account foundational governance** and **shared platform enablement**. While [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) and [AWS Organizations](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_introduction.html) establish the baseline multi-account structure, explicitly separating the **Core** layer from the **Platform** layer prevents ownership ambiguity across Terraform/CDK repositories, pipelines, and operational teams. Isolating low-churn, security-critical IaC state in the Core layer from faster-moving shared services in the Platform layer minimizes blast radius and keeps developer enablement from bottlenecking on organization-wide governance approvals.

**Core Landing Zone (Foundation and Guardrails)** — Establishes the organization-wide control plane, audit baseline, and network perimeter under which every AWS account operates:

- **Identity and Privileged Access**: [AWS IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html), [AWS IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html) least-privilege roles, and [Service Control Policies (SCPs)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html).
- **Multi-Account Hierarchy and Vending**: [AWS Organizations](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_introduction.html) Organizational Units (OUs) and automated account provisioning via [Account Factory for Terraform (AFT)](https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html).
- **Policy and Compliance Baselines**: [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) controls, [AWS Config](https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html), [AWS Security Hub](https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html), [Amazon GuardDuty](https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html), [AWS CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html), and [AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html).
- **Core Connectivity**: [AWS Transit Gateway](https://docs.aws.amazon.com/vpc/latest/tgw/what-is-transit-gateway.html), [AWS Direct Connect](https://docs.aws.amazon.com/directconnect/latest/UserGuide/Welcome.html), [AWS Site-to-Site VPN](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html), and [AWS Network Firewall](https://docs.aws.amazon.com/network-firewall/latest/developerguide/what-is-aws-network-firewall.html).
- **FinOps Governance**: Consolidated billing, mandatory cost-allocation tags, and [AWS Cost Explorer](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-what-is.html) guardrails.

**Platform Landing Zone (Shared Capabilities and Enablement)** — Delivers reusable, centralized technical services and developer tooling consumed by product teams:

- **Shared Runtime and Container Platforms**: [Amazon EKS](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html), [Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html), and [Amazon ECR](https://docs.aws.amazon.com/AmazonECR/latest/userguide/what-is-ecr.html).
- **Shared Operational Services**: Centralized observability with [Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html), [Amazon Route 53 Private Hosted Zones](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-private.html), and [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html).
- **Data and AI Foundations**: Shared analytics and AI platforms including [Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html), [Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/whatis.html), and [AWS Lake Formation](https://docs.aws.amazon.com/lake-formation/latest/dg/what-is-lake-formation.html).
- **Developer Enablement**: Reusable [AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/home.html) and Terraform modules, [AWS CodePipeline](https://docs.aws.amazon.com/codepipeline/latest/userguide/welcome.html) templates, and governed self-service via [AWS Service Catalog](https://docs.aws.amazon.com/servicecatalog/latest/adminguide/introduction.html).

**Workload Landing Zones (Business Application Delivery)** — Dedicated AWS accounts isolated per business domain and environment (such as ERP, customer-facing platforms, or data/AI applications). Because SCP guardrails, centralized logging, and hub networking are inherited from the Core and Platform layers, product teams can deliver features continuously without re-building foundational infrastructure.

Ultimately, an AWS landing zone is not merely a multi-account layout—it is the executable blueprint of an enterprise cloud operating model.

| Dimension | Core Landing Zone | Platform Landing Zone | Workload Landing Zones |
| :--- | :--- | :--- | :--- |
| **Primary Mandate** | Govern and constrain | Enable and standardize | Deliver business value |
| **Core Scope** | Identity, perimeter network, SCPs, security baselines, FinOps | Shared compute, data/AI, observability, CI/CD, IaC | Business applications, APIs, and domain data |
| **Ownership** | Cloud Architecture and Security Governance | Platform Engineering and Enablement | Application and Product Teams |
| **Change Cadence** | Low-frequency, tightly controlled | Moderate-frequency, iterative service updates | High-frequency, continuous deployment |
| **Consumers** | Platform services and all AWS accounts | Workload landing zones and engineering teams | End users and business stakeholders |

<center markdown="1">

[![Enterprise AWS Landing Zone Architecture by Nubenetes comparing Core Landing Zone, Platform Landing Zone, and Workload Landing Zones](images/nubenetes_aws_landing_zones_core_vs_platform.jpg)](https://aws.amazon.com/controltower/)

</center>

<center markdown="1">

[![3-Tier Architecture: AWS Security Checklist by Nubenetes](images/nubenetes_aws_3tier_security_checklist.svg)](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)

</center>

> **Architectural Blueprint — 3-Tier Architecture: AWS Security Checklist**: Your database should not know the internet exists. Put **only the External [ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)** in the public subnet (HTTPS `:443` only via **[ACM](https://docs.aws.amazon.com/acm/latest/userguide/acm-overview.html)** + **[AWS WAF](https://docs.aws.amazon.com/waf/latest/developerguide/waf-chapter.html)** managed rules &amp; rate limiting), place the Internal ALB and EC2 in private subnets (`no public IPs`, least-privilege **[IAM Role](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)**, **[SSM Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)** instead of SSH, and **`IMDSv2`**), access **DynamoDB** strictly via a private **[VPC Gateway Endpoint](https://docs.aws.amazon.com/vpc/latest/privatelink/vpc-endpoints-ddb.html)** with table-scoped IAM, **[KMS encryption](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/EncryptionAtRest.html)**, and **[PITR](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/PointInTimeRecovery.html)**, and monitor all tiers with **[CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)**, **[VPC Flow Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)**, **[GuardDuty](https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html)**, and **[CloudWatch alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AlarmThatSendsEmail.html)** — chaining **[Security Group-to-Security Group](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)** rules so each tier trusts only the tier in front of it.

- [==AWS Cloud Adoption Framework (AWS CAF)==](https://aws.amazon.com/cloud-adoption-framework) The AWS Cloud Adoption Framework (AWS CAF) leverages AWS experience and best practices to help you digitally transform and accelerate your business outcomes through innovative use of AWS. AWS CAF identifies specific organizational capabilities that underpin successful cloud transformations. These capabilities provide best practice guidance that helps you improve your cloud readiness. AWS CAF groups its capabilities in six perspectives: Business, People, Governance, Platform, Security, and Operations. Each perspective comprises a set of capabilities that functionally related stakeholders own or manage in the cloud transformation journey. Use the AWS CAF to identify and prioritize transformation opportunities, evaluate and improve your cloud readiness, and iteratively evolve your transformation roadmap.
- [AWS Cloud Adoption Framework (CAF) 3.0 is Now Available](https://aws.amazon.com/blogs/aws/aws-cloud-adoption-framework-caf-3-0-is-now-available)

## AWS re:Post

- [==repost.aws== 🌟](https://repost.aws)
- [AWS re:Post – A Reimagined Q&A Experience for the AWS Community](https://aws.amazon.com/blogs/aws/aws-repost-a-reimagined-qa-experience-for-the-aws-community)
- [infoq.com: Amazon Introduces re:Post, a "Stack Overflow" for AWS](https://www.infoq.com/news/2021/12/amazon-repost-questions-answers)

## Bunch of Images

??? note "Click to expand!"

	<center markdown="1">

	![aws responsability model](images/s3_storage_classes.jfif)

	[![aws responsability model](images/aws_shared_responsability_model.jpg)](https://aws.amazon.com/compliance/shared-responsibility-model)

	[![Most Popular Cloud Platforms with AWS removed for scale](images/most_popular_cloud_platforms.jfif)](https://x.com/okta)

	[![aws rds dashbird](images/dashbird_rds.png)](https://dashbird.io/blog/aws-relational-database-rds)

	</center>

## Videos

<details>
  <summary>Click to expand!</summary>

<center markdown="1">

<iframe width="560" height="315" src="https://www.youtube.com/embed/AYAh6YDXuho" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>

</center>
</details>

## Tweets

<details>
  <summary>Click to expand!</summary>

<center markdown="1">

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">You don&#39;t know how to get started with AWS?<br><br>I can relate!<br>When I started, AWS already offered so much that I literally couldn&#39;t find an entry point.<br><br>If you still feel this way, let me give you a little guide.<br><br>🧵⏬</p>&mdash; Oliver Jumpertz (@oliverjumpertz) <a href="https://twitter.com/oliverjumpertz/status/1379096498592432128?ref_src=twsrc%5Etfw">April 5, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">This is BIG! You can now assign IPv4 and IPv6 prefixes to your ENIs. The net result is that EC2 instances will now support vastly larger number of IP addresses, and managing those addresses will become easier. 1/n<a href="https://t.co/3ilNrFtuAp">https://t.co/3ilNrFtuAp</a></p>&mdash; Joe Magerramov (@_joemag_) <a href="https://twitter.com/_joemag_/status/1418345704964063232?ref_src=twsrc%5Etfw">July 22, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">When we first launched the managed Prometheus service, one of the feedback was about cost of ingestion. We announced a pricing discount up to 84% recently in case you haven&#39;t seen it. <a href="https://t.co/wqioBvSXme">https://t.co/wqioBvSXme</a> <a href="https://t.co/64ezXUg753">pic.twitter.com/64ezXUg753</a></p>&mdash; Jaana Dogan ヤナ ドガン (@rakyll) <a href="https://twitter.com/rakyll/status/1435717610704834566?ref_src=twsrc%5Etfw">September 8, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">💫 AWS VPC 101<br><br>Virtual Private Cloud is a fundamental concept of AWS ☁️<br><br>Let&#39;s explore it together in this thread 🧵👇</p>&mdash; Simon ☁️ (@simonholdorf) <a href="https://twitter.com/simonholdorf/status/1441452612331704321?ref_src=twsrc%5Etfw">September 24, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">📚 AWS 1x1<br><br>ɪᴅᴇɴᴛɪᴛʏ- &amp; ᴀᴄᴄᴇꜱꜱ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ (ɪᴀᴍ) 🔑<br><br>The concepts are crucial &amp; being confident in them is a necessity.<br><br>From basics to advanced concepts 🧵↓</p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1442880455179657219?ref_src=twsrc%5Etfw">September 28, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">AWS Amplify refers to different products.<br><br>You are confused what Amplify exactly is? <br><br>We know that AWS isn&#39;t the best with naming its products so let&#39;s see what Amplify products are exactly out there.<br><br>1/6 <a href="https://t.co/9dUtwpdjPU">pic.twitter.com/9dUtwpdjPU</a></p>&mdash; Sandro Volpic (@sandro_vol) <a href="https://twitter.com/sandro_vol/status/1442762063416283139?ref_src=twsrc%5Etfw">September 28, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Yes, creating your first AWS account with your own credit card feels scary<br><br>• those are your first steps 🚶<br>• you haven&#39;t got much or any hands-on yet 🏗<br>• you&#39;ve read about those expenses horror stories 💥<br><br>but there are a lot of easy ways to get 𝗳𝗿𝗲𝗲 𝗰𝗿𝗲𝗱𝗶𝘁𝘀 ↓</p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1443606717200314370?ref_src=twsrc%5Etfw">September 30, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">☁️ Knowledge - Virtual Private Cloud (VPC)<a href="https://twitter.com/hashtag/AWS?src=hash&amp;ref_src=twsrc%5Etfw">#AWS</a> VPCs are region-scoped. If you want to route traffic between regional resources, you need to set up VPC peering, for example. ✅<a href="https://twitter.com/hashtag/GCP?src=hash&amp;ref_src=twsrc%5Etfw">#GCP</a> VPCs are global-scoped. Traffic between resources is automatically routed across regions. ☑️</p>&mdash; Simon ☁️ (@simonholdorf) <a href="https://twitter.com/simonholdorf/status/1443855193813233664?ref_src=twsrc%5Etfw">October 1, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">A new checkbox appears in the create subnet dialog of the Amazon VPC console... <a href="https://t.co/RroXl07Fe0">pic.twitter.com/RroXl07Fe0</a></p>&mdash; Matthew S. Wilson (msw) (@_msw_) <a href="https://twitter.com/_msw_/status/1463215340536614912?ref_src=twsrc%5Etfw">November 23, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Me: using AWS since 2014, using k8s since 2016, AWS Container Hero, and other fancy-sounding stats.<br><br>Also me: takes 2 hours to get AWS CloudWatch Container Insights (expensive logs and metrics) running on an EKS cluster<br><br>Tech is hard for everybody! Be confident! Full-steam ahead!</p>&mdash; Vlad Ionescu (he/him) (@iamvlaaaaaaad) <a href="https://twitter.com/iamvlaaaaaaad/status/1472212200009961474?ref_src=twsrc%5Etfw">December 18, 2021</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">📚 AWS 1x1 - 𝗖𝗹𝗼𝘂𝗱𝗪𝗮𝘁𝗰𝗵<br><br>Your fully-managed monitoring &amp; observability solution for your AWS services, resources &amp; applications.<br><br>Almost all you need to know ↓</p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1481991504348557313?ref_src=twsrc%5Etfw">January 14, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">𝗔𝗪𝗦 𝗔𝗣𝗜 𝗚𝗮𝘁𝗲𝘄𝗮𝘆 is one of AWS&#39; fully-managed flagship services ⚡ <br><br>All of the important facts &amp; key capabilities that you need to know in a single infographic 🌠 ↓ <a href="https://t.co/uzdqdPMmCs">pic.twitter.com/uzdqdPMmCs</a></p>&mdash; Dashbird.io (@thedashbird) <a href="https://twitter.com/thedashbird/status/1483033704205369344?ref_src=twsrc%5Etfw">January 17, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">&quot;Why do you only focus on <a href="https://x.com/awscloud?ref_src=twsrc%5Etfw">@awscloud</a> instead of other cloud providers? Doesn&#39;t that cut your market to a tiny fraction of the industry?&quot;<br><br>The latest <a href="https://x.com/okta?ref_src=twsrc%5Etfw">@okta</a> report has a chart within that tells the story succinctly. <a href="https://t.co/AkNt1jwUMU">pic.twitter.com/AkNt1jwUMU</a></p>&mdash; Corey Quinn (@QuinnyPig) <a href="https://twitter.com/QuinnyPig/status/1488233622934933504?ref_src=twsrc%5Etfw">January 31, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">In my opinion, IAM is the 𝗺𝗼𝘀𝘁 𝗰𝗼𝗺𝗽𝗹𝗲𝘁𝗲 &amp; 𝗰𝗼𝗺𝗽𝗿𝗲𝗵𝗲𝗻𝘀𝗶𝘃𝗲 service by AWS 🔐<br><br>What&#39;s a 𝗳𝗮𝗰𝘁: the concepts are crucial &amp; being confident in them is a necessity! <a href="https://t.co/MtvOyLjRzS">pic.twitter.com/MtvOyLjRzS</a></p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1488871669024399364?ref_src=twsrc%5Etfw">February 2, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">I don&#39;t know who did this...but It made my day 😂 AWS moving workloads out of Exadata <a href="https://twitter.com/hashtag/HappyWednesday?src=hash&amp;ref_src=twsrc%5Etfw">#HappyWednesday</a> <a href="https://twitter.com/hashtag/CloudHumor?src=hash&amp;ref_src=twsrc%5Etfw">#CloudHumor</a> <a href="https://t.co/vq1CSCyr8b">pic.twitter.com/vq1CSCyr8b</a></p>&mdash; Guillermo Ruiz (@IaaSgeek) <a href="https://twitter.com/IaaSgeek/status/1488799161038389252?ref_src=twsrc%5Etfw">February 2, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">My personal holy grail of database solutions: 𝗗𝘆𝗻𝗮𝗺𝗼𝗗𝗕 ⚡️ <br><br>Sadly, I couldn&#39;t fit all the features &amp; must-knows into a single infographic.<br>There are just too many 💛 <a href="https://t.co/UkLcvH19Cp">pic.twitter.com/UkLcvH19Cp</a></p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1493958661391233026?ref_src=twsrc%5Etfw">February 16, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Today we announced the completion of 16 <a href="https://twitter.com/hashtag/AWS?src=hash&amp;ref_src=twsrc%5Etfw">#AWS</a> Local Zones in the US and plans for 32 more to be built globally. Local Zones offer ultra-low latency at the edge of the cloud—awesome for gaming, streaming, ML, more!<a href="https://t.co/CFHmBI8zrK">https://t.co/CFHmBI8zrK</a></p>&mdash; Adam Selipsky (@aselipsky) <a href="https://twitter.com/aselipsky/status/1494144808083886082?ref_src=twsrc%5Etfw">February 17, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">What&#39;s the fastest way to scale containers on AWS in 2022? <br><br>Is EKS faster than ECS? What&#39;s faster: serverless workers (Fargate) or to serverful workers (EC2)?<br>What about App Runner and Lambda?<br><br>Now we know: <a href="https://t.co/R82caY9nmn">https://t.co/R82caY9nmn</a></p>&mdash; Vlad Ionescu (he/him) (@iamvlaaaaaaad) <a href="https://twitter.com/iamvlaaaaaaad/status/1514234438527643656?ref_src=twsrc%5Etfw">April 13, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">AWS DevOps Tools: (Thread)<br><br>- <a href="https://twitter.com/hashtag/AWS?src=hash&amp;ref_src=twsrc%5Etfw">#AWS</a> provides plenty of managed tools to meet the needs of <a href="https://twitter.com/hashtag/DevOps?src=hash&amp;ref_src=twsrc%5Etfw">#DevOps</a> tools. <a href="https://t.co/MxSIw9N6tZ">pic.twitter.com/MxSIw9N6tZ</a></p>&mdash; Ankit Mehta 🇮🇳🇹🇭 (@ankyitm) <a href="https://twitter.com/ankyitm/status/1538339815355166722?ref_src=twsrc%5Etfw">June 19, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">Just stumbled upon my first cheat sheet for the Solutions Architect Associate 📚<br><br>It&#39;s more of a key-facts collection with a design that would need improvement 🌟<br><br>𝗗𝗶𝘀𝗰𝗹𝗮𝗶𝗺𝗲𝗿: was made for the 𝗦𝗔𝗔-𝗖𝟬𝟮 &amp; I think there&#39;s an upcoming exam update next month! <a href="https://t.co/m3dNE57cpZ">pic.twitter.com/m3dNE57cpZ</a></p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1543915274637905920?ref_src=twsrc%5Etfw">July 4, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

<blockquote class="twitter-tweet"><p lang="en" dir="ltr">A list of small tools with a 𝗯𝗶𝗴 𝗶𝗺𝗽𝗮𝗰𝘁 𝗼𝗻 𝗽𝗿𝗼𝗱𝘂𝗰𝘁𝗶𝘃𝗶𝘁𝘆 when working with AWS 🛠 📈 ↓</p>&mdash; Tobias Schmidt (@tpschmidt_) <a href="https://twitter.com/tpschmidt_/status/1543982797320327169?ref_src=twsrc%5Etfw">July 4, 2022</a></blockquote> <script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>

</center>
</details>

  - [Convert AWS console actions to reusable code with AWS Console-to-Code, now generally available](https://aws.amazon.com/blogs/aws/convert-aws-console-actions-to-reusable-code-with-aws-console-to-code-now-generally-available/?trk=0d3532c8-5f49-4c86-9683-96c2417e9b4b&sc_channel=el) 🌟 - AWS Console-to-Code is now generally available, enabling users to convert AWS console actions and workflows into reusable Infrastructure as Code (IaC) formats like AWS CLI, CloudFormation, and AWS CDK.

## Amazon Bedrock and SageMaker AI
  - **(2026)** [Amazon Bedrock](https://aws.amazon.com/bedrock) 🌟 - AWS's fully managed serverless platform for foundation models, enterprise RAG Knowledge Bases, Guardrails, and multi-agent collaboration without managing underlying GPU infrastructure.
  - **(2026)** [Amazon Bedrock AgentCore](https://aws.amazon.com/bedrock/agentcore) 🌟 - Managed serverless agent runtime on AWS providing persistent session microVMs, built-in memory, identity, code interpreter sandboxes, and native Model Context Protocol (MCP) tool hosting.
  - **(2026)** [Amazon SageMaker AI](https://aws.amazon.com/sagemaker/ai) 🌟 - Fully managed machine learning and foundation model platform featuring SageMaker Unified Studio and SageMaker HyperPod for resilient distributed GPU training on Amazon EKS.
  - **(2026)** [Strands Agents SDK](https://github.com/strands-agents/harness-sdk) 🌟 - AWS open-source model-driven agent harness and SDK for building production AI agents in Python and TypeScript across Amazon Bedrock, AgentCore, and Amazon EKS.
  - **(2026)** [Amazon Bedrock Official Samples](https://github.com/aws-samples/amazon-bedrock-samples) 🌟 - Official AWS reference implementations for Amazon Bedrock covering foundation model inference, Knowledge Bases, Guardrails, and enterprise GenAI architectures.
  - **(2026)** [AI on Amazon EKS Blueprints](https://github.com/awslabs/ai-on-eks) 🌟 - Tested production blueprints, Terraform modules, and Helm stacks for running distributed AI/ML training and vLLM/Ray inference workloads on Amazon Elastic Kubernetes Service (EKS).