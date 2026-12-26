"""Generate document and query embeddings through OpenRouter."""
from math import hypot, isfinite

from openai import OpenAI, OpenAIError

from config import FeatureError, Unavailable, integer, required, value

DEFAULT_MODEL = "openai/text-embedding-3-small"
DEFAULT_DIMENSION = 512
MAX_INPUT_BYTES = 8191


def model_name():
    return value("EMBEDDING_MODEL", DEFAULT_MODEL)


def dimension():
    return integer("EMBEDDING_DIMENSION", DEFAULT_DIMENSION, 1, 20000)


def fits_model(text):
    # For text-embedding-3-small, UTF-8 length bounds the byte-pair token count.
    # This keeps chunk preparation offline and requires no tokenizer download.
    return len(text.encode("utf-8")) <= MAX_INPUT_BYTES


def embed(texts):
    if not texts:
        return []
    if any(not text.strip() or not fits_model(text) for text in texts):
        raise FeatureError("Embedding inputs must contain text and fit the input limit.")

    model = model_name()
    width = dimension()
    key = required("OPENROUTER_API_KEY")
    try:
        with OpenAI(
            api_key=key, base_url=value("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            timeout=20, max_retries=0,
        ) as client:
            response = client.embeddings.create(
                model=model, input=texts, dimensions=width, encoding_format="float",
            )
    except OpenAIError as error:
        status = getattr(error, "status_code", None)
        guidance = {
            400: "Check the model and embedding dimensions.",
            401: "Check OPENROUTER_API_KEY in the project .env or shell environment.",
            402: "Check the OpenRouter balance and the key's credit limit.",
            403: "Check the key's permissions and OpenRouter account policies.",
            429: "OpenRouter is rate limiting requests. Wait briefly before retrying.",
        }.get(status, "Check OpenRouter availability and connectivity.")
        details = f"HTTP {status}" if status is not None else "connection error"
        raise Unavailable(f"OpenRouter embeddings request failed ({details}). {guidance}") from None

    rows = sorted(response.data, key=lambda item: item.index)
    if [row.index for row in rows] != list(range(len(texts))):
        raise FeatureError("OpenRouter returned an incomplete embedding batch.")

    vectors = []
    for row in rows:
        vector = row.embedding
        if not all(isfinite(component) for component in vector):
            raise FeatureError("OpenRouter returned an invalid embedding vector.")
        if len(vector) == 1536 and width < 1536 and model == DEFAULT_MODEL:
            # Some providers return the full model width. OpenAI documents
            # shortening this model by taking a normalized prefix.
            vector = vector[:width]
            magnitude = hypot(*vector)
            if magnitude:
                vector = [component / magnitude for component in vector]
        if len(vector) != width:
            raise FeatureError(f"OpenRouter returned {len(vector)} dimensions, but the index requires {width}.")
        if not any(vector):
            raise FeatureError("OpenRouter returned a zero embedding vector.")
        vectors.append(vector)
    return vectors
