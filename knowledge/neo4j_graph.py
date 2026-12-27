"""Read-only runtime queries over the isolated IncidentIQ subgraph."""
import csv
import json
from contextlib import contextmanager
from urllib.parse import urlsplit

import certifi
from neo4j import GraphDatabase, Query, TrustCustomCAs
from neo4j.exceptions import DriverError, Neo4jError

from config import DATASET, FeatureError, Unavailable, required, value
from knowledge.document_loader import identifier, manifest

LABELS = {"Application", "Component", "Incident", "RootCause", "RCA", "Runbook", "Team", "Policy"}
RELATIONSHIPS = {
    "AFFECTS", "INVOLVES", "HAS_ROOT_CAUSE", "DOCUMENTED_IN", "REFERENCES", "OWNED_BY",
    "APPLIES_TO", "ADDRESSES", "COVERS", "HAS_COMPONENT", "DEPENDS_ON",
}

ENTITY = """
MATCH (e:IncidentIQEntity {dataset: $dataset})
WHERE (e.id = $entity OR toLower(e.name) = toLower($entity))
RETURN properties(e) AS entity ORDER BY e.id LIMIT 2
"""

LINKS = """
MATCH (e:IncidentIQEntity {dataset: $dataset, id: $entity})
CALL (e) {
    MATCH (e)-[r:OWNED_BY|HAS_COMPONENT|APPLIES_TO|COVERS]-(other:IncidentIQEntity {dataset: $dataset})
    RETURN r, other
    UNION
    MATCH (e)<-[:HAS_COMPONENT]-(:IncidentIQEntity {dataset: $dataset})
          -[r:OWNED_BY]->(other:IncidentIQEntity {dataset: $dataset})
    RETURN r, other
}
RETURN startNode(r).id AS source_id, endNode(r).id AS target_id, type(r) AS relationship,
       properties(other) AS related ORDER BY relationship, related.id
"""

PATH_PATTERNS = {
    "upstream": "(e)-[:DEPENDS_ON*1..5]->(other:IncidentIQEntity)",
    "downstream": "(other:IncidentIQEntity)-[:DEPENDS_ON*1..5]->(e)",
}
PATHS = """
MATCH (e:IncidentIQEntity {dataset: $dataset, id: $entity})
MATCH path = %s
WHERE length(path) <= $depth
  AND all(n IN nodes(path) WHERE n:IncidentIQEntity AND n.dataset = $dataset)
  AND all(n IN nodes(path) WHERE single(m IN nodes(path) WHERE m = n))
RETURN other.id AS entity_id, other.name AS name, [n IN nodes(path) | n.id] AS ids,
       [r IN relationships(path) | properties(r)] AS edges
ORDER BY length(path), ids LIMIT 40
"""

INCIDENTS = """
MATCH (e:IncidentIQEntity {dataset: $dataset, id: $entity})
MATCH (incident:IncidentIQEntity:Incident {dataset: $dataset})
WHERE incident = e OR EXISTS { MATCH (incident)-[:AFFECTS|INVOLVES]->(e) }
RETURN incident.id AS incident_id, properties(incident) AS incident,
       [(incident)-[:AFFECTS]->(app:IncidentIQEntity {dataset: $dataset}) | app.id] AS application_ids,
       [(incident)-[:HAS_ROOT_CAUSE]->(cause:IncidentIQEntity {dataset: $dataset}) | properties(cause)] AS causes,
       [(incident)-[:DOCUMENTED_IN]->(rca:IncidentIQEntity {dataset: $dataset}) | rca.id] AS rca_ids,
       [(incident)-[:DOCUMENTED_IN]->(:IncidentIQEntity {dataset: $dataset})
          -[:REFERENCES]->(rb:IncidentIQEntity:Runbook {dataset: $dataset}) | rb.id] AS runbook_ids
ORDER BY incident_id LIMIT 48
"""


