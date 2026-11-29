# Deployment guide

> Do not deploy publicly until docs/MEDICAL_SAFETY.md "Required before deployment" is complete. A controlled pilot with
> clinician oversight is the first step.

## Backend (Render or any Docker host)
1. Create managed PostgreSQL 15+ with the `vector` extension available.
2. Deploy `backend/` (Dockerfile; `render.yaml` blueprint included). The container runs `alembic upgrade head` on start.
3. Environment:
   - `APP_ENV=production`, `ALLOW_UNREVIEWED_CONTENT=false` (startup fails otherwise)
   - `DATABASE_URL=postgresql+psycopg://…`, `JWT_SECRET` (≥32 random chars), `CORS_ORIGINS=https://your-frontend`
   - optional: `LLM_PROVIDER=openai`, `OPENAI_API_KEY`, `SEND_HEALTH_DATA_TO_LLM`, `MAPS_PROVIDER=osm`, `EMERGENCY_CONTACTS`
4. Create admin and reviewer accounts: `python -m app.tasks.create_admin admin@org admin`, `… reviewer@org reviewer`.
5. Load **reviewed** content through the admin API. Do not run the demo seed in production.
6. Optional: import the bundled RxNorm ingredient names as **draft** rows (idempotent; hidden until approved):
   `python -m app.seed.import_medicines --database-url "$DATABASE_URL"`. For Supabase, use the session-pooler
   connection string; run `alembic upgrade head` first.
7. Schedule `python -m app.tasks.purge` daily (Render cron job).
8. Health check: `/health`.

## Frontend (Vercel)
1. Import `frontend/` as a Next.js project.
2. Set `NEXT_PUBLIC_API_URL=https://<backend>/api/v1`.
3. Build command `npm run build`.

## Operations
- Logging: stdout (PHI-free); ship to your log platform. Add error monitoring that scrubs request bodies.
- Backups: enable automated daily backups + PITR; test restores quarterly.
- Monitoring: uptime on `/health`; alert on 5xx rate and LLM failures; review `audit_logs`.
- Costs: `LLM_DAILY_REQUEST_BUDGET` caps provider usage; check provider availability and pricing for your country.

## Local with Docker
`cp backend/.env.example backend/.env && docker compose up` → frontend :3000, API :8000, PostgreSQL :5432.
