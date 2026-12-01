# Example (abridged) - backfilled ADR

```markdown
---
status: accepted
date: 2024-03-02
decision-makers: [backend lead]
---

# Use PostgreSQL with migration-managed schema

## Context and Problem Statement

The service stores users and orders that need transactional consistency and
relational queries. The schema must evolve safely across environments.

## Decision Drivers

* ACID transactions across users and orders
* Schema changes must be versioned and repeatable in CI and production
* Team already operates PostgreSQL elsewhere

## Considered Options

* PostgreSQL + migration tool
* MySQL + migration tool
* Document database (MongoDB)

## Decision Outcome

Chosen option: "PostgreSQL + migration tool", because it meets the transactional and
schema-versioning drivers and matches existing operational skills.
Rationale source: **Inferred** (from `docker-compose.yml:12`, `migrations/` and the
driver in `pyproject.toml:18`; no written rationale found).

### Consequences

* Good, because schema history is reviewable and reproducible (`migrations/versions/`)
* Bad, because every model change needs a migration and a deploy-time step
* Bad, because local development requires a running PostgreSQL container

### Confirmation

CI runs `migrate upgrade head` against a fresh database before tests.

## More Information

* Evidence: `docker-compose.yml:12`, `pyproject.toml:18`, `migrations/env.py`
* Open questions: was a managed DB (RDS/Cloud SQL) considered for production?
```
