# src/services/qdrant_client.py
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, Filter, FieldCondition, MatchValue
from src.config import settings

client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)

def init_collection():
    if not client.collection_exists(settings.COLLECTION_NAME):
        client.create_collection(
            collection_name=settings.COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )

def upsert_points(points):
    client.upsert(
        collection_name=settings.COLLECTION_NAME,
        points=points
    )

def search(query_vector, top_k=5, paper_ids=None):
    search_filter = None
    if paper_ids:
        conditions = [
            FieldCondition(key="paper_id", match=MatchValue(value=pid))
            for pid in paper_ids
        ]
        search_filter = Filter(should=conditions) if len(conditions) > 1 else Filter(must=conditions)

    return client.search(
        collection_name=settings.COLLECTION_NAME,
        query_vector=query_vector,
        limit=top_k,
        query_filter=search_filter
    )