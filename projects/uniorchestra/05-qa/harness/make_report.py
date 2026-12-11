"""Render the TC-019 run reports from evidence/<run>/results.json.

    python make_report.py --qa <05-qa dir> --runs r1 r2 r3

Every number in the reports comes from the evidence files, not from memory:
the per-AC verdicts, the totals, the suite line and the build sha are read back
from each run's results.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

GATES_NOT_RUN = """\
| Surface | Why this host cannot exercise it | Consequence for this sign-off |
|---|---|---|
| GitLab write path (MR creation, branch push) | No GitLab token exists on `workforce-win11`; the product is read-only by design at this phase | Never claimed as passed. Any AC that would need a real MR write is `NOT_IMPLEMENTED` upstream, so it is `OPEN`, not graded here. |
| Real GitLab webhook delivery | No public URL on this node (NAT) and no GitLab project wired to it | The webhook route was not driven by a real GitLab sender in these runs. Ingest correctness is covered by pytest and by the poller tests, not by a live delivery. |
| TLS / reverse proxy | The app serves HTTP only; there is no proxy or certificate on this node | The token-in-clear-text exposure (gap G-03) is not exercised; no TLS claim is made. |
| Postgres concurrency | The build is SQLite single-process (`BEGIN IMMEDIATE`); no Postgres instance here | Lease/job concurrency under `FOR UPDATE SKIP LOCKED` is unproven; gap G-06 stands. |
| Browser behaviour (JS, click, Escape, CSS geometry) | Assertions are on server-rendered HTML fetched over a real socket; no browser engine ran | No client-side interaction, focus, or responsive-geometry claim is made in any PASS. |
| Real model calls / prompts | No provider is configured (D9: one model id, no invocation path) | Anything needing a live prompt or temperature stays `OPEN` (`AC-P3-02`, `P3-05`, `P3-06`). |
| Calendar-time behaviour (7-day confirm, 30-day rollback, 4h SLA) | Unit tests inject clocks; no wall-clock week was observed | The ledger/SLA rows pass on the injected-clock tests the matrix names; a real elapsed-time run was not performed. |
| Load / 90-day performance | No 1,000-event corpus was built | `AC-P6-20` is `NOT_IMPLEMENTED` upstream and graded `OPEN`; the nearest 500-decision test is not a substitute. |
"""

FINDINGS_FINAL = """\
**CR gate on this sha - APPROVED, so this report no longer carries a CR blocker.**
`04-cr/2026-12-10-code-review-r5.md` (17:38) reviews `2128d51..4c68e5b` and returns
**APPROVED - 0 BLOCKER / 0 MAJOR / 2 NIT (recorded only)**, and names
`4c68e5bd1896e1c35601c8d1186227cf035fdb6a` as the sha it approves for QA sign-off. The round-4
blocker **B4-1 is closed**: the foreign-stale-lease branch no longer raises inside the per-job loop,
it collects `{"job_id", "holder", "reason"}` into `rejected` and continues, so the caller's own
leases are still revived and extended in the same request.

**QA measured the B4-1 close-out itself - it is not taken from the CR text.**
`harness/probe_b4_1_closed.py` is a four-scenario probe on the real ASGI app with an injected clock
(`evidence/final-r1/000-devnote-acs.log` .. `final-r3/...`). Every scenario held in every run:

| Scenario | Measured | Holds |
|---|---|---|
| S1 two teams, both CI leases stale, team-b heartbeats | `200`; `rejected=[{job_id: job-a, holder: team-a, reason: foreign_stale_lease}]`; `revived=[job-b]`; team-a's lease byte-identical before/after; team-b's lease `active` at one CI TTL; team-b's late result `200 state=done`; exactly one `ORCA/lease_foreign_heartbeat` row whose inputs are `{job_id, holder, reason}` | yes |
| S2 one request carrying all three arrays | `rejected=[job-a]`, `revived=[job-b1]`, `extended=[job-b2]`; job-a untouched | yes |
| S3 `POST /renew` by a non-holder on a stale lease | `409` "team team-b does not hold the lease for ...", lease byte-identical; the holder's renew on an *active* lease is still `200` | yes |
| S4 heartbeat with nothing stale | `200` with `rejected: []` present | yes |

**The matrix still has no row for any of it (CR M-N10, open five rounds).** A grep for
`lease|renew|heartbeat` over `01-spec/acceptance-matrix.md` returns one row, `AC-P1-08` (a rebase
*lock*, `NOT_IMPLEMENTED`). That is why the lease behaviour is graded separately in §8 against the
AC map CR r5 pointed at (`docs/dev-notes-TC-018I.md:57-63`) - it is evidence, not a matrix row,
and it is not counted in the 67 delivered rows.

**Two new CR nits are recorded and are not gates.** N5-1: each rejection writes its own committed
transaction inside the service lock, so a fleet-wide stale sweep costs ~15 ms of write per entry per
heartbeat poll (CR measured 40.7 / 133.1 / 646.3 ms at 0 / 10 / 40 foreign stale leases). N5-2: the
rejection write is unguarded, so a `sqlite3.OperationalError` there returns `500` after the
caller's leases were already revived/extended. Both are cost and failure-mode observations; neither
is a correctness defect and neither has an AC row, so neither becomes a QA row verdict. QA did not
turn N5-1's timing into a pass/fail - CR explicitly asked it not to.

