"""Re-execute exactly one row of the matrix, through the same code path as a run.

    python harness/run_one.py AC-P4-14
    python harness/run_one.py AC-P4-14 --run one-ac-p4-14 --out evidence/one-ac-p4-14

A third party who doubts one line of a report runs this and gets the same
command, the same assertions and a fresh evidence file for that row alone.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rows  # noqa: E402
import runner  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: run_one.py <AC id> [--run label] [--out dir] [--repo path]", file=sys.stderr)
        return 2
    ac_id = argv[1]
    wanted = [row for row in rows.ROWS if row["id"].lower() == ac_id.lower()]
    if not wanted:
        print(f"no such AC id: {ac_id}", file=sys.stderr)
        return 2
    rest = argv[2:]
    label = f"one-{ac_id.lower()}"
    repo = "C:/Users/Admin/work/uniorchestra"
    if "--run" not in rest:
        rest += ["--run", label]
    if "--repo" not in rest:
        rest += ["--repo", repo]
    if "--out" not in rest:
        rest += ["--out", str(HERE.parent / "evidence" / label)]

    single = types.SimpleNamespace(ROWS=wanted)
    runner.rows = single  # the only substitution: the row list
    return runner.main(rest)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
