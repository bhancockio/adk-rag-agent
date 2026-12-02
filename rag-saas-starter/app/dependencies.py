"""
FastAPI dependencies for auth and request context.
"""

from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader

from app.models.user import User

# In-memory demo store (swap for Firestore/Redis in production)
_users_db: dict[str, User] = {
    "demo-key": User(
        id="demo-user",
        email="demo@example.com",
        plan="free",
        api_key="demo-key",
        corpora_quota=2,
        queries_per_day=100,
    ),
}

api_key_header = APIKeyHeader(name="Authorization", auto_error=False)


def get_current_user(api_key: str = Security(api_key_header)) -> User:
    """Validate API key (Bearer prefix optional)."""
    if not api_key:
        raise HTTPException(status_code=401, detail="Missing API key")
    key = api_key.replace("Bearer ", "").strip()
    user = _users_db.get(key)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return user