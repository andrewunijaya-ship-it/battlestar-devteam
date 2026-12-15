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
STATUS_ZH = {"aktif": "已建 (aktif)", "separa": "部分 (separa)", "dalam-pembangunan": "未开始 (dalam pembangunan)"}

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
                "status": STATUS_ZH.get(s["status"], s["status"]),
                "catatan": (s["catatan"] or "").strip(),
            })
kerja_rows.sort(key=lambda r: (r["modul"], r["submodul"]))

# ── status totals ────────────────────────────────────────────────────────────────────────
tot = sum(r["submodul"] for r in modul_rows)
aktif_t = sum(r["aktif"] for r in modul_rows)
separa_t = sum(r["separa"] for r in modul_rows)
belum_t = sum(r["belum"] for r in modul_rows)
status_rows = [
    {"status": "已建 (aktif)", "bil": aktif_t},
    {"status": "部分 (separa)", "bil": separa_t},
    {"status": "未开始", "bil": belum_t},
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
    {"id": "submodul", "label": "子模块总数", "nilai": tot},
    {"id": "aktif", "label": "已建子模块", "nilai": aktif_t},
    {"id": "separa", "label": "部分完成", "nilai": separa_t},
    {"id": "belum", "label": "未开始", "nilai": belum_t},
    {"id": "peratus", "label": "开发进度", "nilai": round(aktif_t / tot, 4)},
    {"id": "proses", "label": "SRS 流程", "nilai": proses_t},
    {"id": "langkah", "label": "SRS 步骤", "nilai": langkah_t},
    {"id": "terbuka", "label": "DOA 待答问题", "nilai": terbuka_t},
    {"id": "diputuskan", "label": "已决定问题", "nilai": diputuskan_t},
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
    "title": "MyLRMP 模块开发进度 · 快照 2026-12-15",
    "params": {"fasa": "", "modul": ""},
    "datasets": {
        "modul": {
            "title": "模块进度（13 个注册表分组 → 11 个 SRS 模块）",
            "description": "来源 config/mylrmp-modules.php（子模块状态：17 Okt 2026 审计）；RACUN 拆成 3 组：Pendaftaran / Label / Teknikal。",
            "source": {"kind": "rows", "rows": modul_rows},
            "types": {"submodul": "number", "aktif": "number", "separa": "number", "belum": "number", "progress": "number"},
        },
        "kerja": {
            "title": "还没做完的子模块（28 separa + 1 dalam pembangunan）",
            "description": "来源 config/mylrmp-modules.php 的 catatan 字段（原型真实状态）。",
            "source": {"kind": "rows", "rows": kerja_rows},
        },
        "status": {
            "title": "子模块状态合计",
            "description": "从 modul 汇总：95 个子模块。",
            "source": {"kind": "rows", "rows": status_rows},
            "types": {"bil": "number"},
        },
        "soalan": {
            "title": "DOA 问题（按 SRS 模块）",
            "description": "来源 docs/data/srs-v2/soalan.json，707 题：496 待答 / 211 已定。",
            "source": {"kind": "rows", "rows": soalan_rows},
            "types": {"terbuka": "number", "diputuskan": "number", "jumlah": "number"},
        },
        "fakta": {
            "title": "常数（KPI 卡）",
            "description": "从上述 data 汇总，不手写。",
            "source": {"kind": "rows", "rows": fakta_rows},
            "types": {"nilai": "number"},
        },
    },
    "layout": [
        {"type": "header", "title": "MyLRMP 开发进度（快照 2026-12-15）",
         "subtitle": "**{aktif}** / 95 个子模块已建，进度 **{peratus}**；**{separa}** 个子模块部分完成、**{belum}** 个未开始；DOA 仍有 **{terbuka}** 个问题待答。"},
        {"type": "filters", "items": [
            {"param": "fasa", "label": "阶段", "input": "select", "options": {"source": "modul", "field": "fasa"}},
            {"param": "modul", "label": "模块", "input": "select", "options": {"source": "modul", "field": "modul"}},
        ]},
        {"type": "kpis", "items": [
            {"id": "aktif", "label": "已建子模块 (aktif)", "source": "fakta", "field": "nilai", "where": {"id": "aktif"}, "agg": "first", "format": "int", "note": "共 95 个子模块"},
            {"id": "peratus", "label": "开发进度", "source": "fakta", "field": "nilai", "where": {"id": "peratus"}, "agg": "first", "format": "percent", "note": "已建 ÷ 95"},
            {"id": "separa", "label": "部分完成 (separa)", "source": "fakta", "field": "nilai", "where": {"id": "separa"}, "agg": "first", "format": "int"},
            {"id": "belum", "label": "未开始 (dalam pembangunan)", "source": "fakta", "field": "nilai", "where": {"id": "belum"}, "agg": "first", "format": "int"},
            {"id": "terbuka", "label": "DOA 待答问题", "source": "fakta", "field": "nilai", "where": {"id": "terbuka"}, "agg": "first", "format": "int", "note": "另有 211 已定"},
            {"id": "diputuskan", "label": "已决定问题", "source": "fakta", "field": "nilai", "where": {"id": "diputuskan"}, "agg": "first", "format": "int"},
        ]},
        {"type": "chart", "kind": "hbar", "title": "各模块子模块状态（个）", "note": "每模块一列，三段：已建 / 部分 / 未开始",
         "source": "modul", "x": "modul", "y": ["aktif", "separa", "belum"], "sort": "-aktif",
         "height": 380, "where": {"fasa": "{fasa}", "modul": "{modul}"}},
        {"type": "chart", "kind": "donut", "title": "子模块状态占比", "note": "95 个子模块", "source": "status", "x": "status", "y": "bil"},
        {"type": "chart", "kind": "hbar", "title": "DOA 待答问题（按模块）", "note": "共 496 题待答", "source": "soalan", "x": "modul", "y": "terbuka", "sort": "-terbuka", "height": 380},
        {"type": "table", "title": "模块进度表", "note": "来源 config/mylrmp-modules.php；进度 = 已建 ÷ 子模块", "source": "modul", "key": "id",
         "search": True, "sort": "-submodul", "width": "full", "where": {"fasa": "{fasa}", "modul": "{modul}"},
         "columns": [
             {"field": "modul", "label": "模块"}, {"field": "nama", "label": "名称"}, {"field": "fasa", "label": "阶段"},
             {"field": "sistem", "label": "系统"}, {"field": "submodul", "label": "子模块", "format": "int", "align": "right"},
             {"field": "aktif", "label": "已建", "format": "int", "align": "right"},
             {"field": "separa", "label": "部分", "format": "int", "align": "right"},
             {"field": "belum", "label": "未开始", "format": "int", "align": "right"},
             {"field": "progress", "label": "进度", "format": "percent", "bar": True},
         ]},
        {"type": "table", "title": "还没做完的子模块（29 项：28 separa + 1 dalam pembangunan）", "note": "catatan = 缺什么（来自注册表审计）",
         "source": "kerja", "key": "id", "search": True, "sort": "modul", "maxHeight": 430, "width": "full",
         "where": {"modul": "{modul}", "fasa": "{fasa}"},
         "columns": [{"field": "modul", "label": "模块"}, {"field": "submodul", "label": "子模块"}, {"field": "status", "label": "状态"}, {"field": "catatan", "label": "缺什么"}]},
        {"type": "table", "title": "DOA 问题（按模块）", "note": "来源 docs/data/srs-v2/soalan.json，15 Dis 2026", "source": "soalan", "key": "modul",
         "search": True, "sort": "-terbuka", "width": "full",
         "columns": [{"field": "modul", "label": "模块"}, {"field": "terbuka", "label": "待答", "format": "int", "bar": True, "align": "right"},
                     {"field": "diputuskan", "label": "已定", "format": "int", "align": "right"}, {"field": "jumlah", "label": "总数", "format": "int", "align": "right"}]},
        {"type": "text", "text": (
            "**还没做完的是什么**：95 个子模块里 66 个已建（69.5%），28 个部分完成，1 个未开始（i-SERVICES · myRepositori，SRS 还没有流程描述）。"
            "剩余最多的是 i-SERVICES（15 个子模块里 9 个部分 + 1 个未开始）、e-LESEN（4 个部分）、e-IMPORT（3 个部分）、e-IKLAN（2 个）、i-MONITORING（2 个）、i-SURVEILLANCE（2 个）、BAJA（3 个）、RACUN（e-Perawis、e-MRL）、ADMIN（Konfigurasi：tempoh proses dan kadar fi 未完整，即 T6 的 09-05 / 09-08）。\n\n"
            "**e-LESEN 与 e-IMPORT**：按 K-1016 / K-1190，两个模块跑在 e-Lesen LRMP（门户里是外链，16 个子模块标了 elesen），所以它们的状态要连同 e-Lesen 一起看。\n\n"
            "**本任务（ADMIN T1–T7）还欠**：T6 的 09-04 通知模板 / 09-05 处理期限 / 09-08 费率表等 Syafiq 的数据模型；T1 Alat projek 的 Super Admin 过滤；T3 模块页的待处理申请块；T4「标记完成」与 2 个标题；T5 的 (i) 帮助与 S-135 的 Sorok/Padam 决定。\n\n"
            "**口径**：无 baseline（未发布过 baseline），本表是 2026-12-15 快照：模块状态取自 config/mylrmp-modules.php 的 17 Okt 2026 审计字段，DOA 问题取自 soalan.json（15 Dis 2026），SRS 流程/步骤取自 resources/data/srs-proses.json（55 流程 / 370 步）。"
        )},
    ],
}
(WORK / "dashboard.json").write_text(json.dumps(dash, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

print("rows: modul", len(modul_rows), "kerja", len(kerja_rows), "soalan", len(soalan_rows), "status", len(status_rows), "fakta", len(fakta_rows))
print("totals:", tot, aktif_t, separa_t, belum_t, "| questions:", terbuka_t, diputuskan_t, "| proses/steps:", proses_t, langkah_t)
print("unfinished per module:", {k: len(v) for k, v in by_module_unfinished.items()})
print("dashboard.json bytes:", (WORK / "dashboard.json").stat().st_size)
