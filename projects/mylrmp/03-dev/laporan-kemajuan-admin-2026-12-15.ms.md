| Medan | Nilai |
|---|---|
| Tajuk | Laporan Kemajuan — Tugasan ADMIN (Pentadbiran Sistem) + Varian «Mega + Stepper» |
| Projek | mylrmp (MyLRMP2) |
| Jenis dokumen | status-report |
| Versi | 0.1 |
| Tarikh | 15 Disember 2026 |
| Tempoh | 14–15 Disember 2026 |
| Penyedia | Andrew (BattleStar Workforce) — untuk Irfan |
| Baseline / ID perubahan | Tiada baseline dikeluarkan — `not applicable` (lihat §8) |
| Status | Draf untuk semakan Irfan |

---

## 1. Ringkasan eksekutif

- **Tugasan ADMIN (T1–T7) selesai mengikut skop takrif tugasan** pada `andrew_dev` @ `b22324af`
  (14 Dis): menu dikumpulkan, nama diseragamkan, setiap skrin menyatakan tujuan/keadaan/langkah
  seterusnya, pautan «Langkah seterusnya» selepas kelulusan, gaya sebaris 98 → 0, skrin dan mesej
  flash dwibahasa (BM/EN), 24 fail berubah (+980/−410, tidak mengira `public/build`), 216 kunci
  baharu dalam `en.json`.
- **Hari ini (15 Dis)** satu varian baharu dibina atas cabang sendiri — `andrew/admin-ui-mega`:
  mega menu «Semua menu» di bar atas, **stepper** susunan kerja di setiap skrin ADMIN, lencana
  warna lorong + nombor langkah Peta Aliran pada pautan menu yang ditempatkan (46 daripada 99),
  «P.Pemuka» + «Notifikasi» sebaris dengan **lencana merah bilangan belum baca** yang sama seperti
  loceng di bar atas.
- **Kesediaan**: `andrew_dev` bersih dan segerak dengan `origin`; empat cabang varian
  (`admin-ui-a/-b/-c/-mega`) sudah ditolak ke GitHub; cabang basi tempatan dipadam; tangkapan
  layar bukti T7 di-commit (`438931d`).
- **Tertunggup**: T6 (09-04/09-05/09-08) menunggu model data Syafiq; beberapa perkara kecil T4/T5
  dan keputusan pemilihan varian menu (lihat §8–§9). **Harapan siap 31 Dis, semakan pertengahan 22 Dis.**

## 2. Status keseluruhan

| Dimensi | RAG | Bukti |
|---|---|---|
| Jadual | **G** | Skop tugasan T1–T7 siap 14 Dis; varian mega + stepper tambahan 15 Dis — dalam tempoh yang sama, tiada baseline untuk dislip |
| Skop | **G** | 14 commit di `andrew_dev` (14 Dis) + 9 commit di cabang mega (14–15 Dis); tiada perubahan skop di luar tugasan tanpa keputusan |
| Kos | **N/A** | Tiada penjejakan kos dalam repo |
| Kualiti | **G** | 11 kelas ujian ADMIN: **66 lulus / 1 dilangkau / 1001 assertion** (14 Dis); cabang mega: `NavigasiTest\|AdminAliranTest` **15 lulus / 1 dilangkau / 333 assertion** setiap commit; `vue-tsc` **37 ralat lama, tiada yang baharu**; `npm run build` lulus |

## 3. Disiapkan dalam tempoh ini

### 3.1 Tugasan ADMIN (14 Dis)

| Tugasan | Apa yang siap | Bukti (commit) |
|---|---|---|
| T1 | Menu ADMIN dikumpul: Pengguna dan akses · Tetapan sistem · Data rujukan · Log audit (+ Rekod, Akaun, Alat projek); kad halaman berkumpulan sama seperti sisi; pilihan dirender dahulu (A/B/C) sebelum dibina (B1 dipilih) | `d67a0dd1`, `41b4b912` |
| T2 | Satu nama satu perkara: Pengguna, Hak Akses, Permohonan Pentadbiran, Tetapan Sistem, Integrasi Sistem, Pengumuman, Data Rujukan, Zon Penguatkuasaan, Log Audit; istilah «RBAC», «SLA», «Jejak Audit» tiada lagi (grep 0); catatan lapuk eksport audit dibuang; label EN | `d67a0dd1`, `c55fa7d0` |
| T3 | Setiap 8 skrin ADMIN: ayat tujuan + baris keadaan + tindakan seterusnya (`keadaan` / `keadaan2` pada `PageHeader`) | `537dbf1d`, `3aa46f58` |
| T4 | Kad «Langkah seterusnya» untuk 5 borang (`admin.pengguna`, `admin.peranan`, `admin.permintaan_akses`, `admin.konfigurasi`, `admin.keperluan_konfigurasi`) → pautan ke Pengguna / Hak Akses / Tetapan Sistem, hanya bila `lulus` | `3aa46f58`, `b22324af` |
| T5 | Keadaan kosong setiap skrin; butang menunjukkan «Menyimpan…»; pengesahan untuk tindakan tidak boleh diundur (nyahaktif akaun, padam peranan, padam nilai rujukan) | `d67a0dd1`, `3aa46f58` |
| T7 | Gaya sebaris 98 → **0**; `t()` pada 10 skrin ADMIN termasuk dialog, keadaan kosong, kepala jadual; `__()` untuk mesej flash (Pengguna, Tetapan Sistem, Hak Akses) dengan `:slot`; `en.json` +216 kunci | `9a28c82b`, `3c5a3b00`, `0d584752`, `0cd18212`, `60229ae1`, `11370526`, `2f825d06`, `f864fa0e` |
| T7 (tutup) | Teks «Langkah seterusnya» T4 untuk rekod ADMIN melalui `__()`; halaman Sejarah Log Masuk dwibahasa (tajuk/sub dinamik dengan slot) | `b22324af` |
| T6 | **Belum** — menunggu model data Syafiq (09-04 templat notifikasi, 09-05 tempoh proses, 09-08 kadar fi) | — |

