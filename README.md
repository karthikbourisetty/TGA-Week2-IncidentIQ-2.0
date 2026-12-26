# IncidentIQ 2.0 — Agentic AI SRE Knowledge Assistant

IncidentIQ is a local Streamlit app for investigating a synthetic production environment. Week 1 analyzes incident spreadsheets with Pandas and Plotly. Week 2 adds a knowledge assistant, an investigation form with Markdown reports, a document catalog, and a directed dependency explorer.

## Quick start

Use Python 3.12 and a terminal opened in the project folder, with `app.py` and `requirements.txt` in the current directory. If you have the course workspace open, run `cd Projects/Week2-IncidentIQ-2.0` first.

### Install with uv

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) if it is missing.

```zsh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

### Or install with pip

Use an installed [Python 3.12](https://www.python.org/downloads/).

```zsh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the app from the same directory with the virtual environment active.

```zsh
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [localhost:8501](http://127.0.0.1:8501). The dashboard opens with **48 synthetic incidents**. The dashboard, spreadsheet upload, exports, local analytics fallback, and document catalog work without API keys. To stop Streamlit, press **Ctrl+C**. Choose **Light**, **Dark**, or **System** from the upper-right menu.

For the full assistant demo, configure the cloud services below, ingest the sample data, then start or restart Streamlit.

## Set up the full assistant demo

### 1. Configure cloud services

Create a private `.env` in the project folder when starting from the template. If you already have a `.env`, open it and update the relevant settings.

```zsh
if [ ! -e .env ]; then (umask 077 && cp .env.example .env); fi
```

Open `.env` in your editor and replace the empty values. Git ignores `.env`. An exported shell variable takes precedence over the file, and a running Streamlit process needs a restart to load changes.

| Service | Environment settings |
| --- | --- |
| OpenRouter | `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL` (defaults to `https://openrouter.ai/api/v1`), `OPENROUTER_MODEL` (defaults to `openai/gpt-4o-mini`). Use a tool-capable chat model with credit available. |
| Pinecone | `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `PINECONE_NAMESPACE`, `PINECONE_CLOUD`, `PINECONE_REGION`. |
| Neo4j Aura or local Neo4j | `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE`. Set `NEO4J_INGEST_USERNAME` and `NEO4J_INGEST_PASSWORD` for separate write access from the CLI. |
| Embedding and retrieval | `EMBEDDING_MODEL`, `EMBEDDING_DIMENSION`, `RAG_TOP_K`, `RAG_CHUNK_SIZE`, `RAG_CHUNK_OVERLAP`, optional `RAG_MIN_SCORE`. |
| Agent | `AGENT_MAX_TOOL_CALLS` (8 by default) and `AGENT_TIMEOUT_SECONDS` (60 by default). |

- **OpenRouter.** Put your OpenRouter key in `OPENROUTER_API_KEY`. The default setup uses GPT-4o mini for chat and `openai/text-embedding-3-small` at 512 dimensions for retrieval. Allow enough credit for both. [OpenRouter quickstart](https://openrouter.ai/docs/quickstart)
- **Pinecone.** Use an API key from the project that will hold the index. The CLI can create the index and namespace in step 2. If you create the index in the console, use a serverless **document index** with a dense vector field named `embedding`, dimension **512**, and cosine similarity. This is Pinecone's bring-your-own-vectors setup. The template defaults to index `incidentiq-knowledge`, namespace `incidentiq`, and AWS `us-east-1`. Set the index and namespace in `.env` to the ones you intend to use. [Pinecone index setup](https://docs.pinecone.io/guides/indexes/index-data-overview)
- **Neo4j.** Use an Aura training instance or local Neo4j 5.23+. For Aura, copy the `neo4j+s://` URI, username, password, and database name from the instance credentials. Set `NEO4J_DATABASE` to the supplied database name, which may differ from `neo4j`. The ingestion account needs write and constraint permissions. Set the optional `NEO4J_INGEST_*` values if you use a separate writer account. [Neo4j Aura connection guide](https://neo4j.com/docs/aura/getting-started/connect-instance/)

### 2. Validate and ingest the synthetic dataset

The supplied `incidentiq-knowledge/` manifest covers 108 Markdown documents, 136 graph nodes, 430 relationships, and the original 48-incident CSV. The validator requires an exact file inventory under `incidentiq-knowledge/data/`. If macOS adds a `.DS_Store` there, move that Finder file outside the data directory and rerun validation. Preserve the dataset and manifest bytes.

```zsh
python incidentiq-knowledge/validate_knowledge.py
python -m scripts.ingest_pinecone --dry-run
python -m scripts.ingest_neo4j --dry-run
python -m scripts.verify_knowledge
```

