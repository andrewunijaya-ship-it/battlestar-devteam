#!/usr/bin/env python3
"""MyLRMP Timeline v1.8 (MSPDI XML from MPXJ) -> projplanner dashboard datasets.

Reads : tasks_ms.csv (from build_schedule.py), validate.json (validate-schedule.py --json)
Writes: tugasan.csv, fasa.csv, jenis.csv, fakta.csv, suku.csv, milestone.csv, penunjuk.csv, dashboard.json
"""
import csv, json
from pathlib import Path

WORK = Path(r"C:\Users\Admin\work\mylrmp-timeline")
rows = [r for r in csv.DictReader(open(WORK / "tasks_ms.csv", encoding="utf-8-sig")) if r["level"] != "0"]
val = json.loads((WORK / "validate.json").read_text(encoding="utf-8"))

TODAY = "2026-12-15"
KIND_MS = {"summary": "Ringkasan", "milestone": "Milestone", "task": "Tugasan"}


def bulan(d):
    return d[:7] if d else ""


def suku(d):
    y, m = int(d[:4]), int(d[5:7])
    return f"{y} Q{(m - 1) // 3 + 1}"


leaf = [r for r in rows if r["kind"] != "summary"]
summary = [r for r in rows if r["kind"] == "summary"]
miles = [r for r in rows if r["kind"] == "milestone"]  # leaf milestones (kind field is leaf-only)

tugasan = [{
    "id": r["uid"], "wbs": r["wbs"], "nama": r["name"].strip(), "fasa": r["phase"],
    "jenis": KIND_MS[r["kind"]], "mula": r["start"], "tamat": r["finish"],
    "hari": float(r["dur_wd"]), "bulan": bulan(r["start"]), "pautan": int(r["deps_n"]),
    "peratus": float(r["pct"]) / 100.0,
} for r in rows]

# fasa (15)
from collections import OrderedDict
ph = OrderedDict()
for r in rows:
    if r["phase"].startswith("(induk)"):
        continue  # two branch headers (level 1) stay in the task list, not in the phase table
    p = r["phase"]
    d = ph.setdefault(p, {"fasa": p, "mula": r["start"], "tamat": r["finish"], "tugasan": 0, "ringkasan": 0, "milestone": 0})
    if r["start"] < d["mula"]:
        d["mula"] = r["start"]
    if r["finish"] > d["tamat"]:
        d["tamat"] = r["finish"]
    if r["kind"] == "summary":
        d["ringkasan"] += 1
    else:
        d["tugasan"] += 1
    if r["milestone"] == "1" and r["kind"] != "summary":
        d["milestone"] += 1
from datetime import date
for d in ph.values():
    a = date.fromisoformat(d["mula"]); b = date.fromisoformat(d["tamat"])
    d["tempoh"] = round((b - a).days / 30.44, 1)
fasa = list(ph.values())
fasa.sort(key=lambda x: (x["mula"], x["fasa"]))

jenis = [
    {"jenis": "Tugasan", "bil": len([r for r in rows if r["kind"] == "task"])},
    {"jenis": "Milestone", "bil": len(miles)},
    {"jenis": "Ringkasan", "bil": len(summary)},
]

suku_rows = OrderedDict()
for r in leaf:
    k = suku(r["start"])
    suku_rows[k] = suku_rows.get(k, 0) + 1
suku_data = [{"suku": k, "bil": v} for k, v in sorted(suku_rows.items())]

milestone = [{"id": r["uid"], "nama": r["name"].strip(), "fasa": r["phase"], "mula": r["start"]} for r in miles]
milestone.sort(key=lambda x: x["mula"])

d0 = date.fromisoformat(min(r["start"] for r in rows)); d1 = date.fromisoformat(max(r["finish"] for r in rows))
wd = sum(1 for i in range((d1 - d0).days + 1) if date.fromordinal(d0.toordinal() + i).weekday() < 5)
span_month = round((d1 - d0).days / 30.44, 1)

late = [r for r in leaf if r["finish"] < TODAY]
withdeps = [r for r in leaf if int(r["deps_n"]) > 0]
links_total = sum(int(r["deps_n"]) for r in rows)

fakta = [
    {"id": "jumlah", "label": "Jumlah tugasan", "nilai": len(rows)},
    {"id": "daun", "label": "Tugasan daun (kerja)", "nilai": len(leaf)},
    {"id": "ringkasan", "label": "Tugasan ringkasan", "nilai": len(summary)},
    {"id": "ms", "label": "Milestone daun", "nilai": len(miles)},
    {"id": "fasa", "label": "Fasa", "nilai": len(fasa)},
    {"id": "bulan", "label": "Tempoh (bulan)", "nilai": span_month},
    {"id": "hari", "label": "Hari bekerja", "nilai": wd},
    {"id": "siap", "label": "Kemajuan direkod", "nilai": 0.0},
]

