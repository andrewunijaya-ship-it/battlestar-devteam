"""Seed a scratch decision log for the HTTP checks.

Runs inside the product venv with the delivery clone on sys.path; writes only to
the path handed in (a scratch dir), never into the clone.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from uniorchestra import decisions
from uniorchestra.db import connect

BASE = datetime(2026, 12, 10, 1, 0, tzinfo=timezone.utc)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds")


def _add(conn, correlation_id, stage, reason_code, at, **inputs):
    return decisions.append(
        conn,
        correlation_id=correlation_id,
        stage=stage,
        reason_code=reason_code,
        inputs=inputs,
        at=_iso(at),
    )


def build(db_path: str) -> list[str]:
    conn = connect(db_path)
    seen: list[str] = []
    try:
        # mr!9 - three coder rounds, SUCCEEDED, default L0, loop marker 3
        corr = "acme/payments#mr!9"
        _add(conn, corr, "PLANNING", "planning_done", BASE, actor="planner")
        _add(conn, corr, "CODING.EDITING", "pre_review_done",
             BASE + timedelta(minutes=1), actor="coder", coder_round=1)
        _add(conn, corr, "TESTING", "stage_failed", BASE + timedelta(minutes=2), retry_count=1)
        _add(conn, corr, "CODING.EDITING", "pre_review_done",
             BASE + timedelta(minutes=3), actor="coder", coder_round=2)
        _add(conn, corr, "TESTING", "stage_failed", BASE + timedelta(minutes=4), retry_count=2)
        _add(conn, corr, "CODING.EDITING", "pre_review_done",
             BASE + timedelta(minutes=5), actor="coder", coder_round=3)
        _add(conn, corr, "SUCCEEDED", "ci_done", BASE + timedelta(minutes=8),
             actor="merger", sha="b" * 40)
        seen.append(corr)

        # mr!6 - FAILED, default L1, reason + retry count
        corr = "acme/payments#mr!6"
        _add(conn, corr, "PLANNING", "planning_done", BASE)
        _add(conn, corr, "CODING.EDITING", "pre_review_done", BASE + timedelta(minutes=2))
        _add(conn, corr, "FAILED", "stage_failed", BASE + timedelta(minutes=9),
             reason="human_rejected", retry_count=2)
        seen.append(corr)

        # mr!8 - 30m CI/human wait excluded from 40m observed span
        corr = "acme/payments#mr!8"
        _add(conn, corr, "PLANNING", "planning_done", BASE)
        _add(conn, corr, "CODING.EDITING", "pre_review_done", BASE + timedelta(minutes=5))
        _add(conn, corr, "INTEGRATING.AWAITING_CI", "ci_done",
             BASE + timedelta(minutes=10), ci_status="green")
        _add(conn, corr, "SUCCEEDED", "ci_done", BASE + timedelta(minutes=40),
             ci_status="green", human_merge_sha="c" * 40)
        seen.append(corr)

        # mr!20 - pipeline + control rows in one correlation, budget_realloc row
        corr = "acme/payments#mr!20"
        _add(conn, corr, "ORCA", "job_queued", BASE, job_id="job-20", subject="fix parser")
        _add(conn, corr, "PLANNING", "planning_done", BASE + timedelta(minutes=1))
        _add(conn, corr, "CODING.EDITING", "pre_review_done",
             BASE + timedelta(minutes=2), coder_round=1)
        _add(conn, corr, "CODING.EDITING", "budget_realloc",
             BASE + timedelta(minutes=3), coder_round=2, amount=0.03,
             from_role="integration", to_role="coder")
        _add(conn, corr, "SUCCEEDED", "ci_done", BASE + timedelta(minutes=12))
        seen.append(corr)

        # mr!21 - used/cap budget badge
        corr = "acme/payments#mr!21"
        _add(conn, corr, "PLANNING", "planning_done", BASE)
        _add(conn, corr, "CODING.EDITING", "pre_review_done",
             BASE + timedelta(minutes=2), coder_round=1,
             budget_used=12.0, budget_cap=20.0)
        _add(conn, corr, "SUCCEEDED", "ci_done", BASE + timedelta(minutes=6))
        seen.append(corr)

        conn.commit()
    finally:
        conn.close()
    return seen
