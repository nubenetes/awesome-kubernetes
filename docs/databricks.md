# Databricks and Lakehouse Platform: Unity Catalog, IaC, Kubernetes and Mosaic AI

Curated engineering hub for **Databricks** across **AWS, Azure Databricks (first-party), and GCP** — covering the **Control Plane vs. Classic/Serverless Compute Planes**, **Delta Lake and UniForm (Iceberg)**, **Unity Catalog governance and Ontology/MCP**, **2-Stage Terraform/OpenTofu and Asset Bundles (`DABs`)**, **Kubernetes OIDC integration**, **MLflow 3 and Mosaic AI**, and **DBU FinOps**.

1. [Overview and Reference Architecture](#overview-and-reference-architecture)
2. [1. Platform Architecture Azure First-Party Integration and Delta Engine](#1-platform-architecture-azure-first-party-integration-and-delta-engine)
3. [2. Unity Catalog Governance Lineage and Lakehouse Federation](#2-unity-catalog-governance-lineage-and-lakehouse-federation)
4. [3. Multi-IaC Terraform Bicep Pulumi Asset Bundles and CI/CD Pipelines](#3-multi-iac-terraform-bicep-pulumi-asset-bundles-and-cicd-pipelines)
5. [4. Mosaic AI MLflow and Agentic MCP Integration](#4-mosaic-ai-mlflow-and-agentic-mcp-integration)

## Overview and Reference Architecture

For **DevOps, SRE, and Cloud Architects**, Databricks operates as a **split-plane Lakehouse platform**: Databricks manages the **Control Plane** (UI, APIs, Unity Catalog metadata, Job orchestration, AI Gateway) while your raw **Parquet/Delta/Iceberg data stays inside your own cloud object storage** (`S3`, `ADLS Gen2`, `GCS`). Compute executes either in your private VPC/VNet subnets (**Classic Compute** with No Public IPs and PrivateLink) or on **Serverless Compute** for sub-10-second BI SQL Warehouses, Jobs, and AI Model Serving.

<center markdown="1">

[![Databricks Enterprise Reference Architecture — Control vs Compute Planes, Unity Catalog, Terraform DABs and Mosaic AI by Nubenetes](images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg)](images/nubenetes_databricks_lakehouse_architecture_iac_ai.svg)

</center>

> **Related Pillar Hubs:** Compare Databricks alongside Snowflake, Fabric, BigQuery, Redshift, ClickHouse, and Trino in **[Cloud Data Platforms and Open Lakehouse](lakehouse-data-platforms.md)**, or explore the managed-SaaS counterpart in **[Snowflake AI Data Cloud](snowflake.md)**.

## 1. Platform Architecture Azure First-Party Integration and Delta Engine

- **(2026)** [Azure Databricks First-Party Architecture](https://learn.microsoft.com/en-us/azure/databricks/introduction/) 🌟 - Official Microsoft Learn guide to Azure Databricks, deployed as a native first-party Azure Resource Manager service (`Microsoft.Databricks/workspaces`) with Microsoft Entra ID SSO/SCIM, VNet injection, Private Link, Unity Catalog over ADLS Gen2, and direct Power BI / Fabric interoperability.
- **(2026)** [Delta Lake GitHub Repository](https://github.com/delta-io/delta) 🌟 - Open-source ACID storage layer (`Apache-2.0`) powering Databricks Bronze/Silver/Gold Medallion tables with optimistic concurrency, deletion vectors, **Liquid Clustering** (replacing brittle manual partitioning and Z-ORDER), and Change Data Feed for incremental downstream processing.
- **(2026)** [Delta Lake UniForm Documentation](https://docs.delta.io/index.html) 🌟 - Official reference for **Delta Universal Format (UniForm)**, which automatically generates Apache Iceberg metadata alongside Delta logs over the exact same Parquet files so Snowflake, Trino, BigQuery, and DuckDB can read Databricks tables zero-copy without duplication.

## 2. Unity Catalog Governance Lineage and Lakehouse Federation

- **(2026)** [Databricks Unity Catalog Documentation](https://docs.databricks.com/aws/en/data-governance/unity-catalog/) 🌟 - Canonical guide to Databricks' three-level namespace (`catalog.schema.table`), centralized RBAC/ABAC, row/column masking, automated column-level lineage, audit logs, External Locations, Lakehouse Federation (querying Snowflake, PostgreSQL, BigQuery, SQL Server in place), and governed Unity Ontology / Metric Views for MCP AI agents.
- **(2026)** [Unity Catalog Open Source](https://github.com/unitycatalog/unitycatalog) 🌟 - Vendor-neutral open-source implementation (`Apache-2.0`) of the Unity Catalog REST API governing tables, unstructured files, functions, and ML/AI assets across multi-engine data platforms.

## 3. Multi-IaC Terraform Bicep Pulumi Asset Bundles and CI/CD Pipelines

- **(2026)** [Databricks Terraform Provider Documentation](https://registry.terraform.io/providers/databricks/databricks/latest/docs) 🌟 - Official Terraform and OpenTofu provider registry docs for automating workspaces, Unity Catalog metastores/catalogs/grants, cluster policies, Serverless SQL Warehouses, secret scopes, SCIM groups, and Budget Policies with zero Click-Ops.
- **(2026)** [Databricks Terraform Provider GitHub](https://github.com/databricks/terraform-provider-databricks) 🌟 - Source repository (`Apache-2.0`/official) for the Databricks Terraform provider featuring account-level vs. workspace-level authentication patterns, OIDC service principals, and upgrade guides for 2-stage Landing Zone deployments.
- **(2026)** [Databricks Asset Bundles (DABs) Documentation](https://docs.databricks.com/aws/en/dev-tools/bundles/) 🌟 - Official GitOps packaging standard (`databricks.yml`) for defining, validating, and deploying Lakeflow/Jobs pipelines, DLT workflows, SQL dashboards, Model Serving endpoints, and permissions across `dev`/`staging`/`prod` via GitHub Actions or Azure DevOps.
- **(2026)** [Databricks CLI Repository](https://github.com/databricks/cli) 🌟 - Unified Go-based CLI (`databricks bundle validate/deploy/run`) replacing legacy Python CLIs, built for CI/CD runners, OAuth M2M authentication, and interactive SRE diagnostics against workspaces and Unity Catalog.
- **(2026)** [Databricks Python SDK](https://github.com/databricks/databricks-sdk-py) 🌟 - Official strongly typed Python SDK (`Apache-2.0`) for automating workspace administration, job orchestration, cluster lifecycle, and custom platform engineering tooling with unified cloud authentication across AWS, Azure, and GCP.
- **(2026)** [Databricks Official CI/CD Pipelines Guide](https://docs.databricks.com/aws/en/dev-tools/ci-cd/) 🌟 - Official Databricks CI/CD documentation covering GitOps promotion of notebooks, DLT/Lakeflow pipelines, Jobs, SQL assets, and Mosaic AI models across `dev`/`staging`/`prod` using Databricks Asset Bundles (`DABs`), OAuth M2M/OIDC service principals, GitHub Actions, Azure DevOps Pipelines, GitLab CI, and Jenkins.
- **(2026)** [Azure Databricks Bicep and ARM Template Reference](https://learn.microsoft.com/en-us/azure/templates/microsoft.databricks/workspaces) 🌟 - Official Microsoft Learn schema reference for `Microsoft.Databricks/workspaces` powering Stage-1 Azure Landing Zone provisioning in Bicep, Azure Verified Modules (AVM), and ARM—configuring VNet injection, No Public IPs, Private Link, CMK encryption, and Entra ID RBAC ahead of Stage-2 Unity Catalog automation.
- **(2026)** [Pulumi Databricks Provider (Python, TypeScript, Go and .NET)](https://www.pulumi.com/registry/packages/databricks/) 🌟 - Official Pulumi registry documentation enabling platform and data engineering teams to define Databricks workspaces, Unity Catalog grants, clusters, SQL warehouses, and Asset Bundles directly in strongly typed Python, TypeScript, Go, or .NET with unit tests and CI/CD state locking.

## 4. Mosaic AI MLflow and Agentic MCP Integration

- **(2026)** [Databricks Machine Learning and Mosaic AI Docs](https://docs.databricks.com/aws/en/machine-learning) 🌟 - Official guide to Mosaic AI covering governed Model Serving, Vector Search (auto-synced to Delta tables inheriting Unity Catalog ACLs), AI Gateway rate limiting/guardrails, Agent Framework evaluations, and Managed MCP Server endpoints for enterprise AI agents.
- **(2026)** [MLflow 3 Open-Source AI and LLM Platform](https://github.com/mlflow/mlflow) 🌟 - Leading open-source ML and GenAI lifecycle platform (`Apache-2.0`) created at Databricks and deeply integrated with Unity Catalog, providing experiment tracking, OpenTelemetry-compatible GenAI tracing, prompt registries, LLM evaluation harnesses, and container-ready model packaging for Kubernetes/AKS/EKS.
