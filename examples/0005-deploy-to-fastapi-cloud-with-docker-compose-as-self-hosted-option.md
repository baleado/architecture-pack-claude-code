---
status: accepted
date: 2026-08-12
decision-makers: [project maintainers]
---

# Deploy to FastAPI Cloud by default, Docker Compose + Traefik for self-hosting

## Context and Problem Statement

Projects generated from the template need a documented path to production. Self-hosting on
a VM with Docker Compose was the historical path; release 0.12.0 added FastAPI Cloud.
What should the default deployment target be, and how is self-hosting supported?

## Decision Drivers

* Shortest path from template to a running HTTPS app
* Managed PostgreSQL without operating a database
* Keep a vendor-neutral, self-hosted option
* Automate deployment from GitHub Actions

## Considered Options

* FastAPI Cloud as primary (GitHub Actions `fastapi deploy`), Docker Compose + Traefik as documented alternative
* Docker Compose + Traefik on a VM only (previous primary path)
* Kubernetes manifests / Helm chart

## Decision Outcome

Chosen option: "FastAPI Cloud as primary, Docker Compose + Traefik as alternative", because it
gives the shortest path to production with a managed database integration while keeping a
self-hosted route documented in `deployment-docker-compose.md`.
Rationale source: **Documented** (what) - release note "Add FastAPI Cloud deployment" (#2438,
0.12.0, 2026-08-12) and `deployment.md`; **Inferred** (why). Note: FastAPI Cloud is built by
the same organisation that maintains the template - a relevant context for readers weighing
vendor neutrality.

### Consequences

* Good, because `deploy.yml` builds the SPA, prepares the DB and runs `uv run fastapi deploy` on every push to `master` (`.github/workflows/deploy.yml:42,51`)
* Good, because Traefik in Compose provides HTTPS via Let's Encrypt for self-hosting (`compose.deploy.yml`)
* Bad, because the primary path couples projects to one PaaS vendor's tooling and secrets (`FASTAPI_CLOUD_TOKEN`)
* Bad, because the self-hosted stack exposes the Adminer DB UI publicly at `adminer.<domain>` (`compose.deploy.yml:41-45`)
* Neutral, because no Kubernetes path is provided; teams needing it must write their own manifests

### Confirmation

`test-docker-compose.yml` exercises the Compose stack in CI; the deploy workflow is skipped
for the template repository itself (`if: github.repository != ...`), so the FastAPI Cloud
path is only exercised in generated projects.

## More Information

* Evidence: `deployment.md`, `deployment-docker-compose.md`, `compose.yml`, `compose.deploy.yml`, `.github/workflows/deploy.yml`, `.github/workflows/deploy-docker-compose.yml`, commits `2d8fb3e` (#2438) and `0137c3f` (#2412)
* Related: ADR-0001 (single artefact), ADR-0003 (DB prep in pipeline)
* Open questions: Should Adminer be excluded from `compose.deploy.yml` or put behind authentication by default?
