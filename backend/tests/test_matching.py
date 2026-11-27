from app.engines import matching
from app.engines.matching import ConditionProfile, ProfileItem
from app.engines.types import AssessmentFacts, Observed


def F(*present, absent=()):
    return AssessmentFacts([Observed(c, True) for c in present] + [Observed(c, False) for c in absent])


TOY = [ConditionProfile("a", "A", [ProfileItem("x", 1.0, True, 0.5), ProfileItem("y", 1.0, False)]),
       ConditionProfile("b", "B", [ProfileItem("z", 1.0, True)])]


def test_formula_exact():
    m = matching.score_condition(F("x"), TOY[0])
    # coverage 0.5, explained 1.0 -> 100*(0.3+0.4) = 70
    assert m.score == 70 and m.missing_other_symptoms == ["y"]


def test_denial_penalty():
    m = matching.score_condition(F("y", absent=["x"]), TOY[0])
    # coverage .5 explained 1 -> 70 * (1-0.5) = 35
    assert m.score == 35 and m.denied_symptoms == ["x"]


def test_unexplained_symptoms_reduce_score():
    assert matching.score_condition(F("x", "q"), TOY[0]).score < matching.score_condition(F("x"), TOY[0]).score


def test_requires_key_symptom():
    res = matching.match(F("y"), TOY)
    assert res.outcome == "insufficient_information"
    assert res.message == "We do not have enough information to provide a meaningful assessment."


def test_no_symptoms_insufficient():
    assert matching.match(F(), TOY).outcome == "insufficient_information"


def test_contradiction_blocks_ranking():
    res = matching.match(AssessmentFacts([Observed("x", True), Observed("x", False)]), TOY)
    assert res.outcome == "contradictory" and res.contradictions == ["x"]


def test_descending_order_and_bounds(profiles):
    res = matching.match(F("runny_nose", "sneezing", "sore_throat", "cough"), profiles)
    assert res.outcome == "ranked"
    scores = [m.score for m in res.matches]
    assert scores == sorted(scores, reverse=True) and all(0 <= s <= 100 for s in scores)
    assert res.matches[0].condition_code == "common_cold"


def test_mild_headache_ranks_headache_conditions(profiles):
    res = matching.match(AssessmentFacts([Observed("headache", True, "mild")]), profiles)
    assert res.outcome == "ranked" and res.matches[0].condition_code == "tension_type_headache"
    assert all(m.condition_code in {"tension_type_headache", "migraine"} for m in res.matches)


def test_vague_symptoms_not_forced(profiles):
    res = matching.match(F("dizziness", "fatigue"), profiles)
    assert res.outcome == "insufficient_information"
