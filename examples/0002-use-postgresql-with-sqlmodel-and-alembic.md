---
status: accepted
date: 2026-01-20
decision-makers: [project maintainers]
---

# Use PostgreSQL with SQLModel and Alembic migrations

## Context and Problem Statement

The backend persists users and their items with ownership relationships and must evolve
its schema safely across development, CI and production. Which database, data-access
layer and schema-migration approach should the template standardise on?

## Decision Drivers

* Relational data with foreign keys and cascade rules (`Item.owner_id` -> `User.id`)
* One set of classes for API schemas and table definitions, with type checking
* Versioned, repeatable schema changes that CI and deploy jobs can apply
* Widely available as a managed service (Neon/Supabase are documented in `deployment.md`)

## Considered Options

* PostgreSQL + SQLModel (SQLAlchemy + Pydantic) + Alembic
* PostgreSQL + plain SQLAlchemy models + separate Pydantic schemas + Alembic
* Document database (e.g. MongoDB) with an ODM

## Decision Outcome

Chosen option: "PostgreSQL + SQLModel + Alembic", because it covers the relational and
migration drivers while letting the same model hierarchy serve as both API schema and
table (`backend/app/models.py`: `UserBase` -> `User(table=True)` / `UserPublic`).
Rationale source: **Inferred** - the choice predates the available git history (local
history starts 2026-01-20, so `date` is the earliest observable date, not the decision
date). SQLModel is maintained by the same author as FastAPI, which is a plausible but
undocumented reason.

### Consequences

* Good, because schema changes are versioned in `backend/app/alembic/versions/` (5 revisions) and applied by `backend/scripts/prestart.sh:7`
* Good, because API input/output models and tables share field definitions and validation (`max_length`, `EmailStr`)
* Bad, because SQLModel is pre-1.0 (`sqlmodel>=0.0.46,<1.0.0`, `backend/pyproject.toml:16`), so breaking changes are possible on upgrade
* Bad, because mixing API schemas and tables in one module couples the HTTP contract to the storage model unless subclasses are kept disciplined
* Neutral, because primary keys are UUIDs (`default_factory=uuid.uuid4`), documented in release notes ("UUIDs for database keys")

### Confirmation

`.github/workflows/test-backend.yml:29-34` starts the Compose PostgreSQL container, runs
`scripts/prestart.sh` (migrations to head) and then the test suite, which must keep coverage
at or above 90% (`test-backend.yml:44`).

## More Information

* Evidence: `compose.yml:21` (`postgres:18`), `backend/pyproject.toml:13,15,16`, `backend/app/core/db.py` (`create_engine`, "Tables should be created with Alembic migrations"), `backend/app/models.py`
* Related: ADR-0003 (when migrations run)
* Open questions: Is there a policy for backward-compatible (expand/contract) migrations during rolling deploys?
