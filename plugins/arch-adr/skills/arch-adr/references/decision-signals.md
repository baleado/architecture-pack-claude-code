# Where architecture decisions hide in a codebase

Use this as a search map in Mode A. For each signal, record `path:line` evidence.

| Decision area | Look at | Typical decision to document |
|---|---|---|
| Language & runtime | manifests (`pyproject.toml`, `package.json`, `pom.xml`, `go.mod`, `*.csproj`), `.python-version`, `.nvmrc`, Dockerfile `FROM` | Runtime and minimum version policy |
| Application framework | dependencies, entrypoints (`main.py`, `app.ts`, `Application.java`) | Web/API framework choice |
| Architecture style | top-level layout, number of deployables, shared DB vs DB-per-service | Monolith / modular monolith / microservices / serverless |
| API style & contracts | routers/controllers, OpenAPI/GraphQL/proto files, generated clients | REST vs GraphQL vs gRPC; contract-first vs code-first; client generation |
| Persistence | DB drivers, ORM, migration tool dirs (`alembic/`, `migrations/`, `flyway`) | Database engine, ORM, migration strategy, ID strategy (UUID vs serial) |
| Caching & messaging | redis/kafka/rabbit/sqs clients, compose services | Async integration, queues, cache |
| AuthN / AuthZ | security modules, JWT libs, OAuth/OIDC config, middleware | Token type, storage, session vs stateless, role model |
| Frontend architecture | SPA framework, router, state/query libs, how it is served | SPA vs SSR, how frontend is deployed/served |
| Deployment & runtime topology | Dockerfiles, compose, k8s/Helm, Terraform, PaaS configs, reverse proxy | Container strategy, ingress/proxy, hosting target |
| Configuration & secrets | settings classes, `.env*` (names only), secret managers | 12-factor env config, secret handling, fail-fast validation |
| Observability | logging setup, Sentry/OpenTelemetry/Prometheus deps, health endpoints | Error tracking, metrics, tracing, health checks |
| Build & dependency mgmt | lockfiles, package manager (uv/poetry/pnpm/bun), monorepo/workspaces | Package manager, monorepo layout, dependency update policy (Dependabot/Renovate) |
| Testing strategy | test dirs, frameworks, e2e configs, coverage config, CI gates | Test pyramid, e2e tool, coverage policy |
| Code quality gates | linters/formatters/type checkers, pre-commit, CI | Static analysis policy |
| Email/notifications | SMTP/email providers, template engines | Provider abstraction, template technology |

## Signals that a decision was *changed* (candidates for superseded ADRs)

- Release notes / CHANGELOG lines like "migrate", "replace", "remove", "switch", "move to"
- Removed directories or services in `git log --diff-filter=D --name-only`
- Two libraries for the same concern (e.g. old + new HTTP client) - migration in progress

## Significance heuristic

High: changing it touches many modules or data, needs migration, or changes a quality
attribute (security, availability, cost). Medium: one container affected. Low: local and
cheap to reverse - usually not worth an ADR.
