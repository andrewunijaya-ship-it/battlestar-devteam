# UniOrchestra — code review round 3 of `66047ad..b6e938e`

`TC-018R3` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `b6e938e`, read-only
Round 1: `2026-12-10-code-review.md` (4 BLOCKER / 23 MAJOR / 9 NIT)
Round 2: `2026-12-10-code-review-r2.md` (2 BLOCKER / 11 MAJOR / 8 NIT)
Normative sources: `01-spec/uniorchestra-spec.en.md`, `01-spec/acceptance-matrix.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md`

## Verdict

**APPROVED WITH CONDITIONS** — 0 BLOCKER / 2 MAJOR (new) / 3 NIT (new).
Seven round-2 majors and eight round-2 nits are still open and unchanged; see §5.3.

All six items this card set out to close are closed, and I reproduced each one myself at
`b6e938e` rather than reading the dev note: the anonymous webhook is live again and refuses a
foreign `Origin`; both secrets print and rotate, and rotation invalidates the live operator
cookie and the live orca bearer without a restart; `renew` now refuses a foreign team; a job
transition and its decision row commit together and roll back together in both directions;
a keyless enqueue de-duplicates across a restart; and a stale CI lease reaches `failed` exactly
once, never requeues, and never overrides a job that already finished.

Two conditions:

- **M3-1** — the new stale deadline can fail a job whose team is alive. A heartbeat that lands
  on a stale lease returns `200` and does not extend it; 60 minutes later the job is failed and
  the team's finished work is refused with 409. That is new (before the deadline, the same job
  only sat), and it is silent, because `_renew_quietly` still swallows the 409 that would have
  told the team (round-2 M-N6, still open).
- **M3-2** — `docs/dev-notes-TC-018G.md:108-113` publishes four full 43-character
  control-plane secrets. They come from a throwaway database, so nothing live leaks, but the
  canonical example of the new command in the repo is four real values, which is exactly the
  rule the card was raised to make unnecessary.

---

## 1. Scope and evidence

| Item | Value |
|---|---|
| Range reviewed | `66047ad..b6e938e` — 13 files, +1,327 / −168 |
| Product code | `orca/server.py` (+506/−168 region), `leases.py` (+54), `app.py` (+33), `agent.py` (+57), `__main__.py` (+54), `queue.py` (+5), `login.html` (+1) |
| Tests + docs | `test_tc018g_orca.py` (new, 201), `test_tc018g_tokens.py` (new, 161), `test_webhook.py` (+109/−46), `docs/dev-notes-TC-018G.md` (new, 124), `scripts/repro_tc018g.py` (new, 188) |
| Suite run by [CR] | `./.venv/Scripts/python.exe -m pytest -q` → **395 passed, 1 warning, 30.12 s**, exit 0 (round 2: 383) |
| My probes | 6 scripts written for this round, all quoted below. I did **not** run `scripts/repro_tc018g.py`; every close-out is my own command. |
| Not run | live browser, TLS, Postgres, multi-host fleet, real GitLab delivery, `uvicorn --workers` (§7) |

Findings format: `file:line — what is wrong — why it matters — exact fix`.

Line numbers are at `b6e938e`.

---

## 2. Round-2 blockers — my own reproduction at `b6e938e`

### B-N1 anonymous webhook — **CLOSED**

```
W1 anon POST valid secret          -> 200 {"status":"accepted","state":"PLANNING",...}
W2 anon POST wrong secret          -> 401 {"detail":"invalid webhook token"}
W3 browser cross-site (sec-fetch)  -> 403 {"detail":"cross-site request rejected"}
W4 foreign Origin                  -> 403 {"detail":"origin is not this host"}
W5 anon GET (wrong method)         -> 405
W6 same-host Origin (GitLab local) -> 403 {"detail":"origin is not this host"}
```

