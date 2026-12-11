# UniOrchestra — code review round 2 of `3906d2a..66047ad`

`TC-018R2` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `66047ad`, read-only
Round 1: `2026-12-10-code-review.md` (4 BLOCKER / 23 MAJOR / 9 NIT)
Normative sources: `01-spec/uniorchestra-spec.en.md`, `01-spec/acceptance-matrix.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md`

## Verdict

**CHANGES REQUIRED** — 2 BLOCKER / 11 MAJOR / 8 NIT.

All four round-1 blockers are fixed and I reproduced the fix myself. The new surface is mostly
sound: the session cookie is HMAC-SHA256 over a base64url body, every comparison is
`hmac.compare_digest`, the CSRF token rides inside the signed cookie rather than beside it, the
secret is generated once and never rendered, and the CI-wait/restart work is real — I watched a
2-hour CI wait survive twelve heartbeats and a restart rehydrate an in-flight lease.

What fails review is what the new code **broke and left unproven**:

- the auth middleware intercepted a machine-to-machine endpoint that cannot log in — **the GitLab
  webhook is now dead** (`303 /login` instead of ingest), and the whole test suite missed it
  because every webhook test runs through an authenticated fixture;
- neither secret the fix introduces has a supported way to be read: on a fresh install the
  dashboard is unreachable and no shipped client can authenticate to the orca.

Neither is a style objection; each is reproduced below with my own command.

---

## 1. Scope and evidence

| Item | Value |
|---|---|
| Range reviewed | `3906d2a..66047ad` — 23 files, +2,335 / −119 |
| New product code | `auth.py` (96 lines, new), `orca/leases.py` (+314), `orca/server.py` (+344), `app.py` (+158), `db.py` (+55), `agent.py` (+73), `projects.py`, `settings_store.py`, `decisions.py` |
| Suite run by [CR] | `./.venv/Scripts/python.exe -m pytest -q` → **383 passed, 1 warning, 30.53 s**, exit 0 |
| Suite at round 1 | 361 passed at `3906d2a` (22 new tests) |
| My probes | 4 scripts written for this review, all quoted in §2–§3. I did **not** run `scripts/repro_tc018f.py`; every close-out below is my own command. |
| Not run | live browser, TLS, Postgres, multi-host fleet, real GitLab delivery (§6) |

Findings format: `file:line — what is wrong — why it matters — exact fix`.

---

## 2. Blocker close-out — my own reproduction at `66047ad`

### B-S1 dashboard auth + CSRF — **CLOSED**

```
A1 anon GET /                     -> 303 location=/login
A2 anon POST /settings/gitlab     -> 303 (bounced to login)
A3 auth POST Origin: evil         -> 403 {"detail":"origin is not this host"}
A4 auth POST Sec-Fetch cross      -> 403 {"detail":"cross-site request rejected"}
A5 auth POST wrong csrf           -> 403 {"detail":"invalid CSRF token"}
A6 auth POST no csrf field        -> 403 {"detail":"invalid CSRF token"}
A7 stored host after attacks      -> None | token_set: no
A8 Set-Cookie on /login           -> uniorchestra_session=eyJhdX...FoRI; HttpOnly; Max-Age=86400; Path=/; SameSite=lax
```

Cross-origin form posts are refused even when they carry a valid session cookie (A3/A4), the CSRF
token is bound to the cookie rather than double-submitted, and nothing was written (A7). Three
attack shapes, three 403s. **The defect as reported is closed.** The fix's collateral damage is
B-N1 below, and the plaintext/`Secure` gap is M-N11.

### B-S2 orca auth + team identity — **CLOSED** (one route missed: M-N1)

```
B1 GET /orca/fleet no token      -> 401
B2 GET /orca/fleet bad token     -> 401
B6 result from WRONG team        -> 409 {"detail":"team team-b does not hold the lease for job-..."}
B7 ack from WRONG team           -> 409 {"detail":"team team-b does not hold the lease for job-..."}
```

