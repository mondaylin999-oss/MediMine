from app.engines import medicine_safety as ms
from app.engines import referral, safety
from app.engines.types import AssessmentFacts, Observed

IB = ms.MedRecord("1", "ibuprofen", ["ibuprofen"])
WAR = ms.MedRecord("2", "warfarin", ["warfarin"])
PARA = ms.MedRecord("3", "paracetamol", ["paracetamol"])
COMBO = ms.MedRecord("4", "cold combo", ["paracetamol", "phenylephrine"])
INTER = [ms.InteractionRecord("ibuprofen", "warfarin", "major", "bleeding")]


def test_interaction_found():
    r = ms.check([IB, WAR], INTER, [])
    assert r.interactions[0]["severity"] == "major"


def test_no_interaction_does_not_claim_safe():
    r = ms.check([PARA, WAR], INTER, [])
    assert r.interactions == [] and "does not mean" in r.notice


def test_allergy_with_synonym():
    r = ms.check([PARA], [], ["Acetaminophen"])
    assert r.allergy_conflicts and r.allergy_conflicts[0]["ingredient"] == "paracetamol"


def test_duplicate_ingredient():
    r = ms.check([PARA, COMBO], [], [])
    assert r.duplicate_ingredients[0]["ingredient"] == "paracetamol"


def test_unreviewed_flag():
    assert ms.check([IB, WAR], INTER, []).uses_unreviewed_data


def facts(*obs, age=None):
    return AssessmentFacts(list(obs), age_group=age)


def test_referral_emergency_overrides():
    s = safety.SafetyResult(level="emergency", triggers=[safety.SafetyTrigger("X", 1, "emergency", "", None, "", "draft")])
    assert referral.decide(facts(), s, "self_care", False).category == "emergency"


def test_persistent_fever_doctor():
    d = referral.decide(facts(Observed("fever", True, duration_days=4)), safety.SafetyResult(), "self_care", False)
    assert d.category == "doctor" and "REF_PERSISTENT_FEVER" in d.rule_ids


def test_infant_fever_urgent():
    d = referral.decide(facts(Observed("fever", True), age="infant"), safety.SafetyResult(), "self_care", False)
    assert d.category == "urgent"


def test_mild_fever_self_care():
    d = referral.decide(facts(Observed("fever", True, "mild", 1)), safety.SafetyResult(), "self_care", False)
    assert d.category == "self_care"