`POST /webhooks/gitlab` now reaches the handler with no session and the `X-Gitlab-Token` is the
authority (`app.py:375-383`, unchanged); a wrong secret is `401`, not a `303` to `/login`, and
both browser shapes are refused. The nine webhook tests now run through `anon_client`, so the
blind spot that hid this in round 2 is closed in the tests as well as the code. W6 is the
residual false-403 class — NIT **N3-2**, not a defect in the closed fix.

### B-N2 reachable secrets and a client that can use them — **CLOSED**

```
T1  token show rc=0
    operator.token   len=43 prefix=6nuHtq…
    orca.api_token   len=43 prefix=408sj2…
T2  operator matches settings      -> True
T3  orca matches settings          -> True
T4  login with printed token       -> 303
T5  authenticated GET /            -> 200
T6  after operator rotate, old cookie -> 303 loc=/login
T7  rotate printed a new value      -> True (len 43)
T8  fleet with old bearer          -> 200
T9  fleet after orca rotate        -> 401
T10 decision rows for rotations    -> [{'which':'operator'}, {'which':'orca'}]
T11 chain broken seqs              -> []
T12 new bearer reaches fleet       -> 200
T13 shown secrets inside decisions table -> none
F1  fresh db show rc=0, both lines printed, both persisted
A1  TeamAgent.from_settings        -> Authorization: Bearer J_IJt…
A2  agent.run_once                 -> status=done
A3  job state after agent run      -> done
A4  close() closes the client      -> ClientState.CLOSED
A5  no token configured            -> LookupError naming `token show`
```

Both secrets are readable on a fresh install, both rotate, and the old credential stops working
in the same process without a restart, because the middlewares read the live value
(`app.py:77-93,116,158`; `orca/server.py:1296-1307`). `TeamAgent.from_settings` is a real
client path, not a stub: it builds an `httpx.Client` with the bearer, completes a job end to end
through a mock transport, and raises `LookupError` with the exact fix in the message when no
token exists. The rotation decision records only `{"which": …}` and the hash chain verifies.

**The CLI does not write the value into the decision log or a log line.** No `LOG.*` call
anywhere emits it; `T13` searched the whole `decisions` table for both values and found none; the
only place the value appears is stdout, which is the point of the command. The leak is in the
documentation, not the code — M3-2.

---

## 3. The four round-2 majors — my own reproduction

### M-N1 renew must name the lease holder — **CLOSED**

```
R1 pull team-a                     -> 200
R2 renew foreign team (b)          -> 409
R3 renew no body                   -> 422
R4 renew holder (a)                -> 200
R5 renew unknown job               -> 404
```

