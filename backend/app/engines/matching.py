"""Symptom Matching Engine — transparent Symptom Similarity Score (0–100).

THE SCORE IS NOT A PROBABILITY OF DISEASE. It measures how closely the reported symptoms
resemble a condition's symptom profile in MediMind's knowledge base. Full formula and
rationale: docs/AI_ARCHITECTURE.md §"Symptom Similarity Score".

For condition c with profile R = {(symptom s, weight w_s, is_key, absence_weight a_s)}:
  P = reported present, A = reported absent
  coverage   = Σ w_s (s∈P∩R) / Σ w_s (s∈R)          — how much of the profile is matched
  explained  = |P∩R| / |P|                          — how much of the user's picture this explains
  denial     = min(0.6, Σ a_s (s∈A∩R))              — clinically important symptoms explicitly denied
  score      = round(100 × (0.6·coverage + 0.4·explained) × (1 − denial))
A condition is only shown if score ≥ MIN_DISPLAY_SCORE and at least one key symptom matched.
If no condition qualifies, or information is contradictory, no ranking is produced.
"""
from dataclasses import dataclass, field

from app.engines.types import AssessmentFacts

ENGINE_VERSION = "matching-0.1.1"  # 0.1.1: demo conditions are served when the knowledge base is empty
W_COVERAGE, W_EXPLAINED = 0.6, 0.4
MAX_DENIAL_PENALTY = 0.6
MIN_DISPLAY_SCORE = 35
MIN_PRESENT_SYMPTOMS = 1
MAX_RESULTS = 5
INSUFFICIENT_MESSAGE = "We do not have enough information to provide a meaningful assessment."


@dataclass
class ProfileItem:
    code: str
    weight: float
    is_key: bool = False
    absence_weight: float = 0.0
    name_en: str | None = None


@dataclass
class ConditionProfile:
    code: str
    name_en: str
    items: list[ProfileItem]
    review_status: str = "draft"
    is_demo: bool = False


@dataclass
class Match:
    condition_code: str
    condition_name: str
    score: int
    coverage: float
    explained: float
    denial_penalty: float
    matched_symptoms: list[str]
    denied_symptoms: list[str]
    unexplained_symptoms: list[str]
    missing_key_symptoms: list[str]
    missing_other_symptoms: list[str]
    review_status: str
    is_demo: bool


@dataclass
class MatchingResult:
    outcome: str  # ranked | insufficient_information | contradictory
    matches: list[Match] = field(default_factory=list)
    contradictions: list[str] = field(default_factory=list)
    message: str | None = None
    engine_version: str = ENGINE_VERSION


def find_contradictions(facts: AssessmentFacts) -> list[str]:
    present = {s.code for s in facts.symptoms if s.present}
    return sorted(present & facts.absent)


def score_condition(facts: AssessmentFacts, profile: ConditionProfile) -> Match:
    present = set(facts.present)
    absent = facts.absent
    by_code = {i.code: i for i in profile.items}
    total_w = sum(i.weight for i in profile.items) or 1.0
    matched = sorted(present & by_code.keys())
    coverage = sum(by_code[c].weight for c in matched) / total_w
    explained = (len(matched) / len(present)) if present else 0.0
    denied = sorted(absent & by_code.keys())
    denial = min(MAX_DENIAL_PENALTY, sum(by_code[c].absence_weight for c in denied))
    score = round(100 * (W_COVERAGE * coverage + W_EXPLAINED * explained) * (1 - denial))
    known = present | absent
    missing = [i for i in profile.items if i.code not in known]
    return Match(
        condition_code=profile.code, condition_name=profile.name_en, score=max(0, min(100, score)),
        coverage=round(coverage, 3), explained=round(explained, 3), denial_penalty=round(denial, 3),
        matched_symptoms=matched, denied_symptoms=denied, unexplained_symptoms=sorted(present - by_code.keys()),
        missing_key_symptoms=sorted(i.code for i in missing if i.is_key),
        missing_other_symptoms=sorted(i.code for i in missing if not i.is_key),
        review_status=profile.review_status, is_demo=profile.is_demo)


def match(facts: AssessmentFacts, profiles: list[ConditionProfile]) -> MatchingResult:
    contradictions = find_contradictions(facts)
    if contradictions:
        return MatchingResult("contradictory", contradictions=contradictions,
                              message="Some answers conflict with each other. Please confirm them before we continue.")
    if len(facts.present) < MIN_PRESENT_SYMPTOMS or not profiles:
        return MatchingResult("insufficient_information", message=INSUFFICIENT_MESSAGE)
    scored = [score_condition(facts, p) for p in profiles]
    key_codes = {p.code: {i.code for i in p.items if i.is_key} for p in profiles}
    eligible = [m for m in scored if m.score >= MIN_DISPLAY_SCORE and set(m.matched_symptoms) & key_codes[m.condition_code]]
    if not eligible:
        return MatchingResult("insufficient_information", message=INSUFFICIENT_MESSAGE)
    eligible.sort(key=lambda m: (-m.score, m.condition_name))
    return MatchingResult("ranked", matches=eligible[:MAX_RESULTS])
