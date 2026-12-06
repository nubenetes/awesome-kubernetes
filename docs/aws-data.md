# AWS Big Data

1. [Introduction](#introduction)
2. [AWS Data Lake](#aws-data-lake)
3. [AWS Data Pipeline (aka Big Data Pipelines or Data Streams)](#aws-data-pipeline-aka-big-data-pipelines-or-data-streams)

## Introduction

- [aws.amazon.com/big-data](https://aws.amazon.com/big-data/datalakes-and-analytics)
- [blogs.aws.amazon.com/bigdata](https://aws.amazon.com/blogs/big-data)
- [Querying Amazon Kinesis Streams Directly with SQL and Spark Streaming](https://aws.amazon.com/blogs/big-data/querying-amazon-kinesis-streams-directly-with-sql-and-spark-streaming)
- [Using Spark SQL for ETL](https://aws.amazon.com/blogs/big-data/using-spark-sql-for-etl)
- [whizlabs.com: AWS Kinesis vs Kafka Apache](https://www.whizlabs.com/blog/kinesis-vs-kafka)

## AWS Data Lake

- [Building a Data Lake on AWS](https://aws.amazon.com/solutions/guidance/data-lakes-on-aws) AWS provides a highly scalable, flexible, secure, and cost-effective solution for your organization to build a Data Lake – a data repository for both structured and unstructured data that is designed to be easily accessible for on-demand data analytics enabling you to answer questions as they arise.
  - **(2026)** [Amazon Aurora PostgreSQL now supports direct querying of Apache Iceberg and Parquet data in your data lake](https://aws.amazon.com/blogs/aws/amazon-aurora-postgresql-now-supports-direct-querying-of-apache-iceberg-and-parquet-data-in-your-data-lake) 🌟 - Amazon Aurora PostgreSQL extends its query engine to directly query Apache Iceberg and Parquet formats natively stored in S3 data lakes.
  - **(2026)** [Amazon S3 Tables now offer managed migration of Apache Hive tables to Apache Iceberg](https://aws.amazon.com/blogs/aws/amazon-s3-tables-now-offer-managed-migration-of-apache-hive-tables-to-apache-iceberg) 🌟 - API-driven managed migration (`s3tables:StartTableMigration`) converting AWS Glue Parquet Hive tables into Apache Iceberg tables in Amazon S3 Tables with zero ETL pipelines or provisioned compute.

## AWS Data Pipeline (aka Big Data Pipelines or Data Streams)

- [AWS Data Pipeline](https://aws.amazon.com/glue)
- [AWS Data Pipeline Documentation](https://docs.aws.amazon.com/data-pipeline)
- [medium: No-Code Data Collect API on AWS](https://medium.com/@dima.statz_89242/no-code-data-collect-api-on-aws-d79e3681d204) A No-Code Data Collections mechanism for Big Data Pipelines on AWS.
- [AWS Big Data Blog: Category - AWS Data Pipeline](https://aws.amazon.com/blogs/big-data/category/analytics/aws-data-pipeline)
  - **(2026)** [AWS Glue 6.0 now available with 30% lower price and full Apache Iceberg v3 support](https://aws.amazon.com/blogs/aws/aws-glue-6-0-now-available-with-30-lower-price-and-full-apache-iceberg-v3-support) 🌟 - AWS Glue 6.0 launches with a significant 30% cost reduction and native, deep integration with Apache Iceberg v3 for data lakes.

## Amazon DynamoDB
  - **(2026)** [Amazon DynamoDB now supports real-time vector search at any scale](https://aws.amazon.com/blogs/aws/amazon-dynamodb-now-supports-real-time-vector-search-at-any-scale) 🌟 - Amazon DynamoDB introduces native real-time vector search capabilities for hyperscale AI applications.

## Amazon Athena
  - **(2026)** [AWS integra DuckDB en Athena para acelerar hasta el doble las consultas de datos para IA](https://www.datacentermarket.es/inteligencia-artificial/aws-integra-duckdb-en-athena-para-acelerar-hasta-el-doble-las-consultas-de-datos-para-ia) 🌟 - AWS presenta Amazon Athena impulsado por DuckDB en versión preview para cargas de trabajo agénticas, logrando consultas hasta 2 veces más rápidas y un 50% más económicas en conjuntos de datos de más de 100 GB, junto a DuckDB Scales, soporte para Apache Arrow/ADBC, Iceberg v3 y futura integración en EMR y Redshift.

## AWS Data and AI Agents
  - **(2026)** [AWS helps agents do more with your data](https://aws.amazon.com/blogs/aws/aws-helps-agents-do-more-with-your-data) 🌟 - AWS re:Invent 2026 launch introducing AWS Context enterprise context graphs, Aurora PostgreSQL branching/data groups, zero-ETL S3 Tables Iceberg replication, and Athena powered by DuckDB.
