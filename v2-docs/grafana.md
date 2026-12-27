---
type: curation-hub
okf_version: "0.3"
name: "Grafana"
dimension: "Platform & Site Reliability"
resource_count: 48
fresh_2025_2026_count: 8
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/grafana.md"
description: "Top Grafana resources for 2026, AI-ranked: Grafana Loki, Grafana Faro and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# Grafana

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Platform%20%26%20Site%20Reliability" title="Explore all Platform &amp; Site Reliability categories">Platform &amp; Site Reliability</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>48</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>8</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-7-pillars-of-observability-with-grafana-1332-oss-and-grafana-cloud">📐 1 Blueprint ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 48 Links ↓</a><a class="v2-intel-v1" href="/v1/grafana/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLKhyB4rhIIjw">Grafana &amp; Alloy on OpenShift</a> · <a href="https://www.youtube.com/playlist?list=PLRTV86SuuRbk">OpenTelemetry eBPF (OBI)</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

## Architectural Blueprint: 7 Pillars of Observability with Grafana 13.3.2 OSS and Grafana Cloud

!!! info "From 3 Signals to 7 Pillars — Separating Grafana 13.3.2 OSS from Grafana Cloud AI Observability"
    Modern Cloud Native observability extends well beyond classic metrics, logs, and traces into **7 unified pillars** powered by OpenTelemetry and the Grafana LGTM+ ecosystem. Crucially, **[Grafana v13.3.2 OSS](https://github.com/grafana/grafana/releases/tag/v13.3.2)** ([What's New](https://grafana.com/docs/grafana/latest/whatsnew/)) focuses on self-managed core visualization, Cross-Dashboard Variables, collaborative Notebooks, a refreshed UI, CVE security patches, and folder provisioning fixes, whereas full managed **Agent and GenAI Observability** runs as part of **[Grafana Cloud](https://grafana.com/docs/grafana-cloud/)** ([AI Observability docs](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/)).

### The 7 Pillars of Modern Cloud Native Observability

1. **Metrics (`Time-Series`)** — High-cardinality infrastructure, cluster, and SLO aggregation via [Prometheus](https://prometheus.io/docs/introduction/overview/) and [Grafana Mimir](https://grafana.com/oss/mimir/).
2. **Logs (`Event Streams`)** — Label-indexed, cost-efficient log aggregation and correlation using [Grafana Loki](https://grafana.com/oss/loki/) and [OpenTelemetry](https://opentelemetry.io/docs/) Logs.
3. **Traces (`Distributed Spans`)** — End-to-end microservice and multi-agent request propagation backed by [Grafana Tempo](https://grafana.com/oss/tempo/).
4. **Continuous Profiling (`Flamegraphs`)** — Always-on CPU, memory, and runtime allocation flamegraphs via [Grafana Pyroscope](https://grafana.com/oss/pyroscope/).
5. **Frontend RUM and Synthetics (`User Experience`)** — Real-user telemetry with [Grafana Faro](https://grafana.com/oss/faro/) paired with synthetic probes and load testing in [Grafana k6](https://grafana.com/docs/k6/latest/).
6. **eBPF Kernel Telemetry (`Zero-Code Instrumentation`)** — Kernel-level HTTP, gRPC, database, and service-map capture without SDK changes via [Grafana Beyla](https://grafana.com/oss/beyla-ebpf/).
7. **AI and Agentic Telemetry (`GenAI Standards`)** — Token accounting, prompt/completion spans, vector DB latency, and automated online evaluations standardized via [OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) and [OpenLIT](https://github.com/openlit/openlit), collected through [Grafana Alloy](https://grafana.com/docs/alloy/latest/).

### Dual AI Plane: Observability for AI vs. AI for Observability

- **Observability *for* AI (Monitoring GenAI and Agents)**: Captures multi-agent tool-calling chains, input/output token spend per route, reasoning latency, and online LLM-as-a-judge evaluations in [Grafana Cloud AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/) so hallucinations, prompt drift, and runaway token costs are surfaced immediately.
- **AI *for* Observability (Grafana Assistant and Watchers)**: Accelerates operator troubleshooting inside Grafana by summarizing dense distributed traces, isolating latency regressions, generating natural-language queries and Assistant dashboard plans, and capturing findings into **Notebooks**.

| Layer / Capability | Grafana 13.3.2 OSS (Self-Managed) | Grafana Cloud (Managed Platform) |
| :--- | :--- | :--- |
| **Core UX & Exploration** | Refreshed UI, Cross-Dashboard Variables, collaborative Notebooks | Full OSS UX plus managed multi-tenant workspaces |
| **Release & Hardening** | [v13.3.2](https://github.com/grafana/grafana/releases/tag/v13.3.2) CVE patches and folder provisioning fixes | Continuous zero-ops managed upgrades and SLAs |
| **LGTM+ Telemetry Store** | Self-hosted Mimir, Loki, Tempo, Pyroscope, Faro, k6, Beyla | Fully managed LGTM+ petabyte-scale storage and OTLP Gateway |
| **Observability *for* AI** | OpenTelemetry GenAI + OpenLIT ingest into Tempo/Mimir/Loki | Dedicated [AI/Agent Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/), token/cost attribution, online evals |
| **AI *for* Observability** | Bring-your-own plugins or Assistant preview integrations | Managed Grafana Assistant, Assistant Watchers & automated RCA |

<center markdown="1">

[![7 Pillars of Observability with Grafana 13.3.2 OSS and Grafana Cloud AI Observability by Nubenetes](/images/nubenetes_observability_7_pillars_grafana_13.svg){: width="1600" height="1020" }](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/)

</center>

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 503 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/cloudalchemy/ansible-grafana" target="_blank" rel="noopener noreferrer">Grafana provisioning Ansible Role</a></div>
  <p class="v2-pick-card__desc">An automated Ansible role engineered by Cloud Alchemy to deploy, configure, and maintain Grafana services. It translates Grafana&#x27;s file-based...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 3.8k · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/dotdc/grafana-dashboards-kubernetes" target="_blank" rel="noopener noreferrer">github.com/dotdc/grafana-dashboards-kubernetes 🌟</a></div>
  <p class="v2-pick-card__desc">Production-grade, community-approved Kubernetes dashboards. Delivers deep, clean observability of APIServer, node memory, CPU scheduling, storage,...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://grafana.com/oss/loki" target="_blank" rel="noopener noreferrer">Grafana Loki</a></div>
  <p class="v2-pick-card__desc">Grafana Loki is a highly available, multi-tenant log aggregation engine designed to index metadata labels instead of log contents. Minimizes...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 33 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/kubevirt/monitoring" target="_blank" rel="noopener noreferrer">github.com/kubevirt/monitoring</a></div>
  <p class="v2-pick-card__desc">Defines monitoring instrumentation targets for KubeVirt resources. Provides Prometheus alerting rules and Grafana dashboard templates specifically...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://grafana.com/oss/faro" target="_blank" rel="noopener noreferrer">Grafana Faro 🌟</a></div>
  <p class="v2-pick-card__desc">Introduction to Grafana Faro, an open-source web SDK designed for Frontend Application Observability. Collects real-time core web vitals, user...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 2.9k · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/percona/grafana-dashboards" target="_blank" rel="noopener noreferrer">Percona Grafana dashboards for MySQL and MongoDB monitoring using Prometheus 🌟</a></div>
  <p class="v2-pick-card__desc">Enterprise-grade dashboards by Percona designed for MySQL, PostgreSQL, and MongoDB monitoring. Delivers deep, low-level metrics on query...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [github.com/grafana/mimir](https://github.com/grafana/mimir) | De Facto Standard | 5.3k | 2026-11 | AGPL-3.0 | Grafana Mimir is a highly scalable, multi-tenant database for long-term Prometheus metrics... |
    | [github.com/dotdc/grafana-dashboards-kubernetes 🌟](https://github.com/dotdc/grafana-dashboards-kubernetes) | De Facto Standard | 3.8k | 2026-10 | Apache-2.0 | Production-grade, community-approved Kubernetes dashboards. Delivers deep, clean... |
    | [Percona Grafana dashboards for MySQL and MongoDB monitoring using Prometheus 🌟](https://github.com/percona/grafana-dashboards) | De Facto Standard | 2.9k | 2026-04 | AGPL-3.0 | Enterprise-grade dashboards by Percona designed for MySQL, PostgreSQL, and MongoDB... |
    | [Grafana provisioning Ansible Role](https://github.com/cloudalchemy/ansible-grafana) | De Facto Standard | 503 | 2023-05 | MIT | An automated Ansible role engineered by Cloud Alchemy to deploy, configure, and maintain... |
    | [github.com/DevOps-Nirvana/Grafana-Dashboards](https://github.com/DevOps-Nirvana/Grafana-Dashboards) | De Facto Standard | 315 | 2024-05 | MIT | Community-maintained dashboard library specialized for common DevOps infrastructure.... |
    | [github.com/onzack/grafana-dashboards](https://github.com/onzack/grafana-dashboards) | De Facto Standard | 145 | 2026-05 | Apache-2.0 | Collection of bespoke dashboards for infrastructure monitoring. Covers edge network... |
    | [github.com/kubevirt/monitoring](https://github.com/kubevirt/monitoring) | De Facto Standard | 33 | 2026-11 | Apache-2.0 | Defines monitoring instrumentation targets for KubeVirt resources. Provides Prometheus... |

<div id="curated-resources" class="v2-resources-start"></div>

## Observability and Monitoring

### Grafana Ecosystem

#### Community Dashboards

  - **(2022)** [==github.com/onzack/grafana-dashboards==](https://github.com/onzack/grafana-dashboards) <span class='md-tag md-tag--info'>⭐ 145</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-05-18'>🟢 2026-05</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Collection of bespoke dashboards for infrastructure monitoring. Covers edge network routers, Ceph clusters, and hardware diagnostics via Prometheus exporters.
  - **(2021)** [==github.com/DevOps-Nirvana/Grafana-Dashboards==](https://github.com/DevOps-Nirvana/Grafana-Dashboards) <span class='md-tag md-tag--info'>⭐ 315</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-05-15'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Community-maintained dashboard library specialized for common DevOps infrastructure. Includes optimization configurations for Nginx, PHP-FPM, MySQL, Redis, and Linux host monitoring.
  - **(2020)** [github.com/mlabouardy: Grafana Dashboards](https://github.com/mlabouardy/grafana-dashboards)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — Archived repository containing early Grafana dashboard iterations. Shows fundamental layout compositions for visualizing container workloads, though highly outdated compared to current standards.
#### Cloud and Enterprise Partnerships

  - **(2021)** [grafana.com: Grafana Labs and Microsoft partner to deliver new first party Microsoft Azure service](https://grafana.com/press/2021/11/10/grafana-labs-and-microsoft-partner-to-deliver-new-first-party-microsoft-azure-service)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official announcement of the partnership between Microsoft and Grafana Labs, launching Azure Managed Grafana. Details native Azure security, directory integrations, and SaaS SLA support.
  - **(2021)** [thenewstack.io: Grafana Is Not Worried About AWS Commercialization](https://thenewstack.io/grafana-is-not-worried-about-aws-commercialization)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analyzes the strategic relationship between Grafana Labs and AWS regarding the Managed Grafana service. Live grounding verifies that despite initial fears of commercial erosion, AWS partnership validated Grafana's cloud-native dominance and expanded its enterprise reach, establishing a co-existence model.
#### Platform Evolution

  - **(2021)** [thenewstack.io: Grafana 8.2 Wants to ‘Democratize’ Cloud Native Metrics](https://thenewstack.io/grafana-wants-to-democratize-cloud-native-metrics)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Overview of Grafana 8.2’s features aiming to democratize access to metrics modeling. Focuses on integrated Prometheus alerting logic and simplification of visual dashboards for standard dev teams.
  - **(2020)** [Open source observability, meet data transformation: Grafana 7.0 promises to connect, unify, and visualize all your data](https://www.zdnet.com/article/open-source-observability-meet-data-transformation-grafana-7-0-promises-to-connect-unify-and-visualize-all-your-data)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Historical analysis of Grafana 7.0, detailing its paradigm shift to UI-driven data transformation pipelines. Underpins the core design framework that allows combining disjointed backend datasources.
  - **(2023)** [==Percona Grafana dashboards for MySQL and MongoDB monitoring using Prometheus 🌟==](https://github.com/percona/grafana-dashboards) <span class='md-tag md-tag--info'>⭐ 2.9k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-04-02'>🟢 2026-04</span> <span class='md-tag md-tag--critical' title='Restrictive or strong-copyleft license'>⚖️ AGPL-3.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Enterprise-grade dashboards by Percona designed for MySQL, PostgreSQL, and MongoDB monitoring. Delivers deep, low-level metrics on query throughput, memory pool utilization, and thread contention.
  - **(2023)** [devops.com: Grafana Labs Acquires Asserts.ai to Bring AI to Observability](https://devops.com/grafana-labs-acquires-assert-ai-to-bring-ai-to-observability) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses the strategic acquisition of Asserts.ai by Grafana Labs. Live grounding highlights the integration of semantic graphs, relationship maps, and automated root-cause discovery directly into Grafana's UI stack.
  - **(2022)** [devblogs.microsoft.com:Monitoring Azure by using Grafana dashboards 🌟](https://devblogs.microsoft.com/devops/monitoring-azure-by-using-grafana-dashboards)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical guide on visualizing Azure metrics using native Azure Monitor integrations and Azure Managed Grafana. Explores cross-tenant security and centralized dashboard architectures in public cloud environments.
  - **(2022)** [grafana.com: Grafana 9.3 feature: Grafana OAuth token improvements](https://grafana.com/oss/grafana/?mdm=social) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Architectural breakdown of OAuth credentials handling enhancements in Grafana 9.3. Focuses on downstream token propagation, background credential refreshes, and access token security constraints.
  - **(2022)** [infoq.com: Grafana Cloud Adds Incident and On-Call Management Solutions](https://www.infoq.com/news/2022/02/grafana-incident-oncall)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the integration of 'Grafana Incident' and 'Grafana OnCall' into the Grafana Cloud platform. Transitions Grafana from passive telemetry visualization to active, multi-channel incident response coordination.
  - **(2022)** [percona.com: Tips for Designing Grafana Dashboards](https://www.percona.com/blog/designing-grafana-dashboards)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Presents design methodologies for high-performance Grafana dashboards. Recommends reducing cognitive overhead, using proper query intervals, and structuring query transformations to optimize render times.
  - **(2022)** [thenewstack.io: Will Grafana Become Easier to Use in 2022?](https://thenewstack.io/will-grafana-become-easier-to-use-in-2022)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Examines Grafana's platform roadmap toward simplifying visual dashboarding, query building, and exploration. Focuses on low-barrier UI paradigms to democratize data analytics without reducing technical expressiveness.

??? archive "Historical and Legacy References (3 pre-2022 or legacy items)"

    - **(2021)** [CISCO DNA Center with Grafana Dashboard](https://hawar.no/2021/05/cisco-dna-center-with-grafana-dashboard) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Operational guide detailing integration workflows between Cisco DNA Center APIs and Grafana. Translates enterprise network controller metrics into visual graphs for performance auditing.
    - **(2021)** [Grafana Dashboards](https://grafana.com/grafana/dashboards)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Official ecosystem library hosting thousands of pre-configured dashboard JSON definitions. Enables fast deployment of visual layouts for standard tools like databases, networks, and virtualizers.
    - **(2021)** [prskavec.net: Grafana dashboards and Jsonnet](https://www.prskavec.net/post/grafana-jsonnet) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An introduction to programmatic dashboard development utilizing Jsonnet. Explores Dashboard-as-Code (DaC) practices to manage, version, and scale large volumes of dashboard definitions in production.

### Kubernetes Deployment

  - **(2024)** [==github.com/dotdc/grafana-dashboards-kubernetes 🌟==](https://github.com/dotdc/grafana-dashboards-kubernetes) <span class='md-tag md-tag--info'>⭐ 3.8k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-31'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Production-grade, community-approved Kubernetes dashboards. Delivers deep, clean observability of APIServer, node memory, CPU scheduling, storage, and pod ingress configurations.
  - **(2023)** [==github.com/kubevirt/monitoring==](https://github.com/kubevirt/monitoring) <span class='md-tag md-tag--info'>⭐ 33</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[HYPERVISOR]</span> — Defines monitoring instrumentation targets for KubeVirt resources. Provides Prometheus alerting rules and Grafana dashboard templates specifically optimized to monitor VM workloads running in Kubernetes.
  - **(2023)** [devopscube.com: How To Setup Grafana On Kubernetes](https://devopscube.com/setup-grafana-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Technical blueprint for deploying Grafana on a Kubernetes cluster. Details setup architectures using Helm charts, Persistent Volume Claims (PVCs) for persistence, and ConfigMaps to configure programmatic dashboards.
### Metrics Storage

  - **(2022)** [==github.com/grafana/mimir==](https://github.com/grafana/mimir) <span class='md-tag md-tag--info'>⭐ 5.3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-01'>🟢 2026-11</span> <span class='md-tag md-tag--critical' title='Restrictive or strong-copyleft license'>⚖️ AGPL-3.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Grafana Mimir is a highly scalable, multi-tenant database for long-term Prometheus metrics storage. Engineered to easily process billions of active series with fast query performance and operational isolation.
### Log Management

  - **(2024)** [==Grafana Loki==](https://grafana.com/oss/loki) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Grafana Loki is a highly available, multi-tenant log aggregation engine designed to index metadata labels instead of log contents. Minimizes overhead and simplifies Kubernetes-native log parsing.
### User Experience Monitoring

  - **(2023)** [==Grafana Faro 🌟==](https://grafana.com/oss/faro) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Introduction to Grafana Faro, an open-source web SDK designed for Frontend Application Observability. Collects real-time core web vitals, user logs, console errors, and session metrics.
## Observability

### Visualization

#### Unified Alerting

  - **(2021)** [thenewstack.io: Grafana 8.0 Rethinks Alerts and Visualizations](https://thenewstack.io/grafana-8-0-rethinks-alerts-and-visualizations)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An technical review examining Grafana 8.0's visualization panel system and unified alerting engine. The article details how these visual rendering upgrades improved dashboard performance and standardized monitoring logic across multiple telemetry backends.
  - **(2021)** [zdnet.com: Grafana 8.0 integrates with Prometheus alerting](https://www.zdnet.com/article/grafana-8-0-integrates-with-prometheus-alerting)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Discusses the release of Grafana 8.0 and its significant consolidation of the platform's alerting architecture. The update introduces deep integration with Prometheus Alertmanager, allowing operators to construct complex multi-dimensional alert workflows directly.
  - **(2026)** [==Grafana provisioning Ansible Role==](https://github.com/cloudalchemy/ansible-grafana) <span class='md-tag md-tag--info'>⭐ 503</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2023-05-31'>🕒 2023</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — An automated Ansible role engineered by Cloud Alchemy to deploy, configure, and maintain Grafana services. It translates Grafana's file-based provisioning API parameters into clean Ansible playbooks, standardizing monitoring stack deployments across virtualized environments.
  - **(2026)** [grafana.com: Provisioning Grafana 🌟](https://grafana.com/docs/grafana/latest/administration/provisioning) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The official operational manual detailing Grafana's file-based provisioning system. By defining dashboards, notification integrations, and cluster data sources in declarative YAML, platform engineering teams can easily automate Grafana configuration via GitOps.

??? archive "Historical and Legacy References (2 pre-2022 or legacy items)"

    - **(2021)** [thenewstack.io: Grafana 7.5: Controversial Pie Charts and Loki Alerts](https://thenewstack.io/grafana-7-5-controversial-pie-charts-and-loki-alerts)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Details the product enhancements shipped in Grafana 7.5, specifically focusing on native alert rule management inside Grafana Loki. It explains how these features simplified developer logging workflows and improved basic dashboard presentation elements.
    - **(2020)** [scylladb.com: Building a Grafana Backend Plugin](https://www.scylladb.com/2020/10/01/building-a-grafana-backend-plugin)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A developer-oriented walkthrough showing how to construct custom backend data plugins for Grafana using Go. It focuses on implementing optimized query parsers, managing API secrets, and routing telemetry queries directly to non-native time-series databases.

### Log Management (1)

#### Grafana Loki

  - **(2020)** [Log Monitoring and Alerting with Grafana Loki](https://www.infracloud.io/blogs/grafana-loki-log-monitoring-alerting)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A detailed deployment guide focusing on log monitoring and alerting integration using Grafana Loki and Promtail. Loki's design indexing only log metadata allows clusters to achieve cost-efficient, low-latency log collection compared to full-text indexing solutions.
  - **(2019)** [thenewstack.io: Grafana Adds Logging to Its Enterprise Observability Stack 🌟](https://thenewstack.io/grafana-adds-logging-to-its-enterprise-observability-stack)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Highlights the commercial introduction of Grafana Loki as part of the Grafana Enterprise Observability Stack. This development unified metrics and logging in a single pane of glass, accelerating incident root-cause analysis for operations engineering teams.
  - **(2021)** [youtube.com: Grafana Loki Promtail | Grafana Loki Setup And Configuration On CentOs](https://www.youtube.com/watch?v=iqpLXUdJ0Ro) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/iqpLXUdJ0Ro' data-yt-raw='https://www.youtube.com/watch?v=iqpLXUdJ0Ro' data-yt-short='0' data-yt-title='youtube.com: Grafana Loki Promtail | Grafana Loki Setup And Configuration On CentOs'>▶ Watch</button>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A video deployment guide demonstrating how to install and configure Grafana Loki and Promtail on CentOS systems. It covers host-level systemd service configuration, log routing patterns, and connecting local log collectors to centralized Loki nodes.
### Infrastructure As Code

  - **(2023)** [grafana.com: A complete guide to managing Grafana as code: tools, tips, and tricks](https://grafana.com/blog/a-complete-guide-to-managing-grafana-as-code-tools-tips-and-tricks)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An architectural guide detailing how to manage Grafana as code. Explores declarative tools, GitOps synchronization methods, and APIs (such as Grizzly, Terraform, and Kubernetes Operators) to achieve reproducible visualization dashboards, alert rules, and secure data sources inside multi-tenant configurations.
### Metrics

  - **(2021)** [openshift.com: Metrics-Driven Pod Constraints](https://www.redhat.com/en/blog/metrics-driven-pod-constraints)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An architectural review detailing how OpenShift uses metrics-driven constraints to dynamically schedule workloads. By consuming Prometheus data points, the scheduler alters pod distribution thresholds based on actual node resource consumption.
## Architectural Foundations

### Grafana (1)

#### Grafana Dashboards

  - [github.com/Fractal-Techware/grafana-dashboards](https://github.com/Fractal-Techware/grafana-dashboards) <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-09'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for github.com/Fractal-Techware/grafana-dashboards covering Grafana Dashboards in Grafana (github.com).
  - [openlogic.com: How to develop Grafana Dashboards 🌟](https://www.openlogic.com/blog/how-visualize-prometheus-data-grafana)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for openlogic.com: How to develop Grafana Dashboards 🌟 covering Grafana Dashboards in Grafana (openlogic.com).
  - [Prometheus Monitoring With Grafana. Prometheus Stats Dashboard and Prometheus Benchmark Dashboard](https://dzone.com/articles/prometheus-monitoring-with-grafana)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Prometheus Monitoring With Grafana. Prometheus Stats Dashboard and Prometheus Benchmark Dashboard covering Grafana Dashboards in Grafana (dzone.com).
#### Grafana Loki (1)

  - [faun.pub: Grafana, Prometheus, and Loki: Exploring Metrics and Logs](https://faun.pub/grafana-prometheus-and-loki-exploring-metrics-and-logs-f198637784fc) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Grafana, Prometheus, and Loki: Exploring Metrics and Logs covering Grafana Loki in Grafana (faun.pub).
  - [itnext.io: Logging in Kubernetes with Loki and the PLG Stack](https://itnext.io/logging-in-kubernetes-with-loki-and-the-plg-stack-93b27c90ec34) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Logging in Kubernetes with Loki and the PLG Stack covering Grafana Loki in Grafana (itnext.io).
  - [itnext.io: Monitoring Kubernetes workloads with Prometheus and Thanos](https://itnext.io/monitoring-kubernetes-workloads-with-prometheus-and-thanos-4ddb394b32c) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Monitoring Kubernetes workloads with Prometheus and Thanos covering Introduction in Grafana (itnext.io).
  - [levelup.gitconnected.com: Grafana Agent Flow: Simplifying Monitoring and Telemetry Collection for Kubernetes Clusters](https://levelup.gitconnected.com/exploring-grafana-agent-flow-simplifying-monitoring-for-kubernetes-2a06a92614) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Grafana Agent Flow: Simplifying Monitoring and Telemetry Collection for Kubernetes Clusters covering Grafana Agent in Grafana (levelup.gitconnected.com).
## Observability and Delivery

### Visualization (1)

  - **(2021)** [grafana.com: Grafana dashboards: A complete guide to all the different types you can build](https://grafana.com/blog/grafana-dashboards-a-complete-guide-to-all-the-different-types-you-can-build)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Detailed directory detailing Grafana dashboard templates designed for infrastructure health, application profiling, alerting states, and executive summaries. Illustrates best practices for using colors, mapping dynamic parameters, and structuring queries to minimize browser rendering lag. Excellent primer for SRE and platform teams establishing visualization frameworks.
  - **(2021)** [Popular community plugins that can improve your Grafana dashboards 🌟](https://grafana.com/blog/popular-community-plugins-that-can-improve-your-grafana-dashboards)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Highlights top community-created visualization plugins extending the native capabilities of Grafana dashboards, including specialized charting tools, flow diagrams, and advanced geographic mappings. Helps dashboard authors enrich analytics panels and improve observability interfaces across operations groups.
### Kubernetes Observability

  - **(2021)** [grafana.com: A 3-step guide to troubleshooting and visualizing Kubernetes with Grafana Cloud](https://grafana.com/blog/a-3-step-guide-to-troubleshooting-and-visualizing-kubernetes-with-grafana-cloud)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Simplifies cluster-wide observability configurations down to three primary phases: installing the agent, collecting Prometheus metrics/Loki logs, and loading predefined cluster-health dashboards. Provides actionable advice to visually debug pod scheduling limits, node starvation, and OOM-Killed container cycles rapidly.
### Metrics Querying

  - **(2021)** [grafana.com: Video: How to build a Prometheus query in Grafana](https://grafana.com/blog/video-how-to-build-a-prometheus-query-in-grafana)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Video breakdown demonstrating the assembly of PromQL (Prometheus Query Language) structures inside Grafana's query editor. Explores metric labels, functions like `rate()`, aggregation operations, and template variables. A foundational resource to help infrastructure engineers formulate robust alerting rules and visual dashboards.
### Network Monitoring

  - **(2021)** [grafana.com: A beginner's guide to network monitoring with Grafana and Prometheus](https://grafana.com/blog/a-beginners-guide-to-network-monitoring-with-grafana-and-prometheus)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A foundational walkthrough on tracking physical and virtual networking infrastructure using Prometheus snmp_exporter. Focuses on gathering router/switch metrics, parsing bandwidth limits, and building clear Grafana interfaces to visualize network bottlenecks. An excellent baseline guide for administrators connecting traditional networks to cloud topologies.
### Synthetic Monitoring

  - **(2021)** [grafana.com: Top 5 user-requested synthetic monitoring alerts in Grafana Cloud](https://grafana.com/blog/top-5-user-requested-synthetic-monitoring-alerts-in-grafana-cloud)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Shares actionable configurations for the most prominent user-requested synthetic monitoring alerts in Grafana Cloud, including DNS failures, HTTP latency spikes, SSL certificate expirations, and global availability drops. Facilitates preemptive identification of microservice edge-network connectivity failures before user impact occurs.
## Infrastructure As Code (1)

  - **(2020)** [grafana-6.7.2-1.x86_64.rpm](https://grafana.com)  <span class='md-tag md-tag--critical'>[LEGACY]</span> — A legacy RPM binary package of Grafana 6.7.2. Kept as a reference point for historical dashboards and older enterprise network configurations.

---
💡 **Explore Related:** [SRE](./sre.md) | [DevOps](./devops.md) | [Monitoring](./monitoring.md)

🔗 **See Also:** [Ansible](./ansible.md) | [AWS Backup](./aws-backup.md)

