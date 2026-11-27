# Database design

Migrations: `backend/alembic/versions/0001_initial_schema.py` (23 tables), `0002_pgvector.py` (PostgreSQL only).
All primary keys are UUIDs. All tables have `created_at`; mutable tables have `updated_at`.

## Identity (separated from health data)
| Table | Purpose | Notes |
|---|---|---|
| users | account, role (`user`/`reviewer`/`admin`) | unique email; `external_auth_id` for Supabase/OIDC |
| user_profiles | display name, language, age group, `store_history` | 1:1, cascade on user delete |
| user_consents | append-only consent ledger (type, granted, policy_version) | index (user_id, consent_type, created_at) |

## Medical knowledge (reviewable, versioned)
Common columns: `review_status` (draft · in_review · approved · rejected), `version`, `is_demo`.
| Table | Purpose |
|---|---|
| symptoms | canonical symptom codes, EN/MY names |
| conditions | condition records, EN/MY text, default referral, differentials, `source_ids` |
| condition_symptoms | weight (0–1), `is_key`, `absence_weight`, source; unique (condition, symptom) |
| medical_sources | organisation, title, URL, type, publication/updated/retrieval dates, licensing, review status, reviewer, content_version; unique (organisation, title) |
| medical_documents | passages for retrieval, FK source (RESTRICT), optional condition, `embedding` (JSON) + `embedding_vec vector(1536)` on PostgreSQL |
| medicines | generic name (unique), verified brand names, classification, uses, contraindications, warnings, side effects, age/pregnancy notes, RxNorm CUI, sources, last_reviewed_at — **no dosage column by design** |
| medicine_ingredients | normalised active ingredients (indexed) |
| medicine_conditions | educational links |
| drug_interactions | normalised ingredient pair (a<b, unique), severity, description, source, review status |

## Health records (sensitive)
| Table | Purpose | Deletion |
|---|---|---|
| assessments | owner (nullable = anonymous), hashed access token, language, age group, status, original texts, medicines/allergies reported, AI consent, `expires_at` (indexed) | cascade from users; purged after expiry |
| assessment_symptoms | code, present, severity, duration, onset, frequency, progression, original_text, origin | cascade |
| assessment_answers | question key + answer | cascade |
| assessment_results | outcome, safety snapshot, matches, referral, limitations, engine versions, `uses_unreviewed_content` | cascade |
| referrals | category + rule ids | cascade |
| allergies | user-reported allergies | cascade from users |

## Facilities, safety, governance
| Table | Purpose |
|---|---|
| healthcare_facilities | only `verified=true` rows are served; edits reset verification |
| safety_rules / safety_rule_versions | rule identity + immutable versions (definition JSON, EN/MY messages, review status, author, reviewer). `current_version` changes only via `activate`, which requires an approved version |
| medical_content_reviews | full review/version history with snapshots |
| audit_logs | actor (SET NULL on delete), action, entity, PHI-free details |

## Retention
- Anonymous assessments: `ANONYMOUS_ASSESSMENT_RETENTION_HOURS` (24 h default).
- Opted-in history: `ASSESSMENT_RETENTION_DAYS` (365 default). Run `python -m app.tasks.purge` daily.
- Account deletion hard-deletes the user and all cascaded records.

## Access control
Authorization is enforced in the API layer (`app/api/deps.py`), never only in the UI. For defence in depth on Supabase/PostgreSQL,
add Row-Level Security on health tables keyed by `user_id`.
