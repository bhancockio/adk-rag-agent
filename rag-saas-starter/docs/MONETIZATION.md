# RAG SaaS Starter — Monetization & Go-to-Market Guide

## Quick Monetization Models

| Model | How It Works | Implementation Notes |
|-------|-------------|---------------------|
| **Free tier + Paid upgrade** | Free users get 100 queries/day, 2 corpora → upgrade to PRO for $29/mo, 5000 queries/day, 10 corpora | Already wired in `app/services/billing.py` via `Plan.FREE` → `Plan.PRO` |
| **Pay-per-query** | Charge per query (e.g., $0.01 per query) after free quota | Would integrate Stripe or Paddle billing in production; swap `plan_limits()` with per-query ledger |
| **Seat-based** | Charge per user account / seat; enterprise gets dedicated corpus + SLA | Add `User.owner_org_id`, add enterprise admin dashboard |
| **Volume discounts** | Tiered pricing based on annual commitment | Track annual spend in DB; apply discounts in billing logic |

## Step-by-Step Monetization Checklist

1. **Set up Stripe or Paddle** (recommended: Stripe)
   - Create product: "RAG SaaS — Free Trial"
   - Create product: "RAG SaaS — Pro ($29/mo)"
   - Create product: "RAG SaaS — Enterprise ($199/mo)"
   - Set up webhooks: `checkout.session.completed`, `invoice.payment_succeeded`, `customer.subscription.updated`

2. **Swap the in-memory store** (`_users_db`, `_usage`) for persistent storage
   - **Firestore** is ideal: lightweight, realtime, easy webhook callbacks
   - Or Redis + PostgreSQL if you already have a DB
   - Store: `user`, `plan`, `queries_today`, `corpora_count`, `subscription_id`

3. **Update `billing.py`** to read/write from persistent store
   - `can_query()` → check user's `queries_today` < `plan.queries_per_day`
   - `record_query()` → increment Firestore doc field
   - `plan_limits()` → read from plan config (keep the dict for simplicity, but pull from DB per user)

4. **Add Stripe integration** (`scripts/stripe_webhook.py` sample)
   - Verify webhook signature
   - On `checkout.session.completed`: create/update user record, set `plan = Plan.PRO`
   - On `invoice.payment_failed`: downgrade to FREE or send reminder

5. **Expose a `/subscribe` web flow**
   - GET `/v1/subscribe` → redirect to Stripe Checkout Session
   - On success, Stripe webhook updates user plan in DB

6. **Add usage dashboard** (`/admin/usage`, `/v1/query/usage`)
   - Show queries used / limit remaining
   - Show corpora count / quota
   - Offer upgrade CTA when approaching limits

7. **Set up rate limiting / abuse prevention**
   - Per-user IP + API-key rate limit (Redis + Lua scripts)
   - Global QPS cap to avoid Vertex AI quota exhaustion
   - Graceful 429 with `Retry-After` header

## Example Pricing Flow (Demo → Paid)

```
User signs up → gets demo API key "demo-key" (FREE plan)
├─ Uses 100 queries → hits daily limit
├─ Sees CTA: "Upgrade to PRO for $29/mo — 5000 queries/day"
├─ Clicks → redirects to Stripe Checkout
├─ Stripe webhook fires → user.plan = PRO in DB
├─ Now can query 5000 times/day
└─ Can create up to 10 corpora
```

## Deployment & Scaling

| Platform | Config | Notes |
|----------|--------|-------|
| **Google Cloud Run** | `Dockerfile` + `cloudrun.yaml` | Auto-scales, handles auth via IAP or API-key |
| **Google Cloud Run (fully managed)** | Add `AUTOMETRICS=true`, `AUTOTRACING=true` | Observability out of the box |
| **AWS Fargate** | Adapt `Dockerfile` for Python 3.11 on Linux | Swap `google-adk` for equivalent AWS SDKs |
| **Heroku** | `runtime.txt` + `Procfile` | Simpler but less flexible quotas |

## Data & Privacy (Critical for Monetization)

- **Per-user corpus isolation** — each user gets their own corpus name (`user_{id}`). No cross-talk.
- **IAM + API-key auth** — validate API key on every request; don't trust origin IP alone.
- **Vertex AI quotas** — monitor `vertexai.googleapis.com/rag_requests`; set QPS limits in your gateway.
- **Retention** — purge daily usage counters after midnight UTC; archive old corpora via the admin API.

## Extending for Enterprise

- Add `org_id` to user model → shared corpora within organization
- Add SSO (SAML/OIDC) via Google Identity Platform or Auth0
- Add SLA-backed corpus creation (guaranteed latency < X ms)
- Add audit logging (who queried what, when, with which corpus)

## Quick Start to Revenue

1. `cd rag-saas-starter && pip install -r requirements.txt`
2. `export GOOGLE_CLOUD_PROJECT=adk-rag-yt && export GOOGLE_CLOUD_LOCATION=us-central1`
3. `python -m uvicorn app.main:app --host 0.0.0.0 --port 8080`
4. Test: `curl -X POST http://localhost:8080/v1/query \
     -H "Authorization: Bearer demo-key" \
     -d '{"query":"What is the capital of France?"}'`
5. Upgrade to Stripe, Firestore, and you're live.

---

**Next steps**: Read `docs/DEPLOYMENT.md` (if exists) or run `python scripts/setup_demo.py` to spin up the Streamlit demo frontend.