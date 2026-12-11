# UniOrchestra - TC-024 QA sign-off report (Phase 2 head)

`TC-024` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `8479f17ef316e142701eac40bf59c83fef4adc12`, read-only

## Verdict

**QA GATE PASSED - 3/3 clean runs on build `8479f17`.** Delivered matrix scope: 67/67 PASS, 0 FAIL, 0 CONDITION; TC-024 Phase 2 surface: 6/6 PASS in each run; 47 matrix rows OPEN (out of delivered scope).

CR round 8 (`04-cr/2026-12-10-code-review-r8.md`) is **APPROVED - 0 BLOCKER / 0 MAJOR / 2 NIT** and names `72d997a227c0e3dc87b488941706c1c32b09ec09` as the sha it approves. The head tested here is one commit later; the delta is docs-only:

```
docs/dev-notes-TC-023G.md | 127 ++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 127 insertions(+)
```

so the code tree graded is the code tree CR approved (one documentation file added), and the sha difference is stated rather than papered over.

| Run | Report | Build | Suite observed | Delivered PASS | Phase 2 PASS | FAIL | CONDITION | OPEN | Verdict |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| r1 | `05-qa/2026-12-10-phase2-report-r1.md` | `8479f17` | 460 passed, 1 skipped, 1 warning in 48.83s | 67 | 6/6 | 0 | 0 | 47 | CLEAN |
| r2 | `05-qa/2026-12-10-phase2-report-r2.md` | `8479f17` | 460 passed, 1 skipped, 1 warning in 46.11s | 67 | 6/6 | 0 | 0 | 47 | CLEAN |
| r3 | `05-qa/2026-12-10-phase2-report-r3.md` | `8479f17` | 460 passed, 1 skipped, 1 warning in 42.90s | 67 | 6/6 | 0 | 0 | 47 | CLEAN |

PASS set identical across the three runs (matrix rows): **True**; (Phase 2 rows): **True**.

CI on the tested sha: run `48532547585` (workflow `ci`, head `8479f17ef316e142701eac40bf59c83fef4adc12`, job `test`) concluded **success**, including the step `POSIX symlink refusal test executes (must not skip)` -> `1 passed`. QA read the run and its log through `gh`; it did not re-run the workflow, and no QA row is graded on a CI conclusion.

## Which sha this sign-off covers

- **`8479f17ef316e142701eac40bf59c83fef4adc12`** only - the three runs above, each executed end to end on this tree.
- The code sha CR approved is `72d997a227c0e3dc87b488941706c1c32b09ec09`; `HEAD` adds `docs/dev-notes-TC-023G.md` only (127 insertions, no product/test/CI file).
- The earlier sign-off `TC-019F` covered `4c68e5b`; this is a **new** sign-off, not a re-run of it. Its reports stay at `05-qa/2026-12-10-final-report-r{1,2,3}.md` and `05-qa/TC-019-report.md`.

## What is signed

- Build `8479f17ef316e142701eac40bf59c83fef4adc12` (2026-12-10T19:09:40+08:00 docs: TC-023G dev notes with two-account, URL rejection and POSIX CI evidence); `origin/main` = `8479f17ef316e142701eac40bf59c83fef4adc12`; `git status --porcelain` empty: True.
- r1: full suite **460 passed, 1 skipped, 1 warning in 48.83s** (exit 0); harness fingerprint `bfc44225c4f37af5`.
- r2: full suite **460 passed, 1 skipped, 1 warning in 46.11s** (exit 0); harness fingerprint `737115f684f97a79`.
- r3: full suite **460 passed, 1 skipped, 1 warning in 42.90s** (exit 0); harness fingerprint `0efe77a155e1edd6`.
- **67/67 delivered matrix rows PASS in each of the three runs**, every check re-executed per run; no row was graded from another run's output.
- **6/6 TC-024 Phase 2 rows PASS in each run**, each with its own probe output in `evidence/phase2-r*/TC02*-W*.log`: opt-in refusal with zero HTTP calls; branch/file/MR idempotence; one marker line per job id; empty-window monthly report; faithful export count/order/hashes; CSV formula neutralisation.
- **47 `NOT_IMPLEMENTED` rows remain `OPEN`** under D13 - listed in each report, never PASS, never FAIL.

