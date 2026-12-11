# TC-034 · Phase 5 — second source adapter (GitHub), proving "GitLab is the first adapter, not the design"

- slug: uniorchestra, id: TC-034, owner [Dev]
- raised [Leader] 2026-12-11, Phase 5 (Architect queue A6 default: **GitHub**, because `gh` is already
  authenticated on this node and the adapter can therefore be exercised live)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## The claim being tested

`gitlab.md`: *"GitLab is the first adapter, not the design"* — the architecture should absorb a second
source at the cost of **one adapter module**, with the core (events, decisions, chain, why, 2.G) unchanged.
That is a testable claim, and this card's acceptance is the cost, measured.

## Build

1. **Port split** — extract the source port that `gitlab.py` already implies:
   `SourceAdapter` protocol with `list_objects`, `get_object`, `list_changes`, `open_change`,
   `comment`, `get_checks`, `identity`, plus a `normalise_*` layer producing the **existing** event shapes
   (`events.ingest` must not learn a new payload dialect).
2. **`uniorchestra/sources/github.py`** — implement it with `httpx` against `api.github.com` (no SDK):
   PRs ↔ merge requests, checks ↔ CI status, reviews ↔ approvals, `X-Hub-Signature-256` for webhooks.
   Auth: `GITHUB_TOKEN` from the secret store, never printed.
3. **Twelve-factor of the change** — nothing in `decisions.py`, `why.py`, `views/fold.py`, `team_patch/` may
   need to change. If it does, the abstraction is wrong: fix the abstraction, do **not** add a provider
   branch in the core, and say in the dev note what leaked.
4. **`uniorchestra/sources/__init__.py`** — selection by `settings.source.kind` (`gitlab` default), so an
   existing deployment is unaffected.
5. **Capability matrix** — `docs/adapters.md`: what each source supports (draft PRs, approvals, check runs,
   webhook signature, comment), with the GitHub cells honestly marked where GitHub differs (e.g. no
   per-project MR approval rules).

## Tests

MockTransport tests for the GitHub adapter (list PRs, open PR, checks, reviews, webhook signature valid +
invalid); a **parity test** that ingests the same logical event through both adapters and asserts identical
decision rows (`stage`, `reason_code`) and an identical `why` rendering; a guard test that greps the core
modules for `github`/`gitlab` strings and fails if a provider name appears outside `sources/`.

## Acceptance

AC1 parity test green: same event through both adapters -> same decisions and same `why` output.
AC2 core modules contain no provider name (guard test).
AC3 the measured cost of the second adapter is reported: files added, lines, and any core file changed with
a reason.
AC4 live check: `gh` can list this node's own repo PRs through the adapter (read-only), pasted.
AC5 suite green.

## Note for The Architect

If the measured cost exceeds one module plus a small port, the "one adapter" claim is false and should be
amended in the spec rather than defended. Say so plainly in the dev note.