`ResultIn.team_id`/`AckIn.team_id` are compared with the active lease and refused with 409; an
unauthenticated caller gets 401 on every `/orca/*` route. The route I did **not** find covered is
`/orca/jobs/{id}/renew`, which has no `team_id` at all — see M-N1.

### B-C1 CI-wait lease — **CLOSED** (residual M-N4)

Two hours of 30-minute-TTL CI waiting, 12 heartbeats, no sweep:

```
C1 report awaiting_ci            -> 200 blocked_on_ci lease_expires 2026-01-01T12:30:00+00:00
C3 after 2h of heartbeats        -> tick=[] state=blocked_on_ci lease=active
C4 late CI result accepted       -> 200 state=done

C5 tick at +31min no heartbeat   -> []
C6 state/lease                   -> state=blocked_on_ci lease=stale
C7 late CI result after stale    -> 200 state=done
C8 tick 6h later                 -> []
```

Both halves of the round-1 fix hold: the heartbeat renews (`server.py:683-692`), and the sweep
marks `stale` instead of requeueing (`leases.py:420-455`), so the late result is accepted (C7). The
non-CI path did not regress — a crashed lease requeues exactly once and a second tick is a no-op:

```
I2 tick 1  -> ['job-316c79d95e41']
I3 state/team/lease -> pending / team-b / expired
I4 tick 2  -> []
I6 decision trail -> job_queued, job_routed, lease_issued, lease_expired, job_routed, lease_issued, job_result, job_acked
```

`stale` being terminal with no rescue is M-N4.

### B-C2 durable control plane — **CLOSED** for restart (residual M-N5)

```
D1 before restart fleet -> {'pending':0,'in_flight':1,'blocked_on_ci':0,'done':0,'failed':0,'total':1}
D2 after  restart fleet -> {'pending':0,'in_flight':1,'blocked_on_ci':0,'done':0,'failed':0,'total':1}
D3 job visible after restart -> leased
D4 old lease result accepted -> 200
D5 orca api token stable across restart -> True
```

The round-1 reproduction (restart → empty fleet, 404 on result) no longer happens. The store is
durable for restart, not for a second process (M-N5).

---

## 3. New surface — what I read and what it does

### 3.1 `uniorchestra/auth.py` — sound

- **Algorithm and key**: `HMAC-SHA256(secret, base64url(json))`, `.`-separated, `sort_keys=True`
  so the body is canonical (`auth.py:46-53`). The secret is `operator.token`, 32 random bytes
  from `secrets.token_urlsafe`, created once by `ensure_secret` (`settings_store.py:63-75`) and
  preserved across restarts — I confirmed the same token on a second boot (D5).
- **Constant time**: signature (`auth.py:68`), CSRF (`auth.py:86`), login token (`app.py:136`) and
  bearer (`server.py:1072-1074`) all use `hmac.compare_digest`. No `==` on a secret anywhere.
- **Expiry**: `exp` is enforced against `time.time()` (`auth.py:73-75`); `iat` is carried but
  never checked (absolute 24 h session, no idle timeout — acceptable, noted not blocked).
- **Absent/changed secret**: absent → generated at boot; changed → every existing cookie fails
  `verify_session` (signature mismatch → `None`) and the operator is sent back to `/login`. That
  is the right failure direction. There is **no rotation path** — no command and no route can
  change `operator.token` (N6).
- **Payload**: `{"auth","csrf","iat","exp"}` only. The operator token is not in the cookie, not in
  a template, not in a decision row, and not in any log line — `grep` over every `LOG.*` call in
  `app.py`/`server.py`/`auth.py` returns only the GitLab-host messages, and those still redact the
  token (`app.py:221` and `:230`). Confirmed clean.
- **Tamper**: a payload without `exp` passes the expiry check but still needs the signature, so
  the only effect is a session that does not expire — not reachable without the key. NIT-level.

### 3.2 login route — stated, not blocked

