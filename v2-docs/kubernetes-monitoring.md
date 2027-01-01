---
type: curation-hub
okf_version: "0.3"
name: "Kubernetes Monitoring and Logging"
dimension: "The Container Stack"
resource_count: 79
fresh_2025_2026_count: 16
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/kubernetes-monitoring.md"
description: "Top Kubernetes Monitoring resources for 2026, AI-ranked: kube-prometheus, kubeshark.co and more — curated Cloud Native tools, guides and references."
---
# Kubernetes Monitoring and Logging

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=The%20Container%20Stack" title="Explore all The Container Stack categories">The Container Stack</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>79</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>16</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 79 Links ↓</a><a class="v2-intel-v1" href="/v1/kubernetes-monitoring/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 7.8k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/prometheus-operator/kube-prometheus" target="_blank" rel="noopener noreferrer">kube-prometheus</a></div>
  <p class="v2-pick-card__desc">The reference monitoring deployment for Kubernetes. Orchestrates the Prometheus Operator, Grafana, Alertmanager, and a collection of native...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://grafana.com/blog/how-to-manage-high-cardinality-metrics-in-prometheus-and-kubernetes" target="_blank" rel="noopener noreferrer">grafana.com: How to manage high cardinality metrics in Prometheus and Kubernetes</a></div>
  <p class="v2-pick-card__desc">Crucial blueprint for managing high cardinality metrics within Prometheus. Outlines techniques like metric dropping, relabeling rules, and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2024</span></div>
  <div class="v2-pick-card__title"><a href="https://grafana.com/blog/how-to-monitor-kubernetes-clusters-with-the-prometheus-operator" target="_blank" rel="noopener noreferrer">grafana.com: How to monitor Kubernetes clusters with the Prometheus Operator</a></div>
  <p class="v2-pick-card__desc">Comprehensive configuration guide for deploying and managing the Prometheus Operator on Kubernetes. Demonstrates configuring ServiceMonitor and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://aws.plainenglish.io/mastering-monitoring-the-complete-guide-to-using-prometheus-and-grafana-with-kubernetes-e53d8306123d" target="_blank" rel="noopener noreferrer">aws.plainenglish.io: Mastering Monitoring: The Complete Guide to Using Prometheus and Grafana with Kubernetes</a></div>
  <p class="v2-pick-card__desc">This comprehensive guide explores architectural patterns for implementing cluster-wide telemetry using Prometheus and Grafana within cloud-native...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">LEGACY</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2023</span></div>
  <div class="v2-pick-card__title"><a href="https://signoz.io/blog/opentelemetry-kubernetes" target="_blank" rel="noopener noreferrer">signoz.io: Kubernetes Cluster Monitoring with OpenTelemetry | Complete Tutorial 🌟</a></div>
  <p class="v2-pick-card__desc">A detailed technical tutorial on deploying OpenTelemetry collectors for centralized cluster monitoring and distributed tracing across...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2022</span></div>
  <div class="v2-pick-card__title"><a href="https://blog.devops.dev/prometheus-metrics-within-kubernetes-an-ariel-view-d1d3b7d75418" target="_blank" rel="noopener noreferrer">blog.devops.dev: Prometheus metrics within Kubernetes — an aerial view | Joseph Esrig</a></div>
  <p class="v2-pick-card__desc">This architectural overview examines Prometheus metrics collection within Kubernetes clusters, covering ServiceMonitors, PodMonitors, and scraping...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [kubeshark/kubeshark](https://github.com/kubeshark/kubeshark) | Enterprise-Stable | 12k | 2026-11 | Apache-2.0 | An open-source, eBPF-driven network monitoring and L7 protocol debugging engine offering... |
    | [kube-prometheus](https://github.com/prometheus-operator/kube-prometheus) | De Facto Standard | 7.8k | 2026-10 | Apache-2.0 | The reference monitoring deployment for Kubernetes. Orchestrates the Prometheus Operator,... |
    | [kube-state-metrics 🌟](https://github.com/kubernetes/kube-state-metrics) | Enterprise-Stable | 6.2k | 2026-11 | Apache-2.0 | A vital system service that translates raw Kubernetes API server state data (e.g.,... |
    | [github.com/microsoft/retina](https://github.com/microsoft/retina) | Enterprise-Stable | 3.2k | 2026-11 | MIT | Microsoft's eBPF-powered cloud-native network observability platform. Delivers deep... |
    | [NVIDIA DCGM Exporter 4.10.0](https://github.com/NVIDIA/dcgm-exporter/releases/tag/4.10.0) | Emerging | 2k | 2026-12 | Apache-2.0 | Prometheus exporter release built on DCGM 4.8.0 with DRA ResourceSlice label refresh,... |
    | [kube-logging/logging-operator](https://github.com/kube-logging/logging-operator) | CNCF Sandbox | 1.7k | 2026-11 | Apache-2.0 | An enterprise-grade Kubernetes operator engineered to automate the lifecycle of Fluentd and... |

<div id="curated-resources" class="v2-resources-start"></div>

## Observability

### Monitoring

  - **(2023)** [==aws.plainenglish.io: Mastering Monitoring: The Complete Guide to Using Prometheus and Grafana with Kubernetes==](https://aws.plainenglish.io/mastering-monitoring-the-complete-guide-to-using-prometheus-and-grafana-with-kubernetes-e53d8306123d) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — This comprehensive guide explores architectural patterns for implementing cluster-wide telemetry using Prometheus and Grafana within cloud-native environments. It details the setup of metric scrapers, alerting rules, and dashboard provisioning to maintain high visibility into pod performance. Production trade-offs involve balancing high-cardinality metric storage costs against query performance in large-scale Kubernetes deployments.
### Network Diagnostics

  - [==kubeshark.co==](https://erp.immo-pop.com) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Examines real-time API traffic visualization and packet inspection inside Kubernetes clusters using modern diagnostic tools. The tool functions as an in-cluster packet analyzer, leveraging lightweight daemon sets to capture Layer 7 protocols without modifying application code. Production teams weigh the deep visibility benefits against potential kernel-space resource footprints.
### Tracing

  - **(2023)** [==signoz.io: Kubernetes Cluster Monitoring with OpenTelemetry | Complete Tutorial 🌟==](https://signoz.io/blog/opentelemetry-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A detailed technical tutorial on deploying OpenTelemetry collectors for centralized cluster monitoring and distributed tracing across microservices. It highlights the architectural shift from legacy agent silos to standardized OTLP pipelines compatible with modern observability backends. Key operational considerations include managing collector memory overhead and sampling rates under high network throughput.
### Networking

  - **(2026)** [**kubeshark/kubeshark**](https://github.com/kubeshark/kubeshark) <span class='md-tag md-tag--info'>⭐ 12k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-01'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — An open-source, eBPF-driven network monitoring and L7 protocol debugging engine offering Wireshark-like inspection for Kubernetes. Captures, decodes, and records TCP/UDP traffic at the kernel level across dynamic microservices.
  - **(2026)** [github.com/microsoft/retina](https://github.com/microsoft/retina) <span class='md-tag md-tag--info'>⭐ 3.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Microsoft's eBPF-powered cloud-native network observability platform. Delivers deep distributed packet captures, connection tracking, and granular network telemetry for debugging multi-cluster Kubernetes deployments.
### Logging

  - **(2026)** [kube-logging/logging-operator](https://github.com/kube-logging/logging-operator) <span class='md-tag md-tag--info'>⭐ 1.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info'>[CNCF SANDBOX]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — An enterprise-grade Kubernetes operator engineered to automate the lifecycle of Fluentd and Fluent Bit collectors. Simplifies logging pipelines through declarative CRDs, featuring dynamic multi-tenant log isolation, secure buffer management, and reliable downstream routing rules.
  - **(2022)** [kubelog.de](https://kubelog.de)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A simplified, community-driven logging helper tool and playground for streaming container logs and tracing events inside localized Kubernetes development sandboxes.
  - **(2021)** [dev.to: Kubernetes Practice — Logging with Logstash and FluentD by Sidecar Container](https://dev.to/devopsvn/kubernetes-practice-logging-with-logstash-and-fluentd-by-sidecar-container-16oi)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Detailed technical analysis of localized cluster logging using Logstash and Fluentd configured within Kubernetes sidecar containers. Focuses on isolating log streams per pod, implementing resource limits to prevent sidecar starvation, and decoupling application logging pipelines from the local node file system.
### Metrics

#### SLO Management

  - **(2022)** [thenewstack.io: SLOs in Kubernetes, 1 Year Later](https://thenewstack.io/slos-in-kubernetes-1-year-later) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An operational retrospective detailing the practical challenges and iterative tuning required to maintain robust SLO metrics over a twelve-month horizon in live production environments. Discusses tackling alert fatigue and scaling telemetry storage.
  - **(2021)** [thenewstack.io: Service Level Objectives in Kubernetes](https://thenewstack.io/service-level-objectives-in-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Analysis of implementing resilient Service Level Objectives (SLOs) natively inside Kubernetes environments. Explains mathematical error-budget calculation methodologies, Prometheus alert thresholds, and the strategic alignment of technical service indicators with business values.
  - **(2021)** [influxdata.com: Expand Kubernetes Monitoring with Telegraf Operator](https://www.influxdata.com/blog/expand-kubernetes-monitoring-telegraf-operator)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Architectural blueprint detailing how to auto-inject Telegraf sidecar containers into application pods using a specialized Kubernetes Operator. Streamlines deep telemetry collection across heterogeneous clusters without requiring manual deployment manifests modifications.
### Standards

  - **(2022)** [Prometheus and OpenTelemetry Compatibility Issues](https://thenewstack.io/prometheus-and-opentelemetry-just-couldnt-get-along) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Critically analyzes the historical divergence and friction between Prometheus metrics conventions and OpenTelemetry metrics data models. Explores alignment efforts, such as native OTLP support in Prometheus, to achieve semantic parity across enterprise cloud-native telemetry pipelines.
## Observability and Monitoring

### Prometheus

  - **(2024)** [==grafana.com: How to manage high cardinality metrics in Prometheus and Kubernetes==](https://grafana.com/blog/how-to-manage-high-cardinality-metrics-in-prometheus-and-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Crucial blueprint for managing high cardinality metrics within Prometheus. Outlines techniques like metric dropping, relabeling rules, and dashboard optimization to mitigate memory pressure and reduce monitoring costs in dynamic container environments.
  - **(2024)** [==grafana.com: How to monitor Kubernetes clusters with the Prometheus Operator==](https://grafana.com/blog/how-to-monitor-kubernetes-clusters-with-the-prometheus-operator) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Comprehensive configuration guide for deploying and managing the Prometheus Operator on Kubernetes. Demonstrates configuring ServiceMonitor and PodMonitor custom resources to automate collection of dynamic microservice targets.
### Grafana

  - **(2024)** [**grafana.com: A beginner's guide to Kubernetes application monitoring**](https://grafana.com/blog/a-beginners-guide-to-kubernetes-application-monitoring) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Highly accessible guide to setting up application-level observability within Kubernetes. Covers instrumenting code with client libraries, configuring target discovery, and mapping RED (Rate, Errors, Duration) metrics.
  - **(2024)** [**grafana.com: How to optimize resource utilization with Kubernetes Monitoring for Grafana Cloud 🌟**](https://grafana.com/blog/how-to-optimize-resource-utilization-with-kubernetes-monitoring-for-grafana-cloud) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Explores automated resource optimization strategies through Grafana Cloud monitoring. Uses cluster CPU and Memory utilization analytics to identify over-provisioned namespaces, enabling significant cost reduction in microservice architectures.
  - **(2024)** [**grafana.com: Introducing Kubernetes Monitoring in Grafana Cloud**](https://grafana.com/blog/introducing-kubernetes-monitoring-in-grafana-cloud) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — Introduces Grafana Cloud's integrated Kubernetes monitoring platform. Showcases automated cluster discovery, pre-configured dashboards, and seamless Prometheus/Grafana integration for instant visibility into infrastructure and workload health.
## Cloud Native

### Kubernetes

  - **(2026)** [**Building a Custom Metrics Exporter for Kubernetes**](https://kubernetes.io/blog/2026/07/14/custom-metrics-exporter-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[AUTOSCALING]</span> <span class='md-tag v2-tag-hidden' hidden>[METRICS]</span> <span class='md-tag v2-tag-hidden' hidden>[SRE]</span> — A comprehensive guide on designing and deploying a custom metrics exporter for Kubernetes. By bridging the gap between application-specific signals (e.g., queue length) and the Horizontal Pod Autoscaler (HPA), it enables business-aware elasticity. Highly recommended for SREs designing dynamic scaling topologies.
  - **(2026)** [**Kubernetes v1.37: Metrics API graduates to stable**](https://kubernetes.io/blog/2026/08/27/kubernetes-v1-37-metrics-api-ga) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[API]</span> <span class='md-tag md-tag--primary'>[AUTOSCALING]</span> <span class='md-tag v2-tag-hidden' hidden>[METRICS]</span> — Details the graduation of the `metrics.k8s.io` API to stable (v1) in Kubernetes v1.37. This solidifies the foundational API for HPA and resource consumption tracking, ensuring enterprise-grade backward compatibility. A critical milestone for operators relying on standardized telemetry for automated scaling logic.
### Observability (1)

  - **(2026)** [**Kubernetes v1.37: Native Histograms Graduates to Beta**](https://kubernetes.io/blog/2026/09/11/kubernetes-v1-37-native-histograms-beta) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[KUBERNETES]</span> <span class='md-tag v2-tag-hidden' hidden>[METRICS]</span> <span class='md-tag v2-tag-hidden' hidden>[MONITORING]</span> <span class='md-tag v2-tag-hidden' hidden>[OBSERVABILITY]</span> <span class='md-tag v2-tag-hidden' hidden>[PERFORMANCE]</span> <span class='md-tag v2-tag-hidden' hidden>[SRE]</span> — The graduation of Native Histograms (KEP-5808) to Beta in Kubernetes v1.37 marks a structural shift in cloud-native observability, natively addressing the cardinality crisis of classic Prometheus metrics. While initial curator insights highlight the default enablement of this feature, live MCP grounding confirms it introduces dynamic exponential bucketing that drives a ~10x reduction in time-series storage footprint. Architecturally, this dual-exposition mechanism allows 2026 platform teams to dramatically increase the resolution of critical control plane latencies—essential for high-frequency AI and GPU scheduler profiling—without breaking backward compatibility with existing PromQL alerts.
## Cloud Native Platforms

  - **(2026)** [==kube-prometheus==](https://github.com/prometheus-operator/kube-prometheus) <span class='md-tag md-tag--info'>⭐ 7.8k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-21'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The reference monitoring deployment for Kubernetes. Orchestrates the Prometheus Operator, Grafana, Alertmanager, and a collection of native exporters designed to monitor master control plane components.
  - **(2026)** [prometheus-community/kube-prometheus-stack 🌟🌟](https://artifacthub.io/packages/helm/prometheus-community/kube-prometheus-stack) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — The standard Helm chart package representing the Kubernetes Prometheus Operator stack. Streamlines deployment of custom resources like ServiceMonitors and PrometheusRules.
## Kubernetes (1)

### Monitoring (1)

  - **(2022)** [==blog.devops.dev: Prometheus metrics within Kubernetes — an aerial view | Joseph Esrig==](https://blog.devops.dev/prometheus-metrics-within-kubernetes-an-ariel-view-d1d3b7d75418) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — This architectural overview examines Prometheus metrics collection within Kubernetes clusters, covering ServiceMonitors, PodMonitors, and scraping topologies via the Prometheus Operator. It details how time-series data is ingested from microservice pods and infrastructure components for observability. The trade-off requires careful cardinality management to prevent metric storage bloat. It is a foundational reference for cloud-native monitoring and alerting stacks.
### Resource Management

  - **(2024)** [CPU Limits in Kubernetes: Deep Dive into Pod Throttling and Kernel Interactions](https://www.linkedin.com/pulse/cpu-limits-kubernetes-why-your-pod-idle-still-deep-dive-lazarev-k3m7f) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — An exceptionally detailed deep dive into kernel interactions, Linux control groups (cgroups), and the Completely Fair Scheduler (CFS) quota mechanism inside Kubernetes. It demystifies why pods experience severe throttling even when aggregate CPU metrics appear healthy, analyzing the impact of short-duration burst workloads. It provides essential mathematical formulas and kernel parameters to fine-tune pod limits safely.
## Site Reliability Engineering

  - **(2016)** [==Monitoring Distributed Systems - Google SRE Book==](https://sre.google/sre-book/monitoring-distributed-systems) 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — The foundational text establishing distributed systems monitoring fundamentals. Introduces the 'four golden signals' (latency, traffic, errors, and saturation) and addresses the core engineering trade-offs between white-box and black-box monitoring. Curator Insight: Seminal SRE literature defining core telemetry metrics. Live Grounding: Remains the architectural blueprint for modern production-grade telemetry frameworks globally.
## Dynamic Component Monitoring

### Telemetry Protocols

  - **(2024)** [**kube-state-metrics 🌟**](https://github.com/kubernetes/kube-state-metrics) <span class='md-tag md-tag--info'>⭐ 6.2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-05'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> — A vital system service that translates raw Kubernetes API server state data (e.g., deployments, pod counts, resource limits, cronjobs) into high-fidelity Prometheus metrics. Unlike cAdvisor, which captures resource usage, kube-state-metrics models cluster resource orchestration configurations.
### Cluster Monitoring

  - **(2022)** [kubermatic.com: The Complete Guide to Kubernetes Metrics](https://www.kubermatic.com/blog/the-complete-guide-to-kubernetes-metrics)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive technical breakdown dividing Kubernetes observability telemetry into node, container, API, and control plane layers. Evaluates core architectural tools such as cAdvisor, Metric-Server, and Prometheus while guiding readers on constructing unified dashboards.
  - **(2020)** [circonus.com: Guide to Kubernetes Monitoring: Part 1](https://www.circonus.com/2020/09/guide-to-kubernetes-monitoring-part-1)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Part one of a progressive handbook examining Kubernetes cluster metrics architecture. It contrasts internal metric aggregation via the Metrics API (used by horizontal pod autoscalers) with the comprehensive structural details scraped by Prometheus, detailing what data to collect and why.
### Cloud-native Observability

  - **(2022)** [youtube.com: Cloud Quick POCs - Kubernetes monitoring metrics using Grafana Cloud on AWS EKS | Observability | Grafana](https://www.youtube.com/watch?v=FVDHWPxK5nU) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/FVDHWPxK5nU' data-yt-raw='https://www.youtube.com/watch?v=FVDHWPxK5nU' data-yt-short='0' data-yt-title='youtube.com: Cloud Quick POCs - Kubernetes monitoring metrics using Grafana Cloud on AWS EKS | Observability | Grafana'>▶ Watch</button> <span class='md-tag md-tag--primary'>[🎓 OFFICIAL VIDEO]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A practical video walk-through demonstrating rapid prototyping of observability loops on AWS EKS using Grafana Cloud. Showcases agents configuration, telemetry ingestion endpoints, and deploying curated visual layouts with minimal local monitoring footprint.
## Introduction

  - **(2026)** [arabitnetwork.com: K8S – Enabling Auditing Logs | Step-by-Step](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — arabitnetwork.com: K8S – Enabling Auditing Logs | Step-by-Step: Curated technical resource in Kubernetes Monitoring.
  - [awstip.com: Monitoring Your EKS Cluster with the Power of Prometheus and Grafana through Helm](https://awstip.com/monitoring-your-eks-cluster-with-the-power-of-prometheus-and-grafana-through-helm-%EF%B8%8F-1e8dc1ad5620) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for awstip.com: Monitoring Your EKS Cluster with the Power of Prometheus and Grafana through Helm covering Introduction in Kubernetes Monitoring (awstip.com).
  - [faun.pub: Becoming DevOps — Observability](https://faun.pub/becoming-devops-observability-152b292c05b9) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for faun.pub: Becoming DevOps — Observability covering Introduction in Kubernetes Monitoring (faun.pub).
  - [itnext.io: How to tackle Kubernetes observability challenges with Pixie](https://itnext.io/how-to-tackle-kubernetes-observability-challenges-with-pixie-4c6414ca913) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: How to tackle Kubernetes observability challenges with Pixie covering Introduction in Kubernetes Monitoring (itnext.io).
  - [itnext.io: Kubernetes: monitoring with Prometheus — exporters, a Service Discovery, and its roles](https://itnext.io/kubernetes-monitoring-with-prometheus-exporters-a-service-discovery-and-its-roles-ce63752e5a1) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes: monitoring with Prometheus — exporters, a Service Discovery, and its roles covering Introduction in Kubernetes Monitoring (itnext.io).
  - [itnext.io: Monitoring Kubernetes Jobs](https://itnext.io/monitoring-kubernetes-jobs-8adc241a7b60) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Monitoring Kubernetes Jobs covering Introduction in Kubernetes Monitoring (itnext.io).
  - [Kubernetes Monitoring 101 — Core pipeline & Services Pipeline](https://levelup.gitconnected.com/kubernetes-monitoring-101-core-pipeline-services-pipeline-a34cd4cc9627) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for Kubernetes Monitoring 101 — Core pipeline & Services Pipeline covering Introduction in Kubernetes Monitoring (levelup.gitconnected.com).
  - [levelup.gitconnected.com: Installing & Exploring the Kube-Prometheus Project](https://levelup.gitconnected.com/installing-exploring-the-kube-prometheus-project-eef375d49f6b) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for levelup.gitconnected.com: Installing & Exploring the Kube-Prometheus Project covering Introduction in Kubernetes Monitoring (levelup.gitconnected.com).
  - [cncf.io: Avoiding Kubernetes cluster outages with synthetic monitoring](https://www.cncf.io/blog/2021/08/10/avoiding-kubernetes-cluster-outages-with-synthetic-monitoring)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Avoiding Kubernetes cluster outages with synthetic monitoring covering Introduction in Kubernetes Monitoring (cncf.io).
## Kubernetes Metrics

  - **(2026)** [NVIDIA DCGM Exporter 4.10.0](https://github.com/NVIDIA/dcgm-exporter/releases/tag/4.10.0) <span class='md-tag md-tag--info'>⭐ 2k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-01'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[NEOCLOUD]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Prometheus exporter release built on DCGM 4.8.0 with DRA ResourceSlice label refresh, mixed-GPU node profiling resilience, and offline configuration validation CLI commands.
  - **(2026)** [Beyond CPU Utilization: Using PSI to Diagnose Kubernetes Resource Contention](https://kubernetes.io/blog/2026/12/01/using-psi-to-diagnose-kubernetes-resource-contention) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Official Kubernetes Blog guide demonstrating how Linux Pressure Stall Information (PSI) metrics expose hidden CPU contention and CFS throttling in latency-sensitive workloads.
## Opentelemetry

  - **(2026)** [Lessons from production: Scaling OpenTelemetry and measuring eBPF overhead](https://www.cncf.io/blog/2026/12/02/lessons-from-production-scaling-opentelemetry-and-measuring-ebpf-overhead) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — STCLab SRE Team shares production fixes for OpenTelemetry Collector gateway counter skew and empirical CPU overhead benchmarks for Inspektor Gadget eBPF tracers feeding HolmesGPT.
  - **(2026)** [OpenTelemetry-Powered Distributed Tracing and Kubernetes Events in OpenChoreo](https://opentelemetry.io/blog/2026/openchoreo-tracing-and-k8s-events) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural deep dive on how OpenChoreo's hexagonal Observer plane uses OpenTelemetry Collector for distributed tracing and persistent, enriched Kubernetes events.
## Log Management and Diagnostics

### Log Aggregation

#### Fundamentals

  - **(2023)** [devopscube.com: Kubernetes Logging Tutorial For Beginners 🌟](https://devopscube.com/kubernetes-logging-tutorial)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — An introductory blueprint covering fundamental logging behaviors in containerized orchestration environments. Demystifies container log storage paths, standard troubleshooting CLI workflows with `kubectl logs`, and simple forwarding architectures.
  - **(2021)** [opensource.com: What you need to know about cluster logging in Kubernetes 🌟](https://opensource.com/article/21/11/cluster-logging-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains native Kubernetes logging mechanics, focusing on how logs are collected from standard output (stdout/stderr) streams and buffered on nodes. Analyzes community patterns for scraping and shipping these records to central analytical pipelines.
  - **(2021)** [papertrail.com: Quick and Easy Way to Implement Kubernetes Logging](https://www.papertrail.com/blog/quick-and-easy-way-to-implement-kubernetes-logging)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explores lightweight strategies to stream local container console logs directly to Papertrail's managed cloud-native logging endpoints, using minimal DaemonSet forwarders to speed up troubleshooting in development environments.
  - **(2020)** [digitalocean.com: How To Set Up an Elasticsearch, Fluentd and Kibana (EFK) Logging Stack on Kubernetes](https://www.digitalocean.com/community/tutorials/how-to-set-up-an-elasticsearch-fluentd-and-kibana-efk-logging-stack-on-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A classic, step-by-step tutorial on deploying the enterprise-grade EFK (Elasticsearch, Fluentd, Kibana) stack. Details how to orchestrate Fluentd as a DaemonSet to parse container logs, store them in a stateful Elasticsearch cluster, and build analysis dashboards in Kibana.
### Audit Logging

  - **(2022)** [tealfeed.com: Kubernetes Audit Logs: Who created or deleted a namespace?](https://tealfeed.com/kubernetes-audit-logs-created-deleted-namespace-ho5o3)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Practical, real-world forensic guide demonstrating how to parse API server audit event streams to discover user identity and administrative footprints behind resource creation and deletion events inside complex Kubernetes clusters.
  - **(2020)** [qlinh.com: Leveraging Kubernetes audit logs for threat detection](https://qlinh.com/infosec/2020/09/30/threat-detection-with-kubernetes-audit-logs.html) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Detailed security analysis explaining how to configure the Kubernetes API server audit logging policy to capture active cluster states. Provides techniques for piping log streams to SIEM systems to detect privilege escalation, unauthorized namespace actions, and suspicious API execution.
### Command Line Tools

  - **(2020)** [bul: Interactive TUI for Exploring Kubernetes Container Logs](https://github.com/ynqa/bul) <span class='md-tag md-tag--info'>⭐ 17</span> <span class='md-tag md-tag--info' title='Last GitHub push: 2024-05-23'>🕒 2024</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span> — An interactive Terminal User Interface (TUI) written in Go designed to query and stream local Kubernetes container logs. Live Grounding Note: Because development has remained inactive for years, it is considered legacy; modern engineers typically use tools like K9s or Stern in active production.
## Modern Observability and Service Mesh

### Network Performance

  - **(2023)** [rcarrata.com: Network Observability Deep Dive in Kubernetes with NetObserv Operator](https://rcarrata.github.io/observability/netobserv-1) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Provides an architectural deep dive into NetObserv Operator, a network observability solution leveraging eBPF to capture flow telemetry directly inside the Linux kernel. Solves container network performance tracking, bandwidth hotspots, and multi-tenant isolation issues without sidecars.
  - **(2022)** [blog.palark.com: Service communication monitoring in Kubernetes with NetFlow](https://palark.com/blog/kubernetes-services-interaction-monitoring-with-netflow) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Outlines technical patterns to capture and map container-to-container network interaction patterns using NetFlow/IPFIX protocols. It details how to leverage low-overhead agents to translate raw kernel TCP/UDP exchanges into structured microservices maps.
### Cluster Monitoring (1)

  - **(2021)** [blog.fourninecloud.com: Kubernetes monitoring — How to monitor using prometheus?](https://blog.fourninecloud.com/kubernetes-monitoring-how-to-monitor-using-prometheus-f2eff767f6bb)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A beginner-to-intermediate tutorial demonstrating how to install, configure, and operate a Prometheus instance on a Kubernetes cluster. Outlines basic service discovery configurations, exporter architectures, and Prometheus-operator customization patterns.
### Ebpf-based Telemetry

  - **(2022)** [newrelic.com: Pixie](https://newrelic.com/platform/kubernetes-pixie) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Highlights New Relic's platform integration of Pixie, the open-source eBPF observability tool. Explains how kernel-level tracing simplifies microservice communication tracking, HTTP/gRPC parsing, and resource utilization monitoring without code modifications.
### Reliability Engineering

  - **(2023)** [isovalent.com: What are the 4 Golden Signals for Monitoring Kubernetes?](https://isovalent.com/blog/post/what-are-the-4-golden-signals-for-monitoring-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[EBPF]</span> — Analyzes the implementation of Google's 'Four Golden Signals' within Kubernetes, highlighting how eBPF-powered tools like Cilium provide transparent application level metrics (latency, traffic, errors, saturation) without relying on traditional sidecar architectures.
### Resource Management (1)

  - **(2021)** [aws.amazon.com: Using Prometheus to Avoid Disasters with Kubernetes CPU Limits 🌟](https://aws.amazon.com/blogs/containers/using-prometheus-to-avoid-disasters-with-kubernetes-cpu-limits) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical deep dive into using Prometheus metric queries to track CFS (Completely Fair Scheduler) throttle time within AWS EKS. Demonstrates how micro-throttling hurts API tail-latencies and how to safely size resources to eliminate runtime CPU limit bottlenecks.
### Telemetry Protocols (1)

  - **(2023)** [opentelemetry.io: Creating a Kubernetes Cluster with Runtime Observability](https://opentelemetry.io/blog/2023/k8s-runtime-observability) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Detailed technical blueprint for configuring modern OpenTelemetry collectors and instrumentation operators directly within a cluster. Demonstrates standard practices for unifying tracing, logs, and metrics pipelines into a scalable, open-source standard observability ecosystem.
## ECK Elastic Cloud On Kubernetes

  - **(2026)** [elastic.co: How to configure Elastic Cloud on Kubernetes with SAML and hot-warm-cold architecture](https://www.elastic.co/blog/how-to-configure-elastic-cloud-on-kubernetes-with-saml-and-hot-warm-cold-architecture) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Elastic Cloud on Kubernetes (ECK) is an easy way to get the Elastic Stack up and running on top of Kubernetes. That’s because ECK automates the deployment, provisioning, management, and setup of Elasticsearch, Kibana, Beats, and more.
## Runtime AI Inventory And Validation

  - **(2026)** [Validating GPU Platforms with Runtime AI Inventory via the NVIDIA DSX AI Factory](https://developer.nvidia.com/blog/validating-gpu-platforms-with-runtime-ai-inventory-via-the-nvidia-dsx-ai-factory) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — Integrates NVIDIA AI Cluster Runtime (AICR) with Google's open-source k8s-aibom to generate CycloneDX 1.6 runtime AI inventories for GPU-accelerated Kubernetes clusters.
## Kubernetes Logging

  - [blog.amhaish.com: Observing the K8 cluster using ELK stack](https://blog.amhaish.com/observing-the-k8-cluster-using-elk-stack-7d4264fdb0e3) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.amhaish.com: Observing the K8 cluster using ELK stack covering Kubernetes Logging in Kubernetes Monitoring (blog.amhaish.com).
  - [blog.devops.dev: Importance of Logging In Kubernetes, Intro to Grafana Loki & deploying with helm-charts](https://blog.devops.dev/importance-of-logging-in-kubernetes-and-intro-to-grafana-loki-f8dc6f736e6) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for blog.devops.dev: Importance of Logging In Kubernetes, Intro to Grafana Loki & deploying with helm-charts covering Kubernetes Logging in Kubernetes Monitoring (blog.devops.dev).
  - [itnext.io: Kubernetes Logging in Production](https://itnext.io/kubernetes-logging-in-production-545ea88d9a4a) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Kubernetes Logging in Production covering Kubernetes Logging in Kubernetes Monitoring (itnext.io).
  - [signoz.io: Kubernetes Audit Logs - Best Practices And Configuration](https://signoz.io/blog/kubectl-logs-tail) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for signoz.io: Kubernetes Audit Logs - Best Practices And Configuration covering Kubernetes Logging in Kubernetes Monitoring (signoz.io).
  - [cncf.io: Logging in Kubernetes: EFK vs PLG Stack](https://www.cncf.io/blog/2020/07/27/logging-in-kubernetes-efk-vs-plg-stack)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for cncf.io: Logging in Kubernetes: EFK vs PLG Stack covering Kubernetes Logging in Kubernetes Monitoring (cncf.io).
## Practical Diagnostics

### Market Evaluations

#### Monitoring Toolchains

  - **(2023)** [8 Best Kubernetes monitoring tools; Paid & open-source](https://middleware.io/blog/kubernetes-monitoring/tools)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Compiles a curated comparison of eight high-performance paid and open-source monitoring platforms. Focuses on the trade-offs of using managed SaaS models versus self-hosted, cloud-native monitoring stacks with respect to total cost of ownership, alerting, and data retention.
  - **(2022)** [betterstack.com: 10 Best Kubernetes Monitoring Tools in 2022 🌟](https://betterstack.com/community/comparisons/kubernetes-monitoring-tools)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comparative market review of ten leading commercial and open-source Kubernetes monitoring suites. Evaluates architecture models, scaling properties, out-of-the-box features, and implementation overheads across modern toolchains like Prometheus, Datadog, Dynatrace, and Better Stack.
### Alert Engineering

  - **(2023)** [dev.to/mikeyglitz: Proactive Kubernetes Monitoring with Alerting](https://dev.to/mikeyglitz/proactive-kubernetes-monitoring-with-alerting-58en)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Offers actionable guidance on moving from reactive firefighting to proactive alerts in production. Instructs readers on designing Alertmanager routing keys, building non-flapping alert thresholds, and writing actionable runbooks attached to notifications.
### Cluster Monitoring (2)

  - **(2022)** [adamtheautomator.com: Utilizing Grafana & Prometheus Kubernetes Cluster Monitoring 🌟](https://adamtheautomator.com/prometheus-kubernetes)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A comprehensive technical walkthrough on manual and Helm-based deployments of Prometheus and Grafana. Details how to import community dashboards, configure custom scraping target paths, and orchestrate baseline alerts to streamline daily cluster operations.
### Command Line Tools (1)

  - **(2022)** [middlewareinventory.com: Get CPU and Memory Usage of NODES and PODS – Kubectl 🌟](https://www.middlewareinventory.com/blog/cpu-memory-usage-nodes-k8s)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A quick-reference guide focused on using native 'kubectl top' commands and JSONPath querying to extract direct, real-time node and pod resource usage statistics. Useful for rapid ad-hoc troubleshooting loops where formal Prometheus monitoring endpoints are inaccessible.
## Advanced Telemetry and Finops

### Cost Management

  - **(2023)** [loft.sh: Kubernetes Cost Monitoring with Prometheus & Grafana](https://www.vcluster.com/blog/kubernetes-cost-monitoring-with-prometheus-and-grafana)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Explains how to harness native Prometheus resource allocation metrics combined with community tools like Kubecost to model cluster spending. Provides strategies for isolating workloads, dividing costs by namespace or tenant, and building real-time cost transparency dashboards in multi-tenant environments.
### Log Aggregation (1)

  - **(2022)** [dev.to: Monitoring Kubernetes cluster logs and metrics using Grafana, Prometheus and Loki](https://dev.to/leroykayanda/kubernetes-monitoring-using-grafana-3dhc)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — A practical implementation guide to bootstrapping the PLG (Prometheus, Loki, Grafana) observability stack. Focuses on Promtail configuration for cluster log collection, metric ingestion via Prometheus, and crafting unified correlation panels inside Grafana.
### Troubleshooting Stacks

  - **(2022)** [anaisurl.com: Full Tutorial: Monitoring and Troubleshooting stack with Prometheus, Grafana, Loki and Komodor 🌟](https://anaisurl.com/full-tutorial-monitoring)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> — Guides readers through deploying a cohesive, modern cloud-native observability stack. Integrates Prometheus metric collections with Grafana dashboarding, Loki-based log aggregation, and Komodor's specialized Kubernetes troubleshooting platform to build rapid root-cause workflows.
## Cluster Telemetry Stacks

### Cluster Monitoring (3)

  - **(2022)** [sysdig.com: Monitoring Kubernetes in Production](https://www.sysdig.com/blog/monitoring-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A comprehensive production playbook for running observability systems inside highly available, scale-out Kubernetes environments. It addresses data scraping performance bottlenecks, long-term metric storage strategies (using Cortex/Thanos), and operational guidelines for sizing Prometheus resources to survive high-cardinality label spikes.
  - **(2021)** [thenewstack.io: 12 Critical Kubernetes Health Conditions You Need to Monitor](https://thenewstack.io/12-critical-kubernetes-health-conditions-you-need-to-monitor)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Synthesizes twelve key health metrics and warning events across the cluster runtime, pinpointing latent issues like Out-Of-Memory (OOM) kills, disk pressure, CrashLoopBackOffs, API latency degradation, and certificate expirations before they escalate into service outages.
### Control Plane Diagnostics

  - **(2021)** [sysdig.com: How to monitor Kubernetes control plane](https://www.sysdig.com/blog/monitor-kubernetes-control-plane) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — A highly technical guide detailing how to expose, scrap, and interpret diagnostic metrics from core Kubernetes control plane components, including etcd, kube-apiserver, kube-controller-manager, and kube-scheduler. Provides target Grafana layouts and alerting thresholds critical for cluster-wide health.
## Container Orchestration

  - **(2023)** [sysdig.com: Seven Kubernetes monitoring best practices every monitoring solution should enable](https://www.sysdig.com/blog/kubernetes-monitoring-best-practices)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Outlines seven core principles for establishing a reliable Kubernetes monitoring framework, highlighting metric aggregation, container life-cycle awareness, and Prometheus auto-discovery. Curator Insight: Essential practices for K8s monitoring. Live Grounding: Practical guidelines for scaling Prometheus and agent-based scrapers without experiencing massive ingestion bottlenecks.
## Infrastructure

  - **(2022)** [Sharing a NVIDIA GPU Between Pods in Kubernetes](https://www.cloudnativedeepdive.com/sharing-a-nvidia-gpu-between-pods-in-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span>  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — In-depth technical exploration of fractional GPU sharing techniques, including NVIDIA Multi-Instance GPU (MIG) and MPS, within Kubernetes clusters. Resolves major resource allocation bottlenecks to drive cost-effective machine learning workflows.
## Infrastructure As Code

  - **(2023)** [Setup Prometheus Using Helm Chart on Kubernetes](https://devopscube.com/setup-prometheus-helm-chart)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical guide on installing a production-ready Prometheus instance into Kubernetes using Helm. Explains configuring persistent storage claims, setting retention policies, and overriding default ingress objects.
## Kubernetes Storage

  - **(2021)** [portworx.com: How to backup and restore Elasticsearch on Kubernetes](https://portworx.com/blog/how-to-backup-and-restore-elasticsearch-on-kubernetes) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Curator Insight explores distributed database safety. Live Grounding demonstrates how to snapshot stateful Elasticsearch clusters running inside Kubernetes without causing data loss or node downtime. A concrete manual for database administrators.
## Monitoring Certificates Expiration

  - [itnext.io: Monitoring Certificates Expiration in Kubernetes with X.509 Exporter](https://itnext.io/monitoring-certificates-expiration-in-kubernetes-with-x-509-exporter-8030b69f611d) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span> — Technical documentation and implementation reference for itnext.io: Monitoring Certificates Expiration in Kubernetes with X.509 Exporter covering Monitoring Certificates Expiration in Kubernetes Monitoring (itnext.io).

---
💡 **Explore Related:** [Docker](./docker.md) | [Container Managers](./container-managers.md) | [Serverless](./serverless.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [MLOps](./mlops.md)

