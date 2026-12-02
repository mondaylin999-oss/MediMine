import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import admin, assessments, assistant, auth, healthcare, knowledge, medicines, users
from app.core.config import get_settings
from app.core.rate_limit import RateLimitMiddleware
from app.db.session import Base, SessionLocal, engine
from app.services import (ensure_demo_conditions, ensure_demo_documents, ensure_demo_medicines,
                          ensure_demo_safety_rules, ensure_symptom_catalog)

log = logging.getLogger("medimind")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    # SQLite (including the no-DB fallback file) may not have its schema yet, so create it on
    # boot. PostgreSQL keeps using Alembic migrations; create_all there is intentionally skipped.
    if engine.url.drivername.startswith("sqlite"):
        import app.models  # noqa: F401  registers tables before create_all
        Base.metadata.create_all(engine)
    # The symptom catalog is dictionary data bundled with the code and the foreign-key target for
    # stored assessment symptoms, so it must exist even where the demo seed is never run.
    try:
        with SessionLocal() as db:
            added = ensure_symptom_catalog(db)
            conditions = ensure_demo_conditions(db)
            rules = ensure_demo_safety_rules(db)
            medicines = ensure_demo_medicines(db)
            documents = ensure_demo_documents(db)
        if added:
            log.info("Symptom catalog bootstrap: inserted %s entries", added)
        if conditions:
            log.info("Demo content bootstrap: inserted %s draft conditions", conditions)
        if rules:
            log.info("Demo content bootstrap: inserted %s draft safety rules", rules)
        if medicines:
            log.info("Demo content bootstrap: inserted %s draft medicines", medicines)
        if documents:
            log.info("Demo content bootstrap: inserted %s draft knowledge-base documents", documents)
    except Exception:
        log.exception("Symptom catalog bootstrap failed")
    yield


def create_app() -> FastAPI:
    s = get_settings()
    s.validate_for_production()
    app = FastAPI(title="MediMind API", version="0.1.0", lifespan=lifespan,
                  description="Healthcare information and preliminary assessment API. Not a diagnostic device. "
                              "Clinical content is unreviewed unless marked approved.")
    app.add_middleware(CORSMiddleware, allow_origins=s.cors_origin_list, allow_credentials=False,
                       allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
                       allow_headers=["Authorization", "Content-Type", "X-Assessment-Token"])
    app.add_middleware(RateLimitMiddleware, per_minute=s.rate_limit_per_minute)

    @app.middleware("http")
    async def security_and_logging(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        response.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
                                 "Referrer-Policy": "no-referrer", "Cache-Control": "no-store"})
        # Log method, route and status only — never bodies, query strings or health data.
        log.info("%s %s %s %.0fms", request.method, request.url.path, response.status_code, (time.perf_counter() - start) * 1000)
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_handler(_, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": "Invalid request", "errors": [
            {"loc": e.get("loc"), "msg": e.get("msg")} for e in exc.errors()]})

    @app.exception_handler(Exception)
    async def unhandled(_, exc: Exception):
        log.exception("Unhandled error: %s", type(exc).__name__)
        return JSONResponse(status_code=500, content={"detail": "Something went wrong. Please try again."})

    for r in (auth, assessments, knowledge, medicines, healthcare, users, assistant, admin):
        app.include_router(r.router, prefix="/api/v1")

    @app.get("/health")
    def health():
        from app.ai.provider import get_provider
        p = get_provider()
        return {"status": "ok", "env": s.app_env, "llm_provider": p.name, "llm_live": p.is_live,
                "maps_provider": s.maps_provider, "unreviewed_content_allowed": s.allow_unreviewed_content}

    return app


app = create_app()
