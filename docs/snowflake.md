# Snowflake AI Data Cloud: Virtual Warehouses, Iceberg, Containers, IaC and Cortex AI

Curated engineering hub for the **Snowflake AI Data Cloud** across **AWS, Azure, and GCP** — covering the **3-layer decoupled SaaS architecture**, **native Apache Iceberg tables and Apache Polaris**, **Snowpark Container Services (`SPCS`) managed Kubernetes runtime**, **Terraform/OpenTofu, `snow` CLI and declarative schema GitOps**, **Cortex AI and Managed MCP Servers**, and **credit FinOps guardrails**.

1. [Overview and Reference Architecture](#overview-and-reference-architecture)
2. [1. Multi-Cluster Shared-Data Architecture and Open Iceberg Tables](#1-multi-cluster-shared-data-architecture-and-open-iceberg-tables)
3. [2. Snowpark Container Services Managed Kubernetes Runtime](#2-snowpark-container-services-managed-kubernetes-runtime)
4. [3. Multi-IaC Terraform Pulumi CLI and Multi-CI/CD Schema GitOps](#3-multi-iac-terraform-pulumi-cli-and-multi-cicd-schema-gitops)
5. [4. Cortex AI Semantic Models and Managed MCP Agents](#4-cortex-ai-semantic-models-and-managed-mcp-agents)

## Overview and Reference Architecture

For **DevOps, SRE, and Kubernetes Engineers**, Snowflake eliminates VM patching, networking subnets, and cluster tuning by exposing a **pure SaaS three-layer architecture**: centralized compressed storage (native micro-partitions or open **Apache Iceberg** in your bucket), isolated elastic **Virtual Warehouses** (`XS`–`6XL`) that scale up or suspend independently in seconds, and an always-on **Cloud Services and Horizon Catalog** brain. With **Snowpark Container Services (`SPCS`)**, teams can even deploy standard OCI Docker containers and GPU services inside Snowflake's managed Kubernetes runtime right next to governed enterprise data.

<center markdown="1">

[![Snowflake AI Data Cloud Reference Architecture — 3-Layer Warehouses, Iceberg, SPCS Managed Kubernetes, Cortex AI and FinOps by Nubenetes](images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg)](images/nubenetes_snowflake_architecture_spcs_iac_cortex.svg)

</center>

> **Related Pillar Hubs:** Compare Snowflake alongside Databricks, Fabric, BigQuery, Redshift, ClickHouse, and Trino in **[Cloud Data Platforms and Open Lakehouse](lakehouse-data-platforms.md)**, or explore the Spark/ML-first counterpart in **[Databricks and Lakehouse Platform](databricks.md)**.

## 1. Multi-Cluster Shared-Data Architecture and Open Iceberg Tables

- **(2026)** [Snowflake Key Concepts and Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts) 🌟 - Official architectural overview explaining Snowflake's separation of storage, isolated multi-cluster Virtual Warehouses, and Cloud Services, plus foundational primitives including Zero-Copy Cloning, Time Travel, Fail-Safe, and cross-cloud Snowgrid replication.
- **(2026)** [Snowflake Native Apache Iceberg Tables](https://docs.snowflake.com/en/user-guide/tables-iceberg) 🌟 - Official guide to storing Parquet data and Iceberg metadata inside customer-owned AWS S3, Azure ADLS Gen2, or Google Cloud Storage buckets while retaining Snowflake performance, governance, and bi-directional interoperability with Databricks, Trino, Spark, and DuckDB.
- **(2026)** [Apache Polaris Documentation](https://polaris.apache.org/) 🌟 - Official docs for Apache Polaris, the open-source Iceberg REST Catalog donated by Snowflake to standardize cross-engine table discovery, RBAC, and short-lived credential vending across Snowflake Open Catalog, Spark, Trino, Flink, and PyIceberg.
- **(2026)** [Apache Polaris GitHub Repository](https://github.com/apache/polaris) 🌟 - Open-source source repository (`Apache-2.0`) for deploying self-hosted Polaris Iceberg catalogs on Kubernetes or public cloud, unlocking zero-lock-in lakehouse governance for hybrid and sovereign architectures.

## 2. Snowpark Container Services Managed Kubernetes Runtime

- **(2026)** [Snowpark Container Services (SPCS) Overview](https://docs.snowflake.com/en/developer-guide/snowpark-container-services/overview) 🌟 - Official guide to Snowflake's fully managed Kubernetes container runtime enabling teams to push standard OCI Docker images into a governed registry and run FastAPI backends, Ray/ML training jobs, vLLM inference, and AI agents on CPU or NVIDIA GPU compute pools directly beside enterprise data with default-deny egress.

## 3. Multi-IaC Terraform Pulumi CLI and Multi-CI/CD Schema GitOps

- **(2026)** [Snowflake Terraform Provider Documentation](https://registry.terraform.io/providers/snowflakedb/snowflake/latest/docs) 🌟 - Official Terraform and OpenTofu provider registry docs for managing databases, schemas, Virtual Warehouses (`AUTO_SUSPEND`, multi-cluster limits), Resource Monitors, functional RBAC roles, network policies, masking policies, and service users via GitOps.
- **(2026)** [Snowflake Terraform Provider GitHub](https://github.com/snowflakedb/terraform-provider-snowflake) 🌟 - Official repository (`Apache-2.0`) containing provider source code, v1/v2 resource migration guides, key-pair/OIDC Workload Identity authentication setups, and Terraform best practices for separating platform RBAC from schema objects.
- **(2026)** [Snowflake CLI (`snow`) Repository](https://github.com/snowflakedb/snowflake-cli) 🌟 - Official open-source CLI (`Apache-2.0`) replacing legacy SnowSQL for developer and CI/CD workflows—managing SPCS container builds/deploys, Snowflake Native Apps, Snowpark Python functions, Streamlit in Snowflake, and declarative Git deployments.
- **(2026)** [Schemachange Database Change Management](https://github.com/Snowflake-Labs/schemachange) 🌟 - Lightweight Python-based Database DevOps tool (`Apache-2.0`) implementing versioned and repeatable SQL migrations (`V1.1__*.sql`, `R__*.sql`) with Jinja templating for Snowflake CI/CD pipelines alongside Liquibase and Flyway.
- **(2026)** [dbt Documentation for Snowflake](https://docs.getdbt.com/) 🌟 - Authoritative reference for implementing modular SQL analytics models, automated data-quality tests, CI slim-builds, and semantic documentation on top of Snowflake Virtual Warehouses and Dynamic Tables.
- **(2026)** [Snowflake Native Git Integration and Declarative CI/CD](https://docs.snowflake.com/en/developer-guide/git/git-overview) 🌟 - Official guide to connecting GitHub, Azure DevOps, GitLab, and Bitbucket repositories directly inside Snowflake to version SQL, Python, Streamlit, and SPCS specs, execute declarative scripts via `EXECUTE IMMEDIATE FROM`, and coordinate PR/release promotions across environments.
- **(2026)** [Snowflake CLI (`snow`) CI/CD, Git and SPCS Automation Guide](https://docs.snowflake.com/en/developer-guide/snowflake-cli/index) 🌟 - Official documentation for the `snow` CLI covering headless CI/CD authentication (RSA key-pair/OIDC), SPCS container image builds and service deployments, Snowflake Native Apps, Snowpark functions, and automated Zero-Copy Clone PR previews.
- **(2026)** [Pulumi Snowflake Provider (Python, TypeScript, Go and .NET)](https://www.pulumi.com/registry/packages/snowflake/) 🌟 - Official Pulumi registry documentation for managing Snowflake databases, Virtual Warehouses, Resource Monitors, masking policies, and functional RBAC roles in Python, TypeScript, Go, or .NET with automated PR previews and policy-as-code checks.

## 4. Cortex AI Semantic Models and Managed MCP Agents

- **(2026)** [Snowflake Cortex AISQL Search and Analyst](https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql) 🌟 - Official guide to Snowflake's serverless in-platform GenAI suite covering SQL-native LLM inference (`AISQL`), hybrid vector/keyword RAG (`Cortex Search`), verified YAML semantic models for accurate Text-to-SQL (`Cortex Analyst`), and RBAC-scoped `Cortex Agents`.
- **(2026)** [Snowflake Labs MCP Server](https://github.com/Snowflake-Labs/mcp) 🌟 - Official open-source Model Context Protocol (MCP) server (`Apache-2.0`) exposing Snowflake Cortex Search, Cortex Analyst semantic models, and governed SQL execution to external AI agents (Claude, Microsoft Foundry, custom apps) under strict least-privilege RBAC and audit logging.
