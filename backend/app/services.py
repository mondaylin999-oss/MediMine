"""Loaders that turn DB rows into engine inputs, applying review-status filtering."""
import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.engines.matching import ConditionProfile, ProfileItem
from app.engines.safety import RuleSpec
from app.engines.types import AssessmentFacts, Observed
from app.knowledge.lexicon import LEXICON
from app.models import (Assessment, Condition, ConditionSymptom, MedicalDocument, MedicalSource, Medicine,
                        MedicineIngredient, SafetyRule, SafetyRuleVersion, Symptom)


def allowed_statuses() -> list[str]:
    return ["approved"] + (["draft", "in_review"] if get_settings().allow_unreviewed_content else [])


def ensure_symptom_catalog(db: Session) -> int:
    """Insert lexicon symptom codes that are missing from the reference table.

    `assessment_symptoms.symptom_code` is a foreign key to `symptoms.code` and the extractor only
    emits lexicon codes, so these rows must exist in every environment. The development seed also
    writes them, but it is not run in production — without this bootstrap, recording any symptom
    fails with a foreign-key error.
    """
    have = set(db.scalars(select(Symptom.code)))
    missing = [code for code in LEXICON if code not in have]
    for code in missing:
        entry = LEXICON[code]
        db.add(Symptom(code=code, name_en=entry["name_en"],
                       body_system=entry.get("body_system"), review_status="draft"))
    if missing:
        db.commit()
    return len(missing)


def condition_statuses(db: Session) -> list[str]:
    """Review statuses whose CONDITION content may be served.

    Approved content always wins. A deployment whose knowledge base holds no approved condition
    falls back to draft content, so the bundled demo conditions are usable instead of every
    assessment ending in "not enough information". The fallback stops being used as soon as one
    condition is approved, and every result built from draft content carries the
    unreviewed-content notice.
    """
    st = allowed_statuses()
    if "draft" in st:
        return st
    approved = db.scalar(select(Condition.id).where(Condition.review_status == "approved").limit(1))
    return st if approved else ["approved", "draft", "in_review"]


def medicine_statuses(db: Session) -> list[str]:
    """Review statuses whose MEDICINE content may be served.

    Same rule as ``condition_statuses``: approved content always wins, and a deployment holding no
    approved medicine falls back to the bundled draft catalog instead of returning "No reliable
    information" for every search. The fallback ends as soon as one medicine is approved.
    """
    st = allowed_statuses()
    if "draft" in st:
        return st
    approved = db.scalar(select(Medicine.id).where(Medicine.review_status == "approved").limit(1))
    return st if approved else ["approved", "draft", "in_review"]


def document_statuses(db: Session) -> list[str]:
    """Review statuses whose KNOWLEDGE-BASE DOCUMENTS may be searched.

    Same rule as the condition and medicine loaders: approved content always wins, and a deployment
    holding no approved document falls back to the bundled drafts instead of answering every
    question with "no reviewed information". The assistant labels every cited passage with its
    review status, so a draft answer is never presented as reviewed.
    """
    st = allowed_statuses()
    if "draft" in st:
        return st
    approved = db.scalar(select(MedicalDocument.id).where(MedicalDocument.review_status == "approved").limit(1))
    return st if approved else ["approved", "draft", "in_review"]


def ensure_demo_documents(db: Session) -> int:
    """Insert the bundled demo knowledge-base documents when the table is empty.

    The assistant only answers from these rows, and the development seed that writes them is not
    run in production, so a deployment without them answers every question with "no reviewed
    information". They are DRAFT (``review_status="draft"``, ``is_demo=True``):
    ``document_statuses`` serves them only while no approved document exists, each citation carries
    its status, and the response is marked as using unreviewed content. Never overwrites content.
    """
    if db.scalar(select(MedicalDocument.id).limit(1)):
        return 0
    from app.seed import data  # local import: keeps the seed package out of the API import path

    source = db.scalar(select(MedicalSource).where(MedicalSource.title == data.PLACEHOLDER_SOURCE["title"]))
    if source is None:
        source = MedicalSource(**data.PLACEHOLDER_SOURCE, retrieval_date=None)
        db.add(source)
        db.flush()
    conditions = {c.code: c for c in db.scalars(select(Condition))}
    added = 0
    for code, text in data.DEMO_DOCUMENTS.items():
        cond = conditions.get(code)
        db.add(MedicalDocument(source_id=source.id, condition_id=cond.id if cond else None,
                               title=(cond.name_en if cond else "When to seek emergency help"), language="en",
                               content=text, review_status="draft", is_demo=True))
        added += 1
    db.commit()
    return added


def ensure_demo_conditions(db: Session) -> int:
    """Insert the bundled demo conditions when the knowledge base is empty.

    A deployment that never ran ``python -m app.seed.seed`` has no condition profiles at all, so
    ``matching.match`` returns "insufficient information" for every input. The rows written here
    are the same DRAFT demo records the development seed uses (``review_status="draft"``,
    ``is_demo=True``): ``condition_statuses`` serves them only while no approved condition exists,
    and results that use them are labelled as unreviewed. Never overwrites existing content.
    """
    if db.scalar(select(Condition.id).limit(1)):
        return 0
    from app.seed import data  # local import: keeps the seed package out of the API import path

    ensure_symptom_catalog(db)
    source = db.scalar(select(MedicalSource).where(MedicalSource.title == data.PLACEHOLDER_SOURCE["title"]))
    if source is None:
        source = MedicalSource(**data.PLACEHOLDER_SOURCE, retrieval_date=None)
        db.add(source)
        db.flush()
    symptoms = {s.code: s for s in db.scalars(select(Symptom))}
    added = 0
    for code, name, referral, differentials, description, steps, profile in data.CONDITIONS:
        links = [(symptoms[s], w, key, absent) for s, w, key, absent in profile if s in symptoms]
        if not links:
            continue
        condition = Condition(code=code, name_en=name, description_en=description,
                              next_steps_en=steps, default_referral=referral, differentials=differentials,
                              source_ids=[str(source.id)], review_status="draft", is_demo=True)
        db.add(condition)
        db.flush()
        for symptom, weight, is_key, absence_weight in links:
            db.add(ConditionSymptom(condition_id=condition.id, symptom_id=symptom.id, weight=weight,
                                    is_key=is_key, absence_weight=absence_weight, source_id=source.id,
                                    review_status="draft"))
        added += 1
    db.commit()
    return added


