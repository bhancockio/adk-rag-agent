"""
Query router - authenticated endpoints for asking questions.
"""

from fastapi import APIRouter, Depends

from app.models.query import QueryRequest, QueryResponse, SourceDoc, UsageResponse
from app.services.rag_service import rag_service
from app.services.billing import billing
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/query",
    tags=["query"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=QueryResponse)
def do_query(
    req: QueryRequest,
    user=Depends(get_current_user),
):
    """Run a RAG query. Daily quota enforced via billing service."""
    response = rag_service.query(user, req)
    return response


@router.get("/usage", response_model=UsageResponse)
def get_usage(user=Depends(get_current_user)):
    """Return current user's usage summary."""
    return billing.usage_summary(user)