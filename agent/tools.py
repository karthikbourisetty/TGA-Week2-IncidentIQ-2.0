"""Build typed read-only LangChain tools for synthetic evidence and exact metrics."""
import json
from typing import Literal

from langchain_core.tools import tool

from analytics import calculate_mttr, incident_summary, priority_counts, read_incidents, weekly_volume
from config import HISTORICAL_CSV, FeatureError
from knowledge import neo4j_graph, pinecone_store

Severity = Literal["P1", "P2", "P3", "P4"]
DocumentType = Literal["incident", "rca", "runbook", "policy"]


def output(data, sources):
    payload = {"status": "success" if sources else "empty", "source_ids": list(sources), "data": data}
    return json.dumps(payload, ensure_ascii=False), (sources, len(data) if isinstance(data, list) else len(sources))


def document_output(matches):
    sources = {}
    for match in matches:
        sources.setdefault(match["document_id"], []).append({
            "title": match["title"], "text": match["text"], "source": match["source"],
            "kind": "Pinecone", "chunk_id": match["chunk_id"],
        })
    return output(matches, sources)


def graph_output(records, identify):
    sources = {}
    for record in records:
        card = {
            "title": record.get("path") or "Neo4j relationship evidence",
            "text": json.dumps(record, ensure_ascii=False, indent=2),
            "source": "Neo4j synthetic graph", "kind": "Neo4j",
            "path": record.get("path"),
        }
        for key in dict.fromkeys(identify(record)):
            sources.setdefault(key, []).append(card)
    return output(records, sources)


def historical_rows(application=None, severity=None):
    try:
        validation = read_incidents(HISTORICAL_CSV.read_bytes())
    except OSError:
        raise FeatureError("The bundled historical CSV is missing.") from None
    if validation.error or validation.rejected:
        raise FeatureError("The bundled historical CSV failed validation.")
    rows = validation.rows
    if application:
        selected = rows["application"].str.casefold() == application.strip().casefold()
        if not selected.any():
            raise FeatureError("Unknown application. Use an exact name from the bundled incident data.")
        rows = rows[selected]
    if severity:
        rows = rows[rows["severity"] == severity]
    return rows


def historical_output(rows, application, severity, **metrics):
    report = {
        "scope": "Bundled historical synthetic CSV", "application": application,
        "severity": severity, "incident_count": len(rows), **metrics,
    }
    return output(report, {"SYNTHETIC-INCIDENT-CSV": [{
        "title": report["scope"], "text": json.dumps(report, indent=2),
        "source": HISTORICAL_CSV.name, "kind": "Pandas",
    }]})


def build_tools():
    @tool(response_format="content_and_artifact")
    def search_knowledge_base(
        query: str, application: str | None = None, application_id: str | None = None,
        document_type: DocumentType | None = None, severity: Severity | None = None,
        root_cause_id: str | None = None, incident_id: str | None = None, document_id: str | None = None,
        start_epoch: int | None = None, end_epoch: int | None = None,
    ):
        """Find relevant historical incident, RCA, runbook or policy chunks in Pinecone.
        Optional filters use exact metadata, with inclusive UTC epoch seconds for date bounds.
        Use document_type rca for historical mitigations, and policy for operational rules.
        """
        return document_output(pinecone_store.search(
            query, application=application, application_id=application_id,
            document_type=document_type, severity=severity, root_cause_id=root_cause_id,
            incident_id=incident_id, document_id=document_id, start_epoch=start_epoch, end_epoch=end_epoch,
        ))

    @tool(response_format="content_and_artifact")
    def get_knowledge_document(document_id: str):
        """Get all indexed chunks of an exact document ID, such as RCA-INC-164 or RB-ORA-001."""
        return document_output(pinecone_store.get_document(document_id))

    @tool(response_format="content_and_artifact")
    def get_application_details(entity: str):
        """Look up an exact application or component name or ID in Neo4j, with team, components and applicable runbook IDs."""
        details = neo4j_graph.details(entity)
        return graph_output([details] if details else [], lambda row: [
            row["entity"]["id"], *(link["related"]["id"] for link in row["links"]),
        ])

    @tool(response_format="content_and_artifact")
    def get_application_dependencies(
        entity: str, direction: Literal["upstream", "downstream", "both"] = "both", depth: int = 3,
    ):
        """Find Neo4j dependency paths for an exact name or ID. Upstream follows outgoing DEPENDS_ON edges.
        Downstream follows incoming edges. Depth is 1 to 5. Paths are always displayed dependent → dependency.
        """
        return graph_output(neo4j_graph.dependencies(entity, direction, depth), lambda row: row["ids"])

    @tool(response_format="content_and_artifact")
    def analyze_blast_radius(entity: str, depth: int = 3):
        """Find possible downstream impact paths in Neo4j for an exact application or component name or ID.
        Depth is 1 to 5. Required and conditional edges are evidence of potential impact only.
        """
        return graph_output(neo4j_graph.dependencies(entity, "downstream", depth), lambda row: row["ids"])

    @tool(response_format="content_and_artifact")
    def get_related_incidents(entity: str):
        """Look up an incident ID or list related incidents for an exact application or component name or ID.
        Returns applications, root causes, RCA IDs and runbook IDs from Neo4j.
        """
        return graph_output(neo4j_graph.related_incidents(entity), lambda row: [
            row["incident_id"], *row["application_ids"], *(cause["id"] for cause in row["causes"]),
            *row["rca_ids"], *row["runbook_ids"],
        ])

    @tool("calculate_mttr", response_format="content_and_artifact")
    def mttr(application: str | None = None, severity: Severity | None = None):
        """Calculate exact historical mean recovery time and incident count using the unfiltered bundled CSV."""
        rows = historical_rows(application, severity)
        minutes = round(calculate_mttr(rows), 2) if len(rows) else None
        return historical_output(rows, application, severity, mttr_minutes=minutes)

    @tool(response_format="content_and_artifact")
    def count_incidents(application: str | None = None, severity: Severity | None = None):
        """Count exact historical incidents using the unfiltered bundled CSV, optionally filtered by application and severity."""
        return historical_output(historical_rows(application, severity), application, severity)

    @tool(response_format="content_and_artifact")
    def get_incident_statistics(application: str | None = None, severity: Severity | None = None):
        """Calculate weekly volume, priority counts and historical incident trends from the bundled CSV."""
        rows = historical_rows(application, severity)
        return historical_output(
            rows, application, severity, priority_counts=priority_counts(rows).to_dict(),
            weekly_volume={str(week): count for week, count in weekly_volume(rows).items()},
            summary=incident_summary(rows),
        )

    return [
        search_knowledge_base, get_knowledge_document, get_application_details, get_application_dependencies,
        analyze_blast_radius, get_related_incidents, mttr, count_incidents, get_incident_statistics,
    ]
