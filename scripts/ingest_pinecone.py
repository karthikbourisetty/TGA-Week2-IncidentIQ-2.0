"""Explicit Pinecone ingestion. Dry runs prepare chunks without cloud requests."""
import argparse
import fcntl
import hashlib
import json
from itertools import batched

from config import ROOT, FeatureError, required
from knowledge import pinecone_store
from knowledge.document_loader import chunk_documents, load_documents, validate_dataset
from knowledge.embeddings import dimension, embed, fits_model, model_name


def prepare_chunks(documents):
    return chunk_documents(documents, fits_model)


def write_vectors(index, namespace, chunks, track_path):
    records = {}
    for chunk in chunks:
        key = chunk.metadata["document_id"]
        entry = records.setdefault(key, {"sha256": chunk.metadata["sha256"], "ids": []})
        entry["ids"].append(chunk.id)
    current = {chunk.id for chunk in chunks}

    # Serialize writers on this machine and journal managed IDs before the first upsert.
    with track_path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = json.loads(track_path.read_text()) if track_path.exists() else {}
        managed = {vector_id for entry in previous.get("documents", {}).values() for vector_id in entry["ids"]}
        managed.update(previous.get("pending", []))
        temporary = track_path.with_suffix(".tmp")
        temporary.write_text(json.dumps({**previous, "pending": sorted(managed | current)}))
        temporary.replace(track_path)
        for batch in batched(chunks, 64):
            vectors = embed([chunk.page_content for chunk in batch])
            response = index.documents.upsert(documents=[
                {
                    "_id": chunk.id, "embedding": vector, **chunk.metadata,
                    "text": chunk.page_content, "embedding_model": model_name(),
                    "embedding_provider": "openrouter",
                }
                for chunk, vector in zip(batch, vectors, strict=True)
            ], namespace=namespace)
            if response.upserted_count != len(batch):
                raise FeatureError("Pinecone accepted only part of a batch. Retry ingestion.")
        for batch in batched(sorted(managed - current), 100):
            index.documents.delete(ids=list(batch), namespace=namespace)
        temporary.write_text(json.dumps({"documents": records, "embedding_model": model_name()}, indent=2))
        temporary.replace(track_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--create-index", action="store_true", help="Create the index if absent after confirming plan and region.")
    args = parser.parse_args()
    try:
        print(validate_dataset())
        documents = load_documents()
        chunks = prepare_chunks(documents)
        print(f"{len(documents)} documents → {len(chunks)} token-checked vectors planned at {dimension()} dimensions via {model_name()}.")
        if args.dry_run:
            print("Dry run complete. No OpenRouter or Pinecone requests.")
            return
        required("OPENROUTER_API_KEY")
        state_dir = ROOT / ".incidentiq"
        state_dir.mkdir(exist_ok=True)
        with pinecone_store.connect(create=args.create_index) as (index, host):
            namespace = pinecone_store.namespace()
            key = hashlib.sha256(f"{host}/{namespace}".encode()).hexdigest()[:24]
            write_vectors(index, namespace, chunks, state_dir / f"pinecone-{key}.json")
        print(f"Upserted {len(chunks)} vectors in {namespace}.")
    except FeatureError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
