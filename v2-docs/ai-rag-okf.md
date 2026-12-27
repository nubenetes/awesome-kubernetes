---
type: curation-hub
okf_version: "0.3"
name: "AI Knowledge and Retrieval: RAG, OKF, GraphRAG and Agent Memory"
dimension: "AI"
resource_count: 63
fresh_2025_2026_count: 63
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/ai-rag-okf.md"
description: "Top AI RAG & OKF resources for 2026, AI-ranked: Ragas v0.4.4, Rethink Reranking and more — curated Cloud Native tools, guides and references."
search:
  boost: 2
---
# AI Knowledge and Retrieval: RAG, OKF, GraphRAG and Agent Memory

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=AI" title="Explore all AI categories">AI</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>63</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>63</strong> Fresh (2025–2026)</a><a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a><a class="v2-intel-chip v2-intel-chip--bp" href="#architectural-blueprint-permission-aware-enterprise-rag-foundry-iq">📐 3 Blueprints ↓</a><a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 63 Links ↓</a><a class="v2-intel-v1" href="/v1/ai-rag-okf/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
<div class="v2-cat-intel__media">🎥 <strong>Companion Masterclasses:</strong> <a href="https://www.youtube.com/playlist?list=PLb6TCKk2t0DE">2026 AI Knowledge Stack: RAG &amp; OKF</a> · <a href="https://www.youtube.com/playlist?list=PLE9XanQNEMZs">AI Graph Architecture &amp; GraphRAG</a> · <a href="https://www.youtube.com/playlist?list=PLIHPlQVunY48">Microsoft Foundry Architecture</a> · <a class="v2-intel-media__all" href="/videos/">Video Hub →</a></div>
</div>

!!! abstract "Deep-Dive Topic Pages"
    [Open-Source Agentic AI Stack](agentic-ai-stack.md) · [Enterprise AI Platforms](enterprise-ai-platforms.md) · [AI Agents & MCP](ai-agents-mcp.md) · [Core AI & LLMs](ai.md) · [MLOps & GPU Scheduling](mlops.md) · [AI Courses & E-Learning](elearning.md) · [Databases](databases.md) · [Cloud Data Platforms & Open Lakehouse](lakehouse-data-platforms.md)

## Architectural Blueprint: Permission-Aware Enterprise RAG (Foundry IQ)

!!! info "Zero-Trust Retrieval: Enforce Access Control at Query Time, Not in the Prompt"
    The single hardest failure mode in enterprise RAG is **over-privileged retrieval**—using a shared "all-seeing" service account to index internal documents and relying on prompt instructions to hide confidential data (a top risk flagged by the **[OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)**). With **[Microsoft Foundry IQ](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry)** backed by **[Azure AI Search Security Trimming](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search)**, content chunks and source permission metadata (ACLs and Azure RBAC scopes) are indexed together and filtered deterministically at query time using the caller's delegated [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow) token before a single token reaches the LLM.

### Two-Phase Zero-Trust RAG Pattern

