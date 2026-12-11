"""Grade the TC-018I acceptance-criteria map from `docs/dev-notes-TC-018I.md`.

CR round 5 hand-off: "sign off against `4c68e5b`, using the AC map in
`docs/dev-notes-TC-018I.md:57-63`; the matrix has no rows for it (M-N10)."

These five ACs are NOT rows of the 114-row matrix and do not enter the row
verdict of a run. They are graded here, once per run, so the lease behaviour that
CR r4 blocked (B4-1) is covered by evidence QA produced itself rather than by the
crate's own assertions.

    .venv/Scripts/python.exe harness/devnote_ac_map.py --repo C:/Users/Admin/work/uniorchestra \
        --out evidence/final-r1

Writes `<out>/devnote-acs.json` and `<out>/000-devnote-acs.log`. Exit 0 = every
AC PASS, 1 = any FAIL or CONDITION, 2 = grader error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

AC_TESTS = {
    "AC1": [
        "tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller",
        "tests/test_tc018h_orca.py::test_agent_heartbeat_does_not_stop_the_pull_cycle",
        "tests/test_tc018h_orca.py::test_agent_heartbeat_ignores_a_non_401_4xx_and_still_pulls",
    ],
    "AC2": [
        "tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller",
    ],
    "AC3": [
        "tests/test_tc018g_orca.py::test_renew_requires_the_lease_holders_team_id",
        "tests/test_tc018h_orca.py::test_renew_by_a_non_holder_on_a_stale_lease_is_still_409",
    ],
    "AC4": [
        "tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller",
    ],
}

# Probe checks that must hold for each AC (see harness/probe_b4_1_closed.py).
AC_PROBE_CHECKS = {
    "AC1": {
        "S1 two teams, both stale, team-b heartbeats": [
            "heartbeat is 200",
            "caller's own stale lease revived",
            "late result accepted (no 'result already recorded')",
        ],
        "S2 one request: foreign stale + own stale + own active": [
            "revived = own stale job only",
            "extended = own active job only",
        ],
    },
    "AC2": {
        "S1 two teams, both stale, team-b heartbeats": [
            "rejected names team-a's job only",
            "one ORCA/lease_foreign_heartbeat row",
        ],
        "S2 one request: foreign stale + own stale + own active": [
            "rejected = the foreign stale job only",
        ],
    },
    "AC3": {
        "S3 direct renew by a non-holder": [
            "non-holder renew on a stale lease is 409",
            "lease unchanged by the refused renew",
        ],
    },
    "AC4": {
        "S1 two teams, both stale, team-b heartbeats": [
            "no token and no subject in the decision inputs",
        ],
    },
}


def run_pytest(repo: Path, python: str, tests: list[str], log: list[str]) -> bool:
    cmd = [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests]
    log.append("$ " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=repo, capture_output=True, text=True,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    log.append((proc.stdout or "").rstrip())
    if proc.stderr.strip():
        log.append("[stderr] " + proc.stderr.rstrip())
    log.append(f"[exit {proc.returncode}]")
    return proc.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--python", default=None)
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    python = args.python or str(repo / ".venv" / "Scripts" / "python.exe")

    log: list[str] = [f"repo: {repo}", f"python: {python}", ""]
    results: dict[str, dict] = {}

    probe = subprocess.run(
        [python, str(HERE / "probe_b4_1_closed.py"), "--repo", str(repo)],
        cwd=repo, capture_output=True, text=True,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    raw = (probe.stdout or "").strip()
    start = raw.find("{")
    try:
        probe_data = json.loads(raw[start:]) if start >= 0 else {}
    except json.JSONDecodeError as exc:
        probe_data = {"error": f"probe output not JSON: {exc}"}
    log += ["=== probe_b4_1_closed.py (exit %d) ===" % probe.returncode, raw, ""]

    def probe_check(scenario: str, name: str) -> tuple[bool, str]:
        entry = (probe_data.get("scenarios") or {}).get(scenario)
        if not entry:
            return False, f"scenario not measured: {scenario}"
        for check in entry["checks"]:
            if check["check"] == name:
                return bool(check["held"]), check["detail"]
        return False, f"check not found: {name}"

    full_suite = {"suite": None, "exit": None}
    results_json = out / "results.json"
    if results_json.exists():
        data = json.loads(results_json.read_text(encoding="utf-8"))
        full_suite = {"suite": data.get("suite"), "exit": data.get("suite_exit")}

    for ac, tests in AC_TESTS.items():
        log += [f"=== {ac} named tests ==="]
        tests_ok = {test: run_pytest(repo, python, [test], log) for test in tests}
        checks = []
        for scenario, names in AC_PROBE_CHECKS[ac].items():
            for name in names:
                held, detail = probe_check(scenario, name)
                checks.append({"scenario": scenario, "check": name, "held": held, "detail": detail})
        ok = all(tests_ok.values()) and all(c["held"] for c in checks) and bool(tests_ok)
        results[ac] = {
            "status": "PASS" if ok else ("CONDITION" if not tests_ok else "FAIL"),
            "tests": [{"id": t, "passed": ok_} for t, ok_ in tests_ok.items()],
            "probe_checks": checks,
            "statement": {
                "AC1": "a foreign stale lease never blocks the caller's own lease maintenance or its pull cycle",
                "AC2": "the rejection is visible per job and in one decision row per entry",
                "AC3": "/renew by a non-holder remains 409",
                "AC4": "no token or job subject appears in lease_foreign_heartbeat inputs",
            }[ac],
        }
        log += [f"{ac}: {results[ac]['status']}", ""]

    # AC5 - the full suite the runner observed in this same run.
    ac5_ok = full_suite["exit"] == 0 and bool(re.search(r"\b403 passed\b", full_suite["suite"] or ""))
    results["AC5"] = {
        "status": "PASS" if ac5_ok else ("CONDITION" if full_suite["exit"] is None else "FAIL"),
        "tests": [{"id": "full suite", "passed": ac5_ok}],
        "probe_checks": [],
        "statement": "full suite green (399 + new)",
        "suite": full_suite["suite"],
        "suite_exit": full_suite["exit"],
    }
    log += ["=== AC5 full suite ===", json.dumps(full_suite), ""]

    payload = {
        "source": "docs/dev-notes-TC-018I.md:57-63",
        "not_matrix_rows": True,
        "probe_exit": probe.returncode,
        "acs": results,
        "counts": {s: sum(1 for r in results.values() if r["status"] == s)
                   for s in ("PASS", "FAIL", "CONDITION")},
    }
    (out / "devnote-acs.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (out / "000-devnote-acs.log").write_text("\n".join(log) + "\n", encoding="utf-8")

    for ac, res in results.items():
        print(f"{res['status']} {ac} {res['statement']}")
    bad = payload["counts"]["FAIL"] + payload["counts"]["CONDITION"]
    print("dev-note AC map:", "CLEAN" if bad == 0 else f"NOT CLEAN ({bad})")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