- **Token in URL**: no. `POST /login` takes `token` as a form field (`app.py:129-134`); there is no
  query-parameter or `GET /login?token=` path, and no `Referer` leak of it.
- **Token in form body over plain HTTP**: **yes, in the clear.** The app has no TLS (G-03) and the
  cookie is not `Secure` (A8). See M-N11.
- **Brute force**: no rate limit, no delay, no lockout — 20 consecutive wrong tokens returned 20 ×
  `401` (A11). The mitigation is entropy, not the control: the token is 43 base64url characters
  (~256 bits), so online guessing is infeasible. I raise this as N8, not a blocker.

### 3.3 `db.SCHEMA` additions

```
H jobs       tenant_id=NO  cols=[job_id, correlation_id, subject, required_capabilities,
                                model_tier, routed_team_id, state, team_id, attempts, result,
                                acked, ci_reported, decisions_recorded, idempotency_key,
                                created_at, updated_at]
H leases     tenant_id=NO  cols=[job_id, team_id, lease_id, issued_at, expires_at, renewed_at,
                                status, accepted, released_at]
H teams      tenant_id=NO
H decisions  tenant_id=YES
H lease index list -> ['idx_leases_status', 'sqlite_autoindex_leases_1']
```

- **`tenant_id`**: absent from all three new tables while `decisions` has it (M-N7). The orca is a
  shared control plane: one `jobs` table serves every project, so cross-project isolation cannot be
  expressed on the dispatch path at all.
- **Lease uniqueness**: `job_id` is the PRIMARY KEY of `leases` (`db.py:113`) — `UNIQUE(job_id)`
  holds, two teams cannot hold one job (a second `issue` upserts the row, replacing the holder).
- **Timestamps**: `_iso` (`server.py:153`) writes second-precision UTC for `jobs`/`teams`;
  `_stamp` (`leases.py:237-239`) writes microsecond UTC for `leases`. Both are tz-aware UTC
  (`utcnow()` → `timezone.utc`), so the answer to "are they UTC" is yes; the two formats in one
  database are N5.
- **Indexes**: `idx_leases_status(status, expires_at)` exists but `sweep` selects all `active`
  rows and compares `expires_at` **in Python** (`leases.py:425-433`), so the index's second column
  is never used (N4).

### 3.4 orca persistence — **not** one transaction per transition

`_persist_job` opens its **own** connection and commits (`server.py:382-450`); `_decide` opens
**another** (`server.py:503-520`). Each state change is therefore three separate transactions:
transported pipeline rows, then the job row, then the `ORCA/job_result` row. I proved the split by
injecting a single failure into `decisions.append` during `enqueue`:

```
F1 enqueue with decisions.append failing -> raised OperationalError disk I/O error (injected)
F2 jobs rows persisted -> [{'job_id': 'job-c52e2000ed73', 'state': 'pending'}]
F3 decision rows       -> 0   (state written without its audit row)
```

Same shape in `report_result`: `meta.decisions_recorded = True` is set at `server.py:876`
**before** the job row and the `job_result` row are written (`server.py:887-913`), so a failure
leaves a completed job whose chain has no terminal row and whose retry is refused by
`if meta.result is not None: 409`. This is round-1 M-D1, re-created in the opposite direction
(M-N2).

**Double issue under concurrent pulls**: within one process `pull` holds `self._lock` and
`leases.issue` returns the live lease rather than minting a second one, so the answer is **no**
double issue. Across two processes on one file, both hold the job in memory and both are served —
but with the *same* `lease_id`, i.e. duplicate delivery to one team, not a second lease:

```
P1 process-1 pull -> 200 job-8f05ce230c97#aefe207bb9ee
P2 process-2 pull -> 200 job-8f05ce230c97#aefe207bb9ee
P3 lease rows     -> [('job-8f05ce230c97','team-a','job-8f05ce230c97#aefe207bb9ee','active')]
```

**No test proves any of this.** There is no concurrent-pull test in the tree — the idempotency of
`issue` is incidental, not asserted.