### 3.2 Varian menu + perubahan 15 Dis (cabang `andrew/admin-ui-mega`, `f0db871b`)

| Perubahan | Butir | Commit |
|---|---|---|
| Asas varian B | Jalur panduan «Ikut urutan ini», `'sisi' => false` untuk alat projek dan pautan akaun | `8c9ba625` |
| Mega menu + stepper | Butang «Menu» di bar atas → panel `Semua menu` (12 lajur modul, kod + nama, halaman di bawah kapsyen sisi, dialog natif); stepper bernombor di atas setiap skrin ADMIN daripada `officerModuleCtx.panduan` | `fe6d973a` |
| Lencana Peta Aliran | `PetaAliran::rujukan(route)` + `rujukanBorang(type)`; lencana bulat warna **lorong** («Siapa buat»: Syarikat hijau / Pegawai biru / Pengurusan ungu / Lembaga merah tua / Sistem kelabu) + nombor langkah + rujukan `P1·2`; tooltip menamakan pelaku; **46 daripada 99** pautan bertanda | `a28a83f5`, `05237cfe`, `a007862e` |
| Legenda + maksud nombor | «Siapa buat: ● …» kembali di kepala panel; baris nota: «Lencana: warna = siapa yang buat; nombor = langkah dalam proses (P1·2 = proses P1, langkah 2). Bagi Pentadbiran Sistem, 1–5 ialah urutan kerja pada stepper.» | `491eec57` |
| «P.Pemuka» | Papan Pemuka → «P.Pemuka» (EN: Dashboard) supaya pasangan sebaris muat; nama penuh kekal dalam title & breadcrumb | `ed25d1f4` |
| Satu baris | Papan Pemuka + Notifikasi sebaris (`.nav-baris-dua`) | `a28a83f5` |
| Lencana notifikasi | Lencana merah bilangan belum baca yang sama pada loceng bar atas dan baris «Notifikasi» sisi (3 belum baca untuk Super Admin); `.notif-badge`, `.nav-badge-notif`; `9+` bila lebih 9; tooltip «Notifikasi, :n belum dibaca» | `f0db871b` |

## 4. Cabang dan cara melihat

| Cabang | Bentuk | Item ADMIN | Kumpulan |
|---|---|---|---|
| `andrew/admin-ui-a` | Empat kumpulan tugas; Rekod pindah ke Pendaftaran Racun | 9 | 4 |
| `andrew/admin-ui-b` | Empat kumpulan + Rekod (cadangan) | 12 | 5 |
| `andrew/admin-ui-c` | Enam tugas + «Lagi (cari)» | 6 + 6 | 5 |
| `andrew/admin-ui-mega` | Mega menu bar atas + stepper + lencana Peta Aliran + P.Pemuka + lencana notifikasi | 12 | 5 |

- Semua cabang ditolak ke `origin` (`developer-unijaya/mylrmp2`), berasaskan `andrew_dev` @ `b22324af`.
- Demo: `C:\Users\Admin\work\lrmp-demo-runner\TUKAR-UI.cmd a|b|c|m` (menukar cabang dan membuka
  `/pegawai/modul/admin`); tangkapan layar: `C:\Users\Admin\work\lrmp-ui-tiga\`.
- Halaman perbandingan empat varian: artefak `11-artifacts/admin-ui-tiga/index.html` (versi 9).

## 5. Pengesahan yang dijalankan

```
andrew_dev (14 Dis):
  php artisan test --filter='AddUserTest|AdminAliranTest|AdminKebenaranTest|KawalanAksesTest|
    DataRujukanTest|SystemConfigTest|UserLifecycleTest|ZonPenguatkuasaanTest|SuperAdminMasukSebagaiTest|
    AuthAuditTest|NavigasiTest'              → 66 lulus, 1 dilangkau, 1001 assertion
  npx vue-tsc --noEmit                        → 37 ralat (sama seperti baseline)
  grep -rc 'style="' (9 skrin ADMIN)          → kosong (0)

