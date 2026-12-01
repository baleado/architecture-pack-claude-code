---
status: accepted
date: 2026-01-20
decision-makers: [project maintainers]
---

# Stateless JWT bearer authentication with Argon2 password hashing

## Context and Problem Statement

The API needs to authenticate SPA users and protect admin operations. The template must be
simple to deploy (no extra session store) and secure by default for password storage.
Which authentication mechanism and password hashing scheme should it use?

## Decision Drivers

* No additional infrastructure (no Redis/session DB) for a starter template
* Works with FastAPI's OAuth2 password flow and the interactive `/docs` UI
* Modern password hashing, with a migration path for older hashes
* Simple for an SPA to call (bearer header)

## Considered Options

* OAuth2 password flow issuing HS256-signed JWT access tokens; Argon2 (pwdlib) with bcrypt fallback
* Server-side sessions with httpOnly cookies
* External identity provider (OIDC, e.g. Auth0/Keycloak)

## Decision Outcome

Chosen option: "OAuth2 password flow with HS256 JWT; Argon2 via pwdlib", because it needs no
extra infrastructure, integrates with FastAPI's security utilities and `/docs`, and uses a
current password hashing algorithm.
Rationale source: hashing part **Documented** - release note "Use pwdlib with Argon2 by
default, adding logic (and tests) to autoupdate old passwords using Bcrypt" (#2104); token
design **Inferred** from code.

### Consequences

* Good, because no session store is needed; any worker can validate a token (`backend/app/api/deps.py:30-45`)
* Good, because old bcrypt hashes are transparently upgraded on login (`crud.authenticate` -> `security.verify_password` -> pwdlib `verify_and_update`; tested in `test_login.py:129`)
* Good, because timing-attack mitigation exists for unknown users (`DUMMY_HASH` in `crud.py`)
* Bad, because tokens cannot be revoked before expiry, and expiry is 8 days (`backend/app/core/config.py:25`)
* Bad, because the SPA stores the token in `localStorage` (`frontend/src/hooks/useAuth.ts:45`), readable by any injected script (XSS impact)
* Bad, because password-reset tokens are signed with the same key and algorithm as access tokens and carry no purpose/audience claim (`backend/app/utils.py`, `generate_password_reset_token`)

### Confirmation

`backend/tests/api/routes/test_login.py` covers login, token use, password recovery/reset and the bcrypt-to-Argon2 upgrade (`:16-165`).
A test asserting that a reset token is rejected by protected endpoints would confirm purpose
separation (not present).

## More Information

* Evidence: `backend/app/core/security.py:13-14,19,25`, `backend/app/api/deps.py:16`, `backend/pyproject.toml:19-20`
* Related: TD findings on token lifetime/storage in the tech-debt assessment sample
* Open questions: Is the 8-day lifetime a deliberate UX trade-off? Should projects built on the template switch to short-lived access + refresh tokens or httpOnly cookies?
* Revisit when: the product needs logout-everywhere, compliance-driven session limits, or SSO
