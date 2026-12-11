# UniOrchestra - TC-019 QA sign-off report (final build)

`TC-019F` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `4c68e5bd1896e1c35601c8d1186227cf035fdb6a`, read-only

## Verdict

**QA GATE ON THE DELIVERED ROWS: PASSED - 3/3 clean runs on build `4c68e5b`.** Delivered scope per Leader ruling D13: 67/67 PASS, 0 FAIL, 0 CONDITION; 47 rows OPEN (out of delivered scope).

**QA SIGN-OFF FOR THE DEFINITION OF DONE: QA's part is MET on `4c68e5b`.** CR round 5
(`04-cr/2026-12-10-code-review-r5.md`, 17:38) is **APPROVED - 0 BLOCKER / 0 MAJOR / 2 NIT**
and names this exact sha as the one it approves for QA sign-off. The round-4 blocker B4-1 is
closed, and QA confirmed that with its own probe rather than from the CR text (§7/§8 of every
run report): a foreign stale lease is now reported per job with `200`, the caller's own leases
are still revived and extended in the same request, and team A's lease stays byte-identical.
What is left for DoD is not QA's: the three language versions of the final report and the
owner's monitoring decision belong to [Leader], and the delivery still has no pull request
(CR r5 §8, sixth round).

| Run | Report | Build | Suite observed | Delivered PASS | FAIL | CONDITION | OPEN | Verdict |
|---|---|---|---|---:|---:|---:|---:|---|
| r1 | `05-qa/2026-12-10-final-report-r1.md` | `4c68e5b` | 403 passed, 1 warning in 36.59s | 67 | 0 | 0 | 47 | CLEAN |
| r2 | `05-qa/2026-12-10-final-report-r2.md` | `4c68e5b` | 403 passed, 1 warning in 31.96s | 67 | 0 | 0 | 47 | CLEAN |
| r3 | `05-qa/2026-12-10-final-report-r3.md` | `4c68e5b` | 403 passed, 1 warning in 32.05s | 67 | 0 | 0 | 47 | CLEAN |

Per-AC tables (§3), the open-scope list (§5), the gates this host cannot run (§6), the
out-of-band TC-018H/I AC map (§8) and the findings (§7) are in each run report; this file is
the index, not a second set of numbers.

## Superseded by TC-024

This index signs `4c68e5b` only. The Phase 2 head was signed separately, as a new sequence, not a
re-run of this one: **`05-qa/TC-024-report.md`** - build `8479f17` (CR-approved code `72d997a` plus
one docs commit), three runs `05-qa/2026-12-10-phase2-report-r{1,2,3}.md`, evidence under
`05-qa/evidence/phase2-r{1,2,3}/`, 67/67 delivered matrix rows PASS plus 6/6 Phase 2 surface rows,
47 rows OPEN, 0 FAIL, 0 CONDITION in each run. The `4c68e5b` reports above stay on disk as the
historical record for that build and are not evidence for the later one.

## Which sha this sign-off covers

- **`4c68e5bd1896e1c35601c8d1186227cf035fdb6a`** only (`2026-12-10T17:33:33+08:00 TC-018I: report foreign stale leases without aborting heartbeats`) - the three runs above.
- Superseded sequences, kept on disk as the historical record and **not** evidence for this build:

| Superseded run | Report | Build | Suite observed | Verdict at that build |
|---|---|---|---|---|
| r1 (2128d51) | `05-qa/archive-2128d51/2026-12-10-final-report-2128d51-r1.md` | `2128d51` | 399 passed, 1 warning in 22.43s | CLEAN (superseded) |
| r2 (2128d51) | `05-qa/archive-2128d51/2026-12-10-final-report-2128d51-r2.md` | `2128d51` | 399 passed, 1 warning in 31.40s | CLEAN (superseded) |
| r3 (2128d51) | `05-qa/archive-2128d51/2026-12-10-final-report-2128d51-r3.md` | `2128d51` | 399 passed, 1 warning in 32.92s | CLEAN (superseded) |
| r1 (b6e938e) | `05-qa/2026-12-10-report-r1.md` | `b6e938e` | 395 passed, 1 warning in 25.14s | CLEAN (superseded) |
| r2 (b6e938e) | `05-qa/2026-12-10-report-r2.md` | `b6e938e` | 395 passed, 1 warning in 33.14s | CLEAN (superseded) |
| r3 (b6e938e) | `05-qa/2026-12-10-report-r3.md` | `b6e938e` | 395 passed, 1 warning in 31.96s | CLEAN (superseded) |

