"""Emergency Safety Engine — deterministic, versioned, independent of the LLM.

Rule definition format (stored in safety_rule_versions.definition):
{
  "match_any": [                       # rule fires if ANY clause matches
     {"all_present": ["chest_pain"], "min_severity": "severe"},
     {"all_present": ["chest_pain"], "any_present": ["sweating", "difficulty_breathing"]},
     {"text_patterns": ["can'?t breathe"]},          # regex on raw user text (EN, case-insensitive)
     {"text_contains": ["အသက်ရှူမရ"]}                # substring on raw user text (MY)
  ]
}
Raw-text screening runs on the user's original words so a failed or manipulated extraction
cannot hide an emergency phrase. See docs/MEDICAL_SAFETY.md.
"""
import re
from dataclasses import dataclass, field

from app.engines.types import AssessmentFacts

ENGINE_VERSION = "safety-engine-0.1.0"
_SEV = {"mild": 1, "moderate": 2, "severe": 3}


@dataclass
class RuleSpec:
    code: str
    name: str
    level: str  # emergency | urgent
    version: int
    definition: dict
    message_en: str
    message_my: str | None = None
    review_status: str = "draft"


@dataclass
class SafetyTrigger:
    rule_code: str
    rule_version: int
    level: str
    message_en: str
    message_my: str | None
    matched: str
    rule_review_status: str


@dataclass
class SafetyResult:
    level: str = "none"  # none | urgent | emergency
    triggers: list[SafetyTrigger] = field(default_factory=list)
    engine_version: str = ENGINE_VERSION

    @property
    def is_emergency(self) -> bool:
        return self.level == "emergency"

    def to_dict(self) -> dict:
        return {"level": self.level, "engine_version": self.engine_version,
                "triggers": [t.__dict__ for t in self.triggers]}


def _clause_matches(clause: dict, facts: AssessmentFacts) -> str | None:
    present = facts.present
    text = "\n".join(facts.raw_texts)
    if "text_patterns" in clause:
        for p in clause["text_patterns"]:
            if re.search(p, text, flags=re.IGNORECASE):
                return f"text:{p}"
        return None
    if "text_contains" in clause:
        for w in clause["text_contains"]:
            if w in text:
                return f"text:{w}"
        return None
    need_all = clause.get("all_present", [])
    if not all(c in present for c in need_all):
        return None
    need_any = clause.get("any_present")
    if need_any and not any(c in present for c in need_any):
        return None
    min_sev = clause.get("min_severity")
    if min_sev:
        if not need_all or not all(_SEV.get(present[c].severity or "", 0) >= _SEV[min_sev] for c in need_all):
            return None
    min_days = clause.get("min_duration_days")
    if min_days is not None:
        if not all((present[c].duration_days or 0) >= min_days for c in need_all):
            return None
    onset = clause.get("onset")
    if onset and not all(present[c].onset == onset for c in need_all):
        return None
    ages = clause.get("age_groups")
    if ages and facts.age_group not in ages:
        return None
    if not need_all and not need_any:
        return None
    return "symptoms:" + "+".join(need_all + ([f"any({','.join(need_any)})"] if need_any else []))


def evaluate(facts: AssessmentFacts, rules: list[RuleSpec]) -> SafetyResult:
    """Pure function: same facts + same rule versions -> same result."""
    result = SafetyResult()
    for rule in rules:
        for clause in rule.definition.get("match_any", []):
            hit = _clause_matches(clause, facts)
            if hit:
                result.triggers.append(SafetyTrigger(rule.code, rule.version, rule.level, rule.message_en,
                                                     rule.message_my, hit, rule.review_status))
                break
    if any(t.level == "emergency" for t in result.triggers):
        result.level = "emergency"
    elif result.triggers:
        result.level = "urgent"
    return result
