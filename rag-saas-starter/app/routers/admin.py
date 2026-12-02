"""
Admin router - billing, plans, usage overview (restricted).
"""

from fastapi import APIRouter, Depends

from app.models.user import User, Plan
from app.services.billing import billing
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    responses={404: {"description": "Not found"}},
)


@router.get("/usage", status_code=200)
def get_usage(user: User = Depends(get_current_user)):
    """Return current plan and usage summary."""
    return billing.usage_summary(user)


@router.get("/plan", status_code=200)
def get_plan(user: User = Depends(get_current_user)):
    """Return current plan and its limits."""
    limits = billing.plan_limits(user.plan)
    return {
        "plan": user.plan.value,
        "queries_per_day": limits["queries_per_day"],
        "corpora_quota": limits["corpora_quota"],
        "price_monthly": limits["price_monthly"],
    }


@router.post("/upgrade", status_code=200)
def upgrade_plan(user: User = Depends(get_current_user), plan: str):
    """Upgrade plan (demo: in-memory; Stripe webhook would update DB)."""
    try:
        user.plan = Plan(plan)
        user.corpora_quota = billing.plan_limits(user.plan)["corpora_quota"]
        user.queries_per_day = billing.plan_limits(user.plan)["queries_per_day"]
        return {"new_plan": user.plan.value, "price_monthly": billing.plan_limits(user.plan)["price_monthly"]}
    except Exception:
        return {"detail": "Invalid plan"}
