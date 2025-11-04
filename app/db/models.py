from sqlmodel import SQLModel, Field
from typing import Optional, Dict
from datetime import datetime
from sqlalchemy import Column, String, JSON


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    doc_id: str  # original filename or generated id
    title: Optional[str] = None
    page_num: Optional[int] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    source: Optional[str] = None
    doc_metadata: Optional[Dict] = Field(default=None, sa_column=Column(JSON))


class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    date: str  # ISO date string (YYYY-MM-DD)
    time: str  # HH:MM or ISO time
    created_at: datetime = Field(default_factory=datetime.utcnow)
