"""TC-024 probes for the Phase 2 surface (TC-020 / TC-021 / TC-022 / TC-023F).

Run one probe per process, from the product clone:

    python harness/phase2_checks.py <check-name>

Exit 0 = the stated acceptance criterion holds at this sha.  Exit 1 = it does
not (the printed line says which assertion failed).  Every probe imports the
product package from the working directory (the delivery clone, read-only) and
builds its own scratch registry under the OS temp dir - nothing here writes
into the clone, touches the live DB or reaches the network: the GitLab
transport is an in-process MockTransport whose request log is the evidence.

Each probe prints what it measured, then exactly one CONFIRMED line.
"""

from __future__ import annotations

import base64
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, unquote

import httpx

HOST = "https://gitlab.example"
TOKEN = "glpat-tc024-probe-token"
PATH = "acme/payments"
GITLAB_ID = 11
MARKER_FILE = "hello.py"

REPO: Path  # set in main(): the product clone (the working directory)

CONFIRMED: list[str] = []


def _fail(msg: str) -> int:
    print("FAIL:", msg)
    return 1


def _confirm(msg: str) -> int:
    print("CONFIRMED:", msg)
    return 0


# --------------------------------------------------------------------- helpers


def _scratch(name: str) -> Path:
    return Path(tempfile.mkdtemp(prefix=f"tc024-{name}-"))


def _connect(db_path: Path):
    from uniorchestra.db import connect

    return connect(str(db_path))


def _seed_project(conn, *, optin: bool = False,
                  host: str = HOST, gitlab_id: int = GITLAB_ID,
                  path: str = PATH) -> int:
    """One account + one active project in a scratch registry.

    A fresh ``connect()`` database has no opt-in row, which is the state this
    probe needs to prove the refusal.
    """
    from uniorchestra import decisions, gitlab_write, settings_store

    now = decisions.now_iso()
    settings_store.set_value(conn, "gitlab.host", host, commit=False)
    account = conn.execute(
        "INSERT INTO accounts (tenant_id, host, username, linked_at) "
        "VALUES ('default', ?, ?, ?)",
        (host, "tc024-qa", now),
    )
    project = conn.execute(
        """INSERT INTO projects
           (tenant_id, account_id, gitlab_id, path_with_namespace, name,
            default_branch, web_url, active, archived, last_synced_at)
           VALUES ('default', ?, ?, ?, ?, 'main', ?, 1, 0, ?)""",
        (account.lastrowid, gitlab_id, path, "payments", f"{host}/{path}", now),
    )
    conn.commit()
    if optin:
        gitlab_write.set_write_optin(conn, project.lastrowid, True, enabled_by="qa-tc024")
    return int(project.lastrowid)


def _job(job_id: str, observed_at: str | None = None) -> dict:
    job = {
        "job_id": job_id,
        "correlation_id": f"tc024/{job_id}",
        "required_capabilities": ["hello.world"],
        "payload": {"project": PATH},
        "subject": "hello-world marker",
        "actor": "qa-tc024",
    }
    if observed_at:
        job["observed_at"] = observed_at
    return job