penunjuk = [
    {"penunjuk": "Tugasan daun siap (%)", "formula": "bil peratus=100 ÷ 404", "bacaan": "0%", "sasaran": "100% pada tarikh siap", "kekerapan": "Dua minggu"},
    {"penunjuk": "Liputan pautan peringkat daun", "formula": "daun dengan pautan ÷ 404", "bacaan": f"{len(withdeps)}/404 ({len(withdeps)/len(leaf)*100:.1f}%)", "sasaran": "≥ 90% (CPM boleh dipercayai)", "kekerapan": "Bulanan"},
    {"penunjuk": "Pautan melibatkan tugas ringkasan", "formula": "pautan dgn ringkasan ÷ 361", "bacaan": "171/361 (47.4%)", "sasaran": "≤ 10%", "kekerapan": "Bulanan"},
    {"penunjuk": "Tugasan lewat tarikh (tamat < 15 Dis 2026)", "formula": "bil tamat < hari ini, 0%", "bacaan": f"{len(late)}", "sasaran": "0", "kekerapan": "Mingguan"},
    {"penunjuk": "Fasa sedang berjalan (15 Dis 2026)", "formula": "mula ≤ hari ini ≤ tamat", "bacaan": "2 (PEMBANGUNAN SISTEM, Pembekalan SQL Server)", "sasaran": "—", "kekerapan": "Bulanan"},
    {"penunjuk": "Ralat pengesahan jadual (validate-schedule.py)", "formula": "bil ralat", "bacaan": f"{len(val.get('errors', []))} ralat, {len(val.get('warnings', []))} amaran", "sasaran": "0", "kekerapan": "Setiap perubahan"},
]