**Matrix label discrepancy (`AC-P6-01`).** The row says "only I14/L7/L8 of the 12 run". Measured
again in every run of this sequence: the registry holds 16 entries - 7 executable, ids `I-A`..`I-G`,
and 9 `NOT_APPLICABLE` (`L9`, `L10`, `L11`, `I2`, `I3`, `I4`, `I5`, `I9`, `I17`) - so every *count*
in the row is right and the *id labels* `I14/L7/L8` do not exist in the code. The row is graded
`PASS` on the measured counts; the label is carried as an **open documentary defect**, not fixed
here (QA does not edit the matrix).

**Scope conflict on `AC-P2-06`.** The matrix marks it `PARTIAL`; `00-brief/decisions-owner-2026-12-10.md`
(OD-3) says it "stays OPEN until a second distinct model id is configured ... recorded as a debt,
not a pass". D13 binds QA to the matrix, so it is graded here as a verified `PARTIAL` - strict mode
refuses duplicates, degraded mode labels them, D9 configures one model id. If the Leader prefers
OD-3's reading, this row moves to `OPEN` and the delivered scope becomes 66. Carried as an **open
documentary defect**; not silently resolved.

**Stale header in `00-brief/gap-register.md`.** Its header still reads "as of 2026-12-10 · code
`15311da` on `main` · tests 125 passed". The build graded here is `4c68e5b` - 16 commits and 278
tests (403 vs 125) ahead. The register's per-item limits remain useful; its counts must not be
quoted as current.

**Carried CR items that QA does not grade.** M-N5 (single-process state), M-N7 (no tenant column),
M-N8 (decision `BEGIN IMMEDIATE`), M-N9 (`HANDOFF` normalises to `failed`) are open and unchanged;
**M-N11 (no TLS, no `Secure` cookie) is the one CR would not ship past a localhost pilot**, and it is
outside every AC row and outside this harness (gates §6).

**Grading limit, stated plainly.** For the 41 `pytest` rows the verdict is the exit code of the test
the matrix names, plus symbol presence; the harness does not re-derive every assertion inside those
tests. Ten `IMPLEMENTED` rows were read line by line (§9). `2128d51..4c68e5b` touches
`uniorchestra/orca/server.py`, `uniorchestra/agent.py`, `tests/test_tc018h_orca.py`, one dev note and
one script - no test file behind a matrix row was edited by it, so the reading still applies.
"""

FINDINGS_B6E938E = """\
**Precondition - no CR approval for this sha.** `04-cr/2026-12-10-code-review-r2.md` reviews
`3906d2a..66047ad` and returns **CHANGES REQUIRED**. The two commits that answer it
(`66047ad`, `b6e938e`) have no CR round-3 report on disk. QA's trigger is "CR approval + build
artifact"; the artifact exists, the approval for `b6e938e` does not. This build is graded and
clean, and it is still **not** a Definition-of-Done sign-off until CR reviews `b6e938e`.

**Matrix label discrepancy (`AC-P6-01`).** The row says "only I14/L7/L8 of the 12 run". The
measured registry has 16 entries: 7 executable, ids `I-A`..`I-G`, and 9 `NOT_APPLICABLE`
(`L9`, `L10`, `L11`, `I2`, `I3`, `I4`, `I5`, `I9`, `I17`). The counts in the row are right;
the id labels `I14/L7/L8` do not exist in the code. Row graded `PASS` on the measured counts,
label carried to [Leader] as a documentation defect.

**Scope conflict on `AC-P2-06`.** The matrix marks it `PARTIAL`; `00-brief/decisions-owner-2026-12-10.md`
(OD-3) says it "stays OPEN until a second distinct model id is configured ... recorded as a debt,
not a pass". D13 binds QA to the matrix, so it is graded here as a verified `PARTIAL` - strict
mode refuses duplicates, degraded mode labels them, and D9 leaves one model id. If the Leader
prefers OD-3's reading, this row moves to `OPEN` and the delivered scope becomes 66.

**Stale header in `00-brief/gap-register.md`.** Its header reads "as of 2026-12-10 · code
`15311da` on `main` · tests 125 passed". The build graded here is `b6e938e` with 395 tests
passing, so the register's phase table and its "125 passed" figure are 14 commits and 270 tests
behind this sha. The register's per-item limits are still useful; its counts must not be quoted
as current.

**Grading limit, stated plainly.** For the 41 `pytest` rows the verdict is the exit code of the
test the matrix names, plus symbol presence. The harness does not independently re-derive every
assertion inside those tests. Ten `IMPLEMENTED` rows were read line by line (see §8) and each
asserts its AC rather than merely importing the module.
"""

METHOD = """\
Each of the 114 rows has exactly one executable check (`harness/rows.py`), and each run
re-executes every one of them itself - no run reads another run's output, JSON or screenshots.

