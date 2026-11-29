# MediMind

**Understand Your Symptoms. Make Informed Health Decisions.**

MediMind is a healthcare information and preliminary symptom-assessment platform for English and Myanmar (Burmese) speakers.
It is **not an AI doctor**: it does not diagnose, prescribe, or provide doses.

> ⚠️ **Status: development build (v0.1).** Every piece of medical content in this repository (conditions, symptom weights,
> safety rules, medicine records, Myanmar medical wording) is a **draft written by the development team and has not been
> clinically reviewed**. The app labels this everywhere, and production mode refuses to run with unreviewed content enabled.
> See [docs/MEDICAL_SAFETY.md](docs/MEDICAL_SAFETY.md) before any real-world use.

## What works today

| Area | Status |
|---|---|
| Conversational symptom input (EN / MY / mixed), structured extraction, user corrections | ✅ Implemented (deterministic lexicon; optional OpenAI adapter) |
| Follow-up questions (template-based, non-redundant) | ✅ Implemented |
| Emergency safety engine (deterministic, versioned rules + raw-text screen) | ✅ Implemented — rules are **draft** |
| Transparent Symptom Similarity Score + insufficient-information handling | ✅ Implemented — knowledge base is **demo** |
| Referral engine (self-care → emergency), configurable JSON rules | ✅ Implemented — rules are **draft** |
| Medicine search/detail/compare, interaction, allergy & duplicate-ingredient checks | ✅ Implemented — 5 curated demo records + **7,021 imported draft RxNorm ingredient names**; no dosing |
| Health assistant with retrieval + citations; refusals for diagnosis/dosing/prescription | ✅ Implemented (extractive mode without an LLM) |
| Healthcare finder | ✅ Provider interface; OpenStreetMap provider implemented but **not tested against the live API** in CI; `none` provider returns honest empty results |
| Auth, RBAC (user/reviewer/admin), consent, history, export, account deletion, retention purge | ✅ Implemented |
| Admin: content CRUD, versioning, review/approval workflow, safety-rule versions, audit log, safety evaluation | ✅ Implemented |
| pgvector semantic retrieval | 🟡 Migration provided; embedding generation not implemented (lexical retrieval used) |
| RxNorm / openFDA / MedlinePlus importers | 🟡 RxNorm ingredient importer implemented (bundled 7,021 names + optional live API); openFDA/MedlinePlus importers not implemented — licensing/access evaluation pending (see MEDICAL_SOURCES.md) |
| Clinical validation | ❌ None. No accuracy claims are made. |

## Quick start (local, no external services)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
alembic upgrade head          # creates the schema (SQLite by default)
python -m app.seed.seed       # loads DRAFT demo content
python -m app.seed.import_medicines  # imports 7,021 DRAFT RxNorm ingredient names
uvicorn app.main:app --reload # http://localhost:8000/docs
pytest                        # 94 tests

# Frontend (new terminal)
cd frontend
cp .env.example .env.local
npm install
npm run dev                   # http://localhost:3000
```

Create an admin: `python -m app.tasks.create_admin you@example.com admin` (and a separate `reviewer` account to approve content).

With Docker (PostgreSQL + pgvector): `cp backend/.env.example backend/.env && docker compose up`.

### Supabase / PostgreSQL medicine import

Imported medicines are **draft** records. In production (`ALLOW_UNREVIEWED_CONTENT=false`) they stay hidden until a
reviewer approves them through the admin review queue.

```bash
cd backend
# 1. Apply the schema to Supabase
python -m alembic upgrade head   # with DATABASE_URL set to your Supabase Postgres URL

# 2. Import the bundled RxNorm ingredient dataset (idempotent)
python -m app.seed.import_medicines --database-url "postgresql+psycopg://USER:PASS@HOST:5432/postgres"

# Optional: refresh from the live RxNorm API instead of the bundled snapshot
python -m app.seed.import_medicines --source rxnorm --database-url "postgresql+psycopg://…"
```

Use `--limit 500` for a smaller import, or `--dry-run` to preview. Re-running is safe: existing generic names are skipped
and never overwritten.

## Optional integrations

| Integration | How to enable | Without it |
|---|---|---|
| OpenAI (extraction + grounded answers) | `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, `SEND_HEALTH_DATA_TO_LLM=true` (+ user consent per assessment) | Deterministic lexicon extraction; assistant returns quoted passages |
| OpenStreetMap healthcare search | `MAPS_PROVIDER=osm` | Only verified facilities from the DB; otherwise an honest "no data" message |
| Verified emergency numbers | `EMERGENCY_CONTACTS=[{"label":"…","number":"…"}]` | UI tells users to contact local emergency services |

## Repository layout

```
backend/   FastAPI app, engines, AI adapter, Alembic migrations, tests
frontend/  Next.js 14 + TypeScript + Tailwind, EN/MY i18n, 19 pages
docs/      Architecture, safety, sources, security, testing, deployment, roadmap
```

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Database](docs/DATABASE_DESIGN.md) · [API](docs/API_DOCUMENTATION.md) ·
[AI](docs/AI_ARCHITECTURE.md) · [Medical safety](docs/MEDICAL_SAFETY.md) · [Sources](docs/MEDICAL_SOURCES.md) ·
[Security & privacy](docs/SECURITY_AND_PRIVACY.md) · [Testing](docs/TESTING_STRATEGY.md) · [Deployment](docs/DEPLOYMENT_GUIDE.md) ·
[Roadmap](docs/DEVELOPMENT_ROADMAP.md)
