import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.extraction import ExtractedSymptom, extract_local, extract_with_llm, merge
from app.ai.followup import select_questions
from app.ai.provider import get_provider
from app.api.deps import audit, get_assessment_for_caller, optional_user
from app.core.config import get_settings
from app.core.security import hash_token, new_opaque_token
from app.db.session import get_db
from app.engines import matching, medicine_safety as ms, referral, safety
from app.knowledge.lexicon import LEXICON
from app.models import (Assessment, AssessmentAnswer, AssessmentFeedback, AssessmentResult, AssessmentSymptom, Condition,
                        DrugInteraction, MedicalSource, Medicine, MedicineIngredient, Referral, User, UserConsent)
from app.services import (allowed_statuses, facts_fingerprint, facts_from_assessment, load_profiles, load_safety_rules)

router = APIRouter(prefix="/assessments", tags=["assessments"])
AgeGroup = Literal["infant", "child", "teen", "adult", "older_adult"]


class CreateIn(BaseModel):
    language: Literal["en", "my"] = "en"
    age_group: AgeGroup | None = None
    text: str | None = Field(default=None, max_length=4000)
    ai_processing_consent: bool = False


class SymptomsIn(BaseModel):
    text: str | None = Field(default=None, max_length=4000)
    corrections: list[ExtractedSymptom] = Field(default_factory=list, max_length=40)
    remove: list[str] = Field(default_factory=list, max_length=40)
    current_medicines: list[str] | None = Field(default=None, max_length=30)
    reported_allergies: list[str] | None = Field(default=None, max_length=30)


class AnswerIn(BaseModel):
    question_key: str = Field(max_length=120)
    value: Any


class AnswersIn(BaseModel):
    answers: list[AnswerIn] = Field(max_length=20)


class FeedbackIn(BaseModel):
    helpful: bool
    reason: Literal["wrong_match", "unsafe", "unclear", "other"] | None = None
    comment: str | None = Field(default=None, max_length=1000)


def _consented(db: Session, user: User, kind: str) -> bool:
    c = db.scalars(select(UserConsent).where(UserConsent.user_id == user.id, UserConsent.consent_type == kind)
                   .order_by(UserConsent.created_at.desc())).first()
    return bool(c and c.granted)


def _symptom_out(s: AssessmentSymptom) -> dict:
    e = LEXICON.get(s.symptom_code, {})
    return {"code": s.symptom_code, "name_en": e.get("name_en"), "name_my": e.get("name_my"), "present": s.present,
            "severity": s.severity, "duration_days": s.duration_days, "onset": s.onset, "progression": s.progression,
            "original_text": s.original_text, "origin": s.origin}


def _upsert(db: Session, a: Assessment, s: ExtractedSymptom, origin: str) -> None:
    # One row per (code): a new statement about the same symptom replaces the earlier one only
    # when it's a correction; otherwise it's added so contradictions remain visible.
    existing = [x for x in a.symptoms if x.symptom_code == s.code]
    if origin == "user_corrected":
        for x in existing:
            a.symptoms.remove(x)
        db.flush()
        existing = []
    same = next((x for x in existing if x.present == s.present), None)
    if same:
        for f in ("severity", "duration_days", "onset", "progression"):
            v = getattr(s, f)
            if v is not None:
                setattr(same, f, v)
        return
    a.symptoms.append(AssessmentSymptom(symptom_code=s.code, present=s.present, severity=s.severity,
                                        duration_days=s.duration_days, onset=s.onset, progression=s.progression,
                                        original_text=s.original_text, origin=origin))


def _ingest_text(db: Session, a: Assessment, text: str) -> dict:
    s = get_settings()
    provider = get_provider()
    local = extract_local(text)
    llm = None
    if provider.is_live and s.send_health_data_to_llm and a.ai_processing_consent:
        llm = extract_with_llm(text, provider)
    result = merge(local, llm)
    a.original_texts = [*a.original_texts, text]
    a.extraction_method = result.method
    if result.age_group and not a.age_group:
        a.age_group = result.age_group
    for sym in result.symptoms:
        _upsert(db, a, sym, "extracted")
    return {"method": result.method, "language_detected": result.language_detected,
            "unrecognized_phrases": result.unrecognized_phrases, "llm_used": llm is not None,
            "llm_note": None if llm else "Extraction used the deterministic local lexicon (no external AI)."}


