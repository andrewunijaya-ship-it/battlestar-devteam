"""QA probe: does a foreign team's stale lease abort another team's heartbeat?

Not a matrix row - a measurement of the delivered commit `2128d51` against CR r4
finding B4-1 (`orca/server.py:866-871`).  Runs the real ASGI app on a scratch
database with two teams, both holding CI-blocked jobs, and reports:

  A. 409 raised by team-b's heartbeat solely because team-a's lease is stale,
  B. whether team-b's OWN active lease was extended anyway (dict order),
  C. team-b's registration row before/after the 409 ("changes nothing"?),
  D. team-a's stale lease before/after the 409.

    .venv/Scripts/python.exe harness/probe_b4_1.py

Exit code 0 = defect reproduced at this sha, 1 = not reproduced, 2 = probe error.
"""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

REPO = Path("C:/Users/Admin/work/uniorchestra")
sys.path.insert(0, str(REPO))

from tests.test_tc018g_orca import (  # noqa: E402
    BASE,
    MIN,
    authed,
    enqueue,
    make_app,
    register,
)

TTL = 30 * MIN


def ci_job(client, corr: str, team: str, capability: str) -> str:
    response = enqueue(client, corr, required_capabilities=[capability])
    assert response.status_code == 200, response.text
    job_id = response.json()["job_id"]
    assert response.json()["team_id"] == team, response.text
    assert client.post("/orca/jobs/pull", params={"team_id": team}).status_code == 200
    result = client.post(
        f"/orca/jobs/{job_id}/result",
        json={"team_id": team, "status": "awaiting_ci"},
    )
    assert result.status_code == 200, result.text
    return job_id


def lease_of(client, job_id: str) -> dict:
    return client.get(f"/orca/jobs/{job_id}").json()["lease"]


def team_of(db: Path, team_id: str) -> dict:
    from uniorchestra.db import connect  # noqa: PLC0415 - probe helper

    conn = connect(db)
    try:
        row = conn.execute(
            "SELECT team_id, last_heartbeat, load FROM teams WHERE team_id = ?",
            (team_id,),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise AssertionError(f"team {team_id} vanished from the registry")
    return dict(row)


def case(label: str, stale_team_first: bool) -> dict:
    """Both teams hold a CI job; only `stale_team_first`'s lease goes stale."""
    now = [BASE]
    db = Path(tempfile.mkdtemp(prefix="qa-b41-")) / "uniorchestra.db"
    app = make_app(db, now=now)
    client = authed(app)
    register(client, "team-a", capabilities=["build.ios"])
    register(client, "team-b", capabilities=["build.android"])

    stale_team, live_team = "team-a", "team-b"
    if stale_team_first:
        stale_job = ci_job(client, "corr-stale", stale_team, "build.ios")
        now[0] = BASE + 20 * MIN
        live_job = ci_job(client, "corr-live", live_team, "build.android")
    else:
        live_job = ci_job(client, "corr-live", live_team, "build.android")
        now[0] = BASE + 1 * MIN
        stale_job = ci_job(client, "corr-stale", stale_team, "build.ios")

    # Keep the live team's lease fresh, then let only the stale team's lease age out.
    now[0] = BASE + 30 * MIN
    assert client.post(f"/orca/teams/{live_team}/heartbeat", json={"load": 0}).status_code == 200
    now[0] = BASE + 31 * MIN
    app.state.service.tick(now[0])

    stale_before = lease_of(client, stale_job)
    live_before = lease_of(client, live_job)
    team_before = team_of(db, live_team)
    job_order = list(app.state.service.jobs.keys())

    now[0] = BASE + 32 * MIN
    first = client.post(f"/orca/teams/{live_team}/heartbeat", json={"load": 0})
    live_after = lease_of(client, live_job)
    stale_after = lease_of(client, stale_job)
    team_after = team_of(db, live_team)

    now[0] = BASE + 33 * MIN
    second = client.post(f"/orca/teams/{live_team}/heartbeat", json={"load": 0})

    return {
        "case": label,
        "stale_job": stale_job,
        "live_job": live_job,
        "job_iteration_order": ["stale" if j == stale_job else "live" for j in job_order],
        "stale_lease_status": stale_before["status"],
        "live_lease_expires_before": live_before["expires_at"],
        "heartbeat_status": first.status_code,
        "heartbeat_detail": first.json().get("detail") if first.status_code != 200 else None,
        "live_lease_expires_after": live_after["expires_at"],
        "live_lease_extended": live_after["expires_at"] != live_before["expires_at"],
        "stale_lease_unchanged": stale_after == stale_before,
        "live_team_last_heartbeat_before": team_before["last_heartbeat"],
        "live_team_last_heartbeat_after": team_after["last_heartbeat"],
        "registration_row_changed": team_before["last_heartbeat"] != team_after["last_heartbeat"],
        "second_heartbeat_status": second.status_code,
    }


def main() -> int:
    cases = [case("A: stale team's job iterated first", True),
             case("B: live team's job iterated first", False)]
    print(json.dumps(cases, indent=2))
    reproduced = all(c["heartbeat_status"] == 409 and c["second_heartbeat_status"] == 409
                     for c in cases)
    aborted = any(c["heartbeat_status"] == 409 and not c["live_lease_extended"] for c in cases)
    changed = any(c["registration_row_changed"] for c in cases)
    print()
    print("B4-1 reproduced (409 from a foreign team's stale lease):", reproduced)
    print("caller's own lease skipped in at least one iteration order:", aborted)
    print("409 response nevertheless changed the caller's registration row:", changed)
    return 0 if reproduced else 1


if __name__ == "__main__":
    raise SystemExit(main())
