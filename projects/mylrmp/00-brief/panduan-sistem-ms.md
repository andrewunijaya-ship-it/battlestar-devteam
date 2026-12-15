# MyLRMP — Laporan Pengenalan untuk Anggota Baharu (Bahasa Melayu)
**Kepada Andrew · 15 Disember 2026 · Asas: `andrew_dev` @ b22324af, data SRS, demo tempatan**

---

## 0. Ringkasan satu halaman

**MyLRMP** (*Sistem Bersepadu Racun Makhluk Perosak*) ialah sistem Jabatan Pertanian untuk mengurus racun makhluk
perosak — daripada permohonan pendaftaran produk, penilaian dan kelulusan, sehinggalah pemantauan dan penguatkuasaan.

- **Tiga portal**: awam (`/`), syarikat (`/industri`), pegawai (`/pegawai`). `/admin` dan `/console` sudah
  dibersarakan — kedua-duanya hanya mencantumkan pengguna ke «Pentadbiran Sistem» dalam portal pegawai.
- **Skop**: 13 sub-modul dalam menu portal; SRS menyimpan **11 modul, 55 proses, 370 langkah**; **5 lorong**
  (siapa buat: Syarikat / Pegawai / Pengurusan / Lembaga / Sistem); **73 borang** (70 sudah diletakkan dalam proses);
  **43 peranan pegawai**; **119 serahan kerja** antara modul (67 sudah bersambung).
- **Aliran utama**: syarikat hantar permohonan → saringan → semakan nama (diluluskan KU) → Borang A → penilaian
  teknikal → penilaian label → mesyuarat JKT → keputusan Lembaga → bayar fi (48 jam selepas notis) → diluluskan,
  sijil + label berkod QR. Sepanjang jalan ada **kuiri** (syarikat jawab dalam 5 hari bekerja). Mesin keadaan ada
  **14 status** (lihat §3).
- **Keadaan prototaip**: modul Fasa 1 (RACUN, ADMIN, e-LAB, label, data teknikal) hampir lengkap; Fasa 2 sebahagian.
  Daripada 370 langkah, **109** ada skrin atau borang; DOA masih ada **496 soalan terbuka** (211 sudah diputuskan).
- **Kerja anda**: kemaskan modul ADMIN (Pentadbiran Sistem) — T1–T7, lihat §6.

---

## 1. Siapa yang menggunakan: tiga portal

| Portal | Alamat | Siapa | Apa yang boleh dibuat |
|---|---|---|---|
| Awam | `/` | Semua orang | Cari racun berdaftar (`/produk`), Warta (`/warta`), semakan QR (`/semak`), direktori BKRPB, harga pasaran, e-Info pemantauan, kalkulator, aduan |
| Syarikat | `/industri` | Syarikat racun | Permohonan baharu (saringan → Borang A), jawab kuiri, lihat tarikh akhir, bayaran, senarai permohonan sendiri |
| Pegawai | `/pegawai` | Pegawai DOA (43 peranan) | Menu = 13 modul (§2); «Tugasan Saya» di papan pemuka = kerja yang tiba giliran; carian, notifikasi, Peta Aliran … |

> Akaun demo: setiap halaman log masuk ada butang «**Lihat Akaun Demo**» (akaun contoh syarikat dan pegawai).
> Jangan salin atau taip kata laluan — butang itu memadai.

---

## 2. Apa yang sistem boleh buat (13 sub-modul menu / 11 modul SRS)

