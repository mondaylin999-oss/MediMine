from app.ai.extraction import ExtractedSymptom, ExtractionResult, extract_local, extract_with_llm, merge
import pytest
from pydantic import ValidationError


def codes(text):
    return {(s.code, s.present) for s in extract_local(text).symptoms}


def test_english_basic():
    r = extract_local("I have a headache and mild fever for 3 days")
    by = {s.code: s for s in r.symptoms}
    assert by["headache"].present and by["fever"].severity == "mild"
    assert by["fever"].duration_days == 3 and by["headache"].duration_days == 3


def test_myanmar_input():
    assert ("headache", True) in codes("ခေါင်းကိုက်နေတယ်။")
    r = extract_local("အဖျားနည်းနည်းရှိပြီး လည်ချောင်းနာနေတယ်။")
    by = {s.code: s for s in r.symptoms}
    assert by["fever"].severity == "mild" and "sore_throat" in by
    assert r.language_detected == "my"


def test_mixed_language():
    r = extract_local("I have headache ပြီး ချောင်းဆိုးတယ် 2 days")
    assert {"headache", "cough"} <= {s.code for s in r.symptoms}
    assert r.language_detected == "mixed"


def test_myanmar_digits_and_negation():
    c = extract_local("ခေါင်းမကိုက်ဘူး ဒါပေမဲ့ ချောင်းဆိုးတယ် ၃ ရက်ရှိပြီ")
    by = {(s.code, s.present): s for s in c.symptoms}
    assert ("headache", False) in by and by[("cough", True)].duration_days == 3


def test_english_negation():
    assert codes("no fever but a bad cough") == {("fever", False), ("cough", True)}


def test_original_text_kept():
    r = extract_local("My stomach hurts after eating")
    assert r.symptoms[0].original_text.startswith("My stomach hurts")


def test_schema_rejects_unknown_codes():
    with pytest.raises(ValidationError):
        ExtractedSymptom(code="made_up_symptom")


class FakeLLM:
    name, is_live = "fake", True

    def __init__(self, payload):
        self.payload = payload

    def complete_json(self, system, user):
        return self.payload

    def complete_text(self, system, user):
        return ""


def test_llm_output_validated_and_invalid_items_dropped():
    llm = FakeLLM({"symptoms": [{"code": "headache", "present": True}, {"code": "hacked", "present": True},
                                {"code": "fever", "severity": "extreme"}], "age_group": "alien"})
    r = extract_with_llm("headache", llm)
    assert [s.code for s in r.symptoms] == ["headache"] and r.age_group is None


def test_llm_cannot_remove_warning_sign():
    local = extract_local("severe chest pain")
    llm = ExtractionResult(symptoms=[ExtractedSymptom(code="chest_pain", present=False)], method="llm:fake")
    m = merge(local, llm)
    assert ("chest_pain", True) in {(s.code, s.present) for s in m.symptoms}
    assert ("chest_pain", False) not in {(s.code, s.present) for s in m.symptoms}


def test_llm_cannot_downgrade_severity():
    local = extract_local("severe headache")
    llm = ExtractionResult(symptoms=[ExtractedSymptom(code="headache", present=True, severity="mild")], method="llm:fake")
    assert merge(local, llm).symptoms[0].severity == "severe"
