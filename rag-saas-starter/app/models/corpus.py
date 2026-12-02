"""
Corpus models.
"""

from pydantic import BaseModel
from typing import List, Optional


class CorpusCreate(BaseModel):
    display_name: str


class CorpusResponse(BaseModel):
    resource_name: str
    display_name: str
    file_count: int = 0
    files: List[dict] = []