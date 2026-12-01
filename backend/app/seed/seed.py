"""Seed the development database. Idempotent. Usage: python -m app.seed.seed"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.knowledge.lexicon import LEXICON
from app.models import (Condition, ConditionSymptom, DrugInteraction, MedicalDocument, MedicalSource, Medicine,
                        MedicineCondition, MedicineIngredient, SafetyRule, SafetyRuleVersion, Symptom)
from app.seed import data, medicines_catalog


def seed(db: Session) -> None:
    if db.scalar(select(Symptom).limit(1)):
        return
    placeholder = MedicalSource(**data.PLACEHOLDER_SOURCE, retrieval_date=None)
    db.add(placeholder)
    for org, title, url, stype in data.REFERENCE_SOURCES:
        lic = data.SOURCE_LICENSING_NOTE + (data.OPENFDA_NOTE if "openFDA" in title else "")
        db.add(MedicalSource(organization=org, title=title, url=url, source_type=stype,
                             review_status="pending_evaluation", licensing=lic, retrieval_date=date.today()))
    db.flush()

    symptoms = {}
    for code, e in LEXICON.items():
        symptoms[code] = Symptom(code=code, name_en=e["name_en"], name_my=e["name_my"], body_system=e["body_system"],
                                 review_status="draft", is_demo=True)
        db.add(symptoms[code])
    db.flush()

    conditions = {}
    for code, name, name_my, ref, diffs, desc, steps, profile in data.CONDITIONS:
        c = Condition(code=code, name_en=name, name_my=name_my, description_en=desc, next_steps_en=steps,
                      default_referral=ref, differentials=diffs, source_ids=[str(placeholder.id)],
                      review_status="draft", is_demo=True)
        db.add(c)
        db.flush()
        conditions[code] = c
        for s, w, key, absw in profile:
            db.add(ConditionSymptom(condition_id=c.id, symptom_id=symptoms[s].id, weight=w, is_key=key,
                                    absence_weight=absw, source_id=placeholder.id, review_status="draft"))
    for code, text in data.DEMO_DOCUMENTS.items():
        cond = conditions.get(code)
        db.add(MedicalDocument(source_id=placeholder.id, condition_id=cond.id if cond else None,
                               title=(cond.name_en if cond else "When to seek emergency help"), language="en",
                               content=text, review_status="draft", is_demo=True))

    for code, name, level, definition, msg in data.SAFETY_RULES:
        r = SafetyRule(code=code, name=name, level=level, current_version=1)
        db.add(r)
        db.flush()
        db.add(SafetyRuleVersion(rule_id=r.id, version=1, definition=definition, message_en=msg,
                                 message_my=data.MY_EMERGENCY if level == "emergency" else data.MY_URGENT,
                                 review_status="draft"))

    medicines: set[str] = set()
    for m in [*data.MEDICINES, *medicines_catalog.records()]:
        if m["generic_name"] in medicines:
            continue  # the detailed development records win over the compact catalog entry
        medicines.add(m["generic_name"])
        fields = {k: v for k, v in m.items() if k != "ingredients"}
        med = Medicine(**fields, source_ids=[str(placeholder.id)], review_status="draft", is_demo=True)
        med.ingredients = [MedicineIngredient(ingredient_name=i) for i in m["ingredients"]]
        db.add(med)
    for a, b, sev, desc in data.INTERACTIONS:
        a, b = sorted((a, b))
        db.add(DrugInteraction(ingredient_a=a, ingredient_b=b, severity=sev, description_en=desc,
                               source_id=placeholder.id, review_status="draft", is_demo=True))
    db.flush()
    meds = {m.generic_name: m for m in db.scalars(select(Medicine))}
    for med_name, cond_code in [("paracetamol", "common_cold"), ("paracetamol", "influenza"), ("ibuprofen", "tension_type_headache"),
                                ("cetirizine", "common_cold")]:
        db.add(MedicineCondition(medicine_id=meds[med_name].id, condition_id=conditions[cond_code].id))
    db.commit()


if __name__ == "__main__":
    from app.db.session import Base, SessionLocal, engine
    import app.models  # noqa: F401
    Base.metadata.create_all(engine)  # convenience for local dev; use `alembic upgrade head` normally
    with SessionLocal() as s:
        seed(s)
    print("Seeded development data (DRAFT, unreviewed).")
