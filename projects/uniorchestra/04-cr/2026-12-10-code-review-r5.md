# UniOrchestra — code review round 5 of `2128d51..4c68e5b`

`TC-018R5` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `4c68e5b`, read-only
Round 1: `2026-12-10-code-review.md` · Round 2: `…-r2.md` (2 BLOCKER / 11 MAJOR)
Round 3: `…-r3.md` (APPROVED WITH CONDITIONS) · Round 4: `…-r4.md` (1 BLOCKER, B4-1)
Normative sources: `01-spec/uniorchestra-spec.en.md`, `01-spec/acceptance-matrix.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md`

## Verdict

**APPROVED — 0 BLOCKER / 0 MAJOR / 2 NIT (new, recorded only).**

**Yes: `4c68e5bd1896e1c35601c8d1186227cf035fdb6a` is the sha I approve for QA sign-off.**
B4-1 is closed as fixed and I reproduced every one of the four checks in the card myself, plus the
single-request case (rejection + revival + extension in one heartbeat) that round 4 said was the
whole point. Nothing in this diff blocks a deployment; the two nits below are cost and failure-mode
observations, both measured, neither a correctness defect.

---

## 1. Scope and evidence

| Item | Value |
|---|---|
| Range | `2128d51..4c68e5b` — 5 files, +562 / −29 |
| Product code | `orca/server.py` (+85/−11), `agent.py` (+29/−8) |
| Tests + docs | `test_tc018h_orca.py` (+214/−13), `docs/dev-notes-TC-018I.md` (new, 100), `scripts/repro_tc018i.py` (new, 163) |
| Suite run by [CR] | `./.venv/Scripts/python.exe -m pytest -q` → **403 passed, 1 warning, 32.80 s**, exit 0 (r4: 399) |
| My probes | 4 scripts written for this round, every number below is my own run |
| Working tree | clean at `4c68e5b`; `uniorchestra/leases.py`, `db.py`, `queue.py`, `app.py` untouched by this diff |

Line numbers are at `4c68e5b`.

---

## 2. B4-1 close-out — my reproduction of the four card items

Two teams, both CI leases stale, `rejected` collected instead of raised (`server.py:869-942`):

```
A0  leases                              a=active exp=12:30 | b=active exp=12:30
A1  tick +31m                           [] -> both stale exp=13:31
A3  job queued for team-b               job-e4cb… routed_to=team-b
A4  team-b agent run_once at +36m       heartbeat 200
      rejected=[{"job_id":"job-4822…","holder":"team-a","reason":"foreign_stale_lease"}]
      revived =[{"job_id":"job-0f6c…","expires_at":"13:06"}]
A6  same cycle                          pulled=['job-e4cb…'] result=done, job state=done
A8  job-a lease                          byte-identical to the pre-heartbeat snapshot (status stale)
A9  job-b lease                          active exp=13:06 (one CI TTL, not two)
A10 corr-a: 1 x ORCA/lease_foreign_heartbeat, inputs {holder, job_id, reason}
A11 corr-b: job_queued, job_routed, lease_issued, job_result, lease_stale, lease_revived
```

The three-arrays-in-one-request case, which is what round 4 asked for (`rejected` foreign +
`revived` own stale + `extended` own active):

```
G0  job-a=team-a stale exp=13:31 | job-b1=team-b stale exp=13:31 | job-b2=team-b active exp=12:45
G1  team-b heartbeat 200
      rejected=[job-a / team-a / foreign_stale_lease]
      revived =[job-b1 -> 13:06]
      extended=[job-b2 -> 13:06]
G2  after  job-a stale/13:31 unchanged | job-b1 active | job-b2 active
```

Card item 2 — direct renew by a non-holder, on a stale lease:

```
B1  POST /orca/jobs/{job-a}/renew {"team_id":"team-b"}  -> 409
    "team team-b does not hold the lease for job-4822…"; lease byte-identical after
B3  POST /orca/jobs/{job-b}/renew {"team_id":"team-a"}  -> 409
B4  POST /orca/jobs/{job-b}/renew {"team_id":"team-b"}  -> 200
```

