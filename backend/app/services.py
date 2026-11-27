"""Loaders that turn DB rows into engine inputs, applying review-status filtering."""
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.engines.matching import ConditionProfile, ProfileItem
from app.engines.safety import RuleSpec
from app.engines.types import AssessmentFacts, Observed
from app.models import Assessment, Condition, ConditionSymptom, SafetyRule


def allowed_statuses() -> list[str]:
    return ["approved"] + (["draft", "in_review"] if get_settings().allow_unreviewed_content else [])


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
