# UniOrchestra — code review round 4 of `b6e938e..2128d51`

`TC-018R4` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `2128d51`, read-only
Round 1: `2026-12-10-code-review.md` (4 BLOCKER / 23 MAJOR / 9 NIT)
Round 2: `2026-12-10-code-review-r2.md` (2 BLOCKER / 11 MAJOR / 8 NIT)
Round 3: `2026-12-10-code-review-r3.md` (0 BLOCKER / 2 MAJOR / 3 NIT, APPROVED WITH CONDITIONS)
Normative sources: `01-spec/uniorchestra-spec.en.md`, `01-spec/acceptance-matrix.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md`

## Verdict

**CHANGES REQUIRED** — 1 BLOCKER / 0 MAJOR (new) / 5 NIT (new).
Six round-2 majors are still open and unchanged; round-2 M-N6 is now substantially closed by this
diff (see §5.3).

Both conditions from round 3 are met on the holder path and on the documentation, and I reproduced
each one myself: a holder heartbeat revives a stale CI lease and the late result is accepted, a
no-heartbeat lease still abandons exactly once, `renew_failed` is recorded once and the agent loop
survives, and no 40+ character secret-shaped string remains in `docs/` or `README.md` — the guard
flags all four values that were there at `b6e938e`.

**`2128d51` is not the sha I would approve for QA sign-off.** One defect in the new code blocks it:
the foreign-heartbeat `409` is raised *inside* the per-job loop of `OrcaService.heartbeat`, so a
heartbeat from team B is rejected for the whole request whenever **any** other team's lease is
stale. That aborts the loop before team B's own CI leases are extended or revived, and
`TeamAgent.heartbeat` turns the `409` into an `AgentError` that ends `run_once` before `pull`.
Measured: a live team that never missed a beat lost its CI job to the deadline and had its
finished result refused, because another team's stale lease was earlier in the job map; its agent
also pulled nothing for the whole window. Details and a minimal fix in B4-1.

---

## 1. Scope and evidence

| Item | Value |
|---|---|
| Range reviewed | `b6e938e..2128d51` — 8 files, +649 / −15 |
| Product code | `orca/server.py` (+30/−2), `orca/leases.py` (+57/−1), `agent.py` (+72/−8) |
| Tests + docs | `test_tc018h_orca.py` (new, 170), `test_docs_no_secrets.py` (new, 63), `docs/dev-notes-TC-018H.md` (new, 89), `docs/dev-notes-TC-018G.md` (redaction + note), `scripts/repro_tc018h.py` (new, 157) |
| Suite run by [CR] | `./.venv/Scripts/python.exe -m pytest -q` → **399 passed, 1 warning, 48.48 s**, exit 0 (round 3: 395) |
| My probes | 7 scripts written for this round, all quoted below. I ran Dev's `scripts/repro_tc018h.py` once and then did not rely on it. |
| Not run | live browser, TLS, Postgres, multi-host fleet, real GitLab delivery, `uvicorn --workers` (§7) |

Findings format: `file:line — what is wrong — why it matters — exact fix`.

Line numbers are at `2128d51`.

---

## 2. Condition 1 (M3-1) — close-out, my own reproduction

```
D0  job -> awaiting_ci at 12:00                     lease=active exp=12:30
D1  tick +31m (no heartbeat for 31m)                -> [] ; lease=stale exp=13:31
E1  holder heartbeat at +33m                        -> 200 ; lease=active exp=13:03 (one CI TTL)
E2  next heartbeat at +34m                          -> exp=13:04 (one TTL more, not two)
E3  lease_revived rows after two heartbeats         -> 1
X1  foreign heartbeat on the stale lease            -> 409 ; lease row byte-identical
F1  stale at +31m, then a late result               -> 200 state=done
F4  holder heartbeat on the finished job            -> 200, lease stale, 0 lease_revived rows
D6  no heartbeat; tick at +31m then +92m            -> failed / abandoned, 1 job_abandoned row
D8  second tick at +92m                             -> [] ; job_abandoned rows still 1
D7  holder heartbeat after the abandon              -> 200, lease=abandoned (terminal, untouched)
```

