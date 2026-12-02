"""
FastAPI app: multi-tenant RAG API with auth, billing, and usage tracking.
"""

import logging
import time

from fastapi import FastAPI, Depends
from fastapi.security import APIKeyHeader

from app.routers import query, admin, corpora
from app.dependencies import get_current_user

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="RAG SaaS Starter",
    description="Multi-tenant RAG-as-a-Service API powered by Vertex AI",
    version="0.1.0",
)

# Include routers with auth dependency
app.include_router(query.router, prefix="/v1", dependencies=[Depends(get_current_user)])
app.include_router(corpora.router, prefix="/v1", dependencies=[Depends(get_current_user)])
app.include_router(admin.router, prefix="/admin", dependencies=[Depends(get_current_user)])


@app.get("/")
def root():
    return {"name": "RAG SaaS Starter", "version": "0.1.0", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok", "ts": int(time.time())}