def ensure_demo_medicines(db: Session) -> int:
    """Insert the bundled draft medicine catalog when the medicine table is empty.

    A deployment that never ran the development seed or ``import_medicines`` has no medicine rows,
    so every search returns "No reliable information for this medicine is available". The rows
    written here are DRAFT (``review_status="draft"``, ``is_demo=True``): ``medicine_statuses``
    serves them only while no approved medicine exists, and the UI labels them unreviewed. The five
    detailed development records win over their compact catalog entry. Never overwrites existing
    content.
    """
    if db.scalar(select(Medicine.id).limit(1)):
        return 0
    from app.seed import data, medicines_catalog  # local import: keeps the seed package out of the API path

    source = db.scalar(select(MedicalSource).where(MedicalSource.title == data.PLACEHOLDER_SOURCE["title"]))
    if source is None:
        source = MedicalSource(**data.PLACEHOLDER_SOURCE, retrieval_date=None)
        db.add(source)
        db.flush()
    added = 0
    seen: set[str] = set()
    for m in [*data.MEDICINES, *medicines_catalog.records()]:
        if m["generic_name"] in seen:
            continue
        seen.add(m["generic_name"])
        fields = {k: v for k, v in m.items() if k != "ingredients"}
        med = Medicine(**fields, source_ids=[str(source.id)], review_status="draft", is_demo=True)
        med.ingredients = [MedicineIngredient(ingredient_name=i) for i in m["ingredients"]]
        db.add(med)
        added += 1
    db.commit()
    return added


def ensure_demo_safety_rules(db: Session) -> int:
    """Insert the bundled demo safety rules when the table is empty.

    Safety rules always run, including unreviewed drafts, because failing to warn is the more
    dangerous error. A deployment that never ran the development seed would otherwise have an
    inert emergency screen; the same draft rules are loaded here and every trigger they produce
    carries its review status.
    """
    if db.scalar(select(SafetyRule.id).limit(1)):
        return 0
    from app.seed import data  # local import: keeps the seed package out of the API import path

    added = 0
    for code, name, level, definition, message in data.SAFETY_RULES:
        rule = SafetyRule(code=code, name=name, level=level, current_version=1)
        db.add(rule)
        db.flush()
        db.add(SafetyRuleVersion(rule_id=rule.id, version=1, definition=definition, message_en=message,
                                 review_status="draft"))
        added += 1
    db.commit()
    return added


def load_profiles(db: Session) -> list[ConditionProfile]:
    st = condition_statuses(db)
    conds = db.scalars(select(Condition).where(Condition.review_status.in_(st))
                       .options(selectinload(Condition.symptom_links).selectinload(ConditionSymptom.symptom)))
    out = []
    for c in conds:
        items = [ProfileItem(l.symptom.code, l.weight, l.is_key, l.absence_weight, l.symptom.name_en)
                 for l in c.symptom_links if l.review_status in st]
        if items:
            out.append(ConditionProfile(c.code, c.name_en, items, c.review_status, c.is_demo))
    return out


def load_safety_rules(db: Session) -> list[RuleSpec]:
    """Safety rules ALWAYS run, including unreviewed drafts: failing to warn is the more dangerous
    error. Each trigger carries its review status so the UI can label it."""
    rules = []
    for r in db.scalars(select(SafetyRule).where(SafetyRule.is_active.is_(True)).options(selectinload(SafetyRule.versions))):
        v = next((v for v in r.versions if v.version == r.current_version), None)
        if v:
            rules.append(RuleSpec(r.code, r.name, r.level, v.version, v.definition, v.message_en, v.review_status))
    return rules


def facts_from_assessment(a: Assessment) -> AssessmentFacts:
    return AssessmentFacts(
        symptoms=[Observed(s.symptom_code, s.present, s.severity, s.duration_days, s.onset, s.progression) for s in a.symptoms],
        raw_texts=list(a.original_texts or []), age_group=a.age_group)


def facts_fingerprint(a: Assessment, facts: AssessmentFacts, engine_versions: dict) -> str:
    """Stable hash of everything /analyze depends on.

    Used to make analysis idempotent: the same facts + engine versions return the stored result
    instead of appending a duplicate row. Medicines/allergies are included because the result
    now embeds a medicine-safety check.
    """
    payload = {
        "symptoms": sorted(
            [{"code": s.code, "present": s.present, "severity": s.severity, "duration_days": s.duration_days,
              "onset": s.onset, "progression": s.progression} for s in facts.symptoms],
            key=lambda s: (s["code"], s["present"], s["severity"] or "", s["duration_days"] or -1,
                           s["onset"] or "", s["progression"] or "")),
        "raw_texts": list(facts.raw_texts),
        "age_group": facts.age_group,
        "medicines": sorted(m.strip().lower() for m in (a.current_medicines or []) if m.strip()),
        "allergies": sorted(x.strip().lower() for x in (a.reported_allergies or []) if x.strip()),
        "engine_versions": engine_versions,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
