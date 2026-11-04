---
name: codebase-research
description: Investigate a local code tree with verifiable evidence and a provenance log. Use for architecture/flow mapping, behavior and contracts, history and decisions, or quality/risk questions that need more than a quick lookup. Produces .research/<slug>/report.md plus provenance.md. Not for one-off questions (use ask/explore), bug root cause (use debug), or artifacts without source (use reverse).
---

# Codebase Research

Durable investigation of a codebase. The output is evidence, not prose: every claim
carries an ID and a provenance entry, and the report separates what was executed,
what was read, what was inferred and what remains unknown.

Read-only on the target. Research artifacts live outside it, in `.research/<slug>/`.

## When to use

- The question spans several files, modules or subsystems.
- The answer must survive the session: someone will audit or reuse it.
- Architecture, data/control flow, public contracts, history, or risk.
- The user asks "how does this codebase do X", "where does Y come from", "why is Z like this".

Do not use for: a single symbol lookup (`explore`), a one-off answer (`ask`), a bug
with a symptom to reproduce (`debug`), writing docs (`doc`), or a binary/package
without source (`reverse`).

## Method

Inventory first, then depth. Every claim carries an ID and an evidence class, and
coverage is declared. Never a full read of the tree.

1. **Frame.** Write the central question, up to three subquestions, and the stop
   condition. If the question is ambiguous, use `question`; never invent it.
2. **Map before depth.** Inventory entrypoints, manifests, build/test layout and
   top-level modules. Do not read implementations until the map exists.
3. **Depth in rounds.** Round 1 answers the central question; round 2 only the
   subquestions still open. Stop after 2 rounds.
4. **Collect and classify** every claim as `verified`, `observed`, `inferred` or
   `unknown` (see below). An ID without a class is not evidence.
5. **Deliver** `report.md` + `provenance.md`, then confirm both exist on disk.

For a large tree, delegate raw inventory to `explore` with the absolute target and
the exact question; keep the classification and synthesis here.

## 1. Frame

```md
Question: <one sentence>
Subquestions: <1-3>
Stop when: <what must be true to stop>
Out of scope: <what will not be checked>
```

## 2. Map (summary-first)

Confirm the root and the type of tree: git repo or plain directory, languages,
manifest(s), build and test commands. Exclude `.git`, `node_modules`, `vendor`,
`dist`, `build`, `.venv`, generated code.

Useful commands, one per call, never chained:

```bash
git -C <root> rev-parse --short HEAD
git -C <root> status --porcelain
rg --files <root> -g '!node_modules' -g '!vendor' -g '!dist' | head -200
```

Then read only the manifest(s), the README and the entrypoint(s). Produce a map:

| Component | Path | Responsibility | Evidence |
|---|---|---|---|
| ... | `src/...` | ... | `path:line` |

The map is a hypothesis. Do not present it as verified until the entrypoints and
the main call path confirm it.

## 3. Depth

- Every file read must answer a named subquestion. If not, skip it.
- Never re-read a file or re-run a command for a claim already recorded.
- Follow imports/calls only along the path the question needs.
- When code, tests and docs disagree, record the conflict instead of averaging it.
- Mark questions you did not pursue as `unknown`; do not silently drop them.

## 4. Evidence and classes

| Class | Meaning | Minimum proof |
|---|---|---|
| `verified` | Behavior reproduced by an executed check | command + output saved in `logs/` |
| `observed` | Stated directly by the source | `path:line` |
| `inferred` | Conclusion from evidence, names, comments, docs or convention | list of evidence IDs |
| `unknown` | Not checked | reason it was not checked |

Rules:

- `verified` is reserved for execution: build, test, script, CLI probe. Reading code
  is `observed`, never `verified`.
- A runtime claim without an executed check is `unknown` with `runtime: not run`.
- Never say "confirmed", "reproduced" or "tested" without the command and its output.
- Every claim gets an ID `E1`, `E2`…; cite `[E1]` in the report.
- Quote the smallest excerpt that supports the claim. Never paste whole files.
- If a check fails, record the failure and the error; do not delete it.

## 5. Deliver

```
.research/<slug>/
  report.md
  provenance.md
  logs/            # raw command outputs backing verified claims
```

Derive `<slug>` from the question: lowercase, hyphenated, at most 5 words. Reuse an
existing `.research/<slug>/` for the same investigation; do not fork a second slug.
Create the directories before writing.

### report.md (answer-first)

```md
# <Question>

## Answer
<1-3 sentences. The direct answer, with the IDs it rests on.>

## Map
<Table or Mermaid: component, path, responsibility, evidence.>

## Verified
- V1. <claim> — `<command>` → `logs/<file>` [E3]

## Observed
- O1. <what the source says> — `path:line` [E1]

## Inferred
- I1. <conclusion> — from [E1][E2]. Would be confirmed by `<check>`.

## Conflicts and unknowns
- U1. <conflict or unchecked area> — why it stays open.

## Coverage
Target, date, HEAD/working tree, rounds, files read, commands run, checks not run.

## Provenance
[provenance.md](provenance.md)
```

### provenance.md

```md
# Provenance: <slug>

- **Question:** ...
- **Target:** `/absolute/path`
- **Date:** YYYY-MM-DD
- **Git:** `abc1234` / `no git`
- **Working tree:** clean / N modified
- **Rounds:** N
- **Stop reason:** question answered / budget exhausted
- **Checks:** build `pass|fail|not run`, tests `pass|fail|not run`

## Evidence

| ID | Claim | Class | Evidence | Command / output | Checked |
|---|---|---|---|---|---|
| E1 | ... | verified | `src/x.ts:42` | `rg -n ...` → `logs/E1.txt` | YYYY-MM-DD |

## Questions
| # | Question | Status |
|---|---|---|
| Q1 | ... | answered / partial / unknown |

## Not covered
- <file, subsystem or check skipped, and why>
```

The table is the source of truth: the report may summarize, but it must not claim
more than the table records.

## Guardrails

- Never edit the target's code, config, lockfiles or dependencies. Build/test is
  allowed; installing packages requires explicit permission.
- One command per call; record the command and its output when it supports a claim.
- Do not copy secrets, `.env` values, tokens or personal data into the report.
- Do not generalize from one module to the whole repository.
- Respect the stop condition: remaining questions go to `Not covered`, not into
  another round.
- If the target has no source, stop and route to `reverse`.
- Present the final Markdown with the `MDPreview` tool, never `md-preview` via shell.

## Checklist

- [ ] Central question answered or explicitly deferred.
- [ ] Map confirmed by code, not by the README.
- [ ] Every fact, observation and inference has an ID.
- [ ] No `verified` without a command and its output.
- [ ] Conflicts and unknown areas are explicit.
- [ ] `report.md` and `provenance.md` exist on disk.
