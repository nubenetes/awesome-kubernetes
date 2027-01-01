---
type: curation-hub
okf_version: "0.3"
name: "AWS Big Data"
dimension: "Cloud Providers (Hyperscalers)"
resource_count: 8
fresh_2025_2026_count: 4
trust: verified
freshness: active
provenance: "https://github.com/nubenetes/awesome-kubernetes/blob/master/docs/aws-data.md"
description: "Top AWS Data resources for 2027, AI-ranked: AWS Data Pipeline, Using Spark SQL for ETL and more — curated Cloud Native tools, guides and references."
---
# AWS Big Data

<div class="v2-cat-intel" markdown="0">
<div class="v2-cat-intel__stats"><a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Cloud%20Providers%20%28Hyperscalers%29" title="Explore all Cloud Providers (Hyperscalers) categories">Cloud Providers (Hyperscalers)</a><a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>8</strong> Curated</a><a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH#curated-resources" data-intel-filter="FRESH"><strong>4</strong> Fresh (2025–2027)</a><a class="v2-intel-v1" href="/v1/aws-data/" target="_blank" rel="noopener">📚 V1 Archive ↗</a></div>
</div>

<div id="curated-resources" class="v2-resources-start"></div>

## Cloud Infrastructure

### AWS

#### ETL

  - **(2025)** [==AWS Data Pipeline==](https://aws.amazon.com/glue) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[DE FACTO STANDARD]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='5' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Official page of AWS Glue, a fully managed serverless data integration service. Identifies structural discovery using AWS Glue Data Catalog, PySpark ETL execution, and schema registry controls.
  - **(2025)** [AWS Data Pipeline Documentation](https://docs.aws.amazon.com/data-pipeline) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2025' data-pushed='' data-added='2025-06-01' data-stars='' data-impact='2' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Classic developer documentation for AWS Data Pipeline. Details the scheduling of batch workflows across EC2 and EMR resources (largely superseded by modern AWS Glue and Step Functions setups).
  - **(2024)** [AWS Big Data Blog: Category - AWS Data Pipeline](https://aws.amazon.com/blogs/big-data/category/analytics/aws-data-pipeline) <span class='md-tag md-tag--primary'>[DOCUMENTATION]</span> 🌟🌟 <span class='md-tag md-tag--critical'>[LEGACY]</span><span class='v2-item-meta' hidden data-year='2024' data-pushed='' data-added='2024-06-01' data-stars='' data-impact='2' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='documentation'></span> — Technical blog category detailing legacy deployment setups for AWS Data Pipeline, providing structural templates for data movements before cloud-native ETL tools gained dominance.
  - **(2016)** [**Querying Amazon Kinesis Streams Directly with SQL and Spark Streaming**](https://aws.amazon.com/blogs/big-data/querying-amazon-kinesis-streams-directly-with-sql-and-spark-streaming) <span class='md-tag md-tag--critical'>[ADVANCED LEVEL]</span> 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2016' data-pushed='' data-added='2016-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='advanced' data-type='article'></span> — Technical blueprint detailing Spark Streaming integration with Amazon Kinesis streams. Discusses record-processing window optimizations, checkpoint configurations, and SQL querying on live event pipelines.
### Event Streaming

  - **(2021)** [**whizlabs.com: AWS Kinesis vs Kafka Apache**](https://www.whizlabs.com/blog/kinesis-vs-kafka) 🌟🌟🌟🌟 <span class='md-tag md-tag--success'>[ENTERPRISE-STABLE]</span><span class='v2-item-meta' hidden data-year='2021' data-pushed='' data-added='2021-06-01' data-stars='' data-impact='4' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='article'></span> — Comparative architectural review between AWS Kinesis and Apache Kafka. Analyzes data retention policies, throughput capabilities, scaling overheads, and total cost of ownership (TCO) profiles.
## AWS

### Amazon Dynamodb

  - **(2026)** [Amazon DynamoDB now supports real-time vector search at any scale](https://aws.amazon.com/blogs/aws/amazon-dynamodb-now-supports-real-time-vector-search-at-any-scale) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Amazon DynamoDB now supports real-time vector search at any scale covering Amazon DynamoDB in AWS (aws.amazon.com).
### AWS Data Lake

  - **(2026)** [Amazon Aurora PostgreSQL now supports direct querying of Apache Iceberg and Parquet data in your data lake](https://aws.amazon.com/blogs/aws/amazon-aurora-postgresql-now-supports-direct-querying-of-apache-iceberg-and-parquet-data-in-your-data-lake) 🌟 <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='2026' data-pushed='' data-added='' data-stars='' data-impact='1' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Amazon Aurora PostgreSQL now supports direct querying of Apache Iceberg and Parquet data in your data lake covering AWS Data Lake in AWS (aws.amazon.com).
### Introduction

  - [Using Spark SQL for ETL](https://aws.amazon.com/blogs/big-data/using-spark-sql-for-etl)  <span class='md-tag md-tag--info'>[COMMUNITY-TOOL]</span><span class='v2-item-meta' hidden data-year='' data-pushed='' data-added='2026-06-18' data-stars='' data-impact='0' data-lic='' data-lic-kind='' data-cncf='' data-archived='0' data-level='intermediate' data-type='reference'></span> — Technical documentation and implementation reference for Using Spark SQL for ETL covering Introduction in AWS (aws.amazon.com).

---
💡 **Explore Related:** [AWS](./aws.md) | [Azure](./azure.md) | [Google Cloud Platform (GCP)](./GoogleCloudPlatform.md)

🔗 **See Also:** [AI Agents & MCP](./ai-agents-mcp.md) | [Ansible](./ansible.md)