### 3.5 `agent.py` renewal — runs during execution, but failure is silent

The executor runs on a worker thread and the calling thread's join loop renews on the heartbeat
interval while it is alive (`agent.py:434-490`), so renewal is not restricted to between
operations. That part is right. Failure handling is not — M-N6:

```
K1 renew attempts during a long executor -> 5
K2 result still returned after every renewal failed -> True
K3 no exception raised, no cancellation, no escalation -> only a warning log
```

`_renew_quietly` (`agent.py:426-432`) swallows every exception, including a 401 (token rotated) and
a 409 (lease already stale). The agent keeps working on a lease it no longer holds; the sweep
requeues to a second team, and the first team's result is then rejected with 409 while the work is
discarded.

### 3.6 `projects.set_active` / `save_settings` — both genuinely atomic

- `set_active` (`projects.py:180-205`): `started = not conn.in_transaction` → `BEGIN IMMEDIATE` →
  flag `UPDATE` → `decisions.append(..., commit=False)` → one `commit()`, with `rollback` in the
  handler. Both rows or neither. Read the code, not the test name — it holds.
- `save_settings` (`app.py:185-236`): the probe is now network-only (`probe_account`,
  `projects.py:23-45` returns before any write), `_upsert_account`/`_sync_projects` no longer
  commit internally (`projects.py:97-136`), and account + projects + link decision + token are
  committed once at `app.py:217`. The M-D2 window is closed on the normal path. The
  `except TypeError`/`"commit" in str(exc)` fallback at `app.py:198-205` re-runs `link_account`
  from scratch (double probe) and, on a legacy linker, commits the link before the token — N7.
- Not fixed: the failure handlers still call `decisions.append` before raising (`app.py:221-226, 229-232`), so a locked database turns the intended `400` into a `500` (round-1 M-E4).

### 3.7 Test hygiene — the shared fixture is legitimate, and that is the problem

`tests/conftest.py:61-100` performs a **real** login: `GET /login` → scrape `csrf_token` → `POST
/login` with the operator token read from `settings`. No dependency override, no
`monkeypatch` of the middleware, no forged cookie. It authenticates exactly as an operator would,
so the auth tests are meaningful. But: it also means every test that touches a route now passes
through a session a **machine cannot have**, which is precisely how B-N1 slipped through — all nine
`tests/test_webhook.py` cases use this fixture (`:17-86`).

---

## 4. New findings

### 4.1 BLOCKER

**B-N1** `uniorchestra/app.py:27` (`PUBLIC_PATHS`) + `:77-115` (middleware) — the auth middleware
protects every path except `/healthz` and `/login`, so `POST /webhooks/gitlab` — the inbound GitLab
delivery, which authenticates with its own `X-Gitlab-Token` shared secret (`app.py:375-383`, present
before this card) — is now redirected before its handler runs:

```
W1 GitLab webhook, correct secret, no session -> 303 /login
W2 following the redirect -> 200 <!doctype html> ... (the login page)
```

GitLab cannot hold a session cookie, so **every webhook delivery fails** and the entire ingest path
(poller alternative, `events.ingest`, duplicate suppression, `AC-P2-01/02` correlations) is dead in
any real deployment. The suite is green because all nine webhook tests use the logged-in `client`
fixture — the regression is invisible to the tests that were supposed to cover it.
Fix: add `/webhooks/gitlab` to `PUBLIC_PATHS` (`app.py:27`) so its own `X-Gitlab-Token` check is the
authority, keep the cross-site POST rejection for it (GitLab sends no `Origin`, so the
`Sec-Fetch-Site`/`Origin` branch must not reject it), and add
`tests/test_webhook.py::test_webhook_accepts_an_unauthenticated_delivery_with_a_valid_secret` that
uses `anon_client`, plus the mirror case (bad secret → 401, not 303).

