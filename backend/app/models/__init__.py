"""SQLAlchemy models. Identity (users, user_profiles) is kept separate from health records
(assessments*, allergies). See docs/DATABASE_DESIGN.md."""
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import (JSON, Boolean, Date, DateTime, Float, ForeignKey, Index, Integer, String, Text,
                        UniqueConstraint, Uuid)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def uid() -> uuid.UUID:
    return uuid.uuid4()


class Timestamped:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class Reviewable:
    """review_status: draft | in_review | approved | rejected | archived"""
    review_status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False, index=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


# ---------------- Identity ----------------
class User(Timestamped, Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    external_auth_id: Mapped[str | None] = mapped_column(String(255), unique=True)
    role: Mapped[str] = mapped_column(String(20), default="user", nullable=False)  # user | reviewer | admin
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    profile: Mapped["UserProfile"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)


class UserProfile(Timestamped, Base):
    __tablename__ = "user_profiles"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(120))
    preferred_language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    age_group: Mapped[str | None] = mapped_column(String(20))
    store_history: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    user: Mapped[User] = relationship(back_populates="profile")


class UserConsent(Base):
    __tablename__ = "user_consents"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    consent_type: Mapped[str] = mapped_column(String(40), nullable=False)  # store_health_history | ai_processing | location
    granted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    policy_version: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (Index("ix_consent_user_type", "user_id", "consent_type", "created_at"),)


# ---------------- Medical knowledge ----------------
class MedicalSource(Timestamped, Base):
    __tablename__ = "medical_sources"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    organization: Mapped[str] = mapped_column(String(200), nullable=False)
    title: Mapped[str] = mapped_column(String(400), nullable=False)
    url: Mapped[str | None] = mapped_column(String(1000))
    source_type: Mapped[str] = mapped_column(String(40), nullable=False)  # website | api | labeling | guideline | internal_placeholder
    publication_date: Mapped[date | None] = mapped_column(Date)
    last_updated_date: Mapped[date | None] = mapped_column(Date)
    retrieval_date: Mapped[date | None] = mapped_column(Date)
    licensing: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    content_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    __table_args__ = (UniqueConstraint("organization", "title", name="uq_source_org_title"),)


class Symptom(Timestamped, Reviewable, Base):
    __tablename__ = "symptoms"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_my: Mapped[str | None] = mapped_column(String(200))
    body_system: Mapped[str | None] = mapped_column(String(60))
    description_en: Mapped[str | None] = mapped_column(Text)


class Condition(Timestamped, Reviewable, Base):
    __tablename__ = "conditions"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_my: Mapped[str | None] = mapped_column(String(200))
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_my: Mapped[str | None] = mapped_column(Text)
    next_steps_en: Mapped[str | None] = mapped_column(Text)
    next_steps_my: Mapped[str | None] = mapped_column(Text)
    default_referral: Mapped[str] = mapped_column(String(20), default="doctor", nullable=False)
    differentials: Mapped[list] = mapped_column(JSON, default=list, nullable=False)  # other condition codes
    source_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    symptom_links: Mapped[list["ConditionSymptom"]] = relationship(back_populates="condition", cascade="all, delete-orphan")


class ConditionSymptom(Timestamped, Base):
    __tablename__ = "condition_symptoms"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    condition_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("conditions.id", ondelete="CASCADE"), nullable=False)
    symptom_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("symptoms.id", ondelete="CASCADE"), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)          # relevance 0..1
    is_key: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    absence_weight: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # penalty when explicitly denied
    source_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("medical_sources.id", ondelete="SET NULL"))
    review_status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    condition: Mapped[Condition] = relationship(back_populates="symptom_links")
    symptom: Mapped[Symptom] = relationship()
    __table_args__ = (UniqueConstraint("condition_id", "symptom_id", name="uq_condition_symptom"),)


