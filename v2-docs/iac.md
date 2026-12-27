---
type: curation-hub
okf_version: "0.3"
name: "Infrastructure Provisioning. Infra Management Tools. IaC Infrastructure as Code"
dimension: "Hardened Infrastructure"
resource_count: 81
fresh_2025_2026_count: 40
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/iac.md"
description: "Top IaC resources for 2026, AI-ranked: Awesome Sysadmin, DevOps Roadmap for 2026 and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# Infrastructure Provisioning. Infra Management Tools. IaC Infrastructure as Code

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Hardened%20Infrastructure" title="Explore all Hardened Infrastructure categories">Hardened Infrastructure</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>81</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>40</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-iac-provisioning-control-planes-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso">📐 3 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 81 Links ↓</a><a class="v2-intel-v1" href="/v1/iac/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLVaF5eQPP4Uc">Terraform &amp; Azure DevOps (26-Part)</a> · <a href="https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM">Azure Verified Modules (AVM) Labs</a> · <a href="https://www.youtube.com/playlist?list=PLIft90MRSSsI">Entra Resource Policy &amp; Terraform</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

## Architectural Blueprint: Imperative vs. Declarative Cloud Infrastructure Automation

!!! info "From Running Sequential Commands to Maintaining Desired Infrastructure State"
    Two automation approaches can create the exact same cloud infrastructure, yet they operate fundamentally differently. **Imperative automation** focuses on **how** to perform the task (`Create VM → Install Software → Configure Network`), whereas **declarative Infrastructure as Code (`IaC`)** defines **what** should exist (`"3 virtual machines with these configurations"`), checks **[managed state](https://developer.hashicorp.com/terraform/language/state)**, previews changes via **[`terraform plan`](https://developer.hashicorp.com/terraform/cli/commands/plan)**, and reconciles toward the target state with **[`terraform apply`](https://developer.hashicorp.com/terraform/cli/commands/apply)**.

| Dimension | 1. Imperative Automation (`How`) | 2. Declarative Automation (`What`) | Practical Engineering Guidance |
| :--- | :--- | :--- | :--- |
| **Core Mental Model** | Tell the system **what steps to run** and in what exact sequence | Describe **the desired end state** of managed infrastructure resources | Shift production environments from command sequences to state definitions |
| **Execution Example** | Run `az vm create` → `apt-get install` → `az network vnet create` | Define `3 VMs` in HCL / templates; engine computes diff against `.tfstate` | Imperative lacks built-in drift diff if step 2 fails mid-script |
| **Representative Tooling** | **[Azure CLI](https://learn.microsoft.com/en-us/cli/azure/what-is-azure-cli)** · **[AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-welcome.html)** · **[Google Cloud CLI](https://cloud.google.com/sdk/gcloud)** · Bash / PowerShell | **[Terraform](https://developer.hashicorp.com/terraform/docs)** · **[OpenTofu](https://opentofu.org/docs/)** · **[AWS CloudFormation](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html)** · **[Azure Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** | Combine both cleanly instead of forcing CLI diagnostics into IaC |
| **Review and Change Control** | Scripts execute live mutations immediately unless wrapped in custom guards | **`terraform plan`** previews changes; **`terraform apply`** executes after approval | Enables Git version control, PR diffs, and audit trails across teams |
| **Best Used For** | One-off operational tasks, live incident troubleshooting, ad-hoc queries | Repeatable Dev/Staging/Prod environments, multi-team review, consistency | Keep day-1 baselines &amp; upgrades declarative; keep break-glass CLI read-first |

!!! warning "Multi-Cloud Support Does Not Mean Identical Infrastructure"
    Using **[Terraform](https://developer.hashicorp.com/terraform/docs)** or **[OpenTofu](https://opentofu.org/docs/)** gives teams a consistent workflow (`Git PR → terraform plan → approval → terraform apply`) across cloud providers, **not** identical cloud manifests. AWS, Microsoft Azure, and Google Cloud each expose distinct resource schemas, identity models, networking constraints, and configuration requirements.

<center markdown="1">

[![Imperative vs. Declarative Cloud Infrastructure Automation by Nubenetes comparing Sequential CLI/Bash Steps against Terraform Plan/Apply and State Drift Reconciliation](/images/nubenetes_imperative_vs_declarative_iac_automation.svg){: width="1600" height="1080" }](https://developer.hashicorp.com/terraform/language/state)

</center>

*Cross-Linked Hubs: [Terraform Enterprise Blueprint (AVM, DevSecOps &amp; Managed DevOps Pools)](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure) · [Multi-Cloud 3-Tier Security](aws.md#architectural-blueprint-aws-3-tier-architecture-security-checklist) · [Microsoft Azure](azure.md) · [Google Cloud Platform](GoogleCloudPlatform.md).*

## Architectural Blueprint: IaC Provisioning Control Planes (Terraform and OpenTofu vs. Crossplane vs. Kro, ACK and ASO)

!!! info "Push-Based CI/CD State Machines vs. Pull-Based Continuous Kubernetes Reconciliation"
    Modern platform engineering does not ask **"Terraform or Crossplane?"** — it separates **Day-0 foundation provisioning** from **Day-2 self-service application infrastructure**. **[Terraform](https://developer.hashicorp.com/terraform/docs)** / **[OpenTofu](https://opentofu.org/docs/)** execute push-based `plan → review → apply` state machines ideal for bootstrapping accounts, VPCs, and clusters, whereas **[Crossplane (CNCF Graduated)](https://www.cncf.io/projects/crossplane/)** and vendor-native Kubernetes controllers (**Kro**, **AWS ACK**, **Azure ASO**, **GCP Config Connector**) continuously reconcile cloud APIs from Kubernetes CRDs (`24/7` drift healing) inside GitOps loops.

<center markdown="1">

[![IaC Control Planes Compared — Terraform and OpenTofu vs. Crossplane vs. Kro, ACK and ASO by Nubenetes](/images/nubenetes_terraform_vs_crossplane_control_planes.svg){: width="1600" height="1120" }](/images/nubenetes_terraform_vs_crossplane_control_planes.svg)

</center>

### Provisioning Control Planes Comparison Matrix

| Dimension | Terraform / OpenTofu (`Push CI/CD`) | Crossplane (`CNCF Graduated · Pull K8s`) | Kro + ACK / ASO / KCC (`Cloud-Native CRDs`) |
| :--- | :--- | :--- | :--- |
| **Execution Trigger** | Git PR → CI runner runs `plan` / `apply` | Always-on K8s controller reconciles `Claim` CRDs | Always-on K8s controller reconciles resource CRDs |
| **Drift Detection** | On next CI run (or scheduled drift detection) | Continuous (`24/7` reconcile loop auto-reverts console edits) | Continuous (`24/7` reconcile loop via vendor controller) |
| **Bootstrap Dependency** | Zero — bootstraps the very first cluster &amp; VPC | Requires an existing management Kubernetes cluster | Requires an existing management Kubernetes cluster |
| **Platform Composition** | Terraform / OpenTofu reusable Modules &amp; Stacks | **`XRD` + `Composition`** (clean developer `Claim` APIs) | **`Kro ResourceGraphDefinition`** with pure CEL DAGs |
| **Multi-Cloud Abstraction** | Consistent workflow across providers (different HCL schemas) | Can expose a single internal `Claim` schema across clouds | Deliberately cloud-specific `1:1` cloud API schemas |
| **Best Production Role** | **Day-0 Foundations**: Org IAM, VPC/VNet, KMS, GKE/EKS/AKS | **Day-2 Multi-Cloud IDP**: Backstage self-service databases/queues | **Day-2 Single-Cloud Lean Stack**: minimal CRD footprint |

### Production Golden Rule: Keep Ownership Boundaries Strictly Mutually Exclusive

1. **Use Terraform / OpenTofu for Day-0 Foundations**: Networks, firewalls, IAM roots, DNS zones, KMS keys, and Kubernetes clusters belong in GitHub Actions / Pipelines with explicit `terraform plan` peer approval before changes hit production.
2. **Use Crossplane or Kro + ACK / ASO for Day-2 App Resources**: Expose pre-governed application databases, queues, object buckets, and workload identities as GitOps-synced YAML alongside each microservice's `Deployment` and `HTTPRoute`.
3. **Never Share Ownership of One Resource**: Do not let both Terraform and Crossplane reconcile the same bucket, VPC, or database — conflicting state controllers will fight continuously.

### Minimal Production Manifest: Crossplane Claim vs. Kro ResourceGraphDefinition

```yaml
# Option A: Developer-facing Crossplane Claim (Day-2 self-service behind platform policy)
apiVersion: database.platform.example/v1alpha1
kind: AppPostgreSQL
metadata:
  name: orders-db
  namespace: checkout
spec:
  parameters:
    storageGB: 50
    highAvailability: true
---
# Option B: Lightweight Kro ResourceGraphDefinition bundling K8s + ACK/ASO CRDs
apiVersion: kro.run/v1alpha1
kind: ResourceGraphDefinition
metadata:
  name: service-with-bucket
spec:
  schema:
    apiVersion: v1alpha1
    kind: ServiceStorage
    spec:
      name: string
  resources:
    - id: deployment
      template:
        apiVersion: apps/v1
        kind: Deployment
        metadata:
          name: ${schema.spec.name}
```

*What to Notice:* Platform teams define guardrails (encryption, private endpoints, tagging) inside the **Crossplane `Composition`** or **`Kro` `ResourceGraphDefinition`**, while developers only consume clean, policy-compliant YAML claims synced by GitOps — leaving Day-0 VPCs and clusters untouched under Terraform.

### Official Documentation and References

- **[Terraform Documentation](https://developer.hashicorp.com/terraform/docs)** &amp; **[OpenTofu Documentation](https://opentofu.org/docs/)** — Declarative state-driven infrastructure provisioning and `plan`/`apply` workflows.
- **[Crossplane Documentation](https://docs.crossplane.io/latest/)** &amp; **[CNCF Crossplane Project](https://www.cncf.io/projects/crossplane/)** — CNCF Graduated Kubernetes-native control plane framework (`XRD`, `Composition`, `Claim`).

*Cross-Linked Hubs: [Terraform and AVM Enterprise Blueprint](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure) · [Zero-Click-Ops GitOps Platform](gitops.md#architectural-blueprint-zero-click-ops-ci-and-cd-gitops-backstage-jenkins-job-dsl-and-argo-cd) · [Managed Kubernetes vs. Serverless](managed-kubernetes-in-public-cloud.md).*

## Architectural Blueprint: AI Agents Writing IaC — Do Engineers Still Need to Understand Bicep, Terraform and Multi-Cloud IaC?

!!! info "Offload Syntax Memorization — Never Offload Architectural Critique, Blast-Radius Review or Unchecked Applies"
    When experienced cloud architects go six or more months without hand-writing **[Azure Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** or **[Terraform](https://developer.hashicorp.com/terraform/language/validate)** because coding agents author every template, the central platform question shifts from *"How fast can we memorize syntax?"* to *"How much of the code must engineers still understand?"* The operational answer is unambiguous: **you no longer need to memorize every ARM `apiVersion`, HCL meta-argument, or nested loop — but you must understand enough architecture, state mechanics, and failure modes to challenge over-engineered AI code** (*"Why did you build it this way? Simplify this module."*), evaluate blast radius (`what-if`, `.tfplan`, `preview`, `Change Set`), keep deterministic Policy-as-Code gates strictly enforced, and maintain production IaC during P1 outages when AI tooling is unavailable.

<center markdown="1">

[![AI Agents Writing IaC: Do Engineers Still Need to Understand Bicep, Terraform and Multi-Cloud IaC? by Nubenetes](/images/nubenetes_ai_agents_writing_iac_comprehension_bicep_terraform.svg){: width="1600" height="1120" }](/images/nubenetes_ai_agents_writing_iac_comprehension_bicep_terraform.svg)

</center>

### Multi-IaC Abstraction Matrix: "Pick Your Poison" Across 5 IaC Families

| IaC Solution and State Model | What AI Agents Accelerate | High-Risk AI Failure Modes | What Engineers Must Critique | Mandatory Deterministic CI Gates |
| :--- | :--- | :--- | :--- | :--- |
| **[Azure Bicep](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** (`ARM-Native DSL`, stateless client, **[Deployment Stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)**) | ARM JSON to Bicep conversion, **[AVM](https://azure.github.io/Azure-Verified-Modules/)** module wiring, parameter files, repetitive role assignments | Stale ARM `apiVersion` dates, wrong `existing` resource scope, omitted Deployment Stack deny-settings, noisy `what-if` assumptions | Resource scope boundaries, deny-settings, idempotency, least-privilege RBAC, and SKU FinOps cost | **[Bicep Linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)** (`bicep build`), **[PSRule for Azure](https://github.com/Azure/PSRule.Rules.Azure)**, **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**, **[`what-if`](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)** |
| **[Terraform](https://developer.hashicorp.com/terraform/cli/commands/plan) and [OpenTofu](https://opentofu.org/docs/)** (Multi-cloud HCL, managed `.tfstate` graph) | Resource scaffolding, `v3 → v4` provider upgrades, variable/output plumbing, draft **[`terraform test`](https://developer.hashicorp.com/terraform/language/tests)** suites | Accidental `force replacement` diffs, broken state refactors missing `moved {}` blocks, broad IAM/RBAC fixes to silence `403`, mixed provider schemas | Exact saved `.tfplan` replacement/destroy lines, state isolation, `prevent_destroy` / `moved {}`, and pinned versions | `terraform validate`, `TFLint`, **[`terraform test`](https://developer.hashicorp.com/terraform/language/tests)**, **[Checkov](https://www.checkov.io/)**, **[Trivy](https://trivy.dev/docs/latest/scanner/misconfiguration/)**, saved `.tfplan` |
| **[Pulumi](https://www.pulumi.com/docs/iac/guides/testing/) and [AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/testing.html)** (TypeScript, Python, Go, C#; typed synthesis) | Strongly typed component classes, boilerplate unit tests, rapid API glue and migration from static templates | Over-abstracted OOP wrappers, `Output&lt;T&gt;` async ordering bugs, non-deterministic loops or external calls during synth | Abstraction simplicity (*cut unnecessary layers*), synth determinism, IAM grants, and dependency cycles | `pulumi preview` / `cdk diff`, Jest/pytest mocks, **[Pulumi Policy as Code (`CrossGuard`)](https://www.pulumi.com/docs/discovery-governance/concepts/policy-as-code/)**, **[AWS CDK Testing](https://docs.aws.amazon.com/cdk/v2/guide/testing.html)** (`cdk-nag`) |
| **[Crossplane](https://docs.crossplane.io/latest/) and Kro (`ACK` / `ASO`)** (Kubernetes `24/7` pull-based reconcile loop) | `XRD`, `Composition`, and `Claim` YAML scaffolds, CEL field mappings, developer portal schema generation | Runaway `24/7` reconcile storms from buggy Compositions, `deletionPolicy: Delete` on stateful data, dual ownership fighting Terraform | Single-owner boundaries (never share a resource with Terraform), deletion policies, and patch safety | `crossplane render`, K8s admission policies (**[OPA](https://www.openpolicyagent.org/docs)** / Kyverno / CEL), read-only GitOps PR reviews |
| **AWS CloudFormation** (Managed YAML/JSON stacks, Change Sets) | Large template generation, parameter mapping, nested stack boilerplate, `StackSets` fan-out configs | Context-window truncation in verbose YAML, broken `Fn::Sub` / `Ref` intrinsics, unsafe `DeletionPolicy: Delete`, ignored drift | Intrinsic resolution, rollback safety, stateful resource retention policies, and manual console drift | `cfn-lint`, `cfn-guard`, **[OPA](https://www.openpolicyagent.org/docs)**, mandatory `Change Set` review before execution |

### The 4-Tier IaC Comprehension Framework

1. **Offload Syntax and Boilerplate to AI Agents**: Let coding agents draft repetitive resource blocks, migrate legacy ARM JSON or `azurerm` v3 HCL, generate tagging/naming conventions, and seed initial test files — freeing engineers to focus on topology and risk.
2. **Preserve Human Architectural Critique**: An engineer who cannot read the generated IaC cannot challenge it. Asking *"Why did you build this abstraction?"* or *"That is overcomplicated — simplify it"* routinely catches redundant modules, leaky network paths, and unnecessary cloud resources before merge.
3. **Never Trust LLM Self-Review — Enforce Deterministic CI Gates**: Syntax validity does not equal security approval. Require linters, Policy-as-Code scanners (**[PSRule](https://github.com/Azure/PSRule.Rules.Azure)**, **[Azure Policy](https://learn.microsoft.com/en-us/azure/governance/policy/overview)**, **[Checkov](https://www.checkov.io/)**, **[Trivy](https://trivy.dev/docs/latest/scanner/misconfiguration/)**, **[OPA](https://www.openpolicyagent.org/docs)**), native IaC tests, and preview artifacts (`what-if`, saved `.tfplan`, `pulumi preview`, `Change Set`) to pass before a human signs off.
4. **Maintain Break-Glass Resilience When AI Is Offline**: During a P1 outage, provider rate limit, or AI service disruption, teams must still read state graphs, isolate blast radius, and patch or roll back IaC safely using official docs and deterministic CLI tooling.

### Minimal Multi-IaC PR Verification Gate (Bicep and Terraform / OpenTofu)

```yaml
# Conceptual PR CI verification gate (placeholder values only — zero blind applies)
name: ai-iac-pr-gate
on:
  pull_request:
    paths: ["infra/bicep/**", "infra/terraform/**"]
jobs:
  verify-bicep:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: az bicep build --file infra/bicep/main.bicep
      - run: az deployment group what-if --resource-group rg-placeholder-dev --template-file infra/bicep/main.bicep
      # Pair with Azure/ps-rule-assert (PSRule for Azure) and required PR human reviewer
  verify-terraform:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: terraform -chdir=infra/terraform init -backend=false
      - run: terraform -chdir=infra/terraform validate
      - run: terraform -chdir=infra/terraform test
      - run: trivy config --exit-code 1 infra/terraform
      # Generate & save reviewed .tfplan under OIDC before gated human approval
```

*What to Notice:* AI accelerates drafting by an order of magnitude, yet the sharpest production outages stem from **silent assumptions** — a Terraform refactor missing a `moved {}` block that triggers `force replacement`, a Bicep template missing Deployment Stack deny-settings or targeting the wrong `existing` scope, an over-permissive RBAC role added to bypass a `403`, or an overly clever Pulumi/CDK wrapper no one can debug at 03:00. Treat AI-authored IaC with the exact same scrutiny as any human PR, require named reviewer sign-off on preview diffs, and never allow unchecked agents to apply straight to production.

### Official Documentation and References (1)

- **[Azure Bicep Overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/overview)** · **[Bicep `what-if` Operation](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deploy-what-if)** · **[Azure Deployment Stacks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/deployment-stacks)** · **[Bicep Linter](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/linter)** · **[Bicep Best Practices](https://learn.microsoft.com/en-us/azure/azure-resource-manager/bicep/best-practices)** — Microsoft declarative Azure IaC authoring, preview, lifecycle protection, and linting.
- **[Azure Verified Modules (`AVM`)](https://azure.github.io/Azure-Verified-Modules/)** · **[PSRule for Azure](https://github.com/Azure/PSRule.Rules.Azure)** · **[Azure Policy Overview](https://learn.microsoft.com/en-us/azure/governance/policy/overview)** — Standardized Bicep/Terraform baselines and Azure-native Policy-as-Code verification.
- **[Terraform `validate`](https://developer.hashicorp.com/terraform/language/validate)** · **[Terraform Native Tests (`terraform test`)](https://developer.hashicorp.com/terraform/language/tests)** · **[Terraform `plan`](https://developer.hashicorp.com/terraform/cli/commands/plan)** · **[OpenTofu Documentation](https://opentofu.org/docs/)** — Declarative state verification, native test execution, and open-source portability.
- **[Pulumi Testing Guide](https://www.pulumi.com/docs/iac/guides/testing/)** · **[Pulumi Policy as Code (`CrossGuard`)](https://www.pulumi.com/docs/discovery-governance/concepts/policy-as-code/)** · **[AWS CDK Testing Guide](https://docs.aws.amazon.com/cdk/v2/guide/testing.html)** · **[Crossplane Documentation](https://docs.crossplane.io/latest/)** — General-purpose IaC unit/policy testing and Kubernetes-native control-plane reconciliation.
- **[Checkov](https://www.checkov.io/)** · **[Trivy Misconfiguration Scanner](https://trivy.dev/docs/latest/scanner/misconfiguration/)** · **[Open Policy Agent (`OPA`)](https://www.openpolicyagent.org/docs)** — Static IaC security and cross-stack Policy-as-Code enforcement.

*Cross-Linked Hubs: [AVM, Terraform and AI-Generated IaC Governance](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure) · [Multi-Region Azure Terraform and Simulated Stacks](terraform.md#architectural-blueprint-multi-region-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization) · [Pulumi](pulumi.md) · [Microsoft Azure](azure.md) · [Multi-Agent Read-Only GitOps](gitops.md#architectural-blueprint-multi-agent-kubernetes-and-iac-operations-zero-direct-production-write-under-gitops) · [Software Engineer vs. AI Engineer](ai-engineering.md#architectural-blueprint-software-engineer-vs-ai-engineer-deterministic-code-vs-probabilistic-systems).*

## Architectural Blueprint: Self-Service Azure Platform Engineering Lab — GitHub OIDC, Terraform Golden Paths and Two-Pass Verified Teardown

!!! info "End-to-End Environment Lifecycle Engineering: Request, Golden Path, Observe and Verified Teardown"
    Most platform engineering demos stop at `terraform apply`. The open-source, **MIT-licensed [`Jamonygr/azure-platform-engineering-lab`](https://github.com/Jamonygr/azure-platform-engineering-lab)** (paired with its step-by-step **[Hands-On Lab Wiki and Guides](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md)**) models the **entire disposable environment lifecycle** from a developer's GitHub Actions request through application repository generation, secretless **[Microsoft Entra Workload Identity Federation (OIDC)](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)**, policy-checked **Terraform `1.15.8`** (`azurerm 4.80.0`) provisioning across **three golden paths**, bounded TTL expiry, and **two-pass verified Azure teardown before GitHub repository deletion**. One central invariant ties everything together: *the controller never deletes a generated GitHub repository until Azure state, tracked resources, resource groups (including AKS node RG), and Azure Resource Graph tag queries prove absence twice.*

<center markdown="1">

[![Self-Service Azure Platform Engineering Lab: GitHub OIDC, 3 Golden Paths and Verified Teardown by Nubenetes](/images/nubenetes_azure_platform_engineering_lab_golden_paths.svg){: width="1600" height="1120" }](/images/nubenetes_azure_platform_engineering_lab_golden_paths.svg)

</center>

### Three Golden Paths Architecture and Governance Matrix

All three versioned Terraform roots share one common contract: validated EU regions (`westeurope`, `northeurope`, `germanywestcentral`), a `UUIDv7` environment ID, bounded TTL (`4`, `8`, `24` default, `48`, or `72` hours), immutable ownership/expiry tags, isolated workload resource groups referencing shared platform services (ACR, regional Log Analytics, Action Group, Policy Definitions) without owning them, four standard HTTPS probes (`/`, `/healthz`, `/readyz`, `/metadata`), and optional **[Azure Deployment Environments (`ADE`)](https://learn.microsoft.com/en-us/azure/deployment-environments/overview-what-is-azure-deployment-environments)** catalog parity (`ade/catalog/*-v1`) without cross-adoption.

| Golden Path | Approval and Preflight Gate | Compute and Network Profile | Identity and Delivery Contract | Built-In Governance and Telemetry | Ideal Workload Fit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`web-app-v1`** ([Azure App Service](https://learn.microsoft.com/en-us/azure/app-service/overview)) | **Automatic** · Verifies provider registration, 1 free regional core &amp; Linux `B1` capacity | Linux App Service Plan (`B1` default), Web App, native managed HTTPS `*.azurewebsites.net` | System-assigned Managed Identity · Node.js tests → GitHub OIDC → ZIP deploy gated on `PLATFORM_READY=true` | Workspace-based Application Insights, diagnostics, health alerts, RG budget &amp; Azure Policy | First platform review, simplest vertical slice, lowest-cost managed PaaS runtime |
| **`container-app-v1`** ([Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/overview)) | **Automatic** · Reads regional `ManagedEnvironmentCount` via `Microsoft.Quota` | Workload-profiles-v2 environment, **Consumption (`0–3` replicas)** scale-to-zero, native HTTPS FQDN (`port 80 → 3000`) | Runtime Managed Identity · Build identity writes only `apps/&lt;repo-id&gt;` (ACR ABAC); deploys immutable **`@sha256` digest** | Diagnostics, revision/health alerts, cross-repo pull/push denial contract test, RG budget &amp; Policy | Containerized microservices wanting revision rollouts and scale-to-zero without Kubernetes ops |
| **`aks-workload-v1`** ([Azure Kubernetes Service](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)) | **Manual Approval** · Requires `acknowledge_aks_cost` + protected `aks-approval` reviewers + `Standard_B2s`/BS-vCPU &amp; `AppRoutingIstioGatewayAPIPreview` preflight | Free control-plane tier, `Standard_B2s` (`1–2` autoscale), **Azure CNI Overlay + Cilium**, managed app-routing HTTPS | Azure RBAC (local accounts disabled), **Workload Identity**, `kubelogin`, Helm deploy into **1 pre-created namespace** (no cluster-admin) | Container Insights, **5 deny-mode K8s Azure Policy assignments**, budgets/policies on **both** workload &amp; AKS node RG, explicit node-RG tagging | Teams needing a Kubernetes platform contract, human approval step, workload identity, and Helm delivery |

### Nine-State Environment Lifecycle and the Two-Pass Deletion Invariant

Provisioning failures never execute ad-hoc untracked rollbacks — every failure, TTL expiry, owner destroy, or early repository deletion converges into the same 9-state controller state machine (Node.js `24 LTS` TypeScript reconciler running every `15` minutes):

| Phase | Entry Condition | Permitted Side Effects | Exit Evidence |
| :--- | :--- | :--- | :--- |
| **`REQUESTED`** | Valid authorized `github.actor` request; inventory written first | Allocate `UUIDv7`, state key &amp; reserve names | Authoritative `PlatformEnvironments` row + checkpoint |
| **`REPO_READY`** | App repository created &amp; immutable IDs persisted | Render overlay; keep repo workflows **inert** | Numeric ID, GraphQL node ID, owner, commit &amp; manifest hash |
| **`AZURE_CREATING`** | Saved `terraform plan` passes `TFLint`, `Checkov`, `Conftest`, `Gitleaks` | Apply Terraform; inventory outputs; create exact OIDC trust &amp; flip `PLATFORM_READY=true` | Outputs, tracked resource IDs &amp; federated credential |
| **`ACTIVE`** | Initial deployment &amp; HTTPS smoke checks pass | Reconcile health/expiry; accept `+4`/`+8`/`+24h` extension (`72h` cap) | Live endpoint &amp; activation evidence |
| **`QUIESCING`** | TTL expired, owner destroy, failed apply, or missing repo | Disable Actions, cancel runs, archive repo | Quiesce checkpoint |
| **`AZURE_DELETING`** | Workload is quiesced | Revoke OIDC/RBAC, run `terraform destroy`, delete `apps/&lt;repo-id&gt;` ACR repo | Empty state &amp; tracked resource checks |
| **`AZURE_ABSENT`** | **Two separated absence verification passes succeed** | Resolve &amp; revalidate immutable repository identity only | Evidence hash &amp; identity match |
| **`REPO_DELETING`** | `AZURE_ABSENT` + node ID, numeric ID &amp; owner match | Issue GitHub `DELETE` &amp; confirm absence | GitHub absence result |
| **`DELETED`** | Azure &amp; GitHub repository both proven absent | Upload SHA-256 sanitized `final.json` tombstone (90-day retention; 7d restricted state backup) | Tombstone blob name/hash + terminal operation record |

**4-Layer Serialization and Fencing:** Concurrent scheduled/manual runs are serialized by (1) GitHub Actions concurrency groups keyed by environment ID, (2) an Azure Blob lease, (3) optimistic Azure Table ETags, and (4) a monotonically increasing fencing generation that rejects delayed workers before irreversible external calls.

**10-Condition Non-Negotiable GitHub `DELETE` Contract:** Before calling GitHub `DELETE`, the controller must confirm all ten conditions: (1) inventory phase is `AZURE_ABSENT`; (2) Terraform state has zero managed resources; (3) every ID in `PlatformResources` is absent; (4) every tracked resource group — including the AKS managed node RG — is absent; (5) **[Azure Resource Graph](https://learn.microsoft.com/en-us/azure/governance/resource-graph/overview)** finds zero resources carrying the immutable environment tag; (6) checks 2–5 succeed **twice** across a reconciliation delay boundary; (7) the repository resolves from its stored GraphQL node ID; (8) current numeric ID equals the stored numeric ID; (9) current owner equals the configured allowed owner; and (10) the worker still holds the active lease and fencing generation.

### Minimal Self-Service Environment Contract and Verification Flow

```yaml
# Conceptual developer request & inert-until-ready OIDC deploy contract (placeholder IDs only)
# Platform workflow: .github/workflows/request-environment.yml
on:
  workflow_dispatch:
    inputs:
      golden_path:
        type: choice
        options: [web-app, container-app, aks]
      location:
        type: choice
        default: westeurope
        options: [westeurope, northeurope, germanywestcentral]
      ttl_hours:
        type: choice
        default: "24"
        options: ["4", "8", "24", "48", "72"]
      acknowledge_aks_cost:
        type: boolean
        default: false
---
# Generated app repo deploy job: stays inert until controller provisions exact OIDC trust
jobs:
  deploy:
    if: vars.PLATFORM_READY == 'true'
    environment: deployment
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }} # App-scoped federated identity (0 client secrets)
          tenant-id: ${{ vars.AZURE_TENANT_ID }} # 00000000-0000-0000-0000-000000000000
          subscription-id: ${{ vars.AZURE_SUBSCRIPTION_ID }} # example.com lab subscription
```

*What to Notice:* Four real-world failure modes explain why this architecture goes far beyond a naive `terraform apply` wrapper:
1. **OIDC Bootstrap Race Conditions:** Generated app repos must stay inert until `PLATFORM_READY=true` is set *after* the exact repository/environment federated credential and scoped RBAC exist — otherwise first runs fail with opaque token exchange errors or tempt teams into storing static client secrets.
2. **State Blind Spots Outside `terraform destroy`:** Shared ACR repositories (`apps/<repo-id>`) and AKS-generated node resource groups routinely escape naive state teardown. Tracking them explicitly in `PlatformResources` plus running an **Azure Resource Graph** tag sweep guarantees zero orphaned spend.
3. **Name-Only Repository Deletion Hazard:** Deleting by `owner/repo` string risks wiping the wrong repository after a rename or transfer. Binding `DELETE` to the immutable **GraphQL node ID + numeric ID + allowed owner** fails closed and raises a `platform-alert` on any drift; an `ACTIVE` repo rename immediately triggers quiesce and OIDC revocation.
4. **Graduating From Lab Scope to Enterprise Landing Zones:** This v1 lab intentionally uses single-subscription, public managed HTTPS endpoints and direct GitHub-hosted runners so reviewers can inspect end-to-end behavior cleanly. For production enterprise adoption, layer on multi-subscription CAF vending, **Private Endpoints / Private DNS**, WAF + custom TLS, egress control, and VNet-delegated **Azure Managed DevOps Pools**.

### Official Documentation and Reference Implementation

- **[`Jamonygr/azure-platform-engineering-lab` (`MIT`)](https://github.com/Jamonygr/azure-platform-engineering-lab)** · **[Hands-On Lab Wiki and Guides](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/wiki/README.md)** — Complete open-source reference repository, TypeScript lifecycle controller, golden-path Terraform roots, and step-by-step practitioner guides.
- **Repository Design Specs:** **[Architecture](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/docs/architecture.md)** · **[Lifecycle and Destructive Safety](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/docs/lifecycle.md)** · **[Golden Paths](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/docs/golden-paths.md)** · **[Governance](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/docs/governance.md)** · **[ADE Compatibility](https://github.com/Jamonygr/azure-platform-engineering-lab/blob/main/docs/ade-compatibility.md)**.
- **Official Cloud and GitHub Docs:** **[Microsoft Entra Workload Identity Federation](https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation-create-trust)** · **[GitHub Actions OIDC in Azure](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-azure)** · **[Azure App Service](https://learn.microsoft.com/en-us/azure/app-service/overview)** · **[Azure Container Apps](https://learn.microsoft.com/en-us/azure/container-apps/overview)** · **[Azure Kubernetes Service (`AKS`)](https://learn.microsoft.com/en-us/azure/aks/what-is-aks)** · **[Azure Deployment Environments (`ADE`)](https://learn.microsoft.com/en-us/azure/deployment-environments/overview-what-is-azure-deployment-environments)** · **[Azure Resource Graph](https://learn.microsoft.com/en-us/azure/governance/resource-graph/overview)**.

*Cross-Linked Hubs: [AVM, Terraform and Managed DevOps Pools](terraform.md#architectural-blueprint-avm-terraform-and-github-actions-for-azure) · [Multi-Region Azure Terraform and Simulated Stacks](terraform.md#architectural-blueprint-multi-region-azure-terraform-and-azure-devops-simulated-stacks-dual-repo-lineage-and-azurerm-v4-modernization) · [IaC Control Planes (`Terraform` vs. `Crossplane`)](#architectural-blueprint-iac-provisioning-control-planes-terraform-and-opentofu-vs-crossplane-vs-kro-ack-and-aso) · [Microsoft Azure](azure.md) · [Azure Defense-in-Depth Security Checklist](azure.md#architectural-blueprint-azure-defense-in-depth-security-checklist-app-service-private-aks-sql-storage-and-cosmos-db) · [Developer Portals](developerportals.md).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 34k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/awesome-foss/awesome-sysadmin" target="_blank" rel="noopener noreferrer">Awesome Sysadmin</a></div>
  <p class="v2-pick-card__desc">An exhaustive curation of open-source sysadmin resources, listing production-ready system monitors, configuration management tools, security...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.youtube.com/watch?v=mZ944GFanYc" target="_blank" rel="noopener noreferrer">Azure Landing Zones 2026: Automated Framework and Zero-Secret CI/CD</a></div>
  <p class="v2-pick-card__desc">Examines the automated bootstrap framework for Azure Landing Zones 2026, combining Terraform AVM starter modules with federated OIDC...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://www.youtube.com/watch?v=N6PMQzmBwwE" target="_blank" rel="noopener noreferrer">Azure Landing Zones Testing Strategies: Canary, Sandboxes and Non-Prod</a></div>
  <p class="v2-pick-card__desc">Details multi-stage testing strategies for enterprise Infrastructure as Code, including sandbox management groups, canary policy rollouts, and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://azure.github.io/Azure-Verified-Modules" target="_blank" rel="noopener noreferrer">Azure Verified Modules (AVM) Official Portal and Specification</a></div>
  <p class="v2-pick-card__desc">Microsofts unified initiative consolidating official, Microsoft-maintained Bicep and Terraform modules built to Well-Architected Framework (WAF)...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 206 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/Azure/alz-terraform-accelerator" target="_blank" rel="noopener noreferrer">Azure/alz-terraform-accelerator: Azure Landing Zones (ALZ) Terraform Accelerator</a></div>
  <p class="v2-pick-card__desc">Official CLI and starter framework that bootstraps production-grade Azure Landing Zones using Terraform Azure Verified Modules (AVM) alongside...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 5.1k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/diggerhq/digger" target="_blank" rel="noopener noreferrer">diggerhq/digger: Open-Source IaC CI/CD Orchestrator for GitHub Actions</a></div>
  <p class="v2-pick-card__desc">Open-source Terraform and OpenTofu CI/CD orchestration tool that executes plan and apply natively inside existing GitHub Actions or GitLab CI...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [Awesome Sysadmin](https://github.com/awesome-foss/awesome-sysadmin) | De Facto Standard | 34k | 2026-06 | N/A | An exhaustive curation of open-source sysadmin resources, listing production-ready system... |
    | [OpenTofu Official GitHub Repository](https://github.com/opentofu/opentofu) | CNCF Sandbox | 31k | 2026-11 | MPL-2.0 | The Linux Foundation / CNCF-governed open-source Infrastructure as Code tool forked from... |
    | [Pulumi: Infrastructure as Code in Any Programming Language](https://github.com/pulumi/pulumi) | De Facto Standard | 26k | 2026-10 | Apache-2.0 | An open-source, multi-cloud infrastructure platform that enables architects to build,... |
    | [DevOps Roadmap for 2026](https://github.com/milanm/DevOps-Roadmap) | De Facto Standard | 21k | 2026-11 | Apache-2.0 | An extensive, highly-vetted community map outlining modern DevOps and platform engineering... |
    | [diggerhq/digger: Open-Source IaC CI/CD Orchestrator for GitHub Actions](https://github.com/diggerhq/digger) | De Facto Standard | 5.1k | 2026-10 | MIT | Open-source Terraform and OpenTofu CI/CD orchestration tool that executes plan and apply... |
    | [gofireflyio/aiac 🌟](https://github.com/gofireflyio/aiac) | Enterprise-Stable | 3.8k | 2026-03 | Apache-2.0 | Duplicate entry of the AI-powered infrastructure command-line application (aiac). Generates... |
    | [Checkmarx/kics](https://github.com/Checkmarx/kics) | Emerging | 2.7k | 2026-10 | Apache-2.0 | An open-source static code analysis engine designed to uncover vulnerabilities and... |
    | [Terraform Best Practices](https://github.com/antonbabenko/terraform-best-practices) | Emerging | 2.5k | 2026-03 | N/A | A definitive guide detailing patterns and antipatterns for structural Terraform designs.... |

<div id="curated-resources" class="v2-resources-start"></div>

## Infrastructure As Code

### Terraform

#### Azure Landing Zones

  - **(2026)** [==Nubenetes Azure Landing Zones 2026: Enterprise CAF and Architecture Blueprint (Playlist)==](https://www.youtube.com/playlist?list=PLCgDGrDt3kNU) 📚 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/videoseries?list=PLCgDGrDt3kNU' data-yt-raw='https://www.youtube.com/playlist?list=PLCgDGrDt3kNU' data-yt-short='0' data-yt-title='Nubenetes Azure Landing Zones 2026: Enterprise CAF and Architecture Blueprint (Playlist)'>▶ Playlist</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[AZURE]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Comprehensive masterclass and enterprise reference architecture for Microsoft Cloud Adoption Framework (CAF) Azure Landing Zones (2026). Covers the retirement of the legacy monolithic CAF module in favor of Azure Verified Modules (AVM) and ALZ Library (2026.10.0), Management Groups hierarchy (Corp vs Online), Customer-Managed Hub-and-Spoke vs Microsoft-Managed Virtual WAN (vWAN), Private Endpoints vs Service Endpoints security perimeters, and Workload Identity Federation (OIDC) zero-secret CI/CD.
  - **(2026)** [==Azure/alz-terraform-accelerator: Azure Landing Zones (ALZ) Terraform Accelerator==](https://github.com/Azure/alz-terraform-accelerator) <span class='md-tag md-tag--info'>⭐ 206</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-27'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[AZURE]</span> <span class='md-tag md-tag--primary'>[GITOPS]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Official CLI and starter framework that bootstraps production-grade Azure Landing Zones using Terraform Azure Verified Modules (AVM) alongside automated CI/CD pipelines for GitHub Actions (with OIDC Workload Identity Federation) and Azure DevOps Pipelines.
#### Azure Verified Modules AVM

  - **(2026)** [==Azure Verified Modules (AVM) Official Portal and Specification==](https://azure.github.io/Azure-Verified-Modules) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[AZURE]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Microsofts unified initiative consolidating official, Microsoft-maintained Bicep and Terraform modules built to Well-Architected Framework (WAF) and Cloud Adoption Framework (CAF) standards. Provides standardized module interfaces for RBAC, Private Endpoints, Diagnostic Settings, Customer-Managed Keys, and Managed Identities across enterprise Azure deployments.
  - **(2026)** [==Nubenetes Azure Verified Modules (AVM) Terraform Labs (Playlist)==](https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM) 📚 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/videoseries?list=PLNKD2Ya-t0zM' data-yt-raw='https://www.youtube.com/playlist?list=PLNKD2Ya-t0zM' data-yt-short='0' data-yt-title='Nubenetes Azure Verified Modules (AVM) Terraform Labs (Playlist)'>▶ Playlist</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[AZURE]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Hands-on implementation labs and end-to-end Terraform walkthrough for Microsoft Azure Verified Modules (AVM). Covers toolchain setup (VS Code, Azure CLI, Terraform), Log Analytics centralized telemetry sinks, Azure Key Vault secret management, Storage Account Customer-Managed Key (CMK) encryption, Private Endpoints network isolation, zero public IP VM access via Azure Bastion, System-Assigned Managed Identity RBAC, and deterministic infrastructure lifecycle automation.
#### CICD

  - **(2026)** [==Azure Landing Zones 2026: Automated Framework and Zero-Secret CI/CD==](https://www.youtube.com/watch?v=mZ944GFanYc) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/mZ944GFanYc' data-yt-raw='https://www.youtube.com/watch?v=mZ944GFanYc' data-yt-short='0' data-yt-title='Azure Landing Zones 2026: Automated Framework and Zero-Secret CI/CD'>▶ Watch</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[CICD]</span> <span class='md-tag v2-tag-hidden' hidden>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Examines the automated bootstrap framework for Azure Landing Zones 2026, combining Terraform AVM starter modules with federated OIDC authentication and gated deployment environments.
  - **(2026)** [==diggerhq/digger: Open-Source IaC CI/CD Orchestrator for GitHub Actions==](https://github.com/diggerhq/digger) <span class='md-tag md-tag--info'>⭐ 5.1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-30'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GITOPS]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Open-source Terraform and OpenTofu CI/CD orchestration tool that executes plan and apply natively inside existing GitHub Actions or GitLab CI compute runners, featuring PR-level state locking, OIDC cloud authentication, drift detection, and OPA policy checks.
  - **(2026)** [==OpenTofu Official GitHub Repository==](https://github.com/opentofu/opentofu) <span class='md-tag md-tag--info'>⭐ 31k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-02'>🟢 2026-11</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MPL-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag md-tag--primary'>[TERRAFORM]</span> — The Linux Foundation / CNCF-governed open-source Infrastructure as Code tool forked from Terraform, featuring native client-side state/plan encryption, early variable/locals evaluation in backend and module source blocks, and for_each provider iteration.
  - **(2026)** [==Azure Landing Zones Testing Strategies: Canary, Sandboxes and Non-Prod==](https://www.youtube.com/watch?v=N6PMQzmBwwE) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/N6PMQzmBwwE' data-yt-raw='https://www.youtube.com/watch?v=N6PMQzmBwwE' data-yt-short='0' data-yt-title='Azure Landing Zones Testing Strategies: Canary, Sandboxes and Non-Prod'>▶ Watch</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[IAC]</span> <span class='md-tag v2-tag-hidden' hidden>[TERRAFORM]</span> — Details multi-stage testing strategies for enterprise Infrastructure as Code, including sandbox management groups, canary policy rollouts, and automated Terraform validation gates.
  - **(2025)** [Announcing General Availability of Terraform Azure Verified Modules for Platform Landing Zone (ALZ)](https://techcommunity.microsoft.com/blog/azuretoolsblog/announcing-general-availability-of-terraform-azure-verified-modules-for-platform/4366027) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the general availability of Terraform-based Azure Verified Modules (AVM) for constructing platform landing zones. These modules offer verified, highly robust IaC templates that align with Microsoft's official structural guidelines. This release significantly reduces the development overhead required to build enterprise platform hubs.
  - **(2025)** [Announcing Public Preview of Terraform Export from the Azure Portal](https://techcommunity.microsoft.com/blog/AzureToolsBlog/announcing-public-preview-of-terraform-export-from-the-azure-portal/4409889) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official announcement detailing native preview features to export existing Azure assets into declarative Terraform code blocks directly inside the portal interface. Eliminates reliance on custom parsing tools.
### Verification and AI

  - **(2025)** [==AZVerify: Bridging Azure Resources, Bicep Templates, and Diagrams with GitHub' Copilot==](https://github.com/Azure/AZVerify) <span class='md-tag md-tag--info'>⭐ 101</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-31'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An innovative open-source tool bridging declarative Bicep files, live Azure deployments, and system diagrams using GitHub Copilot. Standardizes validation processes during complex infrastructure-as-code planning.
### Terraform Providers

  - **(2024)** [==Terraform Provider for Azure IPAM==](https://github.com/XtratusCloud/terraform-provider-azureipam) <span class='md-tag md-tag--info'>⭐ 10</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-09-21'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Custom open-source Terraform provider built to automate cloud IP address allocation directly from centralized Azure IPAM solutions. Ensures smooth networking configuration inside containerized setups.
### Landing Zones

  - **(2026)** [Azure Landing Zone IaC Accelerator Release Notes](https://azure.github.io/Azure-Landing-Zones/accelerator/accelerator-release-notes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official release ledger tracking enhancements, bug fixes, and feature updates for the Azure Landing Zones IaC Accelerator. Essential for platform engineering teams to maintain up-to-date, compliant architectures using official Terraform or Bicep modules. It keeps organizations informed on modern security baseline integrations and multi-tenant tooling enhancements.
  - **(2026)** [Enterprise-Scale Azure Subscription Vending Using Azure Verified Modules (AVM)](https://techcommunity.microsoft.com/blog/azureinfrastructureblog/enterprise%e2%80%91scale-azure-subscription-vending-using-azure-verified-modules-avm/4507751) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Demonstrates enterprise subscription vending architectures powered by Azure Verified Modules (AVM). This automated design leverages Terraform and Bicep to standardize resource organization, virtual network integration, and governance controls. Architects use subscription vending to scale and provision environments reliably in multi-tenant frameworks.
### AI Integration

  - **(2025)** [Enhancing Infrastructure as Code Generation with GitHub Copilot for Azure](https://techcommunity.microsoft.com/blog/AzureDevCommunityBlog/enhancing-infrastructure-as-code-generation-with-github-copilot-for-azure/4388514)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical optimization guide exploring the use of GitHub Copilot for drafting Bicep, ARM, and Terraform configurations. Shows how to engineer precise prompt schemas to maintain syntax standards.
### Terraform Modules

  - **(2025)** [Terraform Azure Resource IPAM Module](https://registry.terraform.io/modules/hlokensgard/res-ipam/azure/latest) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Specialized Terraform registry module designed to automate IP Address Management (IPAM) inside multi-VNet architectures. Standardizes subnetworking allocations dynamically to prevent prefix overlapping.
### Ansible

  - **(2022)** [The Beginner’s Guide to the Ansible Inventory](https://www.packetcoders.io/the-beginners-guide-to-the-ansible-inventory)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive primer exploring how to declare, structure, and organize Ansible inventories. Covers standard INI and YAML file declarations, host-group structures, nested grouping, and introductory dynamic inventory strategies.
### Architecture

  - **(2024)** [CloudCanvas - Diagramming for Cloud Infrastructure](https://cloudcanvas.co)  <span class='md-tag md-tag--warning'>[EMERGING]</span> — CloudCanvas is an emerging interactive workspace tool tailored for designing cloud topologies and auto-generating infrastructure-as-code manifests. By linking architectural nodes directly to API-driven configurations, it helps bridge the gap between architectural diagramming and operational execution.
## DevOps

### Infrastructure As Code (1)

#### AI Integration (1)

  - **(2026)** [**Terraform & OpenTofu Skill for AI Agents**](https://github.com/antonbabenko/terraform-skill) <span class='md-tag md-tag--info'>⭐ 2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-03'>🟢 2026-06</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — An open-source Model Context Protocol (MCP) skill set built for AI agents. Simplifies parsing, validating, and managing Terraform and OpenTofu infrastructure configurations through intelligent, context-aware LLM tool calls.
  - **(2024)** [Terraform 2.0 in Practice: Using AI to Generate Infrastructure as Code](https://markaicode.com/terraform-ai-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Examines workflow improvements, automated code validation, and prompt-to-infrastructure engineering using modern LLM integrations in Terraform development lifecycles.
#### Tool Comparison

  - **(2023)** [awstrainingwithjagan.com: Comprehensive Comparison of Top Infrastructure as Code (IaC) Tools](https://awstrainingwithjagan.com/infrastructure-as-code-tool-comparison)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Provides a comprehensive matrix of top IaC frameworks. Evaluates learning curves, multi-cloud capabilities, configuration language types (YAML, JSON, DSL, or general-purpose languages), and drift remediation mechanisms.
  - **(2023)** [clickittech.com: Terraform vs CloudFormation: The Final battle 🌟](https://www.clickittech.com/devops/terraform-vs-cloudformation)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Contrasts multi-cloud HashiCorp Terraform alongside single-provider AWS CloudFormation. Highlights practical design differences, including provider architecture support, state file isolation, and resource onboarding speeds.
  - **(2023)** [intellipaat.com: Terraform vs Ansible: Key Differences Between Terraform and Ansible 🌟](https://intellipaat.com/blog/terraform-vs-ansible-difference)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Compares Terraform and Ansible, focusing on state management and typical use cases. Shows how Terraform specializes in declarative stateful cloud provisioning, while Ansible excels at stateless procedural host and configuration management.
  - **(2023)** [k21academy.com: Terraform vs Ansible: Working, Difference, Provisioning 🌟](https://k21academy.com/devops/terraform-vs-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the operational execution models of Terraform and Ansible. Guides systems engineers on matching target workloads with the proper tool—using Terraform for infrastructure creation and Ansible for node system configuration.
  - **(2023)** [spacelift.io: Terraform vs. Ansible : Key Differences and Comparison of Tools](https://spacelift.io/blog/ansible-vs-terraform)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A structured analytical comparison between HashiCorp Terraform and Ansible. Covers key architecture differences, mutable versus immutable resource management, and state files.
  - **(2022)** [techcommunity.microsoft.com: Infrastructure as Code (IaC): Comparing the Tools](https://techcommunity.microsoft.com/blog/itopstalkblog/infrastructure-as-code-iac-comparing-the-tools/3205045)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Synthesizes Azure Bicep, ARM Templates, Terraform, and Ansible within Azure enterprise contexts. Offers guidance on choosing the right IaC ecosystem depending on cloud-native lock-in constraints and operational requirements.
#### Fundamentals

  - **(2022)** [invensislearning.com: Infrastructure as a Code Tutorial: How it Works, Types, and Best Practices](https://www.invensislearning.com/blog/infrastructure-as-a-code-tutorial)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed tutorial outlining standard IaC approaches, including declarative vs. imperative systems. Presents configurations for orchestration, provisioning, and configuration management tools while proposing best practices for scalable deployments.
  - **(2021)** [stackoverflow.blog: Infrastructure as code: Create and configure infrastructure elements in seconds](https://stackoverflow.blog/2021/03/08/infrastructure-as-code-create-and-configure-infrastructure-elements-in-seconds)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Introduces the foundational design patterns of Infrastructure as Code (IaC). Explains how codifying environments speeds up resource instantiation, eliminates configuration drift, and acts as the basis for reliable automation pipelines.
#### Security

  - **(2023)** [thenewstack.io: IaC Cloud Misconfiguration Tools too Noisy without Context](https://thenewstack.io/iac-cloud-misconfiguration-tools-too-noisy-without-context)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes alert noise generated by static security scanners on IaC configurations. Argues for context-aware validation engines that cross-reference code anomalies with actual live runtime status to accurately prioritize critical security vulnerabilities.
  - **(2022)** [thenewstack.io: Infrastructure-as-Code: Increase Security, Scale Development](https://thenewstack.io/infrastructure-as-code-increase-security-scale-development)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Investigates the role of IaC in improving developer velocity and security posture. Shows how code-based peer reviews, automated security policy gates, and structured configurations prevent critical misconfigurations prior to target deployment.
  - **(2026)** [==Pulumi: Infrastructure as Code in Any Programming Language==](https://github.com/pulumi/pulumi) <span class='md-tag md-tag--info'>⭐ 26k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-25'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — An open-source, multi-cloud infrastructure platform that enables architects to build, deploy, and manage resources using general-purpose programming languages. Supports TypeScript, Go, Python, C#, and Java, using real language constructs like loops, functions, and standard testing libraries.
  - **(2025)** [Ephemeral Values in Terraform](https://nedinthecloud.com/2025/07/01/ephemeral-values-in-terraform) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains the design and execution mechanics of Ephemeral Values introduced in modern Terraform releases. Discusses preventing credential leakages by keeping sensitive short-lived resources completely out of persistent state logs.
  - **(2023)** [build5nines.com: Benefits of Convention over Configuration for IaC Deployment Projects](https://build5nines.com/benefits-of-convention-over-configuration-for-iac-deployment-projects)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores the benefits of standardizing infrastructure template files using Convention over Configuration patterns. Demonstrates how strict naming rules, predictable directory structures, and shared default values eliminate redundant code segments.
  - **(2023)** [clickittech.com: Infrastructure as Code Tools, what are the best IaC tools? 🌟](https://www.clickittech.com/devops/infrastructure-as-code-tools)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An evaluation of popular Infrastructure-as-Code platforms. Summarizes and compares capabilities, community support, and typical target platforms across industry-standard options like Terraform, Ansible, Pulumi, and CloudFormation.
  - **(2023)** [devops.com: Updating and Managing Infrastructure-as-Code (IaC)](https://devops.com/updating-and-managing-infrastructure-as-code-iac) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Details architectural strategies for maintaining, refactoring, and upgrading legacy IaC bases. Explores lockfile maintenance, drift remediation, and structural validation steps required for safe production updates.
  - **(2023)** [devopscube.com: Immutable Infrastructure Explained For Beginners](https://devopscube.com/immutable-infrastructure)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A beginner's guide detailing the immutable infrastructure pattern, where infrastructure elements are replaced rather than modified in place. Highlights benefits in predictability, rollbacks, and drift management.
  - **(2023)** [freecodecamp.org: Infrastructure as Code - Full Course 🌟🌟](https://www.freecodecamp.org/news/what-is-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A full-scale tutorial covering the entire spectrum of Infrastructure as Code. Educates on fundamental engines, continuous state management, structural cloud setups, and continuous integration workflows.
  - **(2023)** [matt-rickard.com: Infrastructure as Code Will be Written by AI](https://mattrickard.com/infrastructure-as-code-will-be-written-by-ai)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Explores how generative AI can be used to compile declarative DSL configurations. Argues that structural files (such as Terraform or Pulumi definitions) are excellent translation targets for LLMs due to explicit syntax schemas.
  - **(2023)** [spacelift.io: Why Generic CI/CD Tools Will Not Deliver Successful IaC](https://spacelift.io/blog/infrastructure-as-code-with-generic-ci-cd)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains why generic CI/CD tooling lacks features required to safely deploy stateful IaC projects. Details why specialized state engines, runtime locking mechanisms, policy enforcement, and drift tracking are required for reliable cloud management.
  - **(2023)** [thenewstack.io: Local Environment-as-Code: Is It Possible Yet?](https://thenewstack.io/local-environment-as-code-is-it-possible-yet)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Investigates the feasibility of Local Environment-as-Code setups. Evaluates containerized tools and localized VM platforms designed to establish parity between developer workstations and live cloud targets.
  - **(2022)** [alpacked.io: Infrastructure as Code in DevOps 🌟](https://alpacked.io/blog/infrastructure-as-code-for-devops)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Synthesizes why Infrastructure as Code represents the baseline of high-velocity DevOps frameworks. Features modular code design, collaborative version-control practices, and multi-tenant environment consistency.
  - **(2022)** [redhat.com: Pull vs. push in automated VM provisioning: What you need to know](https://www.redhat.com/en/blog/pull-push-provisioning-cicd)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Contrasts pull-based versus push-based agent topologies in virtual machine provisioning and automated deployment. Examines architectural tradeoffs concerning firewall security, agent management overhead, and consistency sync loops.
  - **(2022)** [thenewstack.io: GUIs, CLI, APIs: Learn Basic Terms of Infrastructure-as-Code](https://thenewstack.io/guis-cli-apis-learn-basic-terms-of-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Clarifies foundational interfaces—GUIs, CLIs, and APIs—used in automated provisioning workflows. Details how modern declarative execution pipelines abstract these layers to guarantee predictable environment configurations.
  - **(2022)** [thenewstack.io: Infrastructure as Code or Cloud Platforms — You Decide!](https://thenewstack.io/infrastructure-as-code-or-cloud-platforms-you-decide)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the trade-offs between self-managed IaC templates and fully managed native cloud platform services. Evaluates cost models, execution control, vendor lock-in, and infrastructure administration over long lifecycles.
  - **(2022)** [thenewstack.io: Struggling with IT Staff Leaving? Try Infrastructure as Code 🌟](https://thenewstack.io/struggling-with-it-staff-leaving-try-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses the organizational value of IaC in codifying systems architecture and retaining tribal knowledge. Helps mitigate risks associated with staff transitions and streamlines onboarding for new engineering hires.
### Gitops

  - **(2023)** [thenewstack.io: Achieve GitOps on Day One with IaC Automation](https://thenewstack.io/achieve-gitops-on-day-one-with-iac-automation)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Provides a comprehensive pathway to establish GitOps on day one. Demonstrates how uniting declarative IaC tools with Git-based source repositories ensures compliance, configuration auditing, and unified cluster state management.
## CICD and DevOps

### Roadmaps

  - **(2026)** [**DevOps Roadmap for 2026**](https://github.com/milanm/DevOps-Roadmap) <span class='md-tag md-tag--info'>⭐ 21k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-02'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An extensive, highly-vetted community map outlining modern DevOps and platform engineering educational pathways. Synthesizes knowledge milestones across systems internals, network protocols, continuous integration/continuous delivery protocols, and hybrid observability.
### Infrastructure As Code (2)

  - **(2026)** [gofireflyio/aiac 🌟](https://github.com/gofireflyio/aiac) <span class='md-tag md-tag--info'>⭐ 3.8k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-03-24'>🟢 2026-03</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Duplicate entry of the AI-powered infrastructure command-line application (aiac). Generates clean IaC templates, Dockerfiles, and CI pipelines through natural language translation engines.
  - **(2026)** [Checkmarx/kics](https://github.com/Checkmarx/kics) <span class='md-tag md-tag--info'>⭐ 2.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — An open-source static code analysis engine designed to uncover vulnerabilities and structural issues in IaC manifests. Parses Terraform, Kubernetes manifests, Helm charts, Dockerfiles, and Ansible files for compliance discrepancies.
  - **(2026)** [The DevOps Bottleneck: Why IaC Orchestration is the Missing Piece](https://devops.com/the-devops-bottleneck-why-iac-orchestration-is-the-missing-piece)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Addresses operational scale limits when managing state files and workflow dependencies manually. Argues for unified infrastructure orchestration planes that handle secrets distribution and pipeline synchronization systematically.
### CICD (1)

  - **(2026)** [Terraform Module Releaser GitHub Action](https://github.com/techpivot/terraform-module-releaser) <span class='md-tag md-tag--info'>⭐ 234</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-28'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An automated GitHub Action that manages release tagging, semantic version tracking, and registration publication processes for Terraform modules. Mitigates distribution overhead by auto-generating changelogs and managing tags.
## Cloud Infrastructure

### Infrastructure As Code (3)

  - **(2026)** [Terraform Best Practices](https://github.com/antonbabenko/terraform-best-practices) <span class='md-tag md-tag--info'>⭐ 2.5k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-03-20'>🟢 2026-03</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A definitive guide detailing patterns and antipatterns for structural Terraform designs. Features industry-accepted guidelines on monorepo layout, variable validation, dynamic module injection, and drift remediation within production enterprise clouds.
  - **(2026)** [AWS Well-Architected IaC Analyzer](https://github.com/aws-samples/well-architected-iac-analyzer) <span class='md-tag md-tag--info'>⭐ 483</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-11'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT-0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — An AWS-backed auditing analyzer designed to inspect CloudFormation and Terraform designs against the AWS Well-Architected standard. Evaluates infrastructure-as-code deployments for security vulnerabilities and reliability issues before runtime provisioning.
  - **(2026)** [TerraSchema: Generate JSON Schema from Terraform Configurations](https://github.com/HewlettPackard/terraschema) <span class='md-tag md-tag--info'>⭐ 75</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-12-08'>🟢 2025-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A specialized CLI tool that parses declared Terraform configurations to generate structural JSON Schemas. Useful for running runtime validation scripts on dynamic inputs or verifying API schemas during configuration processing.
  - **(2026)** [The Definitive Guide to Importing Your Cloud Resources into IaC](https://blog.cloudgeni.ai/the-definitive-guide-to-importing-your-cloud-resources-into-iac)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed technical review addressing drift reconciliation when converting untracked click-ops clouds into declarative state files. Reviews native state import commands and toolkits that automate resource generation.
  - **(2026)** [youtube: Mitchell Hashimoto: The Inside Story of HashiCorp's IaC Journey | The IaC Podcast](https://www.youtube.com/watch?v=--RRpw_6onA) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/--RRpw_6onA' data-yt-raw='https://www.youtube.com/watch?v=--RRpw_6onA' data-yt-short='0' data-yt-title='youtube: Mitchell Hashimoto: The Inside Story of HashiCorp&#x27;s IaC Journey | The IaC Podcast'>▶ Watch</button> <span class='md-tag md-tag--primary'>[🎓 OFFICIAL VIDEO]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An in-depth video interview exploring the early development, design constraints, and technological milestones of HashiCorp's suite. Offers high-level insights into state management and the evolution of cloud orchestration.
### Kubernetes and Operators

  - **(2026)** [cloud.google.com/config-connector](https://docs.cloud.google.com/config-connector/docs/overview) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains GCP Config Connector implementation patterns. Lets engineers configure Google Cloud infrastructure through Kubernetes Custom Resource Definitions, utilizing Kubernetes controllers to construct databases, IAM permissions, and storage endpoints.
  - **(2026)** [How Kubernetes Operators Fit into Platform Building and When Traditional IaC Isn't Enough](https://www.thestack.technology/how-kubernetes-operators-fit-into-to-platform-building-and-when-traditional-iac-isnt-enough) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Compares traditional static IaC runtimes against active reconciliation patterns in Kubernetes Operators. Highlights instances where platform engineering teams require continuously running controller loops to prevent configuration drifts.
### AWS Automation

  - **(2026)** [Enhanced Local IDE Experience for AWS Step Functions](https://aws.amazon.com/blogs/compute/introducing-an-enhanced-local-ide-experience-for-aws-step-functions)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details local IDE integration utilities for designing and tracing AWS Step Functions. Enhances developer inner-loops by rendering local visual workflow representations and offering live Amazon States Language schema validation directly in-editor.
### Azure Networking

  - **(2025)** [Deploying Virtual Networks Across Tenants Using Azure Virtual Network Manager](https://techcommunity.microsoft.com/blog/azurenetworkingblog/deploying-virtual-networks-across-tenants-using-azure-virtual-network-manager-ip/4410161) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An official exploration of Azure Virtual Network Manager (AVNM) capabilities for coordinating network topologies across distinct enterprise Entra ID tenants. Architects learn how to leverage AVNM to scale governance, enforce global security rules, and simplify cross-tenant hub-and-spoke peerings programmatically.
## Cloud Native

### Video Masterclasses

  - **(2026)** [==Microsoft Entra Policies as Code with Terraform: Declarative Identity Governance==](https://www.youtube.com/watch?v=qj9KBFSyJRk) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/qj9KBFSyJRk' data-yt-raw='https://www.youtube.com/watch?v=qj9KBFSyJRk' data-yt-short='0' data-yt-title='Microsoft Entra Policies as Code with Terraform: Declarative Identity Governance'>▶ Watch</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This guide details an architectural approach to managing Microsoft Entra ID tenant policies as code using the microsoft/msgraph and hashicorp/azuread Terraform providers alongside OPA Rego custom resource policies. In a 2026 cloud-native enterprise context, treating identity and tenant governance endpoints declaratively enables automated drift detection, reliable state management, and auditable policy enforcement across distributed environments. By integrating least-privilege CI/CD rollouts with Microsoft Graph tenant governance APIs, platform teams can eliminate manual IAM configuration sprawl and enforce zero-trust compliance at scale.
### AWS

  - **(2024)** [AWS Organizations: The Key to Managing Your Cloud Infrastructure Effectively](https://awsfundamentals.com/blog/aws-organizations-the-key-to-managing-your-cloud-infrastructure-effectively)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores core configuration benefits of AWS Organizations for multi-account governance. Highlights service control policies (SCPs), unified billing, and secure programmatic account instantiation using IaC.
### Kubernetes

  - **(2024)** [ClusterClass: Experimental Feature for Streamlined Cluster Lifecycle Management in Cluster API](https://cluster-api.sigs.k8s.io/tasks/experimental-features/cluster-class) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Outlines the ClusterClass feature inside Kubernetes Cluster API. Enables building reusable, abstract cluster topologies that simplify control-plane configuration and worker node pool management across diverse host infrastructure.
## Finops and Cloud Cost

  - **(2025)** [==Building a FinOps-Ready Azure Landing Zone: Infrastructure Foundations for Cost Optimization==](https://techcommunity.microsoft.com/blog/AzureInfrastructureBlog/building-a-finops-ready-azure-landing-zone-infrastructure-foundations-for-cost-o/4411706) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Details how to configure a FinOps-compliant Azure Landing Zone. Uses Azure Policy and management groups to enforce resource tag policies, mandate budget limits at subscription boundaries, and automate continuous cost governance.
## Infrastructure

  - **(2026)** [==Awesome Sysadmin==](https://github.com/awesome-foss/awesome-sysadmin) <span class='md-tag md-tag--info'>⭐ 34k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-03'>🟢 2026-06</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An exhaustive curation of open-source sysadmin resources, listing production-ready system monitors, configuration management tools, security suites, and virtualization frameworks used globally by SREs.
## Cloud Governance

### Enterprise Architecture

#### Landing Zones (1)

  - **(2026)** [Azure Landing Zone - Microsoft Cloud Adoption Framework](https://learn.microsoft.com/nb-no/azure/cloud-adoption-framework/ready/landing-zone) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains the architectural principles of Azure Landing Zones under the Microsoft CAF. It emphasizes separation of concerns across management, connectivity, and identity planes, while using custom policy assignments for automated control. This guidance helps platform teams establish a robust foundation for onboarding application workloads.
  - **(2026)** [Azure Landing Zone Technical Documentation](https://azure.github.io/Azure-Landing-Zones) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Central knowledge base for Azure Landing Zones (ALZ) design principles and implementations. This portal provides guidance on identity management, network topology, subscription organization, and proactive governance policies. It acts as the key blueprint for deploying scalable multi-subscription cloud platform architectures.
## Cloud Infrastructure and Orchestration

### Public Cloud Administration

#### Azure Architecture

  - **(2025)** [Subscription Vending Implementation Guidance](https://learn.microsoft.com/en-us/azure/architecture/landing-zones/subscription-vending) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Automated governance framework detailing Azure Subscription Vending models. Outlines how to programmatically create subscription structures incorporating secure routing, virtual network configurations, policies, and role-based access management.
  - **(2025)** [Transitioning an Existing Azure Environment to the Azure Landing Zone Reference Architecture](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/enterprise-scale/transition) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Architectural migration playbook addressing transitioning legacy cloud setups to formal Microsoft Azure Landing Zones. Covers organizational tier hierarchies, network architectures, and systemic governance patterns.
## Introduction

  - [faun.pub: The best Infrastructure as Code tools for 2021](https://faun.pub/the-best-infrastructure-as-code-tools-for-2021-b37c323e89f0) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: The best Infrastructure as Code tools for 2021 covering Introduction in IaC (faun.pub).
  - [levelup.gitconnected.com: Short: Using IaC over Clickops](https://levelup.gitconnected.com/short-using-iac-over-clickops-229e919b5373) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Short: Using IaC over Clickops covering Introduction in IaC (levelup.gitconnected.com).
  - [dzone.com/articles: A Beginner's Guide to Infrastructure as Code 🌟](https://dzone.com/articles/a-beginners-guide-to-infrastructure-as-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for dzone.com/articles: A Beginner's Guide to Infrastructure as Code 🌟 covering Introduction in IaC (dzone.com).
  - [javacodegeeks.com: Infrastructure as Code: Best Tools For 2023 Included](https://www.javacodegeeks.com/2023/03/infrastructure-as-code-best-tools-for-2023-included.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for javacodegeeks.com: Infrastructure as Code: Best Tools For 2023 Included covering Introduction in IaC (javacodegeeks.com).
## Comparing The Tools

  - [env0.com: Ansible vs Terraform: Choose One or Use Both?](https://www.envzero.com/blog/ansible-vs-terraform-when-to-choose-one-or-use-them-together) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for env0.com: Ansible vs Terraform: Choose One or Use Both? covering Comparing the Tools in IaC (envzero.com).
  - [cncf.io: Cloudformation vs. Terraform: Which is better?](https://www.cncf.io/blog/2021/04/06/cloudformation-vs-terraform-which-is-better)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Cloudformation vs. Terraform: Which is better? covering Comparing the Tools in IaC (cncf.io).
## Cloud Management

  - **(2024)** [infoworld.com: 5 priorities that cut cloud costs and improve IT ops](https://www.infoworld.com/article/2338245/5-priorities-that-cut-cloud-costs-and-improve-it-ops.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Outlines five critical priorities for cutting cloud computing costs and enhancing operations. Covers automated resource destruction, VM rightsizing, and leveraging IaC templates to eliminate abandoned cloud environments.
## Cloud Providers hyperscalers

  - [Azure Landing Zone IaC Accelerator](https://azure.github.io/Azure-Landing-Zones/accelerator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Azure Landing Zone IaC Accelerator covering Azure Landing Zones in Azure (azure.github.io).
## Governance and Management

  - **(2023)** [Azure Cloud Adoption Framework: Platform Landing Zone Implementation Options](https://learn.microsoft.com/en-gb/azure/cloud-adoption-framework/ready/landing-zone/implementation-options)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Microsoft's Cloud Adoption Framework (CAF) roadmap evaluating landing zone platform deployment options. Evaluates differences between Portal, Bicep, and Terraform implementations, outlining trade-offs in velocity, maintenance overhead, and custom extensibility.
## Platform Engineering

  - **(2024)** [Platform Engineering Guide - 5 Key Use Cases of Internal Developer Platforms](https://www.techworld-with-nana.com/post/platform-engineering-guide)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes five primary use cases of Internal Developer Platforms (IDPs). Highlights automated environment provisioning, self-service continuous delivery pipelines, unified application configuration, access management, and infrastructure observability to optimize the developer experience.
## Tools

  - [The Maester - Terraform Module](https://cloudtips.nl/the-maester-terraform-module-8c68b2b68c51) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for The Maester - Terraform Module covering Tools in IaC (cloudtips.nl).

---
💡 **Explore Related:** [Terraform](./terraform.md) | [Pulumi](./pulumi.md) | [Crossplane](./crossplane.md)

🔗 **See Also:** [Azure](./azure.md) | [Kubernetes Tools](./kubernetes-tools.md)