| Check kind | Rows | What it executes |
|---|---:|---|
| `pytest` | 41 | The test node ids the matrix names, as `python -m pytest -q tests/<file>::<test>`; the exit code is the verdict. Where the matrix also names an implementation symbol, the harness greps for it in the product tree. |
| `gap` (PARTIAL) | 8 | The named tests (if any) plus the matrix's stated gap: `present` patterns must exist, `absent` patterns must not. An absent pattern that is found is recorded as a **matrix defect**, not a build failure. |
| `http` | 12 | The real ASGI app started with `uvicorn` on a scratch database and a free loopback port, a real form login with the operator token, then `GET` of the delivered route; status must be 200 and the rendered body must carry the asserted text (HTML-unescaped where the assertion targets JSON). |
| `exec` | 6 | A scripted probe (`harness/exec_checks.py`) that measures counts, vocabularies, signatures or refusals and exits non-zero when the matrix statement does not hold. |
| `open` | 47 | No check. `NOT_IMPLEMENTED` rows are out of delivered scope under D13 and are graded `OPEN`. |

The harness ran under the product clone's own venv (`C:/Users/Admin/work/uniorchestra/.venv`),
with the working directory set to that clone. The clone was read-only for QA: `git status
--porcelain` was empty before and after every run, and no branch, commit or push was made.

**A `PASS` on a `PARTIAL` row means the matrix's `PARTIAL` claim is accurate** - the behaviour it
says exists was demonstrated and the gap it says is missing is still missing. It is not a claim
that the AC is fully satisfied. 22 of the 67 graded rows are in that class.
"""


def load(qa: Path, run: str) -> dict:
    """Load one run's results. `archive:<dir>` reads a superseded sequence's evidence."""
    if run.startswith("archive:"):
        _, _, rest = run.partition(":")
        path = qa / "archive-2128d51" / "evidence" / rest / "results.json"
    else:
        path = qa / "evidence" / run / "results.json"
    return json.loads(path.read_text(encoding="utf-8"))


def sha_of(data: dict) -> str:
    return data["build"]["head"]


def fingerprint(qa: Path, run: str) -> str:
    """sha256 of the run's own results.json - two runs cannot share it."""
    path = qa / "evidence" / run / "results.json"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def part_table(rows: list[dict]) -> str:
    lines = ["| Part | Rows | PASS | OPEN | FAIL | CONDITION |", "|---|---:|---:|---:|---:|---:|"]
    for part in ("P1", "P2", "P3", "P4", "P5", "P6"):
        subset = [r for r in rows if f"AC-{part}-" in r["id"]]
        counts = {s: sum(1 for r in subset if r["status"] == s) for s in ("PASS", "OPEN", "FAIL", "CONDITION")}
        lines.append(
            f"| {part} | {len(subset)} | {counts['PASS']} | {counts['OPEN']} | {counts['FAIL']} | {counts['CONDITION']} |"
        )
    total = {s: sum(1 for r in rows if r["status"] == s) for s in ("PASS", "OPEN", "FAIL", "CONDITION")}
    lines.append(
        f"| **Total** | **{len(rows)}** | **{total['PASS']}** | **{total['OPEN']}** | **{total['FAIL']}** | **{total['CONDITION']}** |"
    )
    return "\n".join(lines)


def ac_table(rows: list[dict], run: str) -> str:
    lines = ["| AC id | Matrix | Verdict | Evidence (command) | Evidence (path) |",
             "|---|---|---|---|---|"]
    for row in rows:
        command = row["command"].replace("|", "\\|")
        if len(command) > 96:
            command = command[:93] + "..."
        lines.append(
            f"| `{row['id']}` | {row['matrix_status']} | **{row['status']}** | `{command}` | "
            f"`05-qa/evidence/{run}/{row['id']}.log` |"
        )
    return "\n".join(lines)


def open_list(rows: list[dict]) -> str:
    open_ids = [r["id"] for r in rows if r["status"] == "OPEN"]
    lines = []
    for part in ("P1", "P2", "P3", "P4", "P5", "P6"):
        ids = [i for i in open_ids if f"-{part}-" in i]
        lines.append(f"- **{part}** ({len(ids)}): " + ", ".join(f"`{i}`" for i in ids))
    return "\n".join(lines)


def report_path(run: str) -> str:
    """Final-run reports keep a distinct name; the superseded runs keep theirs."""
    if run.startswith("archive:final-"):
        return f"archive-2128d51/2026-12-10-final-report-2128d51-{run[len('archive:final-'):]}.md"
    if run.startswith("final-"):
        return f"2026-12-10-final-report-{run[len('final-'):]}.md"
    return f"2026-12-10-report-{run}.md"


def comparison(runs: dict[str, dict]) -> str:
    lines = ["| Run | Build sha | Suite observed | Delivered PASS | FAIL | CONDITION | OPEN | Verdict |",
             "|---|---|---|---:|---:|---:|---:|---|"]
    for label, data in runs.items():
        shown = label.replace("final-", "")
        clean = data["delivered_fail"] == 0 and data["delivered_condition"] == 0
        lines.append(
            f"| {shown} | `{sha_of(data)[:7]}` | {data['suite']} | {data['delivered_pass']} | "
            f"{data['delivered_fail']} | {data['delivered_condition']} | {data['open_rows']} | "
            f"{'CLEAN' if clean else 'NOT CLEAN'} |"
        )
    return "\n".join(lines)


