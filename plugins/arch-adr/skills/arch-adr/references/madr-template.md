# MADR 4 template (adapted)

Based on MADR 4.0 (https://adr.github.io/madr/, dual-licensed MIT/CC0). Remove optional
sections that would be empty rather than writing filler.

```markdown
---
status: accepted            # proposed | accepted | rejected | deprecated | superseded by ADR-NNNN
date: YYYY-MM-DD            # when the decision took effect / was last updated
decision-makers: [roles or names from the source]
consulted: []               # optional
informed: []                # optional
---

# {Short title: problem + chosen solution}

## Context and Problem Statement

{2-5 sentences. What forces made a decision necessary? What is in scope
(which containers/components)? Phrase the problem as a question if useful.}

## Decision Drivers

* {specific quality attribute, constraint, cost, skill, deadline}
* {...}

## Considered Options

* {Option 1 - the chosen one}
* {Option 2}
* {Option 3 / status quo}

## Decision Outcome

Chosen option: "{Option 1}", because {link to the drivers it satisfies best}.
Rationale source: **Documented** ({link/commit/doc}) | **Inferred** (from {evidence}).

### Consequences

* Good, because {...}
* Bad, because {...}
* Neutral, because {...}   <!-- optional -->

### Confirmation

{How compliance is checked: test, CI job, lint/architecture rule, review checklist.}

## Pros and Cons of the Options

### {Option 1}

* Good, because {...}
* Bad, because {...}

### {Option 2}

* Good, because {...}
* Bad, because {...}

## More Information

* Evidence: `path/to/file:line`, commit `abc1234`, {links}
* Related: ADR-NNNN
* Open questions: {what only the team can answer}
* Revisit when: {trigger, e.g. "> 1M rows/day" or "team grows past 3 squads"}
```
