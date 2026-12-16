#!/usr/bin/env python3
"""MPXJ MSPDI XML -> projplanner schedule JSON + CSV datasets for the dashboard artifact.

Input : timeline.xml (MSPDI, converted from 'MyLRMP Timeline v1.8 - 51 bulan.mpp' with MPXJ 16.12.1)
Output: schedule.json (validate-schedule.py input), tasks.csv (all 642 rows), reports
"""
import csv, json, re, subprocess, sys
import xml.etree.ElementTree as ET

WORK = r"C:\Users\Admin\work\mylrmp-timeline"
NS = {"p": "http://schemas.microsoft.com/project"}
root = ET.parse(f"{WORK}\\timeline.xml").getroot()

def txt(el, tag):
    return (el.findtext("p:" + tag, default="", namespaces=NS) or "").strip()

proj = root
project_name = txt(proj, "Name")

tasks_el = root.findall("p:Tasks/p:Task", NS)
BLANK = []
rows = []
by_uid = {}
for t in tasks_el:
    if not txt(t, "Name") and not txt(t, "Start"):
        BLANK.append(txt(t, "UID"))
        continue
    uid = txt(t, "UID")
    row = {
        "uid": uid, "id_ms": txt(t, "ID"), "wbs": txt(t, "WBS") or txt(t, "OutlineNumber"),
        "name": txt(t, "Name"), "level": txt(t, "OutlineLevel") or "0",
        "summary": txt(t, "Summary") == "1", "milestone": txt(t, "Milestone") == "1",
        "start": txt(t, "Start")[:10], "finish": txt(t, "Finish")[:10],
        "duration": txt(t, "Duration"), "pct": txt(t, "PercentComplete") or "0",
        "critical_ms": txt(t, "Critical") == "1",
        "preds": [(txt(l, "PredecessorUID"), txt(l, "Type") or "1", txt(l, "LinkLag") or "0") for l in t.findall("p:PredecessorLink", NS)],
        "notes": txt(t, "Notes"),
    }
    rows.append(row)
    by_uid[uid] = row

# English duration shortcut: PT152H0M0S -> hours
def dur_hours(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?", iso or "")
    if not m:
        return 0.0
    return int(m.group(1) or 0) + int(m.group(2) or 0) / 60.0

# outline ancestor: level-2 phase per OutlineNumber prefix (works for WBS "1.3.1.2")
LEVEL2 = {x["wbs"]: x for x in rows if x["level"] == "2"}
LEVEL1 = {x["wbs"]: x for x in rows if x["level"] == "1"}

def phase_of(r):
    parts = r["wbs"].split(".")
    if len(parts) == 1:
        return "(induk) " + r["name"]
    if len(parts) >= 2:
        key = ".".join(parts[:2])
        if key in LEVEL2:
            anc = LEVEL2[key]
            l1 = LEVEL1.get(parts[0], {})
            tag = "Pembayaran" if l1.get("name") == "Pembayaran" else "Projek"
            return f"{tag} · {anc['name']}"
        return key
    return "(root)"

for r in rows:
    r["phase"] = phase_of(r)
    r["dur_h"] = dur_hours(r["duration"])
    r["dur_wd"] = round(r["duration"] if False else dur_hours(r["duration"]) / 8.0, 2)

# ── schedule.json for validate-schedule.py: leaf tasks only ─────────────────────────────
T_ID = {}
for r in rows:
    if not r["summary"]:
        T_ID[r["uid"]] = "T" + r["uid"]

TYPE = {"1": "FS", "2": "SS", "3": "FF"}
sched_tasks, skipped_links, ff_fixed = [], 0, 0
for r in rows:
    if r["summary"]:
        continue
    deps = []
    for puid, ptype, lag in r["preds"]:
        if puid in T_ID:
            dep = {"id": T_ID[puid], "type": TYPE.get(ptype, "FS")}
            # MS Project dates a zero-duration milestone on its predecessor's finish day with an FS
            # link; projplanner's FS means "next working day", its FF means "same finish day".
            if dep["type"] == "FS" and r["milestone"] and r["start"] == by_uid[puid]["finish"]:
                dep["type"] = "FF"
                ff_fixed += 1
            deps.append(dep["id"] if dep["type"] == "FS" and lag in ("0", "") else dep)
        else:
            skipped_links += 1
    sched_tasks.append({
        "id": T_ID[r["uid"]], "name": r["name"], "start": r["start"], "end": r["finish"],
        "deps": deps, "milestone": r["milestone"],
    })

sched = {
    "project": "MyLRMP — Projek Pembangunan Sistem Bersepadu Racun Makhluk Perosak (Timeline v1.8)",
    "baseline_id": None,
    "calendar": {"working_days": [0, 1, 2, 3, 4], "holidays": []},
    "resources": {},
    "tasks": sched_tasks,
}
json.dump(sched, open(f"{WORK}\\schedule.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ── full task CSV (all 642 rows, MS Project's own dates) ────────────────────────────────
cols = ["uid", "id_ms", "wbs", "level", "kind", "milestone", "phase", "name", "start", "finish", "dur_h", "dur_wd", "pct", "critical_ms", "deps_n"]
with open(f"{WORK}\\tasks_ms.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in rows:
        w.writerow({
            "uid": r["uid"], "id_ms": r["id_ms"], "wbs": r["wbs"], "level": r["level"],
            "kind": "summary" if r["summary"] else ("milestone" if r["milestone"] else "task"),
            "phase": r["phase"], "name": r["name"], "start": r["start"], "finish": r["finish"],
            "dur_h": round(r["dur_h"], 2), "dur_wd": r["dur_wd"], "pct": r["pct"],
            "critical_ms": 1 if r["critical_ms"] else 0,
            "milestone": 1 if r["milestone"] else 0,
            "deps_n": len(r["preds"]),
        })

print("blank rows dropped:", len(BLANK), "tasks total:", len(rows), "leaf:", len(sched_tasks),
      "milestones:", sum(1 for r in rows if r["milestone"]),
      "summary:", sum(1 for r in rows if r["summary"]),
      "links:", sum(len(r["preds"]) for r in rows), "links dropped (summary predecessor):", skipped_links)
print("phases:", len(set(r["phase"] for r in rows if r["level"] != "0" and r["level"] != "1")))
print("first/last:", min(r["start"] for r in rows if r["start"]), max(r["finish"] for r in rows if r["finish"]))
