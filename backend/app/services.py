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
from app.models import Assessment, Condition, ConditionSymptom, SafetyRule, Symptom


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
        db.add(Symptom(code=code, name_en=entry["name_en"], name_my=entry.get("name_my"),
                       body_system=entry.get("body_system"), review_status="draft"))
    if missing:
        db.commit()
    return len(missing)


def load_profiles(db: Session) -> list[ConditionProfile]:
    st = allowed_statuses()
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
            rules.append(RuleSpec(r.code, r.name, r.level, v.version, v.definition, v.message_en, v.message_my, v.review_status))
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
