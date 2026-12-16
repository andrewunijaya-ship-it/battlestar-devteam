# mylrmp — 11-artifacts

Self-contained HTML artifacts and change records for the MyLRMP project. Every folder opens with its own
`index.html` (no server needed) and carries a `README.md` saying what it is and how it was verified.

| Folder | What it is |
|---|---|
| `ui-ux-revamp/` | GUI revamp change record (company / agent picker / officer portals), before/after 1440 + 390 |
| `admin-ui-tiga/` | ADMIN menu variants A / B / C (T1): three GitHub branches, numbered «Ikut urutan ini» hint strip, 1440 + 390 screenshots |
| `admin-demo-runbook/` | BM/EN runbook for the scripted RACUN walkthrough (23 steps; press `E` for the explanation panel) |
| `aliran-demo-zh/` | Chinese walkthrough screenshot record (23 webp) of the live flow |
| `demo-runner/` | Playwright runner sources: `MULA-DEMO*.cmd`, `TUKAR-UI.cmd`, `demo-aliran.mjs`, `ui-tiga.mjs` |
| `panduan-aliran/` | Flow handbook built from the SRS data (11 modules, 55 processes, 370 steps, 86 actors) |
| `panduan-aliran-interaktif/` | Interactive single-file flow guide (module / process / actor walk, step links) |
| `aliran-peranan-board/` | Board data: 14 role lanes, 98 boxes, 219 items |
| `panduan-sistem/` | Onboarding report for a newcomer: what MyLRMP does, the main flow, prototype status, ADMIN brief — 中文 + Bahasa Melayu toggle |
| `timeline-v1.8-2026-12-16/` | MyLRMP Timeline v1.8 (.mpp → MPXJ 16.12.1 → MSPDI XML → projplanner schedule.json + validate + dashboard artifact): 630 tugas, 404 daun, 23 milestone, 15 fasa, 2026-06-15 → 2029-09-28 (39.5 bulan), 0 errors |
| `progress-dashboard-2026-12-15/` | Module progress dashboard artifact (2026-12-15 snapshot): datasets + build script; 95 submodules 66 aktif / 28 separa / 1 belum, 496 DOA questions open |
| `laporan-kemajuan-admin-2026-12-15/` | Progress report (BM + EN toggle): ADMIN T1–T7 (14 Dec) + «Mega + Stepper» variant (15 Dec), evidence, open items, decisions needed |
| `status-report-2026-12-14-v0.1.md` | Status report issued 2026-12-14 |

Task branches on GitHub (`developer-unijaya/mylrmp2`): `andrew/admin-ui-a`, `andrew/admin-ui-b`,
`andrew/admin-ui-c`, all from `andrew_dev` @ `b22324af` (T7 closed).
