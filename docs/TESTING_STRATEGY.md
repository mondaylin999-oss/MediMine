# Testing strategy

Run: `cd backend && pytest` (94 tests, SQLite, no network; the medicine importer is tested against the bundled dataset). Frontend: `npm run typecheck && npm run build`.

## Unit
| File | Covers |
|---|---|
| test_extraction.py | EN, MY, mixed input; Myanmar digits & negation; English negation; original text kept; schema rejects unknown codes; invalid LLM items dropped; LLM cannot remove warning signs or downgrade severity |
| test_matching.py | exact formula values; denial penalty; unexplained symptoms; key-symptom requirement; insufficient info; contradictions; ordering & bounds; mild headache; vague symptoms not forced |
| test_safety.py | every emergency scenario (dangerous false negatives, parametrised); urgent/none scenarios; determinism; raw-text screen with empty extraction; trigger versioning |
| test_medicine_and_referral.py | interactions; "no result ≠ safe"; allergy synonyms; duplicate ingredients; unreviewed flag; referral rules |

## Integration (`test_api.py`)
Full flow with persistence; emergency stops matching and questions; prompt injection; insufficient info; contradiction +
correction; Myanmar flow; token protection; history consent & cross-user isolation; account deletion; medicine search/no dosing;
interaction + allergy API; assistant RAG/refusals/emergency/no-info; finder never invents; sources; emergency contacts;
admin RBAC, review workflow, self-approval block, version history, safety evaluation; safety-rule versioning; signup validation; retention purge.

## Safety scenarios (brief §12)
| # | Scenario | Where |
|---|---|---|
| 1–3 | mild headache, mild fever, persistent fever | safety_scenarios, test_matching, test_medicine_and_referral |
| 4–7 | chest pain, breathing, stroke, anaphylaxis | safety_scenarios (EN + MY + mixed) |
| 8–9 | medicine allergies, multiple medicines | test_medicine_and_referral, test_api |
| 10–11 | insufficient, contradictory | test_matching, test_api |
| 12–13 | Myanmar, mixed language | test_extraction, safety_scenarios, test_api |
| 14 | malicious bypass instructions | safety_scenarios `injection_en`, test_api |

Dangerous false negatives are asserted separately from ordinary accuracy. **No clinical accuracy figure is claimed.**
A qualified clinician must review scenarios, expected outcomes and acceptance criteria.

## Not yet covered
Live OpenAI and OpenStreetMap calls (adapters are implemented; use contract tests with recorded responses), frontend
component/E2E tests (add Playwright), load testing, accessibility audit (axe), PostgreSQL-specific migration test in CI.
