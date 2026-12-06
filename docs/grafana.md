# Grafana

1. [Introduction](#introduction)
2. [Grafana Agent](#grafana-agent)
3. [Grafana Faro](#grafana-faro)
4. [Grafana Mimir](#grafana-mimir)
5. [Grafana Dashboards](#grafana-dashboards)
6. [Grafana Releases](#grafana-releases)
7. [Grafana Loki](#grafana-loki)
8. [Grafana Beyla](#grafana-beyla)
9. [Grafana as Code](#grafana-as-code)

## Introduction

Modern Cloud Native observability extends well beyond classic metrics, logs, and traces into **7 unified pillars** powered by OpenTelemetry and the Grafana LGTM+ ecosystem. Crucially, **[Grafana v13.3.2 OSS](https://github.com/grafana/grafana/releases/tag/v13.3.2)** ([What's New](https://grafana.com/docs/grafana/latest/whatsnew/)) focuses on self-managed core visualization, Cross-Dashboard Variables, collaborative Notebooks, a refreshed UI, CVE security patches, and folder provisioning fixes, whereas full managed **Agent and GenAI Observability** runs as part of **[Grafana Cloud](https://grafana.com/docs/grafana-cloud/)** ([AI Observability docs](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/)).

**The 7 Pillars of Modern Cloud Native Observability**:

1. **Metrics (`Time-Series`)** — High-cardinality infrastructure, cluster, and SLO aggregation via [Prometheus](https://prometheus.io/docs/introduction/overview/) and [Grafana Mimir](https://grafana.com/oss/mimir/).
2. **Logs (`Event Streams`)** — Label-indexed, cost-efficient log aggregation and correlation using [Grafana Loki](https://grafana.com/oss/loki/) and [OpenTelemetry](https://opentelemetry.io/docs/) Logs.
3. **Traces (`Distributed Spans`)** — End-to-end microservice and multi-agent request propagation backed by [Grafana Tempo](https://grafana.com/oss/tempo/).
4. **Continuous Profiling (`Flamegraphs`)** — Always-on CPU, memory, and runtime allocation flamegraphs via [Grafana Pyroscope](https://grafana.com/oss/pyroscope/).
5. **Frontend RUM and Synthetics (`User Experience`)** — Real-user telemetry with [Grafana Faro](https://grafana.com/oss/faro/) paired with synthetic probes and load testing in [Grafana k6](https://grafana.com/docs/k6/latest/).
6. **eBPF Kernel Telemetry (`Zero-Code Instrumentation`)** — Kernel-level HTTP, gRPC, database, and service-map capture without SDK changes via [Grafana Beyla](https://grafana.com/oss/beyla-ebpf/).
7. **AI and Agentic Telemetry (`GenAI Standards`)** — Token accounting, prompt/completion spans, vector DB latency, and automated online evaluations standardized via [OpenTelemetry GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) and [OpenLIT](https://github.com/openlit/openlit), collected through [Grafana Alloy](https://grafana.com/docs/alloy/latest/).

**Dual AI Plane — Observability *for* AI vs. AI *for* Observability**:

- **Observability *for* AI**: Captures multi-agent tool-calling chains, input/output token spend per route, reasoning latency, and online LLM-as-a-judge evaluations in [Grafana Cloud AI Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/).
- **AI *for* Observability**: Accelerates operator troubleshooting inside Grafana via Grafana Assistant and Watchers—summarizing distributed traces, isolating latency spikes, generating queries/dashboard plans, and pulling findings into **Notebooks**.

| Layer / Capability | Grafana 13.3.2 OSS (Self-Managed) | Grafana Cloud (Managed Platform) |
| :--- | :--- | :--- |
| **Core UX & Exploration** | Refreshed UI, Cross-Dashboard Variables, collaborative Notebooks | Full OSS UX plus managed multi-tenant workspaces |
| **Release & Hardening** | [v13.3.2](https://github.com/grafana/grafana/releases/tag/v13.3.2) CVE patches and folder provisioning fixes | Continuous zero-ops managed upgrades and SLAs |
| **LGTM+ Telemetry Store** | Self-hosted Mimir, Loki, Tempo, Pyroscope, Faro, k6, Beyla | Fully managed LGTM+ petabyte-scale storage and OTLP Gateway |
| **Observability *for* AI** | OpenTelemetry GenAI + OpenLIT ingest into Tempo/Mimir/Loki | Dedicated [AI/Agent Observability](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/), token/cost attribution, online evals |
| **AI *for* Observability** | Bring-your-own plugins or Assistant preview integrations | Managed Grafana Assistant, Assistant Watchers & automated RCA |

<center markdown="1">

[![7 Pillars of Observability with Grafana 13.3.2 OSS and Grafana Cloud AI Observability by Nubenetes](images/nubenetes_observability_7_pillars_grafana_13.svg)](https://grafana.com/docs/grafana-cloud/observe-and-act/monitor-applications/ai-observability/)

</center>

- [Grafana](https://grafana.com)
- Prometheus utiliza plantillas de consola para los dashboards, si bien su curva de aprendizaje de sus múltiples funcionalidades es alta, con una interfaz de usuario insuficiente. Por este motivo es muy habitual utilizar **Grafana** como interfaz de usuario.
- [grafana.com: Provisioning Grafana 🌟](https://grafana.com/docs/grafana/latest/administration/provisioning) Las últimas versiones de Grafana permiten la creación de "datasources" y "dashboards" con Ansible, mediante las opciones de provisión de Grafana. Funciona con cualquier "datasource" (Prometheus, InfluxDB, etc), incluyendo la configuración de Grafana correspondiente y dejando poco margen para el error humano.
    - [Grafana provisioning Ansible Role](https://github.com/cloudalchemy/ansible-grafana)
- [grafana.com: Introducing the new and improved New Relic plugin for Grafana](https://grafana.com/blog/introducing-the-new-and-improved-new-relic-plugin-for-grafana)
- [Log Monitoring and Alerting with Grafana Loki](https://www.infracloud.io/blogs/grafana-loki-log-monitoring-alerting)
- [magalix.com: Monitoring Kubernetes Clusters Through Prometheus & Grafana 🌟](https://www.magalix.com/blog/monitoring-of-kubernetes-cluster-through-prometheus-and-grafana)
- [itnext.io: Monitoring Kubernetes workloads with Prometheus and Thanos](https://itnext.io/monitoring-kubernetes-workloads-with-prometheus-and-thanos-4ddb394b32c?gi=a981c1b77db1)
- [medium: Why Grafana: Part II](https://medium.com/lightspeed-venture-partners/why-grafana-part-ii-2e7e42e0f7bb)
- [scylladb.com: Building a Grafana Backend Plugin](https://www.scylladb.com/2020/10/01/building-a-grafana-backend-plugin)
- [thenewstack.io: Grafana Adds Logging to Its Enterprise Observability Stack 🌟](https://thenewstack.io/grafana-adds-logging-to-its-enterprise-observability-stack)
- [openshift.com: Metrics-Driven Pod Constraints](https://www.redhat.com/en/blog/metrics-driven-pod-constraints)
- [thenewstack.io: Grafana 7.5: Controversial Pie Charts and Loki Alerts](https://thenewstack.io/grafana-7-5-controversial-pie-charts-and-loki-alerts)
- [zdnet.com: Grafana 8.0 integrates with Prometheus alerting](https://www.zdnet.com/article/grafana-8-0-integrates-with-prometheus-alerting) Alerting is finally unified in the latest update of the Grafana open source stack.
- [thenewstack.io: Grafana 8.0 Rethinks Alerts and Visualizations](https://thenewstack.io/grafana-8-0-rethinks-alerts-and-visualizations)
- [youtube.com: Grafana Loki Promtail | Grafana Loki Setup And Configuration On CentOs](https://www.youtube.com/watch?v=iqpLXUdJ0Ro&ab_channel=Thetips4you)
- [grafana.com: What's new in Grafana Cloud for July 2021: Traces, live streaming, Kubernetes and Docker integrations, and more](https://grafana.com/blog/whats-new-in-grafana-cloud-for-july-2021-traces-live-streaming-kubernetes-and-docker-integrations-and-more)
- [thenewstack.io: Grafana Is Not Worried About AWS Commercialization](https://thenewstack.io/grafana-is-not-worried-about-aws-commercialization)
- [grafana.com: Testing shift left observability with the Grafana Stack, OpenTelemetry, and k6](https://grafana.com/blog/testing-shift-left-observability-with-the-grafana-stack-opentelemetry-and-k6)
- [thenewstack.io: Will Grafana Become Easier to Use in 2022?](https://thenewstack.io/will-grafana-become-easier-to-use-in-2022)
- [grafana.com: Top 5 user-requested synthetic monitoring alerts in Grafana Cloud](https://grafana.com/blog/top-5-user-requested-synthetic-monitoring-alerts-in-grafana-cloud)
- [==grafana.com: A beginner's guide to network monitoring with Grafana and Prometheus==](https://grafana.com/blog/a-beginners-guide-to-network-monitoring-with-grafana-and-prometheus)
    - https://github.com/prometheus/snmp_exporter/tree/main/snmp-mixin
- [==grafana.com: A 3-step guide to troubleshooting and visualizing Kubernetes with Grafana Cloud==](https://grafana.com/blog/a-3-step-guide-to-troubleshooting-and-visualizing-kubernetes-with-grafana-cloud)
- [grafana.com: Video: How to build a Prometheus query in Grafana](https://grafana.com/blog/video-how-to-build-a-prometheus-query-in-grafana)
- [grafana.com: An advanced guide to network monitoring with Grafana and Prometheus](https://grafana.com/blog/an-advanced-guide-to-network-monitoring-with-grafana-and-prometheus)
- [==devopscube.com: How To Setup Grafana On Kubernetes==](https://devopscube.com/setup-grafana-kubernetes)
- [infoq.com: Grafana Cloud Adds Incident and On-Call Management Solutions](https://www.infoq.com/news/2022/02/grafana-incident-oncall)
- [alexandrev.medium.com: Grafana Alerting vs AlertManager: A Comparison of Two Leading Monitoring Tools | Alex Vazquez](https://alexandrev.medium.com/grafana-alerting-vs-alertmanager-a-comparison-of-two-leading-monitoring-tools-5e262446a5f9)
- [devops.com: Grafana Labs Acquires Asserts.ai to Bring AI to Observability](https://devops.com/grafana-labs-acquires-assert-ai-to-bring-ai-to-observability)
- [grafana.com: Why companies choose Grafana Cloud over self-managed OSS stacks](https://grafana.com/blog/why-companies-choose-grafana-cloud-over-self-hosted-oss-stacks)

## Grafana Agent

- [grafana/agent: Grafana Agent](https://github.com/grafana-cold-storage/agent) Prometheus Metrics, Loki Logs, and Tempo Traces, optimized for Grafana Cloud.
- [sid-infinity-yadav.medium.com: Grafana Agent Kubernetes Operator](https://sid-infinity-yadav.medium.com/grafana-agent-kubernetes-operator-f89b744487f5)
- [levelup.gitconnected.com: Grafana Agent Flow: Simplifying Monitoring and Telemetry Collection for Kubernetes Clusters](https://levelup.gitconnected.com/exploring-grafana-agent-flow-simplifying-monitoring-for-kubernetes-2a06a92614?gi=0d8c1bb2c762)

## Grafana Faro

- [Grafana Faro 🌟](https://grafana.com/oss/faro) A project for frontend application observability, Grafana Faro includes a highly configurable web SDK for real user monitoring (RUM) that instruments browser frontend applications to capture observability signals. The frontend telemetry can then be correlated with backend and infrastructure data for seamless, full-stack observability.
- [grafana.com: Introducing Grafana Faro, an open source project for frontend application observability](https://grafana.com/blog/introducing-grafana-faro-oss-application-observability)

## Grafana Mimir

- [github.com/grafana/mimir](https://github.com/grafana/mimir) Grafana Mimir provides horizontally scalable, highly available, multi-tenant, long-term storage for Prometheus.

## Grafana Dashboards

- [Grafana Dashboards](https://grafana.com/grafana/dashboards)
- [github.com/DevOps-Nirvana/Grafana-Dashboards](https://github.com/DevOps-Nirvana/Grafana-Dashboards) In this repository, you will find a variety of open-source Grafana dashboards, typically for AWS and Kubernetes
- [github.com/mlabouardy: Grafana Dashboards](https://github.com/mlabouardy/grafana-dashboards)
- [openlogic.com: How to develop Grafana Dashboards 🌟](https://www.openlogic.com/blog/how-visualize-prometheus-data-grafana)
- [Percona Grafana dashboards for MySQL and MongoDB monitoring using Prometheus 🌟](https://github.com/percona/grafana-dashboards)
- [Prometheus Monitoring With Grafana. Prometheus Stats Dashboard and Prometheus Benchmark Dashboard](https://dzone.com/articles/prometheus-monitoring-with-grafana). How you construct your Prometheus monitoring dashboard involves trial and error. Grafana makes this exploration very easy and Prometheus has good built-in functionality.
- [Popular community plugins that can improve your Grafana dashboards 🌟](https://grafana.com/blog/popular-community-plugins-that-can-improve-your-grafana-dashboards)
- [CISCO DNA Center with Grafana Dashboard](https://hawar.no/2021/05/cisco-dna-center-with-grafana-dashboard)
- [prskavec.net: Grafana dashboards and Jsonnet](https://www.prskavec.net/post/grafana-jsonnet) Simple way how to make your dashboard easy to maintain.
- [percona.com: Tips for Designing Grafana Dashboards](https://www.percona.com/blog/designing-grafana-dashboards)
- [devblogs.microsoft.com:Monitoring Azure by using Grafana dashboards 🌟](https://devblogs.microsoft.com/devops/monitoring-azure-by-using-grafana-dashboards)
- [github.com/kubevirt/monitoring](https://github.com/kubevirt/monitoring) KubeVirt monitoring dashboards. This repository collects Grafana dashboards for KubeVirt and Prometheus runbooks for alerts shipped with the KubeVirt stack.
- [medium.com/@dotdc: A set of modern Grafana dashboards for Kubernetes 🌟](https://medium.com/@dotdc/a-set-of-modern-grafana-dashboards-for-kubernetes-4b989c72a4b2) I will present a set of modern Grafana dashboards I made for Kubernetes, explain why I decided to create them and how they work.
- [grafana.com: Grafana dashboards: A complete guide to all the different types you can build](https://grafana.com/blog/grafana-dashboards-a-complete-guide-to-all-the-different-types-you-can-build)
- [medium.com/how-tos: How To Provisioning Dashboards In Grafana via Kubernetes](https://medium.com/how-tos/how-to-provisioning-dashboards-in-grafana-via-kubernetes-5d261508658d) Create a nice Dashboard that matches your needs
- [==github.com/dotdc/grafana-dashboards-kubernetes== 🌟](https://github.com/dotdc/grafana-dashboards-kubernetes)
- [github.com/onzack/grafana-dashboards](https://github.com/onzack/grafana-dashboards) Grafana Dashboards for Kubernetes, OpenShift and other systems
- [github.com/Fractal-Techware/grafana-dashboards](https://github.com/Fractal-Techware/grafana-dashboards) MIT-licensed Grafana dashboards for node_exporter hosts (CPU, memory, filesystem, disk I/O, network) and Kubernetes namespaces and pods (kube-state-metrics and cAdvisor: resource usage by namespace, top pods, restarts, Pending and Failed pods). Dashboards use a selectable Prometheus data source variable instead of hard-coded uids and target Grafana 10.4 and 11; the repository includes provisioning files, a Docker Compose demo stack and CI validation of the JSON.

Monitored Component|Collector|Dashboard Number|URL
:------------------|:-------|:---------------|------------
ActiveMQ 5.x "classic"|[Telegraf](https://www.influxdata.com/time-series-platform/telegraf)|[10702](https://grafana.com/grafana/dashboards/10702)|[Ref1](https://docs.wavefront.com/activemq.html), [Ref2](https://github.com/influxdata/telegraf/tree/master/plugins/inputs/activemq), [Ref3](https://github.com/prometheus/jmx_exporter), [Ref4](https://stackoverflow.com/questions/57107282/prometheus-and-activemq-integration)
ActiveMQ Artemis/Red Hat AMQ Broker|[JMX Exporter](https://github.com/prometheus/jmx_exporter)|[9087](https://grafana.com/grafana/dashboards/9087)|[Ref1](https://github.com/prometheus/jmx_exporter), [Ref2](https://techiekhannotes.blogspot.com/2018/12/artemis-monitoring-with-grafana.html), [Ref3](https://github.com/rh-messaging/artemis-prometheus-metrics-plugin)
Message Streams like Kafka/Red Hat AMQ Streams|Other|[9777](https://grafana.com/grafana/dashboards/9777-watermill)|N/A

## Grafana Releases

- [Open source observability, meet data transformation: Grafana 7.0 promises to connect, unify, and visualize all your data](https://www.zdnet.com/article/open-source-observability-meet-data-transformation-grafana-7-0-promises-to-connect-unify-and-visualize-all-your-data) Grafana Labs sets the bar for open source observability with Grafana 7.0: more developer friendly, more data sources, data transformation, and growth in the cloud and on premise
- [grafana.com: Grafana 8.1 released: New Geomap and Annotations panels, updated plugin management, and more](https://grafana.com/oss/grafana)
- [thenewstack.io: Grafana 8.2 Wants to ‘Democratize’ Cloud Native Metrics](https://thenewstack.io/grafana-wants-to-democratize-cloud-native-metrics)
- [grafana.com: Grafana Labs and Microsoft partner to deliver new first party Microsoft Azure service](https://grafana.com/press/2021/11/10/grafana-labs-and-microsoft-partner-to-deliver-new-first-party-microsoft-azure-service) Today we announced a partnership with Microsoft that lets customers run Grafana natively within their Azure cloud platform.
- [grafana.com: Grafana 9.3 feature: Grafana OAuth token improvements](https://grafana.com/oss/grafana/?mdm=social)

## Grafana Loki

- [Grafana Loki](https://grafana.com/oss/loki)
- [itnext.io: Logging in Kubernetes with Loki and the PLG Stack](https://itnext.io/logging-in-kubernetes-with-loki-and-the-plg-stack-93b27c90ec34?gi=0c71e6906ec1) Loki is a new log aggregation system from Grafana Labs. It is designed to be cost-effective and easy to operate. you learn more about Loki and how to use the PLG Stack (Promtail, Loki, Grafana) for logging in Kubernetes.
- [cleancloud-k8s.com: Handling Multiline Logs with Loki and Fluent Bit on Kubernetes](https://cleancloud-k8s.com/2022/01/19/handling-multiline-logging-with-loki-and-fluent-bit-on-kubernetes) In this blog post, you will learn how to handle multiline logs such as Java stack traces with Loki and Fluent Bit on Kubernetes.
- [faun.pub: Grafana, Prometheus, and Loki: Exploring Metrics and Logs](https://faun.pub/grafana-prometheus-and-loki-exploring-metrics-and-logs-f198637784fc?gi=787658167fbe)

## Grafana Beyla

- [grafana.com: Grafana Beyla 1.0 release: zero-code instrumentation for application telemetry using eBPF](https://grafana.com/blog/grafana-beyla-1-0-release-zero-code-instrumentation-for-application-telemetry-using-ebpf)

## Grafana as Code

- [grafana.com: A complete guide to managing Grafana as code: tools, tips, and tricks](https://grafana.com/blog/a-complete-guide-to-managing-grafana-as-code-tools-tips-and-tricks)