Card item 3 — nothing stale: `C1 rejected=[]`, `C4 revived=[]` (and the keys are always present in
the payload, `server.py:1424-1438`).

Card item 4 — exactly one decision row per rejection, and what it holds:

```
A10 1 row per rejected entry, correlation = the foreign job's
E3  keys in the row: exactly ['holder','job_id','reason'] — no subject, no token, no lease_id
D1  40+ char token-shaped values in any inputs in the whole chain: 0
D4  the API bearer token appears in any decision inputs: False
```

`decisions.append` (`decisions.py:36-74`) writes only `correlation_id`, `stage`, `reason_code`,
`inputs` and the hash fields — there is no lookup that could add a job subject. The row is the
`dict(entry)` built at `server.py:887-893`.

---

## 3. Agent change — non-401 4xx no longer ends the cycle

Independent stub run, `run_once` at +31m with `_last_heartbeat = BASE` (`agent.py:448-478`):

```
F1 409  run_once -> None ; calls heartbeat,pull ; _last_heartbeat advanced -> True   (+ pull happened)
F1 403  run_once -> None ; calls heartbeat,pull ; advanced -> True
F1 404  run_once -> None ; calls heartbeat,register,pull ; advanced -> True
F1 401  AgentError "heartbeat failed with HTTP 401: …" ; calls heartbeat ; advanced False
F1 500  AgentError "heartbeat failed with HTTP 500: …" ; calls heartbeat ; advanced False
F2 404  re-registration is attempted and a failed one is swallowed (`register` -> {})
F3 404  _registered True after the response
```

That is exactly the contract the card asked for: `409/403/404/422` are control-plane conditions,
`401` and any `5xx` stay fatal for the cycle, and `_last_heartbeat` moves so the same response is
not re-sent on every poll. The 404 branch loses its old `raise` only after `register` succeeded —
the wrapper makes a *failed* re-registration non-fatal too, which is right: a dead control plane
should not turn every poll into an exception in the loop.

Recorded, not a finding: a `403` is now swallowed. In this app `403` comes from the cross-site guard
(`docs/dev-notes-TC-018G.md:15`), not from the bearer path, so a genuinely mis-scoped token would
still surface as `401`. It is a warning line only; the card chose that.

---

## 4. New surface — the four questions on this diff

**4.1 Can `rejected` grow unbounded per request?** Bounded, but uncapped and linear in cost.

```
H1  0 foreign stale leases   rejected=0   0 rows   heartbeat  40.7 ms
H1 10 foreign stale leases   rejected=10 10 rows   heartbeat 133.1 ms
H1 40 foreign stale leases   rejected=40 40 rows   heartbeat 646.3 ms   (3403 bytes)
```

Per request the list is bounded by the number of jobs in `AWAITING_CI_STATES` whose stale lease
belongs to someone else — not attacker-controlled, no `subject`/payload growth. There is no
transport cap of the kind `MAX_RESULT_DECISIONS = 200` gives results (`server.py:56`), so a 500-job
fleet would return a 500-entry list; the response is linear, ~85 bytes per entry. See N5-1 for the
cost, which is the part that matters.

**4.2 Does the collect path still extend every one of the caller's active leases?** Yes.

```
C2  team-b, 3 active CI leases, nothing stale -> extended = all 3 job ids
C3  expires 12:30,12:30,12:30 -> 12:35,12:35,12:35  (one TTL each)
C5  immediate second heartbeat              -> extended = 3, expires unchanged (no double-extend)
G1  in the same request as a revive+reject  -> extended=[job-b2], revived=[job-b1], rejected=[job-a]
```

The branches are independent (`server.py:877-931`); `continue` after revive/reject skips only that
job, never the caller's own extension.

**4.3 Does the decision row leak the holder's job subject?** No — see A10/E3/D1/D4 above: keys are
`job_id`, `holder`, `reason`; no subject, no token, no lease id.

