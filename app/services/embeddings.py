from typing import List
from ..core.config import settings
from ..core.logger import logger

def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Choose embedding provider based on settings and return embeddings.
    """
    provider = settings.EMBEDDING_PROVIDER.lower()
    if provider == "openai":
        return embed_with_openai(texts)
    elif provider == "local":
        return embed_with_sentence_transformers(texts)
    else:
        raise ValueError("Unsupported embedding provider: use 'openai' or 'local'")

def embed_with_openai(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using OpenAI API (text-embedding-3-small).
    """
    try:
        import openai

        response = openai.Embedding.create(
            model="text-embedding-3-small",
            input=texts,
            api_key=settings.OPENAI_API_KEY
        )

        embeddings = [item["embedding"] for item in response["data"]]
        return embeddings

    except Exception as e:
        logger.exception("OpenAI embedding failed")
        raise RuntimeError(f"Failed to generate OpenAI embeddings: {e}") from e

def embed_with_sentence_transformers(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using a local SentenceTransformer model.
    """
    try:
        from sentence_transformers import SentenceTransformer

        model_name = settings.LOCAL_EMBEDDING_MODEL
        model = SentenceTransformer(model_name)
        embeddings = model.encode(texts, show_progress_bar=False)

        return [emb.tolist() for emb in embeddings]

    except Exception as e:
        logger.exception("Local embedding failed")
        raise RuntimeError(f"Failed to generate local embeddings: {e}") from e