class MedicalDocument(Timestamped, Reviewable, Base):
    __tablename__ = "medical_documents"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    source_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("medical_sources.id", ondelete="RESTRICT"), nullable=False)
    condition_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("conditions.id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(String(400), nullable=False)
    language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # Embedding stored as JSON for portability. On PostgreSQL, migrate to pgvector (see AI_ARCHITECTURE.md).
    embedding: Mapped[list | None] = mapped_column(JSON)
    source: Mapped[MedicalSource] = relationship()


# ---------------- Medicines ----------------
class Medicine(Timestamped, Reviewable, Base):
    __tablename__ = "medicines"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    generic_name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    brand_names: Mapped[list] = mapped_column(JSON, default=list, nullable=False)  # verified only
    category: Mapped[str | None] = mapped_column(String(120))
    classification: Mapped[str] = mapped_column(String(20), default="unknown", nullable=False)  # otc | prescription | varies | unknown
    general_uses_en: Mapped[str | None] = mapped_column(Text)
    general_uses_my: Mapped[str | None] = mapped_column(Text)
    contraindications: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    warnings: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    side_effects: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    age_considerations: Mapped[str | None] = mapped_column(Text)
    pregnancy_considerations: Mapped[str | None] = mapped_column(Text)
    rxnorm_cui: Mapped[str | None] = mapped_column(String(20), index=True)
    source_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ingredients: Mapped[list["MedicineIngredient"]] = relationship(cascade="all, delete-orphan")


class MedicineIngredient(Base):
    __tablename__ = "medicine_ingredients"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    medicine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("medicines.id", ondelete="CASCADE"), nullable=False)
    ingredient_name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)  # normalized lowercase
    rxnorm_cui: Mapped[str | None] = mapped_column(String(20))
    __table_args__ = (UniqueConstraint("medicine_id", "ingredient_name", name="uq_med_ingredient"),)


class MedicineCondition(Base):
    __tablename__ = "medicine_conditions"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    medicine_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("medicines.id", ondelete="CASCADE"), nullable=False)
    condition_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("conditions.id", ondelete="CASCADE"), nullable=False)
    relation: Mapped[str] = mapped_column(String(40), default="educational_link", nullable=False)
    __table_args__ = (UniqueConstraint("medicine_id", "condition_id", name="uq_med_condition"),)


class DrugInteraction(Timestamped, Base):
    __tablename__ = "drug_interactions"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    ingredient_a: Mapped[str] = mapped_column(String(200), nullable=False)  # normalized, a < b
    ingredient_b: Mapped[str] = mapped_column(String(200), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)  # major | moderate | minor
    description_en: Mapped[str] = mapped_column(Text, nullable=False)
    description_my: Mapped[str | None] = mapped_column(Text)
    source_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("medical_sources.id", ondelete="SET NULL"))
    review_status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    __table_args__ = (UniqueConstraint("ingredient_a", "ingredient_b", name="uq_interaction_pair"),)


