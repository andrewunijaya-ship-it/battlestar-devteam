# TC-043 · Break the review_stage ↔ reliability.serialization circular import

- slug: uniorchestra, id: TC-043, owner [Dev]
- raised [Leader] 2026-12-11 while probing CR r9 M9-4 — **the suite cannot see this**
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Reproduce (fresh interpreter each line)

```
python -c "import uniorchestra.reliability.serialization"      -> ok
python -c "import uniorchestra.team_review.contract"           -> ok
python -c "import uniorchestra.team_patch.review_stage"        -> ImportError: cannot import name
    'verdict_from_dict' from partially initialized module
    'uniorchestra.reliability.serialization' (circular import)
```

`tests/conftest.py` imports in an order that resolves the cycle first, so the full suite is green while the
module is unusable on its own — which is why two of the Leader's probes failed before a line of probe logic
ran, and why a future entry point (a worker, a script, a second adapter) will fail the same way.

## Fix

1. Remove the back-edge: `reliability/serialization.py` must not import anything that reaches
   `team_patch.review_stage` (directly or transitively). Put `verdict_from_dict`/`verdict_to_dict` where
   the dependency graph allows — the natural home is next to the `ReviewVerdict` contract, with
   `serialization` importing *from* it.
2. If a lazy import is unavoidable, do it inside the function with a comment saying why — but prefer
   moving the symbol; a lazy import that exists only to dodge a cycle is a design smell.
3. Draw the intended direction in the dev note: `team_review.contract` → `reliability.serialization` →
   `reliability.store` → callers; nothing in that chain may import `team_patch`.

## Tests (this is the point of the card)

Add `tests/test_import_graph.py` that, for **every top-level module** under `uniorchestra/`, runs
`python -c "import <module>"` in a **subprocess** and asserts exit 0. A subprocess is required: an
in-process import test inherits conftest's ordering and would pass on today's broken tree — prove that by
running the new test against `6fbc82d` first and pasting the failure.

## Acceptance

AC1 the three commands above all exit 0 in fresh interpreters.
AC2 `tests/test_import_graph.py` fails on `6fbc82d` (paste it) and passes on the fix.
AC3 the direction rule holds: `grep -rn "team_patch" uniorchestra/team_review uniorchestra/reliability`
returns nothing.
AC4 hermetic suite green.
