"""
Billing & usage tracking service.

In production, swap the in-memory counters for Firestore/Redis + Stripe/Paddle webhooks.
"""

import time
from collections import defaultdict
from typing import Dict

from app.models.user import User, Plan

# Plan quotas (queries per day, max corpora)
PLAN_QUOTAS: Dict[Plan, dict] = {
    Plan.FREE: {"queries_per_day": 100, "corpora_quota": 2, "price_monthly": 0},
    Plan.PRO: {"queries_per_day": 5000, "corpora_quota": 10, "price_monthly": 29},
    Plan.ENTERPRISE: {"queries_per_day": 50000, "corpora_quota": 50, "price_monthly": 199},
}


class BillingService:
    def __init__(self):
        # Key: "queries:{user_id}:{date}" -> count
        self._usage: Dict[str, int] = defaultdict(int)

    def plan_limits(self, plan: Plan) -> dict:
        return PLAN_QUOTAS.get(plan, PLAN_QUOTAS[Plan.FREE])

    def _usage_key(self, user_id: str) -> str:
        today = time.strftime("%Y-%m-%d")
        return f"queries:{user_id}:{today}"

    def can_query(self, user: User) -> tuple[bool, str]:
        """Return (allowed, reason)."""
        limits = self.plan_limits(user.plan)
        key = self._usage_key(user.id)
        used = self._usage.get(key, 0)
        if used >= limits["queries_per_day"]:
            return False, f"Daily query limit ({limits['queries_per_day']}) reached for {user.plan.value} plan"
        return True, ""

    def record_query(self, user: User) -> None:
        key = self._usage_key(user.id)
        self._usage[key] = self._usage.get(key, 0) + 1

    def can_create_corpus(self, user: User, current_count: int) -> tuple[bool, str]:
        limits = self.plan_limits(user.plan)
        if current_count >= limits["corpora_quota"]:
            return False, f"Corpus limit ({limits['corpora_quota']}) reached for {user.plan.value} plan"
        return True, ""

    def usage_summary(self, user: User) -> dict:
        limits = self.plan_limits(user.plan)
        key = self._usage_key(user.id)
        used = self._usage.get(key, 0)
        return {
            "queries_today": used,
            "queries_limit": limits["queries_per_day"],
            "plan": user.plan.value,
            "price_monthly": limits["price_monthly"],
        }


billing = BillingService()