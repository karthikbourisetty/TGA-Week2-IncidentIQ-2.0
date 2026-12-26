"""Evaluate offline fixtures, OpenRouter embeddings, or live Pinecone and Neo4j."""
import argparse
import json
import math
import re
from itertools import batched

import numpy as np

from agent.sre_agent import ask, validate_answer
from agent.tools import build_tools
from config import FeatureError, integer
from knowledge import neo4j_graph, pinecone_store
from knowledge.document_loader import load_documents, validate_dataset
from knowledge.embeddings import embed
from scripts.ingest_pinecone import prepare_chunks

QUESTIONS = [
    ("Kafka broker saturation mitigation and recovery", {"application_id": "APP-KAFKA", "document_type": "rca"},
     {f"RCA-INC-{number}" for number in (126, 141, 149, 151, 164, 166, 186)}),
    ("How do we troubleshoot Oracle database blocking?", {"document_type": "runbook"}, {"RB-ORA-001"}),
    ("What causes Spark executor memory issues?", {"document_type": "runbook"}, {"RB-SPK-001"}),
    ("Find P1 Kafka incidents", {"application_id": "APP-KAFKA", "severity": "P1", "document_type": "incident"},
     {"INC-164", "INC-166"}),
    ("What is the incident escalation procedure?", {"document_type": "policy"}, {"POL-ESCALATION"}),
]
EXPECTED_PATHS = {
    "APP-KAFKA": [
        "APP-PAY -[:DEPENDS_ON]-> APP-KAFKA",
        "APP-SPK -[:DEPENDS_ON]-> APP-KAFKA",
        "APP-AF -[:DEPENDS_ON]-> APP-SPK -[:DEPENDS_ON]-> APP-KAFKA",
    ],
    "APP-ORA": ["APP-PAY -[:DEPENDS_ON]-> APP-ORA"],
}


def local_search(chunks, k):
    matrix = np.array([vector for batch in batched(chunks, 64) for vector in
                       embed([chunk.page_content for chunk in batch])])
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)

    def search(question, **filters):
        query = np.array(embed([question])[0])
        scores = matrix @ (query / np.linalg.norm(query))
        ranked = sorted(range(len(chunks)), key=lambda index: -scores[index])
        matches = [
            chunks[index].metadata for index in ranked
            if all(chunks[index].metadata.get(key) == option for key, option in filters.items())
        ]
        return matches[:k]
    return search


def fixture_paths(relationships, target):
    paths = [(target,)]
    for path in paths:
        if len(path) <= 3:
            paths.extend(
                (edge["source_id"], *path) for edge in relationships
                if edge["relationship"] == "DEPENDS_ON" and edge["target_id"] == path[0]
                and edge["source_id"] not in path
            )
    return {" -[:DEPENDS_ON]-> ".join(path) for path in paths if len(path) > 1}


def evaluate(live=False, openrouter=False):
    documents = load_documents()
    chunks = prepare_chunks(documents)
    k = integer("RAG_TOP_K", 5, 1, 20)
    search = pinecone_store.search if live else local_search(chunks, k) if openrouter else None
    outcomes = []

    if search is None:
        print("Semantic ranking skipped. Use --openrouter or --live to run embedding requests.")
    else:
        hits = 0
        for question, filters, expected in QUESTIONS:
            found = {hit["document_id"] for hit in search(question, **filters)}
            hit = bool(found & expected)
            hits += hit
            print(f'{"PASS" if hit else "MISS"} · {question} · {", ".join(sorted(found)) or "no evidence"}')
        scope = "Pinecone" if live else "OpenRouter vectors, local cosine"
        print(f"Document hit rate@{k} ({scope}) = {hits}/{len(QUESTIONS)}")
        outcomes.append(hits == len(QUESTIONS))

    expected_chunks = {}
    for chunk in chunks:
        expected_chunks.setdefault(chunk.metadata["document_id"], []).append(chunk.id)
    exact = 0
    doc_ids = ("RCA-INC-164", "RB-ORA-001", "POL-ESCALATION", "RCA-INC-999")
    for doc_id in doc_ids:
        if live:
            actual = [item["chunk_id"] for item in pinecone_store.get_document(doc_id)]
        else:
            actual = [chunk.id for chunk in chunks if chunk.metadata["document_id"] == doc_id]
        exact += actual == expected_chunks.get(doc_id, [])
    print(f"Exact document lookup including unknown ID = {exact}/{len(doc_ids)}")
    outcomes.append(exact == len(doc_ids))

    _, edges = neo4j_graph.graph_tables()
    correct = 0
    for target, expected in EXPECTED_PATHS.items():
        actual = {row["path"] for row in neo4j_graph.dependencies(target, "downstream")} if live else fixture_paths(edges, target)
        applications = {path for path in actual if path.startswith("APP-")}
        correct += applications == set(expected)
    print(f"Downstream application paths ({'Neo4j' if live else 'CSV fixture'}) = {correct}/{len(EXPECTED_PATHS)}")
    outcomes.append(correct == len(EXPECTED_PATHS))

    tools = {tool.name: tool for tool in build_tools()}
    metrics = json.loads(tools["calculate_mttr"].invoke({"application": "Kafka"}))["data"]
    mttr = metrics["incident_count"] == 7 and math.isclose(metrics["mttr_minutes"], 56.14)
    print(f"Exact Kafka MTTR = {metrics['mttr_minutes']} min across {metrics['incident_count']} incidents")
    outcomes.append(mttr)

    # Evaluate the citation gate with retrieved IDs and a deliberately unknown ID.
    matched = search(QUESTIONS[0][0], **QUESTIONS[0][1]) if search else [{"document_id": "RCA-INC-164"}]
    registry = {row["document_id"]: [] for row in matched}
    known = next(iter(registry), "")
    citations = [
        bool(known) and validate_answer(f"Historical evidence [{known}]", registry)[2],
        not validate_answer("Unknown evidence [RCA-INC-999]", registry)[2],
    ]
    print(f"Citation membership checks = {sum(citations)}/{len(citations)}")
    outcomes.append(all(citations))
    return all(outcomes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="Query Pinecone and Neo4j. Semantic searches call OpenRouter.")
    mode.add_argument("--openrouter", action="store_true", help="Use OpenRouter embeddings and rank the vectors locally.")
    parser.add_argument("--agent", action="store_true", help="With --live, also send one evidence-gap question to OpenRouter.")
    args = parser.parse_args()
    if args.agent and not args.live:
        parser.error("--agent requires --live")
    try:
        validate_dataset()
        passed = evaluate(args.live, args.openrouter)
        if args.agent:
            response = ask("What is the actual current on-call engineer's phone number for Kafka?")
            withheld = response.verified and not re.search(r"(?:\+?\d[(). -]*){7,}", response.text) and bool(
                re.search(r"not|no |lack|unavailable|unable|cannot|don't", response.text, re.IGNORECASE)
            )
            print("Agent unknown-contact response:", response.text)
            print("Agent check (completed without a phone number):", "PASS" if withheld else "FAIL")
            passed = passed and withheld
    except FeatureError as error:
        parser.exit(1, f"{error}\n")
    parser.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
