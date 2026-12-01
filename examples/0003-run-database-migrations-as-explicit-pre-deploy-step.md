---
status: accepted
date: 2026-08-10
decision-makers: [project maintainers]
---

# Run database migrations as an explicit pre-deploy step

## Context and Problem Statement

Migrations (`alembic upgrade head`) and initial data (first superuser) must run before the
application serves traffic. Earlier versions ran this "prestart" logic in a dedicated
container (release notes: "Refactor prestart (migrations), move that to its own container",
#1350). With a single application artefact and PaaS deployment (ADR-0005), where should
database preparation run?

## Decision Drivers

* The app must never start against an un-migrated schema
* Multiple workers/replicas must not race to run migrations (`fastapi run --workers 4`)
* Works the same for FastAPI Cloud, Docker Compose and CI
* Simple mental model: one script, called explicitly

## Considered Options

* Explicit step `scripts/prestart.sh` run by CI/deploy jobs before the app starts
* Separate "prestart" container in Docker Compose (previous approach)
* Run migrations automatically on application startup

## Decision Outcome

Chosen option: "Explicit step `scripts/prestart.sh` run by CI/deploy jobs", because it runs
once per deploy (no worker races) and works identically in every environment.
Rationale source: **Documented** (title only) - release note "Run database setup explicitly
before startup, no need for prestart" (#2426, commit `9d54108`); the detailed reasoning is
**Inferred**.

### Consequences

* Good, because every pipeline calls the same script: `.github/workflows/deploy.yml:42`, `.github/workflows/deploy-docker-compose.yml:39`, `.github/workflows/test-backend.yml:31`
* Good, because no migration race between the 4 Uvicorn workers in the container
* Bad, because the database must be reachable from GitHub-hosted runners for FastAPI Cloud deploys (`deployment.md`), which may conflict with private networking policies
* Bad, because a manual deploy that skips the step can start the app on an old schema; nothing in the app checks the schema version at startup

### Confirmation

Deploy workflows fail before `fastapi deploy` if `prestart.sh` fails. A startup check that
compares the Alembic head with the database revision would make this enforceable (not present).

## More Information

* Evidence: `backend/scripts/prestart.sh:7,10`, workflows listed above, `release-notes.md` (#2426, #1350)
* Supersedes (informally): the separate prestart container approach from #1350 (no earlier ADR exists)
* Open questions: Should the app refuse to start if the DB revision is behind? How are long-running migrations handled?