Cabang andrew/admin-ui-mega (14–15 Dis, setiap commit):
  php artisan test --filter='NavigasiTest|AdminAliranTest' → 15 lulus, 1 dilangkau, 333 assertion
  npx vue-tsc --noEmit                        → 37 ralat (tiada yang baharu)
  npm run build                               → lulus
  Pelayar (1440 & 390): lencana, tooltip, legenda, notifikasi 3 pada loceng & sisi, tiada scroll sisi
```

Semakan silang tugasan penuh (setiap keperluan + bukti): `02-design/admin/cross-check-andrew.md`.

## 6. Dokumen dan bukti yang dihasilkan

| Dokumen | Lokasi |
|---|---|
| Laporan ini (MS) | `03-dev/laporan-kemajuan-admin-2026-12-15.ms.md` |
| Senarai semak silang T1–T7 | `02-design/admin/cross-check-andrew.md` |
| Buku kerja T3/T5/T6/T7 | `02-design/admin/workbook-t3-t5-t6-t7.md` |
| Perbandingan 4 varian menu (tangkapan layar) | `11-artifacts/admin-ui-tiga/` (v9) |
| Laporan pengenalan sistem (中文 + MS) | `00-brief/panduan-sistem-{zh,ms}.md`; `11-artifacts/panduan-sistem/` |
| Tangkapan layar EN sembilan skrin T7 | `02-design/admin/t7/*-en.png` (commit `438931d`) |
| Panduan aliran & demo | `11-artifacts/panduan-aliran/`, `admin-demo-runbook/`, `demo-runner/` |

## 7. Kerosakan repo (dikemaskan 15 Dis)

- `andrew_dev`: pokok kerja bersih, segerak dengan `origin` (`b22324af`).
- Empat cabang varian: segerak dengan `origin`; cabang basi tempatan (`demo/admin-t1-*`, `fix/*`
  yang sudah tergabung) dipadam.
- `battlestar-devteam` (cabang `docs/admin-modul-artifacts`): tangkapan layar T7 di-commit dan
  ditolak ke `fork` (`438931d`); log pemantau dibiarkan tidak di-commit (dikemas kini oleh cron).
- Kerja bercabang tidak digabung ke `andrew_dev` sehingga varian menu dipilih (§9).

## 8. Belum siap / isu (jujur)

| Perkara | Kesan | Tindakan |
|---|---|---|
| T6: 09-04 templat notifikasi, 09-05 tempoh proses, 09-08 kadar fi | Skop tugasan belum lengkap | Menunggu model data Syafiq (20 Dis); bina 09-05 & 09-08 dahulu |
| T1: «Alat projek» hanya dikumpulkan, belum ditapis untuk Super Admin sahaja | Keperluan T1 separa | Tambah `'can'` / semakan peranan (keputusan §9) |
| T3: halaman modul belum ada blok «Permohonan Pentadbiran menunggu» | Keperluan T3 separa | Guna kad `tindakan` seperti modul lain |
| T4: «tandakan selesai selepas perubahan dibuat» belum ada | T4 separa | Perlu keputusan (S-071) atau butang «Tandakan selesai» |
| T4: 2 tajuk (`admin.permintaan_akses`, `admin.keperluan_konfigurasi`) belum `__()` | Inggeris kekal BM pada butang | Pembaikan kecil |
| T5: teks bantuan (i) tiada; nilai rujukan «Padam» bukan «Sorok» (S-135) | T5 separa | Bincang dengan Irfan (S-135) |
| Tangkapan 390 untuk semua 8 skrin; tangkapan «sebelum» per skrin | Bukti untuk Irfan kurang | Lengkapkan sebelum 22 Dis |
| 496 soalan DOA terbuka | Data menunggu | Direkod dalam `soalan.json`; guna `[?] menunggu S-xxx` |

## 9. Keputusan diperlukan

- **Pilih varian menu** untuk digabung ke `andrew_dev`: A, B, C atau «Mega + stepper» (disyorkan:
  B atau Mega). Digabung hanya selepas pilihan Irfan.
- **S-135**: nilai rujukan yang digunakan — «Sorok» (cadangan buku kerja) atau «Padam» (kod hari ini).
- **S-071**: perubahan dibuat automatik selepas kelulusan permohonan, atau kekal manual (pautan «Langkah seterusnya» sahaja).
- **T1**: sama ada «Alat projek» perlu ditapis untuk Super Admin sahaja atau cukup keluar dari sisi.

## 10. Rancangan tempoh berikut

| Perkara | Pemilik | Tarikh |
|---|---|---|
| Semakan pertengahan dengan Irfan (tugasan + varian menu) | Andrew | 22 Dis |
| T6: 09-05 tempoh proses, 09-08 kadar fi, kemudian 09-04 templat notifikasi | Andrew | 31 Dis (model Syafiq 20 Dis) |
| Kemas T4 (tandakan selesai / 2 tajuk), T5 (i), T1 tapisan, tangkapan 390 & «sebelum» | Andrew | sebelum 22 Dis |
| Gabung varian pilihan ke `andrew_dev` | Andrew | selepas pilihan Irfan |

## 11. Ringkasan varians

Tiada baseline pernah dikeluarkan untuk projek ini: **laluan kritikal bergerak: `not applicable`;
penampan digunakan: `not applicable`**. Kerja tempoh ini dilaporkan dalam hari bekerja:
**2 hari bekerja (14–15 Dis 2026)** — semua kerja di bawah pemilik Andrew.

---

### Lampiran A — Commit `andrew_dev` (14 Dis 2026, `163e8b84..b22324af`)

```
b22324af feat(admin): T4 next-step texts and the sign-in history read in English
f864fa0e fix(admin): type-safe t() slots and English reference-field labels
2f825d06 feat(admin): server flashes read in English too (T7 i18n, batch 4)
11370526 feat(admin): the remaining ADMIN screens read in English (T7 i18n, batch 3)
60229ae1 feat(admin): Log Audit reads in English (T7 i18n, batch 2)
0cd18212 feat(admin): Tetapan Sistem, Hak Akses and Pengguna read in English (T7 i18n, batch 1)
0d584752 refactor(admin): the last ADMIN screens carry no inline styles (T7)
3c5a3b00 refactor(admin): Hak Akses moves to classes (T7)
9a28c82b refactor(admin): Tetapan Sistem carries no inline styles (T7, first page)
3aa46f58 feat(admin): T3 on the remaining screens and the T4 next-step card
537dbf1d feat(admin): each ADMIN screen states its purpose, state and next step (T3, first four screens)
41b4b912 docs(admin): strategi review of Pentadbiran Sistem (A-F), pre-build basis for T1/T2
c55fa7d0 chore(admin): English labels for the regrouped menu and captions (T2)
d67a0dd1 feat(admin): regroup Pentadbiran Sistem menu, one name per thing, group the module cards (T1/T2)
```

### Lampiran B — Commit cabang `andrew/admin-ui-mega`

```
f0db871b feat(admin): the sidebar «Notifikasi» row carries the same red unread number as the bell in the top bar
491eec57 feat(admin): mega menu — «Siapa buat» legend back in the head + a line saying what a badge means
a007862e feat(admin): tag every menu page that the flow map places; drop the legend from the mega menu
05237cfe feat(admin): guide badges follow the flow map's «Siapa buat» lanes again; legend in the mega menu, actor in the tooltip
ed25d1f4 feat(admin): nav menu shortens Papan Pemuka to «P.Pemuka» so the one-row pair reads even
eeb7eaa3 feat(admin): nav guide badges and stepper coloured by process (P1..P5), lane kept in the title
a28a83f5 feat(admin): flow-map colour labels and step numbers in the nav; Papan Pemuka + Notifikasi share one row
fe6d973a feat(admin): T1 variant «mega + stepper» — mega menu in the top bar, work-order stepper on ADMIN pages
8c9ba625 feat(admin): T1 hint — numbered «Ikut urutan ini» strip on the module page, sidebar trimmed to the work items
```

### Lampiran C — Fail utama yang berubah (`andrew_dev`, 24 fail, tidak mengira `public/build`)

- `config/mylrmp-modules.php` — kumpulan menu, label, kad berkumpulan, `panduan`
- `app/Http/Middleware/HandleInertiaRequests.php` — `officerNav` / `officerModuleCtx` (panduan, peta, langkah)
- `app/Support/PetaAliran.php`, `config/mylrmp-peta.php` — `rujukan()`, `rujukanBorang()`, `officer.rujukan.index` → P4·3
- `app/Http/Controllers/Officer/SpecApplicationController.php` — `langkahAdmin()` (5 borang) + `__()`
- `app/Http/Controllers/Officer/{UserController,SystemConfigController,AccessControlController}.php` — flash `__()`
- `resources/js/Pages/Officer/…` — 10 skrin ADMIN (gaya, `t()`, keadaan, langkah seterusnya)
- `resources/js/Layouts/OfficerLayout.vue`, `resources/js/Components/MegaMenu.vue`, `resources/css/app.css`
- `resources/lang/en.json` (+216 kunci), `tests/Feature/{NavigasiTest,AdminAliranTest}.php`