Dry runs make no database or OpenRouter requests. With default settings, Markdown breaks yield 232 chunks. The app checks input length locally using a conservative UTF-8 byte bound. Live ingestion and search request 512-dimensional vectors from OpenRouter. If OpenRouter returns a full-width `text-embedding-3-small` vector, IncidentIQ uses its first 512 components and normalizes them. Reingest after changing the model or chunking, and use a compatible index and dedicated namespace.

With the cloud settings filled in and your Pinecone plan and region confirmed, run:

```zsh
python -m scripts.ingest_pinecone --create-index
python -m scripts.ingest_neo4j
python -m scripts.verify_knowledge --live
```

The Pinecone command creates the configured index if it is missing and reuses it if the schema matches. Ingestion creates the namespace when it first writes vectors. If you already have a populated deployment, run only the verification command. A successful verification reports **232 vectors**, **136 graph nodes**, and **430 relationships** with default chunking.

Ingestion sends the bundled synthetic chunks to OpenRouter for embedding and uploads the resulting vectors and chunk text to Pinecone. Semantic search sends the query text to OpenRouter and the query vector to Pinecone.

Pinecone replaces deterministic chunk IDs and records checksums and IDs in an ignored local `.incidentiq/` journal. After all replacement batches succeed, it deletes obsolete IDs tracked by that journal for the same host and namespace. Keep the journal when reingesting and use one machine to manage a namespace. Pinecone reads can lag writes briefly. Neo4j merges dataset-scoped entities and edges using the supplied graph tables. Repeat ingestion converges for the supplied dataset. A new graph dataset version should use its own scope. The importer does not prune records removed from later versions.

### 3. Launch and check the demo

```zsh
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Open [localhost:8501](http://127.0.0.1:8501) and select **Connections → Test Connections**. This checks API authentication and database inventories. Open **Knowledge Assistant** to try the [demo questions](#demo-sequence).

## How it works

```mermaid
flowchart TD
    UI["Streamlit"] --> Agent["LangChain agent runtime"]
    Agent <-->|"Tool requests and results"| LLM["GPT-4o mini via OpenRouter"]
    Agent --> Vector["Pinecone search and exact lookup"]
    Agent --> Graph["Neo4j read-only Cypher tools"]
    Agent --> Metrics["Pandas historical analytics"]
    Embed["OpenRouter text-embedding-3-small"] --> Vector
    UI --> Dashboard["Week 1 filtered dashboard and exports"]
    Vector --> Evidence["Evidence registry and citation checks"]
    Graph --> Evidence
    Metrics --> Evidence
    Evidence --> UI