def _latest_result(a: Assessment) -> AssessmentResult | None:
    return max(a.results, key=lambda r: r.created_at) if a.results else None


def _candidate_codes(facts, profiles, latest: AssessmentResult | None) -> list[str] | None:
    """When a result was inconclusive, focus follow-up questions on the closest profiles."""
    if latest is None or latest.outcome != "insufficient_information" or not profiles:
        return None
    scored = sorted((matching.score_condition(facts, p) for p in profiles), key=lambda m: -m.score)
    return [m.condition_code for m in scored[:3]]


def _resume_questions(db: Session, a: Assessment, facts) -> list[dict]:
    profiles = load_profiles(db)
    return select_questions(facts, profiles, set(a.asked_questions),
                            candidate_codes=_candidate_codes(facts, profiles, _latest_result(a)))


def _state(db: Session, a: Assessment, extraction: dict | None = None, token: str | None = None) -> dict:
    db.refresh(a)
    facts = facts_from_assessment(a)
    safety_res = safety.evaluate(facts, load_safety_rules(db))
    profiles = load_profiles(db)
    questions = [] if safety_res.is_emergency else select_questions(
        facts, profiles, set(a.asked_questions), candidate_codes=_candidate_codes(facts, profiles, _latest_result(a)))
    out = {"id": str(a.id), "status": a.status, "language": a.language, "age_group": a.age_group,
           "symptoms": [_symptom_out(s) for s in a.symptoms], "current_medicines": a.current_medicines,
           "reported_allergies": a.reported_allergies, "contradictions": matching.find_contradictions(facts),
           "safety": safety_res.to_dict(), "next_questions": questions, "extraction": extraction,
           "stored_in_history": a.user_id is not None,
           "expires_at": a.expires_at.isoformat() if a.expires_at else None}
    if token:
        out["access_token"] = token
    return out


@router.post("", status_code=201)
def create_assessment(body: CreateIn, db: Session = Depends(get_db), user: User | None = Depends(optional_user)):
    s = get_settings()
    token = new_opaque_token()
    store = bool(user and user.profile and user.profile.store_history and _consented(db, user, "store_health_history"))
    now = datetime.now(timezone.utc)
    a = Assessment(user_id=user.id if store else None, access_token_hash=hash_token(token), language=body.language,
                   age_group=body.age_group or (user.profile.age_group if user and user.profile else None),
                   ai_processing_consent=body.ai_processing_consent,
                   expires_at=now + (timedelta(days=s.assessment_retention_days) if store
                                     else timedelta(hours=s.anonymous_assessment_retention_hours)))
    db.add(a)
    db.flush()
    extraction = _ingest_text(db, a, body.text) if body.text else None
    audit(db, "assessment.create", user, "assessment", a.id, stored=store)
    db.commit()
    return _state(db, a, extraction, token)


