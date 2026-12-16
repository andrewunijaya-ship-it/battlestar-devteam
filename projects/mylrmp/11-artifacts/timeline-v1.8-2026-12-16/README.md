# MyLRMP Timeline v1.8 — projplanner schedule + dashboard artifact (15 Dec 2026)

Source: `00-brief/MyLRMP-Timeline-v1.8-51-bulan.mpp` (MS Project binary; author metadata "Ahmad kussairi").
Converted with **MPXJ 16.12.1** (Temurin JRE 21, `org.mpxj.sample.MpxjConvert`) → MSPDI XML → `build_schedule.py`.

Pipeline (rerun from a clean folder):
```
java -cp "mpxj/mpxj.jar;mpxj/lib/*" org.mpxj.sample.MpxjConvert "MyLRMP Timeline v1.8 - 51 bulan.mpp" timeline.xml
python build_schedule.py     # timeline.xml -> schedule.json (projplanner) + tasks_ms.csv
python <projplanner>/scripts/validate-schedule.py schedule.json --json > validate.json
python build_dashboard.py    # -> dataset CSVs + dashboard.json (dashboard artifact)
```
Artifact: `mylrmp-timeline-v1-8-jadual-projek-projp-a25647` (dashboard, v3), Malay.

## Numbers (from timeline.xml, 15 Dec 2026)
- Raw rows 642 → 11 blank rows dropped → 631 tasks; 1 project-root row → **630 rows** (226 summary, 404 leaf: 381 tasks + 23 milestones).
- 15 phases (7 project + 8 payment), 361 FS links (171 touch a summary task: 142 summary→summary).
- Calendar Mon–Fri, no holidays. Span 2026-06-15 → 2029-09-28 = 39.5 calendar months = 860 working days.
- Progress recorded: 0% everywhere (the .mpp is a plan, not a status).
- 80 leaf tasks finish before 15 Dec 2026 but are 0% → plan not updated with progress.
- Name says "51 bulan" but the dates span 39.5 months — to confirm with the owner.

## Validation (`validate-schedule.py`, 404 leaf tasks)
0 errors, 0 warnings. Two conversions noted in schedule.json: 11 FS links into milestones dated on the
predecessor's finish day became FF (projplanner FS = next working day), 9 links pointing at a summary
predecessor dropped. Leaf-level critical path NOT reliable (only 199/404 leaf tasks have links, 171/361 links
are summary-level) → validator returns 1 critical task (T639); MS Project's own Critical flag: 2.