@contextmanager
def connect(write=False):
    uri = required("NEO4J_URI")
    user = value("NEO4J_INGEST_USERNAME") if write else ""
    password = required("NEO4J_INGEST_PASSWORD") if user else required("NEO4J_PASSWORD")
    try:
        endpoint = urlsplit(uri)
        tls = {}
        if endpoint.scheme in ("neo4j+s", "bolt+s") and (
            endpoint.hostname or ""
        ).endswith(".databases.neo4j.io"):
            # Use the public CA bundle for Aura and keep hostname verification.
            uri = endpoint._replace(scheme=endpoint.scheme.removesuffix("+s")).geturl()
            tls = {"encrypted": True, "trusted_certificates": TrustCustomCAs(certifi.where())}
        with GraphDatabase.driver(
            uri, auth=(user or value("NEO4J_USERNAME", "neo4j"), password),
            connection_timeout=8, connection_acquisition_timeout=10, max_transaction_retry_time=0,
            telemetry_disabled=True, **tls,
        ) as driver:
            yield driver
    except Neo4jError as error:
        guidance = {
            "Neo.ClientError.Database.DatabaseNotFound": "Check NEO4J_DATABASE against the database name in Aura.",
            "Neo.ClientError.Security.Unauthorized": "Check the Neo4j username and password in .env.",
            "Neo.ClientError.Security.Forbidden": "Check database access and write permissions for the ingestion account.",
        }.get(error.code, "Check the database and operation permissions.")
        raise Unavailable(f"Neo4j rejected the request ({error.code}). {guidance}") from None
    except (DriverError, ValueError, OSError):
        raise Unavailable("Could not connect to Neo4j. Check the URI, Aura instance status and network.") from None


def read(driver, cypher, **parameters):
    rows, _, _ = driver.execute_query(
        Query(cypher, timeout=10), parameters_={"dataset": manifest()["dataset_version"], **parameters},
        database_=value("NEO4J_DATABASE", "neo4j"), routing_="r",
    )
    return [record.data() for record in rows]


def resolve(driver, entity):
    if not 1 <= len(entity.strip()) <= 120:
        raise FeatureError("Enter an entity name or ID of 1 to 120 characters.")
    matches = read(driver, ENTITY, entity=entity.strip())
    if len(matches) > 1:
        raise FeatureError("Multiple entities share that name. Use the dataset ID.")
    return matches[0]["entity"] if matches else None


def details(entity):
    with connect() as driver:
        target = resolve(driver, entity)
        return {"entity": target, "links": read(driver, LINKS, entity=target["id"])} if target else {}


def dependencies(entity, direction="both", depth=3):
    if direction not in ("both", *PATH_PATTERNS):
        raise FeatureError("Use upstream, downstream, or both.")
    if type(depth) is not int or not 1 <= depth <= 5:
        raise FeatureError("Dependency depth must be between 1 and 5.")
    with connect() as driver:
        target = resolve(driver, entity)
        if not target:
            return []
        rows = []
        for name in PATH_PATTERNS if direction == "both" else (direction,):
            for row in read(driver, PATHS % PATH_PATTERNS[name], entity=target["id"], depth=depth):
                rows.append({**row, "direction": name, "path": " -[:DEPENDS_ON]-> ".join(row["ids"])})
        return rows


def related_incidents(entity):
    with connect() as driver:
        target = resolve(driver, entity)
        return read(driver, INCIDENTS, entity=target["id"]) if target else []


def stats():
    with connect() as driver:
        nodes = read(driver, "MATCH (n:IncidentIQEntity {dataset: $dataset}) RETURN count(n) AS total")
        edges = read(driver, """
            MATCH (:IncidentIQEntity {dataset: $dataset})-[r]->(:IncidentIQEntity {dataset: $dataset})
            RETURN count(r) AS total
        """)
    return {"nodes": nodes[0]["total"], "relationships": edges[0]["total"]}


def graph_nodes(root=DATASET):
    """Load node names and IDs independently of the relationship import file."""
    nodes = []
    try:
        with (root / "data/graph/nodes.csv").open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                node_id = identifier(row["node_id"])
                props = json.loads(row["properties"])
                if row["label"] not in LABELS or props["id"] != node_id or "dataset" in props:
                    raise FeatureError(f"Invalid graph node {node_id}.")
                nodes.append({"id": node_id, "label": row["label"], "props": props})
    except (OSError, ValueError, KeyError, TypeError):
        raise FeatureError("The supplied graph nodes are missing or invalid.") from None
    if len(nodes) != len({node["id"] for node in nodes}):
        raise FeatureError("Duplicate graph node IDs.")
    return nodes


def graph_tables(root=DATASET):
    nodes = graph_nodes(root)
    ids = {node["id"] for node in nodes}
    edges = []
    try:
        with (root / "data/graph/relationships.csv").open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                if row["relationship"] not in RELATIONSHIPS or not {row["source_id"], row["target_id"]} <= ids:
                    raise FeatureError("Unknown graph relationship type or endpoint.")
                edges.append({**row, "properties": json.loads(row["properties"])})
    except (OSError, ValueError, KeyError, TypeError):
        raise FeatureError("The supplied graph tables are missing or invalid.") from None
    return nodes, edges
