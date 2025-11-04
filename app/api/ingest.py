from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from ..services.extractor import extract_text_from_pdf_bytes, extract_text_from_txt_bytes
from ..services.chunking import chunk_text
from ..services.embeddings import embed_texts
from ..services.vectorstore_qdrant import ensure_collection, upsert_vectors
from ..db.db import get_session
from ..db.models import Document
from ..schemas.schemas import IngestResponse, ChunkRequest
from ..core.config import settings
from ..core.logger import logger
from ..utils.text import clean_text
import uuid
import json

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/upload", response_model=IngestResponse)
async def upload_file(
    file: UploadFile = File(...),
    strategy: str = Form("sliding"),
    chunk_size: int = Form(500),
    chunk_overlap: int = Form(50),
):
    content = await file.read()
    filename = file.filename or str(uuid.uuid4())
    if filename.lower().endswith(".pdf"):
        text = extract_text_from_pdf_bytes(content)
    elif filename.lower().endswith(".txt"):
        text = extract_text_from_txt_bytes(content)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type. Only .pdf and .txt allowed.")
    text = clean_text(text)
    chunks = chunk_text(text, strategy=strategy, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    if not chunks:
        raise HTTPException(status_code=400, detail="No text extracted or chunks empty.")
    # embed chunks
    embeddings = embed_texts(chunks)
    vector_size = len(embeddings[0])
    ensure_collection(vector_size=vector_size)
    ids = [f"{uuid.uuid4()}" for _ in embeddings]
    # prepare metadata payload
    metadatas = []
    for i, chunk in enumerate(chunks):
        metadatas.append({"doc_id": filename, "chunk_index": i, "text": chunk, "source": filename})
    count = upsert_vectors(embeddings, metadatas, ids)
    # store documents metadata in SQL DB
    session = get_session()
    doc = Document(doc_id=filename, title=filename, metadata={"chunks": len(chunks)})
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return IngestResponse(inserted_vectors=count, document_id=filename)