class MockGitLab:
    """Stateful in-memory GitLab. Every request is recorded, nothing leaves."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, str]]] = []
        self.branches: set[str] = {"main", "master"}
        self.files: dict[tuple[str, str], str] = {}
        self.mrs: dict[int, dict] = {}
        self.next_iid = 1

    def client(self):
        from uniorchestra.gitlab import GitLabClient

        return GitLabClient(HOST, TOKEN, transport=httpx.MockTransport(self.handle))

    def writer(self, conn, **kwargs):
        from uniorchestra.gitlab_write import GitLabWriter

        return GitLabWriter(conn, self.client(), **kwargs)

    def requests(self, method: str, fragment: str = "") -> list[tuple[str, str, dict]]:
        return [c for c in self.calls if c[0] == method and fragment in c[1]]

    def handle(self, request: httpx.Request) -> httpx.Response:
        method = request.method
        path = request.url.path
        params = dict(request.url.params)
        self.calls.append((method, path, params))
        if request.headers.get("PRIVATE-TOKEN") != TOKEN:
            return httpx.Response(401, json={"message": "401 Unauthorized"})

        if method == "POST" and path.endswith("/repository/branches"):
            form = _form(request)
            branch = form.get("branch", "")
            if branch in self.branches:
                return httpx.Response(400, json={"message": "Branch already exists"})
            self.branches.add(branch)
            return httpx.Response(201, json={"name": branch, "commit": {"id": "a" * 40}})

        if "/repository/files/" in path:
            file_path = unquote(path.split("/repository/files/", 1)[1])
            form = _form(request)
            if method == "GET":
                key = (file_path, params.get("ref", ""))
                if key not in self.files:
                    return httpx.Response(404, json={"message": "404 File Not Found"})
                return httpx.Response(200, json={
                    "file_path": file_path,
                    "content": base64.b64encode(self.files[key].encode()).decode(),
                    "encoding": "base64",
                })
            if method in ("POST", "PUT"):
                key = (file_path, form.get("branch", ""))
                if method == "POST" and key in self.files:
                    return httpx.Response(
                        400, json={"message": "A file with this name already exists"}
                    )
                self.files[key] = form.get("content", "")
                return httpx.Response(
                    201 if method == "POST" else 200,
                    json={"file_path": file_path, "commit_id": "c" * 40},
                )

        project_mr = re.fullmatch(
            r"/api/v4/projects/\d+/merge_requests(?:/(\d+))?", path
        )
        if project_mr:
            iid = project_mr.group(1)
            if method == "GET" and iid is not None:
                mr = self.mrs.get(int(iid))
                if mr is None:
                    return httpx.Response(404, json={"message": "404 Not found"})
                return httpx.Response(200, json=mr)
            if method == "GET":
                return httpx.Response(200, json=list(self.mrs.values()))
            if method == "POST":
                form = _form(request)
                mr = {
                    "iid": self.next_iid,
                    "source_branch": form.get("source_branch"),
                    "target_branch": form.get("target_branch"),
                    "title": form.get("title"),
                    "state": "opened",
                    "web_url": f"{HOST}/{PATH}/-/merge_requests/{self.next_iid}",
                }
                self.mrs[self.next_iid] = mr
                self.next_iid += 1
                return httpx.Response(201, json=mr)

        return httpx.Response(404, json={"message": "not found"})


def _form(request: httpx.Request) -> dict[str, str]:
    parsed = parse_qs(request.content.decode() or "")
    return {key: values[-1] for key, values in parsed.items()}


def _reasons(result) -> list[str]:
    return [str(row["reason_code"]) for row in result.decisions]


def _row(result, reason: str) -> dict | None:
    for row in result.decisions:
        if row["reason_code"] == reason:
            return row
    return None


def _cli(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(REPO)
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "uniorchestra", *args],
        cwd=str(cwd), env=env, capture_output=True, text=True,
    )


# ---------------------------------------------------------------------- probes


def tc020_refusal_zero_calls() -> int:
    """TC-020: an un-opted project is refused before the first HTTP request."""
    from uniorchestra.gitlab_write import WriteBudget
    from uniorchestra.jobs.hello_world import hello_world_executor

    scratch = _scratch("tc020")
    conn = _connect(scratch / "uniorchestra.db")
    try:
        pid = _seed_project(conn, optin=False)
        mock = MockGitLab()
        writer = mock.writer(conn, budget=WriteBudget(max_writes=10))
        job = _job("job-tc020-refusal")

        before_rows = conn.execute("SELECT COUNT(*) AS n FROM decisions").fetchone()["n"]
        result = hello_world_executor(job, writer, conn)
        after_rows = conn.execute("SELECT COUNT(*) AS n FROM decisions").fetchone()["n"]

        print(f"status={result.status!r} detail={result.detail.get('error')!r}")
        print(f"decision reasons={_reasons(result)}")
        print(f"transport calls={mock.calls}")
        print(f"decisions in registry before={before_rows} after={after_rows}")

        if result.status != "failed":
            return _fail(f"un-opted project was not refused (status {result.status!r})")
        refused = _row(result, "refused")
        if refused is None or refused["inputs"].get("reason") != "not_opted_in":
            return _fail("no GIT/refused row naming reason=not_opted_in")
        if mock.calls:
            return _fail(f"refusal made {len(mock.calls)} HTTP call(s): {mock.calls}")
        if before_rows != after_rows:
            return _fail("the executor wrote decision rows although it was refused")

        # Positive control: the same mock, writer and job succeed once opted in.
        # This proves a zero-call result is a refusal, not a dead transport.
        from uniorchestra import gitlab_write

        gitlab_write.set_write_optin(conn, pid, True, enabled_by="qa-tc024")
        control = hello_world_executor(job, writer, conn)
        print(f"control after opt-in: status={control.status!r} calls={len(mock.calls)}")
        print(f"control reasons={_reasons(control)}")
        if control.status != "done":
            return _fail("positive control failed after opt-in; the mock is not viable")
        if not mock.requests("POST", "/repository/branches"):
            return _fail("positive control made no branch request")
        return _confirm(
            "un-opted project refused with reason=not_opted_in and 0 HTTP calls; "
            "same mock/job succeeded after opt-in"
        )
    finally:
        conn.close()


def tc021_rerun_idempotent() -> int:
    """TC-021: a re-run of one job id reuses branch, file and MR."""
    from uniorchestra import gitlab_write
    from uniorchestra.jobs.hello_world import (hello_world_executor, job_branch,
                                               marker_present)
    from uniorchestra.gitlab_write import WriteBudget

    scratch = _scratch("tc021-rerun")
    conn = _connect(scratch / "uniorchestra.db")
    try:
        _seed_project(conn, optin=True)
        mock = MockGitLab()
        writer = mock.writer(conn, budget=WriteBudget(max_writes=20))
        job_id = "job-tc021-aaaabbbbcccc"
        branch = job_branch(job_id)

        first = hello_world_executor(_job(job_id, "2026-12-10T00:00:00+00:00"), writer, conn)
        reasons_1 = _reasons(first)
        content_1 = mock.files.get((MARKER_FILE, branch), "")
        iid_1 = first.detail.get("mr_iid")
        print(f"run1 status={first.status!r} reasons={reasons_1} iid={iid_1}")
        print(f"run1 file content={content_1!r}")
        for wanted in ("branch_created", "file_written", "mr_opened"):
            if wanted not in reasons_1:
                return _fail(f"run1 lacked {wanted}; reasons={reasons_1}")
        if not marker_present(content_1, job_id):
            return _fail("run1 wrote no marker for the job id")

        mock.calls.clear()
        second = hello_world_executor(_job(job_id, "2026-12-10T00:05:00+00:00"), writer, conn)
        reasons_2 = _reasons(second)
        content_2 = mock.files.get((MARKER_FILE, branch), "")
        iid_2 = second.detail.get("mr_iid")
        post_files = mock.requests("POST", "/repository/files/")
        put_files = mock.requests("PUT", "/repository/files/")
        post_mrs = mock.requests("POST", "/merge_requests")
        print(f"run2 status={second.status!r} reasons={reasons_2} iid={iid_2}")
        print(f"run2 calls={mock.calls}")

        for wanted in ("branch_reused", "file_unchanged", "mr_reused"):
            if wanted not in reasons_2:
                return _fail(f"run2 lacked {wanted}; reasons={reasons_2}")
        if content_2 != content_1:
            return _fail("run2 changed the file content on re-run")
        if iid_1 != iid_2:
            return _fail(f"run2 opened a second MR: iid {iid_1} -> {iid_2}")
        if post_files or put_files:
            return _fail(f"run2 wrote the file again: {post_files + put_files}")
        if post_mrs:
            return _fail(f"run2 posted a second merge request: {post_mrs}")
        unchanged = _row(second, "file_unchanged")
        if unchanged is None or unchanged["inputs"].get("reason") != "marker_present":
            return _fail("file_unchanged did not name reason=marker_present")
        return _confirm(
            "re-run of the same job id: branch_reused + file_unchanged(marker_present) "
            "+ mr_reused, no file write, no second MR"
        )
    finally:
        conn.close()


def tc021_marker_per_job() -> int:
    """TC-021: the produced diff carries exactly one marker line per job id."""
    from uniorchestra import gitlab_write
    from uniorchestra.jobs.hello_world import (hello_world_executor, job_branch,
                                               marker_line)
    from uniorchestra.gitlab_write import WriteBudget

    scratch = _scratch("tc021-marker")
    conn = _connect(scratch / "uniorchestra.db")
    try:
        _seed_project(conn, optin=True)
        mock = MockGitLab()
        writer = mock.writer(conn, budget=WriteBudget(max_writes=30))
        job_a = "job-tc021-marker-aaaa"
        job_b = "job-tc021-marker-bbbb"
        branch_a = job_branch(job_a)
        branch_b = job_branch(job_b)

        first_a = hello_world_executor(_job(job_a, "2026-12-10T01:00:00+00:00"), writer, conn)
        second_a = hello_world_executor(_job(job_a, "2026-12-10T01:30:00+00:00"), writer, conn)
        only_b = hello_world_executor(_job(job_b, "2026-12-10T02:00:00+00:00"), writer, conn)
        content_a = mock.files.get((MARKER_FILE, branch_a), "")
        content_b = mock.files.get((MARKER_FILE, branch_b), "")
        print(f"statuses={first_a.status!r}/{second_a.status!r}/{only_b.status!r}")
        print(f"branch A content={content_a!r}")
        print(f"branch B content={content_b!r}")

        marker_a = re.compile(rf"^# observed by job {re.escape(job_a)} at ", re.MULTILINE)
        marker_b = re.compile(rf"^# observed by job {re.escape(job_b)} at ", re.MULTILINE)
        count_a = len(marker_a.findall(content_a))
        count_b = len(marker_b.findall(content_b))
        print(f"marker lines: job A={count_a} (after two runs), job B={count_b}")

        if count_a != 1:
            return _fail(f"job A left {count_a} marker lines after two runs (want 1)")
        if count_b != 1:
            return _fail(f"job B left {count_b} marker lines (want 1)")
        if job_b in content_a or job_a in content_b:
            return _fail("one job's marker leaked onto the other job's branch")

        # The diff a reviewer sees: base (empty file) -> branch content.
        added = [line for line in content_a.splitlines() if line.strip()]
        print("diff against empty base:")
        for line in added:
            print(f"  +{line}")
        print(f"added lines={len(added)}")
        if len(added) != 1 or added[0] != marker_line(job_a, "2026-12-10T01:00:00+00:00"):
            return _fail(f"diff is not exactly the first run's marker line: {added}")

        written = [r for r in first_a.decisions + second_a.decisions
                   if r["reason_code"] == "file_written"]
        print(f"file_written rows across both runs={len(written)}")
        if len(written) != 1:
            return _fail(f"two runs of one job produced {len(written)} file_written rows")
        return _confirm(
            "one marker line per job id: two runs of job A leave one line, job B "
            "leaves its own, diff = exactly one added line"
        )
    finally:
        conn.close()


def tc022_monthly_empty_window() -> int:
    """TC-022: `report monthly` on an empty window writes no file and says so."""
    scratch = _scratch("tc022-monthly")
    db = scratch / "uniorchestra.db"
    conn = _connect(db)
    conn.close()

    out = scratch / "calibration-2026-01.json"
    empty = _cli(["report", "monthly", "--window", "2026-01", "--db", str(db),
                  "--out", str(out)], cwd=scratch)
    print(f"empty window: exit={empty.returncode} stdout={empty.stdout.strip()!r}")
    print(f"empty window: stderr={empty.stderr.strip()!r} file_exists={out.exists()}")
    if empty.returncode != 0:
        return _fail(f"empty window exited {empty.returncode}, want 0")
    if "no samples in window" not in empty.stdout:
        return _fail("empty window did not say 'no samples in window'")
    if out.exists():
        return _fail(f"empty window wrote {out.name} anyway")
    if "Traceback" in empty.stderr:
        return _fail("empty window raised a traceback")

    # Positive control: the same command on a window WITH samples writes and
    # prints the five-line summary, so "no file" above is emptiness, not breakage.
    from tests.ledger_support import BASE, seed_calibrated_verdict

    conn = _connect(db)
    try:
        seed_calibrated_verdict(conn, correlation_id="tc024/sample", verdict_id="tc024-v1")
    finally:
        conn.close()
    print(f"seeded one calibrated sample at {BASE}")
    out2 = scratch / "calibration-2024-12.json"
    filled = _cli(["report", "monthly", "--window", "2024-12", "--db", str(db),
                   "--out", str(out2)], cwd=scratch)
    print(f"filled window: exit={filled.returncode} stdout={filled.stdout.strip()!r}")
    if filled.returncode != 0 or not out2.exists():
        return _fail("positive control did not write a report for a window with samples")
    payload = json.loads(out2.read_text(encoding="utf-8"))
    samples = payload["summary"]["total_samples"]
    print(f"filled window: total_samples={samples} keys={sorted(payload)[:6]}...")
    if samples < 1:
        return _fail("positive control report reported zero samples")
    lines = [line for line in filled.stdout.splitlines() if line.strip()]
    print(f"filled window: summary lines={len(lines)}")
    if len(lines) < 5:
        return _fail(f"summary is {len(lines)} line(s), want the five-line summary")
    return _confirm(
        "empty window: exit 0, 'no samples in window', no file; same command with "
        "samples writes JSON + 5-line summary"
    )


def tc022_export_faithful() -> int:
    """TC-022: export row count == decision table, seq order, hashes intact."""
    from uniorchestra import decisions

    scratch = _scratch("tc022-export")
    db = scratch / "uniorchestra.db"
    conn = _connect(db)
    try:
        for index in range(7):
            decisions.append(
                conn,
                correlation_id=f"acme/payments#mr!{index}",
                stage=["GIT", "REVIEW", "ORCA/CONTROL"][index % 3],
                reason_code=f"reason_{index}",
                inputs={"index": index, "note": "日本語 ✓" if index == 3 else f"row-{index}"},  # i18n-allow: multibyte roundtrip fixture - kanji must survive the export
                at=f"2026-12-10T0{index}:00:00+00:00",
            )
        expected = [dict(row) for row in conn.execute(
            """SELECT seq, at, correlation_id, stage, reason_code, project_id,
                      prev_hash, hash, inputs
               FROM decisions ORDER BY seq"""
        )]
        print(f"decision table rows={len(expected)} seqs={[e['seq'] for e in expected]}")

        out = scratch / "decisions.jsonl"
        proc = _cli(["export", "decisions", "--format", "jsonl", "--db", str(db),
                     "--out", str(out)], cwd=scratch)
        print(f"export exit={proc.returncode} stderr={proc.stderr.strip()!r}")
        if proc.returncode != 0:
            return _fail(f"export exited {proc.returncode}")
        rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines() if line]
        print(f"exported rows={len(rows)}")
        if len(rows) != len(expected):
            return _fail(f"exported {len(rows)} rows, table holds {len(expected)}")
        seqs = [row["seq"] for row in rows]
        if seqs != sorted(seqs) or seqs != [e["seq"] for e in expected]:
            return _fail(f"export order is not the table's seq order: {seqs}")
        for row, want in zip(rows, expected):
            for column in ("at", "correlation_id", "stage", "reason_code", "project_id",
                           "prev_hash", "hash"):
                if row[column] != want[column]:
                    return _fail(f"seq {want['seq']}: {column} differs from the table")
            # The card's contract is "the inputs JSON as a single column": the
            # export copies the stored TEXT byte-for-byte (it never re-serialises
            # or re-hashes), so fidelity is text equality, plus a parse check
            # that the text is still the same JSON object.
            if row["inputs"] != want["inputs"]:
                return _fail(f"seq {want['seq']}: inputs text differs from the table")
            if json.loads(row["inputs"]) != json.loads(want["inputs"]):
                return _fail(f"seq {want['seq']}: inputs text does not re-parse to the table's object")
            if not re.fullmatch(r"[0-9a-f]{64}", str(row["hash"])) or \
                    not re.fullmatch(r"[0-9a-f]{64}", str(row["prev_hash"])):
                return _fail(f"seq {want['seq']}: hash column is not a 64-hex digest")
        broken = decisions.verify_chain(conn)
        print(f"verify_chain after export={broken}")
        if broken:
            return _fail(f"the export changed the chain; broken at {broken}")
        return _confirm(
            f"{len(rows)} exported rows == {len(expected)} table rows, seq order, "
            "prev_hash/hash/inputs identical, chain still valid"
        )
    finally:
        conn.close()


def tc023f_csv_formula() -> int:
    """TC-023F: a formula-leading value cannot open as a formula in the CSV."""
    from uniorchestra import decisions
    from uniorchestra.reporting import EXPORT_COLUMNS, csv_cell

    scratch = _scratch("tc023f-csv")
    db = scratch / "uniorchestra.db"
    conn = _connect(db)
    dangerous = '=HYPERLINK("https://example.invalid")'
    try:
        seeded = [
            {
                "correlation_id": dangerous,
                "stage": "+SUM(A1:A2)",
                "reason_code": "@cmd",
                "inputs": {"value": dangerous},
            },
            {
                "correlation_id": "safe/correlation",
                "stage": "GIT",
                "reason_code": "mr_opened",
                "inputs": {"note": "+SUM(A1:A2)", "formula": "-2+3"},
            },
            {
                "correlation_id": "=2+3",
                "stage": "X",
                "reason_code": "=cmd",
                "inputs": {"value": "@cmd"},
            },
        ]
        for item in seeded:
            decisions.append(conn, at="2026-12-10T00:00:00+00:00", **item)

        print(f"helper probe: csv_cell({dangerous!r}) -> {csv_cell(dangerous)!r}")

        out = scratch / "decisions.csv"
        proc = _cli(["export", "decisions", "--format", "csv", "--db", str(db),
                     "--out", str(out)], cwd=scratch)
        print(f"csv export exit={proc.returncode} stderr={proc.stderr.strip()!r}")
        if proc.returncode != 0:
            return _fail(f"csv export exited {proc.returncode}")
        with out.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            header = list(reader.fieldnames or [])
            rows = list(reader)
        print(f"csv header={header}")
        if tuple(header) != tuple(EXPORT_COLUMNS):
            return _fail(f"csv header {header} != EXPORT_COLUMNS {list(EXPORT_COLUMNS)}")
        if len(rows) != len(seeded):
            return _fail(f"csv holds {len(rows)} rows, seeded {len(seeded)}")

        triggers = ("=", "+", "-", "@")
        neutralised = 0
        for row, original in zip(rows, seeded):
            for column in EXPORT_COLUMNS:
                cell = row[column]
                if isinstance(cell, str) and cell.startswith(triggers):
                    return _fail(
                        f"csv cell {column}={cell!r} starts with a formula trigger"
                    )
                if isinstance(cell, str) and cell.startswith("'") and cell[1:2] in triggers:
                    neutralised += 1
            if row["inputs"].startswith("{"):
                parsed = json.loads(row["inputs"])
                if parsed != original["inputs"]:
                    return _fail(f"inputs JSON changed in CSV: {parsed} != {original['inputs']}")
            else:
                return _fail(f"inputs cell is not a JSON object: {row['inputs']!r}")
        print(f"neutralised flat cells ('= + @ ): {neutralised}; inputs column is JSON")
        print(f"row1 correlation_id cell={rows[0]['correlation_id']!r}")
        print(f"row1 inputs cell={rows[0]['inputs']!r}")

        if rows[0]["correlation_id"] != "'" + dangerous:
            return _fail("formula-leading correlation_id was not prefixed with a single quote")
        if neutralised < 3:
            return _fail(f"expected at least 3 neutralised cells, measured {neutralised}")

        jsonl = scratch / "decisions.jsonl"
        proc = _cli(["export", "decisions", "--format", "jsonl", "--db", str(db),
                     "--out", str(jsonl)], cwd=scratch)
        if proc.returncode != 0:
            return _fail("jsonl export failed")
        json_rows = [json.loads(line) for line in jsonl.read_text(encoding="utf-8").splitlines() if line]
        print(f"jsonl row1 correlation_id={json_rows[0]['correlation_id']!r}")
        if json_rows[0]["correlation_id"] != dangerous:
            return _fail("JSONL was altered on the formula path (must stay untouched)")
        return _confirm(
            "no CSV cell begins with = + - @; formula-leading flat cells are "
            "'-prefixed; inputs stays a JSON object with the value intact; JSONL untouched"
        )
    finally:
        conn.close()


CHECKS = {
    "tc020_refusal_zero_calls": tc020_refusal_zero_calls,
    "tc021_rerun_idempotent": tc021_rerun_idempotent,
    "tc021_marker_per_job": tc021_marker_per_job,
    "tc022_monthly_empty_window": tc022_monthly_empty_window,
    "tc022_export_faithful": tc022_export_faithful,
    "tc023f_csv_formula": tc023f_csv_formula,
}


def main(argv: list[str]) -> int:
    global REPO
    name = argv[1] if len(argv) > 1 else ""
    if name not in CHECKS:
        print("usage: phase2_checks.py <" + "|".join(sorted(CHECKS)) + ">", file=sys.stderr)
        return 2
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    REPO = Path(os.getcwd()).resolve()
    print(f"repo: {REPO}")
    return CHECKS[name]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
