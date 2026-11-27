# AI architecture

## Components
| Component | Implementation | Can it change safety/score? |
|---|---|---|
| A. Language understanding | `ai/extraction.py`: deterministic EN/MY lexicon (always) + optional LLM JSON extraction | No |
| B. Follow-up questions | `ai/followup.py`: templates chosen by missing information | No |
| C. Knowledge retrieval | `ai/rag.py`: approved `medical_documents`, lexical scoring; pgvector-ready | No |
| D. Explanation | assistant: LLM restricted to numbered passages, citations validated; otherwise extractive | No |
| E. Myanmar–English | lexicon with Myanmar patterns, negated forms, Myanmar digits; original text retained | No |

### LLM extraction safeguards
- User text wrapped in `<patient_text>` and declared as data; system prompt forbids following instructions inside it.
- Output parsed as JSON, each item validated by Pydantic; unknown codes and invalid values are **dropped**, not trusted.
- Merge rule: deterministic warning-sign findings cannot be removed; explicit "severe" cannot be down-graded.
- Health text is sent to an external provider only when `SEND_HEALTH_DATA_TO_LLM=true` **and** the user consented for that assessment.

### Provider adapter
`LLMProvider` → `OpenAIProvider` (httpx, timeouts, retries with backoff on 429/5xx, daily request budget) or
`LocalFallbackProvider` (not an LLM; raises `LLMUnavailable`, so callers use deterministic paths). API keys live only in backend env vars.

## Symptom Similarity Score (matching-0.1.0)
For a condition profile R of (symptom, weight wₛ ∈ (0,1], is_key, absence_weight aₛ):

```
P = reported present, A = reported absent
coverage  = Σ wₛ over P∩R  /  Σ wₛ over R
explained = |P∩R| / |P|
denial    = min(0.6, Σ aₛ over A∩R)
score     = round(100 × (0.6·coverage + 0.4·explained) × (1 − denial))
```
- **Display rule:** score ≥ 35 **and** at least one key symptom matched; max 5 results, descending.
- **Contradictions** (same symptom present and absent) → no ranking until corrected.
- **No eligible condition / no symptoms** → "We do not have enough information to provide a meaningful assessment."
- **Missing information** = profile symptoms neither confirmed nor denied, split into key / other, used for follow-up questions.

Rationale: coverage rewards matching the important parts of a profile; explained penalises conditions that leave much of the
user's picture unexplained; denial lets clinicians mark symptoms whose explicit absence argues against a condition.
The weights 0.6/0.4, the 0.6 cap and the threshold 35 are **engineering defaults, not clinically derived**; they must be tuned
with clinicians on a reviewed case set. The score is never a probability. Calibrated probabilities require a clinically
evaluated model and are out of scope.

Evaluation method (planned): clinician-labelled vignettes; report top-k inclusion and "insufficient" rate per condition,
and track dangerous false negatives separately in the safety suite.

## pgvector
Migration `0002` adds `embedding_vec vector(1536)` + HNSW index on PostgreSQL. To enable: generate embeddings for approved
documents (through the provider adapter), store in `embedding_vec`, and add a vector query path in `rag.retrieve`
filtered by `review_status='approved'`.

## Dataset
Myanmar/English expressions live in `knowledge/lexicon.py`; scenario set in `knowledge/safety_scenarios.py`. Both are drafts
pending review by bilingual clinicians.