| Modul (kod portal) | Satu ayat: buat apa | Fasa |
|---|---|---|
| **RACUN** — Pendaftaran Racun | Pendaftaran produk racun: permohonan, saringan, nama, penilaian teknikal, label, Lembaga, fi, kelulusan, sijil | 1 |
| **RACUN** — Label Produk | Semakan nama dagangan, penilaian label, tukar label, tambah saiz pek, label BAJA | 1 |
| **RACUN** — Data Teknikal | Penilaian data: efikasi, toksikologi, jangka hayat, pembungkusan, MRL, kes | 1 |
| **e-LAB** — Makmal | Sampel makmal: pendaftaran, penguatkuasaan, PRM / aduan | 1 |
| **ADMIN** — Pentadbiran Sistem | Pengguna, hak akses, tetapan sistem, data rujukan, log audit (**modul anda**) | 1 |
| **e-IKLAN** — Iklan Racun | Iklan racun: pertanyaan awal, permohonan, kelulusan, pembatalan dan penggantungan | 2 |
| **e-IMPORT** — Import & Eksport | Permit import, surat sokongan eksport, notifikasi perawis — **diurus dalam e-Lesen LRMP** (sistem ini hanya pintu) | 2 |
| **e-LESEN** — Pelesenan | Peperiksaan dalam talian, sesi, bank soalan — lesen/permit/premis juga dalam **e-Lesen LRMP** | 2 |
| **i-MONITORING** — Pemantauan | Pemantauan pasca pendaftaran: residu luar negara, kes keracunan, kitar semula bekas, program PRM | 2 |
| **i-SURVEILLANCE** — Penguatkuasaan | Risikan, pasukan operasi, serbuan, siasatan, pendakwaan | 2 |
| **BAJA** — Pendaftaran Baja | Baja: pendaftaran baharu, pendaftaran semula, variasi, pembatalan, kes khas (skop belum disahkan DOA) | 2 |
| **i-SERVICES** — Perkhidmatan | Direktori, bayaran, aduan, repositori, carian awam | 2 |
| **MOBILE** — Aplikasi Mudah Alih | Satu aplikasi telefon (PWA): orang awam/petani, syarikat, pegawai lapangan — menu ikut pengguna | 2 |

> Nota: «11 modul» SRS mengira Label Produk dan Data Teknikal di bawah RACUN, manakala e-IMPORT dan e-LESEN
> dipegang oleh e-Lesen LRMP; menu portal memecahkannya kepada 13 pintu masuk supaya senang dicari.

**Setiap proses ditulis atas 5 lorong** (siapa buat; warna pada peta aliran):

- 🟢 **Syarikat** · 🔵 **Pegawai** · 🟣 **Pengurusan** (KU / ketua) · 🔴 **Lembaga** · ⚫ **Sistem**
- Panel **Peta Aliran** di kepala setiap skrin portal pegawai menunjukkan kedudukan skrin itu dalam proses dan
  menanda «Anda di sini».

---

## 3. Aliran utama: pendaftaran racun (RACUN P1)

Ringkasnya: **syarikat hantar → pegawai semak nama → syarikat isi Borang A → penilaian teknikal → penilaian label →
mesyuarat → keputusan Lembaga → bayar fi → diluluskan.**

**14 status (`ApplicationStage`)**

| Bil | Status | Maksud | Siapa |
|---|---|---|---|
| 1 | `draft` | Draf (belum dihantar) | Syarikat |
| 2 | `submitted` | Dihantar | Syarikat |
| 3 | `name_review` | Semakan Nama Dagangan | Pegawai (Pendaftar) |
| 4 | `name_approval` | Kelulusan Nama Dagangan (KU) | Ketua Unit |
| 5 | `name_revision` | Nama dipinda semula | Syarikat |
| 6 | `tech_review` | Penilaian Teknikal (empat unit teknikal) | Pegawai teknikal |
| 7 | `label_review` | Penilaian Label | Unit Label |
| 8 | `jkt` | Mesyuarat JKT (Jawatankuasa Teknikal) | Mesyuarat |
| 9 | `decision` | Keputusan Lembaga | Lembaga |
| 10 | `registration_fee` | Bayar Fi Pendaftaran (48 jam selepas notis) | Syarikat |
| 11 | `approved` | Diluluskan → sijil elektronik + label akhir berkod QR | Sistem |
| – | `needs_revision` | **Menunggu jawapan syarikat** (kuiri; 5 hari bekerja) | Syarikat |
| – | `rejected` | Ditolak | Pegawai / Lembaga |
| – | `cancelled` | Dibatalkan | Syarikat / pegawai |

**Istilah yang selalu muncul**

