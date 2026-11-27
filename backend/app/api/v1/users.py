"""Profile, consent, history, export and account deletion."""
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.api.deps import audit, current_user
from app.db.session import get_db
from app.models import Allergy, Assessment, AuditLog, User, UserConsent, UserProfile

router = APIRouter(tags=["users"])
POLICY_VERSION = "2026-11-draft"


class ProfileIn(BaseModel):
    display_name: str | None = Field(default=None, max_length=120)
    preferred_language: Literal["en", "my"] | None = None
    age_group: Literal["infant", "child", "teen", "adult", "older_adult"] | None = None
    store_history: bool | None = None


class ConsentIn(BaseModel):
    consent_type: Literal["store_health_history", "ai_processing", "location"]
    granted: bool


class AllergyIn(BaseModel):
    substance: str = Field(min_length=1, max_length=200)
    reaction: str | None = Field(default=None, max_length=400)


def _latest_consents(db, user):
    out = {}
    for c in db.scalars(select(UserConsent).where(UserConsent.user_id == user.id).order_by(UserConsent.created_at)):
        out[c.consent_type] = {"granted": c.granted, "policy_version": c.policy_version, "at": c.created_at.isoformat()}
    return out


@router.get("/me/profile")
def get_profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = user.profile
    return {"email": user.email, "role": user.role, "display_name": p.display_name, "preferred_language": p.preferred_language,
            "age_group": p.age_group, "store_history": p.store_history, "consents": _latest_consents(db, user),
            "policy_version": POLICY_VERSION}


@router.put("/me/profile")
def update_profile(body: ProfileIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    p = user.profile or UserProfile(user_id=user.id)
    for k, v in body.model_dump(exclude_none=True).items():
        setattr(p, k, v)
    if body.store_history:
        db.add(UserConsent(user_id=user.id, consent_type="store_health_history", granted=True, policy_version=POLICY_VERSION))
    elif body.store_history is False:
        db.add(UserConsent(user_id=user.id, consent_type="store_health_history", granted=False, policy_version=POLICY_VERSION))
    audit(db, "profile.update", user, "user", user.id)
    db.commit()
    return get_profile(user, db)


@router.post("/me/consents", status_code=201)
def set_consent(body: ConsentIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.add(UserConsent(user_id=user.id, consent_type=body.consent_type, granted=body.granted, policy_version=POLICY_VERSION))
    if body.consent_type == "store_health_history":
        user.profile.store_history = body.granted
    audit(db, "consent.set", user, "user", user.id, consent_type=body.consent_type, granted=body.granted)
    db.commit()
    return _latest_consents(db, user)


@router.get("/me/allergies")
def list_allergies(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return [{"id": str(a.id), "substance": a.substance, "reaction": a.reaction}
            for a in db.scalars(select(Allergy).where(Allergy.user_id == user.id))]


@router.post("/me/allergies", status_code=201)
def add_allergy(body: AllergyIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = Allergy(user_id=user.id, substance=" ".join(body.substance.lower().split()), reaction=body.reaction)
    db.add(a)
    db.commit()
    return {"id": str(a.id), "substance": a.substance, "reaction": a.reaction}


@router.delete("/me/allergies/{allergy_id}", status_code=204)
def delete_allergy(allergy_id: uuid.UUID, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = db.get(Allergy, allergy_id)
    if not a or a.user_id != user.id:
        raise HTTPException(404, "Not found")
    db.delete(a)
    db.commit()


@router.get("/history")
def history(limit: int = 50, offset: int = 0, user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Assessment).where(Assessment.user_id == user.id).order_by(Assessment.created_at.desc())
                      .limit(min(limit, 200)).offset(offset))
    out = []
    for a in rows:
        latest = max(a.results, key=lambda r: r.created_at) if a.results else None
        out.append({"id": str(a.id), "created_at": a.created_at.isoformat(), "status": a.status,
                    "symptoms": [{"code": s.symptom_code, "present": s.present, "severity": s.severity,
                                  "duration_days": s.duration_days, "progression": s.progression} for s in a.symptoms],
                    "outcome": latest.outcome if latest else None,
                    "top_match": latest.matches[0]["name_en"] if latest and latest.matches else None,
                    "referral": latest.referral["category"] if latest else None,
                    "medicines": a.current_medicines})
    return out


@router.delete("/history/{assessment_id}", status_code=204)
def delete_history_item(assessment_id: uuid.UUID, user: User = Depends(current_user), db: Session = Depends(get_db)):
    a = db.get(Assessment, assessment_id)
    if not a or a.user_id != user.id:
        raise HTTPException(404, "Not found")
    db.delete(a)
    audit(db, "history.delete_one", user, "assessment", assessment_id)
    db.commit()


@router.delete("/history", status_code=204)
def delete_all_history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    for a in db.scalars(select(Assessment).where(Assessment.user_id == user.id)):
        db.delete(a)
    audit(db, "history.delete_all", user, "user", user.id)
    db.commit()


@router.get("/me/export")
def export_data(user: User = Depends(current_user), db: Session = Depends(get_db)):
    audit(db, "data.export", user, "user", user.id)
    db.commit()
    return {"account": get_profile(user, db), "allergies": list_allergies(user, db), "assessments": history(500, 0, user, db)}


@router.delete("/me", status_code=204)
def delete_account(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Hard-deletes the account and all associated personal/health data (cascade).
    Audit rows keep only a null actor reference."""
    uid = user.id
    db.execute(delete(Assessment).where(Assessment.user_id == uid))
    db.delete(user)
    db.add(AuditLog(actor_id=None, action="account.delete", entity_type="user", entity_id=None, details={}))
    db.commit()
