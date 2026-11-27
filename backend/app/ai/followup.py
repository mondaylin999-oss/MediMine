"""Follow-up question selection from APPROVED TEMPLATES (draft until clinically reviewed).
The system decides WHICH information is missing; templates decide HOW it is asked.
An LLM may later be used only to rephrase a template, never to invent clinical questions."""
from app.engines.matching import ConditionProfile
from app.engines.types import AssessmentFacts
from app.knowledge.lexicon import LEXICON

MAX_QUESTIONS_PER_TURN = 3

T = {
    "age_group": {"en": "Who is this assessment for?", "my": "ဤစစ်ဆေးမှုသည် မည်သူ့အတွက်နည်း။", "type": "choice",
                  "options": ["infant", "child", "teen", "adult", "older_adult"]},
    "duration": {"en": "How long have you had {s}?", "my": "{s} ဘယ်လောက်ကြာပြီလဲ။", "type": "duration"},
    "severity": {"en": "How bad is your {s}?", "my": "{s} ဘယ်လောက်ပြင်းလဲ။", "type": "choice", "options": ["mild", "moderate", "severe"]},
    "progression": {"en": "Is your {s} getting better, staying the same, or getting worse?", "my": "{s} သက်သာလာလား၊ ဒီအတိုင်းလား၊ ပိုဆိုးလာလား။",
                    "type": "choice", "options": ["better", "same", "worse"]},
    "presence": {"en": "Do you also have {s}?", "my": "{s} ရှိပါသလား။", "type": "yes_no"},
}


def _q(key: str, tpl: str, code: str | None = None) -> dict:
    t = T[tpl]
    name_en = LEXICON[code]["name_en"].lower() if code else ""
    name_my = LEXICON[code]["name_my"] if code else ""
    return {"key": key, "type": t["type"], "options": t.get("options"), "symptom_code": code,
            "text_en": t["en"].format(s=name_en), "text_my": t["my"].format(s=name_my), "template": tpl,
            "template_status": "draft"}


def select_questions(facts: AssessmentFacts, profiles: list[ConditionProfile], asked: set[str],
                     candidate_codes: list[str] | None = None) -> list[dict]:
    qs: list[dict] = []
    present = facts.present
    if facts.age_group is None and "age_group" not in asked:
        qs.append(_q("age_group", "age_group"))
    for code, obs in present.items():
        if obs.duration_days is None and f"duration:{code}" not in asked:
            qs.append(_q(f"duration:{code}", "duration", code))
        if obs.severity is None and f"severity:{code}" not in asked:
            qs.append(_q(f"severity:{code}", "severity", code))
    # Discriminating questions: unknown key symptoms of the most plausible conditions.
    known = set(present) | facts.absent
    relevant = [p for p in profiles if (candidate_codes is None or p.code in candidate_codes)
                and any(i.code in present for i in p.items)]
    for p in relevant:
        for item in sorted(p.items, key=lambda i: (-i.is_key, -i.weight)):
            k = f"presence:{item.code}"
            if item.code not in known and k not in asked and k not in {q["key"] for q in qs}:
                qs.append(_q(k, "presence", item.code))
                break
    return qs[:MAX_QUESTIONS_PER_TURN]
