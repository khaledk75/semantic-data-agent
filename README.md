# Semantic Data Agent — V4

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

### V4 — Data orchestration and LLMOps

- Apache Airflow 3 in a separate Python environment orchestrates warehouse ingestion, dbt transformations and tests, RAG index rebuilding, and agent evaluation.
- A five-question golden dataset checks actual model routing, a reference sales metric, expected documentary answers and sources, and unsupported-question behavior.
- Structured local JSONL telemetry records tool selection, status, latency, errors, SDK call counts, reported token usage and retries.
- Bounded Gemini retry logic handles selected temporary HTTP failures with exponential backoff; invalid requests are not retried.
- 27 automated tests validated, plus live smoke tests and manually triggered DAG runs.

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

See [V4 orchestration and LLMOps](docs/Semantic_Data_Agent_V4_Architecture.pdf), [V3 architecture](docs/Semantic_Data_Agent_V3_Architecture.pdf) and [V2 architecture](docs/Semantic_Data_Agent_V2_Architecture.pdf) for additional diagrams.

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

Python 3.12, BigQuery, dbt Core, Google Gemini API, FAISS, NumPy, BM25, LangChain, LangGraph, FastAPI, Uvicorn, Streamlit, Pydantic, Requests, HTTPX, Apache Airflow, YAML, Git, GitHub and unittest.

## Project structure

```text
semantic-data-agent/
├── app.py                     # Streamlit HTTP client
├── api.py                     # FastAPI HTTP endpoints
├── docs/
├── config/
├── data/
│   ├── documents/catalog.json
│   └── evaluation/questions.json
├── dbt_project/
├── orchestration/dags/
│   ├── warehouse_pipeline.py
│   ├── rag_pipeline.py
│   └── evaluation_pipeline.py
├── scripts/
│   ├── start_airflow.sh
│   ├── evaluate_agent.py
│   └── monitor_agent.py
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
│   │   ├── service.py
│   │   ├── telemetry.py
│   │   └── usage.py
│   └── rag/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-airflow.txt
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

Both servers are intended to run locally. Keep the backend bound to loopback; authentication and remote deployment are outside the scope of this local prototype.

## Airflow orchestration

Airflow runs in a dedicated virtual environment so that its dependency constraints do not conflict with the agent, dbt or the LLM SDK.

Install the pinned Airflow environment separately from the agent:

```bash
python3 -m venv ~/.venvs/semantic-data-agent-airflow
~/.venvs/semantic-data-agent-airflow/bin/python -m pip install "apache-airflow==3.4.1" \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt"
```

The versioned `requirements-airflow.txt` records the installed Airflow environment. Do not install it in the agent environment.

From the project root:

```bash
mkdir -p orchestration/dags artifacts/airflow
bash scripts/start_airflow.sh
```

Open <http://127.0.0.1:8080>. Use the local administrator credentials generated by Airflow. The startup script activates the Airflow environment, configures the DAG directory and local runtime directory, disables bundled examples, and binds the API server to loopback. Keep the local credentials, database and logs outside Git.

| DAG ID | Tasks | Purpose |
|---|---|---|
| `sda_warehouse_pipeline` | `load_bigquery` → `dbt_build` | Reload fictional CSV data and build/test the analytical models |
| `sda_rag_pipeline` | `generate_embeddings` → `build_vector_index` | Re-embed the catalog and rebuild the FAISS index |
| `sda_evaluation_pipeline` | `evaluate_agent` | Run five live quality reference cases; fail if a case fails |

```mermaid
flowchart TD
    Airflow[Airflow standalone] --> Warehouse[Warehouse DAG]
    Airflow --> RAG[RAG DAG]
    Airflow --> Eval[Evaluation DAG]
    Warehouse --> Load[Load CSV into BigQuery]
    Load --> DBT[dbt build and data tests]
    RAG --> Embeddings[Generate document embeddings]
    Embeddings --> FAISS[Build FAISS index and metadata]
    Eval --> Checks[Run five live reference questions]
    Checks --> Report[Evaluation report and exit code]
```

All three DAGs use `schedule=None`, `catchup=False` and one active run per DAG. Enable and trigger them manually; no recurring cloud workload is scheduled. Run the warehouse and RAG pipelines before evaluation if data or the index needs refreshing. The tasks invoke the project interpreter under `.venv`, not the Airflow interpreter. Do not query the agent while its index is being rebuilt; index replacement is not atomic. The ingestion task replaces the fictional raw tables.

The same three services can be started from separate VS Code tasks if desired. Only one Airflow instance is necessary.

## LLMOps

### Evaluation

The golden dataset lives at `data/evaluation/questions.json`. To run it without Airflow or an HTTP server, activate the agent environment and execute:

```bash
python -m scripts.evaluate_agent
```

The evaluator calls the real agent and compares the returned tool, status, reference metric and documentary answer/source checks. It writes the most recent report to `artifacts/evaluation/latest.json` and returns a non-zero process exit code if any case fails. All five cases passed in a validated run, both directly and via Airflow. A transient 503 also caused an earlier evaluation run to fail as expected. Five cases are a small regression suite, not a statistically reliable estimate of accuracy.

### Monitoring and usage

Each request handled by the agent service appends a local event to `artifacts/monitoring/requests.jsonl`. The events contain timestamps, selected tool, result status, latency, error type and code, and usage counters. They do not contain the question, answer or API key. To aggregate the log:

```bash
python -m scripts.monitor_agent
```

The report includes the number of requests, tool distribution, success/error/unsupported counts, mean and maximum latency, error rate, SDK invocation counts, reported generation tokens, reported embedding tokens when available, and retry counts.

Generation usage can include input, output and thinking tokens. Missing usage metadata is distinguished by coverage counters; zero reported embedding tokens does not imply free or zero-token embedding calls. The report is cumulative, including older events without usage counters. It is not a billing report, and background index-build usage is not captured in per-request telemetry.

### Retry

`src/llm/retry.py` performs up to three SDK calls for an individual generation or embedding operation when an eligible temporary HTTP error occurs (including HTTP 503). It waits two and four seconds before successive retries, logs the retry, and propagates the final error if attempts are exhausted. The SDK's internal retries are disabled for these clients to avoid multiplying attempts. Invalid requests are not retried. The retry behavior is validated offline with simulated errors; live retries occur only if an actual eligible error occurs.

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

27 automated tests (8 analytics, 11 RAG, 5 HTTP API and 3 retry behavior tests) were validated. They cover semantic query controls, tool dispatch, ingestion and chunking, retrieval, citation validation, API liveness, decimal serialization, input validation, error handling, successful retry after temporary failure, retry exhaustion and rejection of non-retryable errors. The automated tests do not require live cloud calls. Separate smoke and integration scripts validate LangChain, LangGraph and the actual cloud-backed agent.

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
- The agent initializes clients for each request and uses a small local index. The local monitoring, rule-based evaluation and bounded retry mechanisms are proof-of-concept features, not production-grade observability or availability guarantees.
- Airflow standalone uses a local metadata database. DAGs are manually triggered and do not implement production-grade scheduling, atomic index publishing, alerting or distributed execution.
- Local API without authentication, rate limiting or deployment hardening.
- API availability and free-tier quotas can affect execution.
- Secrets and generated artifacts are excluded from version control.

## Roadmap

- [x] V1 — Semantic analytics agent
- [x] V2 — RAG and hybrid search
- [x] V3 — LangChain, LangGraph and FastAPI
- [x] V4 — Airflow and LLMOps

## Author

Khaled Krim — Data Engineer

Personal training project focused on Data Engineering, Generative AI and AI application architecture. Not a production client deployment.
