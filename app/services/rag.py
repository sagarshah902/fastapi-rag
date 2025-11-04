from typing import List, Dict, Any, Optional
from .embeddings import embed_texts
from .vectorstore_qdrant import search_by_vector
from ..core.config import settings
from ..core.logger import logger
import redis
import json

# Redis client for session history
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

# Local embedding model loaded once
from sentence_transformers import SentenceTransformer
local_model = SentenceTransformer(settings.LOCAL_EMBEDDING_MODEL)


def add_message_to_session(session_id: str, role: str, content: str, max_history: int = 20):
    key = f"chat:{session_id}"
    redis_client.rpush(key, json.dumps({"role": role, "content": content}))
    redis_client.ltrim(key, -max_history, -1)


def get_session_history(session_id: str) -> List[Dict[str, str]]:
    key = f"chat:{session_id}"
    items = redis_client.lrange(key, 0, -1)
    messages = [json.loads(i) for i in items] if items else []
    return messages


def retrieve_documents(query: str, top_k: int = 4):
    emb = embed_texts([query])[0]
    results = search_by_vector(emb, top_k=top_k)
    docs = []
    for r in results:
        payload = r.payload or {}
        docs.append({
            "score": r.score,
            "id": r.id,
            "payload": payload
        })
    return docs


def build_prompt(query: str, docs: List[Dict[str, Any]], history: Optional[List[Dict[str, str]]] = None) -> str:
    system = "You are a helpful assistant answering user questions using the provided context. Use only the context; if no answer, say you don't know."
    context_texts = []
    for d in docs:
        payload = d.get("payload", {})
        text = payload.get("text", "")
        source = payload.get("source", "")
        context_texts.append(f"Source ({source}):\n{text}\n---")
    context_block = "\n\n".join(context_texts) if context_texts else ""
    hist_block = ""
    if history:
        hist_lines = [f"{m['role']}: {m['content']}" for m in history]
        hist_block = "\n".join(hist_lines)
    prompt = f"{system}\n\nConversation history:\n{hist_block}\n\nContext:\n{context_block}\n\nUser question:\n{query}\n\nAnswer concisely using the context."
    return prompt


def call_llm(prompt: str) -> str:
    """
    Local LLM fallback:
    - Uses a simple retrieval-based answer if OpenAI API is not configured.
    """
    if settings.OPENAI_API_KEY:
        try:
            import openai
            openai.api_key = settings.OPENAI_API_KEY
            resp = openai.ChatCompletion.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=512,
                temperature=0.0,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            logger.exception("OpenAI call failed")
            raise
    else:
        # LOCAL fallback: return a concise answer from the context
        try:
            # Extract "Context:" block
            if "Context:" in prompt:
                context = prompt.split("Context:")[-1].split("User question:")[0].strip()
                if context:
                    # Return first 1-2 sentences as local response
                    sentences = context.split("\n")
                    response = " ".join(sentences[:2]).strip()
                    return response or "I don't know based on the documents."
            return "I don't know based on the documents."
        except Exception as e:
            logger.exception("Local LLM fallback failed")
            return "I don't know based on the documents."