for name, data in [("tugasan", tugasan), ("fasa", fasa), ("jenis", jenis), ("fakta", fakta),
                   ("suku", suku_data), ("milestone", milestone), ("penunjuk", penunjuk)]:
    with open(WORK / f"{name}.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)

FILTER_W = {"fasa": "{fasa}"}
FILTER_WJ = {"fasa": "{fasa}", "jenis": "{jenis}"}

dash = {
    "title": "MyLRMP Timeline v1.8 — jadual projek (MPXJ → projplanner), 15 Dis 2026",
    "params": {"fasa": "", "jenis": ""},
    "datasets": {
        "tugasan": {
            "title": "Senarai tugasan (630 baris, tanpa baris akar projek)",
            "description": "Sumber: MyLRMP Timeline v1.8 (MS Project .mpp) → MPXJ 16.12.1 → MSPDI XML → tasks_ms.csv. 11 baris kosong dibuang; baris akar projek (level 0) tidak disenaraikan.",
            "source": {"kind": "rows", "rows": tugasan},
            "types": {"hari": "number", "pautan": "number", "peratus": "number"},
        },
        "fasa": {
            "title": "Fasa (15: 7 fasa projek + 8 pembayaran)",
            "description": "Dikumpul daripada lajur WBS (aras 2). tempoh = (tamat − mula) ÷ 30.44 hari.",
            "source": {"kind": "rows", "rows": fasa},
            "types": {"tugasan": "number", "ringkasan": "number", "milestone": "number", "tempoh": "number"},
        },
        "jenis": {
            "title": "Jenis tugasan",
            "description": "Ringkasan 226 · Tugasan 381 · Milestone daun 23.",
            "source": {"kind": "rows", "rows": jenis},
            "types": {"bil": "number"},
        },
        "suku": {
            "title": "Permulaan tugasan daun mengikut suku",
            "description": "404 tugasan daun, 14 suku (2026 Q2 – 2029 Q3).",
            "source": {"kind": "rows", "rows": suku_data},
            "types": {"bil": "number"},
        },
        "milestone": {
            "title": "Milestone daun (23)",
            "description": "Milestone aras daun (Summary=0, Milestone=1). 14 milestone ringkasan tidak disenaraikan.",
            "source": {"kind": "rows", "rows": milestone},
        },
        "fakta": {
            "title": "Pemalar (kad KPI)",
            "description": "Dijumlah daripada data di atas; bukan ditulis tangan.",
            "source": {"kind": "rows", "rows": fakta},
            "types": {"nilai": "number"},
        },
        "penunjuk": {
            "title": "Penunjuk kawalan (cadangan)",
            "description": "Bacaan dari fail 15 Dis 2026; sasaran dicadangkan, belum dipersetujui.",
            "source": {"kind": "rows", "rows": penunjuk},
        },
    },
    "layout": [
        {"type": "header", "title": "MyLRMP Timeline v1.8 — jadual projek (Draf, belum ada baseline)",
         "subtitle": "**{jumlah}** tugasan (**{daun}** daun + 226 ringkasan) · **{ms}** milestone daun · **{fasa}** fasa · **{bulan}** bulan (2026-06-15 → 2029-09-28) · kemajuan direkod **{siap}**."},
        {"type": "filters", "items": [
            {"param": "fasa", "label": "Fasa", "input": "select", "options": {"source": "fasa", "field": "fasa"}},
            {"param": "jenis", "label": "Jenis", "input": "select", "options": {"source": "jenis", "field": "jenis"}},
        ]},
        {"type": "kpis", "items": [
            {"id": "jumlah", "label": "Jumlah tugasan", "source": "fakta", "field": "nilai", "where": {"id": "jumlah"}, "agg": "first", "format": "int", "note": "404 daun + 226 ringkasan"},
            {"id": "daun", "label": "Tugasan daun", "source": "fakta", "field": "nilai", "where": {"id": "daun"}, "agg": "first", "format": "int", "note": "381 tugasan + 23 milestone"},
            {"id": "ms", "label": "Milestone daun", "source": "fakta", "field": "nilai", "where": {"id": "ms"}, "agg": "first", "format": "int"},
            {"id": "fasa", "label": "Fasa", "source": "fakta", "field": "nilai", "where": {"id": "fasa"}, "agg": "first", "format": "int", "note": "7 projek + 8 pembayaran"},
            {"id": "bulan", "label": "Tempoh (bulan)", "source": "fakta", "field": "nilai", "where": {"id": "bulan"}, "agg": "first", "format": "number", "note": "860 hari bekerja; fail bernama «51 bulan»"},
            {"id": "siap", "label": "Kemajuan direkod", "source": "fakta", "field": "nilai", "where": {"id": "siap"}, "agg": "first", "format": "percent", "note": "0% — tiada kemajuan direkod dalam .mpp"},
        ]},
        {"type": "chart", "kind": "hbar", "title": "Tugasan daun mengikut fasa (bil.)", "note": "Fasa pembayaran: 1 tugasan setiap satu",
         "source": "fasa", "x": "fasa", "y": "tugasan", "sort": "-tugasan", "height": 420, "where": FILTER_W},
        {"type": "chart", "kind": "hbar", "title": "Permulaan tugasan daun mengikut suku", "note": "404 tugasan daun, 14 suku",
         "source": "suku", "x": "suku", "y": "bil", "sort": "suku", "height": 380},
        {"type": "chart", "kind": "donut", "title": "Jenis tugasan", "note": "630 tugasan", "source": "jenis", "x": "jenis", "y": "bil", "height": 300},
        {"type": "table", "title": "Fasa projek", "note": "Mula/tamat = julat sebenar anak-anak fasa", "source": "fasa", "key": "fasa",
         "search": True, "sort": "mula", "width": "full", "where": FILTER_W,
         "columns": [{"field": "fasa", "label": "Fasa"}, {"field": "mula", "label": "Mula", "format": "date"},
                     {"field": "tamat", "label": "Tamat", "format": "date"}, {"field": "tugasan", "label": "Daun", "format": "int", "align": "right"},
                     {"field": "ringkasan", "label": "Ringkasan", "format": "int", "align": "right"},
                     {"field": "milestone", "label": "Milestone", "format": "int", "align": "right"},
                     {"field": "tempoh", "label": "Bulan", "format": "number", "align": "right"}]},
        {"type": "table", "title": "Milestone daun (23)", "note": "Milestone aras daun; 14 milestone ringkasan tidak termasuk",
         "source": "milestone", "key": "id", "search": True, "sort": "mula", "width": "full", "where": FILTER_W,
         "columns": [{"field": "nama", "label": "Milestone"}, {"field": "fasa", "label": "Fasa"}, {"field": "mula", "label": "Tarikh", "format": "date"}]},
        {"type": "table", "title": "Senarai tugasan (630)", "note": "Tarikh MS Project; jenis: Tugasan / Milestone / Ringkasan",
         "source": "tugasan", "key": "id", "search": True, "sort": "mula", "maxHeight": 430, "width": "full", "where": FILTER_WJ,
         "columns": [{"field": "wbs", "label": "WBS"}, {"field": "nama", "label": "Tugasan"}, {"field": "fasa", "label": "Fasa"},
                     {"field": "jenis", "label": "Jenis"}, {"field": "mula", "label": "Mula", "format": "date"},
                     {"field": "tamat", "label": "Tamat", "format": "date"}, {"field": "hari", "label": "Hari", "format": "number", "align": "right"},
                     {"field": "pautan", "label": "Pautan", "format": "int", "align": "right"}]},
        {"type": "table", "title": "Penunjuk kawalan (cadangan)", "note": "Bacaan dari fail 15 Dis 2026; sasaran belum dipersetujui",
         "source": "penunjuk", "key": "penunjuk", "width": "full",
         "columns": [{"field": "penunjuk", "label": "Penunjuk"}, {"field": "formula", "label": "Formula"},
                     {"field": "bacaan", "label": "Bacaan"}, {"field": "sasaran", "label": "Sasaran (cadangan)"},
                     {"field": "kekerapan", "label": "Kekerapan"}]},
        {"type": "text", "text": (
            "**Apa ini**: MyLRMP Timeline v1.8 (fail .mpp, penulis metadata «Ahmad kussairi», dicipta 14 Jun 2026) — jadual "
            "penyampaian projek 2026-06-15 → 2029-09-28. Ditukar dengan **MPXJ 16.12.1** → MSPDI XML → skrip "
            "`build_schedule.py` → `schedule.json` (format projplanner) dan `validate-schedule.py` → `validate.json`.\n\n"
            "**Struktur**: 630 tugasan (selepas 11 baris kosong dibuang dan baris akar projek dikeluarkan): 404 daun "
            "(381 tugasan + 23 milestone daun), 226 ringkasan, 15 fasa (7 projek + 8 pembayaran), 361 pautan FS. "
            "Kalendar: Isnin–Jumaat, tiada cuti didaftarkan. Pecahan utama: Pengurusan Projek, Fasa Analisis & Rekabentuk "
            "+ Prototaip, PEMBANGUNAN SISTEM (Fasa 1 2026-10-09 → 2027-07-14; Fasa 2 2027-07-15 → 2028-09-08), Pembekalan "
            "SQL Server, Migrasi & Integrasi, Pelaksanaan/Latihan, Tempoh Jaminan (→ 2029-08-08), dan 8 milestone Pembayaran (→ 2029-09-28).\n\n"
            "**Pengesahan**: `validate-schedule.py` — **0 ralat, 0 amaran** (404 daun). Dua pelarasan ditafsir dalam "
            "`schedule.json`: 11 pautan FS ke milestone yang bertarikh sama dengan siap pendahulu ditukar ke FF (semantik "
            "projplanner), dan 9 pautan yang menunjuk pendahulu ringkasan digugurkan. **Laluan kritikal peringkat daun "
            "TIDAK boleh dipercayai**: hanya 199/404 daun berpaun dan 171/361 pautan melibatkan tugas ringkasan "
            "(142 ringkasan→ringkasan), jadi CPM hanya memulangkan 1 tugasan kritikal — jadual ini bergantung pada pautan "
            "peringkat ringkasan gaya MS Project.\n\n"
            "**Isu data (jujur)**: (1) semua 630 tugasan 0% siap — fail tidak merekod kemajuan; (2) 80 tugasan daun tamat "
            "sebelum 15 Dis 2026 tetapi 0% — jadual belum dikemas kini dengan kemajuan sebenar; (3) nama fail «51 bulan» "
            "tetapi tarikh mula→tamat 39.5 bulan (860 hari bekerja) — perlu konfirmasi pemilik sama ada 51 bulan termasuk "
            "apa; (4) 3 tugasan ditanda Critical oleh MS Project, 2 oleh pengiraan semula.\n\n"
            "**Status senjata**: **Draf — belum ada baseline** (tiada baseline pernah dikeluarkan). Selepas pemilik "
            "mengesahkan tarikh dan skop, simpan sebagai Baseline v1 (tarikh baseline 2026-12-16) dan mula catat "
            "kemajuan mingguan pada penunjuk di atas."
        )},
    ],
}
(WORK / "dashboard.json").write_text(json.dumps(dash, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

print("rows:", {k: len(v) for k, v in [("tugasan", tugasan), ("fasa", fasa), ("jenis", jenis), ("suku", suku_data), ("milestone", milestone), ("fakta", fakta), ("penunjuk", penunjuk)]})
print("terms:", dict(tugasan=len(tugasan), leaf=len(leaf), summary=len(summary), milestones=len(miles)))
print("dash bytes:", (WORK / "dashboard.json").stat().st_size)