- The `2128d51` sequence (TC-018H) was **replaced**, not re-used: its reports moved to
  `05-qa/archive-2128d51/2026-12-10-final-report-2128d51-r1.md` .. `-r3.md` with their evidence
  under `05-qa/archive-2128d51/evidence/`, and their internal paths were rewritten to match.
  That build carried CR round 4's B4-1 blocker, which `4c68e5b` fixes - so a `2128d51` PASS
  could not stand as this build's evidence even though every row was green there too.
- The `b6e938e` sequence (`report-r{1,2,3}`) stays where it was: it was already superseded and
  its reports were not touched.

## What is signed

- Build `4c68e5bd1896e1c35601c8d1186227cf035fdb6a` (`2026-12-10T17:33:33+08:00 TC-018I: report foreign stale leases without aborting heartbeats`) on `main`;
  `origin/main` = `4c68e5bd1896e1c35601c8d1186227cf035fdb6a`; `git status --porcelain` empty: True.
- Full suite observed by QA: r1: 403 passed, 1 warning in 36.59s; r2: 403 passed, 1 warning in 31.96s; r3: 403 passed, 1 warning in 32.05s - each run executed the suite itself.
- 67/67 delivered rows PASS in **each of the three runs**, with every
  check re-executed per run (r1: 116 files, r2: 116 files, r3: 116 files); the PASS set is identical across the runs and no
  row was graded from another run's output.
- The out-of-band TC-018H/I AC map (`docs/dev-notes-TC-018I.md:57-63`, five ACs) is
  **5/5 PASS in each run** (r1: 5 PASS / 0 FAIL / 0 CONDITION, r2: 5 PASS / 0 FAIL / 0 CONDITION, r3: 5 PASS / 0 FAIL / 0 CONDITION) - graded from the named tests plus a four-scenario
  probe, once per run, because the matrix has no row for that range (CR M-N10).
- 47 `NOT_IMPLEMENTED` rows are `OPEN` scope under D13 - listed in each report, never `PASS`,
  never `FAIL`, and not counted as a condition.
- The three documentary defects below (DD-1..DD-3) do not change a row verdict; they are carried
  open, not fixed. QA does not edit the matrix or the gap register.

## What is NOT signed

- **The matrix does not cover `2128d51..4c68e5b`.** CR M-N10 is open: the lease-revival,
  renew-failure and foreign-heartbeat behaviour has no AC row. The B4-1 close-out above is QA
  evidence produced out-of-band, not a graded matrix row. If [Leader] wants that behaviour
  inside the graded scope, the matrix needs rows; QA will not invent them.
