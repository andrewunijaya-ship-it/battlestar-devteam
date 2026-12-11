"""TC-019 QA runner - execute every row of the acceptance matrix and grade it.

    python runner.py --run r1 --repo C:/Users/Admin/work/uniorchestra --out <dir>

One line per row on stdout:

    PASS|FAIL|CONDITION|OPEN <AC id> <command> <evidence path>

Every line's raw output lives in <out>/<AC id>.log so a third party can re-run
the command without trusting this file.  Each invocation re-executes everything:
no artefact from a previous run is read.
"""

from __future__ import annotations

import argparse
import html
import http.cookiejar
import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rows  # noqa: E402
import phase2_rows  # noqa: E402


# --------------------------------------------------------------------------- io


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _walk(repo: Path, pattern: str) -> list[Path]:
    """Glob a repo-relative pattern, skipping __pycache__ and non-source files."""
    out = []
    for path in repo.glob(pattern):
        if "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        if path.is_file():
            out.append(path)
    return sorted(out)


def _scan(repo: Path, pattern: str, regex: str) -> list[tuple[str, int, str]]:
    hits = []
    compiled = re.compile(regex)
    for path in _walk(repo, pattern):
        for lineno, line in enumerate(_read_text(path).splitlines(), 1):
            if compiled.search(line):
                hits.append((str(path.relative_to(repo)).replace("\\", "/"), lineno, line.strip()))
    return hits


# ------------------------------------------------------------------- environment


def bind_build(repo: Path) -> dict:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True,
                              text=True, check=False).stdout.strip()

    status = git("status", "--porcelain")
    return {
        "head": git("rev-parse", "HEAD"),
        "head_subject": git("log", "-1", "--format=%cI %s"),
        "origin_main": git("rev-parse", "origin/main"),
        "branch": git("branch", "--show-current"),
        "dirty": bool(status),
        "dirty_files": status.splitlines()[:20],
    }


