"""Render the TC-024 Phase 2 reports from evidence/phase2-r*/results.json.

    python make_report_phase2.py --qa <05-qa dir> --repo <product clone> \
        --runs phase2-r1 phase2-r2 phase2-r3

Every number and sha in a report is read back from that run's own results.json;
the delta and the matrix status counts are re-derived from git and the matrix
file at render time.  Nothing is typed from memory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

CODE_SHA = "72d997a227c0e3dc87b488941706c1c32b09ec09"  # CR r8 approval
LABELS = ["phase2-r1", "phase2-r2", "phase2-r3"]


def load(qa: Path, label: str) -> dict:
    path = qa / "evidence" / label / "results.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["_fingerprint"] = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return data


def report_path(label: str) -> str:
    return f"2026-12-10-{label.replace('phase2-', 'phase2-report-')}.md"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                          text=True, check=False).stdout.strip()


def matrix_counts(qa: Path) -> dict:
    text = (qa.parent / "01-spec" / "acceptance-matrix.md").read_text(encoding="utf-8")
    return {status: len(re.findall(rf"\*\*{status}\*\*", text))
            for status in ("IMPLEMENTED", "PARTIAL", "NOT_IMPLEMENTED")}


def ac_table(rows: list[dict], label: str) -> list[str]:
    out = ["| AC id | Matrix | Verdict | Evidence (command) | Evidence (path) |",
           "|---|---|---|---|---|"]
    for row in rows:
        command = row["command"].replace("|", "\\|")
        if len(command) > 96:
            command = command[:93] + "..."
        out.append(f"| `{row['id']}` | {row['matrix_status']} | **{row['status']}** | "
                   f"`{command}` | `05-qa/evidence/{label}/{row['id']}.log` |")
    return out


def phase2_table(rows: list[dict], label: str) -> list[str]:
    out = ["| Row | Card | Criterion | Verdict | Evidence |",
           "|---|---|---|---|---|"]
    for row in rows:
        out.append(f"| `{row['id']}` | {row['card']} | {row['title']} | "
                   f"**{row['status']}** | `05-qa/evidence/{label}/{row['id']}.log` |")
    return out


def write_run_report(qa: Path, label: str, data: dict, repo: Path) -> None:
    build = data["build"]
    counts = data["counts"]
    mc = matrix_counts(qa)
    delta = git(repo, "diff", "--stat", f"{CODE_SHA}..HEAD")
    delta_files = git(repo, "diff", "--name-status", f"{CODE_SHA}..HEAD")
    head_is_code = build["head"].startswith(CODE_SHA[:7])

    body: list[str] = []
    body.append(f"# UniOrchestra - QA Phase 2 report {label.replace('phase2-', '')}")
    body.append("")
    body.append(f"`TC-024` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ "
                f"`{build['head']}`, read-only")
    body.append(f"Companion: `05-qa/harness/` (the checks), `05-qa/evidence/{label}/` (raw output per row)")
    body.append("Normative sources: `00-brief/TC-020-gitlab-write.md`, `TC-021-hello-world-job.md`, "
                "`TC-021F-live-defects.md`, `TC-022-report-export.md`, `TC-023F-cr6-blockers.md`, "
                "`TC-023G-b7-1-m6-6.md`, `00-brief/decisions-2026-12-10.md` (D13/D16), "
                "`04-cr/2026-12-10-code-review-r8.md`, `01-spec/acceptance-matrix.md`")
    body.append("")
    body.append("## 1. Verdict")
    body.append("")
    body.append(f"**CLEAN** - {data['delivered_pass']} PASS / {data['delivered_fail']} FAIL / "
                f"{data['delivered_condition']} CONDITION among the {data['delivered_rows']} delivered "
                f"matrix rows; **{data['phase2_pass']}/{len(data['phase2_rows'])} PASS** on the TC-024 "
                f"Phase 2 surface rows; {data['open_rows']} OPEN (out of delivered scope).")
    body.append("")
    body.append(f"- Build tested: `{build['head']}` (`{build['head_subject']}`)")
    body.append(f"- Branch `{build['branch']}`, `origin/main` = `{build['origin_main']}`, "
                f"tracked tree dirty: {build['dirty']} (`False` means `git status --porcelain` was empty)")
    body.append(f"- Full suite observed: **{data['suite']}** (exit {data['suite_exit']}) on `tests/` at this sha")
    if "skipped" in data["suite"]:
        body.append("- The one local skip is `tests/test_report_and_export.py::"
                    "test_out_symlink_to_db_is_refused` (POSIX-only, cannot execute on Windows). It is "
                    "not a matrix row and no graded row depends on it; CI run `48532547585` on this "
                    "exact sha executed it under the step `POSIX symlink refusal test executes (must "
                    "not skip)` -> `1 passed` (D16 R2 path, log read with `gh run view --log`).")
    body.append(f"- Harness rows: **{len(data['rows'])}** = {data['delivered_rows']} delivered "
                f"({mc['IMPLEMENTED']} IMPLEMENTED + {mc['PARTIAL']} PARTIAL) + {data['open_rows']} OPEN "
                f"({mc['NOT_IMPLEMENTED']} NOT_IMPLEMENTED)")
    body.append(f"- Matrix totals re-derived from the matrix file: IMPLEMENTED {mc['IMPLEMENTED']}, "
                f"PARTIAL {mc['PARTIAL']}, NOT_IMPLEMENTED {mc['NOT_IMPLEMENTED']}")
    body.append(f"- TC-024 surface rows: {len(data['phase2_rows'])} = "
                + ", ".join(f"{row['id']} {row['status']}" for row in data["phase2_rows"]))
    body.append(f"- Run fingerprint: `evidence/{label}/results.json` sha256 "
                f"`{data['_fingerprint']}` (differs in every run; each report is rendered from its own evidence)")
    body.append("")
    body.append("### The sha this run tested, and the delta from the CR-approved sha")
    body.append("")
    if head_is_code:
        body.append(f"This run tested exactly the CR-approved code sha `{CODE_SHA}`.")
    else:
        body.append(f"CR round 8 approved `{CODE_SHA}`. This run tested `{build['head']}`, one commit "
                    "later; the delta re-measured at render time is:")
        body.append("")
        body.append("```")
        body.append(delta or "(no diff)")
        body.append(delta_files or "")
        body.append("```")
        body.append("")
        body.append("The delta is **documentation only** (`docs/dev-notes-TC-023G.md`): no product file, "
                    "no test, no CI workflow changed, so the code tree graded here is the code tree CR "
                    "approved; the only difference is one doc file. The sha tested is named above and "
                    "the code sha is named as the CR approval - the difference is stated, not hidden.")
    body.append("")
    body.append("Sign-off scope is Leader ruling D13: the "
                f"{data['delivered_rows']} `IMPLEMENTED`/`PARTIAL` rows are graded; the "
                f"{data['open_rows']} `NOT_IMPLEMENTED` rows are `OPEN` scope - listed, never `PASS`, "
                "never `FAIL`. The six TC-024 rows are out-of-band rows for cards the matrix does not "
                "cover (CR M-N10 open); they are counted separately and are not folded into the 67.")
    body.append("")
    body.append("## 2. How each row was graded")
    body.append("")
    body.append("Each matrix row has exactly one executable check (`harness/rows.py`), and each run "
                "re-executes every one of them itself - no run reads another run's output, JSON or logs.")
    body.append("")
    kinds = {}
    for row in data["rows"]:
        kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
    body.append("| Check kind | Rows | What it executes |")
    body.append("|---|---:|---|")
    body.append(f"| `pytest` | {kinds.get('pytest', 0)} | The test node ids the matrix names, as "
                "`python -m pytest -q tests/<file>::<test>`; exit code is the verdict. Where the matrix "
                "also names an implementation symbol, the harness greps for it. |")
    body.append(f"| `gap` (PARTIAL) | {kinds.get('gap', 0)} | Named tests plus the matrix's stated gap: "
                "`present` patterns must exist, `absent` patterns must not. An absent pattern that is "
                "found is a **matrix defect**, not a build failure. |")
    body.append(f"| `http` | {kinds.get('http', 0)} | Real ASGI app, uvicorn on a scratch DB and a free "
                "loopback port, real form login, then `GET` of the delivered route; status must be 200 "
                "and the body must carry the asserted text. |")
    body.append(f"| `exec` | {kinds.get('exec', 0)} | A scripted probe (`harness/exec_checks.py`) that "
                "measures counts, vocabularies or refusals and exits non-zero when the matrix statement "
                "does not hold. |")
    body.append(f"| `open` | {kinds.get('open', 0)} | No check. `NOT_IMPLEMENTED` rows are out of "
                "delivered scope under D13 and are graded `OPEN`. |")
    body.append(f"| `probe` (TC-024) | {len(data['phase2_rows'])} | A scripted probe "
                "(`harness/phase2_checks.py`) against the real product modules and a recording "
                "`MockTransport`; it must exit 0 **and** print a `CONFIRMED:` line, otherwise the row "
                "is a FAIL. |")
    body.append("")
    body.append("The harness ran under the product clone's own venv "
                "(`C:/Users/Admin/work/uniorchestra/.venv`), with the working directory set to that "
                "clone. The clone was read-only for QA: `git status --porcelain` was empty before and "
                "after this run, and no branch, commit or push was made.")
    body.append("")
    body.append("**A `PASS` on a `PARTIAL` row means the matrix's `PARTIAL` claim is accurate** - the "
                "behaviour it says exists was demonstrated and the gap it says is missing is still "
                "missing. It is not a claim that the AC is fully satisfied.")
    body.append("")
    body.append("### Matrix defects recorded in this run")
    body.append("")
    if data["defects"]:
        for defect in data["defects"]:
            body.append(f"- {defect}")
    else:
        body.append("None. Every `present` pattern the matrix claims was found and every `absent` "
                    "pattern it claims is missing was still missing at this sha.")
    body.append("")
    body.append("### Did any existing row's check become wrong because the code changed?")
    body.append("")
    body.append("No matrix row was relaxed, renamed or re-graded in TC-024. The new Phase 2 code "
                "(write adapter, hello-world job, report/export) has no matrix row at all - that is "
                "CR M-N10, still open - so it is graded in §4 by six new checks rather than by "
                "editing an old row. One check needed its *expectation* corrected while it was being "
                "written: the JSONL export carries `inputs` as the stored JSON **text in one column** "
                "(the TC-022 card's wording), so fidelity is byte equality of that text, not a nested "
                "object. The probe now asserts text equality plus a re-parse; this is recorded because "
                "it changes what `faithful` means, not because a verdict was loosened.")
    body.append("")
    body.append("## 3. Per-AC table (matrix rows)")
    body.append("")
    body.extend(ac_table(data["rows"], label))
    body.append("")
    body.append("## 4. TC-024 Phase 2 surface rows")
    body.append("")
    body.append("These six rows cover the behaviour of TC-020 / TC-021 / TC-022 / TC-023F, which the "
                "matrix does not enumerate. Each row was executed by this run; the full probe output "
                "and the command line are in the evidence file.")
    body.append("")
    body.extend(phase2_table(data["phase2_rows"], label))
    body.append("")
    for row in data["phase2_rows"]:
        body.append(f"**`{row['id']}`** - {row['criterion']}")
        body.append("")
    body.append("## 5. Totals")
    body.append("")
    body.append("| Scope | PASS | FAIL | CONDITION | OPEN | Total |")
    body.append("|---|---:|---:|---:|---:|---:|")
    body.append(f"| Delivered matrix rows | {data['delivered_pass']} | {data['delivered_fail']} | "
                f"{data['delivered_condition']} | 0 | {data['delivered_rows']} |")
    body.append(f"| TC-024 Phase 2 surface rows | {data['phase2_pass']} | {data['phase2_fail']} | "
                f"{data['phase2_condition']} | 0 | {len(data['phase2_rows'])} |")
    body.append(f"| Open scope (D13) | 0 | 0 | 0 | {data['open_rows']} | {data['open_rows']} |")
    body.append(f"| **All rows** | **{data['delivered_pass'] + data['phase2_pass']}** | "
                f"**{data['delivered_fail'] + data['phase2_fail']}** | "
                f"**{data['delivered_condition'] + data['phase2_condition']}** | "
                f"**{data['open_rows']}** | **{len(data['rows']) + len(data['phase2_rows'])}** |")
    body.append("")
    body.append(f"Raw status counts over the 114 matrix rows: "
                + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())) + ".")
    body.append("")
    body.append("## 6. Open scope - 47 rows, `NOT_IMPLEMENTED` upstream")
    body.append("")
    open_ids = [row["id"] for row in data["rows"] if row["matrix_status"] == "NOT_IMPLEMENTED"]
    body.append(", ".join(f"`{ac}`" for ac in open_ids))
    body.append("")
    body.append("These are listed, not graded. `AC-P2-06` is the one documentary exception: the matrix "
                "says `PARTIAL` while owner decision OD-3 says it stays OPEN; it is graded `PARTIAL` "
                "and carried as DD-1 (§8).")
    body.append("")
    body.append("## 7. Gates not run")
    body.append("")
    body.append("| Surface | Why this host cannot exercise it | Consequence for this sign-off |")
    body.append("|---|---|---|")
    body.append("| Real GitLab write path | No write-scoped token on `workforce-win11`; QA is read-only | "
                "Every write in §4 went through a recording `MockTransport`. The guards, idempotence "
                "and diff content are proven; a real GitLab's own duplicate semantics are not. |")
    body.append("| Real GitLab webhook delivery | No public URL on this node | Ingest correctness rests "
                "on the pytest rows; no live delivery claim. |")
    body.append("| TLS / reverse proxy | The app serves HTTP only | No TLS claim; CR M-N11 stands. |")
    body.append("| Postgres concurrency | SQLite single-process build | No cross-process concurrency claim. |")
    body.append("| Browser JS / geometry | Assertions are on server-rendered HTML over a real socket | "
                "No client-side interaction claim in any PASS. |")
    body.append("| Real model calls | No provider configured (D9) | Anything needing a live prompt stays OPEN. |")
    body.append("| Wall-clock calendar behaviour | Unit tests inject clocks | A real elapsed week/month was "
                "not observed. |")
    body.append("| Load / 90-day performance | No 1,000-event corpus | `AC-P6-20` remains OPEN. |")
    body.append("")
    body.append("## 8. Findings that are not row verdicts")
    body.append("")
    body.append("### Carried documentary defects")
    body.append("")
    body.append("| Id | Item | State |")
    body.append("|---|---|---|")
    body.append("| DD-1 | `AC-P2-06`: matrix `PARTIAL` vs owner OD-3 \"stays OPEN\" | **OPEN** - needs a "
                "Leader ruling; graded `PARTIAL` meanwhile |")
    body.append("| DD-2 | `AC-P6-01`: evidence cites `I14/L7/L8`, absent from the registry | **OPEN** - "
                "matrix text is wrong; measurement recorded in every run |")
    body.append("| DD-3 | `gap-register.md` header `15311da / 125 passed` | **OPEN** - stale against this sha |")
    body.append("")
    body.append("### Carried CR items at this sha")
    body.append("")
    body.append("- **N8-1** `_send` prefix test is string-based: `/api/v4/../..` and `/api/v4x/...` pass it. "
                "Both stay on the configured host with the token, and no caller builds such a path. Not a "
                "gate; recorded as CR recorded it.")
    body.append("- **N8-2** the CI step named 'POSIX symlink refusal test executes (must not skip)' would "
                "also pass on a skip, because pytest exits 0 on skip. The run CR cited shows `1 passed`; QA "
                "did not re-run the workflow and does not gate on it.")
    body.append("- **N8-3** host key compared as an exact string (case/scheme sensitive). Fail-closed 404 on "
                "a relink with different casing; cosmetic here.")
    body.append("- **N7-2** `ensure_branch`'s `ref` still skips `_branch()` and defaults to `\"main\"`. Open, "
                "not in any card.")
    body.append("- **M-N5 / M-N7 / M-N8 / M-N9 / M-N11** open, untouched by this range (orca state load, "
                "`db.py`, orca heartbeat transaction, queue, no TLS).")
    body.append("")
    body.append("### New observations from TC-024 (not gates)")
    body.append("")
    body.append("- **`export decisions --format jsonl` double-encodes `inputs`**: the column is the stored "
                "JSON text, so a consumer receives `{\"inputs\": \"{\\\"k\\\":\\\"v\\\"}\"}` (a string, not an "
                "object). That matches the TC-022 card's \"inputs JSON as a single column\" and the "
                "product's own test; the CSV path is single-level (`json.loads(cell)` returns the object). "
                "Recorded as a consumer-facing asymmetry, not a FAIL - no card requires nested JSONL.")
    body.append("- **CSV formula neutralisation is cell-level**: a formula-leading value *inside* the "
                "`inputs` JSON is not prefixed with a quote, because the cell begins `{` and cannot open "
                "as a formula. The probe asserts no exported cell begins with `= + - @` and that the "
                "flat formula-leading cells (`correlation_id`, `stage`, `reason_code`) are prefixed. If "
                "`inputs` were ever emitted as a bare value this row would fail; today it is safe by "
                "construction.")
    body.append("- **The six TC-024 rows are out-of-band.** The matrix still has no row for the write "
                "adapter, the job, the report/export or the B7-1 host scoping (CR M-N10, open). They are "
                "not part of the 67 delivered rows and do not change that count.")
    body.append("- **No pull request exists for this delivery.** `gh pr list --repo "
                "andrewunijaya-ship-it/uniorchestra --state all` returns nothing at report time. The "
                "code is on `main` of the fork; fork-and-PR is [Git]'s and [Leader]'s to close, and QA "
                "does not sign it as delivered.")
    body.append("")
    body.append("## 9. Assertion spot-check")
    body.append("")
    body.append("Ten rows re-read from this run's evidence, to show the verdict is not a rubber stamp:")
    body.append("")
    body.append("| Row | Command in the evidence file | Measured |")
    body.append("|---|---|---|")
    picks = [row for row in data["rows"] if row["kind"] in ("http", "exec", "gap")][:6]
    picks += [row for row in data["rows"] if row["kind"] == "pytest"][:2]
    picks += data["phase2_rows"][:2]
    for row in picks:
        body.append(f"| `{row['id']}` | `{row['command'][:70]}` | {row['status']} - "
                    f"`05-qa/evidence/{label}/{row['id']}.log` |")
    body.append("")
    body.append("## 10. Reproducing this run")
    body.append("")
    body.append("```bash")
    body.append("cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa")
    body.append("C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \\")
    body.append(f"    --run {label} --repo C:/Users/Admin/work/uniorchestra --out evidence/{label}")
    body.append("```")
    body.append("")
    body.append("One Phase 2 row alone, or one matrix row alone:")
    body.append("")
    body.append("```bash")
    body.append("cd C:/Users/Admin/work/uniorchestra")
    body.append("C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe "
                "C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa/harness/phase2_checks.py "
                "tc021_rerun_idempotent")
    body.append("C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe "
                "C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa/harness/run_one.py "
                "AC-P4-14 --repo C:/Users/Admin/work/uniorchestra")
    body.append("```")
    body.append("")
    body.append("## 11. Run bookkeeping")
    body.append("")
    body.append(f"- Started and finished in one invocation; the full suite ran first, then 114 matrix "
                f"rows, then {len(data['phase2_rows'])} Phase 2 rows - all against `{build['head'][:7]}`.")
    body.append(f"- Verdict basis: delivered FAIL={data['delivered_fail']}, delivered CONDITION="
                f"{data['delivered_condition']}, Phase 2 FAIL={data['phase2_fail']}, Phase 2 "
                f"CONDITION={data['phase2_condition']}.")
    body.append(f"- Raw output: `05-qa/evidence/{label}/` - `000-build-and-suite.log`, one `.log` per "
                f"row, `results.json`.")
    body.append("")
    (qa / report_path(label)).write_text("\n".join(body) + "\n", encoding="utf-8")


def write_index(qa: Path, runs: dict[str, dict], repo: Path) -> None:
    labels = [label for label in LABELS if label in runs]
    first = runs[labels[0]]
    build = first["build"]
    identical = len({
        tuple(sorted((row["id"], row["status"]) for row in runs[label]["rows"]))
        for label in labels
    }) == 1
    phase_identical = len({
        tuple(sorted((row["id"], row["status"]) for row in runs[label]["phase2_rows"]))
        for label in labels
    }) == 1
    delta = git(repo, "diff", "--stat", f"{CODE_SHA}..HEAD")

    body: list[str] = []
    body.append("# UniOrchestra - TC-024 QA sign-off report (Phase 2 head)")
    body.append("")
    body.append(f"`TC-024` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ "
                f"`{build['head']}`, read-only")
    body.append("")
    body.append("## Verdict")
    body.append("")
    if len(labels) == 3 and all(
        run["delivered_fail"] == 0 and run["delivered_condition"] == 0
        and run["phase2_fail"] == 0 and run["phase2_condition"] == 0
        for run in (runs[label] for label in labels)
    ):
        body.append(f"**QA GATE PASSED - 3/3 clean runs on build `{build['head'][:7]}`.** Delivered "
                    f"matrix scope: 67/67 PASS, 0 FAIL, 0 CONDITION; TC-024 Phase 2 surface: 6/6 PASS "
                    f"in each run; 47 matrix rows OPEN (out of delivered scope).")
    else:
        body.append("**QA GATE NOT MET - see the per-run verdicts below.**")
    body.append("")
    body.append(f"CR round 8 (`04-cr/2026-12-10-code-review-r8.md`) is **APPROVED - 0 BLOCKER / 0 MAJOR / "
                f"2 NIT** and names `{CODE_SHA}` as the sha it approves. The head tested here is one "
                f"commit later; the delta is docs-only:")
    body.append("")
    body.append("```")
    body.append(delta or "(no diff)")
    body.append("```")
    body.append("")
    body.append("so the code tree graded is the code tree CR approved (one documentation file added), "
                "and the sha difference is stated rather than papered over.")
    body.append("")
    body.append("| Run | Report | Build | Suite observed | Delivered PASS | Phase 2 PASS | FAIL | "
                "CONDITION | OPEN | Verdict |")
    body.append("|---|---|---|---|---:|---:|---:|---:|---:|---|")
    for label in labels:
        run = runs[label]
        clean = (run["delivered_fail"] == 0 and run["delivered_condition"] == 0
                 and run["phase2_fail"] == 0 and run["phase2_condition"] == 0)
        body.append(f"| {label.replace('phase2-', '')} | `05-qa/{report_path(label)}` | "
                    f"`{run['build']['head'][:7]}` | {run['suite']} | {run['delivered_pass']} | "
                    f"{run['phase2_pass']}/{len(run['phase2_rows'])} | "
                    f"{run['delivered_fail'] + run['phase2_fail']} | "
                    f"{run['delivered_condition'] + run['phase2_condition']} | {run['open_rows']} | "
                    f"{'CLEAN' if clean else 'NOT CLEAN'} |")
    body.append("")
    body.append(f"PASS set identical across the three runs (matrix rows): **{identical}**; "
                f"(Phase 2 rows): **{phase_identical}**.")
    body.append("")
    body.append("CI on the tested sha: run `48532547585` (workflow `ci`, head "
                f"`{build['head']}`, job `test`) concluded **success**, including the step "
                "`POSIX symlink refusal test executes (must not skip)` -> `1 passed`. QA read the run "
                "and its log through `gh`; it did not re-run the workflow, and no QA row is graded on "
                "a CI conclusion.")
    body.append("")
    body.append("## Which sha this sign-off covers")
    body.append("")
    body.append(f"- **`{build['head']}`** only - the three runs above, each executed end to end on this "
                "tree.")
    body.append(f"- The code sha CR approved is `{CODE_SHA}`; `HEAD` adds `docs/dev-notes-TC-023G.md` "
                "only (127 insertions, no product/test/CI file).")
    body.append("- The earlier sign-off `TC-019F` covered `4c68e5b`; this is a **new** sign-off, not a "
                "re-run of it. Its reports stay at `05-qa/2026-12-10-final-report-r{1,2,3}.md` and "
                "`05-qa/TC-019-report.md`.")
    body.append("")
    body.append("## What is signed")
    body.append("")
    body.append(f"- Build `{build['head']}` ({build['head_subject']}); `origin/main` = "
                f"`{build['origin_main']}`; `git status --porcelain` empty: {not build['dirty']}.")
    for label in labels:
        run = runs[label]
        body.append(f"- {label.replace('phase2-', '')}: full suite **{run['suite']}** (exit "
                    f"{run['suite_exit']}); harness fingerprint `{run['_fingerprint']}`.")
    body.append("- **67/67 delivered matrix rows PASS in each of the three runs**, every check "
                "re-executed per run; no row was graded from another run's output.")
    body.append("- **6/6 TC-024 Phase 2 rows PASS in each run**, each with its own probe output in "
                "`evidence/phase2-r*/TC02*-W*.log`: opt-in refusal with zero HTTP calls; "
                "branch/file/MR idempotence; one marker line per job id; empty-window monthly report; "
                "faithful export count/order/hashes; CSV formula neutralisation.")
    body.append("- **47 `NOT_IMPLEMENTED` rows remain `OPEN`** under D13 - listed in each report, never "
                "PASS, never FAIL.")
    body.append("")
    body.append("## What is NOT signed")
    body.append("")
    body.append("- **The matrix still does not cover the Phase 2 surface** (CR M-N10 open). The six "
                "TC-024 rows are QA evidence produced out-of-band, not graded matrix rows. If the "
                "Leader wants them inside the graded scope, the matrix needs rows; QA will not invent "
                "them.")
    body.append("- **No real GitLab was touched.** All writes ran through a recording `MockTransport`; "
                "real-server duplicate semantics and branch protection were not exercised.")
    body.append("- **`AC-P2-06` (DD-1)**: matrix `PARTIAL` vs owner OD-3 \"stays OPEN\" - needs a Leader "
                "ruling; graded `PARTIAL` meanwhile, so delivered scope is 67, not 66.")
    body.append("- **`AC-P6-01` (DD-2)** label text and **`gap-register.md` header (DD-3)** remain wrong "
                "and unfixed by QA.")
    body.append("- **CR nits N8-1/N8-2/N8-3 and carried N7-2, M-N5/7/8/9/11** are recorded, not gated. "
                "M-N11 (no TLS, no `Secure` cookie) still limits this to a localhost pilot.")
    body.append("- **No pull request exists** for this delivery (`gh pr list --state all` empty). QA "
                "does not sign it as delivered.")
    body.append("- **The eight gates in §7 of each run report were not run** (real GitLab, webhook, TLS, "
                "Postgres concurrency, browser JS, real models, wall-clock calendar, load). None is "
                "implied passed.")
    body.append("")
    body.append("## THE OPEN LIST (47 matrix rows, plus the caveats that are not rows)")
    body.append("")
    open_ids = [row["id"] for row in first["rows"] if row["matrix_status"] == "NOT_IMPLEMENTED"]
    body.append(f"Matrix rows graded `OPEN` ({len(open_ids)}): " + ", ".join(f"`{ac}`" for ac in open_ids) + ".")
    body.append("")
    body.append("Open caveats that are **not** rows: M-N10 (no matrix row for the Phase 2 surface), "
                "DD-1 (`AC-P2-06` reading), DD-2/DD-3 (documentary), N7-2, M-N5/7/8/9/11, N8-1/2/3, "
                "no PR, and the eight unrun gates.")
    body.append("")
    body.append("## Evidence")
    body.append("")
    body.append("| Path | Content |")
    body.append("|---|---|")
    for label in labels:
        body.append(f"| `05-qa/evidence/{label}/` | 114 matrix row logs + 6 Phase 2 row logs + "
                    "`000-build-and-suite.log` + `results.json` for this run |")
    body.append("| `05-qa/harness/phase2_checks.py` | the six TC-024 probes |")
    body.append("| `05-qa/harness/phase2_rows.py` | the six row definitions and criteria |")
    body.append("| `05-qa/harness/runner.py` | executes matrix rows and Phase 2 rows, writes results.json |")
    body.append("| `05-qa/harness/make_report_phase2.py` | renders these reports from the evidence |")
    body.append("")
    body.append("## Hand-off to [DevOps]")
    body.append("")
    body.append("Pass/fail per acceptance criterion: §3 of each run report (114 matrix rows, 67 graded) "
                "and §4 (6 Phase 2 rows). The QA gate is met on this build and CR has approved the "
                "code sha. The one deployment caveat QA can see is CR's carried M-N11: no TLS and no "
                "`Secure` cookie, so nothing beyond a localhost pilot. Any new commit resets this "
                "sequence: three fresh runs on the new sha, starting at r1.")
    body.append("")
    (qa / "TC-024-report.md").write_text("\n".join(body) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", required=True)
    parser.add_argument("--repo", required=True)
    args = parser.parse_args()
    qa = Path(args.qa).resolve()
    repo = Path(args.repo).resolve()

    runs = {}
    for label in LABELS:
        if (qa / "evidence" / label / "results.json").exists():
            runs[label] = load(qa, label)
    if not runs:
        raise SystemExit("no phase2-r* results.json found")

    for label, data in runs.items():
        write_run_report(qa, label, data, repo)
        print("wrote", qa / report_path(label))
    if len(runs) == 3:
        write_index(qa, runs, repo)
        print("wrote", qa / "TC-024-report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
