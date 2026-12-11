# Security, Privacy & Interoperability Architecture — CulinaMind AI v3.0

## 1. Authentication & Household Data Isolation
- **Password Hashing**: User credentials in `backend/database.py` (`register_user`, `login_user`) are hashed using per-user 16-byte random salts with **PBKDF2-HMAC-SHA256 (120,000 iterations)** via Python's `hashlib.pbkdf2_hmac` and verified in constant time via `hmac.compare_digest`.
- **Bearer Tokens & Scoping**: Authenticated requests pass `Authorization: Bearer <token>`. Pantry items, recipe version histories, culinary science experiments, and reconciliation logs are strictly scoped by `owner_id`, preventing cross-user data leakage (verified in `test_auth_household_isolation_idempotent_reconcile_and_privacy`).
- **Local Single-User Fallback**: Unauthenticated local development requests default cleanly to the isolated `"default"` workspace without exposing any registered user's data.

## 2. Idempotent Pantry Transactions
- `POST /api/pantry/reconcile` requires an `idempotency_key` stored in SQLite (`pantry_reconciliations`). Replaying the same cooking completion event returns `idempotent_replay: true` without double-deducting pantry inventory or duplicating leftover entries.

## 3. User Data Export & Deletion (GDPR-Style Controls)
- **`GET /api/privacy/export`**: Exports all household-scoped pantry records, recipe versions, culinary experiments, and reconciliation logs as portable JSON.
- **`DELETE /api/privacy/delete`**: Permanently deletes the authenticated user's account, sessions, pantry items, versions, and experiments. Subsequent logins with deleted credentials return HTTP `401`.

## 4. External AI Consent Gate & Offline-First Design
- All core CulinaMind AI features (recommendation, IR compiler, deterministic validator, RCPSP scheduler, CSP meal planner, Held-Karp/A\* router, trained scikit-learn models, IFCT/USDA nutrition engine, and HSV vision analyzer) run **100% locally with zero external API keys**.
- Optional Gemini 2.5 Flash enrichment in `backend/ai/cooking_assistant.py` is gated behind both an environment variable (`GEMINI_API_KEY`) and an explicit per-request `external_ai_consent` flag.

## 5. Strict Separation from PiattoAI
- CulinaMind AI has **zero runtime or code dependency on PiattoAI** and never accesses PiattoAI's codebase, database, or private resources.
- Optional interoperability is provided exclusively through a versioned Pydantic contract (`piattoai.v1` in `backend/integrations/piattoai_adapter.py`) at `POST /api/integrations/piattoai/ingest`. Visual hypotheses imported via this contract are explicitly flagged as requiring user confirmation before pantry deduction or allergen clearance.
