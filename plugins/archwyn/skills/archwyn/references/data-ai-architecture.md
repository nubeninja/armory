# Data, AI and Modern Application Architecture

Data platforms, lakes and lakehouses, ETL/ELT, streaming, governance and security, ML infrastructure, generative AI infrastructure, LLM deployment, GPUs, RAG, vector databases, AI platform engineering, MLOps and LLMOps.

> Version-sensitive: AI model catalogues, regional availability, quotas, GPU instance availability and pricing change monthly. Verify with provider docs before naming specific models, regions or capacities.

## Contents
1. Data platform architecture choices
2. Lakehouse reference architecture
3. Ingestion: ETL, ELT, CDC
4. Streaming architecture
5. Data governance and security
6. ML infrastructure and MLOps
7. Generative AI architecture
8. RAG architecture
9. Vector databases
10. LLM deployment and GPU infrastructure
11. LLMOps, evaluation and safety
12. AI platform engineering
13. Data and AI design checklist

---

## 1. Data platform architecture choices

| Pattern | Description | Fit |
|---|---|---|
| Cloud data warehouse | Structured analytics in a managed warehouse (BigQuery, Redshift, Snowflake, Fabric warehouse, Synapse) | BI-centric, SQL-first teams |
| Data lake | Raw files in object storage with catalogs (S3/ADLS/GCS + Glue/Purview/Dataplex) | Large, varied data; data science |
| Lakehouse | Open table formats (Apache Iceberg, Delta Lake, Apache Hudi) on object storage, with warehouse-like ACID tables and multiple engines (Spark, Trino, Databricks, Snowflake, BigQuery BigLake, Athena, Fabric OneLake) | Unifying BI and ML; avoiding engine lock-in |
| Data mesh | Organizational model: domain-owned data products, self-serve platform, federated governance | Large orgs with domain teams; it is an operating model, not a technology |

Selection drivers: workloads (BI, ML, streaming), data volume and velocity, skills (SQL vs Spark), openness requirements, existing ecosystem (Microsoft, Databricks, Snowflake), cost model (capacity vs on-demand), governance needs.

## 2. Lakehouse reference architecture

```
Sources (OLTP DBs, SaaS, files, events, IoT)
  → Ingestion (batch ELT tools, CDC, streaming)
  → Storage (object storage, open table format)
      Bronze/raw → Silver/cleaned, conformed → Gold/business-ready (medallion)
  → Processing (Spark, SQL engines, dbt transformations, streaming engines)
  → Serving (BI semantic layer, feature store, APIs, reverse ETL, vector index)
Cross-cutting: catalog and lineage, data quality, access control, encryption, observability, cost management, orchestration (Airflow/MWAA/Cloud Composer, Dagster, Data Factory, Step Functions)
```

## 3. Ingestion: ETL, ELT, CDC

- **ELT** (load raw then transform in the warehouse/lakehouse with dbt or SQL) is the modern default for analytics; **ETL** still fits when data must be filtered/masked before landing (privacy) or for legacy tools.
- **CDC** from databases: Debezium, AWS DMS, Datastream (GCP), Azure Data Factory/Fabric mirroring, vendor tools. Handle schema evolution, ordering, deletes, and backfills.
- Managed connectors: Fivetran, Airbyte, provider-native (AppFlow, Data Factory, Data Fusion/Datastream).
- Data quality: tests at each layer (dbt tests, Great Expectations/Soda), contracts between producers and consumers.

## 4. Streaming architecture

- Platforms: Apache Kafka (self-managed, MSK, Confluent Cloud, Event Hubs Kafka endpoint, Google Managed Service for Apache Kafka), Kinesis Data Streams, Pub/Sub, Event Hubs.
- Processing: Apache Flink (Managed Service for Apache Flink, Confluent Flink), Spark Structured Streaming, Dataflow (Beam), Kafka Streams, Stream Analytics.
- Design: partitioning key for ordering and parallelism, retention, exactly-once vs at-least-once semantics (and idempotent sinks), schema registry (Avro/Protobuf/JSON Schema) with compatibility rules, dead-letter topics, consumer lag monitoring, replay strategy.
- Lambda vs Kappa: prefer a single streaming path (Kappa) with replayable logs when feasible; batch + stream where reprocessing at scale is cheaper in batch.

