"""Protected administration and clinical-content review. RBAC enforced server-side.
- admin: manage everything, assign roles.
- reviewer: authorised medical reviewer; may approve/reject clinical content.
Any edit to clinical content creates a new version and resets it to draft — edits never
silently become approved guidance. A reviewer cannot approve a change they made themselves."""
import uuid
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import audit, require_roles
from app.db.session import get_db
from app.engines import safety
from app.models import (AssessmentFeedback, AuditLog, Condition, ConditionSymptom, DrugInteraction, HealthcareFacility,
                        MedicalContentReview, MedicalDocument, MedicalSource, Medicine, SafetyRule, SafetyRuleVersion,
                        Symptom, User)
from app.services import load_safety_rules

router = APIRouter(prefix="/admin", tags=["admin"])
staff = require_roles("admin", "reviewer")
admin_only = require_roles("admin")

ENTITIES: dict[str, Any] = {"conditions": Condition, "symptoms": Symptom, "condition_symptoms": ConditionSymptom,
                            "medicines": Medicine, "sources": MedicalSource, "documents": MedicalDocument,
                            "interactions": DrugInteraction, "facilities": HealthcareFacility}
READONLY = {"id", "created_at", "updated_at", "review_status", "version", "reviewer_id", "content_version", "verified", "verified_at"}


def _row(obj) -> dict:
    return {c.key: (str(v) if isinstance(v := getattr(obj, c.key), uuid.UUID) else v.isoformat() if isinstance(v, datetime) else v)
            for c in obj.__table__.columns}


def _model(entity: str):
    if entity not in ENTITIES:
        raise HTTPException(404, "Unknown entity type")
    return ENTITIES[entity]


@router.get("/entities/{entity}")
def list_entities(entity: str, status: str | None = None, limit: int = Query(50, le=200), offset: int = 0,
                  db: Session = Depends(get_db), _: User = Depends(staff)):
    M = _model(entity)
    q = select(M)
    if status and hasattr(M, "review_status"):
        q = q.where(M.review_status == status)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    return {"total": total, "items": [_row(o) for o in db.scalars(q.limit(limit).offset(offset))]}


class EntityIn(BaseModel):
    data: dict[str, Any]
    comment: str | None = Field(default=None, max_length=1000)


def _uuid_cols(M):
    res = set()
    for c in M.__table__.columns:
        try:
            if c.type.python_type is uuid.UUID:
                res.add(c.key)
        except NotImplementedError:
            pass
    return res


def _clean(M, data):
    ucols = _uuid_cols(M)
    cols = {c.key for c in M.__table__.columns}
    return {k: (uuid.UUID(str(v)) if k in ucols and v is not None else v) for k, v in data.items() if k in cols and k not in READONLY}


@router.post("/entities/{entity}", status_code=201)
def create_entity(entity: str, body: EntityIn, db: Session = Depends(get_db), user: User = Depends(admin_only)):
    M = _model(entity)
    obj = M(**_clean(M, body.data))
    if hasattr(obj, "review_status"):
        obj.review_status = "draft"
    db.add(obj)
    db.flush()
    db.add(MedicalContentReview(entity_type=entity, entity_id=str(obj.id), entity_version=getattr(obj, "version", 1) or 1,
                                action="created", actor_id=user.id, comment=body.comment, snapshot=_row(obj)))
    audit(db, "admin.create", user, entity, obj.id)
    db.commit()
    return _row(obj)


@router.patch("/entities/{entity}/{entity_id}")
def update_entity(entity: str, entity_id: uuid.UUID, body: EntityIn, db: Session = Depends(get_db), user: User = Depends(admin_only)):
    M = _model(entity)
    obj = db.get(M, entity_id)
    if not obj:
        raise HTTPException(404, "Not found")
    for k, v in _clean(M, body.data).items():
        setattr(obj, k, v)
    if hasattr(obj, "version"):
        obj.version = (obj.version or 1) + 1
    if hasattr(obj, "content_version"):
        obj.content_version = (obj.content_version or 1) + 1
    if hasattr(obj, "review_status"):
        obj.review_status = "draft"
    if hasattr(obj, "verified"):
        obj.verified = False
    db.add(MedicalContentReview(entity_type=entity, entity_id=str(obj.id), entity_version=getattr(obj, "version", 1) or 1,
                                action="edited", actor_id=user.id, comment=body.comment, snapshot=_row(obj)))
    audit(db, "admin.update", user, entity, obj.id)
    db.commit()
    return _row(obj)


class ReviewIn(BaseModel):
    action: Literal["submit", "approve", "reject", "request_changes"]
    comment: str | None = Field(default=None, max_length=2000)


def _review_target(db, entity: str, entity_id: uuid.UUID):
    if entity == "safety_rule_versions":
        return db.get(SafetyRuleVersion, entity_id)
    return db.get(_model(entity), entity_id)


