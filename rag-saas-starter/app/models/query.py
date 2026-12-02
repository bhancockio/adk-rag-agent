"""
Query request/response models.
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    corpus_id: Optional[str] = None  # optional: use user's default corpus


class SourceDoc(BaseModel):
    source_uri: str = ""
    source_name: str = ""
    text: str = ""
    score: float = 0.0


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc] = []
    corpus_id: str
    latency_ms: int


class UsageResponse(BaseModel):
    queries_today: int
    queries_limit: int
    corpora_count: int
    corpora_limit: int
    plan: str