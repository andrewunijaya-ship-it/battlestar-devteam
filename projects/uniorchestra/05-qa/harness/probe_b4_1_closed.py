"""QA probe: is CR r4 blocker B4-1 actually closed at this sha?

Not a matrix row - the 114-row matrix has none for lease revival / foreign
heartbeats (CR M-N10). The earlier probe (`probe_b4_1.py`) measured the defect at
`2128d51`; this one measures the two-team behaviour required by TC-018I at the
sha under test, independently of the CR text and of the crate's own assertions.

Scenarios, all on the real ASGI app with a scratch database and an injected clock:

  S1  two teams, both CI leases stale -> team-b heartbeat:
      200, `rejected` names team-a's job only, team-b's own lease revived,
      team-a's lease byte-identical, team-b's late result accepted,
      one ORCA/lease_foreign_heartbeat row with no token and no subject.
  S2  one request, three arrays: foreign stale (team-a) + own stale (team-b) +
      own active (team-b) -> rejected=[job_a], revived=[job_b1], extended=[job_b2].
  S3  direct POST /renew by a non-holder on a stale lease -> 409, lease unchanged.
  S4  heartbeat with nothing stale -> 200 and `rejected` == [].

    .venv/Scripts/python.exe harness/probe_b4_1_closed.py [--repo PATH]

Exit 0 = every scenario held (B4-1 closed), 1 = at least one did not, 2 = probe error.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from datetime import timedelta
from pathlib import Path

REPO = Path("C:/Users/Admin/work/uniorchestra")


def ci_job(client, enqueue, correlation_id: str, team_id: str, capability: str) -> str:
    response = enqueue(client, correlation_id, required_capabilities=[capability])
    assert response.status_code == 200, response.text
    job_id = response.json()["job_id"]
    assert client.post("/orca/jobs/pull", params={"team_id": team_id}).status_code == 200
    result = client.post(
        f"/orca/jobs/{job_id}/result",
        json={"team_id": team_id, "status": "awaiting_ci"},
    )
    assert result.status_code == 200, result.text
    return job_id


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=str(REPO))
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    sys.path.insert(0, str(repo))

    import tempfile  # noqa: PLC0415

    from uniorchestra import decisions  # noqa: PLC0415
    from uniorchestra.db import connect  # noqa: PLC0415
    from tests.test_tc018g_orca import (  # noqa: PLC0415
        BASE,
        MIN,
        authed,
        enqueue,
        make_app,
        register,
    )

    out: dict[str, object] = {"repo": str(repo), "scenarios": {}}
    failures: list[str] = []
    tmp = Path(tempfile.mkdtemp(prefix="tc018i-probe-"))

    def fresh(name: str):
        db = tmp / f"{name}.db"
        now = [BASE]
        app = make_app(db, now=now)
        client = authed(app)
        return db, now, app, client

    def lease(client, job_id):
        return client.get(f"/orca/jobs/{job_id}").json()["lease"]

    def record(scenario: str, payload: dict, checks: list[tuple[str, bool, str]]):
        rows = [{"check": c, "held": bool(ok), "detail": d} for c, ok, d in checks]
        out["scenarios"][scenario] = {"payload": payload, "checks": rows}
        for row in rows:
            if not row["held"]:
                failures.append(f"{scenario}: {row['check']} - {row['detail']}")

    try:
        # ---------------------------------------------------------------- S1
        db, now, app, client = fresh("s1")
        register(client, "team-a", capabilities=["build.ios", "cap-a"])
        register(client, "team-b", capabilities=["build.ios", "cap-b"])
        job_a = ci_job(client, enqueue, "probe-s1-a", "team-a", "cap-a")
        job_b = ci_job(client, enqueue, "probe-s1-b", "team-b", "cap-b")
        now[0] = BASE + 31 * MIN
        app.state.service.tick(now[0])
        before_a, before_b = lease(client, job_a), lease(client, job_b)
        now[0] = BASE + 36 * MIN
        hb = client.post("/orca/teams/team-b/heartbeat", json={"load": 0})
        payload = hb.json() if hb.status_code == 200 else {"text": hb.text}
        after_a, body_b = lease(client, job_a), client.get(f"/orca/jobs/{job_b}").json()
        late = client.post(
            f"/orca/jobs/{job_b}/result", json={"team_id": "team-b", "status": "done"}
        )
        conn = connect(db)
        try:
            rows = decisions.list_for_correlation(conn, "probe-s1-a")
        finally:
            conn.close()
        foreign = [r for r in rows if r["reason_code"] == "lease_foreign_heartbeat"]
        record(
            "S1 two teams, both stale, team-b heartbeats",
            {
                "heartbeat_status": hb.status_code,
                "response": payload,
                "lease_a_before": before_a,
                "lease_a_after": after_a,
                "lease_b_before_status": before_b["status"],
                "job_b_after": {"state": body_b.get("state"), "lease": body_b.get("lease")},
                "late_result": {"status": late.status_code, "body": late.json()},
                "decision_rows": [
                    {"stage": r["stage"], "reason_code": r["reason_code"], "inputs": r["inputs"]}
                    for r in foreign
                ],
            },
            [
                ("heartbeat is 200", hb.status_code == 200, f"got {hb.status_code}: {hb.text[:200]}"),
                (
                    "rejected names team-a's job only",
                    payload.get("rejected")
                    == [{"job_id": job_a, "holder": "team-a", "reason": "foreign_stale_lease"}],
                    f"rejected={payload.get('rejected')}",
                ),
                (
                    "caller's own stale lease revived",
                    [i["job_id"] for i in payload.get("revived", [])] == [job_b],
                    f"revived={payload.get('revived')}",
                ),
                (
                    "foreign lease untouched (byte-identical)",
                    after_a == before_a,
                    f"before={before_a} after={after_a}",
                ),
                (
                    "revived lease is active and one CI TTL out",
                    body_b["lease"]["status"] == "active"
                    and body_b["lease"]["expires_at"]
                    == (BASE + 66 * MIN).isoformat(timespec="seconds"),
                    f"lease={body_b['lease']}",
                ),
                (
                    "late result accepted (no 'result already recorded')",
                    late.status_code == 200 and late.json().get("state") == "done",
                    f"{late.status_code} {late.text[:200]}",
                ),
                (
                    "one ORCA/lease_foreign_heartbeat row",
                    len(foreign) == 1
                    and foreign[0]["stage"] == "ORCA"
                    and foreign[0]["inputs"]
                    == {"job_id": job_a, "holder": "team-a", "reason": "foreign_stale_lease"},
                    f"{[(r['stage'], r['inputs']) for r in foreign]}",
                ),
                (
                    "no token and no subject in the decision inputs",
                    all("token" not in r["inputs"] and "subject" not in r["inputs"] for r in foreign),
                    f"{[r['inputs'] for r in foreign]}",
                ),
            ],
        )

        # ---------------------------------------------------------------- S2
        db, now, app, client = fresh("s2")
        register(client, "team-a", capabilities=["build.ios", "cap-a"])
        register(client, "team-b", capabilities=["build.ios", "cap-b"])
        job_a = ci_job(client, enqueue, "probe-s2-a", "team-a", "cap-a")
        job_b1 = ci_job(client, enqueue, "probe-s2-b1", "team-b", "cap-b")
        # b1 must go stale with a; b2 is issued after the sweep so its own lease
        # is still active when the caller heartbeats - the three-array case.
        now[0] = BASE + 31 * MIN
        app.state.service.tick(now[0])
        job_b2 = ci_job(client, enqueue, "probe-s2-b2", "team-b", "cap-b")
        assert lease(client, job_a)["status"] == "stale"
        assert lease(client, job_b1)["status"] == "stale"
        assert lease(client, job_b2)["status"] == "active"
        before_a = lease(client, job_a)
        now[0] = BASE + 36 * MIN
        hb = client.post("/orca/teams/team-b/heartbeat", json={"load": 0})
        payload = hb.json() if hb.status_code == 200 else {"text": hb.text}
        record(
            "S2 one request: foreign stale + own stale + own active",
            {
                "heartbeat_status": hb.status_code,
                "response": payload,
                "lease_a_before": before_a,
                "lease_a_after": lease(client, job_a),
                "job_b1": client.get(f"/orca/jobs/{job_b1}").json()["lease"],
                "job_b2": client.get(f"/orca/jobs/{job_b2}").json()["lease"],
            },
            [
                ("heartbeat is 200", hb.status_code == 200, f"got {hb.status_code}: {hb.text[:200]}"),
                (
                    "rejected = the foreign stale job only",
                    [i["job_id"] for i in payload.get("rejected", [])] == [job_a],
                    f"rejected={payload.get('rejected')}",
                ),
                (
                    "revived = own stale job only",
                    [i["job_id"] for i in payload.get("revived", [])] == [job_b1],
                    f"revived={payload.get('revived')}",
                ),
                (
                    "extended = own active job only",
                    [i["job_id"] for i in payload.get("extended", [])] == [job_b2],
                    f"extended={payload.get('extended')}",
                ),
                (
                    "foreign lease still untouched",
                    lease(client, job_a) == before_a,
                    f"before={before_a} after={lease(client, job_a)}",
                ),
            ],
        )

        # ---------------------------------------------------------------- S3
        db, now, app, client = fresh("s3")
        register(client, "team-a", capabilities=["build.ios", "cap-a"])
        register(client, "team-b", capabilities=["build.ios", "cap-b"])
        job_a = ci_job(client, enqueue, "probe-s3-a", "team-a", "cap-a")
        active_renew = client.post(f"/orca/jobs/{job_a}/renew", json={"team_id": "team-a"})
        now[0] = BASE + 31 * MIN
        app.state.service.tick(now[0])
        before = lease(client, job_a)
        wrong = client.post(f"/orca/jobs/{job_a}/renew", json={"team_id": "team-b"})
        holder = client.post(f"/orca/jobs/{job_a}/renew", json={"team_id": "team-a"})
        record(
            "S3 direct renew by a non-holder",
            {
                "holder_renew_while_active": {
                    "status": active_renew.status_code,
                    "body": active_renew.text[:300],
                },
                "non_holder_on_stale": {
                    "status": wrong.status_code,
                    "body": wrong.text[:300],
                },
                "holder_on_stale": {
                    "status": holder.status_code,
                    "body": holder.text[:300],
                    "note": "renew never revives a stale lease; revival is the heartbeat path",
                },
                "lease_before": before,
                "lease_after": lease(client, job_a),
            },
            [
                (
                    "holder renew on an active lease is 200",
                    active_renew.status_code == 200,
                    f"got {active_renew.status_code}",
                ),
                ("non-holder renew on a stale lease is 409", wrong.status_code == 409, f"got {wrong.status_code}"),
                (
                    "the 409 is about holding the lease, not about staleness",
                    "does not hold the lease" in wrong.text,
                    f"body={wrong.text[:200]}",
                ),
                (
                    "lease unchanged by the refused renew",
                    lease(client, job_a) == before,
                    f"before={before} after={lease(client, job_a)}",
                ),
            ],
        )

        # ---------------------------------------------------------------- S4
        db, now, app, client = fresh("s4")
        register(client, "team-a", capabilities=["build.ios", "cap-a"])
        hb = client.post("/orca/teams/team-a/heartbeat", json={"load": 0})
        payload = hb.json() if hb.status_code == 200 else {"text": hb.text}
        record(
            "S4 heartbeat with nothing stale",
            {"heartbeat_status": hb.status_code, "response": payload},
            [
                ("heartbeat is 200", hb.status_code == 200, f"got {hb.status_code}"),
                ("rejected present and empty", payload.get("rejected") == [], f"rejected={payload.get('rejected')}"),
            ],
        )
    except Exception as exc:  # noqa: BLE001 - probe error is its own exit code
        out["error"] = f"{type(exc).__name__}: {exc}"
        out["traceback"] = traceback.format_exc()
        print(json.dumps(out, indent=2, default=str))
        return 2

    out["failures"] = failures
    out["verdict"] = "B4-1 CLOSED" if not failures else "B4-1 STILL OPEN"
    print(json.dumps(out, indent=2, default=str))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