Revival is correct for the holder and terminal states stay terminal: `revive_stale` accepts only
`stale` (`leases.py:479`, `:214`) and the SQLite update is `WHERE job_id = ? AND status = 'stale'`
with a `rowcount` check (`leases.py:482-489`), so it cannot revive an `abandoned` or `active`
lease, and a lost race returns `None` with no decision row. `lease_revived` carries
`job_id`, `team_id`, `lease_id`, `stale_since`, `expires_at` and nothing else (`server.py:877-885`);
`stale_since` is reconstructed from the deadline (`server.py:872`) and matches the transition
timestamp exactly (E-series, one row). The foreign side is also exactly as specified: `X1` a
foreign heartbeat is `409` and the `stale` lease row comes back byte-identical, `status`,
`expires_at` and `renewed_at` included, and `X4` it stayed that way across 60 attempts — the
rejection itself is right, its scope is the finding (B4-1).

`renew_failed` — my own reproduction with a real `TeamAgent` and an `AgentError` whose message
contains a body-shaped string:

```
R1  renew attempts during one execution           -> 2 ; run_once result done
R2  renew_failed decision rows                    -> 1
R3  row: stage=ORCA inputs={'job_id': 'job-4b45…', 'status': 503}   (45 bytes)
R4  response body / token text in the decisions   -> absent, and 'HTTP 401' from the body is not
                                                     picked up as the status
R5  job state after report                        -> done (the row reached the orca)
R6  next job, same agent                          -> 0 renew_failed rows (no carry-over)
R7  report raises after a renew failure           -> AgentError ; queued rows 0, streak True (N4-2)
```

One row per consecutive failure streak, at most one streak row per job, status parsed from the
`HTTP <code>` head of the message rather than the body, log line carries job id, status and
exception type only. That is what the card asked for.

---

## 3. Condition 2 (M3-2) — close-out, and is the guard vacuous?

```
$ grep -rnoE "[A-Za-z0-9_-]{40,}" docs/ README.md
docs/dev-notes-TC-004.md:80:test_mutated_patch_makes_test_report_stale_and_rolls_back
docs/dev-notes-TC-004.md:82:test_fourth_coder_round_goes_to_handoff_never_a_fifth
... (36 hits, every one a backticked test name; no token shape)
README.md                                             no hits
docs/* non-.md (adr, screenshots)                      no hits
```

The four `b6e938e` values are gone (`docs/dev-notes-TC-018G.md:108-113` now read
`glpat-…` / `<43-char token, redacted>`), and the note gained a paragraph that states what the guard
exempts and why.

**The guard is not vacuous.** I ran its scan against the pre-fix file (`git show
b6e938e:docs/dev-notes-TC-018G.md` into a temp `docs/`, `ROOT` repointed):

```
G1  guard on the pre-fix note -> FAILED "secret-like string(s) in docs/README; redact them:"
    docs/leak.md:108: eeupjYheO7H5gjYdD7cUX-_v7Wux-OyEPFhhNMn1_yg
    docs/leak.md:109: -YWEYQwy2qNaw2qYKpWb3lROrt39L1t8SzG2NCCzBW4
    (4 offenders, exactly the four pasted values)

G2  43-char mixed token, real shape   -> FLAGGED
G3  40-char lowercase hex             -> exempt  (commit hash)
G4  40-char lowercase token, plain    -> FLAGGED
G5  40-char lowercase token, backtick -> exempt  (see N4-3)
G6  the redaction used in the note    -> below the 40-char trigger, not scanned
```

Exemptions as implemented (`tests/test_docs_no_secrets.py:20-22,40-45`), and why they are safe:

| Exemption | Rationale | Residual |
|---|---|---|
| `[0-9a-f]{40}` / `{64}` full match | git sha1/sha256 digests, unrecoverable | a 40-char lowercase token drawn from `a-f0-9` is also exempt |
| 40+ run inside backticks matching `[a-z][a-z0-9_]*` | test names and identifiers (36 real hits) | a 40+ all-lowercase token in backticks is also exempt |

Both exemptions are narrow enough that the real secrets (43-character URL-safe base64 with mixed
case) are caught, which is what matters; the two residuals are N4-3. The scan covers
`docs/**/*.md` recursively (so `docs/adr/` too) plus `README.md`; `README.md` is the only top-level
markdown file in the tree.

---

## 4. New surface — the four questions on this diff

### 4.1 Can revival resurrect a job that already finished?

No, for the job the heartbeat is about. The loop filters on the queue state
(`server.py:856`) and `done`/`failed` are not in `AWAITING_CI_STATES`, and the terminal-state guard
in `_on_lease_abandoned` still runs first:

```
F1  lease at +31m (stale)                      stale
F2  late result accepted                       -> 200 state=done
F3  lease after the late result                stale (unchanged)
F4  holder heartbeat on the done job           -> 200, lease stale, 0 lease_revived rows
F5  tick at +200m                              -> [] ; job=done, lease=abandoned
```

A stale lease on a finished job is left to the existing deadline path and is then marked
`abandoned` without a second `job_abandoned` row (D6, D8). The one way revival can act on a
job whose row was already written is across processes (queue state read from this process's
in-memory map) — that is carried major M-N5, not new here.

### 4.2 Can the revive path double-extend, or skip a sweep cycle?

It does not double-extend, and it does skip a sweep that is already due:

```
E1  revive at +33m                           200, exp=13:03 (= 33m + 30m), one TTL
E2  next heartbeat at +34m                   exp=13:04 (= 34m + 30m), one TTL, not two
E3  lease_revived rows after two heartbeats   1
E4  tick at +35m                             [] ; lease=active (nothing to sweep)

D1  stale at +31m, abandonment deadline       13:31
D2  heartbeat at +200m (109m past deadline)  -> 200 ; lease=active, job=blocked_on_ci,
                                             1 lease_revived row  (no tick ran at 13:31)
D3  result at +200m (109m past deadline)     -> 200 state=done
D4  after a real abandon, heartbeat           -> 200, lease=abandoned, 0 lease_revived rows
```

`revive_stale` checks only the status, never `expires_at` (`leases.py:214`, `:479`), so a heartbeat
that lands between the deadline and the next `tick` rescues a job whose deadline has passed. Rescue
is the intent, so I am not blocking it, but the dev note's "The abandonment deadline is unchanged"
is only true when no heartbeat arrives, and the state machine has two deadline-deciding paths where
the sweep was meant to be authoritative. N4-1.

### 4.3 Does `renew_failed` leak a token or a job subject?

No. The decision is `{"stage": "ORCA", "reason_code": "renew_failed", "inputs": {"job_id",
"status"}}` (R4) — a random `job-<hex>` id and an integer status. No subject, no response body, no
bearer: `_renew_failure_status` keeps only an integer parsed from `HTTP <code>` in the message head
or `"unknown"` (`agent.py:82-96`), and the warning line carries job id, status and exception type
(`agent.py:517-522`). I searched the whole decisions table for both a token-shaped string and the
`HTTP 401` text embedded in the exception body: neither appears (R5). The rows travel in
`JobResult.decisions`, which is the same channel as the pipeline's own decisions.

### 4.4 The foreign-heartbeat `409` — scope, not shape

Two teams, deterministic routing by capability, lease owner read back from the `leases` table:

```
P0  owners at issue                 job-a=team-a active exp=12:30 | job-b=team-b active exp=12:30
P1  tick +31m (both missed 30m)     job-a=team-a stale  exp=13:31 | job-b=team-b stale exp=13:31
P2  team-b heartbeats every 30 s and ticks every minute for 90 min
                                    -> 409 for the whole grace window; 200 only after both
                                       leases had already been abandoned
P3  job-a                           failed / abandoned
P4  job-b                           failed / abandoned   (team-b never missed a beat)
P5  job-b decision trail            job_queued, job_routed, lease_issued, job_result,
                                    lease_stale, job_abandoned  — no lease_revived, ever
P6  team-b's finished result        -> 409 {"detail":"result already recorded for job-…"}
```

The same run with a job waiting behind it, from the agent's side:

```
S8  team-b TeamAgent, 3 cycles at +31..+32m   -> AgentError each time, pull calls = 0
S9  run_once with work waiting                -> AgentError, pull calls still 0
S10 the waiting job                           state=pending
```

When the two deadlines do not coincide (job-b issued at 12:20), the same team recovers late but
intact, because the revive lands after the blocker's abandon:

```
S1  owners                          job-a=team-a active exp=12:30 | job-b=team-b active exp=12:50
S2  tick +31m                       job-a stale exp=13:31 | job-b active exp=12:50
S3  team-b heartbeat                -> 409
S4  after 2 h of 30 s heartbeats    job-b active exp=15:01; trail ... lease_stale,
                                    lease_revived, job_result
S5  team-b's result                 -> 200
```

So the outcome depends on which lease outlives the other: if the blocking lease outlasts the
other team's, that team's job is abandoned and its finished work is refused (P1-P6); if the
blocking lease dies first, that team recovers only after the blocker's deadline (S1-S5). In both
shapes the heartbeat `409`s for the whole window and other teams' agents pull nothing.

