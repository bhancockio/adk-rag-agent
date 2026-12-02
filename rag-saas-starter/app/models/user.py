"""
User & plan models for multi-tenancy and billing.
"""

from enum import Enum
from pydantic import BaseModel


class Plan(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class User(BaseModel):
    id: str
    email: str
    plan: Plan = Plan.FREE
    api_key: str = ""
    corpora_quota: int = 2
    queries_per_day: int = 100
