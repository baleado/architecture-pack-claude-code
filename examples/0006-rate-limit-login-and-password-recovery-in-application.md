---
status: accepted
date: 2026-11-29
decision-makers: [tech lead]
consulted: [backend developer, operations]
---

# Rate-limit login and password recovery in the application with slowapi

> Sample generated in **Mode B** from the synthetic discussion in
> `inputs/discussion-login-rate-limiting.md` (not a real project decision).

## Context and Problem Statement

A security review found no rate limiting on `POST /api/v1/login/access-token` and
`POST /api/v1/password-recovery/{email}`. This allows password brute-forcing and abuse of
the password-reset email. The app is deployed both on FastAPI Cloud (no controllable proxy
layer) and with Docker Compose behind Traefik. Where should rate limiting be enforced?

## Decision Drivers

* Must work on both deployment targets (FastAPI Cloud and Docker Compose)
* No new infrastructure right now (explicitly: no Redis only for this)
* Reduce brute-force and email-abuse risk quickly
* Keep compatibility with the OAuth2 password form dependency

## Considered Options

* slowapi in the application with in-memory storage
* Traefik RateLimit middleware
* CDN/WAF in front (e.g. Cloudflare)
* slowapi with a shared Redis store *(added by author: implied by the Redis discussion)*

## Decision Outcome

Chosen option: "slowapi in the application with in-memory storage", because it is the only
option discussed that works on both deployment targets without new infrastructure.
Limits agreed: **5 requests/minute per IP** on login and **3 requests/hour per email** on
password recovery.

### Consequences

* Good, because it works on FastAPI Cloud and Compose alike
* Good, because no new container or managed service is required
* Bad, because counters are per worker process (4 workers per container), so the effective limit is up to 4x higher per instance, and resets on restart
* Bad, because per-IP limits can affect users behind shared NAT/proxies
* Neutral, because moving to a Redis store later is a configuration change in slowapi

### Confirmation

Add API tests that send 6 login requests within a minute and expect HTTP 429 on the sixth
(per worker in the test client), and 4 recovery requests for one email expecting 429.

## Pros and Cons of the Options

### slowapi, in-memory

* Good, because portable across both targets and no new infra
* Bad, because limits are per worker and not shared

### Traefik RateLimit middleware

* Good, because enforced before the app, no code change
* Bad, because not available on FastAPI Cloud (per Ops); per-instance

### CDN/WAF

* Good, because stops abuse at the edge with global counters
* Bad, because new vendor and DNS changes *(added by author, not discussed)*

### slowapi with Redis

* Good, because shared, accurate counters across workers and instances
* Bad, because adds a Redis container/service, rejected for now by the tech lead

## More Information

* Source: `inputs/discussion-login-rate-limiting.md`
* Follow-ups: lockout notification to account owner - explicitly deferred
* Open questions:
  * Does slowapi work with the `OAuth2PasswordRequestForm` dependency on the login route? (raised by tech lead, unanswered)
  * How is the client IP obtained behind Traefik/FastAPI Cloud (trusted `X-Forwarded-For`)? *(added by author)*
* Revisit when: Redis (or another shared store) is introduced for another purpose
