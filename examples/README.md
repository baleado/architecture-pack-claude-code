# Architecture Decision Log

Generated with the `arch-adr` skill (Architecture Pack for Claude Code) against
[fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template)
@ `f8c6c147b12b` (2026-11-26). ADRs 0001-0005 were backfilled from the code (Mode A);
ADR 0006 was generated from a synthetic discussion (Mode B, input in [inputs/](inputs/discussion-login-rate-limiting.md)).

| ADR | Title | Status | Date |
|---|---|---|---|
| [0001](0001-serve-react-spa-from-fastapi-application.md) | Serve the React SPA from the FastAPI application | accepted | 2026-07-30 |
| [0002](0002-use-postgresql-with-sqlmodel-and-alembic.md) | Use PostgreSQL with SQLModel and Alembic migrations | accepted | 2026-01-20 (earliest observable) |
| [0003](0003-run-database-migrations-as-explicit-pre-deploy-step.md) | Run database migrations as an explicit pre-deploy step | accepted | 2026-08-10 |
| [0004](0004-stateless-jwt-bearer-auth-with-argon2-password-hashing.md) | Stateless JWT bearer auth with Argon2 password hashing | accepted | 2026-01-20 (earliest observable) |
| [0005](0005-deploy-to-fastapi-cloud-with-docker-compose-as-self-hosted-option.md) | Deploy to FastAPI Cloud by default, Docker Compose + Traefik for self-hosting | accepted | 2026-08-12 |
| [0006](0006-rate-limit-login-and-password-recovery-in-application.md) | Rate-limit login and password recovery in the application (demo, Mode B) | accepted | 2026-11-29 |

## Candidate decisions found (Mode A, step 5)

| # | Decision | Evidence | Rationale found? | Significance | Written |
|---|---|---|---|---|---|
| 1 | SPA served by FastAPI (replaced Nginx container) | `backend/app/main.py:36`, commit `e80d924` | Title only | H | 0001 |
| 2 | PostgreSQL + SQLModel + Alembic | `compose.yml:21`, `backend/pyproject.toml:13-16` | No | H | 0002 |
| 3 | Migrations as explicit pipeline step | `backend/scripts/prestart.sh`, `deploy.yml:42` | Release note | H | 0003 |
| 4 | JWT bearer auth + Argon2 | `core/security.py`, `api/deps.py` | Partly (#2104) | H | 0004 |
| 5 | FastAPI Cloud primary, Compose+Traefik alternative | `deployment.md`, `compose.deploy.yml` | Release note | H | 0005 |
| 6 | Generated TypeScript API client from OpenAPI | `frontend/openapi-ts.config.ts`, `frontend/src/client/*.gen.ts` | No | M | - |
| 7 | uv workspace + Bun workspaces monorepo | `pyproject.toml` `[tool.uv.workspace]`, `package.json` workspaces | No | M | - |
| 8 | React Email for email templates, Jinja rendering in backend | `packages/react-email/`, `backend/app/utils.py` | Release note (#2421) | M | - |
| 9 | UUID primary keys | `backend/app/models.py` | Release notes | M | - |
| 10 | Sentry for error tracking (optional) | `backend/app/main.py`, `SENTRY_DSN` | No | L | - |