- **CR r5's two new nits are recorded only, not gated.** N5-1 (one committed transaction per
  rejection, inside the service lock: ~15 ms of write per entry per heartbeat, measured
  40.7 / 133.1 / 646.3 ms at 0 / 10 / 40 foreign stale leases) and N5-2 (an unguarded rejection
  write returns `500` after the caller's leases were already revived/extended). CR asked that
  N5-1's timing not become a pass/fail row; QA has not made it one.
- **M-N11 - no TLS, no `Secure` cookie (`app.py:46-56`).** Open and unchanged; CR says it would
  not ship past a localhost pilot without it. No AC row, no gate here, and this harness serves
  plain HTTP on loopback only.
- **The eight gates not run** are listed in §6 of every run report (GitLab write path, real webhook
  delivery, TLS/proxy, Postgres concurrency, browser JS/geometry, real model calls, wall-clock
  calendar behaviour, load). None is implied passed.
- **No pull request exists for this delivery.** `gh pr list --repo andrewunijaya-ship-it/uniorchestra
  --state all` returns nothing (CR r5 §8, sixth round). The code sits on `main` of the fork; the
  fork-and-PR rule is [Git]'s and [Leader]'s to close, and QA does not sign it as delivered.
- **`AC-P2-06` - matrix vs owner decision (open documentary defect).** Matrix says `PARTIAL`;
  `00-brief/decisions-owner-2026-12-10.md` OD-3 says the row "stays OPEN until a second distinct
  model id is configured ... recorded as a debt, not a pass". Graded `PARTIAL` under D13.
  If the Leader adopts OD-3's reading the delivered scope becomes 66 rows and this row moves
  to `OPEN`. QA has not edited the matrix.
- **`AC-P6-01` - evidence text names invariants that do not exist (open documentary defect).**
  The row says "only I14/L7/L8 of the 12 run"; the measured registry is 16 entries, 7
  executable (`I-A`..`I-G`) and 9 `NOT_APPLICABLE` (`L9`, `L10`, `L11`, `I2`, `I3`, `I4`, `I5`,
  `I9`, `I17`). Counts right, labels wrong. Graded `PASS` on the measurement; label not fixed.
- **`00-brief/gap-register.md` header is stale** - it reads `code 15311da · tests 125 passed`,
  16 commits and 278 tests behind this sha. Not fixed by QA.

## Open documentary defects (carried from the earlier index)

| Id | Item | State |
|---|---|---|
| DD-1 | `AC-P2-06`: matrix `PARTIAL` vs owner OD-3 "stays OPEN" | **OPEN** - needs a Leader ruling; graded `PARTIAL` meanwhile |
| DD-2 | `AC-P6-01`: evidence cites `I14/L7/L8`, absent from the registry | **OPEN** - matrix text is wrong; measurement recorded in every run |
| DD-3 | `gap-register.md` header `15311da / 125 passed` | **OPEN** - 16 commits / 278 tests stale |

## Evidence

| Path | Content |
|---|---|
| `05-qa/evidence/final-r1/` | 114 row logs + `000-build-and-suite.log` + `results.json` + `devnote-acs.json` + `000-devnote-acs.log` for run 1 |
| `05-qa/evidence/final-r2/` | the same, executed again for run 2 |
| `05-qa/evidence/final-r3/` | the same, executed again for run 3 |
| `05-qa/evidence/final-r{1,2,3}-stdout.txt` | the runner's stdout for each run |
| `05-qa/evidence/b4-1-closed/probe_b4_1_closed.log` | the first execution of the B4-1 close-out probe (two probe-side errors, corrected - see §11 of the run reports) |
| `05-qa/archive-2128d51/` | the superseded `2128d51` reports and their evidence, paths rewritten |
| `05-qa/harness/` | `rows.py` (114 checks), `runner.py`, `exec_checks.py`, `run_one.py`, `probe_b4_1_closed.py`, `devnote_ac_map.py` |

Re-run one run (rebuilds the whole run, not a copy), then its out-of-band AC map:

```bash
cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \
    --run final-r1 --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r1
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/devnote_ac_map.py \
    --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r1
```

Re-run one row, or the blocker probe alone:

```bash
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/run_one.py AC-P4-14 --repo C:/Users/Admin/work/uniorchestra
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/probe_b4_1_closed.py
```

## Hand-off to [DevOps]

Pass/fail per acceptance criterion: §3 of each run report (114 rows, 67 graded), plus the
five out-of-band ACs in §8 (5/5 PASS in each run).

**The QA gate is met on `4c68e5b` and CR has approved the same sha.** The one deployment
caveat QA can see is CR's carried M-N11: no TLS and no `Secure` cookie, so nothing beyond a
localhost pilot. That is a DevOps/Leader call, not a QA row, and it is not in any AC.
Any new commit resets this sequence: three fresh runs on the new sha, starting at r1.
