import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import optional_user
from app.db.session import get_db
from app.engines import medicine_safety as ms
from app.models import Allergy, DrugInteraction, MedicalSource, Medicine, MedicineIngredient, User
from app.services import medicine_statuses

router = APIRouter(prefix="/medicines", tags=["medicines"])
EDU_NOTICE = ("Educational information only — not personalised medical advice. MediMind does not provide dosing. "
              "Always follow the product label and ask a pharmacist or doctor.")


def _out(m: Medicine, db: Session, full: bool = True) -> dict:
    d = {"id": str(m.id), "generic_name": m.generic_name, "brand_names": m.brand_names, "category": m.category,
         "classification": m.classification, "review_status": m.review_status, "is_demo": m.is_demo,
         "ingredients": [i.ingredient_name for i in m.ingredients]}
    if full:
        srcs = [s for s in (db.get(MedicalSource, uuid.UUID(i)) for i in m.source_ids) if s]
        d.update({"general_uses_en": m.general_uses_en, "general_uses_my": m.general_uses_my,
                  "contraindications": m.contraindications, "warnings": m.warnings, "side_effects": m.side_effects,
                  "age_considerations": m.age_considerations, "pregnancy_considerations": m.pregnancy_considerations,
                  "last_reviewed_at": m.last_reviewed_at, "version": m.version, "notice": EDU_NOTICE,
                  "dosage": None, "dosage_note": "Dosage is not provided by MediMind. Follow the official product label and professional advice.",
                  "references": [{"id": str(s.id), "organization": s.organization, "title": s.title, "url": s.url,
                                  "review_status": s.review_status} for s in srcs]})
    return d


@router.get("")
def search(q: str = Query("", max_length=100), limit: int = Query(20, le=100), offset: int = 0, db: Session = Depends(get_db)):
    stmt = select(Medicine).where(Medicine.review_status.in_(medicine_statuses(db))).options(selectinload(Medicine.ingredients))
    if q.strip():
        like = f"%{ms.normalize(q)}%"
        stmt = stmt.where(or_(func.lower(Medicine.generic_name).like(like),
                              Medicine.id.in_(select(MedicineIngredient.medicine_id).where(MedicineIngredient.ingredient_name.like(like)))))
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    items = list(db.scalars(stmt.order_by(Medicine.generic_name).limit(limit).offset(offset)))
    return {"total": total, "items": [_out(m, db, full=False) for m in items],
            "message": None if items else "No reliable information for this medicine is available in MediMind. Ask a pharmacist."}


@router.get("/compare")
def compare(ids: list[uuid.UUID] = Query(..., max_length=4), db: Session = Depends(get_db)):
    meds = [db.get(Medicine, i) for i in ids]
    if any(m is None or m.review_status not in medicine_statuses(db) for m in meds):
        raise HTTPException(404, "One or more medicines not found")
    return {"items": [_out(m, db) for m in meds], "notice": EDU_NOTICE}


@router.get("/{medicine_id}")
def detail(medicine_id: uuid.UUID, db: Session = Depends(get_db)):
    m = db.get(Medicine, medicine_id)
    if not m or m.review_status not in medicine_statuses(db):
        raise HTTPException(404, "Medicine not found")
    return _out(m, db)


class InteractionIn(BaseModel):
    medicine_ids: list[uuid.UUID] = Field(default_factory=list, max_length=15)
    medicine_names: list[str] = Field(default_factory=list, max_length=15)
    allergies: list[str] = Field(default_factory=list, max_length=30)
    include_saved_allergies: bool = False


@router.post("/interactions")
def interactions(body: InteractionIn, db: Session = Depends(get_db), user: User | None = Depends(optional_user)):
    st = medicine_statuses(db)
    meds, unknown = [], []
    for i in body.medicine_ids:
        m = db.get(Medicine, i)
        (meds.append(m) if m and m.review_status in st else unknown.append(str(i)))
    for n in body.medicine_names:
        norm = ms.normalize(n)
        m = db.scalar(select(Medicine).where(func.lower(Medicine.generic_name) == norm, Medicine.review_status.in_(st)))
        if m is None:
            mid = db.scalar(select(MedicineIngredient.medicine_id).where(MedicineIngredient.ingredient_name == norm))
            m = db.get(Medicine, mid) if mid else None
        (meds.append(m) if m and m.review_status in st else unknown.append(n))
    if len(meds) + len(unknown) < 1:
        raise HTTPException(422, "Provide at least one medicine")
    allergies = list(body.allergies)
    if user and body.include_saved_allergies:
        allergies += [a.substance for a in db.scalars(select(Allergy).where(Allergy.user_id == user.id))]
    records = [ms.MedRecord(str(m.id), m.generic_name, [i.ingredient_name for i in m.ingredients], m.contraindications,
                            m.warnings, m.review_status) for m in meds]
    inter = [ms.InteractionRecord(i.ingredient_a, i.ingredient_b, i.severity, i.description_en, i.review_status)
             for i in db.scalars(select(DrugInteraction).where(DrugInteraction.review_status.in_(st)))]
    res = ms.check(records, inter, allergies, unknown)
    out = res.__dict__.copy()
    out["medicines"] = [{"id": r.id, "generic_name": r.generic_name} for r in records]
    if unknown:
        out["unknown_notice"] = "No reliable information is available in MediMind for: " + ", ".join(unknown) + ". These were NOT checked."
    return out
