# TC-018H dev notes — CR round-3 conditions

Status: complete on `main`. No branches, no pull requests. No live GitLab,
model or network calls were made while developing or testing this card.

## What changed

### M3-1 — stale leases can be revived by their holder

`uniorchestra/orca/leases.py`, `uniorchestra/orca/server.py`,
`uniorchestra/agent.py`, `tests/test_tc018h_orca.py`

- `revive_stale(job_id, at)` exists on both lease stores. Only a lease already
  marked `stale` is eligible; it becomes `active` again with a fresh CI TTL.
- A heartbeat from the lease holder on a stale, CI-blocked job calls
  `revive_stale` and appends `ORCA/lease_revived` with the prior `stale_since`
  and the new `expires_at`.
- A heartbeat from any other team on that stale lease is rejected with `409`
  and a reportable reason naming the requested team, the holder and the job.
  The lease row is not touched.
- The abandonment deadline is unchanged: if nobody heartbeats, the stale lease
  still fails the job once at its `2 x CI TTL` deadline with `ORCA/job_abandoned`.
- `TeamAgent._renew_quietly` no longer swallows renewal failures. It logs at
  warning and queues one `ORCA/renew_failed` decision per consecutive failure
  streak, carrying only the HTTP status and job id (never a response body).
  The rows travel with the next result because the orca owns the decision log.
  A renewal failure never escapes into the agent loop.

### M3-2 — no secret-shaped values in the repo's docs

`docs/dev-notes-TC-018G.md`, `tests/test_docs_no_secrets.py`

- The four pasted `token show`/`token rotate` values are redacted to
  `glpat-…` / `<43-char token, redacted>`; the commands and output shape remain.
- The guard scans `docs/**/*.md` and `README.md` for
  `[A-Za-z0-9_-]{40,}` and fails with `file:line`. It avoids false positives on
  commit hashes by allowing only all-lowercase 40/64-character hex digests, and
  on long symbol/test names by allowing lower-case backticked identifiers;
  every other 40+ character run is reported.

## Acceptance-criteria map

| AC | Tests |
| --- | --- |
| AC1 stale lease + holder heartbeat -> revived and late result accepted | `tests/test_tc018h_orca.py::test_holder_heartbeat_revives_a_stale_lease_and_accepts_the_late_result` |
| AC2 stale lease + foreign heartbeat -> 409, lease unchanged | `tests/test_tc018h_orca.py::test_foreign_heartbeat_on_a_stale_lease_is_409_and_changes_nothing` |
| AC3 no heartbeat -> abandoned exactly once | `tests/test_tc018g_orca.py::test_stale_ci_job_is_failed_at_its_deadline_exactly_once` (unchanged) |
| AC4 failed renewal -> one `renew_failed`, loop survives | `tests/test_tc018h_orca.py::test_failed_renewal_records_one_decision_and_does_not_kill_the_agent` |
| AC5 no 40+ secret-like string in docs/README | `tests/test_docs_no_secrets.py::test_docs_and_readme_have_no_secret_like_strings` |
| AC6 full suite green | 399 passed (395 + 4 new) |

## Stale-revival probe

Command, from the repository root:

```bash
PYTHONWARNINGS=ignore PYTHONPATH=. ./.venv/Scripts/python.exe scripts/repro_tc018h.py
```

Actual redacted output (2026-12-10):

```text
M3-1 stale lease revival
  at +31m -> state=blocked_on_ci lease=stale stale_since=2026-01-01T12:31:00+00:00
  foreign heartbeat (team-b) -> 409; lease unchanged=True
  holder heartbeat (team-a) at +36m -> 200; lease=active expires_at=2026-01-01T13:06:00+00:00
  late result -> 200 state=done
  decisions -> job_result, lease_stale, lease_revived, job_result
M3-1 renew failure is surfaced
  agent loop survived -> job state=done
  renew_failed decisions -> 1
```

No token values appear in this probe; the only redactions in the repo notes are
the four throwaway examples in `docs/dev-notes-TC-018G.md`.

## Full suite

```text
$ ./.venv/Scripts/python.exe -m pytest -q
399 passed, 1 warning
```

The warning is Starlette's existing `httpx` TestClient deprecation notice; it is
not produced by this change.

## Out of scope

Round-2 nits (8) and the round-1 majors not named in the card.