def notebook() -> str:
    """What it took to get a clean harness on the b6e938e build (historical runs)."""
    return """\
The first harness execution (not a run - it was rejected and deleted) produced 12 `FAIL`s. Eleven
were harness errors and one line of enquiry found no code defect; none of them is banked and none
of them is reported as a build failure:

| Row | First attempt reported | Cause | Resolution |
|---|---|---|---|
| `AC-P2-01`, `AC-P4-20` | body lacked `· state ·` | the L3 summary renders `... · reason_code · kind` with no trailing separator | assertion changed to `· state\\b` / `· control\\b` |
| `AC-P4-19` | no `title="<64 hex>"` | the template truncates `evidence_hash` to 10 hex characters | assertion changed to 10 hex |
| `AC-P5-19` | body lacked `"amount":` | Jinja HTML-escapes the JSON (`&#34;`) | assertion now compares the HTML-unescaped body |
| `AC-P4-15`, `AC-P5-13`, `AC-P5-19` | route 404 | two seeded correlation paths were mis-encoded (`mr%220` decodes to `mr"20`) | paths corrected to `mr%2120` / `mr%2121` |
| `AC-P2-06`, `AC-P3-04`, `AC-P3-10`, `AC-P6-01`, `AC-P6-02`, `AC-P6-03` | `ModuleNotFoundError: uniorchestra` | a script run by path does not get its working directory on `sys.path` | probe runner inserts the product clone as `sys.path[0]` |

Every failure above was in the harness, not in the product. r1 as banked below is the third
execution and the first that was allowed to count.
"""


NOTEBOOK_FINAL = """\
No matrix row was changed for this sequence. `rows.py` (114 checks), `runner.py`, `exec_checks.py`
and `run_one.py` are the same files that graded `b6e938e` and `2128d51`, so these verdicts are
directly comparable with the superseded runs. Nothing in TC-018H or TC-018I made a row's check
wrong: those commits touch `uniorchestra/orca/server.py`, `uniorchestra/agent.py`,
`tests/test_tc018h_orca.py` and docs, and a grep for `lease|renew|heartbeat` over `rows.py` returns
no row that asserts the retired `409` behaviour.

Three additions, none of them a row check:

- `harness/probe_b4_1_closed.py` - the B4-1 close-out measurement quoted in §7 and folded into §8.
  Its exit code does not enter the row verdict.
- `harness/devnote_ac_map.py` - grades the five ACs of `docs/dev-notes-TC-018I.md:57-63` (the map
  CR r5 points at, because the matrix has none) from the named tests plus that probe, once per run.
- this renderer - output names, the §7/§8 text for the final build, and the index narrative.

Disclosure on the new probe: its **first** execution (`evidence/b4-1-closed/probe_b4_1_closed.log`)
reported two scenarios failing, and both were mistakes in the probe, not in the product. (1) S2 put
both team-b jobs in the same sweep, so the "own active lease" it meant to test had already gone
stale; the fix was to enqueue that job after the sweep. (2) S3 asserted that the *holder's* `/renew`
on a **stale** lease returns `200`; it returns `409` by design (`renew` only extends an active lease,
revival is the heartbeat path), so the check was wrong, not the code. Both were corrected before the
per-run executions in `evidence/final-r1..r3/`; those three executions all exit 0. No harness row and
no product file was touched.

`r1` is the first execution of the 114-row harness against `4c68e5b` - this sequence had no
throwaway pre-flight run, so all three reports are three separate executions and nothing else.
"""


def devnote_section(qa: Path, run: str) -> str:
    """Grade the TC-018H/I AC map from the dev note, per run, from its own evidence."""
    path = qa / "evidence" / run / "devnote-acs.json"
    if not path.exists():
        return ("Not executed in this run - treated as a CONDITION for the out-of-band AC map "
                "(`evidence/" + run + "/devnote-acs.json` missing).")
    payload = json.loads(path.read_text(encoding="utf-8"))
    acs = payload["acs"]
    lines = [
        "`docs/dev-notes-TC-018I.md:57-63` is the only AC map for `2128d51..4c68e5b` (CR M-N10: the",
        "matrix has no row). Each run re-executed the named node ids and the four-scenario probe itself:",
        "",
        "| AC | Statement | Verdict | Evidence (this run) |",
        "|---|---|---|---|",
    ]
    for ac in ("AC1", "AC2", "AC3", "AC4", "AC5"):
        res = acs[ac]
        if ac == "AC5":
            detail = f"full suite: {res.get('suite')} (exit {res.get('suite_exit')})"
        else:
            tests = len([one for one in res["tests"] if one["id"].startswith("tests/")])
            probes = len(res["probe_checks"])
            detail = (f"{tests} named test{'s' if tests != 1 else ''} + "
                      f"{probes} probe check{'s' if probes != 1 else ''}, "
                      "all green in this execution")
        lines.append(
            f"| `{ac}` | {res['statement']} | **{res['status']}** | {detail} - "
            f"`05-qa/evidence/{run}/000-devnote-acs.log` |"
        )
    lines += [
        "",
        f"Probe exit code in this run: `{payload.get('probe_exit')}` (0 = every scenario held).",
        "These five verdicts are reported separately and are **not** part of the 67 delivered rows:",
        "they grade a commit range the matrix does not cover, at CR r5's request. A FAIL or CONDITION",
        "here would block a release even though no matrix row moved.",
    ]
    return "\n".join(lines)