# ---------------- Health records (sensitive) ----------------
class Allergy(Base):
    __tablename__ = "allergies"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    substance: Mapped[str] = mapped_column(String(200), nullable=False)  # normalized lowercase
    reaction: Mapped[str | None] = mapped_column(String(400))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Assessment(Timestamped, Base):
    __tablename__ = "assessments"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    access_token_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    age_group: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), default="collecting", nullable=False)  # collecting | emergency | completed
    original_texts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    current_medicines: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    reported_allergies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    asked_questions: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    extraction_method: Mapped[str | None] = mapped_column(String(60))
    ai_processing_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    symptoms: Mapped[list["AssessmentSymptom"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)
    answers: Mapped[list["AssessmentAnswer"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)
    results: Mapped[list["AssessmentResult"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)
    referrals: Mapped[list["Referral"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)
    feedback: Mapped[list["AssessmentFeedback"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)


class AssessmentSymptom(Timestamped, Base):
    __tablename__ = "assessment_symptoms"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    symptom_code: Mapped[str] = mapped_column(ForeignKey("symptoms.code", ondelete="RESTRICT"), nullable=False)
    present: Mapped[bool] = mapped_column(Boolean, nullable=False)
    severity: Mapped[str | None] = mapped_column(String(10))  # mild | moderate | severe
    duration_days: Mapped[float | None] = mapped_column(Float)
    onset: Mapped[str | None] = mapped_column(String(20))  # sudden | gradual
    frequency: Mapped[str | None] = mapped_column(String(20))  # constant | intermittent
    progression: Mapped[str | None] = mapped_column(String(10))  # better | same | worse
    original_text: Mapped[str | None] = mapped_column(Text)
    origin: Mapped[str] = mapped_column(String(20), default="extracted", nullable=False)  # extracted | user_corrected | answer
    __table_args__ = (UniqueConstraint("assessment_id", "symptom_code", "present", name="uq_assessment_symptom"),)


class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    question_key: Mapped[str] = mapped_column(String(120), nullable=False)
    answer: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AssessmentResult(Base):
    __tablename__ = "assessment_results"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    outcome: Mapped[str] = mapped_column(String(30), nullable=False)  # emergency | insufficient_information | contradictory | ranked
    safety: Mapped[dict] = mapped_column(JSON, nullable=False)
    matches: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    referral: Mapped[dict] = mapped_column(JSON, nullable=False)
    limitations: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    engine_versions: Mapped[dict] = mapped_column(JSON, nullable=False)
    uses_unreviewed_content: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    facts_hash: Mapped[str | None] = mapped_column(String(64), index=True)
    medicine_safety: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class AssessmentFeedback(Base):
    """User feedback on a result. Never used to change clinical logic automatically; reviewed by staff."""
    __tablename__ = "assessment_feedback"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    result_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("assessment_results.id", ondelete="SET NULL"), index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    helpful: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(40))  # wrong_match | unsafe | unclear | other
    comment: Mapped[str | None] = mapped_column(Text)
    outcome: Mapped[str | None] = mapped_column(String(30))
    engine_versions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class Referral(Base):
    __tablename__ = "referrals"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    rule_ids: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


# ---------------- Healthcare facilities ----------------
class HealthcareFacility(Timestamped, Base):
    __tablename__ = "healthcare_facilities"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False, index=True)  # hospital | clinic | pharmacy | laboratory | doctor | specialist
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(String(60))
    opening_hours: Mapped[str | None] = mapped_column(String(300))
    is_emergency: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    data_source: Mapped[str] = mapped_column(String(100), nullable=False)
    __table_args__ = (Index("ix_facility_geo", "latitude", "longitude"),)


# ---------------- Clinical safety rules ----------------
class SafetyRule(Timestamped, Base):
    __tablename__ = "safety_rules"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    level: Mapped[str] = mapped_column(String(20), nullable=False)  # emergency | urgent
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    versions: Mapped[list["SafetyRuleVersion"]] = relationship(cascade="all, delete-orphan", order_by="SafetyRuleVersion.version")


class SafetyRuleVersion(Base):
    __tablename__ = "safety_rule_versions"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    rule_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("safety_rules.id", ondelete="CASCADE"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    definition: Mapped[dict] = mapped_column(JSON, nullable=False)
    message_en: Mapped[str] = mapped_column(Text, nullable=False)
    message_my: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (UniqueConstraint("rule_id", "version", name="uq_rule_version"),)


# ---------------- Governance ----------------
class MedicalContentReview(Base):
    __tablename__ = "medical_content_reviews"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    entity_type: Mapped[str] = mapped_column(String(40), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_version: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(30), nullable=False)  # submitted | approved | rejected | changes_requested
    actor_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    comment: Mapped[str | None] = mapped_column(Text)
    snapshot: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    __table_args__ = (Index("ix_review_entity", "entity_type", "entity_id"),)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uid)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_type: Mapped[str | None] = mapped_column(String(40))
    entity_id: Mapped[str | None] = mapped_column(String(64))
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)  # never contains health data
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
