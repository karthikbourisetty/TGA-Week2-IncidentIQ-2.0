"""Explicit Neo4j ingestion from the validated graph tables."""
import argparse
from collections import defaultdict

from config import FeatureError, value
from knowledge.document_loader import manifest, validate_dataset
from knowledge.neo4j_graph import LABELS, RELATIONSHIPS, connect, graph_tables, stats


def merge_graph(tx, dataset, nodes, edges):
    by_label = defaultdict(list)
    for row in nodes:
        if row["label"] not in LABELS:
            raise FeatureError("Unknown node label.")
        by_label[row["label"]].append(row)
    for label, rows in by_label.items():
        tx.run(f"""
            UNWIND $rows AS row
            MERGE (n:IncidentIQEntity {{dataset: $dataset, id: row.id}})
            SET n:Entity:{label}
            SET n += row.props
        """, dataset=dataset, rows=rows).consume()

    by_type = defaultdict(list)
    for row in edges:
        if row["relationship"] not in RELATIONSHIPS:
            raise FeatureError("Unknown relationship type.")
        by_type[row["relationship"]].append(row)
    for relationship, rows in by_type.items():
        tx.run(f"""
            UNWIND $rows AS row
            MATCH (a:IncidentIQEntity {{dataset: $dataset, id: row.source_id}})
            MATCH (b:IncidentIQEntity {{dataset: $dataset, id: row.target_id}})
            MERGE (a)-[r:{relationship}]->(b)
            SET r += row.properties
        """, dataset=dataset, rows=rows).consume()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        print(validate_dataset())
        nodes, edges = graph_tables()
        print(f"{len(nodes)} nodes and {len(edges)} relationships ready.")
        if args.dry_run:
            print("Dry run complete. No Neo4j connection.")
            return
        with connect(write=True) as driver:
            with driver.session(database=value("NEO4J_DATABASE", "neo4j")) as session:
                session.run("""
                    CREATE CONSTRAINT incidentiq_dataset_id IF NOT EXISTS
                    FOR (n:IncidentIQEntity) REQUIRE (n.dataset, n.id) IS UNIQUE
                """).consume()
                session.execute_write(merge_graph, manifest()["dataset_version"], nodes, edges)
        actual = stats()
        if actual != {"nodes": len(nodes), "relationships": len(edges)}:
            raise FeatureError(f"Graph inventory differs from the supplied dataset: {actual}.")
        print(f"Verified {actual['nodes']} nodes and {actual['relationships']} relationships.")
    except FeatureError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
