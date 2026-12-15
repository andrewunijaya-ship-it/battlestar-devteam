#!/usr/bin/env python3
"""MyLRMP module progress dashboard dataset builder (snapshot 15 Dec 2026).

Reads:
  mods.json   - config('mylrmp-modules.modules') dumped via tinker (submodule statuses, 17 Oct 2026 audit)
  soalan.json - docs/data/srs-v2/soalan.json (open/decided DOA questions)
  srs-proses.json - resources/data/srs-proses.json (spec processes/steps per module)
Writes: modul.csv, kerja.csv, soalan.csv, status.csv, fakta.csv, dashboard.json
"""
import csv
import json
from pathlib import Path

WORK = Path(r"C:\Users\Admin\work\lrmp-progress")
REPO = Path(r"C:\Users\Admin\work\mylrmp2")
SCRATCH = Path(r"C:\Users\Admin\AppData\Local\hermes\cache\scratch")
WORK.mkdir(exist_ok=True)

mods = json.loads((SCRATCH / "mods.json").read_text(encoding="utf-8"))
soalan = json.loads((REPO / "docs/data/srs-v2/soalan.json").read_text(encoding="utf-8"))["soalan"]
proses = json.loads((REPO / "resources/data/srs-proses.json").read_text(encoding="utf-8"))

SRS_CODE = {
    "ecert": "RACUN", "elabel": "RACUN", "etech": "RACUN", "elab": "eLAB", "admin": "ADMIN",
    "eiklan": "eIKLAN", "eimport": "eIMPORT", "elesen": "eLESEN", "pemantauan": "iMONITORING",
    "imonitoring": "iSURVEILLANCE", "baja": "BAJA", "iservices": "iSERVICES", "mobile": "MOBILE",
}
LABEL = {
    "ecert": "RACUN · Pendaftaran", "elabel": "RACUN · Label", "etech": "RACUN · Teknikal",
    "elab": "e-LAB", "admin": "ADMIN", "eiklan": "e-IKLAN", "eimport": "e-IMPORT", "elesen": "e-LESEN",
    "pemantauan": "i-MONITORING", "imonitoring": "i-SURVEILLANCE", "baja": "BAJA",
    "iservices": "i-SERVICES", "mobile": "MOBILE",
}
STATUS_MS = {"aktif": "Aktif (aktif)", "separa": "Sebahagian (separa)", "dalam-pembangunan": "Belum (dalam pembangunan)"}

# ── modul (13 registry groups) ───────────────────────────────────────────────────────────
modul_rows = []
for m in mods:
    subs = m["submodules"]
    n = len(subs)
    aktif = sum(1 for s in subs if s["status"] == "aktif")
    separa = sum(1 for s in subs if s["status"] == "separa")
    belum = sum(1 for s in subs if s["status"] not in ("aktif", "separa"))
    modul_rows.append({
        "id": m["key"], "modul": LABEL[m["key"]], "kod": m["code"], "nama": m["name"],
        "fasa": f"Fasa {m['phase']}", "sistem": "e-Lesen LRMP" if m["key"] in ("elesen", "eimport") else "myLRMP",
        "submodul": n, "aktif": aktif, "separa": separa, "belum": belum,
        "progress": round(aktif / n, 3) if n else 0,
    })

# ── kerja (separa + belum) ───────────────────────────────────────────────────────────────
kerja_rows = []
for m in mods:
    for s in m["submodules"]:
        if s["status"] != "aktif":
            kerja_rows.append({
                "id": f"{m['key']}::{s['code']}",
                "modul": LABEL[m["key"]], "kod": m["code"], "fasa": f"Fasa {m['phase']}",
                "submodul": s["code"], "nama": (s["name"] or "").strip(),
                "status": STATUS_MS.get(s["status"], s["status"]),
                "catatan": (s["catatan"] or "").strip(),
            })
kerja_rows.sort(key=lambda r: (r["modul"], r["submodul"]))

