import uuid

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import decode_access_token, hash_token
from app.db.session import get_db
from app.models import Assessment, AuditLog, User


def _user_from_header(authorization: str | None, db: Session) -> User | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        payload = decode_access_token(authorization.split(" ", 1)[1])
        user = db.get(User, uuid.UUID(payload["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")
    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Account not active")
    return user


def optional_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> User | None:
    return _user_from_header(authorization, db)


def current_user(user: User | None = Depends(optional_user)) -> User:
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authentication required")
    return user


def require_roles(*roles: str):
    def dep(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient permissions")
        return user
    return dep


def get_assessment_for_caller(assessment_id: uuid.UUID, db: Session, user: User | None, token: str | None) -> Assessment:
    a = db.get(Assessment, assessment_id)
    if a is None:
        raise HTTPException(404, "Assessment not found")
    owner_ok = user is not None and a.user_id == user.id
    token_ok = token is not None and hash_token(token) == a.access_token_hash and (a.user_id is None or owner_ok)
    if not (owner_ok or token_ok):
        raise HTTPException(404, "Assessment not found")  # do not reveal existence
    return a


def audit(db: Session, action: str, actor: User | None = None, entity_type: str | None = None,
          entity_id: str | None = None, **details) -> None:
    """Audit entries must never contain health information."""
    db.add(AuditLog(actor_id=actor.id if actor else None, action=action, entity_type=entity_type,
                    entity_id=str(entity_id) if entity_id else None, details=details))