@router.get("/{assessment_id}")
def get_assessment(assessment_id: uuid.UUID, db: Session = Depends(get_db), user: User | None = Depends(optional_user),
                   x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    return _state(db, a)


@router.post("/{assessment_id}/symptoms")
def add_symptoms(assessment_id: uuid.UUID, body: SymptomsIn, db: Session = Depends(get_db),
                 user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    extraction = _ingest_text(db, a, body.text) if body.text else None
    for c in body.corrections:
        _upsert(db, a, c, "user_corrected")
    for code in body.remove:
        for x in [x for x in a.symptoms if x.symptom_code == code]:
            a.symptoms.remove(x)
    if body.current_medicines is not None:
        a.current_medicines = [m.strip()[:120] for m in body.current_medicines if m.strip()]
    if body.reported_allergies is not None:
        a.reported_allergies = [m.strip()[:120] for m in body.reported_allergies if m.strip()]
    a.status = "collecting"
    db.commit()
    return _state(db, a, extraction)


def _apply_answer(db: Session, a: Assessment, key: str, value: Any) -> None:
    kind, _, code = key.partition(":")
    if kind == "age_group":
        if value not in {"infant", "child", "teen", "adult", "older_adult"}:
            raise HTTPException(422, "Invalid age group")
        a.age_group = value
        return
    if code not in LEXICON:
        raise HTTPException(422, f"Unknown question {key}")
    if kind == "presence":
        if not isinstance(value, bool):
            raise HTTPException(422, "Expected true/false")
        _upsert(db, a, ExtractedSymptom(code=code, present=value), "answer")
        return
    row = next((x for x in a.symptoms if x.symptom_code == code and x.present), None)
    if row is None:
        raise HTTPException(422, "Question refers to a symptom that is not reported")
    if kind == "duration":
        try:
            v = float(value)
        except (TypeError, ValueError):
            raise HTTPException(422, "Duration must be a number of days")
        if not 0 <= v <= 3650:
            raise HTTPException(422, "Duration out of range")
        row.duration_days = v
    elif kind == "severity" and value in {"mild", "moderate", "severe"}:
        row.severity = value
    elif kind == "progression" and value in {"better", "same", "worse"}:
        row.progression = value
    elif kind == "onset" and value in {"sudden", "gradual"}:
        row.onset = value
    else:
        raise HTTPException(422, f"Invalid answer for {key}")


@router.post("/{assessment_id}/answers")
def answer_questions(assessment_id: uuid.UUID, body: AnswersIn, db: Session = Depends(get_db),
                     user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    for ans in body.answers:
        _apply_answer(db, a, ans.question_key, ans.value)
        a.answers.append(AssessmentAnswer(question_key=ans.question_key, answer={"value": ans.value}))
        a.asked_questions = sorted(set(a.asked_questions) | {ans.question_key})
    db.commit()
    return _state(db, a)


@router.post("/{assessment_id}/skip-questions")
def skip_questions(assessment_id: uuid.UUID, keys: list[str], db: Session = Depends(get_db),
                   user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    a.asked_questions = sorted(set(a.asked_questions) | {k[:120] for k in keys[:20]})
    db.commit()
    return _state(db, a)


def _condition_details(db: Session, codes: list[str]) -> dict[str, Condition]:
    return {c.code: c for c in db.scalars(select(Condition).where(Condition.code.in_(codes)))} if codes else {}


def _sources(db: Session, ids: list[str]) -> list[dict]:
    out = []
    for i in ids:
        try:
            s = db.get(MedicalSource, uuid.UUID(i))
        except ValueError:
            continue
        if s:
            out.append({"id": str(s.id), "organization": s.organization, "title": s.title, "url": s.url,
                        "review_status": s.review_status})
    return out


def _names(codes: list[str]) -> list[dict]:
    return [{"code": c, "name_en": LEXICON[c]["name_en"], "name_my": LEXICON[c]["name_my"]} for c in codes if c in LEXICON]


def _medicine_safety(db: Session, a: Assessment) -> dict | None:
    """Run the deterministic medicine-safety engine over the assessment's own medicines/allergies."""
    names = [m for m in (a.current_medicines or []) if m.strip()]
    allergies = [x for x in (a.reported_allergies or []) if x.strip()]
    if not names and not allergies:
        return None
    st = allowed_statuses()
    meds, unknown = [], []
    for n in names:
        norm = ms.normalize(n)
        m = db.scalar(select(Medicine).where(func.lower(Medicine.generic_name) == norm,
                                             Medicine.review_status.in_(st)))
        if m is None:
            mid = db.scalar(select(MedicineIngredient.medicine_id).where(MedicineIngredient.ingredient_name == norm))
            m = db.get(Medicine, mid) if mid else None
        (meds.append(m) if m and m.review_status in st else unknown.append(n))
    records = [ms.MedRecord(str(m.id), m.generic_name, [i.ingredient_name for i in m.ingredients], m.contraindications,
                            m.warnings, m.review_status) for m in meds]
    interactions = [ms.InteractionRecord(i.ingredient_a, i.ingredient_b, i.severity, i.description_en, i.review_status)
                    for i in db.scalars(select(DrugInteraction).where(DrugInteraction.review_status.in_(st)))]
    res = ms.check(records, interactions, allergies, unknown)
    out = res.__dict__.copy()
    out["medicines"] = [{"id": r.id, "generic_name": r.generic_name} for r in records]
    if unknown:
        out["unknown_notice"] = ("No reliable information is available in MediMind for: " + ", ".join(unknown) +
                                 ". These were NOT checked.")
    return out


LIMITATIONS = [
    "This is not a diagnosis. Only a qualified healthcare professional can diagnose a condition.",
    "The Symptom Similarity Score shows how closely your reported symptoms resemble a condition profile in MediMind's limited knowledge base. It is NOT the probability that you have the condition.",
    "MediMind covers only a small number of conditions. Your symptoms may be caused by something not listed.",
    "Severity, duration and medical history are used for safety and referral rules but not in the similarity score (v0.1).",
]


@router.post("/{assessment_id}/analyze")
def analyze(assessment_id: uuid.UUID, refresh: bool = Query(False), db: Session = Depends(get_db),
            user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    s = get_settings()
    facts = facts_from_assessment(a)
    versions = {"safety": safety.ENGINE_VERSION, "matching": matching.ENGINE_VERSION,
                "referral": referral.load_rules()["version"]}
    fingerprint = facts_fingerprint(a, facts, versions)

    # Idempotent by default: the same facts + engine versions return the stored result instead of
    # appending a duplicate row. `?refresh=true` forces a re-run after a content/rule update.
    latest = _latest_result(a)
    if latest is not None and latest.facts_hash == fingerprint and not refresh:
        questions = _resume_questions(db, a, facts) if latest.outcome == "insufficient_information" else []
        return _result_out(latest, s.emergency_contact_list, next_questions=questions)

    safety_res = safety.evaluate(facts, load_safety_rules(db))
    unreviewed_safety = any(t.rule_review_status != "approved" for t in safety_res.triggers)
    medicine_safety = None

    if safety_res.is_emergency:
        ref = referral.decide(facts, safety_res, None, False)
        res = AssessmentResult(outcome="emergency", safety=safety_res.to_dict(), matches=[], referral=ref.to_dict(),
                               limitations=["Condition matching was stopped because a possible emergency warning sign was reported."],
                               engine_versions=versions, uses_unreviewed_content=unreviewed_safety,
                               facts_hash=fingerprint)
        a.status = "emergency"
    else:
        profiles = load_profiles(db)
        mres = matching.match(facts, profiles)
        cond = _condition_details(db, [m.condition_code for m in mres.matches])
        top_default = cond[mres.matches[0].condition_code].default_referral if mres.matches else None
        ref = referral.decide(facts, safety_res, top_default, mres.outcome != "ranked")
        matches_out = []
        for m in mres.matches:
            c = cond[m.condition_code]
            diff_names = [d.name_en for d in _condition_details(db, c.differentials).values()]
            matches_out.append({
                "condition_code": m.condition_code, "name_en": c.name_en, "name_my": c.name_my,
                "description_en": c.description_en, "description_my": c.description_my,
                "score": m.score, "score_label": "Symptom Similarity Score (not a probability)",
                "score_breakdown": {"coverage": m.coverage, "explained": m.explained, "denial_penalty": m.denial_penalty,
                                    "formula": "100 × (0.6·coverage + 0.4·explained) × (1 − denial_penalty)"},
                "matching_symptoms": _names(m.matched_symptoms), "denied_symptoms": _names(m.denied_symptoms),
                "unexplained_symptoms": _names(m.unexplained_symptoms),
                "missing_key_symptoms": _names(m.missing_key_symptoms), "missing_other_symptoms": _names(m.missing_other_symptoms),
                "other_possible_explanations": diff_names, "next_steps_en": c.next_steps_en, "next_steps_my": c.next_steps_my,
                "references": _sources(db, c.source_ids), "review_status": c.review_status, "is_demo": c.is_demo,
                "why_professional": "A professional can examine you, consider your history, and run tests if needed — things this tool cannot do.",
            })
        medicine_safety = _medicine_safety(db, a)
        uses_unreviewed = (unreviewed_safety or any(m["review_status"] != "approved" for m in matches_out)
                           or bool(medicine_safety and medicine_safety.get("uses_unreviewed_data")))
        res = AssessmentResult(outcome=mres.outcome, safety=safety_res.to_dict(), matches=matches_out,
                               referral={**ref.to_dict(), "message": mres.message, "contradictions": mres.contradictions},
                               limitations=LIMITATIONS, engine_versions=versions, uses_unreviewed_content=uses_unreviewed,
                               facts_hash=fingerprint, medicine_safety=medicine_safety)
        a.status = "completed" if mres.outcome == "ranked" else "collecting"
    a.results.append(res)
    a.referrals.append(Referral(category=res.referral["category"], rule_ids=res.referral["rule_ids"]))
    audit(db, "assessment.analyze", user, "assessment", a.id, outcome=res.outcome)
    db.commit()
    questions = _resume_questions(db, a, facts) if res.outcome == "insufficient_information" else []
    return _result_out(res, s.emergency_contact_list, next_questions=questions)


def _result_out(res: AssessmentResult, contacts: list[dict], *, stale: bool = False,
                next_questions: list[dict] | None = None) -> dict:
    return {"id": str(res.id), "outcome": res.outcome, "safety": res.safety, "matches": res.matches,
            "referral": res.referral, "limitations": res.limitations, "engine_versions": res.engine_versions,
            "uses_unreviewed_content": res.uses_unreviewed_content,
            "unreviewed_notice": ("This result uses DRAFT medical content that has not been clinically reviewed. "
                                  "Development use only.") if res.uses_unreviewed_content else None,
            "medicine_safety": res.medicine_safety,
            "stale": stale, "next_questions": next_questions or [],
            "emergency_contacts": contacts, "created_at": res.created_at.isoformat() if res.created_at else None,
            "insufficient_message": matching.INSUFFICIENT_MESSAGE if res.outcome == "insufficient_information" else None}


@router.get("/{assessment_id}/results")
def results(assessment_id: uuid.UUID, db: Session = Depends(get_db), user: User | None = Depends(optional_user),
            x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    if not a.results:
        raise HTTPException(404, "No results yet. Call /analyze first.")
    latest = _latest_result(a)
    facts = facts_from_assessment(a)
    versions = {"safety": safety.ENGINE_VERSION, "matching": matching.ENGINE_VERSION,
                "referral": referral.load_rules()["version"]}
    stale = latest.facts_hash != facts_fingerprint(a, facts, versions)
    questions = _resume_questions(db, a, facts) if latest.outcome == "insufficient_information" else []
    return _result_out(latest, get_settings().emergency_contact_list, stale=stale, next_questions=questions)


@router.post("/{assessment_id}/feedback", status_code=201)
def submit_feedback(assessment_id: uuid.UUID, body: FeedbackIn, db: Session = Depends(get_db),
                    user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    """Record whether a result was useful. Feedback never changes clinical logic automatically;
    reviewers use it to find bad matches or unclear/safety-problematic results."""
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    latest = _latest_result(a)
    fb = AssessmentFeedback(assessment_id=a.id, result_id=latest.id if latest else None, user_id=a.user_id,
                            helpful=body.helpful, reason=body.reason,
                            comment=body.comment.strip()[:1000] if body.comment and body.comment.strip() else None,
                            outcome=latest.outcome if latest else None,
                            engine_versions=latest.engine_versions if latest else {})
    db.add(fb)
    # Audit entries never contain health information or the free-text comment.
    audit(db, "assessment.feedback", user, "assessment", a.id, helpful=body.helpful, reason=body.reason)
    db.commit()
    return {"id": str(fb.id), "recorded": True}


REF_LABELS = {"self_care": ("General self-care information", "ကိုယ်တိုင်ဂရုစိုက်ခြင်း အချက်အလက်"),
              "pharmacist": ("Speak to a pharmacist", "ဆေးဝါးကျွမ်းကျင်သူနှင့် တိုင်ပင်ပါ"),
              "doctor": ("See a doctor or clinic", "ဆရာဝန် သို့မဟုတ် ဆေးခန်းသို့ ပြသပါ"),
              "urgent": ("Get urgent medical assessment today", "ယနေ့ အမြန် ဆေးကုသမှု ရယူပါ"),
              "emergency": ("Get emergency medical help now", "ယခုချက်ချင်း အရေးပေါ်ဆေးကုသမှု ရယူပါ")}


@router.get("/{assessment_id}/report", response_class=PlainTextResponse)
def report(assessment_id: uuid.UUID, lang: Literal["en", "my", "both"] = Query("both"), db: Session = Depends(get_db),
           user: User | None = Depends(optional_user), x_assessment_token: str | None = Header(default=None)):
    a = get_assessment_for_caller(assessment_id, db, user, x_assessment_token)
    if not a.results:
        raise HTTPException(404, "No results yet")
    r = max(a.results, key=lambda r: r.created_at)
    en, my = lang in ("en", "both"), lang in ("my", "both")
    L = ["# MediMind assessment report", "", f"Date: {r.created_at:%Y-%m-%d %H:%M} UTC", ""]
    if r.uses_unreviewed_content:
        L += ["> DEVELOPMENT DRAFT — contains medical content that has not been clinically reviewed.", ""]
    L += ["**This report is not a diagnosis.** / **ဤအစီရင်ခံစာသည် ရောဂါရှာဖွေအတည်ပြုချက် မဟုတ်ပါ။**", "", "## Reported symptoms"]
    for s in a.symptoms:
        e = LEXICON[s.symptom_code]
        name = " / ".join(x for x in [e["name_en"] if en else None, e["name_my"] if my else None] if x)
        extra = ", ".join(x for x in [s.severity, f"{s.duration_days:g} day(s)" if s.duration_days is not None else None, s.progression] if x)
        L.append(f"- {'' if s.present else 'NOT: '}{name}{f' ({extra})' if extra else ''}")
    cat = r.referral["category"]
    lab = REF_LABELS.get(cat, (cat, cat))
    L += ["", "## Recommended next step", " / ".join(x for x in [lab[0] if en else None, lab[1] if my else None] if x), ""]
    if r.outcome == "emergency":
        L += ["## Emergency warning"] + [f"- {t['message_en'] if en else ''} {t.get('message_my') or '' if my else ''}".strip() for t in r.safety["triggers"]]
    elif r.outcome == "ranked":
        L += ["## Possible explanations (Symptom Similarity Score — not a probability)"]
        for m in r.matches:
            L.append(f"- {m['name_en']}{' / ' + (m['name_my'] or '') if my else ''}: {m['score']}/100 "
                     f"(matching: {', '.join(x['name_en'] for x in m['matching_symptoms'])})")
    else:
        L += [matching.INSUFFICIENT_MESSAGE]
    if r.medicine_safety:
        m = r.medicine_safety
        L += ["", "## Medicine safety check"]
        for x in m.get("interactions", []):
            L.append(f"- Interaction ({x['severity']}): {x['medicines'][0]} + {x['medicines'][1]} — {x['description']}")
        for x in m.get("allergy_conflicts", []):
            L.append(f"- Allergy conflict: {x['medicine']} contains {x['ingredient']}")
        for x in m.get("duplicate_ingredients", []):
            L.append(f"- Same ingredient ({x['ingredient']}) in: {', '.join(x['medicines'])}")
        if m.get("unknown_medicines"):
            L.append("- NOT checked (no reliable information): " + ", ".join(m["unknown_medicines"]))
        L.append(f"- {m.get('notice', '')}")
    L += ["", "## Limitations"] + [f"- {x}" for x in r.limitations]
    L += ["", f"Engine versions: {r.engine_versions}"]
    return "\n".join(L)
