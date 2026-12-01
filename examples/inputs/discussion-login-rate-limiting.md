# Synthetic input for the Mode B demo (not from the real project)

> This conversation was written for the Architecture Pack sample to demonstrate turning a
> discussion into an ADR. It is NOT a real discussion from the full-stack-fastapi-template
> maintainers. Names are roles.

**Backend dev:** Security review flagged that `/login/access-token` and `/password-recovery/{email}` have no rate limiting. Someone could brute-force passwords or spam reset emails.

**Tech lead:** Options I see: slowapi in the app, rate limit at Traefik with the RateLimit middleware, or put Cloudflare in front.

**Ops:** Traefik middleware is per-instance and keyed by IP, fine for the Compose deploy, but on FastAPI Cloud we don't control a Traefik layer.

**Backend dev:** slowapi works in both, but with 4 workers the in-memory store is per worker. We'd need Redis to share counters, which is a new container.

**Tech lead:** I don't want Redis just for this right now. Per-worker limits still cut brute force by a lot. Let's do slowapi with in-memory storage, 5/minute per IP on login and 3/hour per email on password recovery, and revisit if we add Redis for something else.

**Ops:** Also add a lockout notification later? Not now.

**Tech lead:** Agreed, not now. Can someone check whether slowapi plays well with the OAuth2 form dependency?