1. **Offline Data and Permission Ingestion**:
    - Enterprise content is stored in [Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/assign-azure-role-data-access), [Azure Data Lake Storage (ADLS Gen2)](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control), or [SharePoint Online](https://learn.microsoft.com/en-us/azure/search/search-howto-index-sharepoint-online).
    - The indexer authenticates via [Managed Identity](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview) and ingests both vector/hybrid document chunks and their corresponding ACLs / RBAC scopes into [Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search).
2. **Online Query-Time Security Trimming**:
    - The enterprise user authenticates through [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/whatis); the [Foundry Agent](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview) or application obtains a delegated user token via [OAuth 2.0 On-Behalf-Of (OBO)](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow).
    - [Foundry IQ](https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry) evaluates the delegated user's identity and group claims against indexed permission metadata and returns **only authorized chunks**—unauthorized chunks (such as HR salary documents queried by an Engineering user) are blocked before LLM prompt assembly.
    - The model synthesizes a grounded, cited response strictly from authorized context, aligning enterprise RAG with [Zero Trust](https://learn.microsoft.com/en-us/security/zero-trust/zero-trust-overview), [OWASP LLM security](https://genai.owasp.org/llm-top-10/), and least-privilege governance.

| Knowledge Source | Documented Permission Model | Architectural Nuance |
| :--- | :--- | :--- |
| **[ADLS Gen2](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-access-control)** | Fine-grained file/directory POSIX ACLs + container RBAC | Supports both granular per-file access trimming and broader container-level RBAC inheritance |
| **[Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/assign-azure-role-data-access)** | Container-level RBAC scope ingestion | Enforces container-level RBAC rather than per-blob file ACLs; organize sensitive corpora into isolated containers |
| **[SharePoint Online](https://learn.microsoft.com/en-us/azure/search/search-howto-index-sharepoint-online)** | Source-specific ACL enforcement | Inherits SharePoint site/library permissions; validate indexer sync cadence for permission freshness |
| **Kubernetes / OSS Equivalent** | [OpenFGA](https://openfga.dev/docs/fga) (ReBAC) / [OPA](https://www.openpolicyagent.org/docs/latest/) + [Qdrant](https://qdrant.tech/documentation/) metadata filtering | Mirror security trimming on vendor-neutral Kubernetes stacks using tuple authorization + payload ACL filters |

<center markdown="1">

[![Permission-Aware Enterprise RAG Architecture by Nubenetes using Microsoft Foundry IQ and Azure AI Search](/images/nubenetes_permission_aware_rag_foundry_iq.svg){: width="1600" height="1020" }](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search)

</center>

*Official References &amp; Cross-Linked Hubs: **[Azure AI Search Security Trimming](https://learn.microsoft.com/en-us/azure/search/search-security-trimming-for-azure-search)** · **[OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/)** · **[OpenFGA](https://openfga.dev/docs/fga)** · **[OPA](https://www.openpolicyagent.org/docs/latest/)** · **[Qdrant](https://qdrant.tech/documentation/)** · [AI Agents and MCP](ai-agents-mcp.md) · [Microsoft Azure](azure.md) · [Zero-Trust Security (Kubernetes and PKI)](kubernetes-security.md#architectural-blueprint-zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire).*

## Architectural Blueprint: Production Enterprise RAG on AWS (Evals, Inline Guardrails, Document ACLs and Auditability)

!!! info "The Missing 20% Between a RAG Infrastructure Demo and a Security-Reviewed Production System"
    Shipping a VPC, Multi-AZ **[ECS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)** cluster, Terraform state, and CI/CD is only 80% of enterprise RAG engineering. The remaining **20% that decides whether an AI copilot passes a real security and architecture review** lives inside the retrieval and governance path: scoring a **golden evaluation dataset** before and after every change (moving retrieval accuracy from **62% vector-only to 88% hybrid search**), enforcing **inline guardrails** on every prompt and completion, stripping unauthorized chunks via **document-level ACL metadata filters**, writing **immutable query + citation audit logs**, and requiring **human approval on Terraform plans** before production apply.

### The 5 Production RAG Gates Built Into the AWS Bedrock Reference Architecture

1. **Golden Evaluation Dataset &amp; Hybrid Search (`62% → 88%` Retrieval Accuracy)**:
    - Treat a version-controlled Q&amp;A evaluation dataset (`data/eval-dataset/`) scored on every change as the **real deliverable** rather than the diagram alone. Combining semantic `1024`-dim `k-NN` vectors with lexical `BM25` keyword matching via **[Amazon Bedrock Knowledge Bases Hybrid Search](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-retrieve.html)** and **[Amazon Bedrock Knowledge Base Evaluations](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-eval.html)** (or **[Ragas](https://docs.ragas.io/en/stable/)**) lifts exact-term recall on IDs, SKUs, and policy codes from `62%` to `88%`.
2. **Inline Guardrails on Every Request (Never Optional Middleware)**:
    - Bind **[Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)** directly to `RetrieveAndGenerate` and model invocations so **PII redaction**, **content filtering**, **denied-topic policies**, and **prompt-injection defense** run consistently inline in the retrieval/generation path without relying on best-effort application wrappers.
3. **Document-Level Access Control (Query-Time ACL Filtering)**:
    - During **[ECS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)** document sync from **[Amazon S3](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-ds.html)** into **[Amazon OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html)**, stamp each chunk with `.metadata.json` attributes (`allowed_groups`, `department`, `classification`). At query time, **[AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)** extracts caller claims from the verified IdP JWT (via **[Amazon API Gateway](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html)**) and injects a strict `vectorSearchConfiguration.filter` so unauthorized documents never reach the LLM context window.
4. **Full Immutable Audit Logging (`Question + Caller + Source Citations`)**:
    - Persist every prompt, normalized retrieval query, applied document ACL scope, returned S3 source URIs/chunk IDs, and guardrail intervention verdict from Lambda to a KMS-encrypted **[Amazon S3 bucket with Object Lock (WORM)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)** alongside **[AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html)** key policies and **[Amazon CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)** metrics.
5. **Human-Approved IaC Delivery (GitHub Actions + Terraform)**:
    - Separate CI artifact builds and automated RAG eval gates from production infrastructure changes using **[GitHub Environments required reviewers](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments)**: `terraform plan` outputs and diff summaries must be reviewed and approved by a human before `terraform apply` touches the VPC, IAM, KMS, or Bedrock resources.

| Production Gate | AWS Bedrock Reference Implementation | Azure / GCP / OSS Kubernetes Equivalents | Security Review and Accuracy Impact |
| :--- | :--- | :--- | :--- |
| **Measured Retrieval Evals** | **[Bedrock Knowledge Base Evaluations](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-eval.html)** + Hybrid `k-NN`/`BM25` in **[OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html)** | **[Ragas](https://docs.ragas.io/en/stable/)** / Azure AI Foundry Evals / GCP Gen AI Eval | Proves real retrieval lift (e.g., `62% → 88%`) per PR instead of shipping unmeasured guesses |
| **Inline Runtime Guardrails** | **[Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)** attached to `RetrieveAndGenerate` | Azure AI Content Safety Prompt Shields / GCP Model Armor / NeMo Guardrails | Blocks PII leaks, toxic output, and indirect prompt injection inside the inference call |
| **Document-Level ACLs** | S3 sidecar `.metadata.json` + **[Bedrock KB Retrieval Filters](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html)** via Lambda JWT claims | Foundry IQ + Azure AI Search ACLs / OpenFGA + Qdrant payload filtering | Prevents cross-tenant or HR/Finance document leakage before prompt assembly |
| **Audit Trail &amp; Encryption** | **[AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)** → **[S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)** + **[AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/overview.html)** + **[CloudWatch](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)** | Azure Log Analytics + WORM Blob / GCP Cloud Audit Logs | Answers "who asked what, what chunks grounded it, and did guardrails fire?" |
| **Human-Gated Terraform CI/CD** | **[GitHub Actions Deployment Protection Rules](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments)** (`terraform plan` → human sign-off) | Azure DevOps Environment Approvals / GitLab Protected Environments | Stops unreviewed IAM, security-group, or KMS regressions from auto-applying |

### Reference Implementation: Hybrid Search + Inline Guardrail + Document ACL Filter

```python
import boto3

bedrock_agent = boto3.client("bedrock-agent-runtime", region_name="us-east-1")


def query_enterprise_copilot(question: str, verified_user_groups: list[str]) -> dict:
    """Query Bedrock Knowledge Base with Hybrid search, inline Guardrails, and doc ACLs."""
    return bedrock_agent.retrieve_and_generate(
        input={"text": question},
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": "KB1234567890",
                "modelArn": "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-sonnet-4-5-v1:0",
                "retrievalConfiguration": {
                    "vectorSearchConfiguration": {
                        "numberOfResults": 8,
                        "overrideSearchType": "HYBRID",
                        "filter": {
                            "listContains": {
                                "key": "allowed_groups",
                                "value": verified_user_groups[0],
                            }
                        },
                    }
                },
                "generationConfiguration": {
                    "guardrailConfiguration": {
                        "guardrailId": "gr-example1234",
                        "guardrailVersion": "1",
                    }
                },
            },
        },
    )
```

```yaml
# .github/workflows/deploy-prod.yaml — Hybrid eval gate + mandatory human Terraform plan approval
jobs:
  rag-eval-and-plan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Score Golden Retrieval Eval Dataset
        run: python3 -m pytest tests/evals/test_retrieval_accuracy.py --min-recall=0.85
      - name: Terraform Plan
        run: terraform -chdir=infra/terraform plan -out=tfplan.binary -no-color

  terraform-apply-prod:
    needs: rag-eval-and-plan
    environment: production  # Requires human reviewer approval in GitHub Environments
    runs-on: ubuntu-latest
    steps:
      - name: Terraform Apply Reviewed Plan
        run: terraform -chdir=infra/terraform apply -auto-approve tfplan.binary
```

### What to Notice (Production Pitfalls That Fail Security Reviews)

- **Zero retrieval baseline before adding complexity**: Teams spend weeks tuning Multi-AZ ECS subnets without scoring `50–100` golden Q&amp;A pairs first; hybrid search (`BM25 + k-NN`) routinely jumps exact-entity retrieval from `~62%` to `~88%`.
- **Optional guardrails left outside the retrieval call**: Implementing PII regexes in the frontend UI or gateway while leaving raw Knowledge Base endpoints unprotected allows bypasses via internal callers or worker jobs.
- **Sharing one service-account index without metadata ACLs**: Prompt rules like *"do not reveal HR docs"* fail immediately under indirect injection; enforce `allowed_groups` deterministically inside `OpenSearch Serverless` / `Bedrock KB` filters.
- **Unlogged citations and blind `push-to-deploy` IaC**: Without immutable S3 audit logs (`user`, `prompt`, `citations`, `guardrailAction`) and reviewed Terraform plans, incident response and compliance audits cannot reconstruct what data left the knowledge base.

<center markdown="1">

[![Production Enterprise RAG Reference Architecture on AWS by Nubenetes showing Hybrid Search Evals 62 to 88 percent, Inline Bedrock Guardrails, Document ACLs, Immutable S3 Audit Logs and Human-Gated Terraform CI/CD](/images/nubenetes_aws_production_rag_bedrock_evals_guardrails.svg){: width="1600" height="1120" }](/images/nubenetes_aws_production_rag_bedrock_evals_guardrails.svg)

</center>

*Official References &amp; Cross-Linked Hubs: **[Amazon Bedrock Knowledge Bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html)** · **[Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html)** · **[Knowledge Base Evaluations](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-eval.html)** · **[OpenSearch Serverless Vector Engine](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html)** · **[GitHub Reviewing Deployments](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/reviewing-deployments)** · [Amazon Web Services](aws.md) · [AI Agents and MCP](ai-agents-mcp.md) · [Terraform and IaC](terraform.md) · [Zero-Trust Security (Kubernetes and PKI)](kubernetes-security.md#architectural-blueprint-zero-trust-workload-identity-and-pki-cert-manager-trust-manager-and-spiffe-spire).*

## Architectural Blueprint: Shared Business Context for AI Agents on Azure Databricks and Microsoft Fabric (MCP, Unity Ontology, Metric Views and Fabric IQ)

!!! info "Stop AI Agents From Guessing KPIs: One Written Definition, One Formula, Delegated User Permissions"
    Ask *"How many active customers do we have?"* — Finance has one definition (`paid invoice in last 30 days`) and Sales has another (`active login or trial in last 90 days`). Connect an AI agent directly to both tables without a governed semantic layer and **the agent silently picks one without telling you**. Two Azure capabilities solve this end to end: **[Azure Databricks Unity Ontology and Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** (readable by external agents over **[MCP](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/)** with caller permissions, and publishable straight into **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)**) alongside **[Microsoft Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)** for business entities and rules. **Start with your 10 most used KPIs — one named owner and one written definition each — before connecting any agent.**

### The 4-Step Governed Business Context Flow (`1 → 2 → 3 → 4`)

| Step | Architectural Boundary | Components and Protocols | Risk Eliminated |
| :--- | :--- | :--- | :--- |
| **1. Connect via MCP** | External &amp; custom agents (`ChatGPT`, `Claude`, `Microsoft Foundry`, custom) → semantic layer | **[Model Context Protocol (`MCP`)](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)** + **[Databricks MCP Tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/)** carrying delegated **[Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra)** user identity | Eliminates ad-hoc raw SQL scraping and shared over-privileged service keys |
| **2. Publish Once** | Write KPI formula once in **Unity Catalog Metric Views** → publish to **Power BI Semantic Model** | **[Unity Catalog Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** + **[Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)** + **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)** | Prevents divergent SQL vs. DAX KPI definitions across dashboards and AI agents |
| **3. Access Check** | Unified identity, RBAC, row/column policies, and sensitivity classification | **[Unity Catalog](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/)** ([row filters and masks](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/filters-and-masks/)) + **[Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra)** + **[Microsoft Purview](https://learn.microsoft.com/en-us/purview/purview)** | Blocks unauthorized Finance/HR/region rows **before** any token reaches the LLM |
| **4. Authorized Data Only** | Zero-copy physical lakehouse storage | **[ADLS Gen2](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction)** + **[Delta Lake](https://delta.io/)** tables bridged to **[Microsoft Fabric OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-overview)** via **[OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)** &amp; **[Direct Lake](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview)** | Removes brittle ETL copies, stale snapshots, and double-storage FinOps waste |

### Multi-Cloud and Open-Source Semantic Layer Parity

| Ecosystem | Semantic Terms and Ontology | Single-Formula KPI Layer | Governance and Zero-Copy Storage |
| :--- | :--- | :--- | :--- |
| **Azure (Featured)** | **Unity Ontology** + **[Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)** | **[Unity Catalog Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** published to **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)** | **Unity Catalog** + **Entra ID** + **Purview** over **ADLS Gen2 Delta** &amp; **OneLake Shortcuts** |
| **Vendor-Neutral Multi-Cloud** | Domain glossary + OpenAPI / MCP metadata | **[dbt Semantic Layer (MetricFlow)](https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl)** | OAuth2-authenticated MCP + SQL RBAC over **Delta Lake** / Apache Iceberg |
| **Git-Native OKF** | Open Knowledge Format (`OKF`) Markdown + YAML trust headers | Versioned KPI specs in Git with CI tests against golden periods | Git PR approvals + `CODEOWNERS` + provenance &amp; freshness metadata |

### Canonical KPI Metric View and Governance Contract (`YAML` — Placeholders Only)

```yaml
# 1. Single Canonical Formula — Unity Catalog Metric View (authored once, published to Power BI + MCP)
version: 1.0
metric_view: analytics.gold.kpi_active_customers
source: analytics.gold.customer_billing_daily
owner: "revops-kpi-owner@example.com"
canonical_definition: "Distinct customers with >= 1 paid invoice (> 0 EUR) in the trailing 30 days."
measures:
  - name: active_customers
    expr: "COUNT(DISTINCT CASE WHEN invoice_status = 'PAID' AND billing_age_days <= 30 THEN customer_id END)"
dimensions:
  - name: region
    expr: "customer_region"
  - name: segment
    expr: "account_segment"

# 2. Top-10 KPI Governance Contract (Before Connecting Any AI Agent)
governance_contract:
  phase_1_kpi_scope: top_10_executive_kpis_only
  one_named_owner_per_kpi: true
  written_definition_in_git: true
  mcp_auth_mode: delegated_entra_user_identity # Never shared superuser SPN
  block_direct_raw_table_agent_access: true
  publish_targets:
    - power_bi_semantic_model_direct_lake
    - mcp_readonly_tool_endpoint
```

*What to Notice (Production Pitfalls and Day-1 Rules):*

1. **Define Your Top 10 KPIs Before Connecting Any Agent**: Assign **one named owner** and **one written canonical definition** per KPI first. Connecting ChatGPT, Claude, or Microsoft Foundry directly to raw tables simply automates conflicting answers faster.
2. **Never Put a Shared Superuser Service Principal Behind MCP**: Always propagate the caller's delegated **[Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra)** identity through **[MCP](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)** so **[Unity Catalog row filters and column masks](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/filters-and-masks/)** and **[Microsoft Purview](https://learn.microsoft.com/en-us/purview/purview)** sensitivity labels apply identically to humans and agents.
3. **Write KPI Formulas Once, Publish Everywhere**: Maintain formulas in **[Unity Catalog Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/)** and publish straight into **[Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand)** alongside **[Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview)** so executive reports and AI agents never drift apart.
4. **Keep Storage Zero-Copy**: Connect **[Delta Lake](https://delta.io/)** tables on **[ADLS Gen2](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction)** to **[OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-overview)** using **[OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)** and **[Direct Lake](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview)** to avoid brittle ETL duplication and double-storage FinOps bills.

<center markdown="1">

[![AI Agents Need Shared Business Context on Azure Databricks and Microsoft Fabric via MCP, Unity Ontology, Metric Views, Fabric IQ, Unity Catalog, Entra ID and Purview by Nubenetes](/images/nubenetes_ai_agents_shared_business_context_databricks_fabric_mcp.svg){: width="1600" height="1120" }](/images/nubenetes_ai_agents_shared_business_context_databricks_fabric_mcp.svg)

</center>

*Official References (HTTP-200 Verified Documentation):* [Azure Databricks Unity Catalog](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/) · [Unity Catalog Metric Views](https://learn.microsoft.com/en-us/azure/databricks/uc-semantics/metric-views/) · [Databricks MCP Tools](https://learn.microsoft.com/en-us/azure/databricks/agents/mcp-tools/) · [Unity Catalog Row Filters and Column Masks](https://learn.microsoft.com/en-us/azure/databricks/data-governance/unity-catalog/filters-and-masks/) · [Microsoft Fabric Overview](https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview) · [Fabric IQ Overview](https://learn.microsoft.com/en-us/fabric/iq/overview) · [Fabric IQ Ontology](https://learn.microsoft.com/en-us/fabric/iq/ontology/overview) · [Direct Lake Overview](https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview) · [Power BI Semantic Models](https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand) · [OneLake Overview](https://learn.microsoft.com/en-us/fabric/onelake/onelake-overview) · [OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts) · [Microsoft Purview](https://learn.microsoft.com/en-us/purview/purview) · [Microsoft Entra ID](https://learn.microsoft.com/en-us/entra/fundamentals/what-is-entra) · [ADLS Gen2](https://learn.microsoft.com/en-us/azure/storage/blobs/data-lake-storage-introduction) · [Delta Lake](https://delta.io/) · [Model Context Protocol (`MCP`)](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro) · [dbt Semantic Layer (`MetricFlow`)](https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl).

*Cross-Linked Hubs:* [Permission-Aware Enterprise RAG (Foundry IQ)](ai-rag-okf.md#architectural-blueprint-permission-aware-enterprise-rag-foundry-iq) · [Microsoft Foundry Prompt Agents vs. Hosted Agents](ai-agents-mcp.md#architectural-blueprint-microsoft-foundry-prompt-agents-vs-hosted-agents-configure-vs-code-and-deploy-aks-preview-and-logic-apps) · [Microsoft Azure Storage Architecture and ADLS Gen2](azure.md#architectural-blueprint-microsoft-azure-storage-architecture-access-tiers-redundancy-and-zero-trust-data-protection) · [Production Enterprise RAG on AWS](ai-rag-okf.md#architectural-blueprint-production-enterprise-rag-on-aws-evals-inline-guardrails-document-acls-and-auditability).*

## Architectural Comparison Matrix: RAG vs OKF vs GraphRAG vs Vectorless vs CAG vs Agent Memory

!!! info "The 2026 Layered Knowledge Stack"
    Production AI systems in 2026 no longer treat **Vector RAG** as a one-size-fits-all default. Instead, architects combine **Open Knowledge Format (OKF)** for high-trust canonical rules in Git, **Cache-Augmented Generation (CAG)** for bounded static context, **Vectorless Reasoning RAG (PageIndex)** for dense structured documents, **Contextual Hybrid RAG** for massive unstructured archives, **GraphRAG / LightRAG** for multi-hop synthesis, and **Persistent Agent Memory** (**Mem0**, **Graphiti**, **Letta**, **Cognee**) for evolving session state.

| Paradigm | Core Mechanism | Storage Backend | Best-Fit Workloads | Primary Trade-Off |
| :--- | :--- | :--- | :--- | :--- |
| **Open Knowledge Format (OKF)** | Deterministic navigation of Markdown + YAML frontmatter (`type`, provenance, trust, freshness) + relative links | Git repositories / plain files | High-trust canonical knowledge: schemas, KPI definitions, runbooks, architecture rules | Requires human or AI-assisted wiki curation; not suited for millions of raw unstructured logs |
| **Traditional / Hybrid Vector RAG** | Chunking + Dense Embeddings + BM25 Hybrid Search + Reranking (Contextual Retrieval) | Vector DBs (`Qdrant`, `Weaviate`, `Milvus`, `pgvector`) | Massive, fast-moving, unstructured corpora (support tickets, docs, knowledge bases) | Susceptible to semantic drift, chunk boundary loss, and continuous re-indexing overhead |
| **GraphRAG and LightRAG** | LLM entity/relation extraction + graph community summaries + dual-level traversal | Graph DB (`Neo4j`) or hybrid graph-vector stores | Multi-hop relational queries and global thematic synthesis across large corpora | Higher upfront indexing compute and LLM extraction cost (mitigated by LightRAG) |
| **Vectorless Tree RAG (PageIndex)** | Hierarchical Table-of-Contents tree built over documents + iterative LLM reasoning search | Tree JSON / document store (no vector DB) | Dense structured documents (10-K filings, legal contracts, technical specs) | Higher per-query reasoning latency than sub-50ms ANN vector lookups |
| **Cache-Augmented Generation (CAG)** | Preload full bounded corpus into LLM long-context window and reuse KV / Prompt Cache | Model KV Cache / Prompt Cache | Bounded, stable reference corpora fitting within context limits (<200K–1M tokens) | Bounded by model context window and cache TTL/storage cost |
| **Persistent Agent Memory** | Fact extraction, bi-temporal validity windows, and agent self-edited memory blocks | Temporal graph / hybrid store (`Mem0`, `Graphiti`, `Letta`) | Long-running personalized assistants and stateful multi-session enterprise agents | Needs explicit conflict resolution, privacy governance, and retention policies |

### The 2026 Hybrid Knowledge Stack Decision Framework

!!! success "Choosing the Right Layer for Each Knowledge Workload"
    1. **Layer 1 — Canonical Brain (OKF in Git):** Store authoritative schemas, business rules, compliance policies, and SRE runbooks as **OKF bundles** versioned in Git with explicit YAML `trust`, `provenance`, and `freshness` signals.
    2. **Layer 2 — Bounded Static Context (CAG / Prompt Caching):** When a reference manual or codebase subset fits within the prompt cache, preload it directly with **CAG** for zero retrieval error.
    3. **Layer 3 — Long-Tail Unstructured Search (Contextual Hybrid RAG / PageIndex):** Use **Contextual Retrieval** (dense + BM25 + reranker) for high-volume archives, or **PageIndex** for exact hierarchical precision over dense PDFs.
    4. **Layer 4 — Multi-Hop and Temporal State (GraphRAG + Agent Memory):** Layer **LightRAG / GraphRAG** for relational synthesis and **Graphiti / Mem0 / Letta** for time-aware agent memory across sessions.
    5. **Layer 5 — Live Operational Truth (MCP Tool Retrieval):** Never embed volatile operational state; fetch live ground truth on demand via **Model Context Protocol (MCP)** servers.

## Essential Picks

<div class="v2-top-picks" markdown="0">
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">🌟🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-19+V1" target="_blank" rel="noopener noreferrer">Introduction to Deploying RAG Pipelines for Production at Scale (NVIDIA DLI S-FX-19)</a></div>
  <p class="v2-pick-card__desc">$90 (~€82.80), 4h intermediate lab covering infrastructure sizing, Helm-based deployment of NVIDIA NIM microservices on Kubernetes, scaling...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">ENTERPRISE-STABLE</span><span class="v2-pick-card__meta">🌟🌟🌟🌟 · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-45+V1" target="_blank" rel="noopener noreferrer">Building and Evaluating Retrieval for Agentic Applications with NVIDIA Nemotron (DLI S-FX-45)</a></div>
  <p class="v2-pick-card__desc">$30 (~€27.60), 4h workshop on layout-preserving document parsing, evidence-preserving chunking, and closed-loop retrieval evaluation with NVIDIA...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 30k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/chroma-core/chroma" target="_blank" rel="noopener noreferrer">GitHub: chroma-core/chroma</a></div>
  <p class="v2-pick-card__desc">Developer-friendly, open-source AI-native search and embedding database supporting local prototyping and distributed cloud-native deployments.</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 27k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/deepset-ai/haystack" target="_blank" rel="noopener noreferrer">GitHub: deepset-ai/haystack</a></div>
  <p class="v2-pick-card__desc">Production-hardened, modular Python framework for composing hybrid retrieval pipelines (BM25 + dense vectors + rerankers), document ingestion, and...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 41k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/HKUDS/LightRAG" target="_blank" rel="noopener noreferrer">GitHub: HKUDS/LightRAG</a></div>
  <p class="v2-pick-card__desc">Fast, token-efficient dual-level graph-enhanced RAG framework combining low-level entity retrieval with high-level thematic synthesis at a...</p>
</article>
<article class="v2-pick-card">
  <div class="v2-pick-card__head"><span class="v2-pick-card__badge">DE FACTO STANDARD</span><span class="v2-pick-card__meta">⭐ 95k · 2026</span></div>
  <div class="v2-pick-card__title"><a href="https://github.com/infiniflow/ragflow" target="_blank" rel="noopener noreferrer">GitHub: infiniflow/ragflow</a></div>
  <p class="v2-pick-card__desc">Leading open-source enterprise RAG engine built on deep document understanding (complex layout analysis, tables, charts, OCR), grounded citations,...</p>
</article>
</div>

??? abstract "Top Tools and Open Source Projects Matrix"
    | Project | Maturity | GitHub Stars | Last Push | License | Architectural Role |
    | :--- | :--- | :---: | :---: | :---: | :--- |
    | [Graphify: Deterministic Vectorless Codebase and Multimodal Knowledge Graph](https://github.com/Graphify-Labs/graphify) | De Facto Standard | 161k | 2026-12 | Apache-2.0 | Open-source AI agent skill and MCP server that converts codebases, SQL schemas, Terraform... |
    | [GitHub: infiniflow/ragflow](https://github.com/infiniflow/ragflow) | De Facto Standard | 95k | 2026-11 | Apache-2.0 | Leading open-source enterprise RAG engine built on deep document understanding (complex... |
    | [GitHub: mem0ai/mem0](https://github.com/mem0ai/mem0) | De Facto Standard | 69k | 2026-11 | Apache-2.0 | Universal memory layer for AI applications and autonomous agents that automatically... |
    | [GitHub: run-llama/llama_index](https://github.com/run-llama/llama_index) | De Facto Standard | 53k | 2026-11 | MIT | Flagship open-source data and orchestration framework for Agentic RAG, hybrid retrieval,... |
    | [GitHub: milvus-io/milvus](https://github.com/milvus-io/milvus) | CNCF Graduated | 47k | 2026-11 | Apache-2.0 | Distributed, cloud-native vector database architected for billion-scale similarity search... |
    | [GitHub: HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) | De Facto Standard | 41k | 2026-11 | MIT | Fast, token-efficient dual-level graph-enhanced RAG framework combining low-level entity... |
    | [GitHub: VectifyAI/PageIndex (Vectorless Reasoning-Based RAG)](https://github.com/VectifyAI/PageIndex) | De Facto Standard | 41k | 2026-11 | MIT | Leading vectorless, reasoning-based RAG framework that replaces chunking and vector... |
    | [GitHub: microsoft/graphrag](https://github.com/microsoft/graphrag) | De Facto Standard | 37k | 2026-11 | MIT | Microsoft's modular graph-based Retrieval-Augmented Generation system combining LLM entity... |

<div id="curated-resources" class="v2-resources-start"></div>

## AI RAG OKF

### Vector Databases Hybrid Search And RAG Evaluation

  - **(2026)** [GitHub: chroma-core/chroma](https://github.com/chroma-core/chroma) <span class='md-tag md-tag--info'>⭐ 30k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Developer-friendly, open-source AI-native search and embedding database supporting local prototyping and distributed cloud-native deployments.
  - **(2026)** [GitHub: milvus-io/milvus](https://github.com/milvus-io/milvus) <span class='md-tag md-tag--info'>⭐ 47k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> <span class='md-tag md-tag--success'>[CNCF GRADUATED]</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Distributed, cloud-native vector database architected for billion-scale similarity search with disaggregated compute/storage and official Kubernetes Operator deployment.
  - **(2026)** [GitHub: qdrant/qdrant](https://github.com/qdrant/qdrant) <span class='md-tag md-tag--info'>⭐ 36k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — High-performance Rust vector and hybrid search engine featuring binary/scalar quantization, sparse + dense fusion, payload filtering, and native Kubernetes horizontal sharding.
  - **(2026)** [GitHub: pgvector/pgvector](https://github.com/pgvector/pgvector) <span class='md-tag md-tag--info'>⭐ 24k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-22'>🟢 2026-11</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Open-source vector similarity search extension (HNSW and IVFFlat indexes) for PostgreSQL, enabling ACID-compliant hybrid SQL + vector retrieval without operating a separate vector database.
  - **(2026)** [GitHub: weaviate/weaviate](https://github.com/weaviate/weaviate) <span class='md-tag md-tag--info'>⭐ 17k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-22'>🟢 2026-11</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Cloud-native AI database combining HNSW vector search, BM25 keyword scoring, multi-tenancy isolation, and modular generative search pipelines on Kubernetes.
  - **(2026)** [GitHub: explodinggradients/ragas](https://github.com/explodinggradients/ragas) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — De facto open-source evaluation framework for measuring RAG and agentic retrieval quality across faithfulness, answer relevancy, context precision, and context recall in CI/CD pipelines.
### Graphrag And Hybrid Knowledge Graphs

  - **(2026)** [GitHub: HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) <span class='md-tag md-tag--info'>⭐ 41k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-22'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Fast, token-efficient dual-level graph-enhanced RAG framework combining low-level entity retrieval with high-level thematic synthesis at a fraction of traditional GraphRAG indexing and query cost.
  - **(2026)** [GitHub: microsoft/graphrag](https://github.com/microsoft/graphrag) <span class='md-tag md-tag--info'>⭐ 37k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-19'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[GRAPHRAG]</span> — Microsoft's modular graph-based Retrieval-Augmented Generation system combining LLM entity extraction, Leiden hierarchical community detection, and global map-reduce summarization for complex multi-hop reasoning.
  - **(2026)** [GitHub: topoteretes/cognee](https://github.com/topoteretes/cognee) <span class='md-tag md-tag--info'>⭐ 33k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Open-source graph-vector hybrid memory engine using an Extract-Cognify-Load (ECL) pipeline to unify codebases, documents, and databases into traversable knowledge graphs for AI agents and MCP clients.
  - **(2026)** [GitHub: neo4j/neo4j-graphrag-python](https://github.com/neo4j/neo4j-graphrag-python) <span class='md-tag md-tag--info'>⭐ 1.3k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Official Neo4j Python package for building production GraphRAG pipelines combining Cypher graph traversals, vector similarity indexes, and automated knowledge graph construction.
### Modern RAG Contextual Retrieval And Deep Document Parsing

  - **(2026)** [GitHub: infiniflow/ragflow](https://github.com/infiniflow/ragflow) <span class='md-tag md-tag--info'>⭐ 95k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-22'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Leading open-source enterprise RAG engine built on deep document understanding (complex layout analysis, tables, charts, OCR), grounded citations, and agentic retrieval workflows.
  - **(2026)** [GitHub: run-llama/llama_index](https://github.com/run-llama/llama_index) <span class='md-tag md-tag--info'>⭐ 53k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-20'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Flagship open-source data and orchestration framework for Agentic RAG, hybrid retrieval, structured extraction, and multi-step knowledge workflows over enterprise data sources.
  - **(2026)** [GitHub: deepset-ai/haystack](https://github.com/deepset-ai/haystack) <span class='md-tag md-tag--info'>⭐ 27k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Production-hardened, modular Python framework for composing hybrid retrieval pipelines (BM25 + dense vectors + rerankers), document ingestion, and Kubernetes-ready search microservices.
  - **(2026)** [Anthropic Research: Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Seminal engineering blueprint introducing Contextual Embeddings and Contextual BM25 (accelerated by Prompt Caching), reducing top-20 retrieval failure rates by 49% alone and 67% when paired with reranking.
### Persistent Agent Memory Systems

  - **(2026)** [GitHub: letta-ai/letta (formerly MemGPT)](https://github.com/letta-ai/letta) <span class='md-tag md-tag--info'>⭐ 26k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-10-18'>🟢 2026-10</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Stateful Agent OS enabling LLMs to explicitly manage their own tiered memory hierarchy (in-context core memory vs archival recall storage) across long-running autonomous tasks.
  - **(2026)** [GitHub: mem0ai/mem0](https://github.com/mem0ai/mem0) <span class='md-tag md-tag--info'>⭐ 69k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-18'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> — Universal memory layer for AI applications and autonomous agents that automatically extracts, consolidates, and retrieves cross-session user, session, and organizational facts via hybrid vector-graph storage.
### Vectorless Reasoning RAG And Cache-augmented Generation CAG

  - **(2026)** [GitHub: VectifyAI/PageIndex (Vectorless Reasoning-Based RAG)](https://github.com/VectifyAI/PageIndex) <span class='md-tag md-tag--info'>⭐ 41k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-21'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Leading vectorless, reasoning-based RAG framework that replaces chunking and vector databases with a hierarchical Table-of-Contents semantic tree navigated via LLM tree search for high-accuracy financial, legal, and technical analysis.
  - **(2026)** [GitHub: hhhuang/CAG (Cache-Augmented Generation)](https://github.com/hhhuang/CAG) <span class='md-tag md-tag--info'>⭐ 1.6k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2025-05-26'>🟢 2025-05</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ MIT</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[DRP-RESILIENCE]</span> — Reference implementation of Cache-Augmented Generation (CAG), preloading bounded document corpora into LLM long-context KV caches to eliminate runtime retrieval latency and ranking errors.
  - **(2026)** [arXiv: Don't Do RAG — When Cache-Augmented Generation is All You Need for Knowledge Tasks](https://arxiv.org/abs/2412.15605) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Foundational research paper benchmarking Cache-Augmented Generation (CAG) against standard RAG across multi-document QA benchmarks, demonstrating superior speed and accuracy for bounded knowledge bases.
### Open Knowledge Format OKF And LLM Wikis

  - **(2026)** [GitHub: AnswerDotAI/llms-txt (/llms.txt Specification)](https://github.com/AnswerDotAI/llms-txt) <span class='md-tag md-tag--info'>⭐ 2.7k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-09-24'>🟢 2026-09</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Minimalist Markdown standard (`/llms.txt`) for exposing curated, LLM-friendly documentation indexes at web roots so coding and research agents can discover authoritative context without brittle HTML scraping.
  - **(2026)** [Google Cloud: How the Open Knowledge Format Can Improve Data Sharing (OKF v0.1)](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[OKF]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Launch announcement from Google Cloud Data Cloud introducing OKF to formalize the LLM-wiki pattern and solve enterprise context assembly without proprietary vector lock-in.
  - **(2026)** [Google Cloud: Introducing OKF v0.3](https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[OKF]</span> — Release breakdown of OKF v0.3 introducing refined conformance rules, explicit trust tiers, self-describing bundles, and interoperability with agent skills.
  - **(2026)** [Google Cloud: OKF v0.2 Adds Trust Signals](https://cloud.google.com/blog/products/data-analytics/okf-v0-2-adds-trust-signals) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[OKF]</span> — Architectural deep dive into OKF v0.2's five opt-in frontmatter trust primitives — provenance, trust, freshness, lifecycle, and attestation — enabling accountable AI-authored knowledge bases at scale.
  - **(2026)** [Open Knowledge Format (OKF) Official Portal](https://okf.md) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[OKF]</span> — Official portal for the Open Knowledge Format (OKF), the Apache 2.0 vendor-neutral specification turning Git-versioned Markdown files with YAML frontmatter and hyperlinks into deterministic, auditable AI agent knowledge bundles.
  - **(2026)** [GitHub: open-knowledge-format/open-knowledge-format](https://github.com/open-knowledge-format/open-knowledge-format) <span class='md-tag md-tag--info'>⭐ 125</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-18'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[OKF]</span> — Official vendor-neutral specification (`SPEC.md`), conformance rules, reference bundles, and tooling for OKF (migrated from `GoogleCloudPlatform/open-knowledge-format`).
## Graphrag And Hybrid Knowledge Graphs (1)

  - **(2026)** [Graphify: Deterministic Vectorless Codebase and Multimodal Knowledge Graph](https://github.com/Graphify-Labs/graphify) <span class='md-tag md-tag--info'>⭐ 161k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-12'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Open-source AI agent skill and MCP server that converts codebases, SQL schemas, Terraform configs, docs, and PDFs into a deterministic AST-parsed knowledge graph without a vector store.
  - **(2026)** [Graphiti Core v0.32.0 - Bi-Temporal Knowledge Graph Engine](https://github.com/getzep/graphiti/releases/tag/v0.32.0) <span class='md-tag md-tag--info'>⭐ 34k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-12-11'>🟢 2026-12</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Core Python library release of Graphiti introducing group-scoped graph operations required by the MCP v1.1.x series.
  - **(2026)** [A 45-Minute Answer to One Question](https://neo4j.com/blog/genai/a-45-minute-answer-to-one-question) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Production case study of Adyen's Architect system, uniting service, code, and infrastructure graphs in Neo4j to cut incident dependency investigation from 45 minutes to seconds.
  - **(2026)** [Add knowledge graphs to your context layer in Gemini with the Neo4j Agent](https://cloud.google.com/blog/products/ai-machine-learning/add-knowledge-graphs-to-your-context-layer-in-gemini-with-the-neo4j-agent) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Architectural guide for grounding multi-agent Gemini workflows across enterprise silos using the Neo4j Knowledge Graph Agent on Google Cloud Marketplace.
  - **(2026)** [Agentic GraphRAG and an explorer for your own stack](https://neo4j.com/blog/developer/agentic-graphrag-and-an-explorer-for-your-own-stack) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Hands-on engineering guide to building agent-queryable GraphRAG APIs and visual provenance UIs using Python's graph-explorer-kit and Neo4j Document Intelligence.
  - **(2026)** [Build a Knowledge Layer: Connect Your Data Sources with a Composite Database](https://neo4j.com/blog/graph-database/build-a-knowledge-layer-connect-your-data-sources-with-a-composite-database) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Federated graph architecture pattern using Neo4j Composite Databases and lightweight shadow graphs to unify distributed data sources under a single agent endpoint.
  - **(2026)** [Build a Knowledge Layer: Map Your Data with an Ontology](https://neo4j.com/blog/graph-database/build-a-knowledge-layer-map-your-data-with-an-ontology) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Part 2 of the Knowledge Layer series detailing a two-level ontology-as-a-graph pattern and dynamic agent schema-discovery tools (`get_schema_help`, `ontology_guided_query`).
  - **(2026)** [Build a Knowledge Layer: Turn Your Existing Data into Context](https://neo4j.com/blog/graph-database/build-a-knowledge-layer-turn-your-existing-data-into-context) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Architectural guide demonstrating zero-copy Virtual Graphs over Databricks SQL tables and zero-code Document Intelligence entity extraction for AI agent context.
  - **(2026)** [Document Intelligence Is Now Generally Available: Build a Knowledge Graph from Your Documents in Neo4j Aura](https://neo4j.com/blog/news/document-intelligence-is-now-generally-available-build-a-knowledge-graph-from-your-documents-in-neo4j-aura) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — GA release of Neo4j Aura Document Intelligence for no-code knowledge graph extraction, image/table parsing, and entity resolution from enterprise documents.
  - **(2026)** [How LightRAG Cuts GraphRAG Compute Costs](https://www.youtube.com/shorts/OktZuLOVJ0E) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/OktZuLOVJ0E' data-yt-raw='https://www.youtube.com/shorts/OktZuLOVJ0E' data-yt-short='1' data-yt-title='How LightRAG Cuts GraphRAG Compute Costs'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — LightRAG optimizes enterprise knowledge graph retrieval by combining dual-level entity analysis with high-level thematic synthesis and incremental graph updates, dramatically reducing indexing and query token costs compared to traditional Microsoft GraphRAG. In a 2026 cloud-native architecture, this approach enables cost-effective, multi-hop context synthesis for LLM-driven agents operating over massive distributed datasets.
  - **(2026)** [Meet Relate by Neo4j: An Embedded Database for AI Agents](https://neo4j.com/blog/news/meet-relate-by-neo4j-an-embedded-database-for-ai-agents) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Launch of Relate by Neo4j, an Apache 2.0 open-source embedded graph database written in Rust for AI agents, supporting Cypher 25, vector/full-text search, WASM, and MCP.
  - **(2026)** [The knowledge layer for enterprise AI: Domain Ontology](https://neo4j.com/blog/developer/the-knowledge-layer-for-enterprise-ai-domain-ontology) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> — Architectural guide to modeling governed enterprise domain ontologies in Neo4j using Cypher 25 graph types, temporal validity intervals, and MCP read-only agent access.
  - **(2026)** [The Neo4j Ontology Graph Specification: A pragmatic, open, AI-first approach](https://neo4j.com/blog/developer/the-neo4j-ontology-graph-specification-a-pragmatic-open-ai-first-approach) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — Open-source YAML/JSON ontology specification with JVM, JS/TS, and Go libraries for standardizing knowledge graph modeling, validation, and GraphRAG retrieval.
## Career and Industry

### Elearning

#### NVIDIA Infrastructure Kubernetes And Paid Courses

  - **(2026)** [==Introduction to Deploying RAG Pipelines for Production at Scale (NVIDIA DLI S-FX-19)==](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-19+V1) <span class='md-tag md-tag--info'>⏱️ 04:00</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — $90 (~€82.80), 4h intermediate lab covering infrastructure sizing, Helm-based deployment of NVIDIA NIM microservices on Kubernetes, scaling bottlenecks, and enterprise RAG pipeline customization.
  - **(2026)** [**Building and Evaluating Retrieval for Agentic Applications with NVIDIA Nemotron (DLI S-FX-45)**](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-45+V1) <span class='md-tag md-tag--info'>⏱️ 04:00</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> — $30 (~€27.60), 4h workshop on layout-preserving document parsing, evidence-preserving chunking, and closed-loop retrieval evaluation with NVIDIA Nemotron models.
  - **(2026)** [**Building RAG Agents with LLMs (NVIDIA DLI S-FX-15)**](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-15+V1) <span class='md-tag md-tag--info'>⏱️ 08:00</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> — $90 (~€82.80 — paid, not free), 8h intermediate lab with Competency Certificate teaching FastAPI, LangServe, LangChain, Gradio, FAISS vector stores, NVIDIA NIM microservices, and LLM-as-a-Judge.
  - **(2026)** [**Evaluating RAG and Semantic Search Systems (NVIDIA DLI S-FX-32)**](https://learn.nvidia.com/courses/course-detail?course_id=course-v1:DLI+S-FX-32+V1) <span class='md-tag md-tag--info'>⏱️ 03:00</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span> <span class='md-tag md-tag--secondary'>[GUIDE]</span> <span class='md-tag md-tag--primary'>[GPU]</span> <span class='md-tag v2-tag-hidden' hidden>[LLM]</span> — $30 (~€27.60), 3h focused lab on building domain-aware RAG benchmarks, synthetic test datasets, retrieval precision/recall checks, and LLM-as-a-Judge evaluation pipelines.
## Vector Databases Hybrid Search And RAG Evaluation (1)

  - **(2026)** [Ragas v0.4.4](https://github.com/vibrantlabsai/ragas/releases/tag/v0.4.4) <span class='md-tag md-tag--info'>⭐ 17k</span> <span class='md-tag md-tag--success' title='Last GitHub push: 2026-11-14'>🟢 2026-11</span> <span class='md-tag md-tag--info' title='Open-source license'>⚖️ Apache-2.0</span> 🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Critical security and compatibility release for the Ragas RAG/agent evaluation library fixing SSRF CVE-2026-6587 and restoring langchain-community 0.4 and Claude/OpenAI support.
  - **(2026)** [AlloyDB ScaNN index automatic vector compression](https://cloud.google.com/blog/products/databases/alloydb-scann-index-automatic-vector-compression) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Google Cloud details automatic PCA dimensionality reduction and SQ8 scalar quantization inside AlloyDB ScaNN PostgreSQL indexes to scale past 10 billion vectors.
  - **(2026)** [Does a Code-Tuned Embedding Model Pay Off? papr-embed-code-1 in Qdrant](https://qdrant.tech/blog/papr-embed-code) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Independent evaluation of Papr's open-weights code embedding models (0.6B and 4B) against Qwen3-Embedding baselines, 1-bit TurboQuant compression, and BM25 hybrid search in Qdrant.
  - **(2026)** [How LLM-as-a-Judge Automates RAG Evaluation (RAGAS & CI/CD)](https://www.youtube.com/shorts/MK18kyPzlXo) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/MK18kyPzlXo' data-yt-raw='https://www.youtube.com/shorts/MK18kyPzlXo' data-yt-short='1' data-yt-title='How LLM-as-a-Judge Automates RAG Evaluation (RAGAS &amp; CI/CD)'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — This video details how to automate production RAG quality gates within modern CI/CD pipelines using LLM-as-a-Judge and the RAGAS framework. It demonstrates evaluating metrics such as faithfulness, answer relevancy, context precision, and context recall to proactively intercept hallucinations and retrieval regressions prior to deployment.
  - **(2026)** [Migrating embedding models in-place](https://weaviate.io/blog/migrating-embeddings-in-place) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Applied research guide on using reference z-score fusion to migrate live vector collections between incompatible embedding models in-place without doubling RAM/disk footprints or degrading search quality.
  - **(2026)** [PiPNN: Build Your Qdrant Index Up to 8x Faster](https://qdrant.tech/blog/pipnn-faster-index-builds) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Technical deep dive into PiPNN (Pick-in-Partitions Nearest Neighbors) in Qdrant v1.20.1, accelerating HNSW graph construction by 5–8x while preserving or improving recall and query latency.
  - **(2026)** [Qdrant 1.20 Performance Mechanisms: New TurboQuant Datatypes and Per-Element Indexes](https://qdrant.tech/blog/qdrant-1.20-performance) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Technical analysis of Qdrant 1.20's native turbo8 and turbo16 quantization datatypes and per-element nested payload indexing, cutting memory by up to 4x and boosting filtered QPS by 4x.
  - **(2026)** [Rethink Reranking](https://qdrant.tech/blog/rethink-reranking) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Architectural guide to executing hybrid retrieval, fusion, rescoring, and business-rule boosting inside Qdrant queries so external neural rerankers are reserved strictly for final candidate ordering.
## Modern RAG Contextual Retrieval And Deep Document Parsing (1)

  - **(2026)** [Document intelligence in BigQuery with parse, chunk, and search](https://cloud.google.com/blog/products/data-analytics/document-intelligence-in-bigquery-with-parse-chunk-and-search) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Build end-to-end RAG and document analytics pipelines over complex PDFs in BigQuery using native GA SQL functions for layout-aware parsing, chunking, autonomous embeddings, and semantic search.
  - **(2026)** [Foundry IQ: now managed for you in every Foundry project](https://techcommunity.microsoft.com/blog/-/foundry-iq-now-managed-for-you-in-every-foundry-project/4573316) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — Announcement and setup guide for managed Foundry IQ, embedding Azure AI Search agentic retrieval and parallel query planning directly into Microsoft Foundry projects.
  - **(2026)** [Granite Docling V2: Compact Vision-Language Models for End-to-End Document Conversion](https://huggingface.co/blog/ibm-granite/granite-docling-v2-compact-vision-language-models) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Apache 2.0 500M and 2B vision-language models from IBM converting page images directly into DocLang structured markup—preserving tables, LaTeX formulas, reading order, and bounding boxes for RAG pipelines.
  - **(2026)** [Meta Long Memory Search Modeling: How Meta Is Scaling Extended History Context for Ads Recommendation Modeling](https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> — Adapting LLM retrieval-augmented generation (RAG) to index and retrieve long-term user engagement history in Meta's ads ranking models, achieving 5-10x compute efficiency.
  - **(2026)** [Token Pooling-Aware Training for Multi-Vector Embedding Models](https://huggingface.co/blog/token-pooling) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[DRP-RESILIENCE]</span> — Sentence Transformers v6.3 introduces MultiVectorTokenPoolingLoss and HierarchicalTokenPooling to compress ColBERT-style multi-vector RAG indexes by 4x with minimal accuracy loss.
## Open Knowledge Format OKF And LLM Wikis (1)

  - **(2026)** [How the Open Knowledge Format (OKF) Works for AI Agents [Short]](https://www.youtube.com/shorts/nY1J9Wc6V7o) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/nY1J9Wc6V7o' data-yt-raw='https://www.youtube.com/shorts/nY1J9Wc6V7o' data-yt-short='1' data-yt-title='How the Open Knowledge Format (OKF) Works for AI Agents [Short]'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[OKF]</span> — Google Cloud's Open Knowledge Format (OKF v0.1–v0.3) revolutionizes AI agent architectures by utilizing Git-versioned Markdown files, YAML trust primitives, and explicit hyperlinks to establish deterministic, auditable knowledge bundles entirely without vector database lock-in. In a 2026 Cloud Native context, this approach empowers AI agents and Model Context Protocol (MCP) workflows with native provenance, freshness, and lifecycle attestation directly integrated into infrastructure version control.
  - **(2026)** [Improving Developer Experience in the Age of Agents](https://weaviate.io/blog/developer-experience-agentic-age) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> — Empirical engineering analysis by Weaviate on adapting technical documentation, SDK guidance, and Markdown endpoints for AI coding agents.
## Persistent Agent Memory Systems (1)

  - **(2026)** [Build a Knowledge Layer: Ground Decisions in Precedent](https://neo4j.com/blog/agentic-ai/build-a-knowledge-layer-ground-decisions-in-precedent) 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> — Implements persistent context graphs and decision trace memory inside a composite database so AI agents ground recommendations in prior policy outcomes.
  - **(2026)** [How AI Agents Remember Everything (Mem0, Graphiti & Letta)](https://www.youtube.com/shorts/OrOifrNAO64) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/OrOifrNAO64' data-yt-raw='https://www.youtube.com/shorts/OrOifrNAO64' data-yt-short='1' data-yt-title='How AI Agents Remember Everything (Mem0, Graphiti &amp; Letta)'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — This architectural breakdown explores how enterprise AI agents maintain persistent state, evolving facts, and user preferences across sessions using advanced memory layers like Mem0, Zep Graphiti bi-temporal knowledge graphs, and Letta's tiered self-editing memory. These mechanisms provide critical state management for production-grade AI agents operating within modern cloud-native infrastructures.
## The 2026 Hybrid Knowledge Stack Decision Framework (1)

  - **(2026)** [2026 AI Knowledge Stack: RAG, OKF, GraphRAG, CAG & Agent Memory Architecture](https://www.youtube.com/watch?v=Xe5vUzDfAxY) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/Xe5vUzDfAxY' data-yt-raw='https://www.youtube.com/watch?v=Xe5vUzDfAxY' data-yt-short='0' data-yt-title='2026 AI Knowledge Stack: RAG, OKF, GraphRAG, CAG &amp; Agent Memory Architecture'>▶ Watch</button> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[GRAPHRAG]</span> — End-to-end architectural deep dive covering the 5-layer 2026 Enterprise AI Knowledge Stack, Zero-Trust Entra ID security trimming, and RAGAS CI/CD evaluation gates.
  - **(2026)** [Inside the 2026 AI Knowledge Architecture: 5 Layers Beyond Vector RAG [Short]](https://www.youtube.com/shorts/ewVdiEMxP9U) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/ewVdiEMxP9U' data-yt-raw='https://www.youtube.com/shorts/ewVdiEMxP9U' data-yt-short='1' data-yt-title='Inside the 2026 AI Knowledge Architecture: 5 Layers Beyond Vector RAG [Short]'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[MCP]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag v2-tag-hidden' hidden>[OKF]</span> <span class='md-tag v2-tag-hidden' hidden>[GRAPHRAG]</span> — This architectural overview deconstructs the failure modes of naive vector RAG—such as context fragmentation and canonical truth drift—and outlines an advanced 5-layer stack for 2026. By integrating the Open Knowledge Format (OKF), Cache-Augmented Generation (CAG), Contextual/Tree RAG, GraphRAG with Agent Memory, and Model Context Protocol (MCP), cloud architects can construct robust, multi-hop knowledge systems for enterprise workloads.
## Enterprise RAG Security And Access Control

  - **(2026)** [How Zero-Trust RAG Secures Enterprise AI (Foundry IQ & Security Trimming)](https://www.youtube.com/shorts/bqT2MAgs12w) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/bqT2MAgs12w' data-yt-raw='https://www.youtube.com/shorts/bqT2MAgs12w' data-yt-short='1' data-yt-title='How Zero-Trust RAG Secures Enterprise AI (Foundry IQ &amp; Security Trimming)'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[CLOUD-AI]</span> — This video details a Zero-Trust RAG architecture designed to prevent enterprise AI data leaks by utilizing Microsoft Foundry IQ, Azure AI Search document-level security trimming, and Microsoft Entra ID OAuth 2.0 On-Behalf-Of (OBO) delegated tokens. It enforces ACL and RBAC filtering directly across data sources like ADLS Gen2, Blob Storage, and SharePoint prior to prompt assembly, ensuring users only retrieve data they are explicitly authorized to access.
## Vectorless Reasoning RAG And Cache-augmented Generation CAG (1)

  - **(2026)** [How AI Chooses Between Caching (CAG) and Tree Search (PageIndex)](https://www.youtube.com/shorts/Zso_jecfmsY) 🎥 <button type='button' class='v2-inline-watch' data-yt-embed='https://www.youtube-nocookie.com/embed/Zso_jecfmsY' data-yt-raw='https://www.youtube.com/shorts/Zso_jecfmsY' data-yt-short='1' data-yt-title='How AI Chooses Between Caching (CAG) and Tree Search (PageIndex)'>▶ Short</button> <span class='md-tag md-tag--success'>[⭐ @NUBENETES]</span> 🌟🌟🌟 <span class='md-tag md-tag--warning'>[EMERGING]</span> <span class='md-tag md-tag--primary'>[RAG]</span> <span class='md-tag md-tag--primary'>[LLM]</span> <span class='md-tag v2-tag-hidden' hidden>[DRP-RESILIENCE]</span> — This architectural decision guide compares Cache-Augmented Generation (CAG), which preloads bounded corpora into LLM KV caches for zero-error retrieval, against Vectorless Reasoning Tree Search (PageIndex) for hierarchical precision over dense financial and regulatory datasets. In a 2026 cloud-native context, balancing high-speed prompt caching with tree-based reasoning optimizes resource utilization and context-window constraints for high-throughput enterprise AI applications.

---
💡 **Explore Related:** [AI Engineering Roadmap](./ai-engineering.md) | [Forward Deployed Engineering (FDE)](./forward-deployed-engineering.md) | [AI Engineering: Core AI & Models](./ai-eng-core-stack.md)

🔗 **See Also:** [AWS](./aws.md) | [AWS New Features](./aws-newfeatures.md)