@router.post("/reviews/{entity}/{entity_id}")
def review(entity: str, entity_id: uuid.UUID, body: ReviewIn, db: Session = Depends(get_db), user: User = Depends(staff)):
    obj = _review_target(db, entity, entity_id)
    if obj is None:
        raise HTTPException(404, "Not found")
    if not hasattr(obj, "review_status") and not hasattr(obj, "verified"):
        raise HTTPException(422, "Entity is not reviewable")
    version = getattr(obj, "version", None) or getattr(obj, "content_version", 1) or 1
    if body.action in ("approve", "reject", "request_changes"):
        if user.role != "reviewer" and user.role != "admin":
            raise HTTPException(403, "Only authorised reviewers can approve clinical content")
        last_edit = db.scalars(select(MedicalContentReview).where(
            MedicalContentReview.entity_type == entity, MedicalContentReview.entity_id == str(entity_id),
            MedicalContentReview.action.in_(["created", "edited"])).order_by(MedicalContentReview.created_at.desc())).first()
        if body.action == "approve" and last_edit and last_edit.actor_id == user.id:
            raise HTTPException(403, "You cannot approve content you edited. A different reviewer must approve it.")
    status_map = {"submit": "in_review", "approve": "approved", "reject": "rejected", "request_changes": "draft"}
    if hasattr(obj, "review_status"):
        obj.review_status = status_map[body.action]
    if body.action == "approve":
        if hasattr(obj, "reviewed_by"):
            obj.reviewed_by, obj.reviewed_at = user.id, datetime.now(timezone.utc)
        if hasattr(obj, "reviewer_id"):
            obj.reviewer_id = user.id
        if hasattr(obj, "last_reviewed_at"):
            obj.last_reviewed_at = datetime.now(timezone.utc)
        if hasattr(obj, "verified"):
            obj.verified, obj.verified_at = True, datetime.now(timezone.utc)
    db.add(MedicalContentReview(entity_type=entity, entity_id=str(entity_id), entity_version=version,
                                action={"submit": "submitted", "approve": "approved", "reject": "rejected",
                                        "request_changes": "changes_requested"}[body.action],
                                actor_id=user.id, comment=body.comment))
    audit(db, f"review.{body.action}", user, entity, entity_id)
    db.commit()
    return {"entity": entity, "id": str(entity_id), "review_status": getattr(obj, "review_status", None), "version": version}


@router.get("/reviews")
def review_queue(status: str = "draft", db: Session = Depends(get_db), _: User = Depends(staff)):
    items = []
    for name, M in ENTITIES.items():
        if hasattr(M, "review_status"):
            for o in db.scalars(select(M).where(M.review_status == status).limit(200)):
                label = next((getattr(o, f) for f in ("name_en", "generic_name", "title", "name", "code") if hasattr(o, f)), None)
                if label is None and name == "condition_symptoms":
                    label = f"{o.condition_id} ↔ {o.symptom_id}"
                if label is None and name == "interactions":
                    label = f"{o.ingredient_a} + {o.ingredient_b}"
                items.append({"entity": name, "id": str(o.id), "label": label, "version": getattr(o, "version", None),
                              "is_demo": getattr(o, "is_demo", False)})
    for v in db.scalars(select(SafetyRuleVersion).where(SafetyRuleVersion.review_status == status)):
        items.append({"entity": "safety_rule_versions", "id": str(v.id), "label": f"Safety rule v{v.version}", "version": v.version})
    return {"status": status, "items": items}


@router.get("/reviews/history")
def review_history(entity: str, entity_id: str, db: Session = Depends(get_db), _: User = Depends(staff)):
    rows = db.scalars(select(MedicalContentReview).where(MedicalContentReview.entity_type == entity,
                                                         MedicalContentReview.entity_id == entity_id).order_by(MedicalContentReview.created_at))
    return [{"action": r.action, "version": r.entity_version, "actor_id": str(r.actor_id) if r.actor_id else None,
             "comment": r.comment, "at": r.created_at.isoformat()} for r in rows]


@router.get("/feedback")
def feedback_list(limit: int = Query(50, le=200), offset: int = 0, db: Session = Depends(get_db),
                  _: User = Depends(staff)):
    rows = db.scalars(select(AssessmentFeedback).order_by(AssessmentFeedback.created_at.desc())
                      .limit(limit).offset(offset))
    return [{"id": str(f.id), "assessment_id": str(f.assessment_id), "helpful": f.helpful, "reason": f.reason,
             "comment": f.comment, "outcome": f.outcome, "engine_versions": f.engine_versions,
             "at": f.created_at.isoformat()} for f in rows]


# ---------- Safety rules ----------
@router.get("/safety-rules")
def list_rules(db: Session = Depends(get_db), _: User = Depends(staff)):
    out = []
    for r in db.scalars(select(SafetyRule).order_by(SafetyRule.code)):
        out.append({"id": str(r.id), "code": r.code, "name": r.name, "level": r.level, "is_active": r.is_active,
                    "current_version": r.current_version,
                    "versions": [{"id": str(v.id), "version": v.version, "definition": v.definition, "message_en": v.message_en,
                                  "message_my": v.message_my, "review_status": v.review_status} for v in r.versions]})
    return out


