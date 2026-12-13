---
type: curation-hub
okf_version: "0.3"
name: "AWS IaC"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 22
fresh_2025_2026_count: 4
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/aws-iac.md"
description: "Curated, AI-ranked AWS IaC resources for the 2026 Cloud Native architect: top-tier tools, guides and references (Cloud Providers (Hyperscalers))."
---
# AWS IaC

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/aws-iac/).

!!! info "Architectural Context"
    Detailed reference for AWS IaC in the context of Cloud Providers (Hyperscalers).

## AWS Cloudformation

  - **(2026)** [Everything after code, as code](https://www.pulumi.com/blog/everything-after-code-as-code) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural synthesis by Joe Duffy introducing Pulumi Delivery and Pulumi Agents to unify post-merge release pipelines and production-to-PR agentic remediation under code.
  - **(2026)** [Accelerate your infrastructure deployments by up to 4x with AWS CloudFormation Express mode](https://aws.amazon.com/blogs/aws/accelerate-your-infrastructure-deployments-by-up-to-4x-with-aws-cloudformation-express-mode) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Accelerate your infrastructure deployments by up to 4x with AWS CloudFormation Express mode covering AWS CloudFormation in AWS IaC (aws.amazon.com).
## AWS Cloudformation. Free Templates

  - [All the AWS Resource Types Reference for AWS CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-template-resource-type-ref.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for All the AWS Resource Types Reference for AWS CloudFormation covering AWS CloudFormation. Free Templates in AWS IaC (docs.aws.amazon.com).
  - [AWS Cloud Formation Release History](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/doc-history.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for AWS Cloud Formation Release History covering AWS CloudFormation. Free Templates in AWS IaC (docs.aws.amazon.com).
## Cloud Computing

### AWS

#### Infrastructure As Code

  - **(2022)** [youtube.com: AWS Cloud Complete Bootcamp Course - CloudFormation | freeCodeCamp 🌟](https://www.youtube.com/watch?v=zA8guDqfv40)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive, open-access video bootcamp by freeCodeCamp focusing on AWS CloudFormation. Teaches declarative resource provisioning, nested templates, drift detection, and deployment strategies for managing large AWS architectures as code.
## Infrastructure As Code (1)

### Automated Generation

#### AWS Resource Importers

  - **(2025)** [**former2.com**](https://former2.com) <span class='md-tag md-tag--warning'>[JAVASCRIPT CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Former2 is an industry-standard open-source browser utility that imports active AWS configurations and outputs valid CloudFormation, Terraform, or AWS CDK structures. Running client-side to protect credentials, it simplifies migrating manually provisioned resources into structured Git repositories.
  - **(2022)** [Accelerate infrastructure as code development with open source Former2](https://aws.amazon.com/blogs/opensource/accelerate-infrastructure-as-code-development-with-open-source-former2)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This AWS blog post reviews the integration of Former2 into migration workflows. It demonstrates how to securely parse live AWS API parameters to generate accurate, deployable templates for complex networking configurations and database deployments.
#### Compute Orchestration

  - **(2020)** [aws.amazon.com: Amazon EC2 announces Spot Blueprints, an infrastructure code template generator to get started with EC2 Spot Instances](https://aws.amazon.com/about-aws/whats-new/2020/12/amazon-ec2-announces-spot-blueprints-an-infrastructure-code-template-generator-to-get-started-with-ec2-spot-instances)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Amazon Spot Blueprints is a specialized generator that produces optimized CloudFormation or Terraform configurations for running workloads on EC2 Spot Instances. It helps teams deploy cost-effective, auto-scaling environments following AWS best practices.
#### Recording Tools

  - **(2022)** [onecloudplease.com: Console Recorder for AWS](https://onecloudplease.com/project/console-recorder) <span class='md-tag md-tag--warning'>[JAVASCRIPT CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Console Recorder for AWS is a developer browser extension that records API actions within the AWS Console and translates them into Terraform or CloudFormation scripts. It provides a quick way to generate code while manually configuring resources for prototyping.
### Cloudformation

#### Automated Generation (1)

  - **(2024)** [aws.amazon.com: Generate AWS CloudFormation templates and AWS CDK apps for existing AWS resources in minutes](https://aws.amazon.com/about-aws/whats-new/2024/02/aws-cloudformation-templates-cdk-apps-minutes)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — This AWS updates overview introduces native tooling that scans active AWS infrastructures and outputs valid CloudFormation templates or CDK setups. It simplifies bringing legacy, manually configured environments under unified infrastructure-as-code management.
#### Compliance and Policy

  - **(2020)** [Introducing Cloud Formation Guard - a new opensource CLI for infrastructure compliance](https://aws.amazon.com/about-aws/whats-new/2020/06/introducing-aws-cloudformation-guard-preview) <span class='md-tag md-tag--warning'>[RUST CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — AWS CloudFormation Guard is an open-source policy-as-code evaluation engine designed to inspect JSON, YAML, and HCL configurations. Using a simple domain-specific language, it allows developers to write rules to prevent non-compliant resources from being deployed, integrating easily into CI/CD pipelines.
#### Criticism and Analysis

  - **(2021)** [luminousmen.com: A very quick introduction to the pain of AWS CloudFormation](https://luminousmen.com/post/a-very-quick-introduction-to-the-pain-of-aws-cloudformation)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An objective critique analyzing the structural drawbacks of CloudFormation, including deployment delays, unhelpful rollbacks, and lack of client-side validation. It advises platform engineering teams on managing these pain points or transitioning to modern programmatic alternatives.
#### Gitops Integrations

  - **(2023)** [AWS CloudFormation introduces Git management of stacks](https://aws.amazon.com/about-aws/whats-new/2023/11/aws-cloudformation-git-management-stacks)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — AWS CloudFormation native Git integration allows deployment stacks to synchronize directly with repositories in GitHub, GitLab, and Bitbucket. This feature simplifies continuous delivery of infrastructure, reducing dependencies on third-party CI pipelines.
#### Identity and Access Management

  - **(2022)** [cloudkatha.com: How to Create IAM Role using CloudFormation](https://cloudkatha.com/how-to-create-iam-role-using-cloudformation) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This tutorial covers how to write secure IAM roles with trust relationships and inline permissions policies using CloudFormation. It helps developers enforce least-privilege configurations for cross-service authentication.
#### Messaging Configuration

  - **(2022)** [cloudkatha.com: How to Configure AWS SQS Dead Letter Queue using CloudFormation](https://cloudkatha.com/how-to-configure-aws-sqs-dead-letter-queue-using-cloudformation) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This hands-on guide details how to configure resilient AWS SQS messaging architectures, with a focus on provisioning dedicated SQS Dead Letter Queues (DLQs) using CloudFormation. Explains configuration properties like RedrivePolicies and maxReceiveCount settings.
  - **(2022)** [cloudkatha.com: How to use CloudFormation to Create SNS Topic and Subscription](https://cloudkatha.com/how-to-use-cloudformation-to-create-sns-topic-and-subscription) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This developer guide explains how to define and deploy AWS SNS topics and subscribe target endpoints using CloudFormation. It provides clear configurations for setting up decoupled, event-driven publish-subscribe messaging systems.
#### Pre-commit Hooks

  - **(2021)** [Use Git pre-commit hooks to avoid AWS CloudFormation errors](https://aws.amazon.com/es/blogs/infrastructure-and-automation/use-git-pre-commit-hooks-avoid-aws-cloudformation-errors)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This AWS systems guide walks through integrating static scanners like cfn-lint, cfn-nag, and validation rules directly into git pre-commit hooks. It helps catch syntax errors and non-compliant configurations early, improving commit quality.
#### Registries

  - **(2021)** [Introducing a Public Registry for AWS CloudFormation](https://aws.amazon.com/es/blogs/aws/introducing-a-public-registry-for-aws-cloudformation) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The AWS CloudFormation Public Registry simplifies resource discovery, allowing platform engineers to deploy third-party resource models directly within stacks. It eliminates the need for complex, custom lambda triggers when integrating external APIs or monitoring tools.
#### Starter Templates

  - **(2021)** [cloudonaut.io: Getting Started with Free Templates for AWS CloudFormation](https://cloudonaut.io/getting-started-with-aws-cf-templates)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This architectural guide demonstrates how to deploy production-grade AWS workloads using highly optimized, open-source CloudFormation templates. It details robust configurations for basic networks (VPC), load balancing, and secure compute platforms, ensuring teams avoid common security missteps.
#### Storage Configuration

  - **(2022)** [cloudkatha.com: How to Create an S3 Bucket using CloudFormation](https://cloudkatha.com/how-to-create-an-s3-bucket-using-cloudformation) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A foundational tutorial detailing the YAML patterns required to create and lock down basic AWS S3 buckets inside CloudFormation templates. It details parameters for versioning rules, basic access controls, and server-side encryption.
  - **(2022)** [cloudkatha.com: How to Setup S3 Bucket CORS Configuration using CloudFormation](https://cloudkatha.com/how-to-setup-s3-bucket-cors-configuration-using-cloudformation) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A practical step-by-step developer tutorial outlining how to declare and format AWS S3 Bucket CORS rules using declarative CloudFormation YAML schemas. Explains proper syntax structures for configuring origins, allowed methods, headers, and security metrics.
### State Management

#### State Recovery And HCP Migration

  - **(2026)** [**indent-com/terrafound**](https://github.com/indent-com/terrafound) <span class='md-tag md-tag--info'>⭐ 15</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-b94303c9" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 8 L 10 10 L 20 11 L 30 3 L 40 10 L 50 12" fill="none" stroke="url(#spark-grad-b94303c9)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="12" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--primary'>[AGENT-SKILLS]</span> <span class='md-tag md-tag--primary'>[AWS]</span> <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag md-tag--primary'>[TERRAFORM]</span> — Rebuilds lost Terraform, OpenTofu, and HCP Terraform state files strictly read-only from existing `.tf` code, CI plan logs, prior state snapshots, 90+ config rules, and AWS read-only API lookups without running `apply` or modifying HCL sources. Uses multi-pass `import {}` plan capture plus marker-value diffing to recover state-only `random_password` secrets and HCP workspace variables without forcing credential rotation. Includes `terrafound push` for safe migration to encrypted S3 state backends (`use_lockfile = true`) and a bundled `skills/terrafound/SKILL.md` workflow for AI coding agents.

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [Terraform](./terraform.md) | [DevSecOps](./devsecops.md)

