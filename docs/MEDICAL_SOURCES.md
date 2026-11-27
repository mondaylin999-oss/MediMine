# Medical sources

These are the reference organisations named in the project brief. They are registered in `medical_sources` with
`review_status = pending_evaluation`. **No content has been imported from any of them yet**, and MediMind does not claim
their endorsement. Before importing, confirm terms of use, permitted programmatic access, attribution, update cadence and
geographic relevance.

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

## Next step
Implement importers behind an interface (e.g. `app/importers/medlineplus.py`) that write **draft** records with full
provenance (URL, retrieval date, licence note), for a reviewer to approve.
