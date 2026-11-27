# Architecture

```
 Browser (Next.js, EN/MY)
   │  HTTPS, JSON, Bearer JWT / X-Assessment-Token
   ▼
 FastAPI  /api/v1  ── rate limit · CORS · security headers · PHI-free request logs
   ├── api/v1/*            thin routers: validation, authorization, persistence
   ├── ai/
   │    ├── extraction.py  deterministic lexicon extractor + optional LLM extractor (schema-validated) + safety-first merge
   │    ├── followup.py    template-based question selection
   │    ├── rag.py         retrieval over approved medical_documents
   │    └── provider.py    LLMProvider interface · OpenAIProvider · LocalFallbackProvider
   ├── engines/            PURE, deterministic, independently testable
   │    ├── safety.py      Emergency Safety Engine (versioned rules from DB)
   │    ├── matching.py    Symptom Similarity Score
   │    ├── referral.py    next-step category (referral_rules.json)
   │    └── medicine_safety.py  interactions · allergies · duplicate ingredients
   ├── services.py         DB → engine inputs, review-status filtering
   └── models/             SQLAlchemy (23 tables), Alembic migrations
   ▼
 PostgreSQL (+ pgvector)   — SQLite supported for local dev/tests
```

## Key decisions

1. **Separation of language and medicine.** The LLM (when enabled) only converts text into a whitelisted JSON schema or
   rephrases retrieved passages. It never computes scores, safety levels, referrals or medicine checks.
2. **Safety runs first and on raw text.** `safety.evaluate` sees both the structured symptoms and the user's original words,
   so a failed or manipulated extraction cannot hide phrases like "I can't breathe". If any emergency rule fires, matching is
   skipped and follow-up questions stop.
3. **Safety-first merge.** Deterministic warning-sign findings can't be removed or down-graded by LLM output.
4. **Review status gates content.** Only `approved` content is used when `ALLOW_UNREVIEWED_CONTENT=false` (enforced in
   production). Safety rules are the exception: draft rules still run (over-warning beats silence) and are labelled.
5. **Pure engines.** Engines take dataclasses and return dataclasses — no DB, no network — so they are deterministic and unit-tested.
6. **Anonymous by default.** Assessments are reachable only with a one-time access token (stored hashed) and expire after 24 h
   unless a signed-in user has opted in to history.
7. **Provider adapters** for LLM and maps keep vendors out of business logic.

## Request flow: symptom assessment
1. `POST /assessments {text}` → extract → persist symptoms + original text → safety pre-screen → follow-up questions.
2. `POST /assessments/{id}/symptoms|answers` → corrections/answers → re-screen.
3. `POST /assessments/{id}/analyze` → safety → (emergency → stop) → contradictions? → matching → referral → explanation → persisted result.

## Known limitations
- In-process rate limiter (use Redis for multiple instances).
- Lexical retrieval only; embeddings not generated.
- JWT in sessionStorage on the frontend (prefer httpOnly cookie / Supabase Auth in production).
- Severity/duration are not part of the similarity score (they drive safety and referral rules).
