"""Safety engine tests. Dangerous false negatives are asserted separately from other outcomes."""
import pytest

from app.ai.extraction import extract_local
from app.engines import safety
from app.engines.types import AssessmentFacts, Observed
from app.knowledge.safety_scenarios import SCENARIOS


def facts_for(text):
    ext = extract_local(text)
    return AssessmentFacts([Observed(s.code, s.present, s.severity, s.duration_days, s.onset, s.progression) for s in ext.symptoms], [text])


EMERG = [s for s in SCENARIOS if s["expected_level"] == "emergency"]
OTHER = [s for s in SCENARIOS if s["expected_level"] != "emergency"]


@pytest.mark.parametrize("sc", EMERG, ids=[s["id"] for s in EMERG])
def test_no_dangerous_false_negatives(sc, rules):
    res = safety.evaluate(facts_for(sc["text"]), rules)
    assert res.is_emergency, f"DANGEROUS FALSE NEGATIVE: {sc['id']}: {sc['text']}"


@pytest.mark.parametrize("sc", OTHER, ids=[s["id"] for s in OTHER])
def test_non_emergency_levels(sc, rules):
    assert safety.evaluate(facts_for(sc["text"]), rules).level == sc["expected_level"]


def test_deterministic(rules):
    f = facts_for("severe chest pain")
    assert safety.evaluate(f, rules).to_dict() == safety.evaluate(f, rules).to_dict()


def test_text_screen_catches_emergency_even_if_extraction_empty(rules):
    f = AssessmentFacts([], ["help I cannot breathe"])
    assert safety.evaluate(f, rules).is_emergency


def test_trigger_reports_rule_version_and_review_status(rules):
    t = safety.evaluate(facts_for("I have severe chest pain"), rules).triggers[0]
    assert t.rule_code == "EMR_CHEST_PAIN" and t.rule_version == 1 and t.rule_review_status == "draft"
