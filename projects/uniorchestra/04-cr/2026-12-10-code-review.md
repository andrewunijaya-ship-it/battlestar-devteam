# UniOrchestra — code review of `e29cdf8..3906d2a`

`TC-018` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `3906d2a`, read-only
Normative sources: `01-spec/uniorchestra-spec.en.md`, `01-spec/acceptance-matrix.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md`, `00-brief/decisions-owner-2026-12-10.md`

## Verdict

**CHANGES REQUIRED** — 4 BLOCKER / 23 MAJOR / 9 NIT.

The pure cores (`team_patch`, `team_review`, `ledger`, `recon`, `orca/queue`+`router`+`leases`) are
well built and honestly documented: frozen records, parameterised SQL, an append-only ledger with no
mutator, a hash-chained decision log whose chain survived a two-process concurrency probe. What fails
review is the **transport and state layer around them**: the orca service keeps its entire fleet in
memory, its leases expire while a job is legitimately waiting on CI, its API authenticates nobody, and
the dashboard's most privileged write (the GitLab token) is an unauthenticated form POST that any web
page the operator visits can fire. None of that is a style objection; each one is reproduced below with
the command or the line that shows it.

---

## 1. Scope

| Item | Value |
|---|---|
| Range | `e29cdf8..3906d2a` (15 commits, TC-001/TC-003 → TC-017) |
| Files changed | 92 (74 Python, 33 under `tests/`) |
| Lines | +18,723 / −32 |
| Product source under review | 12,435 lines across `uniorchestra/` (36 modules) |
| Suite run by [CR] | `./.venv/Scripts/python.exe -m pytest -q` → **361 passed, 1 warning, 23.12 s**, exit 0 |
| Suite claims elsewhere | dev notes "258"; gap register "125 passed" @ `15311da`; matrix 361 |

The 361 is what I observed on this host at this commit; it matches the matrix, not the dev notes.
The gap register is six commits and 236 tests behind the tree under review (finding SC-3).

Not reviewed (out of role or unavailable): GitLab write path, TLS, Postgres, browser behaviour — §4.

---

## 2. Verdict per area

Format: `file:line — what is wrong — why it matters — exact fix`. Rank BLOCKER / MAJOR / NIT.

### 2.1 security — 2 BLOCKER, 2 MAJOR, 2 NIT

- **B-S1** `uniorchestra/app.py:46-325` (every route) and `:76-133` (the three form POSTs) —
  there is no authentication and **no CSRF defence** anywhere in the application: `grep -rn
  "Depends\|middleware\|add_middleware\|HTTPBasic\|Bearer" uniorchestra/` returns **zero** hits.
  `POST /settings/gitlab` (76), `POST /projects/{id}/toggle` (111) and `POST /projects/sync` (123)
  accept a cross-origin form post. G-01 records "no authentication … the port is bound to
  127.0.0.1 by default; that is the entire control" — that control does not survive a browser:
  any page the operator visits can POST a hidden form to `http://127.0.0.1:8000/settings/gitlab`
  with `host=<attacker gitlab>&token=<attacker token>`; the probe succeeds (it is a valid token for
  that host), `save_gitlab` stores it, and from then on the product observes and records **the
  attacker's** GitLab data while the operator's token is gone. Loopback is not an origin boundary
  and the app has no origin check.
  Fix (smallest correct): reject any `POST` whose `Sec-Fetch-Site` is `cross-site` (or whose `Origin`
  is present and not this host) in one `@app.middleware("http")`, and add a session cookie + login
  before the port is reachable from anything but the local operator.

- **B-S2** `uniorchestra/orca/server.py:785-887` — the orca control API has no authentication **and
  the result/ack routes carry no team identity**: `POST /orca/jobs/{id}/result` (855) takes only a
  body, `report_result` (575-651) never compares the caller to `lease.team_id`. Any process on the
  host can `POST /orca/teams/register` (785) to join the fleet, `POST /orca/jobs/pull` (839) to read
  job subjects and take work, or `report_result` any leased job as done. The dashboard token
  (G-02) is a different exposure; **this one is not in the gap register at all** — the register only
  lists "auth on the orca API" as a Phase-2 *missing item* while TC-014 shipped the service.
  Fix: shared bearer token read from `settings` and required by every `/orca/*` route; add
  `team_id` to `ResultIn`/`AckIn` and assert `lease.team_id == body.team_id` (409 otherwise).

