# arch-adr: Architecture Decision Records for Claude Code

A free [Claude Code](https://code.claude.com) skill that writes **Architecture Decision Records
(ADRs) in [MADR 4](https://adr.github.io/madr/) format**, in two modes:

- **Backfill from code:** finds the decisions already baked into a repository (framework,
  database, auth, deployment, ...), ranks them by how expensive they would be to reverse, and
  writes ADRs that cite the files (`path:line`) and commits they come from.
- **From a discussion:** turns a PR thread, issue, RFC or meeting notes into a proposed or
  accepted ADR, keeping open questions open instead of inventing answers.

What makes it different from "ask the AI for an ADR":

- **Evidence or a label.** Every *why* is marked **Documented** (with source) or **Inferred**.
  No made-up history.
- **Honest trade-offs.** At least one "Bad, because" per decision, real alternatives only.
- **Confirmation section.** Each ADR says how you check the decision is still followed.
- **Plays well with your log.** Reuses your numbering and folder, never renumbers, supersedes
  instead of editing, keeps an index.
- **Read-only scanner** (`scripts/repo_scan.py`, Python standard library only) for a fast inventory. It never prints secret values.

## Install

**Option 1: plugin (recommended).** In Claude Code:
```
/plugin marketplace add planchest-dev/architecture-pack-claude-code
/plugin install arch-adr@arch-skills
```

**Option 2: copy the skill.** Copy `plugins/arch-adr/skills/arch-adr/` to
`~/.claude/skills/arch-adr/` (all your projects) or `<repo>/.claude/skills/arch-adr/` (one
project, shareable via git).

Start a new session, then type `/arch-adr` or just ask: *"Backfill ADRs for the main
architecture decisions in this repo."*

## Example output

Generated against [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template)
(MIT) @ `f8c6c147b12b`. Full files are in [`examples/`](examples/README.md).

| ADR | Mode |
|---|---|
| [0001 Serve the React SPA from the FastAPI application](examples/0001-serve-react-spa-from-fastapi-application.md) | backfilled |
| [0002 Use PostgreSQL with SQLModel and Alembic migrations](examples/0002-use-postgresql-with-sqlmodel-and-alembic.md) | backfilled |
| [0003 Run database migrations as an explicit pre-deploy step](examples/0003-run-database-migrations-as-explicit-pre-deploy-step.md) | backfilled |
| [0004 Stateless JWT bearer auth with Argon2 password hashing](examples/0004-stateless-jwt-bearer-auth-with-argon2-password-hashing.md) | backfilled |
| [0005 Deploy to FastAPI Cloud, Docker Compose for self-hosting](examples/0005-deploy-to-fastapi-cloud-with-docker-compose-as-self-hosted-option.md) | backfilled |
| [0006 Rate-limit login and password recovery](examples/0006-rate-limit-login-and-password-recovery-in-application.md) | from a (synthetic) discussion |

Excerpt from ADR-0001:

> Chosen option: "Build the SPA into the backend image and serve it from FastAPI", because it
> produces a single artefact and a same-origin deployment...
> Rationale source: **Inferred** - the commit `e80d924` records the change but no written
> rationale was found.
>
> * Bad, because any frontend change rebuilds and redeploys the API image

*How the examples were made:* an AI agent followed the SKILL.md step by step against the
cloned repo (scanner + git), then every file/line reference was checked by hand. Your wording
will differ; the method is the same.

## Want the rest of the architecture toolkit?

`arch-adr` is one of five skills in the **Architecture Pack for Claude Code**:

- **arch-c4**: C4 context/container/component diagrams in Mermaid, with evidence for every box and arrow
- **arch-tech-debt**: a scored tech-debt and legacy assessment with a Now/Next/Later roadmap
- **arch-arc42**: all 12 arc42 sections filled from your repo, tagged evidence/inferred/question
- **arch-onboarding**: a verified CLAUDE.md plus an ARCHITECTURE.md for new developers

Full samples, PDF guide, early-access price: **https://planchest.gumroad.com/l/architecture-pack**

Published by **Planchest**.

## Licence

MIT (see [LICENSE](LICENSE)). Example ADRs describe an MIT-licensed third-party project and
are not endorsed by it.
