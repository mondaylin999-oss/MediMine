# Security and privacy

## Implemented
| Control | Where |
|---|---|
| Password hashing (scrypt, per-user salt, constant-time compare) | `core/security.py` |
| Short-lived JWT (HS256), production refuses weak secret | `core/config.py` |
| RBAC enforced server-side (`user`, `reviewer`, `admin`); self-approval blocked | `api/deps.py`, `api/v1/admin.py` |
| Anonymous assessments protected by a random token stored as SHA-256 hash; 404 on mismatch (no existence leak) | `api/deps.py` |
| Input validation (Pydantic, length limits, enums) | all routers |
| Rate limiting (per-IP, in-process) | `core/rate_limit.py` |
| CORS allow-list, security headers, `Cache-Control: no-store` | `main.py`, `next.config.mjs` |
| Request logs contain method, path, status, latency only — no bodies, queries or health data | `main.py` |
| Audit log of security-relevant actions, PHI-free | `audit()` |
| Consent ledger (history storage, AI processing, location) | `user_consents` |
| History off by default; anonymous data expires in 24 h; retention purge job | `assessments.expires_at`, `tasks/purge.py` |
| Data export and hard account deletion | `/me/export`, `DELETE /me` |
| No health data to external AI without config flag + per-assessment consent | `assessments._ingest_text` |
| Prompt-injection defences: data delimiting, schema validation, code whitelist, safety on raw text, LLM can't change safety | `ai/` |
| Location used only for the query; not stored or logged | `healthcare.py` |
| No secrets in code; `.env.example` only | repo |

## Required for production
- TLS everywhere (Vercel/Render provide HTTPS); HSTS at the edge.
- Managed PostgreSQL with encryption at rest, automated backups and point-in-time recovery; test restores.
- Move frontend auth to httpOnly secure cookies or Supabase Auth (current: token in sessionStorage — XSS-exposed). If cookies
  are used, add CSRF protection.
- Shared rate limiter (Redis) and WAF.
- Secrets in the host's secret manager; rotate `JWT_SECRET`.
- PostgreSQL Row-Level Security on health tables as defence in depth.
- Review the AI provider's data-processing terms (retention, training use, region) before enabling `SEND_HEALTH_DATA_TO_LLM`.
- DPIA and legal review for each jurisdiction (health data laws, medical-device rules). Myanmar and any other target
  markets must be assessed specifically.
- Penetration test; dependency scanning in CI.
