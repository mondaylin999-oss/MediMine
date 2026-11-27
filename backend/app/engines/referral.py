"""Referral Engine — picks the next-step category with configurable, reviewable rules.
Rules live in referral_rules.json (versioned). Highest category wins."""
import json
from dataclasses import dataclass, field
from pathlib import Path

from app.engines.safety import SafetyResult
from app.engines.types import AssessmentFacts

CATEGORIES = ["self_care", "pharmacist", "doctor", "urgent", "emergency"]
RULES_PATH = Path(__file__).with_name("referral_rules.json")


@dataclass
class ReferralDecision:
    category: str
    rule_ids: list[str] = field(default_factory=list)
    rules_version: str = ""

    def to_dict(self):
        return {"category": self.category, "rule_ids": self.rule_ids, "rules_version": self.rules_version}


def load_rules(path: Path = RULES_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _rule_applies(rule: dict, facts: AssessmentFacts) -> bool:
    when = rule["when"]
    present = facts.present
    if "age_groups" in when and facts.age_group not in when["age_groups"]:
        return False
    if "symptom" in when and when["symptom"] not in present:
        return False
    targets = [present[when["symptom"]]] if "symptom" in when else list(present.values())
    if not targets:
        return False
    if "min_duration_days" in when and not any((t.duration_days or 0) >= when["min_duration_days"] for t in targets):
        return False
    if "severity" in when and not any(t.severity == when["severity"] for t in targets):
        return False
    if "progression" in when and not any(t.progression == when["progression"] for t in targets):
        return False
    return True


def decide(facts: AssessmentFacts, safety: SafetyResult, top_condition_default: str | None,
           insufficient: bool, rules: dict | None = None) -> ReferralDecision:
    rules = rules or load_rules()
    if safety.is_emergency:
        return ReferralDecision("emergency", [t.rule_code for t in safety.triggers], rules["version"])
    best = top_condition_default if top_condition_default in CATEGORIES else "doctor"
    fired = []
    if insufficient:
        best = rules.get("insufficient_information_category", "doctor")
        fired.append("REF_INSUFFICIENT_INFO")
    if safety.level == "urgent":
        best = max(best, "urgent", key=CATEGORIES.index)
        fired += [t.rule_code for t in safety.triggers]
    for rule in rules["rules"]:
        if _rule_applies(rule, facts):
            fired.append(rule["id"])
            best = max(best, rule["category"], key=CATEGORIES.index)
    return ReferralDecision(best, fired, rules["version"])