**4.4 Can a foreign heartbeat mutate the lease (status, `expires_at`, `renewed_at`)?** No.

```
E1  6 heartbeats from team-b over 6 min on job-a's stale lease -> rejected=1 every time
E2  job-a lease byte-identical after all 6 (status, expires_at, renewed_at)
E4  job-a never appears in `extended`
B2  direct renew by team-b -> 409, lease byte-identical
```

Mutation happens only after `lease.team_id == team_id` (`server.py:896`, `:922`); the foreign branch
`continue`s at `:887-894` before any store call.

---

## 5. Findings

### 5.1 NIT (new this round, recorded only — neither blocks)

- **N5-1** `uniorchestra/orca/server.py:933-942` — every rejection writes its own committed
  transaction: `_decide(...)` is called without `conn`, so each entry opens a fresh SQLite
  connection and does its own `BEGIN IMMEDIATE` (`server.py:670-681`), inside `self._lock` and
  inside a heartbeat. Measured H1: 40.7 ms / 133 ms / 646 ms for 0 / 10 / 40 foreign stale leases,
  i.e. ~15 ms of write per entry, and it repeats on **every** heartbeat poll — E1 wrote 6 rows for
  an unchanged lease in 6 minutes, and a 30-minute grace window with 30 s heartbeats writes ~60
  rows per stale lease per team. Why it matters: the decision chain is append-only and
  hash-chained, so a fleet-wide stale sweep inflates it (and the heartbeat latency, which holds
  the service lock, so `pull`/`result`/`renew` queue behind it) by an amount proportional to the
  number of stale leases, on a path that used to write at most one row. It is bounded and
  self-clearing once `tick` abandons the leases, so it is a cost, not a defect. Fix (one place):
  build all the entries first, then write them in **one** connection with one `BEGIN IMMEDIATE`
  using `_decide(..., conn=conn, commit=False)`-style batching; optionally skip a repeated row when
  `(job_id, stale_since)` is unchanged since the last row, so a still-stale lease is logged once
  per stale episode instead of once per poll.
- **N5-2** `uniorchestra/orca/server.py:933-942` — the rejection write is not protected, and it runs
  *after* the caller's own leases were already revived/extended. Injected `sqlite3.OperationalError`
  on the `lease_foreign_heartbeat` row: the heartbeat returns **500** while job-b's lease is
  already `active` with a fresh `expires_at` and job-a is untouched. The agent then raises
  `AgentError` (§3, 5xx is fatal), discards the cycle, and `_last_heartbeat` does not advance, so
  it retries the same writes on the next poll. Why it matters: the audit row for *another team's*
  state can still fail *this* caller's heartbeat — the same "state changed, response says failure"
  shape round 4 recorded (H2), on a narrower trigger (a DB write error), but now N writes per
  request instead of one. Fix (three lines): wrap the rejection loop in `try/except Exception` and
  `LOG.exception`, the way `_on_lease_abandoned` already treats its alert write
  (`server.py:643-648` — "an alert must not undo the durable job failure"); or write the batch
  before the lease work, so a failure cannot leave a mutated state behind a 500.

---

## 6. Carried items — do they still block a deployment?

Not re-reviewed; state at `4c68e5b` only. Verdict column is about **deployment**, which is what the
card asks, not about the review.