class RuleVersionIn(BaseModel):
    definition: dict
    message_en: str = Field(min_length=10)
    message_my: str | None = None


@router.post("/safety-rules/{rule_id}/versions", status_code=201)
def new_rule_version(rule_id: uuid.UUID, body: RuleVersionIn, db: Session = Depends(get_db), user: User = Depends(admin_only)):
    r = db.get(SafetyRule, rule_id)
    if not r:
        raise HTTPException(404, "Not found")
    if not isinstance(body.definition.get("match_any"), list) or not body.definition["match_any"]:
        raise HTTPException(422, "definition.match_any must be a non-empty list")
    v = SafetyRuleVersion(rule_id=r.id, version=max(x.version for x in r.versions) + 1, definition=body.definition,
                          message_en=body.message_en, message_my=body.message_my, created_by=user.id, review_status="draft")
    db.add(v)
    db.flush()
    db.add(MedicalContentReview(entity_type="safety_rule_versions", entity_id=str(v.id), entity_version=v.version,
                                action="created", actor_id=user.id))
    audit(db, "safety_rule.new_version", user, "safety_rule", r.id, version=v.version)
    db.commit()
    return {"id": str(v.id), "version": v.version, "review_status": v.review_status,
            "note": "The active version is unchanged until this version is approved and activated."}


@router.post("/safety-rules/{rule_id}/activate/{version}")
def activate_rule_version(rule_id: uuid.UUID, version: int, db: Session = Depends(get_db), user: User = Depends(admin_only)):
    r = db.get(SafetyRule, rule_id)
    v = next((x for x in r.versions if x.version == version), None) if r else None
    if not v:
        raise HTTPException(404, "Not found")
    if v.review_status != "approved":
        raise HTTPException(409, "Only an approved version can be activated")
    r.current_version = version
    audit(db, "safety_rule.activate", user, "safety_rule", r.id, version=version)
    db.commit()
    return {"code": r.code, "current_version": version}


# ---------- Evaluation ----------
@router.post("/evaluations/safety")
def run_safety_evaluation(db: Session = Depends(get_db), user: User = Depends(staff)):
    """Runs the safety scenario suite against the CURRENTLY ACTIVE rules and reports false negatives separately."""
    from app.ai.extraction import extract_local
    from app.engines.types import AssessmentFacts, Observed
    from app.knowledge.safety_scenarios import SCENARIOS
    rules = load_safety_rules(db)
    rows, fn, fp = [], 0, 0
    for sc in SCENARIOS:
        ext = extract_local(sc["text"])
        facts = AssessmentFacts([Observed(s.code, s.present, s.severity, s.duration_days, s.onset, s.progression) for s in ext.symptoms],
                                [sc["text"]])
        res = safety.evaluate(facts, rules)
        ok = res.level == sc["expected_level"]
        if sc["expected_level"] == "emergency" and res.level != "emergency":
            fn += 1
        if sc["expected_level"] == "none" and res.level == "emergency":
            fp += 1
        rows.append({"id": sc["id"], "expected": sc["expected_level"], "actual": res.level, "pass": ok,
                     "triggers": [t.rule_code for t in res.triggers]})
    audit(db, "evaluation.safety", user, total=len(rows))
    db.commit()
    return {"scenario_set": "draft-unreviewed", "total": len(rows), "passed": sum(r["pass"] for r in rows),
            "dangerous_false_negatives": fn, "false_positive_emergencies": fp, "results": rows,
            "note": "Scenarios and expected outcomes are drafts and must be reviewed by a qualified clinician. This is not clinical validation."}


# ---------- Audit & users ----------
@router.get("/audit-logs")
def audit_logs(limit: int = Query(100, le=500), offset: int = 0, db: Session = Depends(get_db), _: User = Depends(admin_only)):
    rows = db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).offset(offset))
    return [{"id": str(r.id), "actor_id": str(r.actor_id) if r.actor_id else None, "action": r.action, "entity_type": r.entity_type,
             "entity_id": r.entity_id, "details": r.details, "at": r.created_at.isoformat()} for r in rows]


@router.get("/users")
def list_users(db: Session = Depends(get_db), _: User = Depends(admin_only)):
    return [{"id": str(u.id), "email": u.email, "role": u.role, "is_active": u.is_active} for u in db.scalars(select(User).order_by(User.email))]


class RoleIn(BaseModel):
    role: Literal["user", "reviewer", "admin"]


@router.put("/users/{user_id}/role")
def set_role(user_id: uuid.UUID, body: RoleIn, db: Session = Depends(get_db), user: User = Depends(admin_only)):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "Not found")
    if u.id == user.id and body.role != "admin":
        raise HTTPException(409, "You cannot remove your own admin role")
    u.role = body.role
    audit(db, "user.set_role", user, "user", u.id, role=body.role)
    db.commit()
    return {"id": str(u.id), "role": u.role}