## 5. Data governance and security

- Catalog and lineage: AWS Glue Data Catalog + Lake Formation / DataZone (SageMaker Unified Studio), Microsoft Purview, Dataplex Universal Catalog, Unity Catalog (Databricks, open-sourced), OpenMetadata, DataHub.
- Access control: fine-grained (row/column-level, tag-based), central policies, attribute-based access; avoid granting raw bucket access to analysts.
- Privacy: classification and discovery (Macie, Purview, Sensitive Data Protection), masking/tokenization, pseudonymization, retention and deletion (GDPR right to erasure), data residency.
- Security: encryption (CMK where required), private endpoints, VPC Service Controls/data perimeters, audit logs on data access.
- Data ownership: data owners and stewards per domain; data contracts; SLAs for freshness and quality.

## 6. ML infrastructure and MLOps

Components: feature store (SageMaker Feature Store, Vertex AI Feature Store, Feast, Databricks), experiment tracking (MLflow), training infrastructure (managed training jobs, Kubernetes with Kubeflow/Ray), model registry, CI/CD for models, serving (managed endpoints, KServe, Ray Serve, BentoML), monitoring (data drift, prediction drift, performance).

MLOps maturity: manual → automated training pipelines → CI/CD for pipelines with automated retraining and monitoring. Version data, code and models; reproducible pipelines; approval gates for promotion; lineage from data to model to prediction.

## 7. Generative AI architecture

Choose the simplest approach that meets quality requirements:
1. **Prompting** with a capable hosted model (Bedrock, Azure OpenAI/AI Foundry, Vertex AI, Anthropic API, others).
2. **RAG** to ground answers in enterprise data (section 8).
3. **Tool use / agents** when the model must act (call APIs, query systems) with strict permissioning.
4. **Fine-tuning** when style/format or domain adaptation can't be achieved by prompting/RAG and you have quality data and evals.
5. **Self-hosting open-weight models** when data control, cost at very high volume, latency, or offline needs justify GPU operations.

Reference architecture:
```
Users/apps → API gateway (authN/Z, rate limits, quotas per tenant)
  → Orchestration service (prompt templates, routing, tools, guardrails)
      → Retrieval (vector + keyword search over indexed enterprise content, with document ACLs)
      → Model gateway (provider abstraction, fallback, caching, token accounting)
          → Hosted models (managed APIs via private endpoints) / self-hosted (vLLM, TGI, Triton on GPU nodes)
  → Guardrails (input/output filtering, PII redaction, grounding checks)
  → Observability (traces of prompts/responses with redaction, latency, token cost, evals)
```
Considerations: data handling terms of the model provider (training use, retention, residency), private connectivity, tenant isolation, cost per request, latency, fallback models, prompt and model versioning.

## 8. RAG architecture

Pipeline:
1. **Ingest:** connectors to sources (SharePoint, Confluence, S3, databases), capture ACLs/metadata.
2. **Parse and chunk:** layout-aware parsing (tables, PDFs), chunk by semantic structure (headings) with overlap; keep source references.
3. **Embed:** choose an embedding model (quality, dimensions, languages, cost); version embeddings; re-embed on model change.
4. **Index:** vector store with metadata filters; hybrid search (vector + BM25 keyword); optional reranker.
5. **Retrieve:** query rewriting, filters by user permissions (security trimming), top-k with reranking.
6. **Generate:** grounded prompt with citations; instruct to say "not found" when context is insufficient.
7. **Evaluate:** retrieval metrics (recall@k, MRR) and answer metrics (faithfulness/groundedness, relevance, correctness) on a curated test set; human review samples.

Managed options: Bedrock Knowledge Bases, Azure AI Search (with integrated vectorization), Vertex AI Search / RAG Engine. Self-built: LangChain/LlamaIndex/Haystack or custom code with a vector store.

