---
type: curation-hub
okf_version: "0.3"
name: "Configuration Management. Ansible"
dimension: "Hardened Infrastructure"
resource_count: 191
fresh_2025_2026_count: 21
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ansible.md"
description: "Top Ansible resources for 2026, AI-ranked: AWX, Gradle Cheat Sheets and more — curated Cloud Native tools, guides and references."
---
# Configuration Management. Ansible

!!! tip "Nubenetes V2 Elite Portal"
    You are browsing the AI-Curated V2 Elite Edition. Looking for the exhaustive list of references? Check out the [**V1 Historical Archive**](/v1/ansible/).

!!! info "Architectural Context"
    Detailed reference for Configuration Management. Ansible in the context of Hardened Infrastructure.

## Architectural Blueprint: Ansible Playbook vs. Role vs. Collection

!!! info "Execute, Reuse, Distribute — Scaling Ansible Automation Workflows"
    Writing automation is one thing; organizing, reusing, and distributing it cleanly across **Red Hat Enterprise Linux (RHEL)**, cloud infrastructure, Kubernetes nodes, and DevOps pipelines is another. Mastering these three layers eliminates copy-paste drift: **[Playbooks](https://docs.ansible.com/projects/ansible/latest/playbook_guide/)** execute workflows across managed hosts, **[Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html)** package tasks, handlers, and templates into reusable units, and **[Collections](https://docs.ansible.com/projects/ansible/latest/collections_guide/)** bundle roles, playbooks, modules, and plugins into versioned artifacts distributed across teams.

| Dimension | [Playbook](https://docs.ansible.com/projects/ansible/latest/playbook_guide/) | [Role](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html) | [Collection](https://docs.ansible.com/projects/ansible/latest/collections_guide/) |
| :--- | :--- | :--- | :--- |
| **Primary Purpose** | **Execute Automation** — defines what automation runs | **Reuse Automation** — organizes standardized components | **Distribute Automation** — packages &amp; versions content |
| **Canonical Unit** | YAML orchestration files (`site.yml`, `deploy.yml`) | Fixed folder tree (`tasks/`, `handlers/`, `templates/`, `defaults/`, `files/`, `vars/`, `meta/`) | Namespaced bundle (`namespace.name`) anchored by `galaxy.yml` |
| **Contains** | Plays, target host patterns, tasks, variables, role references | Tasks, handlers, defaults, variables, Jinja2 templates, static files | Roles, playbooks, custom modules, plugins, docs, Molecule tests |
| **Target Scope** | **Managed Hosts** (RHEL, Linux fleets, cloud VMs, K8s nodes) | **Multiple Playbooks** (`dev.yml`, `staging.yml`, `prod.yml`) | **Multiple Projects and Teams** across repositories |
| **Distribution &amp; Versioning** | Executed directly from project Git repositories / AAP jobs | Referenced from playbooks, Git, or installed via collections | Versioned via SemVer and shared via **[Ansible Galaxy](https://docs.ansible.com/projects/ansible/latest/galaxy/user_guide.html)** or Private Automation Hub |

### How the Three Layers Compose in Production

1. **Playbook (`Execute Automation` — [Playbook Guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/))**:
    - Orchestrates desired state against inventory groups (install packages, configure services, start daemons, invoke roles) and serves as the entrypoint for CI/CD and Red Hat Ansible Automation Platform (`AAP` / `AWX`).
2. **Role (`Reuse Automation` — [Reusing Roles](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html))**:
    - Breaks complex playbooks into self-contained, testable components (`tasks/`, `handlers/`, `templates/`, `defaults/`, `files/`) so teams never duplicate configuration logic across environments.
3. **Collection (`Distribute Automation` — [Collections Guide](https://docs.ansible.com/projects/ansible/latest/collections_guide/), [Collection Structure](https://docs.ansible.com/projects/ansible/latest/dev_guide/developing_collections_structure.html))**:
    - Packages related roles, playbooks, custom Python modules, and plugins under a namespace (`acme.platform_ops`), installed declaratively via `requirements.yml` from **[Ansible Galaxy](https://docs.ansible.com/projects/ansible/latest/galaxy/user_guide.html)** or an internal hub.

```text
# Playbook (site.yml) -> invokes reusable Role inside versioned Collection (acme.platform_ops)
acme.platform_ops/                 # Collection (Distribute across teams &amp; SemVer releases)
├── galaxy.yml                     # Namespace, version, dependencies
├── playbooks/site.yml             # Playbook (Execute against Managed Hosts)
├── roles/webserver/               # Role (Reuse standardized unit across playbooks)
│   ├── tasks/main.yml
│   ├── handlers/main.yml
│   ├── templates/nginx.conf.j2
│   └── defaults/main.yml
└── plugins/modules/               # Custom Ansible modules &amp; plugins
```

<center markdown="1">

[![Ansible Playbook vs. Role vs. Collection — Execute, Reuse and Distribute Automation by Nubenetes](/images/nubenetes_ansible_playbook_role_collection.svg)](/images/nubenetes_ansible_playbook_role_collection.svg)

</center>

*Official References &amp; Cross-Linked Hubs: **[Ansible Playbook Guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/)** · **[Ansible Roles Reuse Guide](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html)** · **[Ansible Collections Guide](https://docs.ansible.com/projects/ansible/latest/collections_guide/)** · **[Using Ansible Galaxy](https://docs.ansible.com/projects/ansible/latest/galaxy/user_guide.html)** · **[Collection Directory Structure](https://docs.ansible.com/projects/ansible/latest/dev_guide/developing_collections_structure.html)** · [IaC](iac.md) · [Terraform](terraform.md) · [Kubernetes Security](kubernetes-security.md) · [Red Hat OpenShift](openshift.md).*


## Automation

### API Integration

#### Ansible HTTP

  - **(2021)** [ansible.com: Automating your business application's REST API with Ansible](https://www.redhat.com/en/technologies/management/ansible/application-delivery)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This guide demonstrates orchestrating custom application workflows and RESTful APIs using Ansible's `uri` module. It details credential authentication, payload handling, and status code verification within a continuous integration or system-provisioning pipeline, eliminating the need for ad-hoc scripting.
### Advanced Orchestration

#### Ansible Extensions

  - **(2020)** [opensource.com: Integrate your calendar with Ansible to avoid schedule conflicts 🌟](https://opensource.com/article/20/10/calendar-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A creative approach to scheduling production changes using Ansible playbooks hooked to digital calendars. It highlights API communication and conditional logic execution inside custom Ansible integrations. Ideal for teams seeking to automate maintenance windows safely.
### Configuration Management

#### Ansible Communities

  - **(2022)** [ansible.com: The Top 10 Ansible Blogs of 2022](https://www.redhat.com/en/blog/top-10-ansible-blogs-2022)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A curated digest of the most impactful Ansible-focused blogs of 2022, highlighting innovations in automation controller integrations, cloud-native operators, and execution environment isolation. This compilation serves as a learning map for engineering teams adapting to enterprise automation patterns and modular collections.
#### Ansible Networking

  - **(2023)** [ansible.com: Fundamentals of Network Automation with Ansible Validated Content using the network.base collection](https://www.redhat.com/en/blog/based-validated-network-content) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This resource covers Ansible's network validated content library, structured to help infrastructure teams quickly adopt reliable network automation capabilities. Focusing on the `network.base` collection, it details architectural standards for managing multi-vendor network fabrics with reusable, pre-validated playbooks and tasks.
  - **(2020)** [ansible.com: Ansible Network Resource Modules: Deep Dive on Return Values](https://www.redhat.com/en/blog/ansible-network-resource-modules-deep-dive-on-return-values) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This technical breakdown examines the structure and execution flow of Ansible Network Resource Modules, focusing on standard return structures (`before`, `after`, and `gathered`). It explains how network engineers can build precise declarative state files for network appliances, enabling idempotent drift correction and structured state auditing.
### Infrastructure As Code

#### Ansible

  - **(2025)** [docs.ansible.com](https://docs.ansible.com) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The definitive technical documentation portal for Ansible. It includes playbooks, modules, inventories, and advanced execution patterns. Engineers refer to this manual for building scalable configuration management and infrastructure-as-code deployments.
#### Ansible Experience

  - **(2020)** [opensource.com: My first day using Ansible](https://opensource.com/article/20/10/first-day-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A reflective developer-experience piece outlining initial onboarding pain points and successes with Ansible. The author covers YAML structure, hosts file syntax, and basic ad-hoc commands. Helpful for understanding typical learning curves of new engineers.
#### Ansible Introduction

  - **(2021)** [dureka.co: What Is Ansible?](https://www.edureka.co/blog/what-is-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory training resource detailing how Ansible leverages an agentless architecture to manage target environments. It explains playbooks, tasks, and the idempotent model that prevents state drifting. Recommended for engineers transitioning from manual system administration.
  - **(2019)** [opensource.com: A quickstart guide to Ansible 🌟](https://opensource.com/article/19/2/quickstart-guide-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A fast-paced guide to configuring Ansible controller environments and target nodes. It simplifies SSH authentication setups and inventory management. This article is ideal for starting with local automation in sandboxed test labs.
#### Ansible Lab Setup

  - **(2020)** [opensource.com: Set up an Ansible lab in 20 minutes](https://opensource.com/article/20/12/ansible-lab)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A rapid, step-by-step setup guide for creating a local, containerized or virtualized Ansible test environment. It helps engineers quickly practice playbook execution, SSH configuration, and inventory targeting without risk. Highly practical for sandbox experimentation.
#### Ansible Linux Modules

  - **(2020)** [opensource.com: 10 Ansible modules for Linux system automation c](https://opensource.com/article/20/10/ansible-modules-linux)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep dive into ten foundational Ansible modules for Linux OS administration (copy, service, template, user, etc.). This acts as a reference for writing stable, repeatable configuration scripts on host systems. Highly useful for managing underlying Kubernetes node environments.
#### Ansible Management

  - **(2020)** [opensource.com: How to install software with Ansible](https://opensource.com/article/20/9/install-packages-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A task-oriented tutorial explaining package management across multiple Linux distributions using Ansible. It illustrates the declarative use of apt, yum, and dnf modules. Essential for automating bare-metal or VM-based virtualized resources.
#### Ansible Training

  - **(2024)** [redhat.com: Ansible Essentials: Simplicity in Automation Technical Overview (Free Course) 🌟](https://www.redhat.com/en/services/training/au094-ansible-essentials-simplicity-automation-technical-overview)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A free, official Red Hat technical training course outlining the foundations of YAML configuration, agentless execution, and task execution patterns. Ideal for onboarding engineers to standard enterprise automation playbooks safely and effectively.
#### Ansible Use Cases

  - **(2020)** [opensource.com: 7 things you can do with Ansible right now](https://opensource.com/article/20/9/ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Highlights versatile use cases for Ansible beyond simple package installs, such as configuration drift remediation, system health auditing, and network routing updates. Shows how it acts as an automation framework across modern corporate infrastructure.
#### Cloud Automation

  - **(2021)** [zdnet.com: ed Hat expands Ansible ready to run cloud programs 🌟](https://www.zdnet.com/article/red-hat-expands-ansible-ready-to-run-cloud-programs)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines Red Hat's expanding cloud-native marketplace initiatives, detailing pre-integrated Ansible playbooks for public cloud vendors. This eases deployment boundaries on AWS, Azure, and Google Cloud, making it highly relevant for platform teams architecting unified multi-cloud automation planes.
#### Developer Experience

  - **(2021)** [redhat.com: Renewing my thrill at work with Ansible](https://www.redhat.com/en/blog/renewed-thrill-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practitioner's personal narrative showing how shifting from manual scripts to structured declarative YAML improves engineering efficiency. It showcases how automation reduces operational fatigue, shifting dev focus toward building features. A solid developer-advocate study of Ansible benefits.
### Infrastructure Management

#### Ansible Collections

  - **(2020)** [ansible.com: Announcing the Red Hat Enterprise Linux Certified Ansible Collection 🌟](https://www.redhat.com/en/blog/announcing-the-red-hat-enterprise-linux-certified-ansible-collection) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Announcement of the Red Hat Enterprise Linux (RHEL) System Roles as certified Ansible collections. This allows sysadmins to manage core operating system configuration parameters (network interfaces, SELinux, firewall rules, and storage pools) using vendor-supported, stable, and declarative code modules.
#### Satellite

  - **(2021)** [ansible.com: Automating Red Hat Satellite with Ansible](https://www.redhat.com/en/blog/automating-red-hat-satellite-with-ansible) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This technical resource details integrating Ansible with Red Hat Satellite to manage enterprise OS life cycles. It explains using Satellite Collections to provision instances, register hosts to subscription channels, and configure patch schedules automatically across large-scale physical and cloud environments.
### Kubernetes Management

#### Ansible Integration

  - **(2020)** [opensource.com: Automate your container orchestration with Ansible modules for Kubernetes 🌟](https://opensource.com/article/20/9/ansible-modules-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the deployment of Kubernetes manifests directly using Ansible's native modules (k8s module). It demonstrates how to orchestrate complex Helm charts and resource configurations programmatically. This bridges the divide between standard IaC pipelines and cluster environments.
#### Openshift Integration

  - **(2020)** [openshift.com: Ansible and OpenShift: Connecting for Success 🌟](https://www.redhat.com/en/blog/ansible-and-openshift-connecting-for-success)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Focuses on Red Hat's strategy for scaling hybrid deployments through OpenShift and Ansible integrations. It discusses using Ansible to handle Day-2 cluster operations, such as external storage provisioning and network switch configurations. Essential for hybrid enterprise architectures.
#### Red Hat and Ansible

  - **(2020)** [siliconangle.com: Red Hat ties Ansible automation to Kubernetes cluster management 🌟](https://siliconangle.com/2020/10/13/red-hat-ties-ansible-automation-kubernetes-cluster-management)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An industry report covering Red Hat's native convergence of Ansible and Kubernetes cluster management via Advanced Cluster Management (ACM). This integration empowers teams to configure physical network layers and bare-metal nodes dynamically as Kubernetes clusters scale out.
  - **(2020)** [thenewstack.io: Red Hat Brings Ansible Automation to Kubernetes 🌟](https://thenewstack.io/red-hat-brings-ansible-automation-to-kubernetes)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Explains how Red Hat bridges legacy VM architecture with container orchestration. By utilizing Ansible operators inside Kubernetes, operations teams can trigger external automation workflows from cloud-native custom resources, drastically simplifying hybrid cloud integrations.
#### Red Hat Ecosystem

  - **(2020)** [theregister.com: Juggling Ansible, OpenShift and K8s? This is for you: Red Hat couples automation to cluster management](https://www.theregister.com/software/2020/10/14/juggling-ansible-openshift-and-k8s-this-is-for-you-red-hat-couples-automation-to-cluster-management/656846) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An analytical piece detailing how architects manage complex workflows across bare-metal systems, OpenShift, and standard Kubernetes clusters. It underscores how Ansible bridges the gaps that cloud-native orchestration engines cannot directly reach, minimizing system isolation and manual intervention.
### Platform

#### Ansible AAP

  - **(2021)** [ansible.com: Introducing Ansible Automation Platform 2](https://www.redhat.com/en/blog/introducing-ansible-automation-platform-2) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This article introduces Ansible Automation Platform 2, showcasing its containerized architecture shift. By replacing standard python virtualenvs with execution environments (isolated containers containing all Python/Ansible dependencies), AAP 2 solves scalability limitations and drift issues across enterprise deployment nodes.
  - **(2020)** [ansible.com: Red Hat Ansible Automation Platform 1.2](https://www.redhat.com/en/blog/now-available-red-hat-ansible-automation-platform-1.2) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Overview of the legacy Red Hat Ansible Automation Platform v1.2 release. It highlights the convergence of Ansible Tower, Engine, and Network Engine, alongside introducing private automation hubs to store and control internal automation content within secure environments.
## Automation and Orchestration

### AI and Automation

#### Code Generation

  - **(2023)** [ansible.ai](https://www.redhat.com/en/technologies/management/ansible/ai-automation)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Overview of Red Hat's automated intelligence strategy. Explores AI integration within playbook authoring tools to accelerate operational workflows, automate syntax validation, and optimize task declarations.
  - **(2023)** [redhat.com: Red Hat Ansible Lightspeed with IBM watsonx Code Assistant](https://www.redhat.com/en/technologies/management/ansible/automation-coding-assistant)  <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Architectural breakdown of Red Hat Ansible Lightspeed powered by IBM watsonx Code Assistant. Analyzes the generative model converting raw text prompts to stable, context-aware Ansible tasks.
### Ansible (1)

#### Application Delivery

  - **(2021)** [developers.redhat.com: Set up mod_cluster for Red Hat JBoss Web Server with Ansible](https://developers.redhat.com/articles/2021/09/28/set-modcluster-red-hat-jboss-web-server-ansible) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Guides system engineers on configuring mod_cluster web server components inside Red Hat JBoss environments. Shows how to dynamically balance traffic routing paths using automated playbooks.
#### Control Flow

  - **(2023)** [tomsitcafe.com: Conditional statements – making decisions in Ansible code](https://tomsitcafe.com/2023/02/17/conditional-statements-making-decisions-in-ansible-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Deep dive into conditional execution mechanisms within Ansible playbooks. Illustrates dynamic logic control using `when` blocks, registered outputs, and complex Jinja2 conditional expressions to manage multi-os targets.
#### Data Structures

  - **(2022)** [redhat.com/sysadmin/ansible-lists-dictionaries-yaml: How to work with lists and dictionaries in Ansible 🌟](https://www.redhat.com/en/blog/ansible-lists-dictionaries-yaml)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical deep dive demonstrating the manipulation of complex YAML lists and dictionaries in Ansible. Explores mapping, filtering, and joining complex host matrices with native Jinja2 structures.
#### Foundations

  - **(2022)** [learning-devops-tools-with-nandita.blogspot.com: Overview of Ansible and Ansible Playbooks](https://learning-devops-tools-with-nandita.blogspot.com/2022/08/overview-of-ansible-and-ansible.html)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An foundational introduction to Ansible configuration management, detailing the core architecture, agentless push model, and YAML playbook structures. Clarifies how task-state validation enforces declarative infrastructure configurations.
#### Playbook Architecture

  - **(2021)** [dlford.io: Orchestrate Your Systems with Ansible Playbooks - How to Home Lab Part 10 🌟](https://www.dlford.io/ansible-orchestration-how-to-home-lab-part-10)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Practical blueprint for orchestrating home lab infrastructures using modular Ansible playbooks. Curator Insight highlights its step-by-step approach to mapping variables, while Live Grounding validates its continued relevance for self-hosted DevOps environments using decoupled role directories.
#### Playbook Design

  - **(2023)** [tomsitcafe.com: Getting started with Ansible playbooks: more steps towards DevOps](https://tomsitcafe.com/2023/02/14/getting-started-with-ansible-playbooks-more-steps-towards-devops)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores the anatomy of fundamental Ansible playbooks, focusing on variable declaration, inventory definition, and core task blocks. Guides operators transitioning from shell scripts to declarative orchestration.
#### Project Structure

  - **(2023)** [tomsitcafe.com: Let’s use a more flexible directory structure for an Ansible project](https://tomsitcafe.com/2023/05/11/lets-use-a-more-flexible-directory-structure-for-an-ansible-project)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Evaluates architectural patterns for structural scaling in Ansible. Recommends multi-environment directories, external roles, and separated configuration scopes to maximize system maintenance and clarity.
#### Reference Architectures

  - **(2024)** [==Ansible for DevOps Examples==](https://github.com/geerlingguy/ansible-for-devops) <span class='md-tag md-tag--info'>⭐ 9939</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-253833c4" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 9 L 20 12 L 30 4 L 40 8 L 50 5" fill="none" stroke="url(#spark-grad-253833c4)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The premier community-standard GitHub repository containing configuration blueprints for Jeff Geerling's 'Ansible for DevOps'. Serves as a primary reference for deploying Kubernetes clusters and microservices.
#### Reference Projects

  - **(2023)** [middlewareinventory.com: Ansible Playbook Examples – Sample Ansible Playbooks | Devops Junction](https://www.middlewareinventory.com/blog/ansible-playbook-example)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A collection of practical Ansible playbook blueprints. Offers concrete system administration examples covering package management, file state adjustments, and cron-job automation.
  - **(2020)** [github.com/naveensilver/Ansible](https://github.com/naveensilver/Ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Open-source repository archiving custom Ansible playbooks, tasks, and configurations for diverse operational setups. Serves as a useful template library for practical implementation reference.
#### Task Lifecycle

  - **(2023)** [tomsitcafe.com: How to implement and use handlers in Ansible code?](https://tomsitcafe.com/2023/03/06/how-to-implement-and-use-handlers-in-ansible-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Covers design patterns for Ansible handlers, focusing on event-driven task execution. Shows how to trigger service reloads or post-installation actions only when underlying states are programmatically mutated.
#### Templating

  - **(2023)** [infraxpertzz.com: Deploying Custom Files with Jinja2 Template 🌟](https://infraxpertzz.com/deploying-custom-files-with-jinja2-template)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Demonstrates file manipulation techniques using the `template` module. Focuses on transforming standard templates into application parameters during environment deployments.
  - **(2023)** [tomsitcafe.com: Configuration file blueprints: Jinja2 templates in the Ansible code](https://tomsitcafe.com/2023/03/13/configuration-file-blueprints-jinja2-templates-in-the-ansible-code)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comprehensive guide to combining dynamic system variables with Jinja2 templates. Demonstrates how to write portable templates for production file delivery and custom microservice configurations.
#### Troubleshooting

  - **(2023)** [tomsitcafe.com: Mastering Ansible: Navigating the Most Common Errors and Mistakes](https://tomsitcafe.com/2023/06/02/mastering-ansible-navigating-the-most-common-errors-and-mistakes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Compiles and diagnoses common developer anti-patterns in Ansible. Discusses task failures, unhandled error structures, inventory syntax problems, and execution privilege elevation errors with clear remediations.
### Ansible Developer Tooling

#### CLI and TUI

  - **(2024)** [pypi.org: ansible-navigator 🌟](https://pypi.org/project/ansible-navigator) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — A core CLI/TUI interactive developer environment tool for managing, reviewing, and linting playbooks within containerized Execution Environments. Replaces legacy direct CLI runs.
### Ansible Ecosystem

#### Cloud Inventory

  - **(2023)** [devopscube.com: How to Setup Ansible AWS Dynamic Inventory](https://devopscube.com/setup-ansible-aws-dynamic-inventory)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Hands-on guide to implementing dynamic AWS EC2 inventories in Ansible. Details configuration of the `amazon.aws.aws_ec2` plugin to query live infrastructure metadata, replacing brittle static inventory files.
#### Collections

  - **(2024)** [Amazon AWS Collection 🌟](https://github.com/ansible-collections/amazon.aws) <span class='md-tag md-tag--info'>⭐ 388</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-f6eae7ba" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 2 L 20 8 L 30 9 L 40 2 L 50 4" fill="none" stroke="url(#spark-grad-f6eae7ba)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="4" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ GPL-3.0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official Amazon Web Services Content Collection for Ansible. Provides production-ready modules for provisioning, updating, and de-provisioning EC2, VPC, S3, and RDS infrastructure assets.
  - **(2024)** [Ansible Collections 🌟](https://github.com/ansible-collections) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Upstream GitHub organization containing certified and community Ansible Content Collections. Reflects the modern decentralized packaging model of the modern Ansible ecosystem.
  - **(2023)** [Radware/radware-ansible: Radware Ansible Collection](https://github.com/Radware/radware-ansible) <span class='md-tag md-tag--info'>⭐ 10</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-67838751" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 13 L 20 11 L 30 2 L 40 8 L 50 12" fill="none" stroke="url(#spark-grad-67838751)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="12" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ GPL-3.0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Specialized Ansible Content Collection optimized for provisioning and managing Radware networking nodes, load balancers, and cloud security suites programmatically.
### Ansible Extensibility

#### Module Development

  - **(2024)** [docs.ansible.com: Developing Ansible modules](https://docs.ansible.com/projects/ansible/latest/dev_guide/developing_modules_general.html) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official engineering documentation guiding development of custom Ansible modules. Details internal Python dependencies, standard exit codes, state validation, and interface expectations.
  - **(2023)** [techforce1.nl: Creating your first Ansible module](https://techforce1.nl/creating-your-first-ansible-module) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A developer-focused guide on writing custom Ansible modules using Python. Focuses on subclassing native utilities, validating input configurations, and programmatically reporting task execution status.
### Ansible GUI

#### Semaphore UI

  - **(2023)** [thenewstack.io: How to Put a GUI on Ansible, Using Semaphore](https://thenewstack.io/how-to-put-a-gui-on-ansible-using-semaphore)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Detailed, step-by-step tutorial on deploying and managing Semaphore UI. Highlights configuration of inventory integration, credential injection, and user role management.
  - **(2023)** [tomsitcafe.com: Enhancing Ansible Automation: Exploring the Power of Ansible Semaphore, a Modern Open-Source GUI](https://tomsitcafe.com/2023/05/15/ansible-semaphore-a-modern-open-source-gui-for-our-ansible-automation)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Overview of Semaphore, an lightweight, open-source web-based management UI for Ansible playbooks. Discusses its usefulness as a low-overhead, resource-efficient alternative to Red Hat AWX or Tower.
### Ansible Integration (1)

#### API Automation

  - **(2023)** [tomsitcafe.com: Automating APIs with Ansible: A Comprehensive Guide](https://tomsitcafe.com/2023/06/09/automating-apis-with-ansible-a-comprehensive-guide)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Guide on managing and interfacing with API endpoints using Ansible's `uri` module. Covers REST payloads, HTTP authentication, and response code assertion to orchestrate cloud microservices.
  - **(2022)** [steampunk.si: Let us give Ansible a REST](https://steampunk.si/blog/let-us-give-ansible-a-rest) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines advanced patterns of REST API orchestration. Discusses robust exception-handling, rate-limiting, and state-reconciliation when interacting with distributed microservice control planes.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2021)** [opensource.com: Using Ansible with REST APIs](https://opensource.com/article/21/9/ansible-rest-apis)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Guides operators on constructing robust workflows that consume external RESTful services. Explains parsing, filtering, and conditional logic application over retrieved JSON payloads.
    - **(2021)** [redhat.com: Using Ansible to interact with web endpoints](https://www.redhat.com/en/blog/ansible-web-endpoints)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Red Hat technical guide detailing the integration of Ansible tasks with web service endpoints. Demonstrates querying system telemetry and automating security configuration updates via standard API hooks.
    - **(2017)** [linuxctl.com: Ansible - Interacting with external REST API](https://linuxctl.com/2017/01/ansible---interacting-with-external-rest-api)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Classic technical overview of API orchestration inside Ansible. Demonstrates raw RESTful request design to manage legacy web applications that lack official content collections.

### Ansible Platforms

#### Local Development

  - **(2022)** [developers.redhat.com: How to install VMs and Ansible Automation Platform on Mac M1](https://developers.redhat.com/articles/2022/10/25/how-install-vms-and-ansible-automation-platform-mac-m1) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Detailed engineering guide for configuring local VM environments and deploying Red Hat Ansible Automation Platform (AAP) on Apple Silicon (M1/M2) hardware. Demonstrates hypervisor compatibility layers and target architecture translation.
### Ansible Quality Assurance

#### Static Analysis

  - **(2023)** [ansible.com: Creating Custom Rules for Ansible Lint](https://www.redhat.com/en/blog/creating-custom-rules-for-ansible-lint) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — In-depth tutorial explaining the creation of custom rules for `ansible-lint` using Python. Essential for platform engineering groups enforcing code quality standards, security compliance, and organizational guardrails across repositories.
### Ansible Security

#### Secret Management

  - **(2023)** [tomsitcafe.com: Handling sensitive data with Ansible Vault: encrypting strings instead of files](https://tomsitcafe.com/2023/03/16/handling-sensitive-data-with-ansible-vault-encrypting-strings-instead-of-files)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Focuses on best-practice implementations of `ansible-vault` for granular string-level cryptography. Helps secure sensitive credentials and API tokens inside version-controlled Git files without encrypting entire playbooks.
### Configuration Management (1)

#### Ansible AWX

  - **(2026)** [==AWX==](https://github.com/ansible/awx) <span class='md-tag md-tag--info'>⭐ 15453</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-83cb96df" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 9 L 10 13 L 20 8 L 30 4 L 40 9 L 50 2" fill="none" stroke="url(#spark-grad-83cb96df)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — AWX serves as the open-source upstream project for Ansible Automation Platform/Tower. Written in Django and React, it provides a web-based user interface, REST API, and task engine to centrally manage Ansible inventories, credentials, playbooks, and scheduling in containerized environments.
#### Ansible Kubernetes Module

  - **(2024)** [**docs.ansible.com: kubernetes.core.k8s – Manage Kubernetes objects**](https://docs.ansible.com/projects/ansible/latest/collections/kubernetes/core/k8s_module.html) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Official documentation for the cornerstone `kubernetes.core.k8s` module. It allows direct, declarative definition of Kubernetes objects inside Ansible playbooks using native YAML manifest definitions, enabling a blended hybrid orchestration pattern.
### Enterprise Platform

#### Architecture

  - **(2021)** [redhat.com: From the datacenter to the edge: The open hybrid cloud vision for Red Hat Ansible Automation Platform 2](https://www.redhat.com/en/blog/datacenter-edge-open-hybrid-cloud-vision-red-hat-ansible-automation-platform-2) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the shift to distributed execution plane models in AAP 2. Replaces monolithic scheduler architecture with portable, lightweight execution environments optimized for edge sites.
#### Mainframe Automation

  - **(2023)** [community.ibm.com: Red Hat Ansible Automation Platform on IBM Z and IBM LinuxONE is generally available now!](https://community.ibm.com/community/user/blogs/daniel-jast1/2023/12/07/red-hat-aap-on-ibm-z-and-linuxone) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Analyzes the availability of Red Hat Ansible Automation Platform on IBM Z and LinuxONE. Bridges legacy mainframe operating systems with modern infrastructure-as-code and configuration workflows.
#### Partnership

  - **(2022)** [redhat.com: Redefining the possibilities of IT automation across your ecosystem with Red Hat partners](https://www.redhat.com/en/blog/redefining-possibilities-it-automation-across-your-ecosystem-red-hat-partners)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Evaluates Red Hat's ecosystem collaboration strategy, focusing on certified infrastructure plugins. Covers streamlined workflows developed alongside AWS, Cisco, and F5 networking nodes.
#### Releases

  - **(2021)** [crn.com: IBM’s Red Hat Reveals Ansible Automation Platform 2 Early Access](https://www.crn.com/news/cloud/ibm-s-red-hat-reveals-ansible-automation-platform-2-early-access)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Early access architecture overview of Ansible Automation Platform 2. Highlights migration of task-execution modules to isolated container engines, decoupling control loops from hosts.
  - **(2021)** [devops.com: Red Hat Extends Scope of Ansible Automation Ambitions](https://devops.com/red-hat-extends-scope-of-ansible-automation-ambitions)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines the strategic expansion of AAP 2 automation layers. Explores decoupling control loops from target runtimes and shifting execution flows closer to network boundaries and multi-cloud edges.
  - **(2021)** [redhat.com: Red Hat Ansible Automation Platform Enhancements and New Certified Ansible Content Collections Refine the Automation Experience to Drive Business Imperatives](https://www.redhat.com/en/about/press-releases/red-hat-ansible-automation-platform-enhancements-and-new-certified-ansible-content-collections-refine-automation-experience-drive-business-imperatives)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Press release detailing structural updates to Red Hat Ansible Automation Platform. Evaluates certified collections integrations designed to unify cloud, edge, and hybrid container automation.
### Templating Engine

#### Jinja

  - **(2024)** [==jinja 🌟==](https://github.com/pallets/jinja) <span class='md-tag md-tag--info'>⭐ 11664</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-6eaee9a0" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 4 L 10 3 L 20 3 L 30 2 L 40 13 L 50 5" fill="none" stroke="url(#spark-grad-6eaee9a0)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-3-Clause</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The official repository for Jinja, the ubiquitous Python-based templating engine. Jinja underpins all dynamic evaluation structures inside Ansible, enabling programmatic infrastructure assembly.
## Books

  - [redhat.com: The Automated Enterprise](https://www.redhat.com/en/engage/automated-enterprise-e-book) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for redhat.com: The Automated Enterprise covering Books in Ansible (redhat.com).
## Cloud Infrastructure

### AWS

#### Marketplace

  - **(2024)** [AWS Marketplace (AMIs): AWX/Tower](https://aws.amazon.com/marketplace/search/results?searchTerms=tower)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A curated catalog of Amazon Machine Images (AMIs) featuring pre-configured deployments of Ansible Tower and AWX. This enables fast, turn-key deployment of configuration management control centers within VPC structures on AWS.
### Ansible (2)

#### Cloud Provisioning

  - **(2024)** [Public Cloud Guides 🌟](https://docs.ansible.com/projects/ansible/latest/scenario_guides/cloud_guides.html) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official scenario guides showing how to use Ansible to provision, manage, and orchestrate resources across AWS, Azure, Google Cloud, and other major hyper-scalers using native cloud modules.
## Cloud Native and Orchestration

### Coexistence

#### Kubernetes Vs Ansible

  - **(2023)** [devopsinside.com: Is Kubernetes killing tools like Ansible?](https://devopsinside.com/how-kubernetes-is-killing-tools-like-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Provides an architectural analysis of the symbiotic relationship between GitOps/Kubernetes and Ansible. Demonstrates that while Kubernetes excels at scheduling containers, Ansible remains essential for provisioning the underlying OS and physical compute infrastructure.
### Foundations (1)

#### Comparison

  - **(2023)** [intellipaat.com: Ansible vs Kubernetes vs Docker](https://intellipaat.com/blog/ansible-vs-kubernetes-vs-docker)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comparative breakdown defining the roles of Ansible, Docker, and Kubernetes in a modern platform ecosystem. Outlines physical setup layers, container virtualization, and orchestration scheduling.
### Kubernetes

#### Bootstrap and Cluster Ops

  - **(2024)** [**github.com/k3s-io/k3s-ansible 🌟**](https://github.com/k3s-io/k3s-ansible) <span class='md-tag md-tag--info'>⭐ 2888</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-6e821e77" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 12 L 20 6 L 30 5 L 40 5 L 50 5" fill="none" stroke="url(#spark-grad-6e821e77)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The production-standard repository for automating K3s lightweight Kubernetes cluster deployments using Ansible. Fully covers control plane initialization, high availability setups, and agent cluster joins.
  - **(2024)** [github.com/PyratLabs/ansible-role-k3s 🌟](https://github.com/PyratLabs/ansible-role-k3s) <span class='md-tag md-tag--info'>⭐ 713</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-888a4f54" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 12 L 10 11 L 20 10 L 30 11 L 40 5 L 50 8" fill="none" stroke="url(#spark-grad-888a4f54)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="8" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ BSD-3-Clause</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Highly structured, modular Ansible role tailored for deploying K3s. Implements fine-grained host configuration and robust systemd lifecycle management over target K3s nodes.
#### Event-driven Automation

  - **(2023)** [ansible.com: Kubernetes Meets Event-Driven Ansible 🌟](https://www.redhat.com/en/blog/kubernetes-meets-event-driven-ansible) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores the intersection of Event-Driven Ansible (EDA) and Kubernetes environments. Details using rulebooks to ingest K8s events and automate remediation workflows, scaling operations, and policy compliance.
## Configuration Management With Ansible DevOps Tool

  - [analyticsindiamag.com: Ansible vs Docker: A Detailed Comparison Of DevOps Tools](https://analyticsindiamag.com/ai-trends/ansible-vs-docker-a-detailed-comparison-of-devops-tools) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for analyticsindiamag.com: Ansible vs Docker: A Detailed Comparison Of DevOps Tools covering Configuration Management with Ansible DevOps Tool in Ansible (analyticsindiamag.com).
  - [Dzone: 10 easy to use modules in ansible](https://dzone.com/articles/10-easy-to-use-modules-in-ansible-1)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Dzone: 10 easy to use modules in ansible covering Configuration Management with Ansible DevOps Tool in Ansible (dzone.com).
  - [Dzone: Part 2: Deploying Applications](https://dzone.com/articles/part-2-deploying-applications)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Dzone: Part 2: Deploying Applications covering Configuration Management with Ansible DevOps Tool in Ansible (dzone.com).
  - [Dzone: Running Ansible at Scale](https://dzone.com/articles/running-ansible-at-scale)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Dzone: Running Ansible at Scale covering Configuration Management with Ansible DevOps Tool in Ansible (dzone.com).
## Container Orchestration

### Docker Swarm

#### Deployments

  - **(2021)** [maquinasvirtuales.eu: Docker Swarm: Instalar Ansible AWX](https://www.maquinasvirtuales.eu/docker-swarm-instalar-ansible-awx)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Spanish language guide detailing the installation and configuration of Ansible AWX on Docker Swarm. Since modern AWX development has strictly pivoted to Kubernetes/AWX Operator, this resource serves primarily as a legacy reference for swarm-based topologies.
### Kubernetes (1)

#### Ansible Integration (2)

  - **(2025)** [ansibleforkubernetes.com 🌟](https://www.ansibleforkubernetes.com) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Reference site for Jeff Geerling's "Ansible for Kubernetes" book. It showcases advanced architectural patterns using Ansible to orchestrate cloud-native Kubernetes systems, write custom operators, and manage application lifecycles inside pods.
#### Deployments (1)

  - **(2022)** [linuxsysadmins.com: Install Ansible AWX on Kubernetes in 5 minutes](https://www.linuxsysadmins.com/install-ansible-awx-on-kubernetes) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A rapid deployment guide demonstrating how to bootstrap an instance of Ansible AWX on a Kubernetes cluster using the AWX Operator. It covers namespace preparation, applying the custom resource manifest, and verifying initial service exposures.
#### Helm

  - **(2024)** [artifacthub.io: Helm Charts - AWX](https://artifacthub.io/packages/search?ts_query_web=awx&sort=relevance&page=1) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Helm Charts indexing service for AWX deployments on Kubernetes. While the AWX Operator is the official, Red Hat-endorsed packaging system, third-party and legacy Helm Charts exist to satisfy custom, manifest-driven deployment architectures.
#### Helm Integration

  - **(2024)** [docs.ansible.com: kubernetes.core.helm module – Manages Kubernetes packages with the Helm package manager](https://docs.ansible.com/projects/ansible/latest/collections/kubernetes/core/helm_module.html) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official reference for the `kubernetes.core.helm` Ansible module. This enables declarative state management of Helm packages inside Kubernetes clusters directly from playbooks, bridging traditional automation with modern GitOps pipelines.
  - **(2024)** [docs.ansible.com: kubernetes.core.helm_plugin module – Manage Helm plugins](https://docs.ansible.com/projects/ansible/latest/collections/kubernetes/core/helm_plugin_module.html) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official documentation detailing Ansible's `kubernetes.core.helm_plugin` module. This module automates the installation, update, and removal of core Helm plugins, streamlining toolchain dependencies directly on administrative cluster environments.
#### Object Management

  - **(2022)** [adamtheautomator.com: How to Use the Ansible Kubernetes Module](https://adamtheautomator.com/ansible-kubernetes) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A technical tutorial focusing on deploying applications inside Kubernetes utilizing the `k8s` Ansible module. It highlights authentication patterns, namespace orchestration, and managing deployments or services using declarative syntax.
#### Operators

  - **(2026)** [**AWX Operator**](https://github.com/ansible/awx-operator) <span class='md-tag md-tag--info'>⭐ 1487</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-69f7bf8d" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 7 L 20 3 L 30 3 L 40 12 L 50 5" fill="none" stroke="url(#spark-grad-69f7bf8d)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The AWX Operator is a cloud-native Kubernetes Operator designed to automate the deployment, lifecycle management, scaling, and upgrades of AWX. By leveraging Custom Resource Definitions (CRDs), it simplifies complex Postgres and web-app state management inside K8s.
## Continuous Integration

### Jenkins

#### Automation Server

  - **(2026)** [Jenkins](https://www.jenkins.io) <span class='md-tag md-tag--warning'>[JAVA CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Jenkins remains the foundational open-source automation server supporting highly extensible CI/CD pipelines. Its exhaustive plugin ecosystem allows seamless orchestration of Ansible runs, Git operations, and target-system provisioning as part of delivery loops.
## DevOps and Learning Resources

### Video Courses

#### Ansible (3)

  - **(2023)** [youtube playlist: Ansible Tutorial - by Infra Xpertzz 🌟](https://www.youtube.com/playlist?list=PLOwxB_PX3s3WSfhzVtwhxXwy7QpkmtnzR)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Video-driven learning path focusing on task controls and failure remediation. Teaches handlers, block-rescue operations, and robust error management patterns within unstable systems.
  - **(2022)** [youtube playlist: Ansible Tutorial - by Thetips4you 🌟](https://www.youtube.com/playlist?list=PLVx1qovxj-al0Knm1A0eEXfGyd5kCi16p)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — An extensive video tutorial series mapping out foundational DevOps patterns using Ansible. Progresses from single-target ad-hoc commands to complex corporate role orchestration.
  - **(2021)** [youtube: Ansible for beginners - by XavkiEn](https://www.youtube.com/playlist?list=PLWZKNB9waqIXEL-NIapWwIADPtkspe9vk) <span class='md-tag md-tag--warning'>[FRENCH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introductory video tutorial cataloging infrastructure automation concepts in French. Perfect for engineering teams building foundational declarative syntax and control loop capabilities.
#### Practical Labs

  - **(2021)** [youtube: Exercises / Monitoring : How to install node exporter 🌟](https://www.youtube.com/watch?v=NgRuap0MmZw&ab_channel=XavkiEn) <span class='md-tag md-tag--warning'>[FRENCH CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Practical lab illustrating the deployment of Prometheus Node Exporter. Details how to utilize modular Ansible roles to dynamically configure, enable, and monitor Linux targets.
## Devsecops and Registry

### Java Tools

#### Gradle Reference

  - **(2026)** [==Gradle Cheat Sheets==](https://nubenetes.com/cheatsheets) <span class='md-tag md-tag--warning'>[SPANISH CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — High-density command syntax cheatsheet for Gradle, highlighting Kotlin/Groovy DSL setups, caching options, task graphs management, and daemon management to significantly improve build execution times.
## Infrastructure As Code (1)

### Ansible (4)

#### Application Servers

  - **(2021)** [developers.redhat.com: Automate Red Hat JBoss Web Server deployments with Ansible](https://developers.redhat.com/articles/2021/08/30/automate-red-hat-jboss-web-server-deployments-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Automates deployment and cluster routing for enterprise Red Hat JBoss Web Server (JWS) environments. Illustrates how to orchestrate JBoss installations, execute configuration templating, and deploy Java war artifacts securely.
#### Automation (1)

  - **(2021)** [opensource.com: How I keep my file folders tidy with Ansible](https://opensource.com/article/21/9/keep-folders-tidy-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines practical patterns utilizing system file management modules to implement directory cleanup pipelines. Discusses setting metadata states, purging logs, and securing directory permissions dynamically.
#### Best Practices

  - **(2021)** [opensource.com: 5 tips for choosing an Ansible collection that's right for you](https://opensource.com/article/21/3/ansible-collections)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical framework for evaluating and selecting Ansible Collections from Galaxy. It highlights assessment metrics such as maintainability, documentation quality, namespace conventions, and community engagement to mitigate security and stability risks in automation supply chains.
#### CLI Operations

  - **(2021)** [cloudbees.com: Getting Started Quickly With Ansible Ad Hoc Commands](https://www.cloudbees.com/blog/getting-started-quickly-with-ansible-ad-hoc-commands) <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Quickstart manual introducing core CLI execution flags. Guides administrators through managing services, querying infrastructure facts, and auditing system state metrics without the overhead of playbooks.
  - **(2021)** [redhat.com: Deep dive into Ansible ad hoc commands](https://www.redhat.com/en/blog/ansible-ad-hoc-commands) <span class='md-tag md-tag--warning'>[SHELL CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep-dive review of Ansible's ad hoc execution framework. Details parameter tuning, custom module invocation, inline parameter strings, and executing operations in parallel across large inventories.
#### Cloud Collections

  - **(2022)** [**oci-ansible-collection.readthedocs.io**](https://oci-ansible-collection.readthedocs.io/en/latest) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Official Sphinx documentation detailing Oracle Cloud Infrastructure (OCI) Ansible Collection. It gives DevOps engineers a standardized declarative approach to provisioning and managing OCI virtual networks, compute instances, database nodes, and object storage systems.
#### Cloud Integration

  - **(2021)** [cloud.google.com: How to deploy the Google Cloud Ops Agent with Ansible](https://cloud.google.com/blog/products/operations/use-ansible-to-deploy-the-google-cloud-ops-agent) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Provides a deployment playbook for installing the Google Cloud Ops Agent across diverse VM groups. Shows how to automate logging and metrics configurations, streamlining GCP telemetry pipelines.
  - **(2021)** [middlewareinventory.com: How to use ansible with S3 – Ansible aws_s3 examples | Devops Junction](https://www.middlewareinventory.com/blog/ansible-aws_s3-example) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details utilizing AWS collection modules inside Ansible, specifically focusing on the 'aws_s3' module. Covers bucket creation, security policy management, data transfers, and credential resolution within playbooks.
  - **(2021)** [techbeatly.com: Ansible for Infrastructure Provisioning in AWS | Ansible Real Life Series - youtube](https://techbeatly.com/ansible-for-infrastructure-provisioning-in-aws-ansible-real-life-series) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A video walk-through covering end-to-end AWS provisioning with Ansible. Demonstrates spawning target EC2 virtual compute hosts, binding security group topologies, setting up VPC parameters, and managing tags.
#### Cloud Integrations

  - **(2021)** [redhat.com: Red Hat Brings Industry-Leading Ansible Automation Platform to **Microsoft Azure**](https://www.redhat.com/en/about/press-releases/red-hat-brings-industry-leading-ansible-automation-platform-microsoft-azure)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A strategic managed service offering that integrates Ansible Automation Platform directly into Microsoft Azure. This native integration enables enterprise-level, cloud-native automation and orchestration of Azure resources with seamless access to Azure billing and services.
#### Collections (1)

  - **(2024)** [AWX Ansible Collection: galaxy.ansible.com/awx/awx](https://galaxy.ansible.com/awx/awx) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official `awx.awx` Ansible Collection, which provides dedicated modules to interact programmatically with AWX/Tower API endpoints. This enables GitOps-style management of AWX configurations, job templates, credentials, and organizational schemas.
#### Community

  - **(2021)** [redhat.com: 16 AnsibleFest presentations for sysadmins](https://www.redhat.com/en/blog/ansiblefest-sysadmins)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An analytical index of key presentations from AnsibleFest. Highlights session outcomes regarding next-generation optimization patterns, security auditing, multi-cloud management, and enterprise migration strategies.
#### Community Authors

  - **(2026)** [galaxy.ansible.com/geerlingguy](https://galaxy.ansible.com/geerlingguy)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official Ansible Galaxy repository page for Jeff Geerling (geerlingguy), the most prominent community contributor in the Ansible landscape. Host to dozens of highly maintained roles covering PHP, Docker, Jenkins, and Kubernetes.
#### Comparison (1)

  - **(2021)** [acloudguru.com: Ansible vs Puppet: Which is right for you?](https://www.pluralsight.com/resources/blog/cloud/ansible-vs-puppet-which-is-right-for-you)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A deep analytical comparison weighing Ansible's procedural, agentless, SSH-driven philosophy against Puppet's declarative, master/agent pull topology. Compares target infrastructure footprints, security boundaries, and operational skills overhead.
#### Concepts

  - **(2021)** [developers.redhat.com: Four reasons developers should use Ansible](https://developers.redhat.com/articles/2021/09/27/four-reasons-developers-should-use-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Outlines architectural benefits why software engineers should embrace configuration as code using Ansible. Focuses on local development environment parity, simplified build runners, database schema migrations, and application topologies.
  - **(2021)** [linkedin.com: Ansible what is it and what not](https://www.linkedin.com/pulse/ansible-what-marcel-koert)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Analytically bounds Ansible's utility profile by identifying what it is and what it is not. Highlights its primary purpose in deployment, configuration state assurance, and software orchestration while detailing architectural anti-patterns where alternative solutions (like direct programming languages) fit better.
  - **(2021)** [opensource.com: 10 ways Ansible is for everyone 🌟](https://opensource.com/article/21/1/ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains how Ansible's declarative engine appeals to cross-disciplinary teams. Demonstrates scalability patterns from developers to network engineers, showcasing low cognitive load syntax and multi-vendor abstraction layers as key drivers for enterprise-wide adoption.
#### Configuration Management (2)

  - **(2021)** [redhat.com: How to pass extra variables to an Ansible playbook](https://www.redhat.com/en/blog/extra-variables-ansible-playbook)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Clarifies the mechanism of variable precedence in Ansible by focusing on "extra variables" passed via command-line arguments (`--extra-vars` or `-e`). This approach represents the highest level of precedence, enabling runtime dynamic overrides essential for CI/CD integrations.
#### Containers

  - **(2021)** [fedoramagazine.org: Using Ansible to configure Podman containers 🌟](https://fedoramagazine.org/using-ansible-to-configure-podman-containers) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[SOVEREIGN-EU]</span> — Introduces Podman automation using native Ansible modules. Details how to coordinate rootless container deployments, configure volume mapping, publish network ports, and manage container life cycles without requiring a system-level Docker daemon.
#### Continuous Delivery

  - **(2021)** [redhat.com: 6 steps to automating code pushes with Ansible Automation Platform 🌟](https://www.redhat.com/en/blog/6-code-pushes-aap) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Walks through enterprise application deployment pipelines using the Red Hat Ansible Automation Platform. Details integration with git version-control systems, webhook execution triggers, and reliable rollbacks.
#### Core Concepts

  - **(2024)** [docs.ansible.com: Working With Playbooks](https://docs.ansible.com/projects/ansible/latest/user_guide/playbooks.html) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official reference documentation for writing and executing Ansible Playbooks. This standard manual explains YAML syntax, task execution flows, variable precedence, and handler behaviors, forming the fundamental baseline for all Ansible-driven infrastructure automation.
  - **(2022)** [The Beginner’s Guide to the Ansible Inventory](https://www.packetcoders.io/the-beginners-guide-to-the-ansible-inventory)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive primer exploring how to declare, structure, and organize Ansible inventories. Covers standard INI and YAML file declarations, host-group structures, nested grouping, and introductory dynamic inventory strategies.
#### Curated Lists

  - **(2026)** [**ansible-community/awesome-ansible: Awesome Ansible 🌟🌟🌟**](https://github.com/ansible-community/awesome-ansible) <span class='md-tag md-tag--info'>⭐ 1892</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-e635dfa9" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 2 L 10 6 L 20 6 L 30 7 L 40 12 L 50 5" fill="none" stroke="url(#spark-grad-e635dfa9)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC0-1.0</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The authoritative, community-managed repository of recommended Ansible tools, tutorials, extensions, and integration ecosystems. This acts as the premier catalog for discovery in modern automation workflows.
  - **(2022)** [**https://github.com/jdauphant/awesome-ansible**](https://github.com/jdauphant/awesome-ansible) <span class='md-tag md-tag--info'>⭐ 1001</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-52265256" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 11 L 10 2 L 20 8 L 30 11 L 40 12 L 50 5" fill="none" stroke="url(#spark-grad-52265256)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ CC0-1.0</span> <span class='md-tag md-tag--warning'>[MARKDOWN CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — A curated repository listing valuable Ansible tools, libraries, playbooks, roles, and learning materials. Ideal for discovering community extensions, monitoring integrations, and operational best-practices.
#### Data Structures (1)

  - **(2021)** [middlewareinventory.com: Ansible Dictionary – How to create and add items to dict](https://www.middlewareinventory.com/blog/ansible-dict) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details key-value dictionary patterns inside YAML variables. Focuses on declarative creation, updating nested structures, merging multiple dictionaries with custom filters, and validating variable shapes.
  - **(2021)** [middlewareinventory.com: Ansible List Examples – How to create and append items to List 🌟](https://www.middlewareinventory.com/blog/ansible-list-examples-how-to-create-and-append-items-to-list) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comprehensive guide focusing on handling array data structures inside playbooks. Analyzes syntax patterns for dynamic list instantiation, appending list items, utilizing filter operations, and handling nested array patterns.
#### Database Deployment

  - **(2021)** [**github.com/oravirt/ansible-oracle**](https://github.com/oravirt/ansible-oracle) <span class='md-tag md-tag--info'>⭐ 367</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-62d38557" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 13 L 10 9 L 20 4 L 30 10 L 40 12 L 50 9" fill="none" stroke="url(#spark-grad-62d38557)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="9" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — A highly robust, community-driven Ansible repository designed to automate Oracle Database and Grid Infrastructure installations. This collection manages kernel parameters, prerequisites, ASM storage volumes, and database engine upgrades. It serves as an essential framework for migrating legacy Oracle setups to hybrid structures.
  - **(2019)** [redhat.com: Using Ansible to deploy Microsoft SQL Server 2019 on Red Hat Enterprise Linux 8](https://www.redhat.com/en/blog/mssql-linux-easy) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive Red Hat tutorial demonstrating how to use Ansible system roles to install and optimize Microsoft SQL Server 2019 on RHEL 8. It covers disk allocation, OS kernel parameters adjustment, and high-availability configuration. This is a foundational guide for platform teams automating traditional databases.
  - **(2014)** [oravirt.wordpress.com: Changes in ansible-oracle v1.2](https://oravirt.wordpress.com/2014/11/05/changes-in-ansible-oracle-v1-2) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Release analysis highlighting the enhancements introduced in ansible-oracle v1.2. The article outlines performance-tuning improvements, bug fixes for Oracle Restart configurations, and more flexible network settings. This is a reference point for tracking configuration history.
  - **(2014)** [oravirt.wordpress.com: Getting started with ansible-oracle](https://oravirt.wordpress.com/2014/10/01/getting-started-with-ansible-oracle) 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An early community guide to bootstrapping Oracle automated configurations using ansible-oracle. It introduces infrastructure engineers to basic node topologies, directory layouts, and execution variables. It serves as a historical baseline for modern database-as-code deployments.
  - **(2021)** [github.com/abessifi/ansible-sqlplus](https://github.com/abessifi/ansible-sqlplus) <span class='md-tag md-tag--info'>⭐ 1</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-24cdff1f" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 7 L 10 8 L 20 12 L 30 10 L 40 2 L 50 5" fill="none" stroke="url(#spark-grad-24cdff1f)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A lightweight community-focused Ansible module enabling seamless SQL*Plus shell operations within automated tasks. It allows DBAs to execute SQL and PL/SQL scripts without writing complex shell wrappers. It serves as an ad-hoc query execution tool for classic on-premises database systems.
#### Dependency Management

  - **(2023)** [List of Red Hat Supported Maintained Ansible Collections 🌟](https://access.redhat.com/articles/4993781) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive directory of officially supported Ansible Collections maintained by Red Hat and its certified partners. This registry ensures enterprise compliance, stability, and security by providing thoroughly tested modules for operating systems, networks, and cloud providers.
#### Docker Deployment

  - **(2026)** [**Ansible Role: Docker 🌟**](https://github.com/geerlingguy/ansible-role-docker) <span class='md-tag md-tag--info'>⭐ 2298</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-9d1c8208" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 5 L 10 5 L 20 11 L 30 8 L 40 3 L 50 5" fill="none" stroke="url(#spark-grad-9d1c8208)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="5" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — An exceptionally popular and robust Ansible role designed by Jeff Geerling to handle complete installation and configuration of Docker on diverse Linux distros. It sets up the Docker daemon, manages system services, and handles dependencies.
#### Education

  - **(2025)** [ansiblefordevops.com](https://www.ansiblefordevops.com)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Companion portal for "Ansible for DevOps" by Jeff Geerling, widely recognized as the definitive handbook on automation. It provides architectural examples, source repositories, and deployment guides covering bare-metal, VM, and cloud environments.
  - **(2022)** [opensource.com: 9 ways to learn Ansible this year 🌟](https://opensource.com/article/22/1/learn-ansible)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Presents nine structured avenues to quickly learn and master Ansible. Features suggestions including interactive hands-on sandboxes, real-world role patterns, training resources, and active developer forums.
  - **(2021)** [toptechskills.com: Ansible Tutorials & Courses 🌟](https://www.toptechskills.com/ansible-tutorials-courses)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An aggregated directory of high-quality courses, sandbox tutorials, and certification preparation resources. Curates practical pathways to assist operations teams in validating skills and developing complex infrastructure configurations.
#### Enterprise Control

  - **(2021)** [Ansible Tower Docs](http://legacy-controller-docs.ansible.com/ansible-tower) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Legacy documentation archive for Ansible Tower, Red Hat's proprietary enterprise web console and REST API dashboard for Ansible. Note that in recent product lifecycles, Ansible Tower has been superseded and integrated into the containerized Red Hat Ansible Automation Platform.
  - **(2021)** [steampunk.si: Managing infrastructure using Ansible Tower](https://steampunk.si/blog/managing-infrastructure-using-ansible-tower)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A workflow guide focusing on using Ansible Tower/AWX for infrastructure management. It demonstrates practical orchestration patterns such as job templates, dynamic inventory syncing, notification webhooks, and Role-Based Access Control (RBAC) definitions.
#### Enterprise Integration

  - **(2021)** [redhat.com: Introduction to RHEL System Roles 🌟](https://www.redhat.com/en/blog/introduction-rhel-system-roles) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains Red Hat Enterprise Linux (RHEL) System Roles, which are pre-packaged, vendor-supported Ansible collections designed for standardizing OS parameters. Highlights roles for storage layout, network configurations, timesync, and security baselines.
#### Enterprise Platforms

  - **(2021)** [redhat.com: Red Hat Ansible Automation Platform 2 Drives Cloud-Native Automation and Helps Developers Become Automators](https://www.redhat.com/en/about/press-releases/red-hat-ansible-automation-platform-2-drives-cloud-native-automation-and-helps-developers-become-automators)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Red Hat Ansible Automation Platform 2 introduces containerized execution environments to decouple automation runtime from the control plane. This architectural shift eliminates dependency conflicts and enhances scalability across hybrid cloud environments. It serves as an enterprise-grade control system for distributed IT automation.
#### Environment Management

  - **(2021)** [redhat.com: How to set up and use Python virtual environments for Ansible](https://www.redhat.com/en/blog/python-venv-ansible) <span class='md-tag md-tag--warning'>[BASH/PYTHON CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Solves python library conflicts on Ansible controller nodes using Python virtual environments ('venv'). Details installation sequences, dependencies isolation, pip package mapping, and using python path variables inside runner pipelines.
#### History

  - **(2021)** [opensource.com: How Ansible got started and grew](https://opensource.com/article/21/2/ansible-origin-story)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Chronicles the evolution of Ansible from its early development roots to Red Hat's premier configuration orchestration platform. Reviews historical design choices, including agentless SSH transport, zero-bootstrap setup, and Python-based plugins, which shaped its current market domination.
#### Identity Access Management

  - **(2021)** [developer.okta.com: Tutorial: Ansible and Account Automation with Okta](https://developer.okta.com/blog/2021/02/05/okta-ansible) <span class='md-tag md-tag--warning'>[PYTHON/YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Illustrates how to bridge identity providers with system-level configuration, specifically integrating Okta APIs with Ansible modules. Details dynamic workflows for onboarding user accounts, security grouping, and programmatic credential management directly within continuous integration topologies.
#### Introduction

  - **(2021)** [dev.to: DevOps 101 : Introduction to Ansible](https://dev.to/grayhat/devops-101-introduction-to-ansible-1n64) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A DevOps-focused introduction to Ansible fundamentals. Features simple configurations, basic execution strategies, state assertions, and standard recommendations for writing clean, readable YAML blueprints.
  - **(2021)** [k21academy.com: Ansible for Beginners | Overview | Architecture & Use Cases 🌟](https://k21academy.com/devops/ansible-for-beginners)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Comprehensive introductory architectural layout outlining controller requirements, managed nodes, dynamic inventory files, YAML playbook hierarchy, and general configuration management use-cases across environments.
  - **(2021)** [redhat.com: Demystifying Ansible for Linux sysadmins 🌟](https://www.redhat.com/en/blog/demystifying-ansible-sysadmins) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Demystifies Ansible automation mechanics specifically tailored to system administration architectures. The guide explores the core agentless architecture, declarative state models, SSH control path transport, and how standard shell operations mapping to modules can prevent configuration drift on production fleets.
  - **(2021)** [redhat.com: Got automation? Here's a quick guide to get you up to speed on Ansible 🌟](https://www.redhat.com/en/blog/how-start-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A fundamental roadmap designed for traditional engineers migrating from shell scripting paradigms. Covers declarative task design, module encapsulation principles, and strategies to orchestrate reliable parallel host commands with idempotent verification.
#### Inventory Management

  - **(2021)** [redhat.com: How to create dynamic inventory files in Ansible](https://www.redhat.com/en/blog/ansible-dynamic-inventories) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Addresses scaling issues in dynamic cloud networks. Introduces automated discovery strategies using dynamic inventories, eliminating hardcoded target assets via API integration across clouds.
  - **(2021)** [redhat.com: How to write a Python script to create dynamic Ansible inventories](https://www.redhat.com/en/blog/ansible-dynamic-inventory-python) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical tutorial showing how to write custom dynamic inventory parsers in Python. Explains API data queries, caching requirements, and generating the standard JSON output format expected by the Ansible runner.
  - **(2021)** [redhat.com: How to write an Ansible plugin to create inventory files](https://www.redhat.com/en/blog/ansible-plugin-inventory-files) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Explains how to develop optimized Ansible inventory plugins in Python. Details how native inventory plugins outperform legacy inventory scripts by integrating natively with caching classes and validating settings.
#### Linux Administration

  - **(2021)** [redhat.com: A brief introduction to Ansible roles for Linux system administration 🌟](https://www.redhat.com/en/blog/ansible-system-role) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An exploration of Red Hat's system-roles design pattern, standardizing administrative tasks across Red Hat Enterprise Linux (RHEL). These structured roles provide pre-packaged, robust modules for managing SELinux, firewalls, and storage.
#### Modular Design

  - **(2021)** [redhat.com: 8 steps to developing an Ansible role in Linux 🌟](https://www.redhat.com/en/blog/developing-ansible-role) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A strict blueprint outlining the 8-step process to package, version, and manage custom Ansible roles. Promotes standard practices using standard role directory layouts—defaults, tasks, vars, handlers, templates, and meta—ensuring clean distribution.
#### NGINX Automation

  - **(2021)** [**galaxy.ansible.com/nginxinc/nginx_core**](https://galaxy.ansible.com/nginxinc/nginx_core) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — The official Ansible NGINX Core Collection. It automates the installation, configuration, and execution of NGINX Open Source and NGINX Plus instances. It provides modular, enterprise-ready playbooks to streamline load-balancing, reverse proxies, and web operations across heterogeneous environments.
#### Network Automation

  - **(2023)** [github.com/automateyournetwork/automate_your_network: Automate Your Network' - John Capobianco - July 1st 2023](https://github.com/automateyournetwork/automate_your_network) <span class='md-tag md-tag--info'>⭐ 647</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-3d05a027" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 6 L 20 7 L 30 11 L 40 10 L 50 3" fill="none" stroke="url(#spark-grad-3d05a027)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="3" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ GPL-3.0</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive network automation repository by John Capobianco supporting his publication. It presents concrete playbooks and collections to programmatically manage, audit, and document enterprise network appliances and switches.
#### Network Engineering

  - **(2021)** [redhat.com: How to use Ansible to configure a reverse proxy 🌟](https://www.redhat.com/en/blog/reverse-proxy-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Step-by-step design of an automated reverse proxy layer using HAProxy or Nginx. Illustrates template integration with dynamic backend target pools, configuring routing rules, load-balancer health checks, and secure SSL/TLS listeners through automation.
#### Notification

  - **(2021)** [redhat.com: How to use Ansible to send an email using Gmail](https://www.redhat.com/en/blog/configure-gmail-using-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Demonstrates programmatic notification workflows by configuring Ansible to route runtime alerts through Gmail SMTP relays. Explains secure credential injection, target port bindings, and task logic triggers during deployment failure modes.
#### Optimization

  - **(2021)** [opensource.com: 4 lines of code to improve your Ansible play](https://opensource.com/article/21/1/improve-ansible-play) <span class='md-tag md-tag--warning'>[INI/YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes execution bottlenecks in Ansible infrastructure automation, providing a blueprint to optimize configuration files. Demonstrates how establishing pipelining and tuning persistent connection control paths in 'ansible.cfg' reduces remote execution latency up to 600%. It offers an elegant balance of minimal footprint overhead with immense execution gains.
  - **(2021)** [redhat.com: 8 ways to speed up your Ansible playbooks](https://www.redhat.com/en/blog/faster-ansible-playbook-execution) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Presents eight engineering recommendations to optimize Ansible playbook execution. Features execution strategies (free strategy), task-level profiling, asynchronous execution, facts caching, and tuned pipelining configurations.
  - **(2021)** [toptechskills.com: How to Speed Up Your Ansible Playbooks Over 600% 🌟](https://www.toptechskills.com/ansible-tutorials-courses/speed-up-ansible-playbooks-pipelining-mitogen) <span class='md-tag md-tag--warning'>[PYTHON/YAML CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Details Mitogen connection plugin integration with Ansible. Analyzes native SSH overhead bottlenecks and shows how Mitogen's pipelining engine and multiplexed processes can reduce CPU utilization on controller nodes while speeding up runtimes by over 600%.
  - **(2021)** [vitux.com: How to speed-up an Ansible Playbook 🌟](https://vitux.com/how-to-speed-up-an-ansible-playbook) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An optimization manual detailing how to address slow playbook execution issues. Covers disabling system facts gathering, adjusting connection fork limits, utilizing custom caching backends, and modularizing tasks.
#### Package Management

  - **(2021)** [redhat.com: Add a repo and install a package the Ansible way](https://www.redhat.com/en/blog/install-ansible-way) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines platform-agnostic package provisioning in enterprise environments. Illustrates standard configurations using generic package modules, repository definitions, GPG key ingestion, and target package state auditing across Red Hat and Debian host targets.
  - **(2021)** [redhat.com: How to install software packages with an Ansible playbook](https://www.redhat.com/en/blog/software-packages-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Reviews the foundational mechanics of configuring multi-package software installations via declarative playbooks. Details state assertions, package locks, standard repository overrides, and handler bindings for service restarts.
#### Package Registry

  - **(2026)** [galaxy.ansible.com](https://galaxy.ansible.com)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Ansible Galaxy serves as the central hub and public registry for finding, downloading, and sharing community-driven or certified Ansible collections, roles, and modules, serving as the core package ecosystem for modern IaC.
#### Playbook Design (1)

  - **(2021)** [linuxtechi.com: How to Use Loops in Ansible Playbook](https://www.linuxtechi.com/how-to-use-loops-in-ansible-playbook) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — A detailed technical guide on implementing repetitive execution logic in Ansible playbooks using `loop` and legacy `with_*` statements. It covers complex data structures, nesting loops, and filtering, allowing developers to optimize playbooks and prevent task duplication.
#### Quickstart

  - **(2021)** [redhat.com: Quick start guide to Ansible for Linux sysadmins 🌟](https://www.redhat.com/en/blog/ansible-quick-start) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operations-oriented quickstart reference designed for immediate onboarding. Details secure SSH key exchange setups, target fleet inventory definition files, and foundational playbook composition methodologies to implement standardized configurations across Linux distributions.
#### Releases (1)

  - **(2021)** [Ansible 3.3.0 released](https://groups.google.com/g/ansible-devel/c/CdQ7eWUUm8k?pli=1)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Release analysis for Ansible 3.3.0. Details backward compatibility constraints, system engine integration tests, updated community collections, and critical bug fixes mapped back to the underlying 'ansible-core' codebase.
#### Scheduling And Automation

  - **(2021)** [opensource.com: How I use Ansible and anacron for automation](https://opensource.com/article/21/9/ansible-anacron-automation) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An integration tutorial demonstrating how to pair Ansible task execution with anacron's scheduling engine. It resolves typical automation gaps on intermittently connected devices or workstations where rigid system cron configurations fail. It is a smart design pattern for local edge maintenance automation.
#### Secret Management (1)

  - **(2024)** [konstruktoid/ansible-hvault-inventory: Dynamic Ansible inventory using HashiCorp' Vault SSH OTP and local password rotation](https://github.com/konstruktoid/ansible-hvault-inventory) <span class='md-tag md-tag--info'>⭐ 24</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-86efd4c4" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 6 L 10 11 L 20 3 L 30 8 L 40 10 L 50 6" fill="none" stroke="url(#spark-grad-86efd4c4)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="6" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An advanced dynamic Ansible inventory script integrating directly with HashiCorp Vault. It automates credential rotation, securely requests temporary SSH One-Time Passwords (OTP), and pulls inventory variables dynamically from secure vaults.
#### Security

  - **(2021)** [youtube: Ansible Automation | How to Secure and Protect Critical Information Playbooks Using Ansible Vault](https://www.youtube.com/watch?v=mc20VwxYaGE&ab_channel=CLOUDLEARNHUB) <span class='md-tag md-tag--warning'>[SHELL/YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Step-by-step video guide exploring secret management using Ansible Vault. Details workflows for encrypting yaml files, inline variables encryption, managing vault passwords, and secure secret resolution in CI/CD runners.
#### System Management

  - **(2021)** [opensource.com: 5 everyday sysadmin tasks to automate with Ansible 🌟](https://opensource.com/article/21/3/ansible-sysadmin) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines five common system maintenance workloads—package updates, log cleanup, backup tasks, service verification, and user management—and converts them into structured, reusable Ansible modules. Minimizes variance and repetitive sysadmin activities.
  - **(2021)** [redhat.com: 4 steps to create Linux users from a csv file with Ansible](https://www.redhat.com/en/blog/ansible-create-users-csv) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Shows how to automate user onboarding by reading CSV files inside Ansible playbooks. Details loop patterns, CSV parser integration, group creation, dynamic username validation, and secure password hashing algorithms.
  - **(2021)** [redhat.com: How to automate system reboots using the Ansible reboot module](https://www.redhat.com/en/blog/automate-reboot-ansible) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical deep dive on the 'ansible.builtin.reboot' module, detailing configuration parameters for safe kernel patching or driver upgrades. Explains the orchestration mechanics of initiating reboots, handling control channel disconnects, and validating post-reboot target accessibility.
#### System Patching

  - **(2023)** [Tronde/ansible-role-rhel-patchmanagement](https://github.com/Tronde/ansible-role-rhel-patchmanagement) <span class='md-tag md-tag--info'>⭐ 75</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-a33b6c7c" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 7 L 20 13 L 30 8 L 40 10 L 50 7" fill="none" stroke="url(#spark-grad-a33b6c7c)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="7" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A community-contributed Ansible role designed to streamline patch management workflows across Red Hat Enterprise Linux (RHEL) architectures. Enables system updates, security errata auditing, and automated reboot coordination.
#### Templating (1)

  - **(2021)** [redhat.com: How to create dynamic configuration files using Ansible templates](https://www.redhat.com/en/blog/ansible-templates-configuration) <span class='md-tag md-tag--warning'>[YAML/JINJA2 CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Investigates the design of dynamic configuration templates using the Jinja2 engine in Ansible. Details parsing nested loops, multi-variable evaluations, default parameters, and writing customized configuration payloads for system targets.
#### Troubleshooting (1)

  - **(2021)** [redhat.com: 6 troubleshooting skills for Ansible playbooks 🌟](https://www.redhat.com/en/blog/troubleshoot-ansible-playbooks)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A strategic guide outlining crucial diagnostics and troubleshooting workflows for failing Ansible playbooks. Key techniques include utilizing debug modules, verbose logging (`-vvvv`), step execution, check-mode dry runs, and analyzing variable scopes to pinpoint structural or runtime issues.
#### Tutorials

  - **(2021)** [youtube: Ansible Collections 🌟](https://www.youtube.com/watch?app=desktop&v=AXnDrGgLaF0&feature=share&ab_channel=RobertdeBock)  <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--critical'>[LEGACY]</span> — A video-based walkthrough demonstrating how to construct, package, distribute, and consume Ansible Collections. The tutorial outlines the transition from legacy monolithic roles to modular collection structures containing plugins, playbooks, and roles.
### Ansible Testing

#### Best Practices (1)

  - **(2021)** [PDF: Practical Ansible Testing with Molecule](https://www.redhat.com/en/ansible-collaborative) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A comprehensive Red Hat joint whitepaper demonstrating enterprise-grade validation patterns using Molecule. It emphasizes CI/CD testing pipeline integration, linting standards, and execution verification across multi-platform targets.
#### Molecule

  - **(2026)** [Ansible Molecule](https://docs.ansible.com/projects/molecule) <span class='md-tag md-tag--warning'>[PYTHON CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Molecule is the definitive testing framework for Ansible roles and collections. It orchestrates test infrastructure using containers or VMs, runs linters, executes target playbooks, and runs validation scripts to guarantee code reliability across systems.
#### Tutorials (1)

  - **(2023)** [tomsitcafe.com: How to test Ansible code with Molecule](https://tomsitcafe.com/2023/04/27/how-to-test-ansible-code-with-molecule) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Practical walkthrough highlighting modern Ansible Molecule paradigms. The guide explores configuring the `molecule.yml` control file, executing syntax verification, lint checks, and provisioning isolated test drivers for validation.
  - **(2018)** [jeffgeerling.com: Testing your Ansible roles with Molecule](https://www.jeffgeerling.com/blog/2018/testing-your-ansible-roles-molecule) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An industry-standard guide authored by Jeff Geerling exploring test-driven development for Ansible roles. It introduces Molecule's core workflow, demonstrating how to use Docker drivers to spin up clean instances, execute roles, and verify states.
  - **(2018)** [opensource.com: Testing Ansible roles with Molecule](https://opensource.com/article/18/12/testing-ansible-roles-molecule)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Introduction to testing Ansible configuration playbooks using the Molecule framework. The guide focuses on improving role determinism and reliability by enforcing lint checks and testing playbooks inside standardized container environments.
### Automation Platforms

#### Ansible Navigator

  - **(2021)** [ansible.com: What's new in Ansible Automation Platform 2: automation content navigator](https://www.redhat.com/en/blog/whats-new-in-ansible-automation-platform-2-automation-content-navigator) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[IAC]</span> — Red Hat's Ansible Automation Platform 2 introduces the automation content navigator, providing a modernized terminal-based interface for authoring and troubleshooting playbooks. It standardizes execution environments by packaging collections and dependencies into container images, ensuring parity across local developer machines and CI/CD pipelines. This architecture eliminates 'works on my machine' syndromes in configuration management. It natively integrates with container platforms, enabling seamless execution of orchestration tasks inside Kubernetes pods.
### Configuration Management (3)

#### Enterprise Tooling

  - **(2025)** [==chef.io==](https://www.chef.io) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Chef is an enterprise-grade infrastructure configuration management platform. While traditionally targeting virtual machines, it provides robust cloud-native toolkits to manage bare-metal nodes, OS compliance, and security policies.
#### Training

  - **(2024)** [learn.chef.io](https://www.chef.io/training/tutorials) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — The official learning platform for Chef. Features deep-dive, code-driven tutorials explaining how to programmatically manage enterprise nodes and infrastructure configurations across hybrid cloud environments.
### Deployment Tools

#### Application Deployment

  - **(2022)** [**Capistrano**](https://capistranorb.com) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A remote server automation and deployment framework written in Ruby. It is a classic standard for multi-stage deployments, file synchronization, and atomic rollbacks. It remains highly popular for standard VM infrastructures, though cloud-native projects have largely migrated to Kubernetes-based systems.
  - **(2022)** [Ansistrano](https://github.com/ansistrano) <span class='md-tag md-tag--warning'>[YAML CONTENT]</span> 🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — An Ansible-based application deployment solution heavily inspired by Ruby's Capistrano. It targets zero-downtime scripting setups using multi-release symlink rotations. While highly valuable for legacy monorepo VMs, it is mostly archived in modern cloud-native, containerized architectures.
### Foreman

#### Systems Provisioning

  - **(2026)** [Foreman](https://www.theforeman.org) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Foreman is an enterprise lifecycle and provisioning management tool for physical and virtual servers. Integrating with Ansible via Foreman Ansible Modules (FAM), it matches bare-metal provisioning with configuration management and dynamic inventory mapping.
### Packer

#### Machine Images

  - **(2020)** [github.com/tom-256/ansible-awx-packer](https://github.com/tom-256/ansible-awx-packer) <span class='md-tag md-tag--warning'>[HCL CONTENT]</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An inactive HashiCorp Packer template configured to compile machine images with Ansible AWX pre-installed. Represents vintage configuration patterns before the containerized, operator-managed microservices architecture became the default delivery method.
  - **(2020)** [github.com/scorputty/packer-centos-awx](https://github.com/scorputty/packer-centos-awx) <span class='md-tag md-tag--info'>⭐ 1</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-9c48d270" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 7 L 20 12 L 30 9 L 40 12 L 50 6" fill="none" stroke="url(#spark-grad-9c48d270)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="6" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--warning'>[HCL CONTENT]</span> 🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — A legacy Packer configuration designed to output CentOS-based virtual machine images with pre-baked AWX deployments. Reflects older DevOps paradigms focused on VM-based immutable infrastructure instead of Kubernetes runtimes.
  - **(2019)** [github.com/jsmartin/ansible-tower-packer](https://github.com/jsmartin/ansible-tower-packer) <span class='md-tag md-tag--info'>⭐ 3</span> <svg class="v2-sparkline" width="50" height="15" viewBox="0 0 50 15" style="vertical-align: middle; display: inline-block; margin-left: 6px;" title="Activity Trend"><defs><linearGradient id="spark-grad-74bbc04d" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="rgba(34, 211, 238, 0.2)" /><stop offset="100%" stop-color="var(--md-accent-fg-color)" /></linearGradient></defs><path class="v2-sparkline-path" d="M 0 10 L 10 4 L 20 11 L 30 5 L 40 11 L 50 2" fill="none" stroke="url(#spark-grad-74bbc04d)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /><circle cx="50" cy="2" r="2" fill="var(--md-accent-fg-color)" /></svg> <span class='md-tag md-tag--warning'>[HCL CONTENT]</span> 🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — Vintage HashiCorp Packer scripts utilized to generate machine images initialized with Red Hat Ansible Tower software. Serves as historical code archeology for engineers maintaining legacy, VM-based environments.
## Kubernetes (2)

### Operators (1)

#### Ansible Operators

  - **(2021)** [ansible.com: Fast vs Easy: Benchmarking Ansible Operators for Kubernetes](https://www.redhat.com/en/blog/fast-vs-easy-benchmarking-ansible-operators-for-kubernetes) <span class='md-tag md-tag--warning'>[PYTHON/GO CONTENT]</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — This benchmark study analyzes Ansible-based Kubernetes Operators versus Go and Helm alternatives. It compares reconciliation latency, operational memory consumption, and execution complexity, demonstrating that while Ansible operators provide rapid developer velocity and utilize familiar YAML logic, Go operators excel at higher scaling metrics.
## Oracle Database With Ansible

  - [stackoverflow.com: Ansible playbook to execute Oracle script](https://stackoverflow.com/questions/41796466/ansible-playbook-to-execute-oracle-script)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for stackoverflow.com: Ansible playbook to execute Oracle script covering Oracle Database with Ansible in Ansible (stackoverflow.com).
  - [stackoverflow.com: Running Oracle SQL scripts with Ansible playbook](https://stackoverflow.com/questions/41341823/running-oracle-sql-scripts-with-ansible-playbook)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for stackoverflow.com: Running Oracle SQL scripts with Ansible playbook covering Oracle Database with Ansible in Ansible (stackoverflow.com).
## Running Ansible Playbooks From Jenkins

  - [itnext.io: Ansible and Jenkins — automate your scritps 🌟](https://itnext.io/ansible-and-jenkins-automate-your-scritps-8dff99ef653?gi=98da6965f4e9) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Ansible and Jenkins — automate your scritps 🌟 covering Running Ansible Playbooks From Jenkins in Ansible (itnext.io).
  - [Dzone: Running Ansible Playbooks From Jenkins](https://dzone.com/articles/running-ansible-playbooks-from-jenkins)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Dzone: Running Ansible Playbooks From Jenkins covering Running Ansible Playbooks From Jenkins in Ansible (dzone.com).
## System Administration

### Linux Automation

#### Scheduling

  - **(2021)** [opensource.com: Use anacron for a better crontab](https://opensource.com/article/21/2/linux-automation) 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An exploration of Linux job execution using anacron instead of traditional crontabs. This tutorial highlights anacron's ability to trigger deferred system-level maintenance tasks and backups even after systemic power shutdowns. It provides system engineers with a highly reliable automation fallback plan.
## Virtualization

### Vagrant

#### Sandboxing

  - **(2021)** [vagrant: ansible tower](https://portal.cloud.hashicorp.com/vagrant/discover/ansible/tower) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span>  <span class='md-tag md-tag--critical'>[LEGACY]</span> — A pre-configured Vagrant box used for local sandboxing, prototyping, and testing of Ansible Tower configurations. Useful for local legacy exploration but superseded by container-native and operator-based development local loops.
  - **(2021)** [vagrant: centos-awx](https://portal.cloud.hashicorp.com/vagrant/discover/krlex/centos-awx) <span class='md-tag md-tag--warning'>[RUBY CONTENT]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A specific Vagrant box packaging AWX pre-installed on CentOS. Provides a historical self-contained laboratory for testing old iterations of AWX before the modern, mandatory transition to Kubernetes-based runtime platforms.

---
💡 **Explore Related:** [IaC](./iac.md) | [Terraform](./terraform.md) | [Pulumi](./pulumi.md)

🔗 **See Also:** [Demos](./demos.md) | [Kubernetes Tools](./kubernetes-tools.md)

