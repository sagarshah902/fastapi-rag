from pydantic import BaseModel, EmailStr
from typing import List, Optional, Literal

class IngestResponse(BaseModel):
    inserted_vectors: int
    document_id: str

class ChunkRequest(BaseModel):
    strategy: Literal["sliding", "sentence"] = "sliding"
    chunk_size: int = 500
    chunk_overlap: int = 50

class BookingIn(BaseModel):
    name: str
    email: EmailStr
    date: str
    time: str

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    top_k: Optional[int] = 4
