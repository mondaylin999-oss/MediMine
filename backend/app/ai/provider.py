"""LLM provider adapter. Business logic depends only on LLMProvider, never on a vendor SDK."""
import json
import threading
import time
from abc import ABC, abstractmethod
from datetime import date

import httpx

from app.core.config import Settings, get_settings


class LLMUnavailable(Exception):
    pass


class LLMProvider(ABC):
    name: str = "base"
    is_live: bool = False

    @abstractmethod
    def complete_json(self, system: str, user: str) -> dict: ...

    @abstractmethod
    def complete_text(self, system: str, user: str) -> str: ...


class LocalFallbackProvider(LLMProvider):
    """NOT an LLM. Clearly-labelled development fallback used when no provider is configured.
    Extraction uses the deterministic lexicon; text generation is refused so callers fall back
    to extractive (quoted-source) answers."""
    name = "local_fallback"
    is_live = False

    def complete_json(self, system: str, user: str) -> dict:
        raise LLMUnavailable("No LLM provider configured (LLM_PROVIDER=local).")

    def complete_text(self, system: str, user: str) -> str:
        raise LLMUnavailable("No LLM provider configured (LLM_PROVIDER=local).")


class _Budget:
    def __init__(self, limit: int):
        self.limit, self.day, self.count, self.lock = limit, date.today(), 0, threading.Lock()

    def take(self):
        with self.lock:
            if date.today() != self.day:
                self.day, self.count = date.today(), 0
            if self.count >= self.limit:
                raise LLMUnavailable("Daily LLM request budget reached.")
            self.count += 1


class OpenAIProvider(LLMProvider):
    name = "openai"
    is_live = True

    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise LLMUnavailable("OPENAI_API_KEY is not set")
        self.s = settings
        self.budget = _Budget(settings.llm_daily_request_budget)
        self.client = httpx.Client(base_url=settings.openai_base_url, timeout=settings.llm_timeout_seconds,
                                   headers={"Authorization": f"Bearer {settings.openai_api_key}"})

    def _chat(self, system: str, user: str, json_mode: bool) -> str:
        self.budget.take()
        body = {"model": self.s.openai_model, "temperature": 0,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        last = None
        for attempt in range(self.s.llm_max_retries + 1):
            try:
                r = self.client.post("/chat/completions", json=body)
                if r.status_code in (429, 500, 502, 503, 504):
                    raise httpx.HTTPStatusError("retryable", request=r.request, response=r)
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"]
            except (httpx.HTTPError, KeyError, ValueError) as e:
                last = e
                time.sleep(min(2 ** attempt * 0.5, 4))
        raise LLMUnavailable(f"LLM request failed: {type(last).__name__}")

    def complete_json(self, system: str, user: str) -> dict:
        return json.loads(self._chat(system, user, json_mode=True))

    def complete_text(self, system: str, user: str) -> str:
        return self._chat(system, user, json_mode=False)


_provider: LLMProvider | None = None


def get_provider() -> LLMProvider:
    global _provider
    if _provider is None:
        s = get_settings()
        try:
            _provider = OpenAIProvider(s) if s.llm_provider == "openai" else LocalFallbackProvider()
        except LLMUnavailable:
            _provider = LocalFallbackProvider()
    return _provider


def set_provider(p: LLMProvider | None) -> None:
    global _provider
    _provider = p
