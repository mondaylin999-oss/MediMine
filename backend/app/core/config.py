import json
from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    database_url: str = "sqlite:///./medimind_dev.db"
    jwt_secret: str = "change-me-in-every-environment"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    cors_origins: str = "http://localhost:3000"

    llm_provider: str = "local"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 2
    llm_daily_request_budget: int = 1000
    send_health_data_to_llm: bool = False

    allow_unreviewed_content: bool = True

    maps_provider: str = "none"
    overpass_url: str = "https://overpass-api.de/api/interpreter"

    rate_limit_per_minute: int = 60
    anonymous_assessment_retention_hours: int = 24
    assessment_retention_days: int = 365

    emergency_contacts: str = "[]"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def emergency_contact_list(self) -> list[dict]:
        try:
            data = json.loads(self.emergency_contacts or "[]")
            return [c for c in data if isinstance(c, dict) and c.get("number")]
        except json.JSONDecodeError:
            return []

    @field_validator("llm_provider")
    @classmethod
    def _provider(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in {"local", "openai"}:
            raise ValueError("LLM_PROVIDER must be 'local' or 'openai'")
        return v

    def validate_for_production(self) -> None:
        if not self.is_production:
            return
        problems = []
        if self.jwt_secret.startswith("change-me") or len(self.jwt_secret) < 32:
            problems.append("JWT_SECRET must be a strong secret in production")
        if self.allow_unreviewed_content:
            problems.append("ALLOW_UNREVIEWED_CONTENT must be false in production")
        if self.database_url.startswith("sqlite"):
            problems.append("Use PostgreSQL in production")
        if problems:
            raise RuntimeError("Unsafe production configuration: " + "; ".join(problems))


@lru_cache
def get_settings() -> Settings:
    return Settings()