Full finding B4-1 below.

---

## 5. Findings

### 5.1 BLOCKER (new this round)

**B4-1** `uniorchestra/orca/server.py:866-871` (the `raise HTTPException(409, …)` inside the
`for meta in self.jobs.values()` loop at `:855`), with `uniorchestra/agent.py:448-457`
(`heartbeat`) and `:608-611` (`run_once`) — a foreign-team heartbeat raises out of the middle of the
loop that is also responsible for extending the **caller's own** live CI leases, and the only client
in the tree treats that `409` as fatal for the cycle. Measured (P0-P6, S8-S10): two teams' CI
leases went stale in the same sweep; team B — alive, heartbeating every 30 seconds — got `409` on
its heartbeat for the whole grace window, so its own stale lease was **never revived**, its job was
abandoned at the deadline, and its finished result was refused with `409 result already recorded`.
With a job waiting for it, its `TeamAgent` made zero `pull` calls in three cycles and that job
stayed `pending` (S9-S10). When the blocking lease dies first, the same team recovers only after
the blocker's deadline (S1-S5) — the revive is unreachable exactly when a multi-team incident needs
it.

Why it matters: one team missing one 30-minute heartbeat window now degrades every other team in
the fleet, and it degrades them in the two ways that cost work — their CI leases stop being renewed
(so *their* jobs go stale and are abandoned) and their agents stop pulling entirely, because
`run_once` calls `heartbeat` before `pull` (`agent.py:608-611`) and `_last_heartbeat` is only
advanced *after* a successful response (`agent.py:456`), so the same `409` repeats on every poll
interval for the whole grace window. `_loop` catches the exception (`agent.py:664-672`), so the
agent stays alive but idles; the server log fills with one `409` per poll per team. The stale-lease
holder can still be revived, so the feature works for exactly one team in isolation and fails in
the fleet it was designed for. Secondary: the `409` is not "changes nothing" as the card states —
`registry.heartbeat` and `_persist_team` already committed before the loop (`server.py:847-851`), so
the request persisted team B's heartbeat and then failed it (H2), which makes the response neither a
rejection nor an acceptance.

Fix (server, 6 lines): stop raising for a lease the caller does not hold. Inside the loop replace
the `raise` with a collected rejection and keep going:

```python
rejected: list[dict[str, Any]] = []
...
if lease.team_id != team_id:
    rejected.append({"job_id": meta.job_id, "holder": lease.team_id,
                     "reason": "foreign_stale_lease"})
    continue
```

