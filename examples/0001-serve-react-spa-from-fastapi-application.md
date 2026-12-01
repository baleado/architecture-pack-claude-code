---
status: accepted
date: 2026-07-30
decision-makers: [project maintainers]
---

# Serve the React SPA from the FastAPI application

## Context and Problem Statement

The project ships a React single-page application and a FastAPI JSON API. Previously the
SPA had its own container (`frontend/Dockerfile`, Nginx with `frontend/nginx.conf`), which
meant two images, two routes in the reverse proxy and cross-origin calls between them.
How should the SPA be built and served so that deployment, including to a single-app
PaaS, stays simple?

## Decision Drivers

* One deployable artefact, so the app also fits single-application hosting (see ADR-0005)
* Fewer moving parts in Docker Compose and the reverse proxy
* Same-origin API calls (no CORS setup needed in production)
* Keep the Vite/React developer experience unchanged for local work

## Considered Options

* Build the SPA into the backend image and serve it from FastAPI
* Separate Nginx container serving the SPA (previous approach)
* Host the SPA on a CDN / static host, API separately

## Decision Outcome

Chosen option: "Build the SPA into the backend image and serve it from FastAPI", because it
produces a single artefact and a same-origin deployment, which serves the first three drivers.
Rationale source: **Inferred** - the commit `e80d924` ("Serve frontend from FastAPI", #2393)
records the change but no written rationale was found in the commit body or the repo docs.

### Consequences

* Good, because one image contains UI + API (`backend/Dockerfile:1-16` builds the SPA with Bun, `backend/Dockerfile:54` copies it into the Python image)
* Good, because the deployed frontend calls the API on the same origin (`VITE_API_URL: ""` in `.github/workflows/deploy.yml`)
* Bad, because any frontend change rebuilds and redeploys the API image (no independent release cadence)
* Bad, because static assets are served by Python workers instead of a CDN/Nginx; heavy traffic to assets competes with API requests
* Neutral, because local development still uses the Vite dev server (`frontend/vite.config.ts:10` writes builds to `backend/app/frontend`)

### Confirmation

The Docker Compose CI test builds the single backend image, starts it and requests both the
API health check and the root page from the same container (`.github/workflows/test-docker-compose.yml:26,28`); Playwright e2e tests run against `http://backend:8000`
(`compose.override.yml`, `PLAYWRIGHT_BASE_URL`), proving the SPA is served by the backend.

## Pros and Cons of the Options

### Build the SPA into the backend image

* Good, because single artefact, same origin, simpler proxy configuration
* Bad, because frontend and backend release together

### Separate Nginx container

* Good, because Nginx serves static files efficiently and independently
* Bad, because two images, extra proxy routes and CORS between origins

### CDN / static host

* Good, because best static performance and global caching
* Bad, because a second hosting provider and cross-origin configuration

## More Information

* Evidence: `backend/app/main.py:11,36` (`app.frontend("/", directory=FRONTEND_DIR)`), `backend/Dockerfile:1-16,54`, `frontend/vite.config.ts:10`, removed files `frontend/Dockerfile`, `frontend/nginx.conf` in commit `e80d924`
* Related: ADR-0005 (deployment target)
* Open questions: Was a CDN in front of the app considered for production? Is there a size/traffic threshold at which the SPA should be split out again?
* Revisit when: frontend and backend need different release cadences, or static traffic becomes a significant share of backend load
