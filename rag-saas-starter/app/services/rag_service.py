"""
RAG service wrapping the existing Vertex AI RAG agent tools.

Each tenant/user is mapped to their own Vertex AI RAG corpus so data stays isolated.
This imports from the sibling `rag_agent` package so it reuses your existing tools
(rag_query, list_corpora, create_corpus, add_data, get_corpus_info, ...).
"""

import logging
import time
import os
import sys
from typing import List, Optional

# Make the sibling rag_agent package importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from vertexai import rag
from rag_agent.tools import (
    rag_query as _rag_query,
    create_corpus as _create_corpus,
    list_corpora as _list_corpora,
    get_corpus_info as _get_corpus_info,
    add_data as _add_data,
    check_corpus_exists,
)

from app.models.user import User
from app.models.query import QueryRequest, QueryResponse, SourceDoc
from app.services.billing import billing

logger = logging.getLogger(__name__)


class RagService:
    def __init__(self):
        self.corpus_registry: dict[str, str] = {}  # user_id -> corpus display name

    def _corpus_name_for_user(self, user: User) -> str:
        """Derive a unique corpus display name per user."""
        return f"user_{user.id.replace('-', '_')}"

    def _ensure_user_corpus(self, user: User, tool_context=None):
        """Create a corpus for the user if one doesn't exist yet."""
        name = self._corpus_name_for_user(user)
        if check_corpus_exists(name, tool_context):
            return name

        # Respect billing quota
        current_corpora = len(_list_corpora().get("corpora", []))
        ok, reason = billing.can_create_corpus(user, current_corpora)
        if not ok:
            raise RuntimeError(reason)

        result = _create_corpus(name, tool_context)
        if result.get("status") != "success":
            raise RuntimeError(result.get("message", "Failed to create corpus"))
        return name

    def query(self, user: User, req: QueryRequest, tool_context=None) -> QueryResponse:
        """Run a RAG query for a user, enforcing usage quotas."""
        ok, reason = billing.can_query(user)
        if not ok:
            raise RuntimeError(reason)

        corpus_id = req.corpus_id or self._corpus_name_for_user(user)
        start = time.time()

        result = _rag_query(corpus_id, req.query, tool_context)

        elapsed_ms = int((time.time() - start) * 1000)
        billing.record_query(user)

        if result.get("status") == "error":
            raise RuntimeError(result.get("message", "Query failed"))

        sources = [
            SourceDoc(
                source_uri=r.get("source_uri", ""),
                source_name=r.get("source_name", ""),
                text=r.get("text", ""),
                score=r.get("score", 0.0),
            )
            for r in result.get("results", [])
        ]

        return QueryResponse(
            answer=result.get("message", ""),
            sources=sources,
            corpus_id=corpus_id,
            latency_ms=elapsed_ms,
        )

    def list_corpora_for_user(self, user: User, tool_context=None) -> List[dict]:
        """List all corpora (you can filter by ownership tag in production)."""
        result = _list_corpora()
        return result.get("corpora", [])

    def get_corpus_info(self, user: User, corpus_id: str, tool_context=None) -> dict:
        return _get_corpus_info(corpus_id, tool_context)

    def add_data_to_corpus(
        self, user: User, corpus_id: str, paths: List[str], tool_context=None
    ) -> dict:
        """Add data sources (Google Drive URLs or GCS paths) to a corpus."""
        return _add_data(corpus_id, paths, tool_context)


rag_service = RagService()