# ── status totals ────────────────────────────────────────────────────────────────────────
tot = sum(r["submodul"] for r in modul_rows)
aktif_t = sum(r["aktif"] for r in modul_rows)
separa_t = sum(r["separa"] for r in modul_rows)
belum_t = sum(r["belum"] for r in modul_rows)
status_rows = [
    {"status": "Aktif", "bil": aktif_t},
    {"status": "Separa", "bil": separa_t},
    {"status": "Belum", "bil": belum_t},
]

# ── soalan per SRS module ────────────────────────────────────────────────────────────────
SRS_LABEL = {"RACUN": "RACUN", "eIMPORT": "e-IMPORT", "eLAB": "e-LAB", "eIKLAN": "e-IKLAN",
             "iMONITORING": "i-MONITORING", "eLESEN": "e-LESEN", "iSURVEILLANCE": "i-SURVEILLANCE",
             "BAJA": "BAJA", "ADMIN": "ADMIN", "iSERVICES": "i-SERVICES", "MOBILE": "MOBILE", "UMUM": "UMUM"}
agg = {}
for q in soalan:
    a = agg.setdefault(q["modul"], {"terbuka": 0, "diputuskan": 0})
    a["terbuka" if q["status"] == "terbuka" else "diputuskan"] += 1
soalan_rows = [{"modul": SRS_LABEL.get(k, k), "terbuka": v["terbuka"], "diputuskan": v["diputuskan"],
                "jumlah": v["terbuka"] + v["diputuskan"]} for k, v in agg.items()]
soalan_rows.sort(key=lambda r: -r["terbuka"])
terbuka_t = sum(r["terbuka"] for r in soalan_rows)
diputuskan_t = sum(r["diputuskan"] for r in soalan_rows)

# ── spec totals ──────────────────────────────────────────────────────────────────────────
proses_t = sum(len(m["proses"]) for m in proses["modul"])
langkah_t = sum(len(p["langkah"]) for m in proses["modul"] for p in m["proses"])

fakta_rows = [
    {"id": "submodul", "label": "Jumlah submodul", "nilai": tot},
    {"id": "aktif", "label": "Submodul siap", "nilai": aktif_t},
    {"id": "separa", "label": "Sebahagian", "nilai": separa_t},
    {"id": "belum", "label": "Belum bermula", "nilai": belum_t},
    {"id": "peratus", "label": "Kemajuan pembangunan", "nilai": round(aktif_t / tot, 4)},
    {"id": "proses", "label": "Proses SRS", "nilai": proses_t},
    {"id": "langkah", "label": "Langkah SRS", "nilai": langkah_t},
    {"id": "terbuka", "label": "Soalan DOA menunggu", "nilai": terbuka_t},
    {"id": "diputuskan", "label": "Soalan diputuskan", "nilai": diputuskan_t},
]

