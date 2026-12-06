# AWS RDS Databases

1. [Introduction](#introduction)
2. [AWS Database Migration Service DMS](#aws-database-migration-service-dms)
3. [AWS RDS Proxy](#aws-rds-proxy)
4. [AWS Schema Conversion Tool](#aws-schema-conversion-tool)
5. [AWS Redshift](#aws-redshift)
6. [AWS Data Mesh and Batch Data Processing](#aws-data-mesh-and-batch-data-processing)
7. [AWS NoSQL DynamoDB](#aws-nosql-dynamodb)

## Introduction

- [Tutorial: Restoring a DB Instance from a DB Snapshot](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Tutorials.RestoringFromSnapshot.html)
- [Partitioning MySQL on RDS: "How We Partitioned Airbnb’s Main Database in Two Weeks"](https://medium.com/airbnb-engineering/how-we-partitioned-airbnb-s-main-database-in-two-weeks-55f7e006ff21)
- [Amazon RDS for SQL Server – Support for Windows Authentication](https://aws.amazon.com/blogs/aws/amazon-rds-for-sql-server-support-for-windows-authentication)
- [Why Support of PostgreSQL 9.5 by Amazon RDS is Such Great News](https://blog.rubyroidlabs.com/2016/04/postgresql-9-5)
- [AWS Tutorials: Create and Connect to a MySQL Database with Amazon RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_GettingStarted.CreatingConnecting.MySQL.html)
- [Working with PostgreSQL, MySQL, and MariaDB Read Replicas - Amazon](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html) Use RDS PostgreSQL cross-region Read Replicas to get data close to customers.
- [Working with an Amazon RDS DB Instance in a VPC](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_VPC.WorkingWithRDSInstanceinaVPC.html)
- [Creating a DB Instance Running the Oracle Database Engine](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_CreateDBInstance.html) In RDS, create Oracle Standard Edition 2 DB instances with the License Included model.
- [Oracle Database on the AWS Cloud: Quick Start Reference Deployment](https://aws.amazon.com/about-aws/whats-new/2016/10/oracle-database-on-the-aws-cloud-quick-start-reference-deployment)
- [besanttechnologies.com: AWS – Relational Database Service](https://www.besanttechnologies.com/amazon-web-services-relational-database)
- [Introducing the Aurora Storage Engine](https://aws.amazon.com/blogs/database/introducing-the-aurora-storage-engine)
- [sysadminxpert.com: How to Enable Slow Query Logs in AWS RDS MySQL](https://sysadminxpert.com/how-to-enable-slow-query-logs-in-aws-rds-mysql)
- [New – Create Microsoft SQL Server Instances of Amazon RDS on AWS Outposts](https://aws.amazon.com/blogs/aws/new-create-microsoft-sql-server-instances-of-amazon-rds-on-aws-outposts)
- [percona.com: The Benefits of Amazon RDS for MySQL](https://www.percona.com/blog/the-benefits-of-amazon-rds-for-mysql)
- [medium: AWS Backup Service for Amazon RDS](https://medium.com/avmconsulting-blog/aws-backup-service-for-amazon-rds-3e6f5827aa66)
- [migops.com: Is Aurora PostgreSQL really faster and cheaper than RDS PostgreSQL – Benchmarking](https://www.migops.com/blog/2021/11/26/is-aurora-postgresql-really-faster-and-cheaper-than-rds-postgresql-benchmarking)
- [==dashbird.io: [Infographic] AWS RDS from a Serverless perspective==](https://dashbird.io/blog/aws-relational-database-rds)
- [==Auditing for highly regulated industries using Amazon Aurora PostgreSQL==](https://aws.amazon.com/blogs/database/auditing-for-highly-regulated-industries-using-amazon-aurora-postgresql)
- [New Amazon RDS for MySQL & PostgreSQL Multi-AZ Deployment Option: Improved Write Performance & Faster Failover](https://aws.amazon.com/blogs/aws/amazon-rds-multi-az-db-cluster)
- [Amazon Aurora PostgreSQL blue/green deployment using fast database cloning](https://aws.amazon.com/blogs/database/amazon-aurora-postgresql-blue-green-deployment-using-fast-database-cloning)
- [Securely connect to an Amazon RDS or Amazon EC2 database instance remotely with your preferred GUI](https://aws.amazon.com/blogs/database/securely-connect-to-an-amazon-rds-or-amazon-ec2-database-instance-remotely-with-your-preferred-gui)
- [Modernize database stored procedures to use Amazon Aurora PostgreSQL federated queries, pg_cron, and AWS Lambda](https://aws.amazon.com/blogs/database/modernize-database-stored-procedures-to-use-amazon-aurora-postgresql-federated-queries-pg_cron-and-aws-lambda)
- [Let’s Architect! Architecting with Amazon DynamoDB](https://aws.amazon.com/blogs/architecture/lets-architect-architecting-with-amazon-dynamodb)
- [itnext.io: Manage Redis on AWS from Kubernetes](https://itnext.io/manage-redis-on-aws-from-kubernetes-eeadba7eb889?gi=18c5f24a06ae)
- [thenewstack.io: Diving into AWS Databases: Amazon RDS and DynamoDB Explained](https://thenewstack.io/diving-into-aws-databases-amazon-rds-and-dynamodb-explained) A look at the differences between these popular options, and between relational and nonrelational databases.

## AWS Database Migration Service DMS

- [AWS Database Migration Service](https://aws.amazon.com/blogs/aws/aws-database-migration-service)
- [Whitepaper: Migrating Your Databases to AWS](https://aws.amazon.com/dms/?audit=2019q1)
- [Replicate and transform data in Amazon Aurora PostgreSQL across multiple Regions using AWS DMS](https://aws.amazon.com/blogs/database/replicate-and-transform-data-in-amazon-aurora-postgresql-across-multiple-regions-using-aws-dms)
- [Amazon RDS for PostgreSQL Enhancements: Support for new minor versions, Logical Replication, and Amazon RDS PostgreSQL as a source for AWS DMS](https://aws.amazon.com/about-aws/whats-new/2016/09/amazon-rds-for-postgresql-enhancements-support-for-new-minor-versions-logical-replication-and-amazon-rds-postgresql-as-a-source-for-aws-dms)
- [Migrating Oracle databases with near-zero downtime using AWS DMS](https://aws.amazon.com/blogs/database/migrating-oracle-databases-with-near-zero-downtime-using-aws-dms)
- [Migrating a commercial database to open source with AWS SCT and AWS DMS](https://aws.amazon.com/blogs/database/migrating-a-commercial-database-to-open-source-with-aws-sct-and-aws-dms)
- [revenuecat.com: Replicating a postgresql cluster to redshift](https://www.revenuecat.com/blog/engineering/replicating-a-postgresql-cluster-to-redshift)

## AWS RDS Proxy

- [Amazon RDS Proxy – Now Generally Available](https://aws.amazon.com/es/blogs/aws/amazon-rds-proxy-now-generally-available) A fully managed, highly available database proxy for Amazon Relational Database Service (RDS) that makes applications more scalable, more resilient to database failures, and more secure.

## AWS Schema Conversion Tool

- [AWS Schema Conversion Tool now supports PostgreSQL as conversion target](https://aws.amazon.com/about-aws/whats-new/2016/01/aws-schema-conversion-tool-postgresql-support)
- [Creating an AWS Schema Conversion Tool Project](https://docs.aws.amazon.com/SchemaConversionTool/latest/userguide) Use SSL to connect to your source DB with the AWS Schema Conversion Tool.
- [AWS Schema Conversion Tool now supports conversions from Oracle DW and Teradata to Amazon Redshift, Embedded Code Conversion, and Cloud native Code Optimization](https://aws.amazon.com/es/about-aws/whats-new/2016/07/aws-schema-conversion-tool-now-supports-conversions-from-oracle-dw-and-teradata-to-amazon-redshift-embedded-code-conversion-and-cloud-native-code-optimization)

## AWS Redshift

- [Tutorial: Tuning Table Design](https://docs.aws.amazon.com/redshift/latest/dg/tutorials-redshift.html) you will learn how to optimize the design of your tables.

## AWS Data Mesh and Batch Data Processing
  - **(2026)** [Data Projects: Managing Data Assets at Netflix Scale](https://netflixtechblog.com/data-projects-managing-data-assets-at-netflix-scale-7ca25888591e?gi=0790a4dd71d3&source=rss----2615bd06b42e---4) 🌟 - An introduction to Data Projects, an abstraction designed to manage access governance, identity, and assets collectively at scale.

## AWS NoSQL DynamoDB

- [Easily model your app data in a NoSQL database with AWS Mobile Hub](https://aws.amazon.com/es/about-aws/whats-new/2016/06/easily-model-your-app-data-in-a-nosql-database-with-aws-mobile-hub)

  - **(2026)** [How we built Cloudflare's data platform and an AI agent on top of it](https://blog.cloudflare.com/our-unified-data-platform) 🌟 - Cloudflare introduces Town Lake, their in-house unified data platform featuring a single SQL interface, and Skipper, an AI agent enabling natural language queries over metadata, ClickHouse, and R2 logs.

## Graph Databases
  - **(2026)** [How and Why Netflix Built a Real-Time Distributed Graph: Part 3 — Querying the graph with gRPC execution API](https://netflixtechblog.com/how-and-why-netflix-built-a-real-time-distributed-graph-part-3-querying-the-graph-with-grpc-0f3468349607?source=rss----2615bd06b42e---4) 🌟 - This is the third entry of a multi-part blog series describing how Netflix built a Real-Time Distributed Graph using a gRPC execution API.

  - **(2026)** [Rapidly scaling online storage to serve over 1 billion ChatGPT users](https://openai.com/index/scaling-storage-one-billion-users-part-one) 🌟 - An architectural deep-dive into Habitat, OpenAI's distributed storage platform built to handle 70 million requests per second.

  - **(2026)** [ZGateway: Learnings from Putting a Proxy in Front of ZippyDB](https://engineering.fb.com/2026/09/03/core-infra/zgateway-proxy-zippydb-meta) 🌟 - Meta outlines the architectural evolution of ZippyDB through the implementation of ZGateway, a specialized proxy layer.

  - **(2026)** [Supabase](https://github.com/supabase/supabase) 🌟 - The open source Firebase alternative. Build complete applications using PostgreSQL.

  - **(2026)** [Announcing etcd 3.7.0-beta.0 | Kubernetes](https://kubernetes.io/blog/2026/05/20/etcd-370-beta) 🌟 - Kubernetes-centric blog post highlighting the upcoming etcd 3.7.0-beta.0 features for cluster state storage.

  - **(2026)** [Rapidly scaling online storage to serve over 1 billion ChatGPT users (Part II)](https://openai.com/index/scaling-storage-one-billion-users-part-two) 🌟 - Learn how OpenAI scaled Habitat with reliable multi-tenancy, global caching, and Azure Cosmos DB to deliver 12× faster reads for ChatGPT.

  - **(2026)** [TimeSeries Tiered Storage Journey: Kafka/Flink streams to Native Cassandra cold reads](https://netflixtechblog.com/timeseries-tiered-storage-journey-kafka-flink-streams-to-native-cassandra-cold-reads-e59d597c9d60?source=rss----2615bd06b42e---4) 🌟 - Netflix explores the evolution of its TimeSeries Abstraction platform, transitioning from Kafka and Flink for high-throughput streaming to native Cassandra for tiered cold reads.

  - **(2026)** [Keeping your databases up to date: From upstream release to you](https://blog.ovhcloud.com/en/posts/managed-database-image-updates) 🌟 - Engineering deep-dive into OVHcloud's 'Emile' automated factory for building, rehearsing, and promoting immutable managed database container images.
  - **(2026)** [Catching Account Takeovers Mid-Attack with FastPath](https://neo4j.com/blog/graph-data-science/catching-account-takeovers-mid-attack-with-fastpath) 🌟 - Hands-on technical walkthrough using Neo4j Aura Graph Analytics' FastPath temporal node embeddings to detect multi-step account takeovers in real time.
  - **(2026)** [A Walkthrough of Neo4j Virtual Graph on Amazon S3 Tables](https://neo4j.com/blog/auradb/a-walkthrough-of-neo4j-virtual-graph-on-amazon-s3-tables) 🌟 - Detailed technical walkthrough of querying Apache Iceberg tables in Amazon S3 Tables via zero-ETL Neo4j Virtual Graph deterministic Cypher-to-SQL translation.
  - **(2026)** [Neo4j Virtual Graph is now generally available](https://neo4j.com/blog/news/neo4j-virtual-graph-is-now-generally-available) 🌟 - General availability announcement for Neo4j Virtual Graph on Aura across AWS, Azure, and GCP, enabling zero-ETL Cypher/GQL queries over cloud data warehouses.
  - **(2026)** [Euler meets Codd](https://neo4j.com/blog/developer/euler-meets-codd) 🌟 - Technical walkthrough of querying relational tables in Databricks, Snowflake, and BigQuery using Cypher/GQL via Neo4j Virtual Graph, with a fraud-detection example.

## ClickHouse
  - **(2026)** [How Reflect Energy scaled real-time analytics with ClickHouse®](https://www.scaleway.com/en/blog/how-reflect-energy-went-from-seconds-to-milliseconds-with-scaleway-data-warehouse-for-clickhouser) 🌟 - Production case study on migrating multi-billion-row energy time-series aggregations from PostgreSQL to Scaleway Data Warehouse for ClickHouse®.

## DuckDB
  - **(2026)** [Get Started with GPU-Accelerated DuckDB Analytics Using the Sirius Core Extension](https://developer.nvidia.com/blog/get-started-with-gpu-accelerated-duckdb-analytics-using-the-sirius-core-extension) 🌟 - Hands-on guide to installing and running the open-source Sirius DuckDB 2.0 core extension for transparent GPU-accelerated SQL analytics.

## Google Data Cloud
  - **(2026)** [What's new with Google Data Cloud](https://cloud.google.com/blog/products/data-analytics/whats-new-with-google-data-cloud) 🌟 - Comprehensive Google Data Cloud release roundup featuring BigQuery SQL-native RAG, Apache Iceberg FGAC, AlloyDB BM25 hybrid search, and ADK/LangGraph agent observability.

## Datasette
  - **(2026)** [Datasette in WebAssembly using Datasette Lite (Datasette Advent Day 4)](https://simonwillison.net/2026/Dec/4/datasette-lite) 🌟 - Technical walkthrough of running the full server-side Datasette Python web app inside the browser via WebAssembly, Pyodide, and a Service Worker architecture.

## SQLite
  - **(2026)** [sqlite3_rsync: Database Remote-Copy Tool For SQLite](https://simonwillison.net/2026/Nov/26/sqlite3-rsync) 🌟 - Technical overview of SQLite's sqlite3_rsync utility for live, space-efficient incremental database replication and snapshots over SSH.
