# AWS IaC

1. [AWS CloudFormation. Free Templates](#aws-cloudformation-free-templates)
2. [Infrastructure Code Template Generators](#infrastructure-code-template-generators)
    1. [Former2 to generate IaC templates](#former2-to-generate-iac-templates)
3. [Console Recorder for AWS](#console-recorder-for-aws)

## AWS CloudFormation. Free Templates

- [AWS Cloud Formation Release History](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/doc-history.html)
- [All the AWS Resource Types Reference for AWS CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-template-resource-type-ref.html)
- [Introducing Cloud Formation Guard - a new opensource CLI for infrastructure compliance](https://aws.amazon.com/about-aws/whats-new/2020/06/introducing-aws-cloudformation-guard-preview)
    - [AWS CloudFormation Guard](https://github.com/aws-cloudformation/cloudformation-guard) Guard offers a policy-as-code domain-specific language (DSL) to write rules and validate JSON- and YAML-formatted data such as CloudFormation Templates, K8s configurations, and Terraform JSON plans/configurations against those rules.
- [cloudonaut.io: Getting Started with Free Templates for AWS CloudFormation](https://cloudonaut.io/getting-started-with-aws-cf-templates) - [Free Templates for AWS CloudFormation](https://github.com/widdix/aws-cf-templates) - [templates.cloudonaut.io](https://templates.cloudonaut.io/en/stable)
- [Use Git pre-commit hooks to avoid AWS CloudFormation errors](https://aws.amazon.com/es/blogs/infrastructure-and-automation/use-git-pre-commit-hooks-avoid-aws-cloudformation-errors)
- [Introducing a Public Registry for AWS CloudFormation](https://aws.amazon.com/es/blogs/aws/introducing-a-public-registry-for-aws-cloudformation)
- [cloudkatha.com: How to Setup S3 Bucket CORS Configuration using CloudFormation](https://cloudkatha.com/how-to-setup-s3-bucket-cors-configuration-using-cloudformation)
- [cloudkatha.com: How to Configure AWS SQS Dead Letter Queue using CloudFormation](https://cloudkatha.com/how-to-configure-aws-sqs-dead-letter-queue-using-cloudformation)
- [cloudkatha.com: How to Create an S3 Bucket using CloudFormation](https://cloudkatha.com/how-to-create-an-s3-bucket-using-cloudformation)
- [cloudkatha.com: How to use CloudFormation to Create SNS Topic and Subscription](https://cloudkatha.com/how-to-use-cloudformation-to-create-sns-topic-and-subscription)
- [cloudkatha.com: How to Create IAM Role using CloudFormation](https://cloudkatha.com/how-to-create-iam-role-using-cloudformation)
- [luminousmen.com: A very quick introduction to the pain of AWS CloudFormation](https://luminousmen.com/post/a-very-quick-introduction-to-the-pain-of-aws-cloudformation)
- [medium.com/bb-tutorials-and-thoughts: How To Deploy and Run Python APIs on AWS App Runner With CloudFormation](https://medium.com/bb-tutorials-and-thoughts/how-to-deploy-and-run-python-apis-on-aws-app-runner-with-cloudformation-cf9c6fd14cf6) A step by step guide with an example project With GitHub
- [AWS CloudFormation introduces Git management of stacks](https://aws.amazon.com/about-aws/whats-new/2023/11/aws-cloudformation-git-management-stacks)
- [==aws.amazon.com: Generate AWS CloudFormation templates and AWS CDK apps for existing AWS resources in minutes==](https://aws.amazon.com/about-aws/whats-new/2024/02/aws-cloudformation-templates-cdk-apps-minutes)
- [==youtube.com: AWS Cloud Complete Bootcamp Course - CloudFormation | freeCodeCamp 🌟==](https://www.youtube.com/watch?v=zA8guDqfv40)

## Infrastructure Code Template Generators

- [aws.amazon.com: Amazon EC2 announces Spot Blueprints, an infrastructure code template generator to get started with EC2 Spot Instances](https://aws.amazon.com/about-aws/whats-new/2020/12/amazon-ec2-announces-spot-blueprints-an-infrastructure-code-template-generator-to-get-started-with-ec2-spot-instances)

### Former2 to generate IaC templates

- [former2.com](https://former2.com)
- [Accelerate infrastructure as code development with open source Former2](https://aws.amazon.com/blogs/opensource/accelerate-infrastructure-as-code-development-with-open-source-former2)

## Console Recorder for AWS

- [==onecloudplease.com: Console Recorder for AWS==](https://onecloudplease.com/project/console-recorder) **Records actions made in the AWS Management Console and outputs the equivalent CLI / SDK commands and CloudFormation / Terraform templates.**

## AWS CloudFormation
  - **(2026)** [Accelerate your infrastructure deployments by up to 4x with AWS CloudFormation Express mode](https://aws.amazon.com/blogs/aws/accelerate-your-infrastructure-deployments-by-up-to-4x-with-aws-cloudformation-express-mode) 🌟 - AWS introduces CloudFormation Express Mode, a new deployment mode that bypasses full stabilization checks to accelerate iterative resource delivery by up to 4x.

  - **(2026)** [Everything after code, as code](https://www.pulumi.com/blog/everything-after-code-as-code) 🌟 - Architectural synthesis by Joe Duffy introducing Pulumi Delivery and Pulumi Agents to unify post-merge release pipelines and production-to-PR agentic remediation under code.

  - **(2026)** [OpenTofu v1.13.11](https://github.com/opentofu/opentofu/releases/tag/v1.13.11) 🌟 - Latest OpenTofu 1.13.x security and reliability release fixing SSH bastion host key validation, bounding network mirror metadata reads, and resolving provider parallelization regressions.

## OpenTofu
  - **(2026)** [OpenTofu v1.12.13](https://github.com/opentofu/opentofu/releases/tag/v1.12.13) 🌟 - Security backport release for OpenTofu 1.12.x upgrading the Go toolchain for GO-2026-6859, fixing SSH bastion host key handling, and hardening network mirror downloads.
  - **(2026)** [OpenTofu v1.13.10](https://github.com/opentofu/opentofu/releases/tag/v1.13.10) 🌟 - Security and bug-fix patch for OpenTofu 1.13.x upgrading Go to 1.27.4 (GO-2026-6859), fixing tofu test module overrides, and stabilizing experimental Symbol Libraries.
  - **(2026)** [OpenTofu v1.13.9](https://github.com/opentofu/opentofu/releases/tag/v1.13.9) 🌟 - Targeted patch release for OpenTofu 1.13.x fixing a local backend state persistence bug when an initial apply crashes.
  - **(2026)** [OpenTofu v1.12.12 Release](https://github.com/opentofu/opentofu/releases/tag/v1.12.12) 🌟 - Patch release in the OpenTofu v1.12 series resolving a local backend state persistence bug after an initial apply crash.
  - **(2026)** [OpenTofu v1.13.8 Release](https://github.com/opentofu/opentofu/releases/tag/v1.13.8) 🌟 - Bugfix release in the OpenTofu v1.13 series fixing a state encryption panic and restoring the -v CLI version alias.

## Terraform
  - **(2026)** [terraform-aws-eks v21.30.2](https://github.com/terraform-aws-modules/terraform-aws-eks/releases/tag/v21.30.2) 🌟 - Patch release guarding cluster resource references with local.create and simplifying ami_type null checks when conditional EKS cluster creation is disabled.
  - **(2026)** [terraform-aws-eks v21.30.1](https://github.com/terraform-aws-modules/terraform-aws-eks/releases/tag/v21.30.1) 🌟 - Patch release adding Bottlerocket NVIDIA FIPS AMI types to EKS node group user data and AWS SSM parameter lookup maps.
  - **(2026)** [terraform-aws-eks v21.30.0](https://github.com/terraform-aws-modules/terraform-aws-eks/releases/tag/v21.30.0) 🌟 - Minor feature release adding support for EC2 placement.group_id on EKS node group launch templates for low-latency and distributed workloads.
  - **(2026)** [indent-com/terrafound](https://github.com/indent-com/terrafound) 🌟 - Apache-2.0 CLI and Agent Skill that rebuilds lost Terraform/OpenTofu/HCP Terraform state from `.tf` code, CI logs, and read-only AWS API lookups, including state-only `random_password`/variable recovery and safe S3 push.
