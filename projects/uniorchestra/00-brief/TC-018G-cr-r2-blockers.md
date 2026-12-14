# TC-018G · Close CR round-2 blockers (webhook auth regression, unreachable secrets) + 4 majors

- slug: uniorchestra
- id: TC-018G
- owner: [Dev] (opencode)
- raised: [CR] round 2, `04-cr/2026-12-10-code-review-r2.md` — CHANGES REQUIRED, 2 BLOCKER / 11 MAJOR
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## B-N1 — the auth middleware now blocks GitLab's own webhook

`app.py:27` (`PUBLIC_PATHS`) + `:77-115`. `POST /webhooks/gitlab` is redirected to `/login` before its
handler runs, because only `/healthz` and `/login` are public. GitLab cannot hold a session cookie,
so **every webhook delivery fails** in a real deployment and the entire inbound ingest path is dead.
The suite missed it because the webhook tests use the logged-in `client` fixture.

Required:
- Add `/webhooks/gitlab` to `PUBLIC_PATHS`; its `X-Gitlab-Token` check remains the authority.
- The cross-site branch must not reject it: GitLab sends no `Origin`; a request with neither
  `Origin` nor `Sec-Fetch-Site` (machine caller) must pass to the secret check, while a browser
  cross-site POST (Sec-Fetch-Site: cross-site, or a foreign Origin) is still 403.
- Tests: `anon_client` + valid secret -> 200 accepted; `anon_client` + bad secret -> 401 (NOT 303);
  `anon_client` + no secret configured -> 401; a browser cross-site POST -> 403.

## B-N2 — two secrets, no supported way to obtain either

`operator.token` and `orca.api_token` are generated on first boot and never exposed by any interface;
`__main__.py` has no command to print them, so a fresh install dead-ends at `/login`, and `TeamAgent`
has no path that reads the orca token (the only shipped client cannot authenticate to the server).

Required:
- `python -m uniorchestra token show [--db PATH]` -> prints `operator.token` and `orca.api_token`
  (plain, one per line, clearly labelled; this is a local operator tool).
- `python -m uniorchestra token rotate --which operator|orca [--db PATH]` -> rotates and prints the
  new value; rotations append a `SYSTEM/token_rotated` decision (never the value).
- Login page and README document the command in one line each.
- `TeamAgent` gets a supported constructor path that reads `orca.api_token` from settings and builds
  the client, so a second host can be configured without reaching into SQLite by hand.
- Tests: `token show` prints both and neither appears in decisions; rotate invalidates the old
  operator cookie (an existing session is rejected) and the old orca bearer (401).

## Majors (same files, close them here)

- **M-N1** `orca/server.py:1147-1149`, `:810-834` — `POST /orca/jobs/{id}/renew` takes no `team_id`
  and does not compare it to the lease holder; any bearer holder can extend another team's lease
  forever, defeating the crash path. Fix: `RenewIn(team_id)` + 409 on mismatch, same as result/ack.
- **M-N2** `orca/server.py:382-450`, `:503-520`, `:875-876` — job state and its decision row are
  committed on two connections and `decisions_recorded` is set before either write. Fix: one
  connection per request, `BEGIN IMMEDIATE`, state row + decision in one transaction, single commit,
  `decisions_recorded` set last. Prove it: inject a failure after the state write and assert neither
  the state nor the decision survives.
- **M-N3** `orca/server.py:708` — idempotency only when the caller opts in, and nothing sends a key.
  Fix: `key = body.idempotency_key or f"{correlation_id}:{','.join(sorted(required_capabilities))}"`.
  Test: two enqueues of the same correlation with no key return one job.
- **M-N4** `orca/leases.py:420-455` — a `stale` lease is terminal: never requeued, never failed, no
  operator route. Fix: stale leases get a deadline (2 x CI TTL); `sweep` then fails the job with
  `ORCA/job_abandoned` + an alert, and `GET /orca/jobs/{id}` shows the terminal state. Test: a stale
  CI job advances past the deadline -> `failed`, decision present, no duplicate requeue.

## Acceptance criteria

- AC1: webhook delivered by an unauthenticated machine caller with a valid secret is accepted;
  wrong secret 401; browser cross-site 403.
- AC2: `token show` / `token rotate` work for both secrets; rotation invalidates the old cookie and
  the old bearer; no secret value ever appears in a decision row or log line.
- AC3: renew with a foreign `team_id` -> 409; with the holder's -> 200.
- AC4: injected failure between state and decision leaves neither (single transaction).
- AC5: repeated enqueue without an idempotency key returns the same job id.
- AC6: a stale CI job reaches `failed` at the deadline with `job_abandoned`, exactly once.
- AC7: full suite passes; the webhook tests exercise the **anonymous** path; no test asserts 200 on a
  redirect.

## Out of scope

Round-2 nits (8) and round-1 majors not named here.

## Done when

pytest passes, pushed to main, hand-off with the commit sha, and `docs/dev-notes-TC-018G.md` pastes the
output of: anonymous webhook accept, anonymous webhook 401, cross-site 403, token show/rotate,
renew-409, stale-job-failed.
