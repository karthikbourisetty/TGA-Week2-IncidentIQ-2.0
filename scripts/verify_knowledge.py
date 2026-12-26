"""Verify the supplied dataset, with optional read-only cloud inventory checks."""
import argparse

from config import FeatureError
from knowledge import neo4j_graph, pinecone_store
from knowledge.document_loader import load_documents, manifest, validate_dataset
from scripts.ingest_pinecone import prepare_chunks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use configured databases for read-only verification.")
    args = parser.parse_args()
    try:
        print(validate_dataset())
        documents = load_documents()
        if args.live:
            counts = manifest()["counts"]
            expected = len(prepare_chunks(documents))
            vector = pinecone_store.stats()
            graph = neo4j_graph.stats()
            print(f"Pinecone {vector}, expected {expected}")
            print(f"Neo4j {graph}")
            if vector["vectors"] != expected or graph != {
                "nodes": counts["graph_nodes"], "relationships": counts["graph_relationships"],
            }:
                raise FeatureError("Live inventory differs from the dataset. If ingestion just finished, retry shortly.")
        else:
            print(f"Loaded {len(documents)} checksum-verified documents locally.")
    except FeatureError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
