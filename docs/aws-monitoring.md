# AWS Monitoring and Logging

1. [Introduction](#introduction)
2. [Metrics](#metrics)
3. [AWS Cloudwatch](#aws-cloudwatch)
4. [AWS Cloud Map and HealthChecks](#aws-cloud-map-and-healthchecks)
5. [AWS Managed Services for Prometheus and Grafana](#aws-managed-services-for-prometheus-and-grafana)
6. [AWS and Splunk](#aws-and-splunk)

## Introduction

- [github: Steps I used to install Nagios in the cloud](https://github.com/andrewpuch/nagios_setup)
- [github: ElectricEye](https://github.com/jonrau1/ElectricEye/blob/master/README.md) is a set of Python scripts (affectionately called Auditors) that continuously monitor your AWS infrastructure looking for configurations related to confidentiality, integrity and availability that do not align with AWS best practices.
- [medium: AWS Account Security Monitoring](https://medium.com/swlh/aws-account-security-monitoring-d7ca129d52ac)
- [==elastic.co: Elastic and AWS: Accelerating the cloud migration journey==](https://www.elastic.co/blog/elastic-and-aws-accelerate-your-cloud-migration-journey)
- [How to use AWS Config and CloudTrail to find who made changes to a resource](https://aws.amazon.com/blogs/mt/how-to-use-aws-config-and-cloudtrail-to-find-who-made-changes-to-a-resource)
- [kevintuei.medium.com: A Deep Dive into Logs and Metrics for AWS Observability — One Observability Workshop](https://kevintuei.medium.com/a-deep-dive-into-logs-and-metrics-for-aws-observability-one-observability-workshop-14c162932174)

## Metrics

- [logz.io: What are AWS EC2 Instances? A Tutorial for EC2 Metrics Shipping with Logz.io](https://logz.io/blog/aws-ec2-metrics)
- [logz.io: A Guide to Monitoring AWS Lambda Metrics with Prometheus & Logz.io](https://logz.io/blog/aws-lambda-metrics-monitoring-guide)
  - **(2026)** [VictoriaMetrics v1.157.0](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.157.0) 🌟 - Feature release adding selective stream aggregation hot-reloads, CPU throttling metrics, vmagent persistent queue path controls, and resumable vmctl migrations.
  - **(2026)** [VictoriaMetrics Cluster v1.157.0-cluster](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.157.0-cluster) 🌟 - Distributed cluster edition of VictoriaMetrics v1.157.0 providing decoupled vminsert, vmselect, and vmstorage microservices.
  - **(2026)** [VictoriaMetrics v1.156.0](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.156.0) 🌟 - Release introducing native -healthcheck CLI probes, cgroup host/quota telemetry, keyless -eula Enterprise activation, and vmauth security hardening.
  - **(2026)** [VictoriaMetrics Cluster v1.156.0-cluster](https://github.com/VictoriaMetrics/VictoriaMetrics/releases/tag/v1.156.0-cluster) 🌟 - Cluster edition of VictoriaMetrics v1.156.0 delivering distroless healthcheck flags, cgroup observability, and vmauth token protection for multi-tenant deployments.

## AWS Cloudwatch

- [Amazon CloudWatch now monitors Prometheus metrics from Container environments](https://aws.amazon.com/about-aws/whats-new/2020/09/amazon-cloudwatch-monitors-prometheus-metrics-container-environments)
- [Amazon CloudWatch Dashboards now supports sharing](https://aws.amazon.com/about-aws/whats-new/2020/09/amazon-cloudwatch-dashboards-supports-sharing)
- [How BT uses Amazon CloudWatch to monitor millions of devices](https://aws.amazon.com/blogs/mt/how-bt-uses-amazon-cloudwatch-to-monitor-millions-of-devices)
- [Extending and exploring alarm history in Amazon CloudWatch – part 2](https://aws.amazon.com/blogs/mt/extending-and-exploring-alarm-history-in-amazon-cloudwatch-part-2)
- [dzone: Optimize AWS Costs With CloudWatch's Advanced Metrics, Dashboards, and Alerts](https://dzone.com/articles/optimize-aws-costs-with-cloudwatchs-advanced-metri) leveraging advanced dashboarding with Amazon CloudWatch to efficiently manage and analyze AWS costs.
  - **(2026)** [Now on Amazon CloudWatch Omni: collaborative AI-powered observability for your applications](https://aws.amazon.com/blogs/aws/introducing-amazon-cloudwatch-omni-collaborative-ai-powered-observability-for-your-applications) 🌟 - AWS introduces CloudWatch Omni, a collaborative AI-powered observability platform.
  - **(2026)** [Introducing Amazon CloudWatch Omni: AI-powered observability for generative AI and agentic workloads](https://aws.amazon.com/blogs/aws/introducing-amazon-cloudwatch-omni-ai-powered-observability-for-generative-ai-and-agentic-workloads) 🌟 - AWS announces Amazon CloudWatch Omni, bringing AI-powered observability tailored for GenAI and agentic workflows.

## AWS Cloud Map and HealthChecks

- [Custom Health Check: HealthCheckCustomConfig](https://docs.aws.amazon.com/cloud-map/latest/api/API_HealthCheckCustomConfig.html) Cloud Map will eventually mark the instance as unhealthy if it doesn't receive the health status in 30 seconds. Custom health checks are implemented as regular Route53 healthchecks that check S3 bucket keys (note http access instead of https).

## AWS Managed Services for Prometheus and Grafana

- [Amazon Managed Service for Prometheus](https://aws.amazon.com/prometheus) Highly available, secure, and managed monitoring for your containers
    - [medium.com: Up and running with Amazon Managed Service for Prometheus](https://medium.com/devops-techable/up-and-running-with-amazon-managed-service-for-prometheus-6fd12e56bff6)
- [Amazon Managed Service for Grafana](https://aws.amazon.com/grafana) Powerful, interactive data visualizations for builders, operators, and business leaders
- [infoq.com: AWS Introduces Amazon Managed Service for Grafana and Amazon Managed Service for Prometheus](https://www.infoq.com/news/2021/01/aws-grafana-prometheus)

## AWS and Splunk

- [blogs.splunk.com: AWS Agility + Splunk Visibility = Customer Success](https://blogs.splunk.com/2016/06/22/aws-video)

## Service Topology and Dependency Mapping
  - **(2026)** [From Silos to Service Topology: Why Netflix Built a Real-Time Service Map](https://netflixtechblog.com/from-silos-to-service-topology-why-netflix-built-a-real-time-service-map-0165ba13a7bc?gi=82dbd1ef7444&source=rss----2615bd06b42e---4) 🌟 - Netflix details the architecture of Service Topology, a system that combines eBPF, IPC metrics, and distributed tracing to construct a real-time microservice dependency graph.

  - **(2026)** [Introducing Radar Researcher: An AI tool for exploring Internet data in plain language](https://blog.cloudflare.com/introducing-radar-researcher) 🌟 - Cloudflare Radar Researcher is a new AI-powered tool that lets you explore global Internet trends and traffic data using plain language.

  - **(2026)** [Is your domain using post-quantum encryption? Now you can see for yourself](https://blog.cloudflare.com/post-quantum-visibility) 🌟 - Cloudflare has integrated post-quantum (PQ) cryptography visibility into its HTTP Traffic Analytics and Log Explorer.
  - **(2026)** [Ontology-Driven Observability: Building an End-to-End Knowledge Graph at Netflix Scale](https://netflixtechblog.com/ontology-driven-observability-building-an-end-to-end-knowledge-graph-at-netflix-scale-421392cf5adf?source=rss----2615bd06b42e---4) 🌟 - Netflix outlines the Unified Data Architecture (UDA), a knowledge graph enabling specialized AI agents to reason across distributed systems.

## Error Tracking and Performance Monitoring
  - **(2026)** [Sentry](https://github.com/getsentry/sentry) 🌟 - Developer-first error tracking and performance monitoring.

## OpenTelemetry
  - **(2026)** [Deprecating the Collector Batch Processor](https://opentelemetry.io/blog/2026/collector-batching-migration) 🌟 - Architectural migration guide detailing the deprecation of the OpenTelemetry Collector batch processor in favor of exporter-level sending_queue batching and the queue_batch processor.
  - **(2026)** [When Missing Telemetry Is the Signal](https://opentelemetry.io/blog/2026/when-missing-telemetry-is-the-signal) 🌟 - Architectural patterns for detecting silent telemetry pipeline failures versus genuine low-traffic intervals using synthetic probes and cross-stage OpenTelemetry metric reconciliation.
  - **(2026)** [Only include resource detectors you need by building your own Collector](https://opentelemetry.io/blog/2026/collector-with-less-dependencies) 🌟 - Guide to minimizing OpenTelemetry Collector binary size, Go module dependencies, and CVE attack surface via ocb v0.163.1+ resource detector filtering.
  - **(2026)** [Announcing the OpenTelemetry JavaScript SDK 3.0](https://opentelemetry.io/blog/2026/otel-js-sdk-3-0) 🌟 - Release overview of OpenTelemetry JS SDK 3.0 and API 1.10.0 featuring stable Logs, Node.js >=22.15.0 support, dual ESM/CJS exports, and OTEP 4485 complex attributes.
  - **(2026)** [Keycloak's observability journey: a guide for project maintainers](https://opentelemetry.io/blog/2026/devex-keycloak) 🌟 - DevEx SIG case study examining how Keycloak maintainers integrated native, batteries-included OpenTelemetry tracing and telemetry into a CNCF IAM platform.
  - **(2026)** [OpenTelemetry Collector Core v0.166.0](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/v0.166.0) 🌟 - Core v0.166.0 release of the OpenTelemetry Collector adding gRPC pick_first address shuffling, FIPS 140-3 startup diagnostics, OTLP UTF-8 sanitization, and profile scraping telemetry.
  - **(2026)** [OpenTelemetry Collector Service Module (service/v0.166.0)](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/service%2Fv0.166.0) 🌟 - The core Go `service` module release for OpenTelemetry Collector v0.166.0, managing pipeline assembly, lifecycle execution, and FIPS 140-3 runtime startup logging.
  - **(2026)** [OpenTelemetry Collector scraper v0.166.0](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/scraper%2Fv0.166.0) 🌟 - Core Go `scraper` module release providing foundational pull-based metric and log scraping abstractions for OpenTelemetry Collector receivers.
  - **(2026)** [OpenTelemetry Collector scraper/scraperhelper v0.166.0](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/scraper%2Fscraperhelper%2Fv0.166.0) 🌟 - Go helper module providing `ControllerConfig`, periodic scheduling loops, and internal observability wrappers for Collector scrapers.
  - **(2026)** [OpenTelemetry Collector receiver/xreceiver v0.166.0](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/receiver%2Fxreceiver%2Fv0.166.0) 🌟 - Experimental Go receiver module release v0.166.0 for the OpenTelemetry Collector, aligned with Core v1.72.0/v0.166.0.
  - **(2026)** [OpenTelemetry Collector v0.165.0](https://github.com/open-telemetry/opentelemetry-collector/releases/tag/v0.165.0) 🌟 - OpenTelemetry Collector core release v0.165.0 (paired with core v1.71.0), removing deprecated HTTP keep-alive configuration fields in pkg/confighttp and advancing OTLP pipeline components.

## Observability Dashboards
  - **(2026)** [Perses v0.55.1 Release](https://github.com/perses/perses/releases/tag/v0.55.1) 🌟 - Security and maintenance patch release for the CNCF Perses open-source observability dashboard platform, enforcing link URL scheme allowlists and updating Go 1.27.3 and OpenTelemetry dependencies.

  - **(2026)** [Connecting Energy Use to Scientific Output with Science per Joule](https://developer.nvidia.com/blog/connecting-energy-use-to-scientific-output-with-science-per-joule) 🌟 - Methodology and NVIDIA DCGM telemetry analysis measuring domain-specific scientific work per joule across HGX H100 and GB200 NVL72 clusters.