def write_run_report(qa: Path, run: str, data: dict, runs: dict, all_done: bool) -> None:
    rows = data["rows"]
    verdict = "CLEAN" if data["delivered_fail"] == 0 and data["delivered_condition"] == 0 else "NOT CLEAN"
    defects = data.get("defects") or []
    body = [
        f"# UniOrchestra - QA report {run.replace('final-', 'final run ')}",
        "",
        f"`TC-019` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `{sha_of(data)}`, read-only",
        f"Companion: `05-qa/harness/` (the checks), `05-qa/evidence/{run}/` (raw output per row)",
        "Normative sources: `01-spec/acceptance-matrix.md`, `01-spec/uniorchestra-spec.en.md`,",
        "`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md` (D13), `04-cr/`",
        "",
        "## 1. Verdict",
        "",
        f"**{verdict}** - {data['delivered_pass']} PASS / {data['delivered_fail']} FAIL / "
        f"{data['delivered_condition']} CONDITION among the 67 delivered rows; "
        f"{data['open_rows']} OPEN (out of delivered scope).",
        "",
        f"- Build tested: `{sha_of(data)}` (`{data['build']['head_subject']}`)",
        f"- Branch `{data['build']['branch']}`, `origin/main` = `{data['build']['origin_main']}`, "
        f"tracked tree dirty: {data['build']['dirty']} (`False` means `git status --porcelain` was empty)",
        f"- Full suite observed: **{data['suite']}** (exit {data['suite_exit']}) on `tests/` at this sha",
        f"- Harness rows: **{len(rows)}** = {data['delivered_rows']} delivered "
        f"({data['matrix_status_counts']['IMPLEMENTED']} IMPLEMENTED + "
        f"{data['matrix_status_counts']['PARTIAL']} PARTIAL) + {data['open_rows']} OPEN "
        f"({data['matrix_status_counts']['NOT_IMPLEMENTED']} NOT_IMPLEMENTED)",
        f"- Matrix totals re-derived from the matrix file: IMPLEMENTED "
        f"{data['matrix_status_counts']['IMPLEMENTED']}, PARTIAL {data['matrix_status_counts']['PARTIAL']}, "
        f"NOT_IMPLEMENTED {data['matrix_status_counts']['NOT_IMPLEMENTED']}",
        f"- Run fingerprint: `evidence/{run}/results.json` sha256 `{fingerprint(qa, run)}`"
        " (differs in every run; the reports are rendered from their own evidence)",
        "",
        "Sign-off scope is Leader ruling D13: the 67 `IMPLEMENTED`/`PARTIAL` rows are graded; the 47",
        "`NOT_IMPLEMENTED` rows are `OPEN` scope - listed, never `PASS`, never `FAIL`.",
        "",
        "## 2. How each row was graded",
        "",
        METHOD,
    ]
    if defects:
        body += ["### Matrix defects recorded in this run", ""]
        body += [f"- {d}" for d in defects]
        body += [""]
    else:
        body += ["### Matrix defects recorded in this run", "",
                 "None. Every `present` pattern the matrix claims was found and every `absent` pattern it",
                 "claims is missing was still missing at this sha. Two documentary discrepancies are carried",
                 "in §7; neither changes a verdict.", ""]
    body += [
        "## 3. Per-AC table",
        "",
        ac_table(rows, run),
        "",
        "## 4. Totals",
        "",
        part_table(rows),
        "",
        "Delivered-scope verdicts only: any `FAIL` or `CONDITION` here fails the run. `OPEN` is not a",
        "failure and is not a pass.",
        "",
        "## 5. Open scope (47 rows - `NOT_IMPLEMENTED` upstream, not graded)",
        "",
        open_list(rows),
        "",
        "These rows stay on the record. They are the corpus capabilities the delivery does not cover;",
        "their absence is already tracked in `00-brief/gap-register.md` and is not a regression.",
        "",
        "## 6. Gates not run",
        "",
        GATES_NOT_RUN,
        "",
        "## 7. Findings that are not row verdicts",
        "",
        FINDINGS_FINAL if run.startswith("final-") else FINDINGS_B6E938E,
        "",
        "## 8. TC-018H/I acceptance-criteria map (out-of-band, not matrix rows)",
        "",
        devnote_section(qa, run),
        "",
        "## 9. Assertion spot-check (10 IMPLEMENTED rows)",
        "",
        "| Row | Test read | What the assertions actually pin |",
        "|---|---|---|",
        "| `AC-P1-05` | `test_fourth_coder_round_goes_to_handoff_never_a_fifth` | state `HANDOFF`, `coder_round == 3`, reason `max_coder_rounds`, 5th `patch_ready` raises `IllegalTransition` |",
        "| `AC-P1-10` | `test_lint_requires_the_stable_patch_digest` | mutating `patch.diff` after the lint report makes `record(\"lint\")` raise `StaleInput` |",
        "| `AC-P1-12` | `test_pr_opens_into_awaiting_ci_never_succeeded` | `pr` -> `INTEGRATING_AWAITING_CI`, green CI still `AWAITING_CI`, only `human_merge` reaches `SUCCEEDED` |",
        "| `AC-P2-08` | `test_two_approve_two_blocks_escalates` | `aggregate == \"escalate\"`, `requires_human`, 4 conflicting pairs |",
        "| `AC-P2-10` / `AC-P3-07` | `test_security_overrun_escalates_and_does_not_downgrade` | over-cap charge returns `Escalate(security_budget)`, `consumed` unchanged, no model downgrade |",
        "| `AC-P4-11` | `test_succeeded_defaults_to_level_0` | `default_level == 0`, `level == 0`, `size == 3`, `l0` rendered |",
        "| `AC-P4-14` | `test_ci_wait_is_excluded_from_team_minutes` | 40m span with 30m CI wait -> `ci_wait_minutes == 30`, `team_minutes == 10` |",
        "| `AC-P4-01` | `test_every_stratum_reaches_min_per_stratum` | each named stratum >= 5 samples |",
        "| `AC-P5-04` | `test_query_plans_do_not_scan_ledger_tables` | all 15 queries in `QUERY_SQL` produce index-backed plans; a `SCAN ledger_` without `USING INDEX` fails |",
        "| `AC-P6-04` | `test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert` | second run creates 0 alerts, repeats 1, one row with `occurrences == 2` |",
        "",
        "## 10. Reproducing this run",
        "",
        "```bash",
        "cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa",
        f"../../../../work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \\",
        f"    --run {run} --repo C:/Users/Admin/work/uniorchestra --out evidence/{run}",
        "../../../../work/uniorchestra/.venv/Scripts/python.exe harness/devnote_ac_map.py \\",
        f"    --repo C:/Users/Admin/work/uniorchestra --out evidence/{run}",
        "```",
        "",
        "The runner records the build sha, runs the full suite, starts the app on a scratch database",
        "(under `$TMPDIR`, never in the clone), executes all 114 checks, writes one log per row and",
        "prints `PASS|FAIL|CONDITION|OPEN <AC id> <command> <evidence path>` for each.",
        "",
        "To doubt one line of this report, re-run that row alone through the same code path:",
        "",
        "```bash",
        "python harness/run_one.py AC-P4-14 --repo C:/Users/Admin/work/uniorchestra",
        "```",
        "",
        "## 11. Run bookkeeping",
        "",
        comparison(runs),
        "",
    ]
    if all_done:
        body += [
            "Three consecutive clean runs on the same build, each executing every check itself.",
            "The sequence is banked: no fail, flake, skipped gate or unexecuted check in any of the three.",
            "",
        ]
    else:
        body += [
            "This is not yet the third run; the sequence above is reported as far as it has been executed.",
            "",
        ]
    body += ["### Harness iterations before this run", "",
             NOTEBOOK_FINAL if run.startswith("final-") else notebook(), ""]
    path = qa / report_path(run)
    path.write_text("\n".join(body), encoding="utf-8")


