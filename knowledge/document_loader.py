"""Read the authoritative catalog and split Markdown into deterministic chunks."""
import hashlib
import json
import re
import subprocess
import sys

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import DATASET, FeatureError, integer


def manifest(root=DATASET):
    try:
        return json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise FeatureError("The knowledge manifest is missing or unreadable.") from None


def validate_dataset(root=DATASET):
    root = root.resolve()
    validator = root / "validate_knowledge.py"
    if not validator.is_file():
        raise FeatureError("The supplied dataset validator is missing from incidentiq-knowledge.")
    result = subprocess.run(
        [sys.executable, str(validator)], capture_output=True, text=True, cwd=root,
    )
    if result.returncode:
        raise FeatureError(result.stdout.strip() or "The supplied dataset validator failed.")
    return result.stdout.strip()


def load_documents(root=DATASET):
    dataset = manifest(root)
    documents = []
    seen = set()
    try:
        catalog_path = "data/document_metadata.jsonl"
        catalog = (root / catalog_path).read_bytes()
        if hashlib.sha256(catalog).hexdigest() != dataset["files"].get(catalog_path):
            raise FeatureError("The document catalog checksum differs from the supplied manifest.")
        for line in catalog.decode("utf-8").splitlines():
            metadata = json.loads(line)
            source = metadata["source"]
            document_id = metadata["document_id"]
            path = (root / source).resolve()
            if not path.is_relative_to((root / "data").resolve()) or path.suffix != ".md":
                raise FeatureError(f"Invalid Markdown source for {document_id}.")
            if document_id in seen:
                raise FeatureError(f"Duplicate document ID {document_id}.")
            seen.add(document_id)
            content = path.read_bytes()
            checksum = hashlib.sha256(content).hexdigest()
            if checksum != metadata["sha256"] or checksum != dataset["files"].get(source):
                raise FeatureError(f"Checksum mismatch for {document_id}.")
            documents.append(Document(
                id=document_id, page_content=content.decode("utf-8"),
                metadata={**metadata, "dataset_version": dataset["dataset_version"]},
            ))
        if len(documents) != dataset["counts"]["documents"]:
            raise FeatureError("The catalog document count differs from the manifest.")
    except (OSError, ValueError, KeyError, TypeError):
        raise FeatureError("The catalog or a referenced Markdown file is missing or unreadable.") from None
    return documents


def chunk_documents(documents, fits=lambda text: True):
    size = integer("RAG_CHUNK_SIZE", 800, 100, 4000)
    overlap = integer("RAG_CHUNK_OVERLAP", 100, 0, size - 1)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size, chunk_overlap=overlap,
        separators=[r"\n(?=#{1,6} )", r"\n\n", r"\n", " ", ""],
        is_separator_regex=True,
    )
    chunks = []
    for document in documents:
        pieces = []
        for block in splitter.split_text(document.page_content):
            # Shrink only when the actual model tokenizer reports overflow.
            while not fits(block):
                cutoff = len(block) // 2
                boundary = block.rfind(" ", cutoff // 2, cutoff)
                cutoff = boundary if boundary > 0 else cutoff
                if cutoff < 2:
                    raise FeatureError("The embedding token limit is too small for a document chunk.")
                while not fits(block[:cutoff].rstrip()):
                    cutoff //= 2
                    if cutoff < 1:
                        raise FeatureError("The embedding token limit is too small for a document chunk.")
                pieces.append(block[:cutoff].rstrip())
                block = block[cutoff:].lstrip()
            pieces.append(block)
        for index, piece in enumerate(pieces):
            vector_id = f"{document.id}-chunk-{index:03d}"
            chunks.append(Document(
                id=vector_id, page_content=piece, metadata={
                    **document.metadata, "chunk_index": index, "chunk_count": len(pieces),
                    "vector_id": vector_id,
                },
            ))
    return chunks


def identifier(text):
    if not re.fullmatch(r"[A-Z][A-Z0-9-]{1,63}", text):
        raise FeatureError("Use a valid uppercase dataset identifier, such as APP-KAFKA or RCA-INC-164.")
    return text
