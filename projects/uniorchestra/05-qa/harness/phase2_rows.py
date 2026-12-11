"""TC-024 out-of-band rows for the Phase 2 surface.

The acceptance matrix has no row for TC-020/021/022/023F (CR M-N10 is open),
so these four cards are graded as their own rows - one executable probe each in
``harness/phase2_checks.py`` - and counted separately from the 67 delivered
matrix rows.  They are never folded into the matrix count, and an unexecuted
probe is a CONDITION, not a pass.
"""

from __future__ import annotations


def w(row_id, card, title, check, criterion):
    return {
        "id": row_id,
        "card": card,
        "title": title,
        "kind": "probe",
        "check": check,
        "criterion": criterion,
    }


ROWS = [
    w(
        "TC020-W1", "TC-020",
        "write refusal without opt-in makes zero HTTP calls",
        "tc020_refusal_zero_calls",
        "The hello-world executor on an un-opted project returns failed with "
        "reason=not_opted_in, the mock transport counter shows 0 requests, and "
        "no decision row is written; the same job succeeds once opted in.",
    ),
    w(
        "TC021-W1", "TC-021",
        "branch / file / MR idempotence on re-run",
        "tc021_rerun_idempotent",
        "A second run of the same job id reports branch_reused, file_unchanged "
        "(reason=marker_present) and mr_reused, and issues no file write and no "
        "second MR create.",
    ),
    w(
        "TC021-W2", "TC-021",
        "one marker line per job id in the produced diff",
        "tc021_marker_per_job",
        "Two runs of one job id leave exactly one marker line; a second job id "
        "adds exactly its own line; the diff against the base is the single "
        "marker line.",
    ),
    w(
        "TC022-W1", "TC-022",
        "monthly report on an empty window writes no file",
        "tc022_monthly_empty_window",
        "`report monthly` on a window with no samples exits 0, prints "
        "'no samples in window' and creates no file; a window with samples "
        "writes JSON and the five-line summary.",
    ),
    w(
        "TC022-W2", "TC-022",
        "export decisions is faithful: count, seq order, hashes",
        "tc022_export_faithful",
        "JSONL export row count equals the decisions table, seq is ascending and "
        "equal to the table order, prev_hash/hash/inputs are byte-identical, and "
        "verify_chain still passes afterwards.",
    ),
    w(
        "TC023F-W1", "TC-023F",
        "CSV neutralises a formula-leading value",
        "tc023f_csv_formula",
        "No CSV cell begins with = + - @; formula-leading flat cells are "
        "single-quote prefixed; the inputs column stays a JSON object with the "
        "value intact; the JSONL path is untouched.",
    ),
]
