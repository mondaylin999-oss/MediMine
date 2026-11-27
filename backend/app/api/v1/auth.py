from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import audit, current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User, UserProfile

router = APIRouter(prefix="/auth", tags=["auth"])


class SignupIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=200)
    display_name: str | None = Field(default=None, max_length=120)
    preferred_language: str = Field(default="en", pattern="^(en|my)$")


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


def _user_dict(u: User) -> dict:
    p = u.profile
    return {"id": str(u.id), "email": u.email, "role": u.role,
            "display_name": p.display_name if p else None,
            "preferred_language": p.preferred_language if p else "en",
            "store_history": p.store_history if p else False}


@router.post("/signup", response_model=TokenOut, status_code=201)
def signup(body: SignupIn, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User).where(func.lower(User.email) == email)):
        raise HTTPException(409, "An account with this email already exists")
    u = User(email=email, password_hash=hash_password(body.password), role="user")
    u.profile = UserProfile(display_name=body.display_name, preferred_language=body.preferred_language)
    db.add(u)
    db.flush()
    audit(db, "auth.signup", u, "user", u.id)
    db.commit()
    return TokenOut(access_token=create_access_token(str(u.id), u.role), user=_user_dict(u))


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: Session = Depends(get_db)):
    u = db.scalar(select(User).where(func.lower(User.email) == body.email.lower()))
    if not u or not u.is_active or not verify_password(body.password, u.password_hash):
        audit(db, "auth.login_failed")
        db.commit()
        raise HTTPException(401, "Incorrect email or password")
    audit(db, "auth.login", u, "user", u.id)
    db.commit()
    return TokenOut(access_token=create_access_token(str(u.id), u.role), user=_user_dict(u))


@router.get("/me")
def me(user: User = Depends(current_user)):
    return _user_dict(user)