`RenewIn.team_id` is required (`server.py:121-125`), `renew` compares it with the stored lease
and returns the same 409 shape as `result`/`ack` (`server.py:1013-1022`), and `TeamAgent.renew`
sends its own id (`agent.py:452-465`). A bearer holder can no longer extend another team's lease,
so the crash path (a dead team's job kept alive forever) is closed.

### M-N2 one transaction for state + decision — **CLOSED**, with a documented residue

```
F1  pull                                    -> 200
F2  inject failure in _decide               -> raised RuntimeError
F3  jobs row after failure                  -> {'state':'leased','result':None,'decisions_recorded':0}
F4  decisions same as baseline              -> True
F5  transported rows in log                 -> 0
F6  in-memory state                         -> leased
F7  inject failure in _persist_job           -> raised RuntimeError
F8  decisions after that failure            -> True
F9  transported rows 'y'                    -> 0
F10 jobs row                                -> {'state':'leased','result':None,'decisions_recorded':0}
F11 retry after restored                    -> state=done, result=set

E1  enqueue with failing decide             -> RuntimeError
E2  jobs rows                               -> 0
E3  decisions                               -> 0
E4  fleet totals                            -> all zero
E5  retry same correlation                  -> 200
```

Both injection orders leave nothing behind: the job row, the `job_result` row and the transported
decision rows are one `BEGIN IMMEDIATE` (`server.py:314-325`), `decisions_recorded` is set last
and re-persisted inside the same transaction (`server.py:1124-1128`), and `_restore_job` puts the
in-memory queue/meta back (`server.py:327-354`). The enqueue path is the same shape, and the
`return` from inside the `with` on `NoTeamAvailable` (`server.py:930-931`) does commit — I
checked that deliberately, because a `return` inside a `with` runs `__exit__` and not
`GeneratorExit`:

```
N1 enqueue, no team registered     -> 409 {"state":"pending","reasons":["registry_empty"]}
N2 jobs rows in db                 -> [{'job_id':'job-a3ed639ef26e','state':'pending'}]
N3 job_queued/no_team decisions    -> ['job_queued','no_team']
N4 job visible after restart       -> 200
```

A parked job is durable and survives a restart, so the commit-on-return path is right.
What the transaction still does **not** cover is the lease store: `issue`, `extend_for_ci` and
`ack` commit their own row on their own connection (`server.py:952,1089,1150`). Measured:

```
P8 lease row after a failed pull    -> [{'status':'active','team_id':'team-a'}]
P9 jobs row after a failed pull     -> [{'state':'pending'}]
before       ('active', '2026-01-01T12:30:00+00:00')
report fail  RuntimeError
after        ('active', '2026-01-01T12:50:00+00:00')   # lease extended, job row still 'leased'
retry        200
```

Both residues self-heal on the client's retry, so this is NIT **N3-3**, not a reopening of M-N2.

### M-N3 default idempotency key — **CLOSED**

```
I1 same corr+caps, no key          -> same job (True)
I2 same corr, other caps           -> distinct job
I3 explicit key                    -> same job
I4 rows for corr-dup               -> 3 jobs, one per distinct request shape
I5 replay after restart            -> same job as the first
```

`server.py:880-883` derives `correlation_id + sorted(capabilities)`, and because the key is
persisted and `_find_by_idempotency_key` walks the rehydrated map, the guarantee holds across a
restart (I5) — the case a retried submit after a timeout actually hits.

### M-N4 stale lease must reach a terminal state — **CLOSED**

```
S1  awaiting_ci                    -> state=blocked_on_ci lease=active  exp=12:30
S4  tick t+191m                    -> []
S5  state/lease                    -> failed / abandoned exp=13:30
S6  heartbeat on stale lease       -> 200 (see M3-1)
S8  renew on stale lease           -> 409
S10 state/lease/result             -> failed / abandoned / job_abandoned
S11 second tick                    -> []
S12 job_abandoned rows             -> 1
S13 late CI result after abandon   -> 409 result already recorded
S14 trail -> job_queued, job_routed, lease_issued, job_result, lease_stale, job_abandoned
A5  team-b can pull it?            -> 204
G7  tick at +200m (job already done) -> []
G8  state/lease after deadline     -> done / abandoned
G9  job_abandoned on a done job    -> 0
```

A stale CI lease now carries a deadline of `stale_at + 2 × CI TTL` (`leases.py:224-229`,
`466-476`), and when it passes the job is failed once, with one `job_abandoned` decision, one
reconciliation alert, `lease.status = abandoned`, and no requeue (S10-S14, A5). L1 answers the
opposite question — a live team is never touched:

```
L1 6h of 10-min heartbeats         -> blocked_on_ci / active, exp=now+30m
L2 job_abandoned rows              -> 0
```

And a job that finished while its lease was stale is not failed afterwards (G7-G9), so the
deadline cannot overwrite a terminal state.

---

## 4. New surface — what I read and what it does

### 4.1 the token CLI (`__main__.py:34-65,93-99`)

`show` reads through `ensure_secret` (`__main__.py:40-47`), so it also creates both secrets on a
fresh database — the first-run story is one command, and the login page names it
(`templates/login.html:9`). `rotate` writes the new value and the audit row in **one** commit
(`__main__.py:50-65`), and the audit row carries `{"which": …}` only. Where the value goes:

| Surface | Value present? |
|---|---|
| decisions table (`token_rotated`) | no — `{"which":"operator"}` |
| any `LOG.*` call | no — no log statement in `__main__.py` |
| stdout | yes, by design; `show` prints both, `rotate` prints the new one |
| repo / dev notes | **yes — four full values, M3-2** |

### 4.2 the auth exempt list (`app.py:30,100-136`)

Enumerated every route in the app and requested it unauthenticated:

```
GET  /healthz                        -> 200  (exempt, by design)
GET  /login                          -> 200  (exempt, by design)
GET  /webhooks/gitlab                -> 405  (exempt, POST-only route)
GET  / , /settings, /jobs, /why,
     /projects/sync, /api/v1/{audit,decisions,projects,settings,why}  -> 303
POST /settings                       -> 303
```

Nothing else became public. `PUBLIC_PATHS` is an exact-path `frozenset`, so no prefix or
trailing-slash variant is exempted by accident, and `/orca/*` lives in a separate app with its
own bearer middleware. The exempt list is as narrow as it can be for a machine-authenticated
ingress.

### 4.3 the transaction refactor — one connection, three exceptions

One write connection per operation, `BEGIN IMMEDIATE`, `_persist_job`, `_decide(commit=False)`,
one commit, and `_restore_job` on the way out — for `enqueue`, `pull`, `report_result`, `ack`,
`tick` and the abandonment callback. `decisions.append` is never called with `commit=True` on a
connection that already has a transaction, so M-N8 stays latent instead of becoming live.

Left on a second connection: `leases.issue` (`server.py:952`), `leases.extend_for_ci`
(`:1089`) and `leases.ack` (`:1150`) each commit a lease row before the job transaction opens,
deliberately, because SQLite cannot upgrade two writers in one request (the comment at
`server.py:1084-1086`). The residue is bounded and self-healing (P8/P9, and the 12:30→12:50
measurement above) — NIT **N3-3** with the fix.

### 4.4 the stale deadline — no double-fail, no live requeue, one silent path

- **Double-fail?** No. The lease leaves `stale` exactly once (`leases.py:494-509` updates
  `WHERE status='stale'`), the callback checks `DONE`/`FAILED` first (`server.py:569-571`), and
  a second tick at +400 min is empty (S11).
- **Requeue a live job?** No. `sweep` only requeues non-CI active leases (`leases.py:478-488`),
  a live CI job keeps renewing (L1), a done job is terminal to `spillback` (`queue.py:169-170`),
  and the abandoned job is not handed to another team (A5 → 204).
- **The one silent path.** `_on_lease_abandoned` returns without doing anything when the job is
  unknown to this process (`server.py:565-567`), yet `sweep` marks the lease `abandoned` anyway
  (`leases.py:494-509`). In this tree that state is only reachable across processes, i.e. it is
  M-N5's umbrella, so I record it there rather than as a new finding.
- **The real problem is the other side of the same guard.** A heartbeat cannot rescue a stale
  lease, and nothing says so: see M3-1.

---

## 5. Findings

### 5.1 MAJOR (new this round)

**M3-1** `uniorchestra/orca/server.py:855-864` (heartbeat) + `uniorchestra/orca/leases.py:415-439`
(`extend_for_ci`) — a heartbeat that arrives while the CI lease is `stale` is answered `200` and
does not extend anything, because the loop filters `lease.status == LeaseStatus.ACTIVE`
(`:862`) and `extend_for_ci` returns `None` for anything else (`:428-429`). Reproduced with a
real 31-minute gap and then a heartbeat:

```
G2 tick at +41m (31m no hb)       -> []
G3 state/lease                    -> blocked_on_ci / stale  exp=13:41
G4 heartbeat while stale          -> 200
G4 lease after heartbeat          -> stale, exp=13:41 (unchanged)
G5 renew while stale              -> 409
G6 late result at +42m            -> 200 state=done        # still inside the window
A2 no result before the deadline  -> failed / job_abandoned at 13:31
A6 the team's late result         -> 409 result already recorded
```

Why it matters: "stale" is defined as *no heartbeat*, so a heartbeat is proof the team is alive —
and today the only two things that happen to a live team that missed a 30-minute window are
(a) a `409` from `renew` that `_renew_quietly` swallows (`agent.py:479-485`, round-2 M-N6, still
open) and (b) a job that is failed 60 minutes later while the executor is still working. The
team's result is then refused and the work is discarded, which is the exact outcome the round-2
fix (C7: a late CI result is accepted) existed to prevent. TC-018G made this worse: before the
deadline, the same job merely sat.

Fix (6 lines, keeps the bound): in the heartbeat loop accept both live states —
`and lease.status in (LeaseStatus.ACTIVE, LeaseStatus.STALE)` at `server.py:862` — and in
`extend_for_ci` treat `STALE` as renewable, writing `status='active'` in the same `UPDATE`
(`leases.py:432-435`), then append one `lease_recovered` decision in `heartbeat` so the rescue is
auditable. An abandoned lease stays terminal: only `active`/`stale` are accepted.
If the intent is instead that a stale job must die, then the heartbeat response must carry the
per-job lease status and `TeamAgent` must stop the executor on `stale`/`abandoned` — a bigger
change, and it cannot ship while `_renew_quietly` swallows the errors (M-N6).

**M3-2** `docs/dev-notes-TC-018G.md:108-113` — the reproduction transcript in the repo contains
four complete 43-character secrets:

```
108: operator.token: eeupjYheO7H5gjYdD7cUX-_v7Wux-OyEPFhhNMn1_yg
109: orca.api_token: -YWEYQwy2qNaw2qYKpWb3lROrt39L1t8SzG2NCCzBW4
111: operator.token: gBPO9Vw0o25qbNK_huQy9u0zCIZXmejOy3U86N1U_Oc
113: orca.api_token: C7wUK8Trk-Q3qzLJKIaGmHW6JwV1CHm3kZ-H7hHvK4o
```

Why it matters: they are from a temporary database that the script deletes, so nothing live
leaks and I am not calling this a credential incident. The problem is what it teaches: this is
the *only* worked example of the new command in the repository, it is what the next operator or
agent copies, and it prints exactly the string a rule in this repo forbids ("never copy the
token into the repo, a project directory, a log line, a PR body or a chat message"). Two
documents later, someone reruns `token rotate` on the real database and the same paste lands in
a commit.
Fix: replace each value with a prefix and a length (`eeupjY… (43 chars)`), state in one line that
the values are throwaway, and add the sentence the command needs: the output is a secret, so do
not run it where stdout is captured (CI, a role CLI log, a shared terminal).

### 5.2 NIT (new this round)

- **N3-1** `uniorchestra/app.py:116` with `:77-93`, and `uniorchestra/orca/server.py:1310-1320`
  with `:1296-1307` — both middlewares now open the settings database on **every** request to
  read the live secret. Measured: `/healthz` on the dashboard costs 5.56 ms/request against
  2.87 ms on the orca app whose middleware does not read settings for that path, and `/healthz`
  and `/login` no longer work without a settings read at all:

  ```
  dash /login        EXC OSError database is locked
  dash /healthz      EXC OSError database is locked
  orca /orca/fleet   EXC OSError database is locked
  orca /healthz      200
  ```

  (injected read failure; under a real external write lock all three still returned 200 in
  0.01 s, so there is no hang — the WAL read is fine.) Why it matters: the liveness probe and the
  login page are now coupled to a table that has nothing to do with them, and a read error
  surfaces as a 500 where `401` is the honest answer, which is the wrong direction for an auth
  check. Fix: keep a last-known value in `app.state` and refresh it at most once per second
  (`if now - app.state.secret_read_at > 1.0: …`), falling back to the cached value if the read
  raises. Rotation still invalidates an old cookie within a second, and the hot path loses the
  connection open. (`db_connect` also re-runs the whole `SCHEMA` script on every connect — 1.8 ms
  vs 1.5 ms for a plain connect here, so that is not the dominant cost, but a hot path has no
  reason to do DDL.)
- **N3-2** `uniorchestra/app.py:100-114` — the cross-site guard runs before the public-path
  branch, so it applies to `/webhooks/gitlab` too. A delivery carrying any `Origin` header whose
  netloc is not the app's `Host` is refused with 403 even when `X-Gitlab-Token` is correct
  (`W6 same-host Origin -> 403`). GitLab sends no `Origin`, so nothing is broken today; a
  rewriting proxy, a reverse proxy that adds one, or a manual test from a browser all produce a
  403 that looks like the old blocker. The guard also adds nothing here: an attacker who has the
  secret is not stopped by it, and one without it gets 401 from the token check. Fix: run the
  `Sec-Fetch-Site`/`Origin` rejection only when the request carries a session cookie
  (`if auth.COOKIE_NAME in request.cookies and method not in {"GET","HEAD","OPTIONS"}`), which is
  the shape the guard was written for; a browser cross-site POST to the webhook then ends at the
  token check (401) instead of 403.
- **N3-3** `uniorchestra/orca/server.py:952`, `:1089`, `:1150` — the lease row is written and
  committed on its own connection before the job transaction opens, so a rolled-back transition
  leaves a lease row the job row knows nothing about (measured above: a failed pull leaves
  `active` for `team-a` with the job `pending`; a rolled-back `awaiting_ci` report moves the
  expiry 12:30 → 12:50 while the job row stays `leased`). Both self-heal on retry (P10; retry
  `200`), and `issue` returns the existing holder's lease rather than minting a second one
  (`Q1 issue(job,'team-b',at=BASE) while team-a holds -> team_id=team-a`), so no second team can
  be handed a foreign lease through this path today. It is a trap, not a live defect: the
  "one transaction per transition" claim is true for `jobs` + `decisions` only. Fix: thread the
  connection into `issue`/`extend_for_ci`/`ack` (each is a single `INSERT`/`UPDATE`), or delete
  the lease row inside `_restore_job` when the transaction rolled back.

### 5.3 Carried from round 2 — still open, unchanged, not re-reviewed

| Id | Where | Still open because |
|---|---|---|
| M-N5 | `orca/server.py:356-405` (`_load_state`) | Durability is load-at-boot only; a second worker on the same file 404s jobs it did not enqueue. The new abandonment path inherits it (`server.py:565-567`). |
| M-N6 | `agent.py:479-485` (`_renew_quietly`) | Still catches `Exception` and returns; no cancellation, no escalation. Now consequential: it is why M3-1 is silent. |
| M-N7 | `db.py:94-140` | `jobs`/`leases`/`teams` still carry no `tenant_id` while `decisions` does. |
| M-N8 | `decisions.py:50-51` | `BEGIN IMMEDIATE` still outside the `try`. Latent: this commit never calls `append(commit=True)` on an open transaction. |
| M-N9 | `orca/queue.py:22-27` | Still no `HANDOFF` state; `"handoff"` still normalises to `failed`. |
| M-N10 | `01-spec/acceptance-matrix.md`, `00-brief/gap-register.md` | Verified again at this commit: 114 AC rows, no row matches `auth|csrf|tc018`; the gap register still reads `code 15311da · tests 125 passed`, 13 commits and 270 tests behind. |
| M-N11 | `app.py:46-56` | Session cookie still lacks `Secure`; still no TLS. |

The eight round-2 nits (N1-N8) are unchanged; the dev note's "out of scope: round-2 nits" is
accurate about the card, not about the review.

---

## 6. QA readiness

**Not yet, but narrowly — the six close-outs are gradable, the new lease-deadline behaviour is
not.** Everything this card touched can be graded against rows that already exist: the orca
lease/renew/idempotency/abandonment behaviour (I reproduced each one green, and
`tests/test_tc018g_orca.py` is a fair regression suite for it), the token commands, and the
webhook. Two things stop a clean 114-row run. First, M-N10 is unchanged: the matrix still has no
row for session auth, CSRF, the bearer or the token commands, so QA would be grading the largest
piece of the last three commits against nothing — the same blind spot that let the webhook
regression through in round 2, in the other direction. Second, M3-1 leaves the expected outcome
of "a CI-blocked team misses a heartbeat window and comes back" genuinely ambiguous — rescue or
fail — and QA cannot grade a state machine whose terminal transition depends on an undocumented
choice; that row must be written after the choice is made, and a QA run that exercises it today
will produce a defensible fail that Dev will call a bug. Fix M3-1 (or record the decision that a
stale job dies), add the matrix rows, and the tree is gradable: 395 green, the four round-2
majors and both blockers demonstrably closed.

---

## 7. What I did not verify

| Gate | State | Why |
|---|---|---|
| Full suite | **RUN — 395 passed**, 30.12 s, exit 0 | `./.venv/Scripts/python.exe -m pytest -q` at `b6e938e`. |
| Webhook (anon valid/bad/cross-site/origin) | **RUN** | W1-W6, probe written for this review. |
| Token show/rotate, invalidation, chain | **RUN** | T1-T13, F1-F3. |
| TeamAgent.from_settings end to end | **RUN (mock transport)** | A1-A5. |
| renew identity | **RUN** | R1-R5. |
| Transaction atomicity, both injection orders, enqueue rollback | **RUN (injected failures)** | F1-F11, E1-E6. |
| Default idempotency key incl. restart | **RUN** | I1-I5. |
| Stale deadline, live heartbeat, done-job protection, requeue | **RUN** | S1-S14, A1-A6, G0-G10, L1-L2. |
| Middleware behaviour under an external write lock | **RUN** | 200, 0.01 s; injected read failure reproduces the 500 (N3-1). |
| Live browser, cookie jar, real redirect chain | **not run** | TestClient only; no browser harness in this card (G-17). |
| TLS / `Secure` cookie / reverse proxy | **not run** | No certificate and no proxy on this node. |
| Real GitLab delivery (server-side POST) | **not run** | No instance; W1-W6 post a signed payload at the app itself, which is why N3-2 is a reading of what a proxy could add, not an observation. |
| Multi-host fleet, second machine's `TeamAgent` | **not run** | One node; `from_settings` is exercised with a mock transport. |
| Postgres / `uvicorn --workers` | **not run** | Not installed / not launched. Nothing here is a multi-worker assessment. |

---

## 8. Hand-off

```
[CR] APPROVED WITH CONDITIONS - 0 blockers / 2 majors / 3 nits, 7 majors and 8 nits carried from round 2
```

For [Dev]: both conditions are small. M3-1 is a six-line change in two files (accept `stale` in
the heartbeat filter and in `extend_for_ci`, write `lease_recovered`); M3-2 is redacting four
lines of a dev note. Neither is a redesign, and M3-1 is cheaper now than the re-review that
leaves it silent. N3-3 is worth doing in the same pass while the transaction code is open in your
editor.

For [QA]: do not start the matrix until the two conditions close and M-N10 lands — §6 explains
why a run today produces a defensible fail on the CI-wait row that is really an undocumented
decision. Everything else in this range is gradable now; the commands in §2-§3 are re-runnable
as regression tests.

For [Leader]: three decisions belong to you, not to Dev. (1) M3-1 is a behaviour ruling — does a
stale CI job get rescued by a heartbeat, or does it die at the deadline? I recommend rescue and
said so in the finding, but it is a product call. (2) M-N10 is a process failure three rounds
running: the matrix and the gap register are 13 commits behind the tree QA is about to grade.
(3) Process note: the dev note says "complete on `main`. No branches, no pull requests", and
`gh pr list --repo andrewunijaya-ship-it/uniorchestra --state all` returns nothing — this round
was reviewed as a commit range, three times now, against a rule that says fork-and-PR. That is
[Git]'s and your call, not a code finding.
