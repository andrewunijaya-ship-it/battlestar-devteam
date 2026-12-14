# C-11 — D-419/D-420 are already used on GitLab, though TC-001 reserves them

**Severity: medium** · status: open — owner

## The statement

Not the flow document — TC-001 (`projects/supportos/00-brief/TC-001-supportos-github-line.md` §2.4):

> **`D-419`–`D-518` are reserved for this line.** … A GitLab collision is renumbered on the merge branch and the entry says so.

## The rule

`gl/feat/delivery-steps-journey` (2026-12-09, off `main`, 3 commits) records:

- **D-419** — Push / Verified Staging / Production on the journey (`0d8a7c3da`)
- **D-420** — database, data and API tickets go to a developer by hand (`4d5628f89`)

`docs/DECISIONS.md` on `main` stops at **D-418**.

## Evidence

```bash
git log --oneline gl/main..gl/feat/delivery-steps-journey
# 0122b5346 docs: record the delivery steps and the by-hand route as D-419 and D-420
```

## Why it matters

Two lines are numbering into the same block. Whichever lands second rewrites its records, its `docs/STATUS.md` line and any test names that cite them. It also touches C-10: D-419 adds journey stages, so the flow document's stage vocabulary is about to be one release behind again.

## Resolution

Merge that branch before the GitHub line writes D-419, or renumber the branch. Either way, decide before the next card is issued — after both sides have entries in the file the renumber is a merge conflict, not an edit.