then finish the loop (so the caller's own `active` leases are still extended), record one
`ORCA/lease_foreign_heartbeat` decision per entry, and return the list in the heartbeat payload
(`server.py:1370-1378`) with `200`. That keeps the reportable reason the dev note promises, keeps
the AC's intent (a foreign heartbeat cannot touch the lease), and removes the fleet-wide abort.

Fix (agent, 4 lines) if the card's literal `409` must stand: `TeamAgent.heartbeat` should treat
`409` like the existing `404` branch — log it, advance `_last_heartbeat`, and return — so one
unrelated stale lease cannot stop a live team from pulling; and the server must extend the caller's
own leases *before* raising (collect-then-raise) or team B's leases still rot.

Note for [Leader]: the card's AC ("a foreign heartbeat is 409 and changes nothing") should become
"a foreign heartbeat does not touch the lease and is reported per job", because the `409` as
specified cannot be both a per-job rejection and a success for the caller's own lease maintenance.
The two `test_tc018h_orca.py` cases stay valid with the payload assertion swapped from
`status_code == 409` to `200` + the `rejected` entry.

### 5.2 NIT (new this round)

- **N4-1** `uniorchestra/orca/leases.py:214` and `:479` (`revive_stale`) — the eligibility test is
  `lease.status != LeaseStatus.STALE` only, so the abandonment deadline is not consulted: a
  heartbeat 109 minutes (D2, at +200m) past the deadline revived the lease, kept the job
  `blocked_on_ci`, and a result arriving 109 minutes past the deadline was accepted (D3). Why it
  matters: the "abandons exactly once at its deadline" invariant then depends on `tick` having run
  between the deadline and the heartbeat, and `tick` is only called externally
  (`server.py:1459-1461`, no in-app scheduler), so the window is the operator's tick cadence. It
  cannot lose work — a heartbeat *is* proof of life — but the dev note's "deadline is unchanged" is
  stronger than the code. Fix: `if lease.status != STALE or stamp >= lease.expires_at: return None`
  in both stores, one line each; a lease past its deadline is then left for the sweep and the
  heartbeat degrades to a no-op `200` for the holder.
- **N4-2** `uniorchestra/agent.py:626-633` — `_attach_renew_failures` clears the queued rows after
  attaching, and the `finally` clears them again, so when `report` itself raises the rows are lost
  while `_renew_failure_streak` stays `True`: measured `R7 AgentError`, then queued rows 0 with
  streak `True`, i.e. the audit row for that job can never be re-queued until a renewal succeeds.
  Why it matters: the one case where `renew_failed` matters most (the control plane is unhealthy)
  is the case where the row is dropped. Fix: clear `_renew_failure_decisions` in the `finally` only
  when `report` returned, and reset the streak in the same place.
- **N4-3** `tests/test_docs_no_secrets.py:42-45` with `:20-22` — the two exemptions are slightly
  wider than their stated purpose: `HEX_DIGEST` exempts any 40/64-character all-lowercase `a-f0-9`
  run anywhere, and `SYMBOL` exempts any 40+ all-lowercase alphanumeric/underscore run inside
  backticks (measured G3, G5). Why it matters: a lowercase-only or base32 token pasted in backticks
  passes the guard that exists to catch exactly that. Neither shape matches the tokens this repo
  issues (43-char URL-safe base64, mixed case), so it is a gap, not a hole today. Fix: require the
  digest exemption to be line-contextual (`commit|sha|revision|HEAD` on the line) and constrain
  `SYMBOL` to `(test|build|parse|_)…`-prefixed identifiers or to lines that also contain
  `test_`/`def `.
- **N4-4** `uniorchestra/orca/leases.py:77-103` (`LeaseStore` protocol) — the protocol gained
  `revive_stale` (`:96`) but not the `ci_ttl` property the server now depends on
  (`server.py:872`), while `tests/test_orca_leases.py:19` and `tests/test_tc018f_durability.py:48`
  use `isinstance(store, LeaseStore)` as the conformance gate. Why it matters: a second lease store
  can pass the conformance test and still raise `AttributeError` from the heartbeat path. Fix:
  declare `@property def ci_ttl(self) -> timedelta: ...` in the protocol (two lines; no mypy is in
  CI, so nothing else catches it).
- **N4-5** `docs/dev-notes-TC-018G.md:108,111` — the redaction for the operator token is `glpat-…`,
  which is a GitLab personal-access-token prefix; the value this repo prints is a 43-character
  URL-safe base64 string with no prefix (round 3, T1: `len=43 prefix=6nuHtq…`), and the sibling
  line in the same block says `<43-char token, redacted>`. Why it matters: this is the worked
  example people copy, and a `glpat-` shaped placeholder invites a reader to look for a GitLab
  token that does not exist. Fix: use one placeholder shape on both lines, e.g.
  `<43-char token, redacted> (starts "6nu…")`, or `<redacted token, 43 chars>`.

### 5.3 Carried from earlier rounds — status only, not re-reviewed

| Id | Where | Status at `2128d51` |
|---|---|---|
| M-N5 | `orca/server.py:356-405` (`_load_state`) | Open. Durability is still load-at-boot; the new revive path reads the queue state from this process's map (`server.py:856`), so it inherits the blind spot. |
| M-N6 | `agent.py:505-535` (`_renew_quietly`) | **Closed as raised** — the failure is now a warning plus one `ORCA/renew_failed` decision (R1-R7). No cancellation/escalation still, but silence was the finding. |
| M-N7 | `db.py:94-140` | Open, unchanged: no `tenant_id` on `jobs`/`leases`/`teams`. |
| M-N8 | `decisions.py:50-51` | Open but still latent: `_decide` in the heartbeat path opens its own transaction (`server.py:875`) and is not called on an open one. |
| M-N9 | `orca/queue.py:22-27` | Open, unchanged: no `HANDOFF` state. |
| M-N10 | `01-spec/acceptance-matrix.md`, `00-brief/gap-register.md` | Open. This diff adds four new ACs in `docs/dev-notes-TC-018H.md:43-50` (AC1, AC2, AC4, AC5) and zero rows in the matrix; QA would still grade the last four commits against nothing. |
| M-N11 | `app.py:46-56` | Open, unchanged: no `Secure` cookie, no TLS. |

Round-3 nits N3-1, N3-2 and N3-3 are unchanged; N3-3 now also applies to `revive_stale`, which
writes its lease row on its own connection (`leases.py:487`) before the `lease_revived` decision
commits — a crash between them leaves a revived lease with no audit row, the same bounded residue
round 3 recorded.

---

## 6. QA readiness

**Not yet, and this time for one concrete reason.** Everything in §2 is gradable today — I ran the
holder revive, the foreign rejection, the exactly-once abandonment and the `renew_failed` row myself
— and the guard test (§3) is a fair regression gate for the docs rule. What is not gradable is the
fleet behaviour: a QA run with two teams will exercise B4-1 and produce a fail that is a real
defect, not a test artefact, so starting the 114-row matrix on `2128d51` wastes a clean-run count
(three consecutive clean runs are required). M-N10 also still has to land: the new ACs exist only in
a dev note, so the matrix would again be grading the newest code against nothing.

Once B4-1 is fixed and its AC row is written, this range is gradable: 399 green, both round-3
conditions demonstrably closed, and every command in §2-§4 is re-runnable as a regression test.

---

## 7. What I did not verify

| Gate | State | Why |
|---|---|---|
| Full suite | **RUN — 399 passed**, 48.48 s, exit 0 | `./.venv/Scripts/python.exe -m pytest -q` at `2128d51`. |
| Holder revive + late result | **RUN** | D0-D1, E1-E3, F1-F4. |
| Foreign heartbeat rejection | **RUN** | X1-X5: 409, lease row byte-identical, 60/60 in the window. |
| No-heartbeat abandonment exactly once | **RUN** | D6, D8. |
| Two-team fleet: heartbeat 409, lost job, refused result | **RUN (lease owner read from the DB)** | P0-P6 (same-sweep case), S1-S5 (staggered case). |
| Two-team fleet: agent pulls nothing in the window | **RUN** | S8-S10. |
| `renew_failed` once, loop survives, no leak | **RUN** | R1-R7. |
| Docs guard non-vacuity and exemptions | **RUN** | G1-G6 against the pre-fix file and synthetic strings. |
| Revive after the deadline / after abandon | **RUN** | D1-D5. |
| Heartbeat persisted by a 409 response, agent clock not advanced | **RUN** | H2-H3. |
| Live browser, TLS, reverse proxy | not run | No harness/certificate on this node (G-17). |
| Real GitLab delivery, multi-host fleet, Postgres, `uvicorn --workers` | not run | Not installed / one node; nothing here is a multi-worker assessment. |

---

## 8. Hand-off

```
[CR] CHANGES REQUIRED - 1 blocker / 0 majors / 5 nits (6 majors carried from round 2, M-N6 closed)
```

For [Dev]: one change, and it is small. B4-1 is the `raise` at `server.py:866-871`; collect it and
return it in the payload, or (if the card's `409` must stay) extend the caller's own leases before
raising and make `TeamAgent.heartbeat` treat `409` as non-fatal like its existing `404` branch. The
`test_foreign_heartbeat_on_a_stale_lease_is_409_and_changes_nothing` case then needs its assertion
changed to the payload shape — the lease-unchanged half stays exactly as it is. N4-1 is one line per
store and worth doing in the same pass; N4-2 is the one I would do next, because it drops the row in
the outage it exists to document.

For [QA]: do not start the matrix on `2128d51` — §6. The commands in §2-§4 are re-runnable as
regression tests once B4-1 is fixed, and the docs guard (§3) can be graded directly.

For [Leader]: two rulings. (1) The card's AC "a foreign heartbeat is 409 and changes nothing" is
not implementable as written without the fleet-wide abort in B4-1; I recommend narrowing it to "a
foreign heartbeat does not touch the lease and is reported per job", which is what the dev note
already describes. (2) M-N10 is now four rounds and four commits behind: the matrix still has no row
for the auth, token, lease or revive behaviour, so the QA gate that the Definition of Done depends
on cannot see the code that is being shipped. This is a process failure, not a code defect.

For [Git]: reviewed as a commit range again — `gh pr list --repo andrewunijaya-ship-it/uniorchestra
--state all` returns nothing and the dev note says "complete on `main`. No branches, no pull
requests". Fifth round against the fork-and-PR rule; [Git]'s and [Leader]'s call, not a code finding.
