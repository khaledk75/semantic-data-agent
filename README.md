# Semantic Data Agent — V2

A personal Data Engineering and Generative AI project combining structured sales analytics with Retrieval-Augmented Generation (RAG) in a single agent.

## Features

### V1 — Semantic analytics

- CSV ingestion into BigQuery and dimensional modeling with dbt Core.
- Custom YAML-based semantic layer: business metrics, dimensions and filters.
- Structured LLM plans, deterministic SQL generation and parameterized queries.
- Native Gemini function calling and controlled Python tool orchestration.
- Natural-language answers, tabular results and generated SQL in Streamlit.

### V2 — Document retrieval and generation

- Ingestion of fictional audiovisual catalog documents, with source metadata.
- Word-based chunking (45 words, 10-word overlap).
- Text embeddings with `gemini-embedding-001` (768 dimensions).
- Local FAISS index using normalized vectors for cosine similarity.
- Lexical retrieval using BM25, combined with vector retrieval via Reciprocal Rank Fusion (RRF).
- Gemini-based reranking, grounded answer generation and validated source identifiers.
- Unified tool routing for sales analytics, metric definitions and audiovisual document search.

## Architecture

```mermaid
flowchart TD
    UI[Streamlit] --> Router[Gemini tool calling]
    Router --> Orchestrator[Python orchestrator]
    Orchestrator -->|query_data| Planner[Gemini planner / JSON]
    Orchestrator -->|get_catalog| Catalog[YAML metric and dimension definitions]
    Orchestrator -->|search_documents| Hybrid[FAISS + BM25]
    Orchestrator -->|No supported tool| Refusal[Unsupported question]
    Planner --> SQL[Python SQL builder]
    Catalog -. Semantic definitions .-> SQL
    SQL --> BQ[BigQuery]
    BQ --> Response[Gemini response generator]
    Catalog --> Response
    Hybrid --> Fusion[RRF fusion]
    Fusion --> Rerank[Gemini reranker]
    Rerank --> RAGAnswer[Gemini grounded answer]
    RAGAnswer --> Citations[Python citation validation]
    Response --> UI
    Citations --> UI
    Refusal --> UI
```

### Offline data preparation

```mermaid
flowchart LR
    CSV[Sales CSV files] --> Load[Python batch ingestion]
    Load --> RAW[BigQuery raw dataset]
    RAW --> DBT[dbt transformations and tests]
    DBT --> MART[Analytics mart]
    Docs[JSON audiovisual catalog] --> Chunks[Loader and chunker]
    Chunks --> Embed[Gemini text embeddings]
    Embed --> Index[FAISS index and chunk metadata]
```

## Technology stack

Python 3.12, BigQuery, dbt Core, Google Gemini API, FAISS, NumPy, BM25, Streamlit, YAML, Git, GitHub and unittest.

## Project structure

```text
semantic-data-agent/
├── app.py
├── config/
├── data/
│   └── documents/catalog.json
├── dbt_project/
├── scripts/
├── semantic/sales.yml
├── src/
│   ├── ingestion/
│   ├── warehouse/
│   ├── semantic/
│   ├── llm/
│   ├── agent/
│   └── rag/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting started

Prerequisites: Python 3.12, Google Cloud CLI, a Google Cloud project with BigQuery enabled and a Gemini API key. The BigQuery datasets use the EU location. Permissions and API quotas must allow the relevant operations.

From a fresh checkout:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
chmod 600 .env
```

Fill in `BIGQUERY_PROJECT_ID` and `GEMINI_API_KEY` in the local `.env`. Configure the LLM and embedding models in `config/settings.yml`.

Configure Google Cloud Application Default Credentials:

```bash
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

### Build the analytics warehouse

```bash
python src/ingestion/load_bigquery.py
export BIGQUERY_PROJECT_ID=$(python -c 'from dotenv import dotenv_values; print(dotenv_values(".env")["BIGQUERY_PROJECT_ID"])')
dbt build --project-dir dbt_project --profiles-dir dbt_project
```

### Build the RAG index

```bash
python -m scripts.test_embeddings
python -m scripts.test_vector_store
```

The first command embeds the chunks and writes `artifacts/rag/embeddings.json`. The second creates `index.faiss` and `metadata.json` in the same folder. Rebuild the index when the catalog, chunking or embedding model changes. Generated artifacts are excluded from Git; load only trusted local FAISS indexes.

### Run the application

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open <http://127.0.0.1:8501> in a browser.

## Example questions

| Question | Tool | Expected result |
|---|---|---|
| Quel est le chiffre d'affaires total ? | `query_data` | 1,168.60 EUR |
| Quel est le chiffre d'affaires à Paris en novembre 2026 ? | `query_data` | 619.70 EUR |
| Quels indicateurs de ventes sont disponibles ? | `get_catalog` | Metrics and dimensions |
| Comment s'appelle l'IA dans Station 47 ? | `search_documents` | Hélios, with sources |
| Quel film mentionne ORION-9 ? | `search_documents` | Le Dernier Signal, with sources |
| Qui est le réalisateur de Station 47 ? | `search_documents` | Insufficient information |

All sales records and audiovisual titles are fictional training data.

## Automated tests

```bash
python -m unittest discover -s tests -v
```

19 automated tests (8 analytics, 11 RAG) cover SQL parameterization, invalid metrics, tool dispatch, ingestion, chunking, vector index persistence, hybrid retrieval, source validation and unsupported questions. External services are simulated in the automated tests; separate scripts exercise the actual cloud APIs.

## Security and limitations

- SQL is constructed from authorized semantic definitions; the LLM does not execute arbitrary SQL.
- Queries are parameterized and available tools are restricted. Production-grade IAM and authentication are not implemented.
- RAG source identifiers are checked against retrieved chunks, but factual correctness and citation relevance are not guaranteed.
- Local, small fictional catalog; JSON ingestion only, with full index rebuilding.
- One selected tool per question; no persistent conversational memory.
- API availability and free-tier quotas can affect execution.
- Secrets and generated artifacts are excluded from version control.

## Roadmap

- [x] V1 — Semantic analytics agent
- [x] V2 — RAG and hybrid search
- [ ] V3 — LangChain, LangGraph and FastAPI
- [ ] V4 — Airflow and LLMOps

## Author

Khaled Krim — Data Engineer

Personal training project focused on Data Engineering, Generative AI and AI application architecture. Not a production client deployment.
