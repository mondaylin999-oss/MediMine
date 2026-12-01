from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.db.session import get_db
from app.models import Condition, ConditionSymptom, MedicalSource, Symptom
from app.services import condition_statuses

router = APIRouter(tags=["knowledge"])


@router.get("/conditions")
def list_conditions(limit: int = Query(50, le=200), offset: int = 0, db: Session = Depends(get_db)):
    q = select(Condition).where(Condition.review_status.in_(condition_statuses(db))).order_by(Condition.name_en)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.limit(limit).offset(offset))
    return {"total": total, "items": [{"code": c.code, "name_en": c.name_en, "name_my": c.name_my,
                                       "review_status": c.review_status, "is_demo": c.is_demo} for c in items]}


@router.get("/conditions/{code}")
def get_condition(code: str, db: Session = Depends(get_db)):
    c = db.scalar(select(Condition).where(Condition.code == code, Condition.review_status.in_(condition_statuses(db)))
                  .options(selectinload(Condition.symptom_links).selectinload(ConditionSymptom.symptom)))
    if not c:
        raise HTTPException(404, "Condition not found")
    sources = [s for s in (db.get(MedicalSource, __import__("uuid").UUID(i)) for i in c.source_ids) if s]
    return {"code": c.code, "name_en": c.name_en, "name_my": c.name_my, "description_en": c.description_en,
            "description_my": c.description_my, "next_steps_en": c.next_steps_en, "next_steps_my": c.next_steps_my,
            "default_referral": c.default_referral, "review_status": c.review_status, "is_demo": c.is_demo,
            "version": c.version, "differentials": c.differentials,
            "symptoms": [{"code": l.symptom.code, "name_en": l.symptom.name_en, "name_my": l.symptom.name_my,
                          "weight": l.weight, "is_key": l.is_key} for l in sorted(c.symptom_links, key=lambda l: -l.weight)],
            "references": [{"id": str(s.id), "organization": s.organization, "title": s.title, "url": s.url,
                            "review_status": s.review_status} for s in sources]}


@router.get("/symptoms")
def list_symptoms(db: Session = Depends(get_db)):
    return [{"code": s.code, "name_en": s.name_en, "name_my": s.name_my, "body_system": s.body_system}
            for s in db.scalars(select(Symptom).order_by(Symptom.name_en))]


@router.get("/sources")
def list_sources(limit: int = Query(100, le=500), offset: int = 0, db: Session = Depends(get_db)):
    items = db.scalars(select(MedicalSource).order_by(MedicalSource.organization, MedicalSource.title).limit(limit).offset(offset))
    return [{"id": str(s.id), "organization": s.organization, "title": s.title, "url": s.url, "source_type": s.source_type,
             "publication_date": s.publication_date, "last_updated_date": s.last_updated_date,
             "retrieval_date": s.retrieval_date, "licensing": s.licensing, "review_status": s.review_status,
             "content_version": s.content_version} for s in items]


@router.get("/emergency/contacts")
def emergency_contacts():
    contacts = get_settings().emergency_contact_list
    return {"contacts": contacts, "verified": bool(contacts),
            "message": None if contacts else "No verified emergency number is configured for this deployment. Contact your local emergency services."}