# ── CSVs ─────────────────────────────────────────────────────────────────────────────────
for name, rows in [("modul", modul_rows), ("kerja", kerja_rows), ("soalan", soalan_rows),
                   ("status", status_rows), ("fakta", fakta_rows)]:
    with open(WORK / f"{name}.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

# ── dashboard.json ───────────────────────────────────────────────────────────────────────
by_module_unfinished = {}
for r in kerja_rows:
    by_module_unfinished.setdefault(r["modul"], []).append(r["submodul"])

dash = {
    "title": "Kemajuan Pembangunan Modul myLRMP · Snapshot 2026-12-15",
    "params": {"fasa": "", "modul": ""},
    "datasets": {
        "modul": {
            "title": "Kemajuan modul (13 kumpulan registri → 11 modul SRS)",
            "description": "Sumber config/mylrmp-modules.php (status submodul: audit 17 Okt 2026); RACUN dipecah kepada 3 kumpulan: Pendaftaran / Label / Teknikal.",
            "source": {"kind": "rows", "rows": modul_rows},
            "types": {"submodul": "number", "aktif": "number", "separa": "number", "belum": "number", "progress": "number"},
        },
        "kerja": {
            "title": "Submodul belum siap (28 separa + 1 dalam pembangunan)",
            "description": "Sumber medan catatan config/mylrmp-modules.php (keadaan sebenar prototaip).",
            "source": {"kind": "rows", "rows": kerja_rows},
        },
        "status": {
            "title": "Jumlah status submodul",
            "description": "Dijumlah daripada modul: 95 submodul.",
            "source": {"kind": "rows", "rows": status_rows},
            "types": {"bil": "number"},
        },
        "soalan": {
            "title": "Soalan DOA (mengikut modul SRS)",
            "description": "Sumber docs/data/srs-v2/soalan.json, 707 soalan: 496 menunggu / 211 diputuskan.",
            "source": {"kind": "rows", "rows": soalan_rows},
            "types": {"terbuka": "number", "diputuskan": "number", "jumlah": "number"},
        },
        "fakta": {
            "title": "Pemalar (kad KPI)",
            "description": "Dijumlah daripada data di atas, tidak ditulis tangan.",
            "source": {"kind": "rows", "rows": fakta_rows},
            "types": {"nilai": "number"},
        },
    },
    "layout": [
        {"type": "header", "title": "Kemajuan Pembangunan Modul myLRMP (snapshot 2026-12-15)",
         "subtitle": "**{aktif}** / 95 submodul sudah dibina, kemajuan **{peratus}**; **{separa}** submodul sebahagian dan **{belum}** belum bermula; DOA masih ada **{terbuka}** soalan menunggu jawapan."},
        {"type": "filters", "items": [
            {"param": "fasa", "label": "Fasa", "input": "select", "options": {"source": "modul", "field": "fasa"}},
            {"param": "modul", "label": "Modul", "input": "select", "options": {"source": "modul", "field": "modul"}},
        ]},
        {"type": "kpis", "items": [
            {"id": "aktif", "label": "Submodul siap (aktif)", "source": "fakta", "field": "nilai", "where": {"id": "aktif"}, "agg": "first", "format": "int", "note": "daripada 95 submodul"},
            {"id": "peratus", "label": "Kemajuan pembangunan", "source": "fakta", "field": "nilai", "where": {"id": "peratus"}, "agg": "first", "format": "percent", "note": "Siap ÷ 95"},
            {"id": "separa", "label": "Sebahagian (separa)", "source": "fakta", "field": "nilai", "where": {"id": "separa"}, "agg": "first", "format": "int"},
            {"id": "belum", "label": "Belum bermula (dalam pembangunan)", "source": "fakta", "field": "nilai", "where": {"id": "belum"}, "agg": "first", "format": "int"},
            {"id": "terbuka", "label": "Soalan DOA menunggu jawapan", "source": "fakta", "field": "nilai", "where": {"id": "terbuka"}, "agg": "first", "format": "int", "note": "211 lagi sudah diputuskan"},
            {"id": "diputuskan", "label": "Soalan diputuskan", "source": "fakta", "field": "nilai", "where": {"id": "diputuskan"}, "agg": "first", "format": "int"},
        ]},
        {"type": "chart", "kind": "hbar", "title": "Status submodul setiap modul (bil.)", "note": "Setiap modul satu bar: siap / sebahagian / belum",
         "source": "modul", "x": "modul", "y": ["aktif", "separa", "belum"], "sort": "-aktif",
         "height": 380, "where": {"fasa": "{fasa}", "modul": "{modul}"}},
        {"type": "chart", "kind": "donut", "title": "Bahagian status submodul", "note": "95 submodul", "source": "status", "x": "status", "y": "bil", "height": 320},
        {"type": "chart", "kind": "hbar", "title": "Soalan DOA menunggu jawapan (mengikut modul)", "note": "496 soalan menunggu", "source": "soalan", "x": "modul", "y": "terbuka", "sort": "-terbuka", "height": 380},
        {"type": "table", "title": "Jadual kemajuan modul", "note": "Sumber config/mylrmp-modules.php; kemajuan = siap ÷ submodul", "source": "modul", "key": "id",
         "search": True, "sort": "-submodul", "width": "full", "where": {"fasa": "{fasa}", "modul": "{modul}"},
         "columns": [
             {"field": "modul", "label": "Modul"}, {"field": "nama", "label": "Nama"}, {"field": "fasa", "label": "Fasa"},
             {"field": "sistem", "label": "Sistem"}, {"field": "submodul", "label": "Submodul", "format": "int", "align": "right"},
             {"field": "aktif", "label": "Siap", "format": "int", "align": "right"},
             {"field": "separa", "label": "Sebahagian", "format": "int", "align": "right"},
             {"field": "belum", "label": "Belum", "format": "int", "align": "right"},
             {"field": "progress", "label": "Kemajuan", "format": "percent", "bar": True},
         ]},
        {"type": "table", "title": "Submodul belum siap (29: 28 sebahagian + 1 dalam pembangunan)", "note": "catatan = apa yang belum ada (audit registri)",
         "source": "kerja", "key": "id", "search": True, "sort": "modul", "maxHeight": 430, "width": "full",
         "where": {"modul": "{modul}", "fasa": "{fasa}"},
         "columns": [{"field": "modul", "label": "Modul"}, {"field": "submodul", "label": "Submodul"}, {"field": "status", "label": "Status"}, {"field": "catatan", "label": "Apa yang belum ada"}]},
        {"type": "table", "title": "Soalan DOA (mengikut modul)", "note": "Sumber docs/data/srs-v2/soalan.json, 15 Dis 2026", "source": "soalan", "key": "modul",
         "search": True, "sort": "-terbuka", "width": "full",
         "columns": [{"field": "modul", "label": "Modul"}, {"field": "terbuka", "label": "Menunggu", "format": "int", "bar": True, "align": "right"},
                     {"field": "diputuskan", "label": "Diputuskan", "format": "int", "align": "right"}, {"field": "jumlah", "label": "Jumlah", "format": "int", "align": "right"}]},
        {"type": "text", "text": (
            "**Apa yang belum siap**: daripada 95 submodul, 66 sudah dibina (69.5%), 28 sebahagian dan 1 belum bermula "
            "(i-SERVICES · myRepositori — SRS belum menerangkan prosesnya). Baki terbanyak: i-SERVICES (9 sebahagian + 1 belum "
            "daripada 15), e-LESEN (4 sebahagian), e-IMPORT (3), BAJA (3), e-IKLAN (2), i-MONITORING (2), i-SURVEILLANCE (2), "
            "RACUN (e-Perawis, e-MRL) dan ADMIN (Konfigurasi: tempoh proses dan kadar fi belum lengkap — iaitu T6 09-05 / 09-08).\n\n"
            "**e-LESEN dan e-IMPORT**: menurut K-1016 / K-1190, kedua-dua modul berjalan dalam e-Lesen LRMP (pautan luar di portal, "
            "16 submodul bertanda elesen), jadi statusnya perlu dilihat bersama e-Lesen.\n\n"
            "**Tugasan ADMIN (T1–T7) masih kurang**: T6 09-04 templat notifikasi / 09-05 tempoh proses / 09-08 kadar fi menunggu "
            "model data Syafiq; tapisan Super Admin untuk T1 Alat projek; blok permohonan menunggu di halaman modul (T3); "
            "«tandakan selesai» dan 2 tajuk (T4); teks bantuan (i) dan keputusan S-135 Sorok/Padam (T5).\n\n"
            "**Asas angka**: tiada baseline (belum pernah dikeluarkan); ini snapshot 2026-12-15: status modul daripada medan audit "
            "config/mylrmp-modules.php (17 Okt 2026), soalan DOA daripada soalan.json (15 Dis 2026), proses/langkah SRS daripada "
            "resources/data/srs-proses.json (55 proses / 370 langkah)."
        )},
    ],
}
(WORK / "dashboard.json").write_text(json.dumps(dash, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

print("rows: modul", len(modul_rows), "kerja", len(kerja_rows), "soalan", len(soalan_rows), "status", len(status_rows), "fakta", len(fakta_rows))
print("totals:", tot, aktif_t, separa_t, belum_t, "| questions:", terbuka_t, diputuskan_t, "| proses/steps:", proses_t, langkah_t)
print("unfinished per module:", {k: len(v) for k, v in by_module_unfinished.items()})
print("dashboard.json bytes:", (WORK / "dashboard.json").stat().st_size)
