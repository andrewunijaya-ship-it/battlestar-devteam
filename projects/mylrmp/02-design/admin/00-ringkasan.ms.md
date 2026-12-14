# ADMIN — ringkasan pakej semakan

Tarikh: 2026-12-14 · barisan penghantaran `andrew_dev`; cawangan tugasan `andrew/admin-t1-menu`
Asas: `.claude/skills/mylrmp-ba` (peraturan wajib) + `docs/pembangun/` + `CLAUDE.md`

## Keputusan yang sudah diambil

- **T1: B1** — empat kumpulan tugas + kumpulan Rekod (18 item, 7 kumpulan). Kumpulan «Lagi» (pilihan C) **tidak** digunakan.
- **T2** — jadual nama dilaksanakan: Pengguna, Hak Akses, Tetapan Sistem, Log Audit, Integrasi Sistem, Pustaka Sistem.
- **Kad halaman** — dikelompokkan di bawah kapsyen yang sama dengan sidebar.
- **T6: pilihan A** — ketiga-tiga skrin (09-05 tempoh proses, 09-08 kadar fi, 09-04 templat pemberitahuan); bergantung pada model Syafiq sebelum 20 Dis.

## Fail dalam pakej

| Fail | Isi |
|---|---|
| `menu-options.html` | Tiga pilihan menu asal (A/B/C) — untuk rekod arah |
| `demos/index.html` | Empat demo boleh dijalankan (A, B1, B2, C) dengan tangkap layar 1440/390 |
| `demos/A|B1|B2|C/*.png` | Tangkap layar setiap demo |
| `page-grouping/index.html` | Perbandingan kad halaman sebelum/selepas |
| `page-grouping/before-*.png`, `after-*.png` | Tangkap layar sebelum/selepas |
| `strategi-admin.ms.md` | Laporan strategi A–F (juga di `docs/laporan/2026-12-14-strategi-admin.md`) |
| `workbook-t3-t5-t6-t7.md` | T3 teks setiap skrin, T5 matriks keadaan, T6 skop, T7 pelan |

## Sudah dilaksanakan dalam repo (cawangan `andrew/admin-t1-menu`)

- `d67a0dd1` — menu berkumpulan, nama seragam, kad halaman berkumpulan, flash «Log Audit», ujian dikemas kini, `public/build` dibina semula.
- `c55fa7d0` — label Inggeris untuk nama dan kapsyen baharu.
- `41b4b912` — laporan strategi dalam `docs/laporan/`.

Pengesahan: NavigasiTest + suite ADMIN **66 lulus / 1 dilangkau / 0 gagal** (1001 assertion); `vue-tsc` 37 ralat sedia ada, tiada yang baharu.

## Baseline (14 Dis 2026, `andrew_dev`)

- Navigasi: 6 kad + 19 tab = 25 item, 4 kumpulan bercampur.
- Gaya sebaris: 98 (Config 20, Access 20, Audit 15, Integrations 13, Announcements 13, Users/Index 12, History 5).
- `t()` pada halaman ADMIN: 0.

## Seterusnya

1. T3 — teks «tujuan / keadaan / langkah seterusnya» pada 10 skrin.
2. T5 — empat keadaan + tiga pengesahan tindakan tidak boleh diundur.
3. T4 — pautan «Langkah seterusnya» selepas kelulusan.
4. T7 — 98 gaya sebaris → kelas `app.css`; teks melalui `t()`; flash melalui `__()`.
5. T6 — selepas model Syafiq (12-20).

## Demo pin (soalan Andrew, 2026-12-14)

Cawangan `demo/admin-t1-pin` (daripada B1): item yang ditanda `'pin' => true` dalam konfigurasi
dipaparkan di bawah kapsyen «Disematkan», selepas «Ringkasan». Demo: Pengguna + Log Audit.
Tangkap layar: `pin-demo/pin-1440.png`, `pin-demo/pin-390.png`.
Ia bukti konsep untuk pin peringkat konfigurasi; pin per pengguna (pilihan sendiri) memerlukan
jadual + endpoint + kawalan di sisi pengguna, dan belum dibina.

## T3 — pandangan pertama (4 skrin pertama, komit 537dbf1d)

Pengguna, Hak Akses, Tetapan Sistem, Log Audit kini ada ayat tujuan, satu baris keadaan
berangka dan tindakan utama. Tangkap layar: `t3-firstview/pengguna-1440.png`, `akses-1440.png`,
`tetapan-1440.png`, `audit-1440.png`, `pengguna-390.png`.
Baki skrin T3: Data Rujukan, Zon, Integrasi, Pengumuman, Permohonan Pentadbiran, Pengguna (Show/History).

## Status tugasan (2026-12-14, hujung larian)

| Tugasan | Status | Bukti |
|---|---|---|
| T1 menu (B1) | siap | `d67a0dd1`, tangkap layar `demos/B1` |
| T2 nama | siap | `d67a0dd1`, `c55fa7d0` (label EN) |
| Kad halaman berkumpulan | siap | `d67a0dd1`, `page-grouping/` |
| T3 pandangan pertama | siap 10 skrin | `537dbf1d`, `3aa46f58`, `t3-firstview/` |
| T4 langkah seterusnya | siap (pautan) | `3aa46f58`, `t3-firstview/t4-langkah-1440.png` |
| T5 keadaan + pengesahan | sedia ada disemak; dialog nyahaktif/padam peranan/nilai rujukan sudah ada | ujian ADMIN |
| T6 (09-04/05/08) | **tertunggu Syafiq** | model data belum diterima |
| T7 gaya sebaris + i18n | separa: Tetapan Sistem 20 -> 0 (`9a28c82b`); baki 78 dalam 6 fail | `grep -c 'style="'` |

Nota: rekod demo `ADM-T4-DEMO` (id 36, status lulus, admin.pengguna) dicipta dalam pangkalan data
demo untuk mengesahkan T4. Padam bila tidak diperlukan.
