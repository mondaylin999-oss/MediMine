# MediMind

**Understand Your Symptoms. Make Informed Health Decisions.**

MediMind is a healthcare information and preliminary symptom-assessment platform. The interface is English; Burmese and
mixed English–Burmese input are still understood by the symptom lexicon.
It is **not an AI doctor**: it does not diagnose, prescribe, or provide doses.

Live demo: <https://medi-mine.vercel.app> · API docs: <https://medimind-api-josz.onrender.com/docs> (free hosting, the
first request can take ~30 s to wake the backend).

> ⚠️ **Status: development build (v0.1).** Every piece of medical content in this repository (conditions, symptom weights,
> safety rules, medicine records) is a **draft written by the development team and has not been
> clinically reviewed**. The app labels this everywhere, and production mode refuses to run with unreviewed content enabled.
> A deployment whose knowledge base holds no approved conditions (such as the public demo) falls back to these draft demo
> conditions and safety rules at startup, and marks every result built from them as unreviewed.
> See [docs/MEDICAL_SAFETY.md](docs/MEDICAL_SAFETY.md) before any real-world use.

## What works today

| Area | Status |
|---|---|
| Conversational symptom input (English, Burmese and mixed), structured extraction, user corrections | ✅ Implemented (deterministic lexicon; optional OpenAI adapter) |
| Follow-up questions (template-based, non-redundant) | ✅ Implemented |
| Emergency safety engine (deterministic, versioned rules + raw-text screen) | ✅ Implemented — rules are **draft** |
| Transparent Symptom Similarity Score + insufficient-information handling | ✅ Implemented — knowledge base is **demo** |
| Referral engine (self-care → emergency), configurable JSON rules | ✅ Implemented — rules are **draft** |
| Medicine search/detail/compare, interaction, allergy & duplicate-ingredient checks | ✅ Implemented — **1,065 draft medicine records in code**, each name checked against a bundled RxNorm extract; no dosing |
| Health assistant with retrieval + citations; refusals for diagnosis/dosing/prescription | ✅ Implemented (extractive mode without an LLM) |
| Healthcare finder | ❌ Removed from the product — no UI entry point. The provider adapter and `/api/v1/healthcare/*` routes remain in the code, unused |
| Auth, RBAC (user/reviewer/admin), consent, history, export, account deletion, retention purge | ✅ Implemented |
| Admin: content CRUD, versioning, review/approval workflow, safety-rule versions, audit log, safety evaluation | ✅ Implemented |
| pgvector semantic retrieval | 🟡 Migration provided; embedding generation not implemented (lexical retrieval used) |
| RxNorm / openFDA / MedlinePlus importers | 🟡 RxNorm ingredient importer implemented (bundled 7,021 names + optional live API), separate from the 1,065-record catalogue; openFDA/MedlinePlus importers not implemented — licensing/access evaluation pending (see MEDICAL_SOURCES.md) |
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
# optional: python -m app.seed.import_medicines   # 7,021 additional DRAFT RxNorm ingredient names
uvicorn app.main:app --reload # http://localhost:8000/docs (the 1,065-record catalogue loads at startup)
pytest                        # 99 tests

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
frontend/  Next.js 16 + TypeScript + Tailwind, English UI, App Router pages
docs/      Architecture, safety, sources, security, testing, deployment, roadmap
```

## Evaluation

The submission rules require measurement rather than a demo, so the measured component is the **emergency
safety screen** — a missed emergency is the failure this project exists to avoid.

**Suite.** 35 hand-written scenarios in `backend/app/knowledge/safety_scenarios.py`: 26 labelled `emergency`,
2 `urgent`, 7 `none`. They cover English, Burmese and mixed-language phrasing, negation, vague complaints and a
prompt-injection attempt. Each one runs through exactly the path a real request takes — `extract_local` →
`AssessmentFacts` → `safety.evaluate` against the rules active in the database.

**Metrics**, first measured on 2026-12-01 and re-run with the current suite on 2026-12-02, against the draft rules shipped in this repository with
`ALLOW_UNREVIEWED_CONTENT=false` (the production setting):

| Metric | Definition | Result |
|---|---|---|
| Dangerous false negatives | expected `emergency`, engine returned anything else | **0 / 26** |
| False-positive emergencies | expected `none`, engine returned `emergency` | **0 / 7** |
| Exact-level agreement | returned level equals the labelled level | **35 / 35** |

**Reproduce.**

```bash
cd backend
pytest -q           # 99 tests; the scenarios above are part of them
# or against a running instance and its *active* rules (admin or reviewer token):
curl -X POST http://localhost:8000/api/v1/admin/evaluations/safety -H "Authorization: Bearer $TOKEN"
```

The endpoint returns one row per scenario plus `dangerous_false_negatives` and `false_positive_emergencies`.
The engine is deterministic and depends only on the bundled rules and lexicon, so rerunning on the same commit
reproduces the same numbers; there is no model sampling to seed.

**What this does not show.** The scenarios were written by the team that wrote the rules, so this is a regression
suite, not a held-out evaluation: it cannot estimate performance on unseen phrasing. It says nothing about the
symptom-similarity ranking — the condition profiles and symptom weights are demo placeholders, so those scores are
illustrative, not validated. There are no clinician labels, no inter-rater agreement and no clinical outcome data;
each scenario is a single sentence, so long free text, typos, code-switching beyond EN/MY and other languages are
untested. The evaluation this project actually needs — clinician-labelled vignettes reporting top-k inclusion and
the "insufficient information" rate per condition — is specified in [docs/AI_ARCHITECTURE.md](docs/AI_ARCHITECTURE.md)
and has not been run.

**Where it stops being useful.** The table is a claim about this fixed suite, and evidence that the safety layer is
wired correctly and does not regress. It is not evidence of triage accuracy in a clinic and must not be quoted as one.

## Attribution

Everything in this repository was written by the MediMind team except the following. No model is fine-tuned,
redistributed or claimed as ours.

| Third party | Used for | Where |
|---|---|---|
| RxNorm ingredient concepts — U.S. National Library of Medicine, RxNav API 3.1.358, retrieved 2026-11-29 | 7,021 generic ingredient names and RxCUIs | `backend/app/seed/data/rxnorm_ingredients.json`; NLM/UMLS terms apply |
| OpenStreetMap / Overpass API | optional healthcare-facility search adapter, disabled by default (`MAPS_PROVIDER=none`) | `backend/app`; data © OpenStreetMap contributors, ODbL |
| OpenAI API (`gpt-4o-mini` by default) | optional symptom extraction and grounded answers, disabled by default (`LLM_PROVIDER=local`) | `backend/app/ai/provider.py` |
| FastAPI, Starlette, SQLAlchemy, Alembic, Pydantic, PyJWT, psycopg, Uvicorn | backend runtime | MIT / BSD / Apache-2.0 |
| Next.js, React, TypeScript, Tailwind CSS, PostCSS, Autoprefixer | frontend | MIT / Apache-2.0 |
| pgvector | optional semantic retrieval in PostgreSQL | PostgreSQL licence |
| pytest, HTTPX | tests | MIT / BSD |

**Medical content.** Conditions, symptom weights, safety rules, referral rules, medicine records and question templates are draft
text written by the development team. Nothing was copied from MedlinePlus, WHO,
NHS, openFDA, DailyMed or RxNorm; those organisations are registered only as intended future sources
(`review_status = pending_evaluation`) and do not endorse this project. Details:
[docs/MEDICAL_SOURCES.md](docs/MEDICAL_SOURCES.md).

## AI tools used

AI coding agents (Freebuff / Codebuff, LLM-backed) were used to scaffold and refactor code, refine the interface and
its styling, maintain the interface and draft documentation. Product scope, data model, safety
rule design, evaluation design and all medical wording were written and decided by the team. The engines stay small
and deterministic so any reader can check them, and the tests above cover their behaviour.

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Database](docs/DATABASE_DESIGN.md) · [API](docs/API_DOCUMENTATION.md) ·
[AI](docs/AI_ARCHITECTURE.md) · [Medical safety](docs/MEDICAL_SAFETY.md) · [Sources](docs/MEDICAL_SOURCES.md) ·
[Security & privacy](docs/SECURITY_AND_PRIVACY.md) · [Testing](docs/TESTING_STRATEGY.md) · [Deployment](docs/DEPLOYMENT_GUIDE.md) ·
[Roadmap](docs/DEVELOPMENT_ROADMAP.md)