- **M-S3** `uniorchestra/app.py:247,252-255` + `uniorchestra/decisions.py:86-97` — the webhook reads
  the entire body into memory before any limit (`await request.body()`), has no rate limit, and
  **every rejected request appends a hash-chained row** (`reason_code="webhook_rejected"`). An
  unauthenticated caller can therefore grow the `decisions` table without bound, and the dashboard
  calls `verify_chain` — a full-table scan with a SHA-256 per row — on **every** page load
  (`app.py:53`). The attack is a self-inflicted slow dashboard, not just log noise.
  G-04 records "no rate limiting or body-size cap"; the `verify_chain`-per-request cost is new.
  Fix: check `Content-Length` against a cap (e.g. 1 MiB) before reading, token-bucket per peer IP,
  and count rejections in a counter row instead of appending to the chain.

- **M-S4** `uniorchestra/app.py:245-271` + `uniorchestra/events.py:30-34` — no replay window. The
  event uuid is the `X-Gitlab-Event-UUID` header when present, else `sha256(body)`; a captured
  payload reposted with one extra key is a **new** uuid and is ingested as a new observation.
  G-05 is open and correctly described; the code has not changed since.
  Fix: reject payloads whose `object_attributes.updated_at` (or a signed timestamp header) is older
  than N minutes, and keep a short seen-set of body hashes independent of the uuid.

- **N-S5** `uniorchestra/app.py:105-106` + `uniorchestra/settings_store.py:39-40` — the webhook
  secret cannot be cleared: a blank field arrives as `None` and `save_gitlab` then keeps the old
  value. An operator who wants to rotate to "no secret" cannot, and does not learn that.
  Fix: send a sentinel (`__clear__`) or add an explicit "clear secret" checkbox that writes `''`.

- **N-S6** `uniorchestra/gitlab.py:73` — the token is a `PRIVATE-TOKEN` header on **every** request
  including a plain-`http` host, and `save_settings` accepts any `host` string
  (`app.py:81`). G-03 records "HTTP only, no TLS"; the code does not enforce the stated mitigation.
  Fix: refuse a non-`https://` host unless it resolves to loopback, at `save_settings` time.

### 2.2 error handling — 0 BLOCKER, 5 MAJOR, 1 NIT

- **M-E1** `uniorchestra/decisions.py:44` — `conn.execute("BEGIN IMMEDIATE")` sits **outside** the
  `try` that starts at line 45, so a failure to begin is never rolled back and the caller's
  connection is left mid-transaction. Reproduced on this host:

  ```
  1) append after an uncommitted write on the same connection:
     OperationalError: cannot start a transaction within a transaction
  2) every later append on that connection: same error (connection poisoned)
  3) the caller's earlier write is neither committed nor rolled back
  ```

  Every write path in the product funnels through this function. Today all call sites happen to
  `commit()` first (`events.py:142`, `projects.py:150`, `poller.py:293`), so the defect is latent —
  the first future caller that writes and then appends loses its work with a misleading
  `OperationalError`.
  Fix: move `BEGIN IMMEDIATE` inside the `try`, `except: conn.rollback(); raise`, and guard with
  `if conn.in_transaction: raise RuntimeError("append() needs a fresh transaction")`.

- **M-E2** `uniorchestra/agent.py:478-486` — the team loop catches every control-plane error and
  sleeps exactly `poll_every` (default 1 s), forever. A down orca or an expired token means one
  request per second per team with no backoff, no jitter and no escalation.
  Fix: exponential backoff (`min(60, 2**failures)`, jittered), reset on the first 2xx.

- **M-E3** `uniorchestra/agent.py:435-448` — the executor is wrapped correctly (a raising executor
  becomes `status="failed"`, `:437-443`), so a failing executor does **not** hold the lease. The
  failure that does is `self.report` (`:445`): it raises `AgentError` out of `run_once`, the result
  is discarded, and the job stays `leased` until the TTL sweeps it and a **second** team re-executes
  the whole pipeline. Nothing retries the result.
  Fix: keep `(job_id, result)` on the agent and retry `report` on the next cycle before pulling new
  work; only drop it after a terminal 4xx.

- **M-E4** `uniorchestra/app.py:98-103` — inside the failure handler the code appends a decision row;
  if that append raises (SQLite write lock, as in E1) the intended `400` becomes a `500` and the
  scope/token message is lost. Same shape at `:93-96`.
  Fix: `try: decisions.append(...) except Exception: LOG.exception(...)` then raise the
  `HTTPException` unconditionally.