**B-N2** `uniorchestra/app.py:63-69` + `settings_store.py:20-21` + `__main__.py:33-72` — the fix
introduces two secrets and no supported way to obtain either. `operator.token` is generated on first
boot and "never exposed by `public_view`, a template or an API response" (dev notes `:10-11`);
`__main__.py` has no `token` subcommand, `serve` prints nothing (`__main__.py:69-72`), and the login
page tells the operator the value "is stored in this instance's settings" — which per the same
design cannot be read from any interface. The only working read path in the whole repo is the test
helper (`tests/conftest.py:59-66`). Result: a fresh install reaches `/login` and cannot proceed;
`orca.api_token` has the same problem, and `TeamAgent` has no code path that reads it
(`agent.py:316-328` takes an injected client and nothing constructs one) — so the only shipped
client cannot authenticate to the only shipped server on a second host.
Fix: `python -m uniorchestra token show [--db ...]` printing `operator.token` and `orca.api_token`,
and `python -m uniorchestra token rotate --which operator|orca`; document both on the login page
and in the gap register. Six lines of argparse and two `settings_store.set_value` calls.

### 4.2 MAJOR

- **M-N1** `uniorchestra/orca/server.py:1147-1149` (route) and `:810-834` (`OrcaService.renew`) —
  `POST /orca/jobs/{id}/renew` takes no `team_id` and never compares the caller to the lease
  holder, while `result` and `ack` both do. Reproduced:

  ```
  B8 renew with NO team identity -> 200 {"lease":{...,"team_id":"team-a",...}}
  ```

  Any bearer holder — including a second team, and including a client that guesses a job id — can
  extend another team's lease indefinitely, which also defeats the crash path: a dead team's job
  can be kept alive forever and never swept to another team. Fix: `RenewIn(team_id)` on the route,
  `service.renew(job_id, team_id=...)`, and the same 409 on mismatch as `report_result`.

- **M-N2** `uniorchestra/orca/server.py:382-450` (`_persist_job`) + `:503-520` (`_decide`) +
  `:875-876` — a job transition and the decision row that explains it are committed on two
  different connections, and `decisions_recorded` is set before either write. Proven at §3.4 (F1-F3).
  Why it matters: the commit's subject line claims to close the transaction blockers, and the
  2.G/`why` chain is the product's only audit surface; a completed job with no `job_result` row
  cannot be retried (`409 result already recorded`). Fix: one connection per request — pass the
  `sqlite3.Connection` into `_persist_job(conn, meta)` and `_decide(conn, ...)`, `BEGIN IMMEDIATE`,
  write the state row, append the decision with `commit=False`, then a single `commit()`; set
  `decisions_recorded` last, after the commit.

