"""Retrieval over medical documents whose review status the caller allows (drafts stay labelled).
v0.1 uses lexical scoring (portable to SQLite). On PostgreSQL, enable pgvector embeddings —
see docs/AI_ARCHITECTURE.md. Retrieval never uses user-uploaded content as evidence."""
import math
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import MedicalDocument

_TOKEN = re.compile(r"[a-z]{3,}|[က-႟]+")
_STOP = {"what", "the", "and", "for", "are", "with", "does", "how", "why", "when", "should", "someone", "about", "difference",
         "between", "know", "is", "cause", "causes", "this", "that", "have", "can", "you", "your"}


@dataclass
class Passage:
    document_id: str
    title: str
    text: str
    score: float
    source: dict
    review_status: str
    is_demo: bool


def _tokens(t: str) -> list[str]:
    return [w for w in _TOKEN.findall(t.lower()) if w not in _STOP]


def retrieve(db: Session, query: str, statuses: list[str], k: int = 3) -> list[Passage]:
    # The caller decides which review statuses may be searched (see services.document_statuses),
    # so an unapproved deployment fallback is made in one place rather than here.
    stmt = select(MedicalDocument).options(joinedload(MedicalDocument.source))
    stmt = stmt.where(MedicalDocument.review_status.in_(statuses))
    docs = list(db.scalars(stmt))
    q = set(_tokens(query))
    if not q or not docs:
        return []
    df = {t: sum(1 for d in docs if t in set(_tokens(d.title + " " + d.content))) for t in q}
    out = []
    for d in docs:
        toks = _tokens(d.title + " " + d.title + " " + d.content)
        score = sum(toks.count(t) * math.log(1 + len(docs) / (1 + df[t])) for t in q)
        if score > 0:
            s = d.source
            out.append(Passage(str(d.id), d.title, d.content, round(score, 3),
                               {"id": str(s.id), "organization": s.organization, "title": s.title, "url": s.url,
                                "review_status": s.review_status}, d.review_status, d.is_demo))
    out.sort(key=lambda p: -p.score)
    return out[:k]
