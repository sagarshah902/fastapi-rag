from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from typing import List, Dict, Any
from ..core.config import settings
from ..core.logger import logger

client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)

def ensure_collection(vector_size: int):
    existing = client.get_collections().collections
    colnames = [c.name for c in existing]
    if settings.QDRANT_COLLECTION not in colnames:
        client.recreate_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=qmodels.VectorParams(size=vector_size, distance=qmodels.Distance.COSINE),
        )
        logger.info("Qdrant collection created")
    else:
        logger.info("Qdrant collection already exists")

def upsert_vectors(vectors: List[List[float]], metadatas: List[Dict[str, Any]], ids: List[str]):
    points = []
    for i, emb in enumerate(vectors):
        payload = dict(metadata=metadatas[i])
        points.append(qmodels.PointStruct(id=ids[i], vector=emb, payload=metadatas[i]))
    client.upsert(collection_name=settings.QDRANT_COLLECTION, points=points)
    return len(points)

def search_by_vector(vector: List[float], top_k: int = 4):
    result = client.search(collection_name=settings.QDRANT_COLLECTION, query_vector=vector, limit=top_k)
    # result is list of ScoredPoint
    return result