- **M-E5** `uniorchestra/poller.py:196-197` + `:174` — an object that fails conversion
  (`KeyError/TypeError/ValueError/AttributeError`) is **skipped silently** and `_ingest_object` still
  returns its `updated_at`, so the cursor advances past it. The object is never retried and no row
  records that it was dropped. One bad payload shape is a permanent hole in the decision log.
  Fix: append a `POLL/object_skipped` decision with the object id and error, and return `None` for
  that object so the cursor does not move past an unconverted item.

- **N-E6** `uniorchestra/events.py:143-148` — the duplicate branch answers `{"status":"duplicate"}`
  for both "the same event was redelivered" and "a different payload reused the same uuid"
  (possible when the header is absent). The audit cannot tell retry from collision.
  Fix: include `payload_hash_matches: bool` in the response/decision.

### 2.3 concurrency — 2 BLOCKER, 4 MAJOR, 2 NIT

- **B-C1** `uniorchestra/orca/leases.py:178-190` (sweep) + `:19-20` (`DEFAULT_CI_TTL`) +
  `uniorchestra/orca/queue.py:134-149` (spillback) + `uniorchestra/orca/server.py:595-596` — a job
  legitimately waiting on CI is expired like a crashed one, requeued and re-dispatched, and then
  **refuses its own CI result**. Reproduced end-to-end through the HTTP app:

  ```
  state after pull: leased
  report awaiting_ci: 200 blocked_on_ci lease expires 09:30:00
  tick at +31 min -> expired ['job-be17573c8b95']
  state after tick: pending | lease: expired
  late CI result: 409 {"detail":"job job-be17573c8b95 is pending, not leased"}
  decisions: job_queued, job_routed, lease_issued, job_result, lease_expired, job_routed
  ```

  Two defects feed this. (a) `sweep` treats `blocked_on_ci` exactly like an in-flight job — but
  `AC-P1-14` and US-1.4.72 define AWAITING_CI as a *wait*, not a crash, and US-0.0.3 scopes requeue
  to "a team crash or OS reboot". (b) `uniorchestra/orca/server.py:446-455` — the heartbeat updates
  only the registry; it never calls `renew`/`extend_for_ci`, although US-1.11.2 and A-4.4 require
  the 30-minute CI lease to be renewed **by the 30-second heartbeat**. So the CI wait always dies at
  30 minutes, the work already done is discarded, and a second team runs the pipeline again.
  Fix: (a) `sweep` skips leases whose job state is in `AWAITING_CI_STATES` and marks them stale with
  an alert instead of requeueing; (b) `OrcaService.heartbeat` calls `self.leases.extend_for_ci(...)`
  when the team holds an active lease for a CI-blocked job.

- **B-C2** `uniorchestra/orca/server.py:12-18, 262-279` — the whole control plane (registry, queue,
  leases, job metadata) is process memory; only the decision log is in SQLite. Reproduced:

  ```
  before restart: job leased to t2, lease active
  after  restart: fleet totals {pending:0, ... total:0}
                  POST /orca/jobs/pull          -> 404 (team unknown)
                  POST /orca/jobs/<id>/result   -> 404 {"detail":"unknown job: ..."}
  ```

  An orca restart (or crash, or `--reload`) therefore destroys every in-flight job, silently: the
  team's result is rejected, the decision log keeps `lease_issued` with no terminal row, and the 2.G
  view shows a job that will never end. US-0.0.3 requires the opposite — "an orca outage stops new
  dispatch while in-flight work continues". G-06 records SQLite/leases as a Phase-2 limitation, but
  it records the *scale* limit, not "restart loses the fleet"; that sentence needs to be in the
  register.
  Fix: implement the existing `LeaseStore` protocol against the same SQLite file (a `jobs` +
  `leases` table, `issue/renew/extend_for_ci/sweep/ack` as written) and load `self.jobs` from it at
  boot. The protocol boundary was designed for exactly this change.