## What is NOT signed

- **The matrix still does not cover the Phase 2 surface** (CR M-N10 open). The six TC-024 rows are QA evidence produced out-of-band, not graded matrix rows. If the Leader wants them inside the graded scope, the matrix needs rows; QA will not invent them.
- **No real GitLab was touched.** All writes ran through a recording `MockTransport`; real-server duplicate semantics and branch protection were not exercised.
- **`AC-P2-06` (DD-1)**: matrix `PARTIAL` vs owner OD-3 "stays OPEN" - needs a Leader ruling; graded `PARTIAL` meanwhile, so delivered scope is 67, not 66.
- **`AC-P6-01` (DD-2)** label text and **`gap-register.md` header (DD-3)** remain wrong and unfixed by QA.
- **CR nits N8-1/N8-2/N8-3 and carried N7-2, M-N5/7/8/9/11** are recorded, not gated. M-N11 (no TLS, no `Secure` cookie) still limits this to a localhost pilot.
- **No pull request exists** for this delivery (`gh pr list --state all` empty). QA does not sign it as delivered.
- **The eight gates in §7 of each run report were not run** (real GitLab, webhook, TLS, Postgres concurrency, browser JS, real models, wall-clock calendar, load). None is implied passed.

## THE OPEN LIST (47 matrix rows, plus the caveats that are not rows)

Matrix rows graded `OPEN` (47): `AC-P1-02`, `AC-P1-03`, `AC-P1-04`, `AC-P1-08`, `AC-P1-16`, `AC-P1-18`, `AC-P2-03`, `AC-P2-07`, `AC-P2-11`, `AC-P2-13`, `AC-P2-14`, `AC-P2-15`, `AC-P2-16`, `AC-P3-02`, `AC-P3-03`, `AC-P3-05`, `AC-P3-06`, `AC-P3-08`, `AC-P3-11`, `AC-P3-13`, `AC-P3-14`, `AC-P3-15`, `AC-P3-18`, `AC-P4-17`, `AC-P4-18`, `AC-P5-08`, `AC-P5-09`, `AC-P5-10`, `AC-P5-11`, `AC-P5-14`, `AC-P5-15`, `AC-P5-16`, `AC-P5-17`, `AC-P5-18`, `AC-P5-20`, `AC-P6-09`, `AC-P6-10`, `AC-P6-11`, `AC-P6-12`, `AC-P6-13`, `AC-P6-14`, `AC-P6-15`, `AC-P6-16`, `AC-P6-17`, `AC-P6-18`, `AC-P6-19`, `AC-P6-20`.

Open caveats that are **not** rows: M-N10 (no matrix row for the Phase 2 surface), DD-1 (`AC-P2-06` reading), DD-2/DD-3 (documentary), N7-2, M-N5/7/8/9/11, N8-1/2/3, no PR, and the eight unrun gates.

## Evidence

| Path | Content |
|---|---|
| `05-qa/evidence/phase2-r1/` | 114 matrix row logs + 6 Phase 2 row logs + `000-build-and-suite.log` + `results.json` for this run |
| `05-qa/evidence/phase2-r2/` | 114 matrix row logs + 6 Phase 2 row logs + `000-build-and-suite.log` + `results.json` for this run |
| `05-qa/evidence/phase2-r3/` | 114 matrix row logs + 6 Phase 2 row logs + `000-build-and-suite.log` + `results.json` for this run |
| `05-qa/harness/phase2_checks.py` | the six TC-024 probes |
| `05-qa/harness/phase2_rows.py` | the six row definitions and criteria |
| `05-qa/harness/runner.py` | executes matrix rows and Phase 2 rows, writes results.json |
| `05-qa/harness/make_report_phase2.py` | renders these reports from the evidence |

## Hand-off to [DevOps]

Pass/fail per acceptance criterion: §3 of each run report (114 matrix rows, 67 graded) and §4 (6 Phase 2 rows). The QA gate is met on this build and CR has approved the code sha. The one deployment caveat QA can see is CR's carried M-N11: no TLS and no `Secure` cookie, so nothing beyond a localhost pilot. Any new commit resets this sequence: three fresh runs on the new sha, starting at r1.