- **Kuiri**: pertanyaan pegawai tentang satu bab; sebab wajib, terikat pada bab berkenaan. Syarikat melihat
  kiraan detik 5 hari bekerja (hujung minggu tidak dikira) dan menjawab di bab yang sama dalam Borang A → permohonan
  kembali ke penilaian teknikal/label.
- **Borang A**: borang pendaftaran rasmi (diisi syarikat); perkataan rasmi DOA kekal dalam Bahasa Melayu.
- **JKT**: Jawatankuasa Teknikal; **Lembaga** membuat keputusan akhir.
- **Fi**: bayar dalam 48 jam selepas notis kelulusan (K-805); lewat, permohonan terbatal.
- Setiap tindakan dicatat dalam **Log Audit**.

**Aliran lain dalam satu ayat**

- **e-IKLAN**: pertanyaan awal (jawab 5 hari bekerja) → Borang A → penilaian JIRP → jawatankuasa → Lembaga → sijil →
  pembatalan/penggantungan.
- **e-LAB**: sampel didaftar → diagih → keputusan analisis → laporan; tiga jenis: pendaftaran, penguatkuasaan, PRM/aduan.
- **i-SURVEILLANCE**: risikan/aduan → kes → pasukan operasi (satu skrin untuk semua ahli) → serbuan/rampasan → sampel →
  siasatan → pendakwaan.
- **i-MONITORING**: residu/MRL luar negara → kes → PRM → kitar semula bekas → pemantauan.
- **BAJA**: pendaftaran baharu, semula, variasi, pembatalan, kes khas (struktur seperti RACUN tetapi lebih pendek).
- **ADMIN (modul anda)**: 09-01 pengguna · 09-02 hak akses · 09-03 data rujukan · 09-04 templat notifikasi (**belum**) ·
  09-05 tempoh proses/SLA (separa) · 09-06 backup officer & agihan semula · 09-07 log audit · 09-08 kadar fi (**belum**).

---

## 4. Keadaan sekarang (setakat 15 Disember 2026)

**Sudah boleh didemokan / digunakan**

- Portal syarikat: saringan → hantar → terima kuiri → lihat tarikh akhir → jawab Borang A → senarai bayaran.
- Portal pegawai: «Tugasan Saya» (senarai ikut peringkat), semakan nama (Kuiri/Lulus/KU lulus), sampel penilaian
  teknikal, label, keputusan, rekod diluluskan (no. sijil `LRMP.R/10002`, muat turun label/sijil), Log Audit, semua
  skrin ADMIN.
- Demo log masuk; dwibahasa (BM｜EN, hampir penuh; ADMIN siap T7).

**Belum / menunggu orang lain**

| Perkara | Keadaan |
|---|---|
| Tiga skrin konfigurasi T6 (09-04 templat notifikasi, 09-05 tempoh proses, 09-08 kadar fi) | ⏳ menunggu model data Syafiq (sebelum 20 Dis); sasaran 31 Dis |
| Soalan DOA | 496 «terbuka»; T4/T5 dibina dengan cara paling ringkas dan ditanda `[?] menunggu S-xxx` |
| e-LESEN / e-IMPORT | Dalam e-Lesen LRMP (keputusan JKT) — sistem ini hanya pautan |
| Bayaran | FPX / iGFMAS masih simulasi; MyDigital ID belum bersambung |
| Langkah tanpa skrin | 370 langkah; kira-kira 261 hanya teks proses (sebahagian ada skrin draf) |

**Status tugasan ADMIN anda (T1–T7; butiran penuh: 02-design/admin/cross-check-andrew.md)**

| Tugasan | Status |
|---|---|
| T1 susun semula menu (pilihan B1 sudah masuk) | hampir siap; «Alat projek untuk Super Admin sahaja» belum ada tapisan peranan |
| T2 satu nama satu perkara (Log Audit/Pengguna/Hak Akses…) | siap |
| T3 pandangan pertama setiap skrin | 8 skrin siap; halaman modul belum ada blok «Permohonan Pentadbiran menunggu» |
| T4 «Langkah seterusnya» selepas lulus | siap; «tandakan selesai selepas perubahan» belum; 2 tajuk belum melalui `__()` |
| T5 keadaan & pengesahan | keadaan kosong/pengesahan siap; teks bantuan (i) belum; nilai rujukan «Padam» bukan «Sorok» |
| T6 skrin konfigurasi | menunggu Syafiq |
| T7 kemas kod (gaya sebaris 0, `t()`, `__()`) | siap (dua teks kecil dalam `Users/Show.vue`) |

