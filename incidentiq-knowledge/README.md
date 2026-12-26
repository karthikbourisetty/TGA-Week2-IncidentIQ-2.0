# IncidentIQ 2.0 — Synthetic knowledge dataset

**Gen Academy · Mastering Agentic AI · Week 2**  
Version: `synthetic-v1`

This is an offline, validated knowledge foundation for IncidentIQ's hybrid vector + graph RAG. It contains no production data or credentials, no embeddings, and no live database connections.

## Quick start

1. Unzip this archive. The top-level directory is `incidentiq-knowledge/`.
2. Open that directory in VS Code or copy it into a separate Week 2 branch of your existing project.
3. From the extracted directory, run:

   ```bash
   python3 validate_knowledge.py
   ```

The validator needs only Python 3.10+ and the standard library. It exits with code 1 on failure. See `validation_report.txt` for the packaged validation results.

## Provenance and synthetic boundaries

The original `data/synthetic_production_incidents.csv` is copied **byte for byte** from the [Week 1 repository](https://github.com/karthikbourisetty/TGA-Week1-IncidentIQ/blob/main/synthetic_production_incidents.csv). Its verified Git blob SHA-1 is `57d9392313fb73e4b87b5cd5fe72b4d677da8e62`. The manifest also stores the SHA-256 digest. All six original fields, including dates, recorded severities, root causes and recovery minutes, are unchanged. No incidents have been added.

Every RCA retains those six fields and explicitly labels added narrative as synthetic. The modeled symptoms, mitigation, observations, contributing factors, components, owners, policies and topology are invented. Related incidents intentionally share plausible recurring failure patterns (three narrative variants for each application/failure-mode pair); they are not independent production evidence. Exact incident timing, customer counts and actual blast radius were not supplied and are not invented. Runbooks are fictional training material, not authorized operating procedures.

## Contents

| Item | Count | Location |
|---|---:|---|
| Original incident rows | 48 | `data/synthetic_production_incidents.csv` |
| Searchable incident Markdown views | 48 | `data/incidents/` |
| RCA Markdown documents | 48 | `data/rca/` |
| Runbook Markdown documents | 9 | `data/runbooks/` |
| Fictional operations policies | 3 | `data/policies/` |
| Metadata records (one per logical document) | 108 | `data/document_metadata.jsonl` |
| Applications/platforms | 5 | `data/topology/applications.csv` |
| Components | 10 | `data/topology/components.csv` |
| Teams | 5 | `data/topology/teams.csv` |
| Distinct recorded root causes | 8 | `data/topology/root_causes.csv` |
| Runbook mappings | 9 | `data/topology/runbooks.csv` |
| Incident mappings | 48 | `data/topology/incident_links.csv` |
| Dependencies | 20 | `data/topology/dependencies.csv` |
| Graph nodes | 136 | `data/graph/nodes.csv` |
| Graph relationships | 430 | `data/graph/relationships.csv` |

`manifest.json` records counts and SHA-256 hashes for all data files. The Markdown incident views are derived from the CSV, not additional incidents. The graph tables are generated exports of the topology, incident links and document metadata; do not independently edit them.

## Shared identifiers and schema

Example: `INC-164` → `RCA-INC-164` → `RB-KAFKA-001`; the associated application is `APP-KAFKA`, cause is `RC-BROKER-SATURATION`, component is `CMP-KAFKA-BROKER`, and owner is `TEAM-STREAMING`.

`document_metadata.jsonl` contains one JSON object per line. Common fields: document_id, document_type, title, source (path relative to archive root), synthetic (boolean), related_document_ids (array of strings), sha256. Incident/RCA metadata also includes incident_id, incident_date, incident_date_epoch (UTC midnight integer, for date filtering), application, application_id, severity, root_cause_id, component_id, team_id, runbook_id and recovery_minutes (integer). Runbooks have application, component, root cause and owner fields; policies intentionally omit them. Missing fields are not null placeholders.

Graph import tables:
- nodes.csv: node_id, label, properties (JSON-encoded property map).
- relationships.csv: source_id, target_id, relationship, properties (JSON-encoded property map).
- Node labels: Application, Component, Team, RootCause, Incident, RCA, Runbook, Policy.
- Edges: AFFECTS, INVOLVES, HAS_ROOT_CAUSE, DOCUMENTED_IN, REFERENCES, OWNED_BY, APPLIES_TO, ADDRESSES, COVERS, HAS_COMPONENT, DEPENDS_ON.

`DEPENDS_ON` always points **from dependent to dependency**. Criticality is either required or conditional, reflecting a fictional design. Potential downstream impact is discovered by traversing incoming DEPENDS_ON relationships, never by traversing HAS_COMPONENT, REFERENCES or ownership links. Component ownership does not itself imply outage propagation. A dependency path is potential exposure, not confirmed impact.

## Future ingestion (not performed)

### Pinecone
- Validate the package first; read each JSONL record and load its UTF-8 Markdown from `source`. Use the Markdown as retrievable text. Do not embed the CSV a second time.
- Prefer section-aware recursive splitting with approximately 800 characters and 100-character overlap as initial settings; enforce the embedding model's actual token limit. Keep short records whole where possible.
- Proposed local model: sentence-transformers/all-MiniLM-L6-v2 (384-dimensional vectors); use the same model for queries and documents, cosine similarity, index `incidentiq-knowledge`, namespace `synthetic-v1`, initially top K=5. These are design choices, not provisioned resources.
- For each chunk use a stable vector ID such as `RCA-INC-164-chunk-000`. Add chunk_index, chunk_count and the chunk text to the metadata; the catalog's flat string, numeric, boolean and string-array metadata can be used to filter. Use document_id for exact matching; use the catalog or an ID manifest to fetch all chunks for a graph-returned document ID.
- Upsert deterministically. Track previous chunk IDs and delete only obsolete IDs in this dedicated namespace after successful replacement. Do not blindly clear an existing index.

### Neo4j
- Load graph/nodes.csv and graph/relationships.csv with the Python csv/json modules; decode each properties field using json.loads. Allowlist labels and relationship types rather than interpolating untrusted strings. Use parameterized values.
- Use a common :Entity label and unique id constraint; add the typed label for each node. MERGE nodes by ID, then MERGE typed relationships by endpoint IDs. Assign properties from the JSON maps. Use a dedicated training database or isolate the dataset; reconcile stale edges explicitly when updating.
- Keep the runtime graph queries read-only. No arbitrary LLM-directed writes.
- Example dependency query (limit traversal depth and results as appropriate):

  ```cypher
  MATCH p=(a:Application)-[:DEPENDS_ON*1..4]->(target:Application {id: $id})
  RETURN DISTINCT a.id AS dependent, [r IN relationships(p) | r.criticality] AS path_criticality
  ORDER BY dependent
  ```

  For APP-KAFKA, this returns potential exposure for APP-PAY, APP-SPK and APP-AF, with Airflow reached through Spark. For APP-ORA, it returns APP-PAY. Conditional paths require extra verification.

### LangChain orchestration
Expose independent semantic search, exact document lookup, dependency traversal and existing deterministic analytics tools. Return document IDs/source paths and graph path evidence to the agent. For precise counts and MTTR, use the original CSV and Week 1 analytics—not a vector top-K result. If retrieval is insufficient, report uncertainty rather than guessing.

## Suggested demo smoke tests

| User question | Source | Expected fixture |
|---|---|---|
| What were the Kafka incident count and MTTR? | CSV analytics | 7 incidents; 56.14 minutes across all dates |
| Find the RCA for INC-164. | Exact document ID | RCA-INC-164; Kafka; P1; broker saturation; 44 minutes |
| Who owns Kafka, and which apps might depend on it? | Graph | TEAM-STREAMING; APP-PAY, APP-SPK, APP-AF as potential impact |
| Which guide covers Oracle blocking? | Graph + document lookup | RB-ORA-001 |
| A broker becomes overloaded and Spark processing slows. What should I investigate? | Semantic + graph | Relevant Kafka RCAs/runbook plus potential dependency paths; no confirmed live root cause |
| What is the actual current on-call contact? | Knowledge assistant | Not present; acknowledge insufficient evidence |

The offline validator checks source integrity, document inventory, facts in each incident and RCA, metadata and narratives' cross-references, runbook coverage and joins, graph node and edge consistency, dependency direction/fixtures, and manifest hashes. It does not evaluate live embeddings, rank quality, database imports, LLM responses, or your existing Week 1 app tests. Those are next-phase integration tasks.
