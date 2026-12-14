# Owner decisions — 2026-12-08

Answers to the conflict register (`conflicts.en.md`), recorded so the team stops
re-litigating them.

## C1 — Fix the 11 tests, do not quarantine

Chosen: fix. Root cause was not the product logic but the shipped blank `.env`
lines: `REPAIR_MEMORY=`, `OPS_HEALTH_BANNER=`, `FIREBASE_ALLOWED_PROVIDERS=` and
`GITLAB_URL=` all read as `''`, and `(bool) ''` is false — so repair memory was
off, the ops banner was withheld, the provider allow-list was empty (which
disables the check), and every GitLab repository routed to the stub. Each config
now treats blank as "use the documented default" (D-419). The card ratchet
baseline was 127 against a stable 128 that the log already recorded at D-376; it
is corrected to 128 (D-420).

Result: all 58 tests in the five classes pass locally; the CI quarantine is
removed and `.github/workflows/ci.yml` runs the full suite again.

## C10 — Normal free GitHub account, one branch, no protection

Chosen: stay free. No GitHub Pro, no waiver, no branch protection, no
pull-request gate. Work lands directly on `main`; CI on every push is the only
gate. The merge-back has no branch choreography either: when the company asks,
merge `main` into GitLab's default branch as one merge commit and never rewrite
either history. `docs/plans/github-development-and-merge-back.md` §4 says this
in place of the old protection plan.

## C9 — Skip the Firebase secrets in CI

Chosen: skip. The `VITE_FIREBASE_*` secrets stay out of GitHub, so the build job
is skipped and a green run does not prove the front end compiled. The committed
`public/build` is what ships (D-117): any UI change rebuilds locally and commits
the assets. Revisit only if CI starts reviewing front-end diffs.

## What remains open

C3 (CLAUDE.md stays frozen and its numbers stay wrong), C7 (the Postgres compose
file is unused), C12 (decision numbers reserved D-419…D-518), C13 (the scheduler
still runs from root's crontab). None blocks the current work.
