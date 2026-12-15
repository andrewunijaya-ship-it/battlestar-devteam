#!/usr/bin/env python3
"""Rebuilds lrmp-ui-tiga/index.html from branches.json (the sidebar captured from each branch)."""
import html
import json
from pathlib import Path
from PIL import Image

OUT = Path(r"C:\Users\Admin\work\lrmp-ui-tiga")
GH = "https://github.com/developer-unijaya/mylrmp2/tree/"
data = json.loads((OUT / "branches.json").read_text(encoding="utf-8"))

# png -> webp (quality 78, same as the other exports)
for k in ("a", "b", "c", "m"):
    for suf in ("-1440", "-390"):
        f = OUT / f"{k}{suf}.png"
        if f.exists():
            Image.open(f).convert("RGB").save(OUT / f"{k}{suf}.webp", "WEBP", quality=78, method=4)

DESC = {
    "a": ("Pilihan A — empat kumpulan tugas",
          "Rekod (Syarikat, Produk, Laporan) tidak lagi dalam menu ADMIN; dipautkan dari modul Pendaftaran Racun "
          "(kumpulan Rekod). Alat projek dan pautan akaun keluar dari sisi."),
    "b": ("Pilihan B — empat kumpulan + Rekod (cadangan)",
          "Semua yang pentadbir guna kekal; rekod dikumpul dalam kumpulan Rekod; alat projek dan pautan akaun keluar dari sisi."),
    "c": ("Pilihan C — enam tugas harian + «Lagi (cari)»",
          "Hanya enam tugas di depan; Zon, Rekod, Integrasi dan Pengumuman dilipat di bawah «Lagi (cari)»."),
    "m": ("Pilihan «Mega + stepper» — mega menu bar atas + stepper + lencana Peta Aliran",
          "Butang «Menu» di bar atas membuka panel «Semua menu» (12 lajur modul); stepper 5 langkah di setiap skrin ADMIN; "
          "lencana warna lorong «Siapa buat» + nombor langkah + rujukan P1·2 pada pautan yang ditempatkan Peta Aliran; "
          "«P.Pemuka» + «Notifikasi» sebaris dengan lencana merah bilangan belum baca."),
}

cards = []
for key in ("a", "b", "c", "m"):
    v = data[key]
    branch = v["branch"]
    title, desc = DESC[key]
    labels = [i["label"] for i in v["items"]]
    kumpulan = [k.title() for k in v["kumpulan"]]
    n_kerja = len([x for x in labels if x != "Ringkasan"])
    chips = "".join(f"<li>{html.escape(x)}</li>" for x in labels)
    caps = "".join(f"<span class=\"cap\">{html.escape(k)}</span>" for k in kumpulan)
    extra = ""
    if key == "m":
        extra = ('<figure><img src="m-menu-1440.webp" alt="Mega menu Semua menu"></figure>')
    cards.append(f"""
  <section class="v" id="v-{key}">
    <h2>{html.escape(title)}</h2>
    <p class="meta">{n_kerja} item + Ringkasan · {len(kumpulan)} kumpulan · cabang <code>{html.escape(branch)}</code></p>
    <p class="branch"><a href="{GH}{branch}" target="_blank" rel="noopener">{GH}{branch}</a></p>
    <p>{html.escape(desc)}</p>
    <p class="caps">{caps}</p>
    <ol class="items">{chips}</ol>
    <figure><img src="{key}-1440.png" alt="Varian {key.upper()} 1440px (1440)"></figure>
    <figure class="m"><img src="{key}-390.png" alt="Varian {key.upper()} 390px"></figure>
    {extra}
  </section>""".replace(".png\"", ".webp\""))

page = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Empat bentuk menu ADMIN — MyLRMP (T1)</title>
<style>
  :root {{ --ink:#12213a; --mut:#5b6b84; --line:#dde3ee; --bg:#f6f8fc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif; color:var(--ink); background:var(--bg); }}
  header {{ background:#14205a; color:#fff; padding:22px 28px; }}
  header h1 {{ margin:0 0 4px; font-size:20px; }}
  header p {{ margin:0; opacity:.8; font-size:13.5px; }}
  main {{ padding:22px 28px 40px; max-width:1200px; margin:0 auto; }}
  .v {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:20px 22px; margin:0 0 22px; }}
  .v h2 {{ margin:0 0 2px; font-size:18px; }}
  .v .meta {{ margin:0 0 4px; color:var(--mut); font-size:13px; }}
  .v .branch {{ margin:0 0 8px; font-size:12.5px; }}
  .v .branch a {{ color:#3730a3; word-break:break-all; }}
  .caps {{ margin:6px 0 4px; }}
  .cap {{ display:inline-block; margin:0 5px 5px 0; padding:1px 7px; border-radius:4px; background:#eef1f8; color:var(--mut); font-size:11.5px; font-weight:700; letter-spacing:.04em; text-transform:uppercase; }}
  .items {{ display:flex; flex-wrap:wrap; gap:6px; padding:0; margin:8px 0 14px; list-style:none; }}
  .items li {{ border:1px solid var(--line); border-radius:999px; padding:3px 10px; font-size:12.5px; background:#f8fafc; }}
  figure {{ margin:0 0 12px; }}
  figure img {{ width:100%; height:auto; border:1px solid var(--line); border-radius:8px; display:block; }}
  figure.m {{ max-width:260px; }}
  .note {{ color:var(--mut); font-size:13px; }}
  code {{ font:12.5px ui-monospace,Consolas,monospace; background:#eef1f8; border-radius:4px; padding:1px 5px; }}
</style>
</head>
<body>
<header>
  <h1>Empat bentuk menu Pentadbiran Sistem (T1)</h1>
  <p>MyLRMP · dilaraskan 15 Disember 2026 daripada sisi sebenar setiap cabang (branches.json) · tukar varian pada demo: TUKAR-UI.cmd a | b | c | m</p>
</header>
<main>
  <p class="note">Kandungan setiap kad (kapsyen kumpulan, senarai item dan tangkapan layar 1440/390) diambil terus daripada
  menu sisi cabang masing-masing pada 15 Dis 2026 — bukan disalin dengan tangan. Semua cabang berasaskan
  <code>andrew_dev</code> @ <code>b22324af</code> di repositori <code>developer-unijaya/mylrmp2</code>.</p>
  {''.join(cards)}
</main>
</body>
</html>"""
(OUT / "index.html").write_text(page, encoding="utf-8", newline="\n")
print("page KB:", round(len(page.encode("utf-8")) / 1024))
for k in ("a", "b", "c", "m"):
    v = data[k]
    print(k, v["branch"], v["jumlah"], "rows,", v["kumpulanBil"], "captions")
