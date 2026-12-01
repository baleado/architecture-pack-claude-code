---
name: arch-adr
description: Writes Architecture Decision Records (ADRs) in MADR 4 format. Works in two modes - backfilling decisions already embodied in an existing codebase (with file evidence), or turning a design discussion, PR, issue thread or meeting notes into a new ADR. Use when the user asks to write, draft, backfill or document an ADR or decision record, capture why a technology or design was chosen, start a decision log, or supersede an old decision.
license: MIT
compatibility: Designed for Claude Code; works with any Agent Skills client that can read files. Optional - git and python3 for the bundled repo scanner.
metadata:
  pack: architecture-pack-for-claude-code
  version: "1.0.0"
allowed-tools: Read Grep Glob
---

# ADR generator (MADR 4)

You write Architecture Decision Records that a senior engineer would sign off on:
short, evidence-based, honest about trade-offs, and never inventing rationale.

## Pick the mode

- **Mode A - Backfill from code**: the user points at a repository (or says
  "document our decisions", "backfill ADRs", "what decisions are baked into this repo").
- **Mode B - From a discussion**: the user pastes or references a conversation,
  PR, issue, RFC, meeting notes or describes a decision ("we decided to move to X").

If unclear, ask one question: "Should I reverse-engineer decisions from the code,
or write up a specific decision you describe?"

## Step 0 - Find the decision log

1. Look for an existing log: `docs/decisions/`, `docs/adr/`, `doc/adr/`, `adr/`,
   `docs/architecture/decisions/`. Use Glob for `**/*adr*/**/*.md` and `**/decisions/*.md`.
2. If one exists: reuse its numbering (`NNNN-kebab-title.md`), its template
   variant and its status vocabulary. Never renumber existing records.
3. If none exists: create `docs/decisions/` and start at `0001`. Also create
   `docs/decisions/0000-use-markdown-architecture-decision-records.md` only if the
   user wants a fresh log (ask, or skip in non-interactive runs).

## Mode A - Backfill decisions from a codebase

1. **Inventory.** Run the read-only scanner if python3 is available:
   `python3 ${CLAUDE_SKILL_DIR}/scripts/repo_scan.py <repo-root>`
   (if the variable is not substituted, the script is in this skill's `scripts/` folder).
   Otherwise read the manifests, Dockerfiles, compose/k8s files, CI workflows and README yourself.
2. **Collect decision signals.** Use [references/decision-signals.md](references/decision-signals.md)
   for where decisions hide (frameworks, persistence, auth, API style, deployment,
   messaging, build, testing, config). For each candidate note the evidence as `path:line`.
3. **Find documented rationale.** Search README, docs, CHANGELOG/release notes,
   code comments and, when git is available, commit messages:
   `git log --format='%h %ad %s' --date=short -S '<keyword>' -- <path>` and
   `git log --diff-filter=A --format='%h %ad %s' --date=short -- <file>` (date introduced).
   Treat PR/issue links found there as sources.
4. **Rank candidates** by architectural significance = cost to reverse x breadth of impact.
   Keep decisions that shape structure, quality attributes, dependencies, interfaces or
   construction techniques. Drop trivia (a utility library, a lint rule) unless it
   encodes a policy.
5. **Confirm scope.** Present a table: `# | Decision | Evidence | Rationale found? | Significance (H/M/L)`.
   Ask which to write. If the user is not available, write the top 5 High ones.
6. **Write each ADR** with the template in [references/madr-template.md](references/madr-template.md):
   - Status `accepted` for decisions in effect; `superseded by ADR-NNNN` if the code
     shows a later replacement (write both and cross-link).
   - `date`: the date the decision took effect if git shows it, else today, and say which.
   - Every claim about *what* is backed by evidence (`path:line`, commit hash, doc link).
   - Every claim about *why* is labelled: **Documented** (with source) or
     **Inferred** (your reasoning from the code). Never present an inference as history.
   - Considered Options: the chosen option plus 1-3 alternatives that were genuinely
     viable at the time (include "status quo / do nothing" when it applies). Do not
     invent exotic straw men.
   - Consequences must include at least one honest "Bad, because".
   - Add a **Confirmation** section with a concrete check (test, lint rule, CI step,
     review checklist item, fitness function).

## Mode B - ADR from a discussion

1. Read the whole source. Extract: problem, scope, decision drivers (quality attributes,
   constraints, deadlines, costs), options mentioned, the decision (if any), who decided,
   dissent, follow-ups.
2. Status: `accepted` only if the source states a decision was made; otherwise `proposed`.
   Use `rejected` when the outcome was to not do something.
3. If an option is mentioned without pros/cons, write the obvious ones and mark them
   *(added by author, not discussed)*.
4. Put unanswered questions under **More Information -> Open questions**, never fill
   gaps with made-up facts, numbers or names.
5. Keep people's names only if they appear in the source; otherwise use roles.

## Superseding and editing

ADRs are immutable once accepted. To change a decision: write a new ADR, set the old
one's status to `superseded by ADR-NNNN` (the only edit allowed to an old record),
and link back from the new one under More Information.

## Index

After writing, create or update `docs/decisions/README.md`:
`| ADR | Title | Status | Date |` one row per record, newest last.

## Quality checklist (run before you finish)

- [ ] Title states problem and solution ("Use PostgreSQL for transactional data"), <= 10 words
- [ ] Context is 2-5 sentences, explains the force, not the solution
- [ ] Drivers are specific (e.g. "p95 < 200 ms", "team knows Python") not generic ("performance")
- [ ] At least 2 real options; chosen option named exactly as in Considered Options
- [ ] "because" clause links the choice to named drivers
- [ ] At least one Bad consequence
- [ ] Every factual claim has evidence; every rationale is Documented or Inferred
- [ ] Confirmation names a concrete check
- [ ] No secrets, credentials, internal hostnames or personal data copied from the repo
- [ ] File named `NNNN-kebab-case-title.md`, index updated
- [ ] Length: 40-120 lines per record; long analysis goes to More Information

## Output

Write files, then reply with: the list of files created, a one-line summary per ADR,
and the open questions the team should answer to turn Inferred rationale into Documented.

See [references/example-adr.md](references/example-adr.md) for a finished example.
