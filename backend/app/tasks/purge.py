"""Retention job: delete expired assessments. Run daily: python -m app.tasks.purge"""
from datetime import datetime, timezone

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Assessment, AuditLog


def purge_expired(db) -> int:
    now = datetime.now(timezone.utc)
    rows = list(db.scalars(select(Assessment).where(Assessment.expires_at.is_not(None))))
    n = 0
    for a in rows:
        exp = a.expires_at if a.expires_at.tzinfo else a.expires_at.replace(tzinfo=timezone.utc)
        if exp < now:
            db.delete(a)
            n += 1
    db.add(AuditLog(action="retention.purge", details={"deleted": n}))
    db.commit()
    return n


if __name__ == "__main__":
    with SessionLocal() as s:
        print(f"Purged {purge_expired(s)} expired assessments")
