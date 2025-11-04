from typing import List
import re
from ..core.logger import logger
import nltk

# Ensure punkt is available; will download at runtime if missing.
try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt")

def sliding_window(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be > overlap")
    tokens = text.split()
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunk = " ".join(tokens[start:end])
        chunks.append(chunk)
        if end == len(tokens):
            break
        start = end - overlap
    logger.info(f"Created {len(chunks)} sliding chunks")
    return chunks

def sentence_chunks(text: str, max_chunk_tokens: int = 500) -> List[str]:
    sentences = nltk.tokenize.sent_tokenize(text)
    chunks = []
    current = []
    current_len = 0
    for s in sentences:
        s_len = len(s.split())
        if current_len + s_len > max_chunk_tokens and current:
            chunks.append(" ".join(current))
            current = [s]
            current_len = s_len
        else:
            current.append(s)
            current_len += s_len
    if current:
        chunks.append(" ".join(current))
    logger.info(f"Created {len(chunks)} sentence-based chunks")
    return chunks

def chunk_text(text: str, strategy: str = "sliding", chunk_size: int = 500, chunk_overlap: int = 50):
    if strategy == "sliding":
        return sliding_window(text, chunk_size=chunk_size, overlap=chunk_overlap)
    elif strategy == "sentence":
        return sentence_chunks(text, max_chunk_tokens=chunk_size)
    else:
        raise ValueError("Unknown chunking strategy")
