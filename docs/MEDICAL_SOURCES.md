# Medical sources

These are the reference organisations named in the project brief. They are registered in `medical_sources` with
`review_status = pending_evaluation`. **No clinical monographs have been imported from any of them**; the only imported
content is the RxNorm ingredient-name list described below. MediMind does not claim their endorsement. Before importing
more, confirm terms of use, permitted programmatic access, attribution, update cadence and geographic relevance.

| Source | URL(s) | Intended use | Access notes to verify |
|---|---|---|---|
| MedlinePlus (NLM) | medlineplus.gov, /healthtopics.html, /encyclopedia.html, /druginformation.html, /about/developers/webservices/ | patient-friendly condition & medicine education | Use the official Web Service; check licensing of third-party content (e.g. encyclopedia, drug monographs) separately |
| WHO | who.int, /health-topics/, /news-room/fact-sheets, /myanmar/health-topics | international & Myanmar-relevant guidance | Record publication/update dates; check WHO copyright terms |
| NHS | nhs.uk, /health-a-to-z/ | symptom education, when to seek help | Check NHS website content licence/syndication terms; UK guidance ≠ local guidance |
| openFDA | open.fda.gov, /apis/, /apis/drug/label/ | labelling, ingredients, safety info | openFDA warns its data is not all validated for clinical/production use; adverse-event reports do not prove causation; never sole source for safety decisions |
| RxNorm (NLM) | nlm.nih.gov/research/umls/rxnorm/ | name normalisation, identifiers | Check UMLS licence requirements for the parts you use |
| DailyMed (NLM) | dailymed.nlm.nih.gov | official labelling, contraindications | Educational reference and professional review only — never auto-converted into individual dosing |

## Provenance rules (enforced in code / workflow)
- Every condition, medicine, interaction and document carries source references (`source_ids` / `source_id`).
- Current seed content cites only the internal placeholder source **"Development draft content (unverified)"**, so no record
  pretends to come from an external reference.
- Edits create a new version, reset `review_status` to draft and are logged in `medical_content_reviews`.
- When sources conflict, record both and flag for review — do not silently choose one.
- If an external source is unavailable, report the limitation and continue with approved local content.
- Never fabricate citations.

## Implemented: RxNorm ingredient names

`backend/app/seed/import_medicines.py` imports RxNorm **ingredient concepts (tty=IN)** from the NLM RxNav API. The bundled
snapshot `backend/app/seed/data/rxnorm_ingredients.json` contains **7,021** lowercased, de-duplicated names and RxCUIs
(retrieved 2026-11-29, RxNorm API 3.1.358). It intentionally excludes IUPAC-style chemical names, names containing
strengths/digits, and botanical/biological preparations. Common USAN→INN synonyms (e.g. acetaminophen→paracetamol,
albuterol→salbutamol) are added as searchable aliases.

What the import does **not** contain: uses, warnings, contraindications, side effects, dosing or interactions. Those
require reviewed monographs. Every imported row is `review_status="draft"`, `is_demo=False`, cites a
`National Library of Medicine (RxNorm)` source with `review_status="pending_evaluation"`, and is skipped (never
overwritten) if the generic name already exists.

Licensing note: RxNorm is produced by the U.S. National Library of Medicine. Verify the current NLM/UMLS terms of service
and attribution requirements before production use. The importer records this note on the source row.

Run it against local SQLite or Supabase:

```bash
python -m app.seed.import_medicines --dry-run
python -m app.seed.import_medicines --database-url "postgresql+psycopg://USER:PASS@HOST:5432/postgres"
python -m app.seed.import_medicines --source rxnorm --limit 7000   # live refresh
```

## Next step
Implement openFDA/DailyMed/MedlinePlus importers behind the same pattern (draft records + provenance + reviewer approval).
Do not auto-convert labelling into individual dosing.