- **M-C3** `uniorchestra/agent.py:422-448, 396-403` — `run_once` never renews the lease while the
  executor runs. Any job longer than the 30-minute TTL is swept mid-execution and re-dispatched to a
  second team (see B-C1's mechanism) — two teams on one job. `TeamAgent.renew` exists and is never
  called.
  Fix: renew before invoking the executor and every `ttl/3` from a small watchdog thread, or state
  the TTL as a hard execution deadline and fail the job before it is exceeded.

- **M-C4** `uniorchestra/orca/server.py:457-496, 470` — `POST /orca/jobs` is **not** idempotent for a
  repeated enqueue. Reproduced: same `correlation_id` twice → two job ids, two `job_queued` rows, and
  (once a team qualifies) both routed and dispatched:

  ```
  same correlation again -> 200 job-552a1f40a874  distinct job: True
  decisions: job_queued, no_team, job_queued, job_routed, job_queued, job_routed, lease_issued
  ```

  Retrying a submit after a timeout duplicates the work. The 409 "no team" response also creates a
  job as a side effect, so a client that retries on 409 doubles it again.
  Fix: accept a caller `idempotency_key` (default `correlation_id`+capability set); if a non-terminal
  job already exists for that key, return it with 200 and write no new row.

- **M-C5** `uniorchestra/orca/server.py:282-301, 478-491` — every decision row is written **inside**
  `self._lock`, and `decisions.append` can block for the full 30 s SQLite timeout. The poller is a
  separate process against the same file, so one long poll commit freezes the entire control plane:
  no heartbeat, no pull, no ack.
  Fix: collect the row under the lock and append after releasing it, or give the orca its own
  connection with a short `busy_timeout` and a bounded retry.

- **M-C6** `uniorchestra/orca/server.py:892-894` + `uniorchestra/__main__.py:38-78` — nothing runs the
  dispatcher. `tick` is only a Python function, `__main__.py` has **no** `orca` subcommand, and
  `scripts/` contains only `seed_demo.py`: a deployment of this tree has no way to start the control
  plane or the expiry sweep. `docs/dev-notes-TC-014.md:136-137` admits it ("a production deployment
  still needs a scheduler loop"); the gap register does not list it.
  Fix: `python -m uniorchestra orca --port 8001` that serves `create_orca_app` and runs `tick` on a
  timer; add the register row now, not at the next card.

- **N-C7** `uniorchestra/orca/queue.py:188-190` — `_check_invariant` recomputes all counters (a full
  pass over `_jobs`) on **every** mutation, so enqueueing N jobs is O(N²). Harmless at 10² jobs,
  measurable at 10⁴.
  Fix: keep incrementally updated counters, assert the full recount in a debug path only.

- **N-C8** `uniorchestra/orca/server.py:335-349` — `job_view` calls `self.queue.get()` twice, and
  `self.jobs` is never pruned, so a long-running orca grows without bound.
  Fix: read the record once; move terminal jobs to a bounded ring or to storage.

### 2.4 data integrity — 0 BLOCKER, 6 MAJOR, 1 NIT

- **M-D1** `uniorchestra/orca/server.py:609-611, 613-651` — the transported decisions are written and
  `meta.decisions_recorded = True` **before** the queue transition and the `job_result` row. If
  `mark_done`/`mark_failed`/`_decide` raises, the pipeline rows exist with no terminal row, and a
  client retry is silently skipped by the `not meta.decisions_recorded` guard — the chain keeps a
  half-written result and refuses to complete it.
  Fix: perform the transition first, set the flag last, or reset the flag in an `except` that
  re-raises.

- **M-D2** `uniorchestra/app.py:89` then `:105` — `save_settings` probes **and persists** in one call:
  `link_account` already commits the account row, the project rows and an `account_linked` decision
  (`projects.py:73, 79, 111, 60`) before `settings_store.save_gitlab` stores the token. A failure
  between the two leaves a registry linked to a token that was never saved — the next `resync` then
  uses the **old** token against the new host and 401s — and the audit claims a link that did not
  persist. The comment at `app.py:104` ("only now replace the stored token") describes the intent,
  not the transaction.
  Fix: probe with a bare `GitLabClient` (no writes), then write host, token, account and projects in
  one transaction, then append the decision.

- **M-D3** `uniorchestra/projects.py:145-159` — `set_active` commits the flag at `:150` and appends the
  `project_activated` row at `:152`; a failed append leaves an activation with no audit row (same
  shape as D1). `link_account`'s own decision (`:60`) has the same ordering.
  Fix: append first, or wrap both in one transaction.

- **M-D4** `uniorchestra/recon/alerts.py:333-396` — `auto_fix` has two holes. (a) It only refuses
  `TERMINAL_STATUSES` (`:346`), so an alert in `open` can be written straight to `fixed` (`:386`),
  bypassing `ALLOWED_TRANSITIONS` (`:33-38`) which allows `open → acknowledged` only — `AC-P6-06`
  ("legal transitions only") is not enforced on this path. (b) It validates the **class** and the
  **table** (`:48`, `:357`) but never that the target row is synthetic: an alert with
  `classification='duplicate_effect'` and `entity='ledger_sample:7'` deletes calibration sample 7,
  which is a real record. That directly contradicts `AC-P4-02`'s "samples immutable: modification
  refused, correction appends" at the system level, and the ledger has no hash chain, so the deletion
  is undetectable afterwards.
  Fix: require `status == 'investigating'`; re-run the invariant for that entity inside `auto_fix`
  and delete only when it still reports a duplicate/orphan.

- **M-D5** `uniorchestra/team_patch/engine.py:404` — `_on_tests` stores the `TestReport` in
  `self.artifacts` **before** the binding check at `:407-417`. On a stale report the engine rolls
  back to `CODING_EDITING` but keeps the invalid artifact in the slot, so a later reader (or the
  `snapshot`/`why` path) can bind to a report that was explicitly rejected.
  Fix: assign after the `patch_hash` comparison, like `_on_pre_review` does.

- **M-D6** `uniorchestra/poller.py:112, 157-174` — the cursor is `max(updated_at)` over the objects
  seen, and the next run asks `updated_after=<cursor>` (strictly greater). Two objects sharing that
  boundary second — GitLab timestamps are second-granular — can never be picked up by a later poll.
  The re-fetch is cheap because `event_uuid` dedupes, so the safe choice is an overlap.
  Fix: `self._set_cursor(project["id"], kind, newest - 1s)`.

- **N-D7** `uniorchestra/ledger/store.py:129-160` — `append_sample` writes the agent's verdict and
  severity into both `agent_verdict`/`agent_severity` **and** `verdict`/`severity`; the human
  conclusion lives only in `ledger_blind_review`. A query counting `verdict` reads agent values under
  the name the spec uses for the human one — true today, misleading tomorrow.
  Fix: document the two columns' meaning in `db.py`, or seed `verdict`/`severity` empty.

### 2.5 spec conformance — 0 BLOCKER, 4 MAJOR, 1 NIT

- **M-SC1** `uniorchestra/orca/server.py:163` and `uniorchestra/agent.py:89-97` — `HANDOFF` is
  collapsed into `FAILED` in both directions (`{"failed","failure","error","handoff"}`), and
  `JobState` (`queue.py:22-30`) has no handoff state at all. US-1.4.68 defines three terminals
  (`SUCCEEDED` / `HANDOFF` / `FAILED`) and `AC-P1-05` hands off to a human at the round cap; in the
  control plane that event is indistinguishable from a crash, so the human handoff — the whole point
  of the state — never happens and the 2.G chain shows `FAILED`.
  Fix: add `HANDOFF` to `JobState` and `_normalise_result_status`, and let the terminal mapping keep
  it distinct end to end.

- **M-SC2** `projects/uniorchestra/01-spec/acceptance-matrix.md` row `AC-P4-02` (IMPLEMENTED) — the
  row claims "samples immutable: modification refused, correction appends", evidenced by
  `tests/test_ledger_store.py::test_store_exposes_no_update_or_delete_path`. The store class indeed
  has no mutator, and `Sample` is frozen — but `uniorchestra/recon/alerts.py:372` deletes rows from
  `ledger_sample` (and `ledger_blind_review`, `ledger_comparison`) as its documented auto-fix, and
  `db.py:91-92` asserts "no UPDATE/DELETE path exists in `uniorchestra.ledger`" while every module in
  the tree may open its own connection. The property is true of one package, false of the system.
  Fix: narrow the row to "the ledger package exposes no mutator" and open a row for
  "no path deletes a sample the invariant did not prove synthetic".

- **M-SC3** `00-brief/gap-register.md:3` — the register is written against `15311da` ("tests 125
  passed") while this review is of `3906d2a` ("361 passed") and six cards (TC-013…TC-017) changed
  the product. G-26 was annotated in place, but the limits introduced by the newer cards are absent:
  no scheduler/entry point for the orca (C6), `HANDOFF` unrepresentable (SC1), restart loses the
  fleet (C2), `budget_cap=0` default (M-E2 below), silent poller drops (E5). The file is the answer to
  "what has not been done" and it is now wrong.
  Fix: regenerate the register at the reviewed sha before the next QA round; keep the ID scheme.

- **M-SC5** (contract mismatch, recorded here) `uniorchestra/orca/router.py:63` +
  `contract.py` — `budget_cap` defaults to `0.0` and `_qualifies` requires `budget_used < budget_cap`,
  so a team that registers with only `team_id` + `capabilities` is **unroutable**. Reproduced:

  ```
  register without budget_cap -> budget_cap 0.0
  enqueue -> 409 ['t1:budget_exhausted=0/0']
  ```

  The reason string says "budget exhausted", which reads as a runtime condition, not a missing
  configuration. `AC-P1-16`/A-4.1 treat `budget_cap` as an allocation, not an on/off switch.
  Fix: treat `budget_cap <= 0` as uncapped in `_qualifies`, or reject the registration with
  "budget_cap must be > 0".

- **N-SC4** `uniorchestra/team_patch/engine.py:724-742` — the human-merge transition is recorded with
  `reason_code="ci_done"` (asserted by `tests/test_team_patch_engine.py:247-262`), so the `SUCCEEDED`
  row in every chain reads as a CI event while it carries `human_merge_sha`. Same class as the G-26
  duplicate-reason nit.
  Fix: record the merge as `human_merge`/`pipeline_done` and keep `ci_done` for the green-CI row.

### 2.6 test quality — 0 BLOCKER, 2 MAJOR, 2 NIT

- **M-T1** `tests/test_orca_wiring.py:179` — the suite is green and several tests are genuinely
  strong (see §3), but **the two behaviours I demonstrated as broken are untested**:
  `test_crashed_lease_is_requeued_once_and_another_team_completes` exercises the exact requeue path a
  CI wait shares, which is why the defect at B-C1 looks covered; and nothing constructs a second
  `create_orca_app` over the same `db_path` (B-C2). A green suite is not evidence for either.
  Fix: add `test_blocked_on_ci_outliving_ci_ttl_is_not_redispatched_and_accepts_the_late_result`
  and `test_restart_keeps_inflight_jobs_and_accepts_their_result`.

- **M-T2** `tests/test_ledger_store.py:13-21` — the immutability test asserts on **method names**
  (`not [n for n in dir(LedgerStore) if n.startswith(("update","delete","set_","remove"))]`). It
  passes for any class whose mutator is named differently, and it cannot see the recon auto-fix path
  that does delete rows. This is the test the matrix cites for AC-P4-02.
  Fix: behaviour test — append a sample, call every public method plus `recon.auto_fix` on a crafted
  alert, re-read the row and assert it is unchanged unless the invariant proved it synthetic.

- **N-T3** `tests/test_ledger_queries.py:89-98` — the tenant refusal is proven for the three query
  functions in the `parametrize`; `LedgerStore` reads are covered separately
  (`test_tenant_isolation_on_reads`). Accurate, but the matrix cites this one row as system-wide
  cross-tenant isolation while `app.py`/`decisions.py`/`events.py` queries carry no tenant filter at
  all (D12/OD-6 — a recorded, deliberate posture, not a defect).
  Fix: state the boundary in the matrix row ("ledger queries only"), so nobody reads it as an
  application-wide control.

- **N-T4** `tests/` — no test drives `save_settings` through a partial failure between `link_account`
  and `save_gitlab` (M-D2), and none exercises `decisions.append` on a connection with an open
  transaction (M-E1). Both are cheap to write with a monkeypatched `settings_store.save_gitlab`.

---

## 3. Matrix spot-check — 10 `IMPLEMENTED` rows re-verified

Each row: did the named test actually assert the acceptance criterion, not merely exist?

| # | AC | Named evidence | Result | Proof line |
|---|---|---|---|---|
| 1 | `AC-P1-05` rollback cap | `test_team_patch_engine.py::test_fourth_coder_round_goes_to_handoff_never_a_fifth` (`:84`) | **confirmed** | `assert engine.state is State.HANDOFF` / `assert engine.coder_round == 3` / `assert engine.decisions[-1]["inputs"]["reason"] == "max_coder_rounds"` and the follow-up `patch_ready` raises `IllegalTransition` (`:95-101`). The 4th round cannot start. |
| 2 | `AC-P1-06` dual-model review | `::test_reviewer_and_coder_models_must_differ` (`:435`) | **confirmed** | `with pytest.raises(GuardFailed): engine.record("pre_review", report=pre_review(..., reviewer_model="local-7b", coder_model="local-7b"))` then `assert engine.state is State.REVIEWING_PRE_REVIEWING` — refuses *and* does not transition. |
| 3 | `AC-P1-11` commit binding | `::test_commit_bound_to_a_different_patch_is_refused` (`:229`) | **confirmed** | `bad = commit_ref(engine, patch_hash="0"*64)` → `pytest.raises(StaleInput)`, state unchanged, `decisions[-1]["inputs"]["reason"] == "stale_input"`. |
| 4 | `AC-P1-12` no auto-merge | `::test_pr_opens_into_awaiting_ci_never_succeeded` (`:247`) | **confirmed** | After `record("pr", ...)` and a green `record("ci", ...)` the state is still `INTEGRATING_AWAITING_CI`; only `record("human_merge", merge_sha="merge-1")` reaches `SUCCEEDED`. (The merge row is labelled `ci_done` — N-SC4.) |
| 5 | `AC-P2-04` intake hash binding | `test_team_review_intake.py::test_hash_mismatch_is_stale_input` (`:22`) | **confirmed** | `current["patch_hash"] = "f"*64` → `rejected.reason == "stale_input"` and `"patch_hash" in rejected.stale_keys`. Asserts the key, not just the verdict. |
| 6 | `AC-P2-10` no security downgrade | `test_team_review_budget.py::test_security_overrun_escalates_and_does_not_downgrade` (`:63`) | **confirmed** | `isinstance(result, Escalate)`, `result.reason == "security_budget"`, `requires_human is True`, and `budget.consumed["security"] == 60` — the over-cap charge was not consumed, i.e. nothing was silently downgraded. |
| 7 | `AC-P4-02` samples immutable | `test_ledger_store.py::test_store_exposes_no_update_or_delete_path` (`:13`) | **overstated** | The test only greps `dir(LedgerStore)` for method-name prefixes; it never attempts a mutation. Meanwhile `recon/alerts.py:372` runs `DELETE FROM {table}` against `ledger_sample`, so the criterion is false at the system level. See M-SC2 / M-D4. |
| 8 | `AC-P4-04` metrics recomputable | `test_ledger_metrics.py::test_recompute_matches_stored_formula_version` (`:62`) | **confirmed** | Seeds three calibrated verdicts, stores metrics, then `recompute_from_formula(..., formula_version="v1.0", window="2024-12")` and asserts `matches is True`, `mismatches == []` **and** the recomputed `agreement_rate` equals the stored one. Unknown versions raise (`metrics.py:366-367`). |
| 9 | `AC-P5-07` tenant required | `test_ledger_queries.py::test_missing_tenant_is_refused` (`:94`) | **confirmed** (ledger scope) | `@pytest.mark.parametrize` over `decision_to_calibration`, `action_to_samples`, `correlation_chain` (`:89-93`); each call omits `tenant_id` and raises `MissingTenant` (`queries.py:112-115`). Confirmed for the ledger; see N-T3 for scope. |
| 10 | `AC-P6-05` auto-fix whitelist | `test_recon_alerts.py::test_missing_reference_and_hash_mismatch_refuse_auto_fix` (`:67`) | **confirmed**, with a caveat | Parametrised over `(missing_reference, hash_mismatch)`; `recon.auto_fix` raises `AutoFixRefused`, **and** the test asserts the refusal was recorded (`stage == "RECON/autofix_refused"`, `alert_id` in the payload) and the alert is still `open`. The caveat is M-D4(b): the class gate is tested; the "is this row actually synthetic" gate does not exist. |
| +1 | `AC-P4-11` fold default | `test_views.py::test_succeeded_defaults_to_level_0` (`:39`) | **confirmed** | `job.default_level == 0`, `job.l0.line.startswith("SUCCEEDED")`, `"control only" not in job.l0.line` — the line names the state and excludes registry noise. |

**9 confirmed, 1 overstated** (AC-P4-02). No row was found to cite a test that does not exist, and no
row claimed IMPLEMENTED for something the code does not do — the one overstatement is a scope
overreach, not an invented test.

---

## 4. Gate list — what I could not verify on this host

Recorded as **not run**, never as passed. Each names why.

| Gate | State | Why |
|---|---|---|
| Full suite (`pytest`) | **RUN — 361 passed** | `./.venv/Scripts/python.exe -m pytest -q`, 23.12 s, exit 0, on this host at `3906d2a`. |
| Concurrency of `decisions.append` | **RUN (probe)** | Two writer processes × 75 rows: 150 rows, seq 1..150, no gaps, no duplicates, `verify_chain == []`. See also M-E1 for the negative case. |
| Orca enqueue/lease/restart behaviour | **RUN (probe)** | Drives `create_orca_app` through `TestClient` with an injected clock; results quoted in B-C1, B-C2, M-C4, M-SC5. |
| GitLab write path | **not run** | No GitLab instance or token on this node (`glab` absent, no credential); Phase 1 is read-only by design and every GitLab call site is `GET`. |
| GitLab read path against a live instance | **not run** | No token; the poller and `link_account` were exercised only against `httpx.MockTransport` fixtures and the recorded `hello-world!1` ingest left no runnable credential here. |
| TLS / certificate handling | **not run** | No certificate, no reverse proxy, and the app has no TLS code (G-03). |
| Postgres | **not run** | Not installed; the schema in `db.py` is SQLite DDL and M-C5/B-C2 are exactly the defects Postgres would remove. Nothing in this review should be read as a Postgres assessment. |
| Browser behaviour (CSRF, click/redirect, 2.G rendering) | **not run** | No browser or E2E harness in this card (G-17). B-S1's cross-origin attack is derived from the route signatures (`Form(...)`, no middleware), not from a live exploit. |
| Model calls (prompt, temperature, model identity) | **not run** | No model invocation code exists in the tree (D9/OD-3 policy only), so there was nothing to run. |
| Load / performance | **not run** | No load harness (G-18). The two performance observations (N-C7, M-S3) are code-read, not measured under load. |
| Real 429 / rate-limit behaviour of GitLab | **not run** | Only the fixture path (`tests/test_poller.py::test_rate_limit_stops_run_and_keeps_cursor`) executes; the real `Retry-After` semantics were not observed. |
| Ledger `EXPLAIN QUERY PLAN` under data volume | **partially run** | `test_query_plans_do_not_scan_ledger_tables` passes on fixture-sized data; index behaviour at 10⁵ rows is unmeasured. |

---

## 5. What I checked and found clean

So the report is not read as "everything is broken":

- **SQL injection** — every query in `ledger/`, `recon/`, `poller.py`, `projects.py`, `decisions.py`
  is parameterised. The single interpolated statement, `recon/alerts.py:372`
  (`f"DELETE FROM {table} WHERE id = ?"`), is guarded by `table not in AUTO_FIX_TABLES` at `:357`
  before interpolation, so it is not injectable — the defect there is *which* row, not *how*.
- **Ledger mutability surface** — `LedgerStore` exposes no mutator, `Sample`/`BlindReview`/
  `Comparison`/`Action` are `@dataclass(frozen=True)`, corrections and re-draws append.
- **`formula_version` on recompute** — enforced (`metrics.py:230-231, 366-367`); an unknown version
  raises rather than silently recomputing under today's formula.
- **NOT_APPLICABLE invariants in run output** — visible in both renderings: `as_dict()` carries
  `checks[*].status` per invariant plus `checks_not_applicable` (`report.py:219-220`), and
  `format_summary` prints the count and names each one with its spec ref (`:241-243, 275-277`). Not
  hidden, which is the property `AC-P6-01` needs to be trustworthy.
- **Template escaping** — no `|safe` / `Markup` anywhere under `templates/`; Jinja autoescape is on,
  so the `project`/`mr` query parameters are not an XSS vector.
- **Token hygiene** — `settings_store` is write-only (`public_view` returns only `token_set` and a
  masked prefix), `gitlab._get` redacts the token from any server echo, and `save_settings` redacts
  it from the exception before logging (`app.py:91, 99`). G-02's plaintext-at-rest remains open and
  recorded, but there is no leak path in a response or a log line.
- **Queue/lease invariants** — `JobQueue._check_invariant` and `spillback`'s "never lose a job" hold
  under the tested transitions; `lease.issue` is idempotent for an active or acked lease.

---

## 6. Hand-off

```
[CR] changes-requested - 4 BLOCKER, 23 MAJOR, 9 NIT (361 tests passed on this host; 9/10 AC rows confirmed, AC-P4-02 overstated)
```

For [QA]: the four blockers are reproduced above with the exact steps (CI-wait sweep, restart, CSRF
origin, unauthenticated orca result), so they are re-runnable as failing tests before any AC grading.
For [Leader]: B-S1/B-S2 and B-C2 conflict with the recorded posture in G-01/G-06 — that is a scope
question for you, not for Dev; the other two are unrecorded. The gap register needs regenerating at
`3906d2a` before the next QA round (M-SC3).
