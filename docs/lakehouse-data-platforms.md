# Cloud Data Platforms and Open Lakehouse: Architecture, Engines and IaC

Curated, live-verified pillar for **Cloud Data Platforms and Open Lakehouse architectures** — bridging **DevOps, SRE, Kubernetes, Platform Engineering, Infrastructure as Code (Terraform/OpenTofu), FinOps, and Agentic AI (RAG and MCP)**. Covers open table formats (`Apache Iceberg`, `Delta Lake`, `Apache Hudi`), open catalogs (`Unity Catalog`, `Apache Polaris`), managed SaaS lakehouses (`Databricks`, `Snowflake`, `Microsoft Fabric`, `BigQuery`, `Redshift/S3 Tables`), and Kubernetes/on-premises engines and orchestrators (`ClickHouse`, `Trino`, `StarRocks`, `Apache Doris`, `DuckDB`, `Kubeflow Spark Operator`, `Apache Airflow`, `Dagster`, `dbt`).

1. [Overview and End-to-End Architecture](#overview-and-end-to-end-architecture)
2. [1. Open Table Formats and Metadata Catalogs](#1-open-table-formats-and-metadata-catalogs)
3. [2. Managed Cloud Lakehouse and Warehouse Platforms](#2-managed-cloud-lakehouse-and-warehouse-platforms)
4. [3. Kubernetes and On-Premises Distributed OLAP Engines](#3-kubernetes-and-on-premises-distributed-olap-engines)
5. [4. Embedded Analytics Transformation and Data Orchestration](#4-embedded-analytics-transformation-and-data-orchestration)

## Overview and End-to-End Architecture

Modern analytical platforms decouple **cheap durable object storage** (`S3`, `ADLS Gen2`, `GCS`, or on-premises `MinIO`/`Ceph`) from **elastic stateless compute** (`Databricks`, `Snowflake`, `BigQuery`, `Trino`, `ClickHouse`, `Spark`) using open ACID table formats (`Apache Iceberg`, `Delta Lake`) and shared governance catalogs (`Unity Catalog`, `Apache Polaris`, `Horizon`). For Cloud Native and SRE teams, these platforms often represent the **#1 or #2 cloud bill**, require the exact same **VPC/VNet PrivateLink, CMK, SCIM, and Terraform Landing Zone guardrails** as Kubernetes, and provide the governed semantic/MCP layer that prevents enterprise AI agents from hallucinating KPIs.

```mermaid
flowchart LR
    OLTP["OLTP & CDC<br/>Postgres, Debezium, Kafka"] --> STORE["Object Storage<br/>S3, ADLS, GCS, MinIO"]
    STORE --> FMT["Open Table Format<br/>Iceberg, Delta, Hudi"]
    FMT --> CAT["Governance Catalog<br/>Unity, Polaris, Horizon"]
    CAT --> ENG["Elastic Compute<br/>Databricks, Snowflake,<br/>Trino, ClickHouse"]
    ENG --> OUT["Consumers<br/>dbt, BI, RAG, MCP Agents"]
```

<center markdown="1">

[![Cloud Data Platforms and Open Lakehouse Ecosystem Architecture by Nubenetes](images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg)](images/nubenetes_cloud_data_lakehouse_platforms_ecosystem.svg)

</center>

> **Dedicated Deep-Dive Hubs:** Explore **[Databricks and Lakehouse Platform](databricks.md)** (control vs. compute planes, Unity Catalog, Terraform/DABs, Mosaic AI) and **[Snowflake AI Data Cloud](snowflake.md)** (Virtual Warehouses, Iceberg, Snowpark Container Services managed Kubernetes, Cortex AI and credit FinOps).

## 1. Open Table Formats and Metadata Catalogs

- **(2026)** [Apache Iceberg Documentation](https://iceberg.apache.org/docs/latest/) 🌟 - Official specification and engine integration guide for Apache Iceberg, the de facto open table format enabling ACID transactions, hidden partitioning, safe schema evolution, and time travel directly over Parquet files in cloud or on-premises object storage. Essential for multi-engine portability across Snowflake, Databricks, Trino, BigQuery, Redshift, and Spark.
- **(2026)** [Apache Iceberg GitHub](https://github.com/apache/iceberg) 🌟 - Primary open-source repository (`Apache-2.0`) implementing the Iceberg table specification, Java/Python libraries, REST catalog client contracts, and connectors. Monitor releases for v3 format features including deletion vectors, variant types, and row lineage across analytical and AI workloads.
- **(2026)** [Delta Lake and UniForm Documentation](https://docs.delta.io/index.html) 🌟 - Official docs for Delta Lake, featuring transaction logs, Liquid Clustering, deletion vectors, and **Universal Format (UniForm)** for zero-copy Iceberg metadata projection from a single set of Parquet files. Core storage layer behind Databricks Lakehouse and Microsoft Fabric OneLake.
- **(2026)** [Apache Hudi GitHub](https://github.com/apache/hudi) 🌟 - Open-source lakehouse table format (`Apache-2.0`) engineered for high-frequency streaming upserts, record-level indexing, and Copy-on-Write / Merge-on-Read CDC ingestion directly from Kafka and transactional databases. Widely adopted in real-time fintech, ride-sharing, and event-driven architectures.
- **(2026)** [Unity Catalog Open Source](https://github.com/unitycatalog/unitycatalog) 🌟 - Open-source multimodal catalog (`Apache-2.0`) unifying governance, fine-grained access control, and discovery across relational tables (Delta, Iceberg), unstructured volumes, ML models, and AI tools/functions. Lets platform teams standardize open metadata governance across Databricks, Spark, Trino, and DuckDB.
- **(2026)** [Apache Polaris (Incubating)](https://github.com/apache/polaris) 🌟 - Open-source Apache Iceberg REST Catalog (`Apache-2.0`) enabling multi-engine interoperability with centralized RBAC, credential vending, and cross-cloud governance. Supported closely by Snowflake Open Catalog to eliminate single-engine lock-in over shared Iceberg datasets.

## 2. Managed Cloud Lakehouse and Warehouse Platforms

- **(2026)** [Databricks Documentation](https://docs.databricks.com/aws/en/) 🌟 - Official platform documentation covering the Data Intelligence Platform across AWS, Azure (first-party), and GCP, including Unity Catalog, Delta Lake, Photon, Lakeflow ETL, Serverless SQL Warehouses, Asset Bundles, and Mosaic AI. See the dedicated [Databricks hub](databricks.md) for IaC and FinOps blueprints.
- **(2026)** [Snowflake Key Concepts and Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts) 🌟 - Canonical reference for Snowflake's decoupled three-layer architecture (centralized columnar storage, isolated Virtual Warehouses, and Cloud Services layer), RBAC, zero-copy cloning, and Time Travel. See the dedicated [Snowflake hub](snowflake.md) for SPCS containers, Terraform, and Cortex AI.
- **(2026)** [Microsoft Fabric and OneLake Overview](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview) 🌟 - Official Microsoft Learn overview of Fabric SaaS unified analytics uniting OneLake (Delta/Iceberg shortcuts), Spark data engineering, SQL data warehousing, Real-Time Intelligence, Power BI Direct Lake, and Fabric IQ semantic ontologies under Azure/Entra governance.
- **(2026)** [Google BigQuery and BigLake Documentation](https://docs.cloud.google.com/bigquery/docs/introduction) 🌟 - Official documentation for Google Cloud's serverless, petabyte-scale data warehouse with BigLake multi-cloud Apache Iceberg support, slot-based autoscaling FinOps, and native Vertex AI / BigQuery ML integration requiring zero cluster infrastructure management.
- **(2026)** [Amazon Redshift Serverless Documentation](https://docs.aws.amazon.com/redshift/latest/mgmt/welcome.html) 🌟 - Official AWS guide to Redshift Provisioned and Serverless SQL analytics featuring tight IAM/VPC integration, Concurrency Scaling, Redshift Spectrum over S3/Glue, and zero-ETL pipelines from Amazon Aurora and DynamoDB.
- **(2026)** [Amazon S3 Tables (Managed Iceberg)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables.html) 🌟 - AWS documentation for S3 Table Buckets providing built-in Apache Iceberg storage with automated compaction, snapshot management, unreferenced file removal, and up to 3x faster query throughput across Athena, EMR, Spark, Redshift, and third-party Iceberg engines.

## 3. Kubernetes and On-Premises Distributed OLAP Engines

- **(2026)** [ClickHouse Real-Time OLAP](https://github.com/ClickHouse/ClickHouse) 🌟 - High-performance open-source columnar DBMS (`Apache-2.0`) delivering sub-second aggregations across billions of rows for real-time BI, observability (logs, metrics, OpenTelemetry traces), and security telemetry. Runs smoothly both on managed cloud and self-hosted on Kubernetes or bare-metal Linux.
- **(2026)** [ClickHouse Operator for Kubernetes](https://github.com/ClickHouse/clickhouse-operator) 🌟 - Production-grade Kubernetes Operator (`Apache-2.0`, maintained by Altinity) automating sharded/replicated ClickHouse cluster lifecycle, storage provisioning, rolling upgrades, Prometheus metrics, and ClickHouse Keeper coordination on AKS, EKS, GKE, OpenShift, or on-premises clusters.
- **(2026)** [Trino Federated SQL Engine](https://github.com/trinodb/trino) 🌟 - Distributed ANSI SQL query engine (`Apache-2.0`) that executes fast interactive analytics across Apache Iceberg, Delta Lake, PostgreSQL, Kafka, S3, and MinIO without copying data into a proprietary store. Gold-standard engine for sovereign, air-gapped, and hybrid Kubernetes lakehouses.
- **(2026)** [StarRocks MPP Lakehouse Engine](https://github.com/StarRocks/starrocks) 🌟 - Next-generation open-source MPP analytical database (`Apache-2.0`) combining ultra-fast vectorized queries over Iceberg/Hudi/Hive with real-time upserts and materialized views for high-concurrency customer-facing dashboards on Kubernetes.
- **(2026)** [Apache Doris Real-Time Analytical DB](https://github.com/apache/doris) 🌟 - Open-source MPP real-time data warehouse (`Apache-2.0`) uniting high-throughput stream ingestion, inverted full-text indexes, and federated lakehouse querying with straightforward MySQL-protocol compatibility and official Kubernetes Operator support.
- **(2026)** [Kubeflow Spark Operator for Kubernetes](https://github.com/kubeflow/spark-operator) 🌟 - Declarative Kubernetes operator (`Apache-2.0`) managing Apache Spark batch and streaming workloads via `SparkApplication` CRDs with full GitOps/Argo CD compatibility, dynamic executor scaling, and multi-tenant queue support on self-managed or cloud Kubernetes clusters.

## 4. Embedded Analytics Transformation and Data Orchestration

- **(2026)** [DuckDB In-Process Analytical SQL Engine](https://github.com/duckdb/duckdb) 🌟 - Fast, zero-dependency in-process OLAP SQL database (`MIT`) reading Parquet, Iceberg, Delta, CSV, and remote S3/GCS/HTTPS objects directly from laptops, CI runners, Lambda/Cloud Run functions, or sidecar containers—cutting warehouse credits dramatically for medium-scale datasets (`< 500 GB`).
- **(2026)** [dbt (Data Build Tool)](https://github.com/dbt-labs/dbt) 🌟 - Industry-standard SQL transformation framework bringing software engineering practices—Git version control, modular CTEs, automated schema/data-quality tests, documentation, and CI/CD pull-request checks—to Snowflake, Databricks, BigQuery, Redshift, Fabric, Trino, and DuckDB.
- **(2026)** [SQLMesh Data Transformation Framework](https://github.com/SQLMesh/sqlmesh) 🌟 - Modern open-source transformation engine (`Apache-2.0`) adding automatic column-level lineage, stateful incremental plans, zero-copy virtual data environments for PR previews, and transparent cost reduction compared to full table rebuilds in CI.
- **(2026)** [Dagster Asset-Centric Data Orchestrator](https://github.com/dagster-io/dagster) 🌟 - Declarative Python orchestrator (`Apache-2.0`) modeling pipelines as typed software-defined data assets with built-in lineage, partitions, freshness SLAs, Kubernetes run launchers, and native integrations for dbt, Databricks, Snowflake, Spark, and Iceberg.
- **(2026)** [Apache Airflow 3 Workflow and Data Orchestrator](https://github.com/apache/airflow) 🌟 - Industry-standard open-source workflow orchestrator (`Apache-2.0`) powering heterogeneous cross-system data and AI pipelines. Airflow 3.x introduces event-driven `@asset` scheduling, an isolated Task Execution API decoupling workers from direct Metadata DB access, `KubernetesExecutor` / `@task.kubernetes`, OpenLineage metadata emission, and 1,500+ providers spanning Databricks, Snowflake, Spark, dbt, AWS, Azure, and GCP.
- **(2026)** [Apache Airflow Official Kubernetes Helm Chart and 3.x Docs](https://airflow.apache.org/docs/helm-chart/stable/index.html) 🌟 - Official production Helm chart guide for running Apache Airflow on AKS, EKS, GKE, and Red Hat OpenShift (`restricted-v2` non-root SCC compatible), featuring `CeleryKubernetesExecutor` with KEDA autoscaling, GitSync/OCI DAG bundles, OIDC Workload Identity, and parity with managed cloud offerings (`AWS MWAA`, `Google Cloud Composer`, and `Microsoft Fabric Apache Airflow Jobs`).
- **(2026)** [dbt Slim CI and Lakehouse PR Continuous Integration Docs](https://docs.getdbt.com/docs/deploy/continuous-integration) 🌟 - Official dbt continuous integration guide implementing `state:modified+ --defer` Slim CI builds, ephemeral PR schemas or zero-copy clones, automated schema/data-quality tests, and production manifest comparison across GitHub Actions, Azure DevOps Pipelines, GitLab CI, and Jenkins.
- **(2026)** [OpenTofu Open-Source IaC Engine and Multi-CI/CD Docs](https://opentofu.org/docs/intro/) 🌟 - Official documentation for OpenTofu (`MPL-2.0`, Linux Foundation), the open-source drop-in alternative to Terraform offering native state and plan encryption, provider compatibility across Databricks/Snowflake/AWS/Azure/GCP, keyless OIDC execution in GitHub Actions, Azure DevOps, GitLab CI, and Jenkins, and Atlantis/Spacelift/Argo CD GitOps workflows.
