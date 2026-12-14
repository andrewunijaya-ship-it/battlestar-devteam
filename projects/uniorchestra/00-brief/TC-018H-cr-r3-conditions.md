# TC-018H · CR r3 conditions: stale-lease revival + no secrets in docs

- slug: uniorchestra
- id: TC-018H
- owner: [Dev] (opencode)
- raised: [CR] round 3, `04-cr/2026-12-10-code-review-r3.md` (APPROVED WITH CONDITIONS)
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## M3-1 — the stale deadline can fail a job whose team is alive, silently

`orca/server.py:855-864` (heartbeat) + `orca/leases.py:415-439` (stale handling). Reproduced by CR:
a heartbeat that lands on a **stale** lease returns `200` and does not extend it; 60 minutes later
the job is `failed` and the team's finished work is refused with `409`. The team is told nothing,
because `_renew_quietly` swallows the 409 (round-2 M-N6, still open).

Required:
- A heartbeat from the **lease holder** on a stale, CI-blocked job revives the lease: status back to
  `active`, `expires_at = now + CI TTL`, decision `ORCA/lease_revived` recording the prior stale_since.
- A heartbeat from any other team on a stale lease -> `409` with a reason the agent can report.
- `_renew_quietly` must stop swallowing failures: log at warning and write
  `ORCA/renew_failed` with the status and job id (no secrets), at most once per consecutive failure.
- The deadline still applies when nobody heartbeats: a stale lease untouched for the deadline still
  fails the job once (`ORCA/job_abandoned`), unchanged.

Tests:
- holder heartbeat at stale+5min -> lease active, job accepted, late result 200;
- foreign heartbeat on the stale lease -> 409 and lease unchanged;
- no heartbeat -> failed exactly once at the deadline (existing test stays);
- a failed renew produces a `renew_failed` decision and does not raise into the agent loop.

## M3-2 — the repo's own example prints four live-looking secrets

`docs/dev-notes-TC-018G.md:108-113` pastes four full 43-character tokens from a throwaway database.
Nothing live leaks, but the canonical example of `token show` in the repo is real values, which is the
opposite of the rule.

Required:
- Redact them to `glpat-…`/`<43-char token, redacted>` in the note; keep the command and its shape.
- Add a guard test `tests/test_docs_no_secrets.py`: scan `docs/**/*.md` and `README.md` for
  `[A-Za-z0-9_-]{40,}` and fail with the file:line. Allow a small allowlist for commit hashes only
  if you can distinguish them; otherwise require the pattern to be broken by a space or a backtick
  prefix check. State in the note how the guard avoids false positives on hashes.

## Acceptance criteria

- AC1: stale lease + holder heartbeat -> revived, job completes, late result accepted.
- AC2: stale lease + foreign heartbeat -> 409, lease unchanged, agent sees the error.
- AC3: no heartbeat -> abandoned exactly once (unchanged).
- AC4: `renew_failed` decision exists when renewal fails; the agent loop does not crash.
- AC5: no 40+ char secret-like string in docs or README; the guard test proves it and passes.
- AC6: full suite green (395 + new).

## Done when

pytest passes, pushed to main, hand-off with the sha, and the note pastes the redacted output of the
stale-revival probe.
