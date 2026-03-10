from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

model = SentenceTransformer("all-MiniLM-L6-v2")

VECTOR_DB_PATH = "vector_db"
COLLECTION_NAME = "football_knowledge"


def _run_qdrant_search(client: QdrantClient, query_vector, limit: int = 3):
    """Support multiple qdrant-client versions."""
    if hasattr(client, "search"):
        return client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            limit=limit,
        )

    if hasattr(client, "query_points"):
        try:
            response = client.query_points(
                collection_name=COLLECTION_NAME,
                query=query_vector,
                limit=limit,
                with_payload=True,
            )
        except TypeError:
            response = client.query_points(
                collection_name=COLLECTION_NAME,
                query_vector=query_vector,
                limit=limit,
                with_payload=True,
            )
        return getattr(response, "points", response)

    raise RuntimeError("Unsupported qdrant-client version: no search/query_points method found.")


def vector_search(query: str):
    embedding = model.encode(query)
    query_vector = embedding.tolist() if hasattr(embedding, "tolist") else embedding

    client = QdrantClient(path=VECTOR_DB_PATH)
    try:
        results = _run_qdrant_search(client, query_vector, limit=3)
    finally:
        close = getattr(client, "close", None)
        if callable(close):
            close()

    docs = []
    for r in results:
        payload = getattr(r, "payload", None) or {}
        text = payload.get("text")
        if text:
            docs.append(text)

    if not docs:
        return "No relevant football knowledge found."

    return "\n".join(docs)
