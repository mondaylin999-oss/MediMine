import os
import tempfile

_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_URL"] = f"sqlite:///{_db.name}"
os.environ["LLM_PROVIDER"] = "local"
os.environ["ALLOW_UNREVIEWED_CONTENT"] = "true"
os.environ["RATE_LIMIT_PER_MINUTE"] = "0"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256-xxxxxxxx"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app.models  # noqa: E402,F401
from app.db.session import Base, SessionLocal, engine  # noqa: E402
from app.seed.seed import seed  # noqa: E402

Base.metadata.create_all(engine)
with SessionLocal() as _s:
    seed(_s)


@pytest.fixture
def db():
    with SessionLocal() as s:
        yield s


@pytest.fixture(scope="session")
def client():
    from app.main import app
    return TestClient(app)


@pytest.fixture
def rules(db):
    from app.services import load_safety_rules
    return load_safety_rules(db)


@pytest.fixture
def profiles(db):
    from app.services import load_profiles
    return load_profiles(db)


def make_user(client, email, password="correct-horse-battery", role=None):
    r = client.post("/api/v1/auth/signup", json={"email": email, "password": password})
    assert r.status_code == 201, r.text
    data = r.json()
    if role:
        from sqlalchemy import select
        from app.models import User
        with SessionLocal() as s:
            u = s.scalar(select(User).where(User.email == email))
            u.role = role
            s.commit()
        data = client.post("/api/v1/auth/login", json={"email": email, "password": password}).json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data["user"]
