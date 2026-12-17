#!/usr/bin/env python3
"""Nightly path-health check for the team project map.

[Monitor] routine (config/agents/12-monitor.yaml -> rules.path_health):
verify that every projects.<slug>.path in C:/Users/Admin/Documents/project-map.json
exists. Broken entries are appended to log/gap-register.md as
"path-drift: <slug>" with the last known path. The map is read-only for this
script and map entries are never auto-deleted. Duplicate alerts are suppressed:
an OPEN path-drift line for the same slug is not re-appended while it is open
(alert once per incident window - 12-monitor principle).

Usage: python scripts/check-project-map.py
Exit codes: 0 = all paths exist, 1 = one or more broken (drift appended),
            2 = map missing or invalid JSON.
"""
import json
import os
import sys
import datetime

MAP_PATH = r"C:\Users\Admin\Documents\project-map.json"
REGISTER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "log",
    "gap-register.md",
)

REGISTER_HEADER = """# ECHO PRIME - team-level gap register (what is not done)

Per-project registers live in `projects/{slug}/00-brief/gap-register.md`.
This file tracks team-level gaps. Appended by [Monitor]; closed by [Leader];
entries are never auto-deleted.

## path-drift

Broken entries found by the nightly project-map check (`scripts/check-project-map.py`).
Line format:

- [OPEN] path-drift: <slug> - last known path `<path>` no longer exists (detected <UTC ts> by nightly check)

Closed lines are struck through and keep their history:

- ~~[OPEN] path-drift: <slug> ...~~ closed <date> by [Leader] - <reason>
"""


def main() -> int:
    try:
        with open(MAP_PATH, encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"FAIL: map unreadable ({MAP_PATH}): {e}")
        return 2

    projects = m.get("projects", {})
    print(f"map: {MAP_PATH} (version {m.get('version')}, updated {m.get('updated')}, "
          f"{len(projects)} entries)")

    broken = []
    for slug, entry in sorted(projects.items()):
        p = entry.get("path", "")
        ok = bool(p) and os.path.isdir(p)
        print(f"  {'OK  ' if ok else 'MISS'} {slug:24s} {p}")
        if not ok:
            broken.append((slug, p))

    if not broken:
        print("all paths exist")
        return 0

    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    existing = ""
    if os.path.exists(REGISTER):
        with open(REGISTER, encoding="utf-8") as f:
            existing = f.read()

    new_lines = []
    for slug, p in broken:
        # suppress duplicate alerts while the same slug already has an OPEN line
        open_line = f"OPEN] path-drift: {slug}"
        already_open = open_line in existing and open_line not in new_lines
        if not already_open:
            last = p if p else "(no path recorded)"
            new_lines.append(
                f"- [OPEN] path-drift: {slug} - last known path `{last}` "
                f"no longer exists (detected {ts} by nightly check)"
            )

    if new_lines:
        if not os.path.exists(REGISTER):
            os.makedirs(os.path.dirname(REGISTER), exist_ok=True)
            with open(REGISTER, "w", encoding="utf-8") as f:
                f.write(REGISTER_HEADER)
            existing = ""
        if os.path.exists(REGISTER):
            with open(REGISTER, "a", encoding="utf-8") as f:
                for line in new_lines:
                    f.write(line + "\n")
                f.write("\n")
        print(f"appended {len(new_lines)} path-drift line(s) to {REGISTER}")
    else:
        print(f"no new lines: {len(broken)} broken slug(s) already OPEN in {REGISTER}")

    print(f"FAIL: {len(broken)} broken path(s)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
