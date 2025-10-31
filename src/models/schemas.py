# src/models/schemas.py
from pydantic import BaseModel
from typing import List, Optional

class Citation(BaseModel):
    paper_title: str
    section: str
    page: int
    relevance_score: float

class QueryRequest(BaseModel):
    question: str
    top_k: int = 5
    paper_ids: Optional[List[int]] = None

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]
    sources_used: List[str]
    confidence: float

class Paper(BaseModel):
    id: int
    title: str
    authors: str
    year: Optional[int]
    filename: str