- **M-N3** `uniorchestra/orca/server.py:708` — `idempotency_key = (body.idempotency_key or "").strip()
  or None`, so de-duplication only happens when the caller opts in; nothing in the product sends one
  (`grep -rn idempotency_key uniorchestra/` → only `server.py`/`db.py`). Round-1 M-C4 asked for a
  default derived from the job identity. Reproduced:

  ```
  E1 same correlation, no key -> job-7fe9d6bd9895 vs job-d3afda18618a distinct=True
  E2 same key                -> job-609a82e49b56 vs job-609a82e49b56 distinct=False
  ```

  A retried submit after a timeout still duplicates the work; the dev note's "M-C4 … `first_id ==
  second_id`" is true only for the explicit-key case the repro script passes. Fix:
  `key = body.idempotency_key or f"{body.correlation_id}:{','.join(sorted(body.required_capabilities))}"`.

- **M-N4** `uniorchestra/orca/leases.py:420-455` — a `stale` lease is terminal: `sweep` only selects
  `status = 'active'`, and nothing else moves a stale lease, so a CI-blocked job whose team died is
  never requeued, never failed and never expires (`C8 tick 6h later -> []`). There is no operator
  route to fail or requeue a job (routes: register/heartbeat/jobs/pull/renew/result/ack/fleet/job).
  US-0.0.3's "in-flight work continues" is met; "a job always reaches a terminal state" is not.
  Fix: give `stale` a deadline (e.g. 2 × `DEFAULT_CI_TTL`) after which `sweep` fails the job with
  `ORCA/job_abandoned` + alert, or a `POST /orca/jobs/{id}/abandon` route; either way a stale job
  must not be able to sit forever.

- **M-N5** `uniorchestra/orca/server.py:299-370` (`_load_state`) — durability is load-at-boot only;
  there is no read-through. A second service instance on the same file that booted before a job was
  enqueued can neither see nor serve it:

  ```
  J1 enqueued on worker 1  -> job-7944f0271fd1
  J2 worker 2 GET job      -> 404
  J3 worker 2 pull         -> 204 (no work, though a job exists)
  J4 worker 2 fleet        -> {'pending':0,...,'total':0}
  J5 worker 1 fleet        -> {'pending':1,...,'total':1}
  J7 worker 2 result       -> 404 {"detail":"unknown job: ..."}
  ```

  Under `uvicorn --workers N` — a normal deployment — every request that lands on a worker other than
  the one that enqueued the job gets a 404/204, and two workers can deliver the same job twice
  (§3.4). Nothing enforces `--workers 1`, and nothing says so. Fix: on a 404 in `job_detail`/
  `_find_pull_candidate`, re-read the `jobs`/`leases` rows for that id (or reload the whole map
  under an mtime check), and document/assert single-worker operation until the queue itself is
  authoritative.

- **M-N6** `uniorchestra/agent.py:426-432` — `_renew_quietly` catches `Exception`, logs a warning and
  returns; the executor is not cancelled and the failure is never escalated. Proven at §3.5 (K1-K3,
  five failed renewals, result returned anyway). Consequence: the lease expires mid-execution, the
  sweep requeues to a second team, and the first team's completed work is rejected as 409 — the same
  outcome round-1 M-C3 was raised to prevent. Fix: count consecutive failures; on the first 401/409
  or after 2 network failures, set `self._cancelled = True`, stop the executor, and report the job
  as failed with a decision row instead of pretending the lease is healthy.

- **M-N7** `uniorchestra/db.py:94-140` — `jobs`, `leases` and `teams` carry no `tenant_id` while
  `decisions` does (H table, §3.3). One control plane serves every project; AC-P5-07's tenant
  requirement is unexpressible on the dispatch path, and the fleet view cannot be scoped. Fix: add
  `tenant_id TEXT NOT NULL DEFAULT 'default'` to all three tables, index `(tenant_id, state)` on
  `jobs`, carry it in `JobIn`/`JobMeta`/`TeamRegistrationIn`, and filter `_find_pull_candidate`,
  `fleet` and `job_detail` by it.

- **M-N8** `uniorchestra/decisions.py:50-51` — unchanged from round 1 (M-E1): `if commit: conn.execute("BEGIN IMMEDIATE")`
  is still **outside** the `try` at `:52`. Reproduced on this host:

  ```
  G1 append on open transaction -> OperationalError: cannot start a transaction within a transaction
  G2 append on open transaction -> OperationalError: cannot start a transaction within a transaction
  G3 append(commit=False) after rollback -> ok
  ```

  The connection is left mid-transaction and every later append on it fails the same way. It is
  latent only because today's call sites write first (which acquires the write lock) — the new
  `commit=False` mode makes "append first, write after" much easier to write. Fix: move the
  `BEGIN IMMEDIATE` inside the `try`, `except: conn.rollback(); raise`, and add
  `if commit and conn.in_transaction: raise RuntimeError("append() needs a fresh transaction")`.

- **M-N9** `uniorchestra/orca/queue.py:21-30` + `uniorchestra/orca/server.py:173-180` — still no
  `HANDOFF` state: `JobState` has five members, and `_normalise_result_status` maps `"handoff"` into
  `FAILED`. US-1.4.68's third terminal and `AC-P1-05`'s human hand-off remain indistinguishable
  from a crash, and now the `jobs.state` column persists that wrong value durably. Fix: add
  `HANDOFF = "handoff"` to `JobState` and `TERMINAL_STATES`, stop folding it in
  `_normalise_result_status`, and let `_persist_job` write it.

- **M-N10** `projects/uniorchestra/01-spec/acceptance-matrix.md` + `00-brief/gap-register.md` — the
  matrix has **114 AC rows and not one** references `test_tc018f_*`, auth, CSRF or the bearer, so the
  largest change of the card is untraceable against the 114-AC matrix QA is about to grade
  (`grep -n "auth\|csrf\|tc018f"` → no match). The gap register still says `code 15311da · tests 125
  passed` — 13 commits and 258 tests behind this tree (round-1 M-SC3, unchanged). Fix: add matrix
  rows for the two new controls (session auth + CSRF; orca bearer + team identity) naming the
  `test_tc018f_*` functions, and regenerate `gap-register.md` at `66047ad` before QA starts.

- **M-N11** `uniorchestra/app.py:46-53` — the session cookie is `HttpOnly; SameSite=lax` but not
  `Secure`, and the app still has no TLS, so `POST /login` puts the operator token and then a
  24-hour replayable session cookie on the wire in clear text. G-03 covers the GitLab token; it does
  not cover the new session, which is a full dashboard takeover for anyone on the path (and the
  path includes any plain-HTTP reverse proxy in front). Fix: `secure=request.url.scheme == "https"`
  on `set_cookie`, refuse `--host` values that are not loopback unless `--tls` is configured, and
  amend G-03 to name the session cookie.

### 4.3 NIT

- **N1** `uniorchestra/orca/server.py:1068-1079` — the bearer guard only covers `/orca/*`, so
  `/openapi.json` and `/docs` are open (`B3 GET /openapi.json no token -> 200`) and publish the full
  route and model schema, including `ResultIn.team_id`. Fix: `if not path.startswith("/orca/") and
  path in {"/openapi.json","/docs","/redoc","/docs/oauth2-redirect"}: return 401`.
- **N2** `uniorchestra/orca/server.py:683-692` — every heartbeat walks every job in the fleet and
  issues one `SELECT` per CI-blocked job (`self.leases.get`), inside `self._lock`, with a
  `_persist_team` write on top. At 10³ jobs that is 10³ queries per heartbeat per team. Fix: one
  query — `SELECT job_id FROM leases WHERE team_id = ? AND status = 'active'` — then extend only the
  rows whose job state is in `AWAITING_CI_STATES`.
- **N3** `uniorchestra/orca/server.py:305-317` — job rows are not wrapped in the `try` that guards
  team rows, so one unreadable `jobs.state` (or a `ValueError` from `JobState(...)`) aborts
  `_load_state` and the whole control plane fails to boot. Fix: guard per row like the team loop and
  log the skipped job id.
- **N4** `uniorchestra/orca/leases.py:425-433` — `sweep` compares `expires_at` in Python, so
  `idx_leases_status(status, expires_at)` is never used for the range. Fix: `WHERE status='active'
  AND expires_at <= ?` and parse only the rows returned.
- **N5** `uniorchestra/db.py` — `jobs`/`teams` timestamps are second-precision `_iso`, `leases`
  are microsecond `_stamp`; both UTC, two formats. Fix: one writer helper, second precision
  everywhere (leases need none).
- **N6** `uniorchestra/settings_store.py:20-21` — no rotation path for either secret (see B-N2); a
  leaked token can only be replaced by editing the database by hand, which is also the only way to
  read it. Fix: covered by B-N2's `token rotate`.
- **N7** `uniorchestra/app.py:198-205` — using `except TypeError` + `"commit" in str(exc)` to detect a
  legacy `link_account` signature is fragile: a genuine `TypeError` raised inside `link_account`
  whose message contains "commit" re-runs the whole call (second probe, second write attempt), and
  the legacy branch commits the link before the token, reopening the M-D2 window. Fix: call
  `probe_account` + `link_account(..., commit=False)` only; drop the fallback and update the one
  test that injects an old signature.
- **N8** `uniorchestra/app.py:129-150` — no rate limit or delay on `/login` (20 × 401, A11). Low risk
  because the token is ~256 bits, recorded so nobody reads the absence as protection.

---

## 5. QA readiness

**Not ready to grade 114 rows.** Two blockers invalidate the result rather than complicate it. (1)
B-N1: the webhook ingest path returns `303 /login` for a machine caller, so every row that depends
on an inbound GitLab event — the pipeline/decision ingestion rows behind `AC-P2-01`, `AC-P2-02` and
everything `why`/`timeline` fold from — would be graded against a tree in which the event can never
arrive; QA would either fail rows that are code-correct or, worse, pass them by driving the API with
a logged-in client and reproduce exactly the blind spot that hid the regression. (2) B-N2: QA cannot
authenticate to the dashboard through any supported interface, so the dashboard rows can only be
graded by reaching into the SQLite `settings` table the way the tests do — which is evidence about
the tests, not the product. Beyond those, M-N4 (a stale CI job never terminates) and M-N5 (a second
worker cannot see a job) mean any multi-team or restart scenario in the matrix will produce results
that depend on which worker answered; grade those only after the fixes, and only single-process.
Once B-N1 and B-N2 are closed, the tree is otherwise gradable: the suite is green at 383, the four
round-1 blockers are demonstrably closed, and the auth/CSRF/bearer controls hold under the three
attack shapes I ran.

---

## 6. What I did not verify

| Gate | State | Why |
|---|---|---|
| Full suite | **RUN — 383 passed**, 30.53 s, exit 0 | `./.venv/Scripts/python.exe -m pytest -q` at `66047ad`. |
| Auth/CSRF attack shapes | **RUN** | A1-A11, probe written for this review. |
| Orca auth + team identity | **RUN** | B1-B8. |
| CI-wait, stale, requeue | **RUN** | C1-C8, I1-I6 with an injected clock. |
| Restart durability | **RUN** | D1-D5, two `create_orca_app` instances on one file. |
| Transaction atomicity | **RUN (injected failure)** | F1-F3 with `decisions.append` patched to raise. |
| Multi-process behaviour | **RUN (two instances, one file)** | J1-J8, P1-P4. Not run: real `uvicorn --workers`. |
| Webhook reachability | **RUN** | W1-W3. |
| Browser behaviour (real redirect chain, cookie jar) | **not run** | TestClient only; no browser harness in this card (G-17). |
| TLS / `Secure` cookie / reverse proxy | **not run** | No certificate and no proxy on this node; M-N11 is code-read plus the observed `Set-Cookie`. |
| Live GitLab delivery | **not run** | No token or instance; W1-W3 used a signed payload against the app itself. |
| Postgres | **not run** | Not installed. Nothing here is a Postgres assessment. |
| Multi-host fleet (agent on another machine) | **not run** | One node; the `orca.api_token` provisioning question (B-N2) is read from the code, not exercised. |

---

## 7. Hand-off

```
[CR] changes-requested - 2 BLOCKER, 11 MAJOR, 8 NIT (383 tests passed on this host; B-S1/B-S2/B-C1/B-C2 all closed by my own reproduction)
```

For [Dev]: B-N1 is a one-line `PUBLIC_PATHS` change plus the `anon_client` test that would have
caught it; B-N2 is an argparse subcommand. Both are cheaper than the re-review they cost otherwise.
M-N2 and M-N8 are the same defect class from two directions — fix them together by threading one
connection through `_persist_job`/`_decide`.

For [QA]: the four round-1 blockers now pass; do not start the matrix until B-N1 and B-N2 are closed
(§5). The reproduction commands in §2 are re-runnable as regression tests.

For [Leader]: B-N2 is an operational decision as much as a code one — if the owner is expected to
hold `operator.token` out-of-band, say where; otherwise the product has no first-run story. M-N7
(no `tenant_id`) is a scope question against AC-P5-07 for this phase.