Common failures: stale indexes, missing ACL enforcement (data leakage across users), poor chunking of tables, no evaluation set, prompt injection via retrieved documents.

## 9. Vector databases

| Option | Notes |
|---|---|
| PostgreSQL + pgvector (RDS/Aurora, Azure PostgreSQL, Cloud SQL/AlloyDB) | Good default when you already run Postgres and scale is moderate; transactional consistency with app data |
| OpenSearch / Elasticsearch | Hybrid keyword + vector search in one engine |
| Azure AI Search, Vertex AI Vector Search, Bedrock-managed stores, S3 Vectors (newer AWS option; verify) | Managed, integrated with provider AI services |
| Dedicated vector DBs (Pinecone, Weaviate, Qdrant, Milvus) | High scale, advanced features; another system to operate/buy |
| BigQuery, Snowflake, Databricks vector search, MongoDB Atlas, Redis, Cosmos DB | Vector search inside existing data platforms |

Choose on: scale (vectors, QPS), filtering needs, hybrid search, latency, operational model, existing stack, cost. Don't introduce a new database without need.

## 10. LLM deployment and GPU infrastructure

- Serving engines: vLLM, Hugging Face TGI, NVIDIA Triton/TensorRT-LLM, SGLang; on Kubernetes with KServe or Ray Serve; or managed endpoints.
- GPU capacity: availability is regional and constrained; plan reservations (capacity blocks, reservations, committed use) early; check quotas.
- Kubernetes GPU setup: GPU node pools with taints, NVIDIA device plugin / GPU Operator, MIG or time-slicing for sharing, node autoscaling with scale-to-zero for bursty workloads, model weights cached on fast storage, topology-aware scheduling for multi-GPU.
- Sizing: model size and precision (FP16/BF16/FP8/INT4 quantization) determine GPU memory; KV cache for context length and concurrency; benchmark throughput (tokens/s) and latency with realistic prompts. Do not state throughput numbers without a benchmark.
- Cost comparison: managed API token pricing vs self-hosted GPU-hours at expected utilization; self-hosting pays off only at sustained high utilization or for control requirements. Model it (`finops.md`).

## 11. LLMOps, evaluation and safety

- Prompt/version management, evaluation datasets, automated evals in CI (regression on quality, safety, cost, latency), A/B tests, human feedback loops.
- Observability: traces of chains/agents, token usage and cost per tenant, latency, error rates, eval scores (Langfuse, Arize Phoenix, OpenTelemetry GenAI semantic conventions, provider tools).
- Safety and security: OWASP Top 10 for LLM Applications (prompt injection, sensitive information disclosure, supply chain, data and model poisoning, improper output handling, excessive agency, system prompt leakage, vector and embedding weaknesses, misinformation, unbounded consumption; check the current edition), provider guardrails, least-privilege tools for agents, human approval for consequential actions, output validation before execution, rate limits and budgets.
- Governance: NIST AI RMF, ISO/IEC 42001, EU AI Act obligations depending on use case and role (verify applicability with legal counsel).

## 12. AI platform engineering

An internal AI platform provides: model gateway (approved models, keys, quotas, logging, fallback), shared RAG ingestion and vector infrastructure with ACL enforcement, evaluation tooling, prompt registry, GPU pools with scheduling and cost allocation, templates (golden paths) for common AI app types, and policy (data classification rules for what may be sent to which model). Treat it as a product (`platform-engineering.md`).

## 13. Data and AI design checklist

- [ ] Use cases, users and success metrics defined (including quality metrics for AI).
- [ ] Data sources, classification, residency and ownership documented.
- [ ] Simplest viable AI approach chosen (prompting → RAG → agents → fine-tune → self-host).
- [ ] Access control enforced end to end (including retrieval security trimming).
- [ ] Evaluation set and automated evals exist before launch.
- [ ] Guardrails, prompt injection mitigations, output validation.
- [ ] Cost model with token/GPU drivers and per-tenant budgets.
- [ ] Observability for data pipelines and AI interactions with PII redaction.
- [ ] Provider data handling terms reviewed.