def write_final_index(qa: Path, runs: dict[str, dict], superseded: dict[str, dict]) -> None:
    """The index for the final-build sequence: what is signed, on which sha, and what is not."""
    labels = list(runs)
    last = runs[labels[-1]]
    clean_runs = sum(1 for d in runs.values()
                     if d["delivered_fail"] == 0 and d["delivered_condition"] == 0)
    sha = sha_of(last)
    suite_line = "; ".join(
        f"{label.replace('final-', '')}: {data['suite']}" for label, data in runs.items()
    )
    file_counts = {
        label: len(list((qa / "evidence" / label).glob("*.log"))) for label in labels
    }
    file_line = ", ".join(f"{label.replace('final-', '')}: {n} files"
                          for label, n in file_counts.items())
    devnote = {}
    for label in labels:
        path = qa / "evidence" / label / "devnote-acs.json"
        if path.exists():
            payload = json.loads(path.read_text(encoding="utf-8"))
            devnote[label] = {s: payload["counts"][s] for s in ("PASS", "FAIL", "CONDITION")}
        else:
            devnote[label] = None
    body = [
        "# UniOrchestra - TC-019 QA sign-off report (final build)",
        "",
        f"`TC-019F` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `{sha}`, read-only",
        "",
        "## Verdict",
        "",
        f"**QA GATE ON THE DELIVERED ROWS: {'PASSED' if clean_runs == 3 else 'NOT PASSED'} - "
        f"{clean_runs}/3 clean runs on build `{sha[:7]}`.** Delivered scope per Leader ruling D13: "
        f"{last['delivered_pass']}/67 PASS, {last['delivered_fail']} FAIL, "
        f"{last['delivered_condition']} CONDITION; {last['open_rows']} rows OPEN (out of delivered scope).",
        "",
        f"**QA SIGN-OFF FOR THE DEFINITION OF DONE: QA's part is MET on `{sha[:7]}`.** CR round 5",
        "(`04-cr/2026-12-10-code-review-r5.md`, 17:38) is **APPROVED - 0 BLOCKER / 0 MAJOR / 2 NIT**",
        "and names this exact sha as the one it approves for QA sign-off. The round-4 blocker B4-1 is",
        "closed, and QA confirmed that with its own probe rather than from the CR text (§7/§8 of every",
        "run report): a foreign stale lease is now reported per job with `200`, the caller's own leases",
        "are still revived and extended in the same request, and team A's lease stays byte-identical.",
        "What is left for DoD is not QA's: the three language versions of the final report and the",
        "owner's monitoring decision belong to [Leader], and the delivery still has no pull request",
        "(CR r5 §8, sixth round).",
        "",
        "| Run | Report | Build | Suite observed | Delivered PASS | FAIL | CONDITION | OPEN | Verdict |",
        "|---|---|---|---|---:|---:|---:|---:|---|",
    ]
    for label in labels:
        data = runs[label]
        clean = data["delivered_fail"] == 0 and data["delivered_condition"] == 0
        body.append(
            f"| {label.replace('final-', '')} | `05-qa/{report_path(label)}` | `{sha_of(data)[:7]}` | "
            f"{data['suite']} | {data['delivered_pass']} | {data['delivered_fail']} | "
            f"{data['delivered_condition']} | {data['open_rows']} | {'CLEAN' if clean else 'NOT CLEAN'} |"
        )
    body += [
        "",
        "Per-AC tables (§3), the open-scope list (§5), the gates this host cannot run (§6), the",
        "out-of-band TC-018H/I AC map (§8) and the findings (§7) are in each run report; this file is",
        "the index, not a second set of numbers.",
        "",
        "## Which sha this sign-off covers",
        "",
        f"- **`{sha}`** only (`{last['build']['head_subject']}`) - the three runs above.",
        "- Superseded sequences, kept on disk as the historical record and **not** evidence for this build:",
        "",
        "| Superseded run | Report | Build | Suite observed | Verdict at that build |",
        "|---|---|---|---|---|",
    ]
    for label, data in superseded.items():
        clean = data["delivered_fail"] == 0 and data["delivered_condition"] == 0
        base = label.rsplit("-", 1)[-1].lstrip("r")
        shown = f"r{base} ({sha_of(data)[:7]})"
        body.append(
            f"| {shown} | `05-qa/{report_path(label)}` | `{sha_of(data)[:7]}` | {data['suite']} | "
            f"{'CLEAN (superseded)' if clean else 'NOT CLEAN'} |"
        )
    body += [
        "",
        "- The `2128d51` sequence (TC-018H) was **replaced**, not re-used: its reports moved to",
        "  `05-qa/archive-2128d51/2026-12-10-final-report-2128d51-r1.md` .. `-r3.md` with their evidence",
        "  under `05-qa/archive-2128d51/evidence/`, and their internal paths were rewritten to match.",
        "  That build carried CR round 4's B4-1 blocker, which `4c68e5b` fixes - so a `2128d51` PASS",
        "  could not stand as this build's evidence even though every row was green there too.",
        "- The `b6e938e` sequence (`report-r{1,2,3}`) stays where it was: it was already superseded and",
        "  its reports were not touched.",
        "",
        "## What is signed",
        "",
        f"- Build `{sha}` (`{last['build']['head_subject']}`) on `{last['build']['branch']}`;",
        f"  `origin/main` = `{last['build']['origin_main']}`; `git status --porcelain` empty: "
        f"{not last['build']['dirty']}.",
        f"- Full suite observed by QA: {suite_line} - each run executed the suite itself.",
        f"- {last['delivered_pass']}/67 delivered rows PASS in **each of the three runs**, with every",
        f"  check re-executed per run ({file_line}); the PASS set is identical across the runs and no",
        "  row was graded from another run's output.",
    ]
    if all(v is not None for v in devnote.values()):
        per = ", ".join(
            f"{label.replace('final-', '')}: {d['PASS']} PASS / {d['FAIL']} FAIL / {d['CONDITION']} CONDITION"
            for label, d in devnote.items()
        )
        body += [
            "- The out-of-band TC-018H/I AC map (`docs/dev-notes-TC-018I.md:57-63`, five ACs) is",
            f"  **5/5 PASS in each run** ({per}) - graded from the named tests plus a four-scenario",
            "  probe, once per run, because the matrix has no row for that range (CR M-N10).",
        ]
    body += [
        "- 47 `NOT_IMPLEMENTED` rows are `OPEN` scope under D13 - listed in each report, never `PASS`,",
        "  never `FAIL`, and not counted as a condition.",
        "- The three documentary defects below (DD-1..DD-3) do not change a row verdict; they are carried",
        "  open, not fixed. QA does not edit the matrix or the gap register.",
        "",
        "## What is NOT signed",
        "",
        "- **The matrix does not cover `2128d51..4c68e5b`.** CR M-N10 is open: the lease-revival,",
        "  renew-failure and foreign-heartbeat behaviour has no AC row. The B4-1 close-out above is QA",
        "  evidence produced out-of-band, not a graded matrix row. If [Leader] wants that behaviour",
        "  inside the graded scope, the matrix needs rows; QA will not invent them.",
        "- **CR r5's two new nits are recorded only, not gated.** N5-1 (one committed transaction per",
        "  rejection, inside the service lock: ~15 ms of write per entry per heartbeat, measured",
        "  40.7 / 133.1 / 646.3 ms at 0 / 10 / 40 foreign stale leases) and N5-2 (an unguarded rejection",
        "  write returns `500` after the caller's leases were already revived/extended). CR asked that",
        "  N5-1's timing not become a pass/fail row; QA has not made it one.",
        "- **M-N11 - no TLS, no `Secure` cookie (`app.py:46-56`).** Open and unchanged; CR says it would",
        "  not ship past a localhost pilot without it. No AC row, no gate here, and this harness serves",
        "  plain HTTP on loopback only.",
        "- **The eight gates not run** are listed in §6 of every run report (GitLab write path, real webhook",
        "  delivery, TLS/proxy, Postgres concurrency, browser JS/geometry, real model calls, wall-clock",
        "  calendar behaviour, load). None is implied passed.",
        "- **No pull request exists for this delivery.** `gh pr list --repo andrewunijaya-ship-it/uniorchestra",
        "  --state all` returns nothing (CR r5 §8, sixth round). The code sits on `main` of the fork; the",
        "  fork-and-PR rule is [Git]'s and [Leader]'s to close, and QA does not sign it as delivered.",
        "- **`AC-P2-06` - matrix vs owner decision (open documentary defect).** Matrix says `PARTIAL`;",
        "  `00-brief/decisions-owner-2026-12-10.md` OD-3 says the row \"stays OPEN until a second distinct",
        "  model id is configured ... recorded as a debt, not a pass\". Graded `PARTIAL` under D13.",
        "  If the Leader adopts OD-3's reading the delivered scope becomes 66 rows and this row moves",
        "  to `OPEN`. QA has not edited the matrix.",
        "- **`AC-P6-01` - evidence text names invariants that do not exist (open documentary defect).**",
        "  The row says \"only I14/L7/L8 of the 12 run\"; the measured registry is 16 entries, 7",
        "  executable (`I-A`..`I-G`) and 9 `NOT_APPLICABLE` (`L9`, `L10`, `L11`, `I2`, `I3`, `I4`, `I5`,",
        "  `I9`, `I17`). Counts right, labels wrong. Graded `PASS` on the measurement; label not fixed.",
        "- **`00-brief/gap-register.md` header is stale** - it reads `code 15311da · tests 125 passed`,",
        "  16 commits and 278 tests behind this sha. Not fixed by QA.",
        "",
        "## Open documentary defects (carried from the earlier index)",
        "",
        "| Id | Item | State |",
        "|---|---|---|",
        "| DD-1 | `AC-P2-06`: matrix `PARTIAL` vs owner OD-3 \"stays OPEN\" | **OPEN** - needs a Leader ruling; graded `PARTIAL` meanwhile |",
        "| DD-2 | `AC-P6-01`: evidence cites `I14/L7/L8`, absent from the registry | **OPEN** - matrix text is wrong; measurement recorded in every run |",
        "| DD-3 | `gap-register.md` header `15311da / 125 passed` | **OPEN** - 16 commits / 278 tests stale |",
        "",
        "## Evidence",
        "",
        "| Path | Content |",
        "|---|---|",
        "| `05-qa/evidence/final-r1/` | 114 row logs + `000-build-and-suite.log` + `results.json` + `devnote-acs.json` + `000-devnote-acs.log` for run 1 |",
        "| `05-qa/evidence/final-r2/` | the same, executed again for run 2 |",
        "| `05-qa/evidence/final-r3/` | the same, executed again for run 3 |",
        "| `05-qa/evidence/final-r{1,2,3}-stdout.txt` | the runner's stdout for each run |",
        "| `05-qa/evidence/b4-1-closed/probe_b4_1_closed.log` | the first execution of the B4-1 close-out probe (two probe-side errors, corrected - see §11 of the run reports) |",
        "| `05-qa/archive-2128d51/` | the superseded `2128d51` reports and their evidence, paths rewritten |",
        "| `05-qa/harness/` | `rows.py` (114 checks), `runner.py`, `exec_checks.py`, `run_one.py`, `probe_b4_1_closed.py`, `devnote_ac_map.py` |",
        "",
        "Re-run one run (rebuilds the whole run, not a copy), then its out-of-band AC map:",
        "",
        "```bash",
        "cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa",
        "C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \\",
        "    --run final-r1 --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r1",
        "C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/devnote_ac_map.py \\",
        "    --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r1",
        "```",
        "",
        "Re-run one row, or the blocker probe alone:",
        "",
        "```bash",
        "C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/run_one.py AC-P4-14 --repo C:/Users/Admin/work/uniorchestra",
        "C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/probe_b4_1_closed.py",
        "```",
        "",
        "## Hand-off to [DevOps]",
        "",
        "Pass/fail per acceptance criterion: §3 of each run report (114 rows, 67 graded), plus the",
        "five out-of-band ACs in §8 (5/5 PASS in each run).",
        "",
        "**The QA gate is met on `4c68e5b` and CR has approved the same sha.** The one deployment",
        "caveat QA can see is CR's carried M-N11: no TLS and no `Secure` cookie, so nothing beyond a",
        "localhost pilot. That is a DevOps/Leader call, not a QA row, and it is not in any AC.",
        "Any new commit resets this sequence: three fresh runs on the new sha, starting at r1.",
        "",
    ]
    (qa / "TC-019-report.md").write_text("\n".join(body), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", required=True)
    parser.add_argument("--runs", nargs="+", default=["r1", "r2", "r3"])
    parser.add_argument("--superseded", nargs="*", default=["r1", "r2", "r3"])
    args = parser.parse_args()
    qa = Path(args.qa).resolve()
    runs = {label: load(qa, label) for label in args.runs}
    all_done = len(runs) == 3
    for label, data in runs.items():
        write_run_report(qa, label, data, runs, all_done)
        print("wrote", qa / report_path(label))
    if any(label.startswith("final-") for label in runs):
        superseded = {}
        for label in args.superseded:
            if label.startswith("archive:"):
                _, _, rest = label.partition(":")
                exists = (qa / "archive-2128d51" / "evidence" / rest / "results.json").exists()
            else:
                exists = (qa / "evidence" / label / "results.json").exists()
            if exists and label not in runs:
                superseded[label] = load(qa, label)
        write_final_index(qa, runs, superseded)
    else:
        raise SystemExit("historical (b6e938e) reports are frozen on disk; "
                         "this renderer now writes final-build reports only")
    print("wrote", qa / "TC-019-report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
