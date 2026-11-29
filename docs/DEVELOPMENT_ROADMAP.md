# Development roadmap

| Phase | Status | Notes |
|---|---|---|
| 1 Foundation | ✅ | repo structure, FastAPI, Next.js, SQLAlchemy + Alembic (23 tables), auth, consent, design system, pages |
| 2 Medical knowledge | 🟡 | schema, provenance, review workflow done; **content is demo/draft**; RxNorm ingredient importer built; openFDA/DailyMed importers pending |
| 3 AI symptom checker | ✅ (local) / 🟡 (LLM) | lexicon extraction EN/MY, follow-ups, corrections, persistence; OpenAI adapter implemented, not exercised against live API |
| 4 Matching & safety | ✅ engine / ❌ clinical review | documented score, emergency rules, referral, insufficient-info, explanations |
| 5 Medicine intelligence | ✅ engine / 🟡 data | search, detail, compare, interactions, allergies, duplicates; 5 curated demo records + 7,021 imported draft RxNorm ingredient names |
| 6 Complete platform | ✅ | finder (OSM provider), dashboard, history, assistant, EN/MY UI, report export, admin |
| 7 Validation | ❌ | clinical, translation, security, performance, accessibility |
| 8 Deployment | 🟡 | Dockerfile, render.yaml, CI workflow, guide; not deployed |

## Exact next steps
1. Recruit clinical and bilingual reviewers; review safety rules, referral rules, templates and the scenario set.
2. RxNorm ingredient importer is built (bundled 7,021 draft names + live refresh). Next: MedlinePlus/DailyMed/openFDA monographs (after licence check) that create draft records with provenance.
3. Replace demo conditions with referenced, clinician-authored profiles; tune score constants on a labelled vignette set.
4. Expand the Myanmar lexicon with a reviewed expression dataset; add LLM extraction contract tests.
5. Move frontend auth to httpOnly cookies / Supabase Auth; add Redis rate limiting.
6. Generate embeddings for approved documents; add pgvector retrieval.
7. Add Playwright E2E + axe accessibility tests; run a security review.
8. Controlled pilot with clinician oversight.