```

| Part | What it does |
| --- | --- |
| OpenRouter embedding model | Encodes Markdown chunks and queries as 512-dimensional vectors using `openai/text-embedding-3-small`. The same model handles both. |
| Pinecone document index | Ranks chunks by cosine similarity, applies metadata filters, and retrieves complete documents by ID. |
| Neo4j knowledge graph | Stores directed links between applications, infrastructure, incidents, teams, RCAs, and runbooks. A dependency points from the dependent entity to the service or component it needs. Potential downstream impact is found by following incoming edges. |
| Pandas | Computes exact counts, weekly trends, and MTTR over the selected rows. |
| GPT-4o mini | Chooses which evidence to request and writes the answer. |
| LangChain and tool functions | The agent runtime handles model turns, schemas, execution, and tool results. The Python tools implement the individual allowed reads and calculations. |

The agent can start with historical evidence, look up dependencies next, and fetch a runbook by ID when needed. An exact metric can go directly to Pandas. Source cards and the execution trace come from actual tool results. Citation validation checks source membership and dependency path direction. Engineers should still read the cited excerpt before acting on a claim.

## Data and privacy

The dashboard accepts UTF-8 CSV or first-sheet Excel data using these columns.

```text
incident_id,date,application,severity,root_cause,recovery_minutes
```

Use unique incident IDs, YYYY-MM-DD or Excel date cells, P1–P4 severity, and finite non-negative recovery minutes. `priority` is accepted as the severity header. Invalid rows show their original line numbers. The **Last 1/2/3 months** presets count backward from the latest date in the selected file. Dashboard, Insights, AI Chat and CSV/Markdown exports share the same filters. Changing filters starts a new dashboard chat.

Uploaded tickets, filters, exported reports, and dashboard results stay local. The Week 1 AI router sends the question or the generic insights prompt to OpenRouter for tool selection. The Week 2 agent sends typed chat or investigation text, recent conversational context, and selected **synthetic** Pinecone, Neo4j and Pandas tool results to OpenRouter for response generation. Leave private production details out of both chat interfaces. The Week 2 analytics tools use the bundled historical CSV. Use the existing dashboard AI Chat for explicitly filtered dashboard analytics. Uploading a spreadsheet never indexes it in Pinecone or Neo4j.

## Tests and evaluation

```zsh
python -m unittest discover -s tests -v
python -m scripts.evaluate_retrieval
```

The unit suite uses mocked service calls and Streamlit AppTest. The default evaluation checks exact IDs, dependency fixtures, citation membership, and Kafka's MTTR. Use `--openrouter` to generate live embeddings and measure cosine ranking locally before ingesting into Pinecone. Calibrate any relevance cutoff against known relevant and irrelevant queries before setting `RAG_MIN_SCORE`.

Run the optional live checks after ingestion. They are read-only and may consume Pinecone or Neo4j read quota. Semantic ranking consumes OpenRouter embedding credit. The additional `--agent` option calls the chat model for the unknown-contact scenario.

```zsh
python -m scripts.verify_knowledge --live
python -m scripts.evaluate_retrieval --openrouter
python -m scripts.evaluate_retrieval --live
python -m scripts.evaluate_retrieval --live --agent
```

## Demo sequence

1. **Pinecone** — Ask “Have we previously experienced Kafka broker saturation, and how was it resolved?” Open the RCA source cards and trace.
2. **Neo4j** — Ask “Which applications could be impacted if Kafka becomes unavailable?” Look for Payments API, Spark, and the Airflow path via Spark. Inspect required and conditional edges in Dependency Explorer.
3. **Hybrid investigation** — Enter Kafka consumer lag and delayed Spark processing. Review historical incidents, potential impact, read-only checks and applicable runbooks. Export the Markdown report.
4. **Pandas** — Ask “What is the historical MTTR for Kafka incidents?” Expect **56.14 minutes across seven incidents**.
5. **Graph to document** — Ask “Find Oracle’s support team and show me its database blocking troubleshooting runbook.” Look for Database Operations and the `RB-ORA-001` runbook citation in **Sources**.
6. **Evidence gap** — Ask for the current on-call engineer’s Kafka phone number. The assistant should say the synthetic data lacks it.

For a short dashboard demo, use the preloaded synthetic data, apply the Kafka filter, view seven incidents and the recovery time in AI Insights, then export the filtered CSV.

## Troubleshooting and limitations

- If AI or retrieval is unavailable, check configuration in **Connections → Test Connections**. The local catalog and dashboard remain accessible.
- If port 8501 is occupied, launch with `--server.port 8502` and open [localhost:8502](http://127.0.0.1:8502).
- If Pinecone cannot find an index shown in the console, confirm that the API key belongs to the same Pinecone project.
- A Pinecone schema error can indicate an integrated-embedding index or a mismatch in the dense field name, dimension or metric. A missing namespace can be normal before ingestion. Separate file hashes, chunk counts, and eventual consistency checks help diagnose missing results.
- Neo4j needs the configured database to be reachable through the supplied URI. If the import succeeds but inventory is incomplete, check the database and both credential sets.
- A semantic similarity score ranks chunks. It gives no probability that a root cause applies. The dependency graph describes potential impact in a fictional environment. It has no live contacts, metrics, logs, or remediation access.
- The 1–5 hop dependency reads return up to 40 paths per direction. Exact document lookup returns the ordered chunks, which may include repeated context at boundaries.
- The interface returns when its agent deadline elapses. An already-running read may finish in the background within its provider timeouts. The assistant prevents new tool calls for that turn after the deadline.
- Cloud behavior must be checked against your configured services. The default evaluation uses fixture paths. Vector ranking requires `--openrouter` or `--live`.

## Project files

```text
app.py, analytics.py, routing.py   Week 1 upload, dashboard, analytics, and AI routing
knowledge_ui.py                  Week 2 Streamlit screens
ui_components.py, static/        Shared UI and styles
config.py, .env.example          Environment settings
agent/                           Prompts, typed tools, bounded agent, and citation checks
knowledge/                       Document loading, embeddings, Pinecone, and Neo4j
scripts/                         Dry runs, ingestion, verification, and evaluation
incidentiq-knowledge/            Supplied dataset, manifest, and validator
tests/                           Week 1 regressions and Week 2 unit and UI tests
```

[LangChain agent API](https://docs.langchain.com/oss/python/langchain/agents) · [Pinecone semantic search](https://docs.pinecone.io/guides/search/semantic-search) · [OpenRouter embeddings](https://openrouter.ai/docs/api_reference/embeddings)
