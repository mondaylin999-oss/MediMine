# API documentation

Interactive OpenAPI docs: `http://localhost:8000/docs`. Base path: `/api/v1`.
Auth: `Authorization: Bearer <jwt>` (from `/auth/login`). Anonymous assessments use `X-Assessment-Token` returned once on creation.
Errors: `{"detail": "..."}`; validation errors 422; rate limit 429. List endpoints accept `limit`/`offset`.

## Auth
| Method | Path | Notes |
|---|---|---|
| POST | /auth/signup | `{email, password(≥10), display_name?, preferred_language}` → token |
| POST | /auth/login | → token |
| GET | /auth/me | current user |

## Assessments
| Method | Path | Notes |
|---|---|---|
| POST | /assessments | `{text?, language, age_group?, ai_processing_consent}` → state incl. `access_token`, `symptoms`, `safety`, `next_questions` |
| GET | /assessments/{id} | state |
| POST | /assessments/{id}/symptoms | `{text?, corrections[], remove[], current_medicines?, reported_allergies?}` |
| POST | /assessments/{id}/answers | `{answers:[{question_key, value}]}`; keys: `age_group`, `presence:<code>`, `duration:<code>`, `severity:<code>`, `progression:<code>`, `onset:<code>` |
| POST | /assessments/{id}/skip-questions | `["key", ...]` |
| POST | /assessments/{id}/analyze?refresh=false | → result: `outcome` ∈ emergency · insufficient_information · contradictory · ranked. Idempotent: unchanged facts + engine versions return the stored result. `refresh=true` forces a new run. |
| GET | /assessments/{id}/results | latest result + `stale` (facts changed since it was produced) + `next_questions` when inconclusive |
| POST | /assessments/{id}/feedback | `{helpful, reason?, comment?}`; reason ∈ wrong_match · unsafe · unclear · other |
| GET | /assessments/{id}/report?lang=en\|my\|both | Markdown report (includes medicine-safety findings) |

Example result (ranked, abbreviated):
```json
{"outcome":"ranked","referral":{"category":"self_care","rule_ids":[]},
 "matches":[{"condition_code":"common_cold","score":64,"score_label":"Symptom Similarity Score (not a probability)",
   "score_breakdown":{"coverage":0.4,"explained":1.0,"denial_penalty":0,"formula":"100 × (0.6·coverage + 0.4·explained) × (1 − denial_penalty)"},
   "matching_symptoms":[...],"missing_key_symptoms":[...],"references":[...],"review_status":"draft"}],
 "medicine_safety":{"interactions":[],"allergy_conflicts":[],"duplicate_ingredients":[],"unknown_medicines":[],
   "uses_unreviewed_data":true,"notice":"..."},
 "stale":false,"next_questions":[],
 "uses_unreviewed_content":true,"unreviewed_notice":"..."}
```

## Knowledge
| GET | /conditions · /conditions/{code} · /symptoms · /sources · /emergency/contacts |

## Medicines
| Method | Path | Notes |
|---|---|---|
| GET | /medicines?q= | search generic name / ingredient |
| GET | /medicines/{id} | detail; `dosage` is always `null` |
| GET | /medicines/compare?ids=..&ids=.. | up to 4 |
| POST | /medicines/interactions | `{medicine_ids[], medicine_names[], allergies[], include_saved_allergies}` → interactions, allergy_conflicts, duplicate_ingredients, unknown_medicines, contraindications |

## Healthcare
| GET | /healthcare/nearby?lat&lng&radius_km&category | coordinates are not stored or logged |
| GET | /healthcare/geocode?q= | OSM provider only |

## User data
| GET/PUT | /me/profile | `store_history` writes a consent record |
| POST | /me/consents | `{consent_type: store_health_history\|ai_processing\|location, granted}` |
| GET/POST/DELETE | /me/allergies[/{id}] | |
| GET / DELETE | /history · /history/{id} | owner only |
| GET | /me/export | JSON export |
| DELETE | /me | hard delete account and data |

## Assistant
| POST | /assistant/ask | `{question, language}` → `type` ∈ answer · refusal · emergency · no_information, `citations[]` |

## Admin (`reviewer` or `admin`; writes `admin` only)
| Method | Path |
|---|---|
| GET/POST | /admin/entities/{conditions\|symptoms\|condition_symptoms\|medicines\|sources\|documents\|interactions\|facilities} |
| PATCH | /admin/entities/{entity}/{id} — bumps version, resets to draft |
| GET | /admin/reviews?status= · /admin/reviews/history?entity&entity_id · /admin/feedback |
| POST | /admin/reviews/{entity}/{id} `{action: submit\|approve\|reject\|request_changes, comment}` |
| GET | /admin/safety-rules · POST /admin/safety-rules/{id}/versions · POST /admin/safety-rules/{id}/activate/{version} |
| POST | /admin/evaluations/safety |
| GET | /admin/audit-logs · /admin/users · PUT /admin/users/{id}/role |

Health check: `GET /health` (reports whether the LLM is live and whether unreviewed content is allowed).
