# ECHO PRIME - team-level gap register (what is not done)

Per-project registers live in `projects/{slug}/00-brief/gap-register.md`.
This file tracks team-level gaps. Appended by [Monitor]; closed by [Leader];
entries are never auto-deleted.

## path-drift

Broken entries found by the nightly project-map check (`scripts/check-project-map.py`).
Line format:

- [OPEN] path-drift: <slug> - last known path `<path>` no longer exists (detected <UTC ts> by nightly check)

Closed lines are struck through and keep their history:

- ~~[OPEN] path-drift: <slug> ...~~ closed <date> by [Leader] - <reason>

(No open entries.)
