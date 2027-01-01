---
type: curation-hub
okf_version: "0.3"
name: "Argo Declarative GitOps for Kubernetes"
dimension: "Engineering Pipeline"
resource_count: 62
fresh_2025_2026_count: 8
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/argo.md"
description: "Curated, AI-ranked Argo resources for the 2026 Cloud Native architect: top-tier tools, guides and references (Engineering Pipeline)."
search:
  boost: 2
---
# Argo Declarative GitOps for Kubernetes

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Engineering%20Pipeline" title="Explore all Engineering Pipeline categories">Engineering Pipeline</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>62</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>8</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-enterprise-gitops-with-argo-cd-v36">📐 2 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 62 Links ↓</a><a class="v2-intel-v1" href="/v1/argo/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLYbmzkhLGOtI">ArgoCD &amp; GitOps Automation</a> · <a href="https://www.youtube.com/playlist?list=PLPVp_aWNumcM">GitOps CI/CD (Jenkins &amp; ArgoCD)</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

## Architectural Blueprint: Enterprise GitOps with Argo CD v3.6

!!! info "Less Memory, Webhook-Safe Diffs, Native AI/Data Health Checks and SLSA Level 3"
    Released in November 2026, **[Argo CD v3.6.0](https://github.com/argoproj/argo-cd/releases/tag/v3.6.0)** ([official docs](https://argo-cd.readthedocs.io/en/stable/)) delivers major controller memory savings (~70% reduction under heavy multi-cluster load), removes legacy Structured-Merge Diff in favor of [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/) by default, expands native CRD health checks across AI and data operators, and ships [Cosign](https://github.com/sigstore/cosign)-signed container images and CLI binaries with end-to-end [SLSA Level 3](https://slsa.dev/) provenance.

### Key Architectural Upgrades in v3.6

1. **Core Engine — Server-Side Diff by Default and ~70% Lower Controller RAM**:
    - Structured-Merge Diff has been removed; [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/) now runs by default for `ServerSideApply=true` Applications (or controller-wide configuration), delegating dry-run diffing to the Kubernetes API server so validating admission webhooks catch invalid manifests at diff time rather than failing mid-sync.
    - Reconciler memory optimizations reduce application-controller memory footprint by up to ~70% in large multi-cluster fleets.
2. **ApplicationSet and Progressive Sync Observability**:
    - The [ApplicationSet Controller](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) adds [Prometheus rollout metrics](https://argo-cd.readthedocs.io/en/stable/operator-manual/metrics/) for [Progressive Syncs](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Progressive-Syncs/), explicit status conditions (`ApplicationSetRolloutError`, `InvalidRolloutConfig`), forced pre-stage reconciliation annotations, and tunable workqueue rate-limiter flags.
3. **Expanded Built-In Resource Health Checks (Zero Custom Lua)**:
    - Out-of-the-box [resource health checks](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) now cover **AI Infrastructure** ([KServe](https://kserve.github.io/website/) `LLMInferenceService`), **Data &amp; Backup** ([CloudNativePG](https://cloudnative-pg.io/documentation/current/), [Velero](https://velero.io/docs/) Backup/Restore/Schedule), **Security &amp; Policy** ([Kyverno](https://kyverno.io/docs/introduction/), [cert-manager](https://cert-manager.io/docs/), [`TLSRoute` (Gateway API)](https://gateway-api.sigs.k8s.io/)), and **Platform Operators** ([AWS ACK](https://aws-controllers-k8s.github.io/community/docs/community/overview/), [Tekton](https://tekton.dev/docs/) `PipelineRun`/`TaskRun`, [Prometheus Operator](https://prometheus-operator.dev/docs/getting-started/introduction/), [Kro](https://kro.run/)).
4. **Next-Gen Web UI and Scale Optimizations**:
    - Introduces a redesigned **Resources Explorer** view for clearer parent-child manifest visibility, paired with virtual scrolling and lazy loading for fast rendering across thousands of applications.
5. **Supply Chain Hardening, Dex TLS and Upgrade Lifecycle**:
    - Container images and CLI binaries are signed with [Cosign](https://github.com/sigstore/cosign) with verifiable [SLSA Level 3](https://slsa.dev/) provenance; [Dex SSO](https://dexidp.io/docs/) ([Argo CD user management docs](https://argo-cd.readthedocs.io/en/stable/operator-manual/user-management/)) gains granular TLS cipher, curve, and minimum version controls in `argocd-cm`.
    - v3.6 marks official **End of Life (EOL) for Argo CD v3.3**; follow the [upgrade guide](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/overview/) and migrate legacy `SIGNATURE-KEYS` parameters to `SOURCE-INTEGRITY`.

| Capability Area | What Changed in v3.6 | Operational Impact |
| :--- | :--- | :--- |
| **Diff &amp; Controller RAM** | [Server-Side Diff](https://argo-cd.readthedocs.io/en/stable/user-guide/diff-strategies/) by default; ~70% controller memory reduction | Catches webhook rejections early and shrinks cluster footprint |
| **Progressive Syncs** | [Prometheus rollout metrics](https://argo-cd.readthedocs.io/en/stable/operator-manual/metrics/), failure conditions, workqueue flags | Deterministic multi-cluster canary visibility and throttling |
| **Built-In CRD Health** | [KServe](https://kserve.github.io/website/), [CloudNativePG](https://cloudnative-pg.io/documentation/current/), [Velero](https://velero.io/docs/), [Kyverno](https://kyverno.io/docs/introduction/), [cert-manager](https://cert-manager.io/docs/), [Kro](https://kro.run/), [ACK](https://aws-controllers-k8s.github.io/community/docs/community/overview/), [Tekton](https://tekton.dev/docs/) | Eliminates brittle custom Lua health scripts across AI and data stacks |
| **Web UI at Scale** | Resources Explorer, virtual scrolling, lazy loading | Fast navigation on enterprise instances with thousands of apps |
| **Security &amp; EOL** | [Cosign](https://github.com/sigstore/cosign) + [SLSA L3](https://slsa.dev/), [Dex](https://dexidp.io/docs/) TLS hardening, `SOURCE-INTEGRITY`, [v3.3 EOL upgrade](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/overview/) | Verifiable supply chain and clean upgrade path from v3.3/v3.4/v3.5 |

<center markdown="1">

[![Argo CD v3.6 Enterprise GitOps Architecture by Nubenetes](/images/nubenetes_argocd_36_architecture.svg){: width="1600" height="1020" }](https://github.com/argoproj/argo-cd/releases/tag/v3.6.0)

</center>

*Official References &amp; Cross-Linked Hubs: **[Argo CD v3.6.0 Release](https://github.com/argoproj/argo-cd/releases/tag/v3.6.0)** · **[Argo CD Docs](https://argo-cd.readthedocs.io/en/stable/)** · **[SLSA Framework](https://slsa.dev/)** · **[Sigstore Cosign](https://github.com/sigstore/cosign)** · [Kubernetes GitOps](gitops.md) · [Microsoft Azure](azure.md) · [DevSecOps](devsecops.md).*

## Architectural Blueprint: Multi-Organization GitHub App Authentication in Argo CD (repo-creds and EMU Migrations)

!!! info "One Argo CD Instance, Two GitHub Organizations, Zero Credential Sprawl During GitHub EMU Migrations"
    When migrating repositories from an existing GitHub organization (`Org A`) to a new **GitHub Enterprise Managed Users (`EMU`)** organization (`Org B`), teams rarely move every repository in a single big-bang cutover. **[Argo CD Repository Credential Templates (`repo-creds`)](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)** let a single Argo CD instance authenticate cleanly to both organizations using separate **[GitHub Apps](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/about-creating-github-apps)**—eliminating per-repository Secrets via **longest URL prefix matching**.

<div class="devops-stack-showcase" markdown="1">
  <div class="devops-stack-toolbar" markdown="1">

<span class="devops-stack-badge">Argo CD · Multi-Org GitHub Apps · secret-type: repo-creds · Longest URL Prefix · GitHub EMU Migrations</span>

[🔍 Open Full-Page Diagram ↗](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-fullscreen target="_blank" rel="noopener noreferrer" }

  </div>
  <div class="devops-stack-visual" markdown="1">

[![One Argo CD Instance, Two GitHub Organizations — Multi-Org GitHub App Auth (repo-creds) and Longest URL Prefix Matching by Nubenetes](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-image width="1600" height="1100" }](images/nubenetes_argocd_multi_org_github_app_repocreds.svg){: .devops-stack-link target="_blank" rel="noopener noreferrer" title="Click to open full-page diagram: Argo CD Multi-Org GitHub App repo-creds" }

  </div>
</div>

### How `repo-creds` Credential Templates and Longest URL Prefix Matching Work

1. **Declarative Credential Templates (`argocd.argoproj.io/secret-type: repo-creds`)**:
   - Store one Kubernetes `Secret` per GitHub organization (or repository subgroup) labeled with `argocd.argoproj.io/secret-type: repo-creds` in the `argocd` namespace, containing `type: git`, the URL prefix (`url`), `githubAppID`, `githubAppInstallationID`, and `githubAppPrivateKey`.
2. **Longest Matching URL Prefix Tie-Breaking**:
   - Whenever an `Application` or `ApplicationSet` references a `repoURL`, Argo CD compares it against all `repo-creds` Secrets and selects the template with the **longest matching URL prefix** (e.g., `https://github.com/org-b-emu/core-sec` overrides `https://github.com/org-b-emu`).
3. **Explicit Repository Overrides Take Top Precedence**:
   - If a specific repository also has a dedicated `argocd.argoproj.io/secret-type: repository` Secret registered, that exact repository Secret takes precedence over `repo-creds` templates.

### Declarative Multi-Org `repo-creds` Kubernetes Secrets (Placeholders Only)

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: repo-creds-github-org-a-legacy
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: repo-creds
stringData:
  type: git
  url: https://github.com/org-a
  githubAppID: "<APP_A_ID>"
  githubAppInstallationID: "<INSTALL_A_ID>"
  githubAppPrivateKey: |
    -----BEGIN RSA PRIVATE KEY-----
    <MANAGED_VIA_EXTERNAL_SECRETS_OPERATOR>
    -----END RSA PRIVATE KEY-----
---
apiVersion: v1
kind: Secret
metadata:
  name: repo-creds-github-org-b-emu
  namespace: argocd
  labels:
    argocd.argoproj.io/secret-type: repo-creds
stringData:
  type: git
  url: https://github.com/org-b-emu
  githubAppID: "<APP_B_ID>"
  githubAppInstallationID: "<INSTALL_B_ID>"
  githubAppPrivateKey: |
    -----BEGIN RSA PRIVATE KEY-----
    <MANAGED_VIA_EXTERNAL_SECRETS_OPERATOR>
    -----END RSA PRIVATE KEY-----
```

### Credential Precedence and Gradual GitHub EMU Migration Guide

| Precedence Tier | Secret Label | Matching Scope | Recommended Usage During EMU Migration |
| :--- | :--- | :--- | :--- |
| **1. Repository Override** | `argocd.argoproj.io/secret-type: repository` | Exact repository URL | Exception handling when a single critical repo requires isolated credentials or custom TLS/SSH settings. |
| **2. Scoped Prefix Template** | `argocd.argoproj.io/secret-type: repo-creds` | Longer URL prefix (`https://github.com/org-b-emu/platform-*` or team prefix) | Scopes an elevated GitHub App strictly to sensitive platform/security repos inside the new EMU org. |
| **3. Org-Wide Template** | `argocd.argoproj.io/secret-type: repo-creds` | Organization URL prefix (`https://github.com/org-a`, `https://github.com/org-b-emu`) | Keeps both organizations simultaneously reachable so teams migrate `Application` URLs gradually, then delete `Org A` Secret post-cutover. |

### Official Documentation and References

- **[Argo CD Private Repositories Guide](https://argo-cd.readthedocs.io/en/stable/user-guide/private-repositories/)** &amp; **[Declarative Setup (`repo-creds` Secrets)](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/#repository-credentials)** — Official Argo CD credential template matching, GitHub App keys, and Secret label specification.
- **[About Creating GitHub Apps](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/about-creating-github-apps)** — Fine-grained permissions and short-lived installation access tokens vs. static PATs.
- **[About GitHub Enterprise Managed Users (`EMU`)](https://docs.github.com/en/enterprise-cloud@latest/admin/identity-and-access-management/understanding-iam-for-enterprises/about-enterprise-managed-users)** — Enterprise identity isolation model driving staged multi-organization repository migrations.

*Cross-Linked Hubs: [Argo CD v3.6 Blueprint](#architectural-blueprint-enterprise-gitops-with-argo-cd-v36) · [Zero-Click-Ops GitOps (`gitops.md`)](gitops.md#architectural-blueprint-zero-click-ops-ci-and-cd-gitops-backstage-jenkins-job-dsl-and-argo-cd) · [Jenkins &amp; Backstage Patterns](jenkins.md#architectural-blueprint-harmonizing-backstage-jenkins-job-dsl-jcasc-and-gitops-without-click-ops).*

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://argoproj.github.io/argo-cd" target="_blank" rel="noopener noreferrer">Argo CD</a></div>
  <p class="v2-pick-card__desc">The absolute industry standard for GitOps-based continuous delivery on Kubernetes. Argo CD synchronizes active cluster states with declarative...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 23k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/argoproj/argo-cd/pull/26601" target="_blank" rel="noopener noreferrer">feat(ui): Add AppSet to Application Resource Tree in Argo CD</a></div>
  <p class="v2-pick-card__desc">The official Argo CD feature enhancement that maps ApplicationSets directly inside the dashboard UI tree. This view simplifies managing...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 582 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/argoproj/applicationset" target="_blank" rel="noopener noreferrer">argoproj-labs/applicationset: Argo CD ApplicationSet Controller</a></div>
  <p class="v2-pick-card__desc">The standard orchestrator extending Argo CD to support multi-cluster application distribution templates. Processes multi-source configurations,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 1.1k · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/argoproj-labs/argocd-autopilot" target="_blank" rel="noopener noreferrer">argoproj-labs/argocd-autopilot: Argo-CD Autopilot</a></div>
  <p class="v2-pick-card__desc">An official Argo project opinionated tool designed to structure, install, and update Argo CD setups automatically. Uses a clean directory...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 967 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/argoproj-labs/argocd-vault-plugin" target="_blank" rel="noopener noreferrer">argoproj-labs/argocd-vault-plugin</a></div>
  <p class="v2-pick-card__desc">An indispensable Argo CD plugin built to inject secrets dynamically from HashiCorp Vault, AWS Secrets Manager, or GCP Secret Manager. Replaces...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://argoproj.github.io/argo-rollouts" target="_blank" rel="noopener noreferrer">argoproj.github.io: Argo Rollouts - Kubernetes Progressive Delivery Controller</a></div>
  <p class="v2-pick-card__desc">Introduces the core concepts of Argo Rollouts, which replaces standard Kubernetes Deployment objects with custom Rollout resources. Enables...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [feat(ui): Add AppSet to Application Resource Tree in Argo CD](https://github.com/argoproj/argo-cd/pull/26601) | De Facto Standard | 23k | 2026-06 | Apache-2.0 | The official Argo CD feature enhancement that maps ApplicationSets directly inside the... |
    | [argoproj-labs/argocd-autopilot: Argo-CD Autopilot](https://github.com/argoproj-labs/argocd-autopilot) | De Facto Standard | 1.1k | 2025-12 | Apache-2.0 | An official Argo project opinionated tool designed to structure, install, and update Argo... |
    | [argoproj-labs/argocd-vault-plugin](https://github.com/argoproj-labs/argocd-vault-plugin) | De Facto Standard | 967 | 2024-12 | Apache-2.0 | An indispensable Argo CD plugin built to inject secrets dynamically from HashiCorp Vault,... |
    | [argoproj-labs/applicationset: Argo CD ApplicationSet Controller](https://github.com/argoproj/applicationset) | De Facto Standard | 582 | 2024-07 | Apache-2.0 | The standard orchestrator extending Argo CD to support multi-cluster application... |
    | [github.com/crumbhole/argocd-lovely-plugin: argocd-lovely-plugin](https://github.com/crumbhole/argocd-lovely-plugin) | Enterprise-Stable | 493 | 2026-10 | BSD-3-Clause | A flexible Custom Config Management Plugin (CMP) for Argo CD designed to combine Helm,... |
    | [AWS EKS Argo CD Terraform Component](https://github.com/cloudposse-terraform-components/aws-eks-argocd) | Enterprise-Stable | N/A | N/A | N/A | Enterprise-ready Terraform submodule designed to deploy, configure, and bootstrap Argo CD... |

<div id="curated-resources" class="v2-resources-start"></div>

## Gitops and CD

### Argocd

#### Applicationsets

  - **(2023)** [==argoproj-labs/applicationset: Argo CD ApplicationSet Controller==](https://github.com/argoproj/applicationset) <span class='md-tag md-tag--info'>⭐ 582</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-07-15'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The standard orchestrator extending Argo CD to support multi-cluster application distribution templates. Processes multi-source configurations, automates environment scaling, and drastically reduces the maintenance overhead of managing distinct Application manifests.
  - **(2024)** [**developers.redhat.com: Enhance Kubernetes deployment efficiency with Argo CD and ApplicationSet**](https://developers.redhat.com/articles/2024/06/06/enhance-kubernetes-deployment-efficiency-argo-cd-and-applicationset) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Deep technical review of optimization practices when deploying large-scale software footprints using ApplicationSets. Outlines how to maximize rendering efficiency, prevent performance bottlenecks, and design clean matrix-based generators.
#### Multi-cluster

  - **(2022)** [**openshift.com: Getting Started with ApplicationSets**](https://www.redhat.com/en/blog/getting-started-with-applicationsets) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Deep dive into the ArgoCD ApplicationSet controller, explaining how to model and automate multi-cluster and multi-tenant application deployments. Covers generators like List, Directory, and Git to scale configurations with minimal templating boilerplate.
  - **(2022)** [**piotrminkowski.com: Manage Multiple Kubernetes Clusters with ArgoCD 🌟**](https://piotrminkowski.com/2022/12/09/manage-multiple-kubernetes-clusters-with-argocd) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Step-by-step architectural guide on configuring a centralized ArgoCD instance to manage resources across several remote Kubernetes clusters. Covers network endpoints, remote credentials provisioning, and configuration drift auditing.
#### Concepts and Practices

  - **(2022)** [**thenewstack.io: Applied GitOps with ArgoCD**](https://thenewstack.io/applied-gitops-with-argocd) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A comprehensive examination of GitOps workflows operationalized via ArgoCD. Highlights key practices such as declarative environment definition, pull-based synchronization, and automated drift detection to maintain cluster state parity.
  - **(2022)** [thenewstack.io: Why ArgoCD Is the Lifeline of GitOps](https://thenewstack.io/why-argo-cd-is-the-lifeline-of-gitops) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Evaluates the architectural superiority of ArgoCD as a pull-based GitOps operator. Focuses on its continuous reconciliation loop, granular cluster state visualization, and out-of-the-box self-healing capabilities that minimize human intervention.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [blog.getambassador.io: GitOps in Kubernetes with ArgoCD](https://blog.getambassador.io/gitops-in-kubernetes-with-argocd-c6ea0e510741) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Describes the conceptual pillars of GitOps and details how ArgoCD implements them on Kubernetes. Explains key mechanisms such as out-of-sync alert signaling, dry-run synchronization, and visual drift visualization.
    - **(2021)** [blog.risingstack.com: Argo CD Kubernetes Tutorial](https://blog.risingstack.com/argo-cd-kubernetes-tutorial) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A structured starter guide covering ArgoCD installation, repository connection, and application deployment. Outlines core synchronization paradigms and provides a practical walkthrough of transitioning standard manifests to GitOps.

  - **(2023)** [==argoproj-labs/argocd-autopilot: Argo-CD Autopilot==](https://github.com/argoproj-labs/argocd-autopilot) <span class='md-tag md-tag--info'>⭐ 1.1k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-12-16'>🟢 2025-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An official Argo project opinionated tool designed to structure, install, and update Argo CD setups automatically. Uses a clean directory structure separating infrastructure from application manifests, enabling rapid multi-project bootstrap with version tracking and disaster recovery features.
  - **(2022)** [**datree.io: ArgoCD Best Practices You Should Know**](https://www.datree.io/resources/argocd-best-practices-you-should-know) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Expands on essential ArgoCD best practices, emphasizing the isolation of Git repositories for source code and Kubernetes manifests, configuring auto-prune, and defining declarative sync policies to maintain platform stability.
  - **(2023)** [**github.com/crumbhole/argocd-lovely-plugin: argocd-lovely-plugin**](https://github.com/crumbhole/argocd-lovely-plugin) <span class='md-tag md-tag--info'>⭐ 493</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-22'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-3-Clause</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A flexible Custom Config Management Plugin (CMP) for Argo CD designed to combine Helm, Kustomize, and raw YAML. It solves the nested tooling dilemma by processing multiple template layers without requiring complex shell scripts, simplifying enterprise GitOps chains.
  - **(2023)** [github.com/myspotontheweb/gitops-workloads-demo](https://github.com/myspotontheweb/gitops-workloads-demo) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comprehensive demo repository showcasing real-world GitOps workload configurations. Provides a structural blueprint for multi-tenant environments, detailing how to cleanly decouple cluster-wide infrastructure configurations from individual application manifests.
  - **(2022)** [digitalocean.com: How to Deploy to Kubernetes using Argo CD and GitOps](https://www.digitalocean.com/community/tutorials/how-to-deploy-to-kubernetes-using-argo-cd-and-gitops) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A practical implementation guide showcasing the deployment of containerized workloads onto DigitalOcean Kubernetes (DOKS) using ArgoCD. Establishes a complete declarative delivery pipeline driven by version-controlled manifests.
  - **(2022)** [kubebyexample.com: Argo CD Overview 🌟](https://kubebyexample.com/learning-paths/argo-cd/argo-cd-overview) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A foundational educational overview of the ArgoCD engine, architecture, and UI dashboard. Introduces the concepts of Target State versus Live State, and details the controller-to-API communication model.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [**opensource.com: Automatically create multiple applications in Argo CD**](https://opensource.com/article/21/7/automating-argo-cd) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Demonstrates how to leverage the 'App-of-Apps' pattern in ArgoCD to construct recursive, nested application structures. Enables engineers to automate the bootstrapping of complex multi-tier platforms from a single root configuration.
    - **(2021)** [cloud.redhat.com: How to Use ArgoCD Deployments with GitHub Tokens](https://www.redhat.com/en/blog/how-to-use-argocd-deployments-with-github-tokens) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Explains how to securely integrate ArgoCD with private GitHub repositories using Personal Access Tokens (PATs) and fine-grained permissions. Addresses secure secret management inside Kubernetes to safeguard credentials used during the repository fetching phase.

### Argo Rollouts

  - **(2023)** [==argoproj.github.io: Argo Rollouts - Kubernetes Progressive Delivery Controller==](https://argoproj.github.io/argo-rollouts) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Introduces the core concepts of Argo Rollouts, which replaces standard Kubernetes Deployment objects with custom Rollout resources. Enables automatic analysis, metrics integration (Prometheus, Datadog), and automated rollback strategies.
  - **(2022)** [**infracloud.io: Progressive Delivery with Argo Rollouts : Blue-Green Deployment**](https://www.infracloud.io/blogs/progressive-delivery-argo-rollouts-blue-green-deployment) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Guides engineers through setting up a complete Blue-Green deployment workflow with Argo Rollouts. Outlines routing controls, active/preview service handoffs, and visual UI verification configurations.
  - **(2022)** [**infracloud.io: Progressive Delivery with Argo Rollouts: Canary Deployment**](https://www.infracloud.io/blogs/progressive-delivery-argo-rollouts-canary-deployment) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Offers a practical exploration of canary rollouts configured via Argo Rollouts. Focuses on setting step-based traffic splitting, managing dynamic service mesh weights (SMI, Linkerd, Istio), and defining automated rollbacks based on analysis metrics.
### Argo Project Ecosystem

  - **(2021)** [**devops.com: The Argo Project: Making GitOps Practical**](https://devops.com/the-argo-project-making-gitops-practical) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Investigates the rapid industry adoption of the Argo ecosystem (Argo CD, Workflows, Rollouts, Events). Explains how the projects solve operational gaps in native Kubernetes, making declarative continuous delivery robust and enterprise-ready.
### Tool Comparison

  - **(2022)** [**thenewstack.io: GitOps on Kubernetes: Deciding Between Argo CD and Flux**](https://thenewstack.io/gitops-on-kubernetes-deciding-between-argo-cd-and-flux) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Evaluates the architectural differences, strengths, and trade-offs of the two dominant GitOps controllers: ArgoCD and FluxCD. Compares ArgoCD's powerful web UI and multi-tenancy model against Flux's lightweight, decentralized, and Kubernetes-native approach.
### CICD

  - **(2023)** [dev.to: Extending GitOps: Effortless continuous integration and deployment on Kubernetes](https://dev.to/amplication/extending-gitops-effortless-continuous-integration-and-deployment-on-kubernetes-1oem) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores architectural models for bridging continuous integration (CI) platforms with GitOps-driven deployment mechanisms. Emphasizes clean decoupling where CI updates target config states while Kubernetes reconcile loops execute the rollout.
## Platform Engineering

### Gitops

#### Argocd (1)

  - **(2022)** [==akuity.io: How many do you need? - Argo CD Architectures Explained==](https://akuity.io/blog/argo-cd-architectures-explained) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Evaluates different topology designs for ArgoCD deployments in large organizations. Details the trade-offs between a single centralized Hub-and-Spoke cluster controller versus multiple decentralized Argo instances scattered across target clusters.
  - **(2022)** [seraf.dev: ArgoCD Tutorial — (with Terraform)](https://seraf.dev/argocd-tutorial-with-terraform-af77ddea2e6e) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Guides engineers on bootstrapping an entire ArgoCD installation, including repositories, projects, and application instances, declaratively via the official HashiCorp Terraform provider for ArgoCD.
  - **(2022)** [==aws.amazon.com: Cloud Native CI/CD with Tekton and ArgoCD on AWS==](https://aws.amazon.com/blogs/containers/cloud-native-ci-cd-with-tekton-and-argocd-on-aws) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Discusses designing an end-to-end, Kubernetes-native CI/CD pipeline on AWS EKS. Uses Tekton for building and containerizing microservices, seamlessly handing off the deployment phase to ArgoCD for pull-based application delivery.
  - **(2023)** [**dev.to/devsatasurion: Deploying Applications with GitHub Actions and ArgoCD to EKS: Best Practices and Techniques**](https://dev.to/devsatasurion/deploying-applications-with-github-actions-and-argocd-to-eks-best-practices-and-techniques-4epc) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A detailed configuration recipe detailing how to orchestrate deployments to AWS EKS using GitHub Actions as the CI pipeline and ArgoCD as the GitOps agent. Includes IAM role assumptions, token handling, and multi-environment promotions.
  - **(2023)** [**piotrminkowski.com: Manage Kubernetes Operators with ArgoCD**](https://piotrminkowski.com/2023/05/05/manage-kubernetes-operators-with-argocd) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Addresses challenges and patterns for deploying Kubernetes Operators (e.g., Prometheus Operator, Cert-Manager) via ArgoCD. Analyzes solutions for Custom Resource Definition (CRD) lifecycle management during upgrades and synchronization.
  - **(2022)** [**openshift.com: OpenShift Authentication Integration with ArgoCD**](https://www.redhat.com/en/blog/openshift-authentication-integration-with-argocd) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Analyzes the integration of OpenShift's native OAuth server with ArgoCD. Explains how to map OpenShift user groups to ArgoCD RBAC roles, establishing a secure, unified single sign-on (SSO) experience for enterprise platforms.
  - **(2022)** [**piotrminkowski.com: Manage Kubernetes Cluster with Terraform and Argo CD. Create Kakfa Cluster using GitOps 🌟**](https://piotrminkowski.com/2022/06/28/manage-kubernetes-cluster-with-terraform-and-argo-cd) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Practical demonstration of deploying and managing a Kafka cluster on Kubernetes using a hybrid Terraform and ArgoCD approach. Discusses how to configure infrastructure dependencies with Terraform and declare workload states inside GitOps.
### Secret Management

#### Hashicorp Vault

  - **(2023)** [==argoproj-labs/argocd-vault-plugin==](https://github.com/argoproj-labs/argocd-vault-plugin) <span class='md-tag md-tag--info'>⭐ 967</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-12-18'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An indispensable Argo CD plugin built to inject secrets dynamically from HashiCorp Vault, AWS Secrets Manager, or GCP Secret Manager. Replaces custom templating hacks by decrypting and injecting secret values directly into workloads at synchronization time, ensuring zero plaintext secrets enter the Git repository.
  - **(2022)** [github.com/crumbhole/argocd-vault-replacer](https://github.com/crumbhole/argocd-vault-replacer) <span class='md-tag md-tag--info'>⭐ 108</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-26'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-3-Clause</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A specialized replacement utility designed to pull secrets from HashiCorp Vault during the Argo CD rendering phase. Acts as a lightweight precursor/alternative to full plugin integrations, enabling targeted placeholder substitutions within native Kubernetes manifest streams.
  - **(2021)** [**dev.to: Argo CD and Sealed Secrets is a perfect match**](https://dev.to/timtsoitt/argo-cd-and-sealed-secrets-is-a-perfect-match-1dbf) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Illustrates the architecture of deploying Bitnami Sealed Secrets alongside ArgoCD. Solves the core GitOps paradox by allowing users to safely commit encrypted secrets to Git, which are then decrypted inside the cluster by the controller.
### Infrastructure As Code

  - **(2023)** [**AWS EKS Argo CD Terraform Component**](https://github.com/cloudposse-terraform-components/aws-eks-argocd) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Enterprise-ready Terraform submodule designed to deploy, configure, and bootstrap Argo CD onto an existing AWS EKS cluster. Standardizes complex security configurations, integrates with IAM Roles for Service Accounts (IRSA), and provisions preconfigured Helm releases.
  - **(2022)** [dev.to: Towards a Modular DevOps Stack](https://dev.to/camptocamp-ops/towards-a-modular-devops-stack-257c) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Proposes a blueprint for building modular, maintainable DevOps platforms. Focuses on orchestrating infrastructure provisioners, secret engines, and GitOps engines under unified declarative frameworks to minimize vendor lock-in.
### CICD (1)

  - **(2022)** [**Migrating CI/CD from Jenkins to Argo Workflows**](https://dev.to/intuitdev/migrating-cicd-from-jenkins-to-argo-1km4) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Shares practical lessons from migrating a legacy Jenkins CI pipeline stack over to container-native Argo Workflows. Compares the performance, cost efficiency, resource overhead, and maintainability of step-based DAG flows.
### Progressive Delivery

  - **(2022)** [**infracloud.io: How to Setup Blue Green Deployments with DNS Routing 🌟**](https://www.infracloud.io/blogs/blue-green-deployments-dns-routing) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Examines advanced architectural design patterns using DNS-based routing to switch traffic for Blue-Green deployments. Discusses how to coordinate external load balancers and global DNS systems during the migration window.
## Kubernetes Gitops and Packaging

### Argo Project Ecosystem (1)

  - **(2024)** [==feat(ui): Add AppSet to Application Resource Tree in Argo CD==](https://github.com/argoproj/argo-cd/pull/26601) <span class='md-tag md-tag--info'>⭐ 23k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-06-14'>🟢 2026-06</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official Argo CD feature enhancement that maps ApplicationSets directly inside the dashboard UI tree. This view simplifies managing multi-tenant topologies and nested application definitions for platform operators.
  - **(2026)** [argoproj.github.io: Argo Events - The Event-driven Workflow Automation Framework](https://argoproj.github.io/argo-events) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The standard event-driven orchestration engine for Kubernetes. Argo Events integrates with sources like webhooks, S3, or pub-sub, dynamically executing serverless triggers, custom scripts, and Argo Workflows with native scalability.
  - **(2022)** [Why and when do you need Argo CD?](https://mkdev.me/posts/why-and-when-do-you-need-argo-cd)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An executive guide explaining the core capabilities of GitOps and the necessity of declarative pull engines like Argo CD. It details drift management, configuration alignment, and security advantages compared to manual push deployments.
  - **(2022)** [youtube: GitOps with Argo-CD & Kubernetes](https://www.youtube.com/watch?v=QrLwFEXvxbo) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/QrLwFEXvxbo' data-yt-raw='https://www.youtube.com/watch?v=QrLwFEXvxbo' data-yt-short='0' data-yt-title='youtube: GitOps with Argo-CD &amp; Kubernetes'>▶ Watch</button>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An introductory video guide showing how to configure and run continuous deployment pipelines using Argo CD and Kubernetes. It walks through initial repository setups, synchronization configurations, and basic troubleshooting procedures.
## Automation and Orchestration

  - **(2026)** [==Argo CD==](https://argoproj.github.io/argo-cd) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The absolute industry standard for GitOps-based continuous delivery on Kubernetes. Argo CD synchronizes active cluster states with declarative configurations stored in git repositories, providing robust drift correction, visual dashboarding, and audit controls.
## Security and Compliance

### Vulnerabilities and Cves

#### Argocd Security

  - **(2022)** [**armosec.io: CVE 2022-24348 – Argo CD High Severity Vulnerability and its impact on Kubernetes**](https://www.armosec.io/blog/cve-2022-24348-argo-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Highly detailed technical breakdown of CVE-2022-24348, analyzing how Helm/Kustomize relative path resolution was bypassed. Outlines step-by-step remediation plans and security control recommendations to protect clusters.
  - **(2022)** [**infoworld.com: How to protect your Kubernetes infrastructure from the Argo CD vulnerability**](https://www.infoworld.com/article/2334525/how-to-protect-your-kubernetes-infrastructure-from-the-argo-cd-vulnerability.html) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Provides concrete mitigation, scanning, and patching guidelines in the wake of CVE-2022-24348. Demonstrates strategies for minimizing risks in ArgoCD, including least-privilege service account configurations and network boundaries.
  - **(2022)** [securityaffairs.co: Argo CD flaw could allow stealing sensitive data from Kubernetes Apps](https://securityaffairs.com/127708/hacking/kubernetes-argo-cd-flaw.html) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Highlights the threat landscape exposed by vulnerability CVE-2022-24348 in multi-tenant environments. Emphasizes why prompt patching of GitOps controllers is critical when handling multi-tenant repositories on shared control planes.
  - **(2022)** [thehackernews.com: New Argo CD Bug Could Let Hackers Steal Secret Info from Kubernetes Apps](https://thehackernews.com/2022/02/new-argo-cd-bug-could-let-hackers-steal.html) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains how security researchers identified a critical path-traversal bug (CVE-2022-24348) within the ArgoCD repository-reconciliation component. Evaluates the potential risk exposure of configuration data and key material.
  - **(2022)** [threatpost.com: Argo CD Security Bug Opens Kubernetes Cloud Apps to Attackers](https://threatpost.com/argo-cd-security-bug-kubernetes-cloud-apps/178239) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — News coverage of a severe vulnerability affecting ArgoCD. Explains how the path traversal flaw (CVE-2022-24348) allowed malicious manifests to pull sensitive secrets and files from the GitOps control plane cluster.
## Argo CD

  - **(2026)** [When a sync window closes: How Argo CD self-heal skipped the migration hook](https://www.cncf.io/blog/2026/11/20/when-a-sync-window-closes-how-argo-cd-self-heal-skipped-the-migration-hook) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Reproducible root-cause analysis of an Argo CD race condition where self-heal drift remediation bypassed Sync migration hooks after a deny sync window closed, reporting Synced and Healthy.
  - [blog.devgenius.io: Argo CD Introduction](https://blog.devgenius.io/argo-cd-introduction-4b16f50b0d56) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.devgenius.io: Argo CD Introduction covering Argo CD in Argo (blog.devgenius.io).
  - [blog.devops.dev: GitOps at Scale](https://blog.devops.dev/gitops-at-scale-69639c9a3dd7) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.devops.dev: GitOps at Scale covering Argo CD in Argo (blog.devops.dev).
  - [faun.pub: ArgoCD Finalizer Shield: Protecting Your Production Clusters from Unintended Deletion](https://faun.pub/argocd-finalizer-shield-protecting-your-clusters-from-unintended-deletion-c7929a82d983) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: ArgoCD Finalizer Shield: Protecting Your Production Clusters from Unintended Deletion covering Argo CD in Argo (faun.pub).
  - [faun.pub: Continuous Deployments of Kubernetes Applications using Argo CD GitOps & Helm Charts](https://faun.pub/continuous-deployments-of-kubernetes-applications-using-argo-cd-gitops-helm-charts-9df917caa2e4) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Continuous Deployments of Kubernetes Applications using Argo CD GitOps & Helm Charts covering Argo CD in Argo (faun.pub).
  - [faun.pub: Deploying Argo CD and Sealed Secrets with Helm](https://faun.pub/deploying-argo-cd-and-sealed-secrets-with-helm-8de12f53051b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Deploying Argo CD and Sealed Secrets with Helm covering Argo CD in Argo (faun.pub).
  - [faun.pub: Hygiene of an ArgoCD-built automation at a scale](https://faun.pub/hygiene-of-argocd-built-automation-at-a-scale-cf63ee459510) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Hygiene of an ArgoCD-built automation at a scale covering Argo CD in Argo (faun.pub).
  - [levelup.gitconnected.com: Getting Started With ArgoCD on your Kubernetes Cluster](https://levelup.gitconnected.com/getting-started-with-argocd-on-your-kubernetes-cluster-552ca5d8cf41) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Getting Started With ArgoCD on your Kubernetes Cluster covering Argo CD in Argo (levelup.gitconnected.com).
  - [overcast.blog: GitOps with ArgoCD for Kubernetes](https://overcast.blog/gitops-with-argocd-for-kubernetes-tips-and-tricks-4b926ba75f88) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for overcast.blog: GitOps with ArgoCD for Kubernetes covering Argo CD in Argo (overcast.blog).
  - [overcast.blog: Kubernetes — ArgoCD — Gitlab Webhook Configuration](https://overcast.blog/kubernetes-argocd-gitlab-webhook-configuration-30bc5a75139e) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for overcast.blog: Kubernetes — ArgoCD — Gitlab Webhook Configuration covering Argo CD in Argo (overcast.blog).
## Cloud Native

### Community

  - **(2026)** [ArgoCon North America 2026 Call for Proposals](https://events.linuxfoundation.org/kubecon-cloudnativecon-north-america/co-located-events/argocon)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official Call for Proposals portal for ArgoCon North America 2026. Focuses on collecting real-world architectures, case studies, and enterprise patterns utilizing Argo CD, Argo Workflows, Argo Rollouts, and Argo Events.
### Orchestration

  - **(2023)** [dev.to: The three meanings of "template" in Argo Workflows](https://dev.to/crenshaw_dev/the-three-meanings-of-template-in-argo-workflows-2paf)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Synthesizes the semantic differences and runtime boundaries between the three distinct definitions of 'template' in Argo Workflows. Distinguishes template definitions, invocations, and inline declarations within a workflow manifest, preventing common YAML structure misconfigurations in complex pipelines.
## Argo Rollouts (1)

  - [faun.pub: How Helm Subcharts Make the Transition to Argo Rollouts a Breeze](https://faun.pub/how-helm-subcharts-make-the-transition-to-argo-rollouts-a-breeze-aaf160924dbf) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: How Helm Subcharts Make the Transition to Argo Rollouts a Breeze covering Argo Rollouts in Argo (faun.pub).
  - [faun.pub: Kubernetes Practice — Automating Blue/Green Deployment with Argo Rollouts](https://faun.pub/kubernetes-practice-automating-blue-green-deployment-with-argo-rollouts-2279aa890c53) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Kubernetes Practice — Automating Blue/Green Deployment with Argo Rollouts covering Argo Rollouts in Argo (faun.pub).
## Argo Workflows

  - [blog.argoproj.io: Architecting Workflows For Reliability](https://blog.argoproj.io/architecting-workflows-for-reliability-d33bd720c6cc) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.argoproj.io: Architecting Workflows For Reliability covering Argo Workflows in Argo (blog.argoproj.io).
  - [blog.argoproj.io: Practical Argo Workflows Hardening 🌟](https://blog.argoproj.io/practical-argo-workflows-hardening-dd8429acc1ce) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.argoproj.io: Practical Argo Workflows Hardening 🌟 covering Argo Workflows in Argo (blog.argoproj.io).

---
💡 **Explore Related:** [CI/CD](./cicd.md) | [GitOps](./gitops.md) | [Flux](./flux.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [Ansible](./ansible.md)