| Id | Where | State | Blocks deployment? |
|---|---|---|---|
| M-N5 | `orca/server.py:356-405` (`_load_state`) | Open, unchanged | **Only** beyond one process: single-worker is fine, any second worker/host on the same file still 404s jobs it did not enqueue. |
| M-N7 | `db.py:94-140` | Open, unchanged: no `tenant_id` on `jobs`/`leases`/`teams` | **Only** for multi-tenant: single-tenant installs are unaffected; any shared control plane is not. |
| M-N8 | `decisions.py:50-51` | Open, still latent: `BEGIN IMMEDIATE` outside the `try`, and the heartbeat still opens its own connection (`server.py:678-681`) rather than appending on an open transaction | No. |
| M-N9 | `orca/queue.py:22-27` | Open, unchanged: no `HANDOFF` state, `"handoff"` normalises to `failed` | No for this card's scope; it is a functional gap for hand-off flows. |
| M-N10 | `01-spec/acceptance-matrix.md`, `00-brief/gap-register.md` | Open. This card adds five ACs in `docs/dev-notes-TC-018I.md:57-63` and still zero rows to the matrix | No, but QA must grade this range from the dev note's AC map — the matrix has nothing to grade it against. |
| M-N11 | `app.py:46-56` | Open, unchanged: no `Secure` cookie, no TLS | **Yes**, for anything reachable off `localhost`: the session cookie travels in clear text. This is the one carried item I would not ship past a localhost pilot without. |

Round-3 nits N3-1, N3-2, N3-3 unchanged and recorded-only; N3-3 (lease row written before its
decision commits) applies unchanged to the revive path and, with N5-2, to the rejection row.
Round-4 nits N4-1..N4-5 are unchanged — `leases.py` is not in this diff — and stay recorded-only.
M-N6 remains closed.

---

## 7. QA readiness

Gradable today, on this sha. Every check in §2-§4 is a re-runnable regression test, the four new
cases in `tests/test_tc018h_orca.py` assert the payload shape rather than the retired `409`, and
403/403 tests are green. Two things QA should know: the AC set for TC-018H/I exists only in
`docs/dev-notes-TC-018I.md` (M-N10), and N5-1's timing is a load observation, not a gate — do not
turn it into a pass/fail row.

---

## 8. What I did not verify

| Gate | State |
|---|---|
| Full suite | **RUN — 403 passed**, 32.80 s, exit 0, at `4c68e5b` |
| Two teams stale, B heartbeats, B pulls and completes in the same cycle | **RUN** — A0-A11 |
| `rejected`+`revived`+`extended` in one request | **RUN** — G0-G2 |
| Direct renew by a non-holder (stale and active) | **RUN** — B1-B4 |
| Nothing stale → `rejected: []` | **RUN** — C1 |
| Decision row shape / leak scan / api-token scan | **RUN** — A10, D1-D4, E3 |
| Foreign heartbeat cannot mutate the lease (6 polls, byte compare) | **RUN** — E1-E4 |
| Collect path extends all own active leases, no double-extend | **RUN** — C2-C5, G1 |
| Agent 409/403/404/401/500 behaviour, `_last_heartbeat` | **RUN** — F1-F3 |
| Payload/latency at 0/10/40 foreign stale leases; decision write failure | **RUN** — H1, N5-2 injection |
| Live browser, TLS, Postgres, multi-host fleet, `uvicorn --workers` | not run — no harness/certificate, one node |

Also worth recording: `gh pr list --repo andrewunijaya-ship-it/uniorchestra --state all` still
returns nothing, and `docs/dev-notes-TC-018I.md:3` still says "complete on `main`. No branches, no
pull requests". Sixth round against the fork-and-PR rule — [Git]'s and [Leader]'s call, not a code
finding.

---

## 9. Hand-off

```
[CR] APPROVED - 0 blockers / 0 majors / 2 nits - sha 4c68e5bd1896e1c35601c8d1186227cf035fdb6a
```

For [QA]: sign off against `4c68e5b`, using the AC map in `docs/dev-notes-TC-018I.md:57-63`; the
matrix has no rows for it (M-N10). §2-§4 are re-runnable.

For [Dev]: nothing blocking. If you touch this code again, N5-1 and N5-2 are one region and one
fix — batch the rejection rows into a single transaction and make that write unable to fail the
heartbeat, the way `_on_lease_abandoned` already guards its alert.

For [Leader]: B4-1 is closed; the AC now reads "reported per job, `200`", which is what the code
does. The one item I would not deploy past a localhost pilot is carried M-N11 (no TLS, no `Secure`
cookie), and M-N10 is now six rounds behind — the QA gate still cannot see this code in the matrix.
