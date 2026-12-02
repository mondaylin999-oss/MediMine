# Medical safety

> **Nothing in this repository has been clinically reviewed or validated.** Do not deploy to the public until every item in
> "Required before deployment" is complete.

## Principles
1. Safety screening runs before and independently of matching and AI.
2. If a possible emergency is detected: stop matching, stop follow-up questions, show an unmistakable warning, show verified
   emergency contacts (or say none is configured), and never imply safety from a low score.
3. No LLM output can override a safety level, score or referral.
4. Insufficient or contradictory information → no ranking.
5. No dosing, no prescribing, no antibiotic suggestions. Unknown medicines are reported as "not checked".

## Emergency Safety Engine
- Rules live in `safety_rules` + immutable `safety_rule_versions`. Definition clauses: `all_present`, `any_present`,
  `min_severity`, `min_duration_days`, `onset`, `age_groups`, `text_patterns` (regex on raw text), `text_contains` (Myanmar substrings).
- New versions start as draft; only an approved version can be activated (`/admin/safety-rules/{id}/activate/{v}`).
- Every trigger reports rule code, version and review status; results store the engine version.

Seeded DRAFT rules: severe breathing difficulty, chest-pain warning signs, stroke signs, loss of consciousness/seizure,
possible anaphylaxis, severe bleeding, fever with stiff neck, sudden severe headache, self-harm language (emergency);
severe abdominal pain, persistent/high fever (urgent).

Draft rules **do** run in all environments, because failing to warn is the more dangerous error; the UI labels them as unreviewed.

When a deployment's knowledge base is empty, startup loads the bundled draft demo conditions and safety rules
(`ensure_demo_conditions`, `ensure_demo_safety_rules` in `backend/app/services.py`). Condition content served this way
is used only while no approved condition exists, and every result built from it carries the unreviewed-content notice.

## Referral engine
`engines/referral_rules.json` (versioned, draft): infant fever → urgent; fever ≥3 days, any severe symptom, worsening,
duration ≥14 days, vomiting in children → doctor; insufficient information → doctor; emergency trigger → emergency.

## Dangerous false negatives
`tests/test_safety.py::test_no_dangerous_false_negatives` asserts every emergency scenario triggers an emergency, separately
from other outcomes. `/admin/evaluations/safety` reports the false-negative count. Development found and fixed two
(chest pain phrased as "pressure in my chest", and Myanmar "ရင်ဘတ်အရမ်းနာ") during this build.

Known gaps: the lexicon cannot understand every phrasing; negation handling is heuristic; Burmese input coverage is limited;
no handling of pregnancy-specific, paediatric-specific or mental-health-specific pathways beyond self-harm language.

## Content review
All condition names, symptom weights, question templates, emergency and referral messages, and the Burmese input patterns
in `backend/app/knowledge/lexicon.py` are drafts written by the development team. The medical text must be reviewed and
approved by qualified clinicians; the Burmese patterns must be checked by bilingual speakers before they are relied on.

## Required before deployment
- [ ] Clinician review and approval of every safety rule, referral rule and question template
- [ ] Clinician-authored, referenced condition profiles and weights replacing all `is_demo` records
- [ ] Medicine records verified against official labelling and local regulatory status
- [ ] Bilingual clinical translation review
- [ ] Clinician-reviewed scenario set with acceptance criteria; zero dangerous false negatives on it
- [ ] Verified emergency contacts for each target region
- [ ] Regulatory assessment (medical-device / health-software rules) in each target jurisdiction
