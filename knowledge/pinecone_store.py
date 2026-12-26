"""Read and write vectors in the configured IncidentIQ serverless namespace."""
from contextlib import contextmanager
from itertools import batched

from pinecone import Pinecone
from pinecone.errors import NotFoundError, PineconeError
from pinecone.models.documents.score_by import DenseVectorQuery
from pinecone.models.indexes import ManagedDeployment
from pinecone.models.indexes.schema import DenseVectorField

from config import FeatureError, Unavailable, integer, required, value
from knowledge.document_loader import identifier, manifest
from knowledge.embeddings import dimension, embed, model_name


DEFAULT_INDEX_NAME = "incidentiq-knowledge-openrouter"
DEFAULT_NAMESPACE = "incidentiq"


def namespace():
    return value("PINECONE_NAMESPACE", DEFAULT_NAMESPACE) or DEFAULT_NAMESPACE


@contextmanager
def connect(create=False):
    key = required("PINECONE_API_KEY")
    name = value("PINECONE_INDEX_NAME", DEFAULT_INDEX_NAME)
    try:
        with Pinecone(api_key=key, timeout=12) as client:
            try:
                info = client.indexes.describe(name)
            except NotFoundError:
                if not create:
                    raise Unavailable("Pinecone index is missing. See the ingestion setup in README.") from None
                info = client.indexes.create(
                    name=name, timeout=120,
                    schema={"fields": {"embedding": {
                        "type": "dense_vector", "dimension": dimension(), "metric": "cosine",
                    }}},
                    deployment={
                        "deployment_type": "managed",
                        "cloud": value("PINECONE_CLOUD", "aws"),
                        "region": value("PINECONE_REGION", "us-east-1"),
                    },
                )
            field = info.schema.fields.get("embedding")
            if any(getattr(item, "embed", None) for item in info.schema.fields.values()):
                raise FeatureError(
                    "This Pinecone index uses integrated embedding. For OpenRouter vectors, set "
                    "PINECONE_INDEX_NAME to a separate bring-your-own-vectors document index."
                )
            if not isinstance(field, DenseVectorField) or field.dimension != dimension() or field.metric != "cosine":
                raise FeatureError(
                    f"Use a Pinecone document index with a dense vector field named embedding, "
                    f"{dimension()} dimensions, and cosine similarity."
                )
            if not info.status.ready:
                raise Unavailable("Pinecone index is provisioning. Try again once it is ready.")
            if not isinstance(info.deployment, ManagedDeployment):
                raise FeatureError("IncidentIQ requires a serverless Pinecone index for complete document lookup.")
            with client.index(host=info.host) as index:
                yield index, info.host
    except PineconeError:
        raise Unavailable("Pinecone request failed. Check the key, index, account region and connectivity.") from None


def metadata_filter(
    *, application=None, application_id=None, document_type=None, severity=None,
    root_cause_id=None, incident_id=None, document_id=None, start_epoch=None, end_epoch=None,
):
    if document_type not in (None, "incident", "rca", "runbook", "policy"):
        raise FeatureError("Unknown document type.")
    if severity not in (None, "P1", "P2", "P3", "P4"):
        raise FeatureError("Use a severity from P1 to P4.")
    if start_epoch is not None and end_epoch is not None and start_epoch > end_epoch:
        raise FeatureError("The start date must precede or equal the end date.")
    fields = {
        "application": application, "application_id": application_id, "document_type": document_type,
        "severity": severity, "root_cause_id": root_cause_id, "incident_id": incident_id,
        "document_id": document_id, "dataset_version": manifest()["dataset_version"],
        "embedding_model": model_name(), "embedding_provider": "openrouter",
    }
    for name in ("application_id", "root_cause_id", "incident_id", "document_id"):
        if fields[name] is not None:
            identifier(fields[name])
    filters = [{key: {"$eq": item}} for key, item in fields.items() if item is not None]
    if start_epoch is not None:
        filters.append({"incident_date_epoch": {"$gte": start_epoch}})
    if end_epoch is not None:
        filters.append({"incident_date_epoch": {"$lte": end_epoch}})
    return {"$and": filters}


def result(record, score=None):
    metadata = {key: item for key, item in record.to_dict().items() if key not in {"_id", "_score", "embedding"}}
    return {
        "document_id": metadata["document_id"], "chunk_id": record.id,
        "title": metadata["title"], "text": metadata.pop("text"), "score": score,
        "source": metadata["source"], "metadata": metadata,
    }


def search(query, **filters):
    if not 1 <= len(query.strip()) <= 800:
        raise FeatureError("Enter a semantic search query of 1 to 800 characters.")
    selected = metadata_filter(**filters)
    top_k = integer("RAG_TOP_K", 5, 1, 20)
    try:
        threshold = float(value("RAG_MIN_SCORE") or "-1")
        if not -1 <= threshold <= 1:
            raise ValueError
    except ValueError:
        raise FeatureError("RAG_MIN_SCORE must be between -1 and 1 or left blank.") from None
    with connect() as (index, _):
        try:
            response = index.documents.search(
                score_by=[DenseVectorQuery(field="embedding", values=embed([query])[0])],
                top_k=top_k, filter=selected, namespace=namespace(), include_fields=["*"],
            )
        except NotFoundError:
            return []
        return [result(match, match.score) for match in response.matches
                if match.score is not None and match.score >= threshold]


def get_document(document_id):
    identifier(document_id)
    version = manifest()["dataset_version"]
    with connect() as (index, _):
        chunks = []
        try:
            listed = index.documents.list(prefix=f"{document_id}-chunk-", namespace=namespace())
            for batch in batched((entry.id for entry in listed), 100):
                records = index.documents.fetch(ids=list(batch), namespace=namespace()).documents
                for record in records.values():
                    if record.get("document_id") == document_id and record.get("dataset_version") == version:
                        chunks.append(result(record))
        except NotFoundError:
            return []
    chunks.sort(key=lambda item: item["metadata"]["chunk_index"])
    if chunks and (
        [item["metadata"]["chunk_index"] for item in chunks] != list(range(len(chunks)))
        or any(item["metadata"]["chunk_count"] != len(chunks) for item in chunks)
        or len({item["metadata"]["sha256"] for item in chunks}) != 1
    ):
        raise Unavailable("Pinecone returned an incomplete document. Retry after ingestion has settled.")
    return chunks


def stats():
    with connect() as (index, _):
        try:
            scope = index.namespaces.describe(name=namespace())
            count = scope.record_count
        except NotFoundError:
            count = 0
        return {"namespace": namespace(), "vectors": count}
