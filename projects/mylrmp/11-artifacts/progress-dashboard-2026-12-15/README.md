# MyLRMP module progress — dashboard artifact (snapshot 15 Dec 2026)

Artifact: `mylrmp-2026-12-15-799a46` (dashboard). Datasets: modul 13, kerja 29, status 3, soalan 12, fakta 9.
Sources (read, not retyped):
- `config/mylrmp-modules.php` — submodule statuses (registry audit 17 Oct 2026), dumped to `mods.json`
- `docs/data/srs-v2/soalan.json` — 707 questions, 496 open / 211 decided
- `resources/data/srs-proses.json` — 55 processes / 370 steps
- `resources/data/srs-borang.json` — 73 spec forms (context only)

Snapshot, no baseline (none ever issued). 95 submodules: 66 aktif (69.5%), 28 separa, 1 dalam pembangunan.
Rebuild: `python build_dashboard.py` (expects mods.json from tinker dump; see script header).
