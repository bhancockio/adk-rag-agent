"""
Corpora router - manage user-owned RAG corpora.
"""

from fastapi import APIRouter, Depends

from app.models.corpus import CorpusCreate, CorpusResponse
from app.models.user import User
from app.services.rag_service import rag_service
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/corpora",
    tags=["corpora"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", response_model=list[CorpusResponse])
def list_user_corpora(user: User = Depends(get_current_user)):
    """List corpora for the current user."""
    # In production: filter by user ownership (e.g., tag corpus name user_{id})
    return rag_service.list_corpora_for_user(user)


@router.post("/", response_model=CorpusResponse, status_code=201)
def create_user_corpus(req: CorpusCreate, user: User = Depends(get_current_user)):
    """Create a new corpus for the current user."""
    # Requires ToolContext wiring in production; here we build one inline
    # since RagService helpers accept an optional ToolContext.
    raise NotImplementedError("Requires ToolContext wiring")