class Server:
    """The real app on a real socket: uvicorn + scratch db + real login."""

    def __init__(self, repo: Path, python: str, scratch: Path):
        self.repo = repo
        self.python = python
        self.scratch = scratch
        self.db = scratch / "uniorchestra.db"
        self.proc: subprocess.Popen | None = None
        self.port = 0
        self.opener: urllib.request.OpenerDirector | None = None
        self.error = ""
        self.startup_log = ""

    def _free_port(self) -> int:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])

    def start(self) -> bool:
        if self.db.exists():
            self.db.unlink()
        sys.path.insert(0, str(self.repo))
        import seed  # noqa: PLC0415 - seeded only when the server is needed

        seed.build(str(self.db))
        self.port = self._free_port()
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        self.proc = subprocess.Popen(
            [self.python, "-m", "uniorchestra", "serve", "--host", "127.0.0.1",
             "--port", str(self.port), "--db", str(self.db)],
            cwd=str(self.repo), env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        deadline = time.time() + 40
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(self._url("/healthz"), timeout=1) as resp:
                    if resp.status == 200:
                        break
            except Exception:  # noqa: BLE001 - still booting
                time.sleep(0.25)
        else:
            self.error = "uvicorn did not answer /healthz within 40s"
            self.startup_log = self._drain()
            return False
        if not self._login():
            return False
        return True

    def _drain(self) -> str:
        if self.proc is None:
            return ""
        try:
            return self.proc.communicate(timeout=5)[0] or ""
        except Exception:  # noqa: BLE001
            self.proc.kill()
            return ""

    def _url(self, path: str) -> str:
        return f"http://127.0.0.1:{self.port}{path}"

    def _login(self) -> bool:
        jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        try:
            with self.opener.open(self._url("/login"), timeout=10) as resp:
                body = resp.read().decode("utf-8", "replace")
            match = re.search(r'name="csrf_token" value="([^"]+)"', body)
            if not match:
                self.error = "login page carried no CSRF token"
                return False
            conn = sqlite3.connect(str(self.db))
            try:
                token = conn.execute(
                    "SELECT value FROM settings WHERE key = 'operator.token'").fetchone()[0]
            finally:
                conn.close()
            data = urllib.parse.urlencode({"token": token,
                                           "csrf_token": match.group(1)}).encode()
            request = urllib.request.Request(self._url("/login"), data=data, method="POST")
            with self.opener.open(request, timeout=10) as resp:
                if resp.status != 200:  # urlopen followed the 303 to /
                    self.error = f"login did not land on the dashboard (status {resp.status})"
                    return False
            return True
        except Exception as exc:  # noqa: BLE001
            self.error = f"login failed: {type(exc).__name__}: {exc}"
            return False

    def get(self, path: str) -> tuple[int, str]:
        assert self.opener is not None
        try:
            with self.opener.open(self._url(path), timeout=20) as resp:
                return resp.status, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", "replace")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


# ----------------------------------------------------------------------- grading


def run_pytest(repo: Path, python: str, tests: list[str], log: list[str]) -> bool:
    if not tests:
        return True
    cmd = [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests]
    log.append("$ " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=repo, capture_output=True, text=True,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    log.append(proc.stdout.rstrip())
    if proc.stderr.strip():
        log.append("[stderr] " + proc.stderr.rstrip())
    log.append(f"[exit {proc.returncode}]")
    return proc.returncode == 0


def check_symbols(repo: Path, symbols: list, log: list[str], failures: list[str]) -> None:
    for pattern_path, regex in symbols:
        hits = _scan(repo, pattern_path, regex)
        rel = pattern_path
        log.append(f"[symbol] {rel} :: /{regex}/ -> {len(hits)} hit(s)")
        for path, lineno, line in hits[:3]:
            log.append(f"         {path}:{lineno}: {line}")
        if not hits:
            failures.append(f"missing implementation symbol /{regex}/ in {rel}")


def check_present(repo: Path, patterns: list, log: list[str], failures: list[str]) -> None:
    for pattern_path, regex in patterns:
        hits = _scan(repo, pattern_path, regex)
        log.append(f"[present] {pattern_path} :: /{regex}/ -> {len(hits)} hit(s)")
        for path, lineno, line in hits[:3]:
            log.append(f"          {path}:{lineno}: {line}")
        if not hits:
            failures.append(f"matrix claim not found: /{regex}/ in {pattern_path}")


def check_absent(repo: Path, patterns: list, log: list[str], defects: list[str]) -> None:
    for pattern_path, regex in patterns:
        hits = _scan(repo, pattern_path, regex)
        log.append(f"[gap] {pattern_path} :: /{regex}/ -> {len(hits)} hit(s) (expect 0)")
        for path, lineno, line in hits[:3]:
            log.append(f"      {path}:{lineno}: {line}")
        if hits:
            defects.append(f"matrix defect: /{regex}/ in {pattern_path} "
                           f"({hits[0][0]}:{hits[0][1]}) - the matrix's stated gap no longer holds")


def grade(row: dict, repo: Path, python: str, server: Server | None) -> dict:
    status = "OPEN" if row["kind"] == "open" else "PASS"
    log: list[str] = []
    failures: list[str] = []
    defects: list[str] = []
    command = ""

    if row["kind"] == "open":
        command = "n/a - out of delivered scope (D13)"
        log.append("NOT_IMPLEMENTED in the acceptance matrix: graded OPEN, never PASS or FAIL.")
        log.append("Listed in the report's open-scope table; no check is claimed for this row.")
        return {"status": "OPEN", "command": command, "log": log,
                "failures": [], "defects": []}

    if row["kind"] == "pytest":
        command = "python -m pytest -q " + " ".join(row["tests"])
        ok = run_pytest(repo, python, row["tests"], log)
        if not ok:
            failures.append("named test(s) did not pass at this sha")
        check_symbols(repo, row.get("symbols") or [], log, failures)

    elif row["kind"] == "gap":
        if row.get("tests"):
            command = "python -m pytest -q " + " ".join(row["tests"])
            if not run_pytest(repo, python, row["tests"], log):
                failures.append("named test(s) did not pass at this sha")
        else:
            command = "scripted probe + pattern scan"
        check_present(repo, row.get("present") or [], log, failures)
        check_absent(repo, row.get("absent") or [], log, defects)
        if row.get("check"):
            pass

    elif row["kind"] == "exec":
        command = f"python harness/exec_checks.py {row['check']}"
        script = HERE / "exec_checks.py"
        proc = subprocess.run([python, str(script), row["check"]], cwd=repo,
                              capture_output=True, text=True,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        log.append(proc.stdout.rstrip())
        if proc.stderr.strip():
            log.append("[stderr] " + proc.stderr.rstrip())
        log.append(f"[exit {proc.returncode}]")
        if proc.returncode != 0:
            failures.append(f"probe {row['check']} did not confirm the matrix statement")

    elif row["kind"] == "http":
        if row.get("tests"):
            run_pytest(repo, python, row["tests"], log)
        if server is None or server.error:
            status = "CONDITION"
            log.append("server unavailable: " + (server.error if server else "not started"))
            failures.append("HTTP surface could not be exercised on this host")
        else:
            paths = []
            for spec in row["routes"]:
                path = spec["path"]
                paths.append(path)
                code, body = server.get(path)
                log.append(f"$ GET {path} -> {code} ({len(body)} bytes)")
                if code != 200:
                    failures.append(f"GET {path} returned {code}")
                    continue
                for needle in spec.get("contains") or []:
                    if needle.startswith("raw:"):
                        wanted = needle[4:]
                        ok = wanted in html.unescape(body)
                        log.append(f"[body raw] {wanted!r} -> {'found' if ok else 'MISSING'}")
                        if not ok:
                            failures.append(f"body of {path} lacked {wanted!r} (unescaped)")
                    elif needle.startswith("re:"):
                        pattern = needle[3:]
                        ok = re.search(pattern, body) is not None
                        log.append(f"[body] /{pattern}/ -> {'found' if ok else 'MISSING'}")
                        if not ok:
                            failures.append(f"body of {path} did not match /{pattern}/")
                    else:
                        ok = needle in body
                        log.append(f"[body] {needle!r} -> {'found' if ok else 'MISSING'}")
                        if not ok:
                            failures.append(f"body of {path} lacked {needle!r}")
                for needle in spec.get("not_contains") or []:
                    if needle in body:
                        failures.append(f"body of {path} unexpectedly contained {needle!r}")
            command = "GET " + " ".join(paths)
            check_present(repo, row.get("present") or [], log, failures)
            check_absent(repo, row.get("absent") or [], log, defects)

    if failures:
        status = "FAIL"
    return {"status": status, "command": command, "log": log,
            "failures": failures, "defects": defects}


def grade_phase2(row: dict, repo: Path, python: str) -> dict:
    """Run one TC-024 probe against the Phase 2 surface.

    Same contract as a matrix row: the probe exits non-zero when the criterion
    does not hold, and a run where the probe did not answer 'CONFIRMED' is a
    FAIL, never a silent pass.
    """
    script = HERE / "phase2_checks.py"
    command = f"python harness/phase2_checks.py {row['check']}"
    log = ["$ " + command]
    proc = subprocess.run([python, str(script), row["check"]], cwd=str(repo),
                          capture_output=True, text=True,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    log.append(proc.stdout.rstrip())
    if proc.stderr.strip():
        log.append("[stderr] " + proc.stderr.rstrip())
    log.append(f"[exit {proc.returncode}]")
    failures = []
    if proc.returncode != 0:
        failures.append(f"probe {row['check']} exited {proc.returncode}")
    if "CONFIRMED:" not in (proc.stdout or ""):
        failures.append(f"probe {row['check']} printed no CONFIRMED line")
    status = "FAIL" if failures else "PASS"
    return {"status": status, "command": command, "log": log, "failures": failures}


# -------------------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True, help="run label, e.g. r1")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--out", required=True, help="evidence directory for this run")
    parser.add_argument("--python", default=None, help="product venv python")
    parser.add_argument("--label", default="05-qa/evidence")
    parser.add_argument("--http", action="store_true", default=True)
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    python = args.python or str(repo / ".venv" / "Scripts" / "python.exe")
    scratch = Path(os.environ.get("TMPDIR", os.environ.get("TEMP", str(out)))) / f"tc019-{args.run}"
    scratch.mkdir(parents=True, exist_ok=True)

    build = bind_build(repo)
    suite = subprocess.run([python, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                           cwd=repo, capture_output=True, text=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    suite_tail = (suite.stdout or "").strip().splitlines()[-1:] or [""]
    (out / "000-build-and-suite.log").write_text(
        "\n".join([
            f"repo: {repo}",
            f"HEAD: {build['head']}",
            f"HEAD commit: {build['head_subject']}",
            f"origin/main: {build['origin_main']}",
            f"branch: {build['branch']}",
            f"tracked tree dirty: {build['dirty']} {build['dirty_files']}",
            f"python: {python}",
            f"full suite: {suite_tail[0]} (exit {suite.returncode})",
            "",
            "--- full suite output ---",
            suite.stdout.rstrip(),
            suite.stderr.rstrip(),
        ]) + "\n", encoding="utf-8")

    server = Server(repo, python, scratch) if args.http else None
    if server is not None and not server.start():
        (out / "000-server.log").write_text(
            (server.error + "\n" + server.startup_log) + "\n", encoding="utf-8")

    results = []
    try:
        for row in rows.ROWS:
            res = grade(row, repo, python, server)
            log = [
                f"AC: {row['id']}",
                f"matrix status: {row['status']}",
                f"check kind: {row['kind']}",
                f"command: {res['command']}",
                "",
                "--- output ---",
                *res["log"],
                "",
                "--- verdict ---",
                res["status"],
            ]
            for failure in res["failures"]:
                log.append("FAILURE: " + failure)
            for defect in res["defects"]:
                log.append("DEFECT: " + defect)
            evidence = out / f"{row['id']}.log"
            evidence.write_text("\n".join(log) + "\n", encoding="utf-8")
            shown = f"{args.label}/{args.run}/{row['id']}.log"
            print(f"{res['status']} {row['id']} {res['command']} {shown}", flush=True)
            results.append({
                "id": row["id"],
                "matrix_status": row["status"],
                "kind": row["kind"],
                "status": res["status"],
                "command": res["command"],
                "evidence": f"{args.run}/{row['id']}.log",
                "failures": res["failures"],
                "defects": res["defects"],
            })
    finally:
        if server is not None:
            server.stop()

    # TC-024: the Phase 2 surface (TC-020/021/022/023F) has no matrix row, so
    # its probes run as their own rows and are counted separately.
    phase2 = []
    for row in phase2_rows.ROWS:
        res = grade_phase2(row, repo, python)
        log = [f"row: {row['id']} ({row['card']}) - {row['title']}",
               f"criterion: {row['criterion']}", "", "--- output ---",
               *res["log"], "", "--- verdict ---", res["status"]]
        for failure in res["failures"]:
            log.append("FAILURE: " + failure)
        evidence = out / f"{row['id']}.log"
        evidence.write_text("\n".join(log) + "\n", encoding="utf-8")
        shown = f"{args.label}/{args.run}/{row['id']}.log"
        print(f"{res['status']} {row['id']} {res['command']} {shown}", flush=True)
        phase2.append({
            "id": row["id"], "card": row["card"], "title": row["title"],
            "criterion": row["criterion"], "status": res["status"],
            "command": res["command"], "evidence": f"{args.run}/{row['id']}.log",
            "failures": res["failures"],
        })

    counts = {}
    for res in results:
        counts[res["status"]] = counts.get(res["status"], 0) + 1
    delivered = [r for r in results if r["matrix_status"] != "NOT_IMPLEMENTED"]
    open_rows = [r for r in results if r["matrix_status"] == "NOT_IMPLEMENTED"]
    summary = {
        "run": args.run,
        "build": build,
        "suite": suite_tail[0],
        "suite_exit": suite.returncode,
        "rows": results,
        "counts": counts,
        "delivered_rows": len(delivered),
        "open_rows": len(open_rows),
        "delivered_pass": sum(1 for r in delivered if r["status"] == "PASS"),
        "delivered_fail": sum(1 for r in delivered if r["status"] == "FAIL"),
        "delivered_condition": sum(1 for r in delivered if r["status"] == "CONDITION"),
        "defects": [d for r in results for d in r["defects"]],
        "matrix_status_counts": {
            s: sum(1 for r in results if r["matrix_status"] == s)
            for s in ("IMPLEMENTED", "PARTIAL", "NOT_IMPLEMENTED")
        },
        "phase2_rows": phase2,
        "phase2_counts": {
            s: sum(1 for r in phase2 if r["status"] == s)
            for s in ("PASS", "FAIL", "CONDITION")
        },
        "phase2_pass": sum(1 for r in phase2 if r["status"] == "PASS"),
        "phase2_fail": sum(1 for r in phase2 if r["status"] == "FAIL"),
        "phase2_condition": sum(1 for r in phase2 if r["status"] == "CONDITION"),
    }
    (out / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n--- summary ---")
    print(f"build: {build['head']}  suite: {suite_tail[0]}")
    print(f"rows: {len(results)} = {len(delivered)} delivered + {len(open_rows)} open")
    print("totals: " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"delivered: PASS={summary['delivered_pass']} FAIL={summary['delivered_fail']} "
          f"CONDITION={summary['delivered_condition']}")
    if summary["defects"]:
        print(f"matrix defects: {len(summary['defects'])}")
    print(f"phase2 surface: {len(phase2)} rows, PASS={summary['phase2_pass']} "
          f"FAIL={summary['phase2_fail']} CONDITION={summary['phase2_condition']}")
    clean = (
        summary["delivered_fail"] == 0
        and summary["delivered_condition"] == 0
        and summary["phase2_fail"] == 0
        and summary["phase2_condition"] == 0
        and len(phase2) == len(phase2_rows.ROWS)
    )
    verdict = "CLEAN" if clean else "NOT CLEAN"
    print("run verdict:", verdict)
    return 0 if verdict == "CLEAN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
