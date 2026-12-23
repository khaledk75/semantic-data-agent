# Semantic Data Agent — V3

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

### V3 — Orchestration and REST API

- LangChain tools wrap the three existing Python capabilities while reusing the V1/V2 business logic.
- LangGraph implements conditional routing to the selected tool or the unsupported-question path. Gemini still selects the tool.
- FastAPI exposes the agent as a local HTTP service with validated request bodies and structured JSON responses.
- Streamlit is now an HTTP client, independent of the agent's implementation and credentials.

## Architecture

```mermaid
flowchart TD
    UI[Streamlit on port 8501] -->|POST /ask| API[FastAPI on port 8000]
    API --> Service[Python agent service]
    Service --> Graph[LangGraph workflow]
    Graph --> Router[Gemini tool calling]
    Router --> Choice{Conditional path}
    Choice -->|query_data| Q[LangChain: query_data]
    Choice -->|get_catalog| C[LangChain: get_catalog]
    Choice -->|search_documents| D[LangChain: search_documents]
    Choice -->|No supported tool| Refusal[Unsupported response]
    Q --> Planner[Gemini planner / JSON]
    Planner --> SQL[Python SQL builder]
    SQL --> BQ[BigQuery]
    C --> Catalog[YAML metric and dimension definitions]
    D --> Hybrid[FAISS + BM25]
    Hybrid --> Fusion[RRF fusion]
    Fusion --> Rerank[Gemini reranker]
    Rerank --> RAGAnswer[Gemini answer and source validation]
    BQ --> Response[Python responder / Gemini]
    Catalog --> Response
    RAGAnswer --> Response
    Refusal --> Response
    Response -->|JSON response| API
    API -->|HTTP response| UI
```

The LangChain wrappers delegate execution to the existing Python tool executor. LangGraph routes a single tool call; the responder formats the result after the graph finishes. For RAG, the generated answer and validated sources are preserved rather than generated a second time.

See [V3 architecture](docs/Semantic_Data_Agent_V3_Architecture.pdf) and [V2 architecture](docs/Semantic_Data_Agent_V2_Architecture.pdf) for additional diagrams.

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

Python 3.12, BigQuery, dbt Core, Google Gemini API, FAISS, NumPy, BM25, LangChain, LangGraph, FastAPI, Uvicorn, Streamlit, Pydantic, Requests, HTTPX, YAML, Git, GitHub and unittest.

## Project structure

```text
semantic-data-agent/
├── app.py                     # Streamlit HTTP client
├── api.py                     # FastAPI HTTP endpoints
├── docs/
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
│   │   ├── router.py
│   │   ├── orchestrator.py
│   │   ├── langchain_tools.py
│   │   ├── graph.py
│   │   ├── responder.py
│   │   └── service.py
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

Start the backend and frontend in two terminals from the project root, with the virtual environment activated in each.

**Terminal 1 — FastAPI**

```bash
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Streamlit**

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open <http://127.0.0.1:8501> to chat with the agent, or <http://127.0.0.1:8000/docs> to test the API interactively.

### REST API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness and version (does not contact cloud services) |
| POST | `/ask` | Submit a question and receive the agent result as JSON |
| GET | `/docs` | Interactive OpenAPI documentation |

```bash
curl -sS http://127.0.0.1:8000/health
curl -sS -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Quel film mentionne ORION-9 ?"}'
```

The response contains the original question, selected tool, status, answer, and applicable SQL, results or sources. Decimal values are serialized as strings to preserve precision. Empty or whitespace-only questions return HTTP 422; unhandled execution errors return HTTP 500 with a generic client-facing message. A well-formed question outside the supported domains returns HTTP 200 with an unsupported agent result.

Both servers are intended to run locally. Keep the backend bound to loopback; authentication and remote deployment are outside V3.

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

24 automated tests (8 analytics, 11 RAG and 5 HTTP API) were validated. They cover semantic query controls, tool dispatch, ingestion and chunking, retrieval, citation validation, API liveness, decimal serialization, input validation and error handling. The automated tests do not require live cloud calls. Separate smoke and integration scripts validate LangChain, LangGraph and the actual cloud-backed agent.

```bash
python -m scripts.test_langchain
python -m scripts.test_langchain_tools
python -m scripts.test_langgraph
python -m scripts.test_unified_agent "Quel film mentionne ORION-9 ?"
```

## Security and limitations

- SQL is constructed from authorized semantic definitions; the LLM does not execute arbitrary SQL.
- Queries are parameterized and available tools are restricted. Production-grade IAM and authentication are not implemented.
- RAG source identifiers are checked against retrieved chunks, but factual correctness and citation relevance are not guaranteed.
- Local, small fictional catalog; JSON ingestion only, with full index rebuilding.
- One selected tool per question; no persistent conversational memory.
- The agent initializes clients for each request and uses a small local index. No production-grade retry, monitoring or evaluation pipeline yet.
- Local API without authentication, rate limiting or deployment hardening.
- API availability and free-tier quotas can affect execution.
- Secrets and generated artifacts are excluded from version control.

## Roadmap

- [x] V1 — Semantic analytics agent
- [x] V2 — RAG and hybrid search
- [x] V3 — LangChain, LangGraph and FastAPI
- [ ] V4 — Airflow and LLMOps

## Author

Khaled Krim — Data Engineer

Personal training project focused on Data Engineering, Generative AI and AI application architecture. Not a production client deployment.