**Empat cabang variasi menu (untuk anda pilih)**: `andrew/admin-ui-a` (9 item, 4 kumpulan), `-b` (12 item, 5 kumpulan,
cadangan), `-c` (6 item + Lagi), `-mega` (mega menu di bar atas + stepper, lencana warna lorong dan nombor langkah).
Tukar: `C:\Users\Admin\work\lrmp-demo-runner\TUKAR-UI.cmd a|b|c|m`.

---

## 5. Mula dalam 30 minit

1. **Hidupkan demo** (tempatan): `cd C:\Users\Admin\work\mylrmp2` → `php artisan serve` → http://127.0.0.1:8000
2. **Tengok aliran sebenar** (skrip 23 langkah; tekan `E` untuk penerangan Cina):
   `C:\Users\Admin\work\lrmp-demo-runner\MULA-DEMO-CINA.cmd` (atau `MULA-DEMO.cmd` untuk BM/EN)
3. **Tengok peta aliran**: butang **Peta Aliran** di penjuru kanan portal pegawai (tukar ke «Semua modul» untuk
   11 modul dan serahan kerjanya); atau `11-artifacts/panduan-aliran/index.html`
4. **Baca dua perkara**: `CLAUDE.md` (peraturan: cara ubah kod, dwibahasa, «Every screen»); `docs/pembangun/`
   (bab 3 antara muka, bab 7 keputusan yang sudah ditolak)
5. **Sumber data** (proses, borang, soalan semuanya di sini — jangan buka PDF semula):
   `resources/data/srs-proses.json`, `srs-borang.json`, `docs/data/srs-v2/soalan.json`, `config/mylrmp-peta.php`
6. **Enam skrin modul anda**: `/pegawai/modul/admin` → Pengguna → Hak Akses → Tetapan Sistem → Data Rujukan → Log Audit

---

## 6. Glosari

| Istilah | Maksud |
|---|---|
| SRS | Spesifikasi keperluan sistem — «undang-undang» sistem |
| Fasa 1 / 2 | Fasa 1 (RACUN + ADMIN dan lain-lain) / Fasa 2 (iklan, pemantauan, penguatkuasaan, baja…) |
| Lorong | Siapa yang membuat langkah: Syarikat / Pegawai / Pengurusan / Lembaga / Sistem |
| Pelaku | Pelaku khusus (cth. Pentadbir Bisnes, Penilai Teknikal) |
| Peranan | Peranan akaun portal, 43 semuanya (`OfficerRoles`) |
| Borang A | Borang rasmi permohonan pendaftaran (diisi syarikat) |
| Kuiri | Pertanyaan pegawai pada satu bab; syarikat jawab dalam 5 hari bekerja |
| JKT / Lembaga | Jawatankuasa Teknikal / Lembaga (peringkat kelulusan) |
| KU | Ketua Unit |
| K-xxx / S-xxx | Nombor keputusan / soalan terbuka (`keputusan.json` / `soalan.json`) |
| e-Lesen LRMP | Sistem lain: lesen dan permit import diurus di sana; sistem ini hanya berpaut |
| Tugasan Saya | Senarai «tiba giliran anda» di papan pemuka pegawai |

---

## 7. Kepada siapa

- **Irfan**: peraturan perniagaan, siapa meluluskan (S-069, S-071 dll.), penjelasan tugasan
- **Syafiq**: model data dan antara muka T6 (tempoh proses, kadar fi, templat notifikasi)
- **DOA**: 496 soalan terbuka; soalan perniagaan baharu masuk ke `docs/data/srs-v2/soalan.json`, bukan ditanya kepada rakan sekerja
