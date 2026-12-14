# technical-spec — the implementation-facing home

```
Title:               technical-spec directory index
Project:             UniOrchestra (slug: uniorchestra)
Document type:       index (archive-index style)
Version:             1.0
Date:                2026-12-11
Owner:               [Leader]
Baseline / Change ID: BL-001 (frozen corpus 2026-12-10)
Status:              Draft — Pending Approval
```

## What lives here

| File | What it is | Read it when |
|---|---|---|
| `uniorchestra-technical-spec-v1.md` | the technical specification: components, data model, state machines, contracts, review panel, reliability, security, operations, and the list of what is not built | you have to run, extend, or audit the code |
| `uniorchestra-development-spec-v1.md` | the development specification: ground rules, environment, import direction, core interfaces with signatures, schema/state/decision procedures, review-pipeline internals, testing and CI standards, delivery workflow, extension recipes, debt list | you are about to write or change code |
| `source/` | the four supplementary design documents that existed only in `C:\Users\Admin\Documents\orca\` (ranked-task appendix, corporate-grade draft, appendix note, event-driven reference architecture), with `SHA256SUMS` | you need the pre-finalisation reasoning behind the corpus |
| `source/SHA256SUMS` | byte-level provenance for those four | you must prove a copy is unmodified |

## Where the corpus went (and why it is not duplicated here)

The normative corpus — `Final_1..6.md`, `gitlab.md`, `Report_Starter_Completed.md`,
`Report_for_User_view.md`, `UniOrchestra.md`, `Architecture_layers.en.md` — is already frozen and hashed in
**`../00-brief/source/`** with `MANIFEST.md` and `SHA256SUMS`, copied byte-identically at intake (2026-12-10).

It is **not** copied again into this directory. Two copies of a normative input is how a project ends up
citing a stale one; the manifest in `00-brief/source` is the single authority. This directory references it
by relative path.

Nothing in this project now depends on `C:\Users\Admin\Documents\orca\` — every file that existed there is
either in `00-brief/source/` (corpus) or in `technical-spec/source/` (the four supplements).

## Project-wide file map

| Directory | Files | Holds | Authority |
|---|---:|---|---|
| `00-brief/` | 114 | intake, decisions, architect queue, phase status, task cards `TC-*`, the frozen `source/` | process authority |
| `01-spec/` | 4 | `uniorchestra-spec.en.md` (clauses `US-*`), acceptance matrix, conflict register, glossary | **contractual requirements** |
| `02-design/` | 0 | reserved: design diagrams per component | — |
| `03-dev/` | 16 | per-card dev notes (`dev-notes-TC-*`) | evidence of what was built |
| `04-cr/` | 10 | code reviews r2–r10 | quality gate |
| `05-qa/` | 1818 | QA reports + captured artifacts (bulk is harness output) | quality gate (suspended, D17) |
| `06-devops/` | 0 | reserved: deployment, backup/restore runs | — |
| `07-git/` | 0 | reserved: branch, tag, release records | — |
| `08-trans-ms/`, `09-trans-en/`, `10-trans-zh/` | 2 each | final report + pending decisions in Malay / English / Chinese | communication |
| `11-monitor/` | 0 | reserved — monitoring explicitly out of scope (owner ruling) | — |
| `log/` | 82 | role logs and the queued hub payloads | operational trace |
| `technical-spec/` | this | implementation-facing specification | describes the code |

## Where a new technical document goes

- **A requirement changed** → `01-spec/`, via a CR, bumping the clause.
- **The implementation changed** → a new version here (`…-v2.md`), plus a row in the spec's §13 change table.
- **A decision was taken** → `00-brief/decisions-*.md`, then referenced from here.
- **An operation was performed** → `06-devops/`.
- **Never** a second copy of the corpus.

## Pending Approval

This index and the specification it points at are drafts for The Architect.
