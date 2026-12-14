# 2026-12-14 — Laporan strategi: Modul ADMIN (Pentadbiran Sistem)

Disiapkan untuk Irfan · cadangan arah sebelum pembinaan · kaedah `/mylrmp-ba strategi`
(bacaan kod pada `andrew_dev` @ `163e8b84`, 14 Dis 2026).

---

## A. Kefahaman perniagaan

**Tujuan.** Pentadbiran Sistem (SRS Modul 9) ialah tempat seorang pentadbir DOA mengurus
akaun pegawai, hak akses, data rujukan, tetapan proses, rekod sokongan dan jejak tindakan.
Ukurannya bukan senarai fungsi tetapi soalan: *bolehkah pentadbir baharu menyelesaikan
lima kerja ini tanpa bantuan?*

**Lima kerja teras** (kriteria penerimaan tugasan):

1. Daftar pegawai baharu.
2. Ubah peranan seseorang.
3. Nyahaktif akaun.
4. Tambah nilai rujukan.
5. Cari log tindakan seorang pengguna.

**Fungsi SRS dan keadaannya** (`docs/data/srs-v2/09-admin.json`, `config/mylrmp-modules.php`):

| Fungsi | Skrin | Keadaan |
|---|---|---|
| 09-01 Pengurusan Pengguna | `/pegawai/pengguna` + Show/History | Siap |
| 09-02 Kawalan Akses | `/pegawai/kawalan-akses` | Siap |
| 09-03 Senarai Pilihan Rujukan | `/pegawai/data-rujukan/{set?}` | Siap |
| 09-04 Konfigurasi Notifikasi | — | Belum |
| 09-05 Parameter Tempoh dan SLA | `/pegawai/konfigurasi` | Separa |
| 09-06 Backup Officer | borang `admin.backup_officer` | Separa |
| 09-07 Log Aktiviti dan Jejak Audit | `/pegawai/audit` + eksport | Siap |
| 09-08 Konfigurasi Kadar Fi | — | Belum |

**Peranan yang menyentuh modul.** Super Admin (semua), Pentadbir Sistem (pengguna, akses,
data rujukan, tetapan), Ketua Bahagian (meluluskan Permohonan Pentadbiran sahaja, tanpa
kebenaran modul), pegawai lain sebagai pembaca terhad. **Batasan:** panel Filament `/admin`
dan konsol `/console` sudah dibersarakan (K-001) — jangan bina di sana; soalan perniagaan yang
belum dijawab DOA tidak boleh dijadikan fakta pada skrin.

---

## B. Penilaian UX semasa

### B1. Navigasi dan seni bina maklumat

Bukti: `config/mylrmp-modules.php` (`admin`) — 6 kad sub-modul + **19** `extra_tabs`, setiap
satu dengan `kumpulan`; skrin sedia ada `/pegawai/modul/admin` (tangkap layar
`projects/mylrmp/02-design/admin/images/current-admin-1440.png`).

1. **Kumpulan bercampur.** Empat kumpulan hari ini: «SUB-MODUL», «DATA», «SISTEM»,
   «PROJEK PROTOTAIP». Di dalam «DATA» terdapat rekod perniagaan (Syarikat, Produk, Laporan)
   yang kerjanya di modul lain; di dalam «SISTEM» terdapat alat projek (Pustaka Seni Bina,
   Kemajuan, Soalan, Studio) yang bukan kerja pentadbir.
2. **Satu perkara, tiga nama.** «Jejak Audit» (menu) / «Log Audit» (tajuk) / «Log Aktiviti
   dan Jejak Audit» (SRS). «Pengurusan Pengguna» / «Pengguna» / «Pengguna Sistem».
3. **Istilah teknikal pada muka pengguna.** «Kawalan Akses (RBAC)», «SLA», «Pustaka Seni Bina».
4. **Catatan status lapuk.** Kad Audit masih menulis «Eksport laporan audit belum ada»,
   sedangkan laluan `/pegawai/audit/eksport` dan pautan eksport sudah berfungsi.
5. **Tiada tempat untuk "kerja yang menunggu".** Halaman modul memaparkan statistik
   (52 pengguna, 44 peranan, 2 log hari ini) tetapi bukan **Permohonan Pentadbiran yang belum
   diproses** — sedangkan itu satu-satunya kerja yang perlu tindakan pentadbir.

### B2. Semakan halaman (setiap skrin dalam skop)

| Skrin | Keputusan | Sebab |
|---|---|---|
| Pengguna (Index/Show/History) | **restructure** | Tujuan/keadaan/langkah seterusnya belum dinyatakan; tajuk berbeza daripada menu |
| Hak Akses | **restructure** | Matriks perlu satu ayat penerangan + istilah «RBAC» diganti |
| Tetapan Sistem (Config) | **restructure + tambah** | Hanya 3 kumpulan tetapan; 09-05/09-08 belum ada (T6) |
| Data Rujukan | **keep** + ayat tujuan | Senarai set sudah berfungsi |
| Log Audit | **keep** + buang catatan lapuk | Eksport sudah ada |
| Zon Penguatkuasaan | **keep** | Skrin dan ujiannya lengkap |
| Integrasi | **keep** + ringkaskan teks | Tiada perubahan struktur |
| Pengumuman | **keep** | — |
| Permohonan Pentadbiran | **restructure** | Selepas lulus tiada pautan ke kerja seterusnya (T4) |
| Borang `admin.backup_officer` | **keep** (sebahagian 09-06) | Tindakan agihan sudah berjalan |

### B3. Aliran kritikal — Permohonan Pentadbiran

Hari ini: Ketua Bahagian mengisi → diluluskan dalam `SpecApplicationController` → **tamat**.
Hanya `admin.backup_officer` bertindak (`Officer/SpecApplicationController.php:612` →
`BackupOfficer::agih`). Untuk `admin.pengguna`, `admin.peranan`, `admin.permintaan_akses`,
`admin.konfigurasi` pentadbir tidak tahu bahawa kerja seterusnya ada di skrin lain, dan tiada
tanda permohonan itu selesai. Ini jurang aliran, bukan jurang fungsi.

### B4. Kualiti kod yang kelihatan pada pengguna

- **98** `style="…"` dalam 7 halaman (Config 20, Access 20, Audit 15, Integrations 13,
  Announcements 13, Users/Index 12, Users/History 5) — melanggar peraturan reka bentuk dan
  menyukarkan perubahan tema.
- **0** `t()` pada semua halaman ADMIN; mesej flash dalam `UserController` (7) dan
  `SystemConfigController` (1) belum melalui `__()`. Portal BM|EN memberi gambaran separuh
  terjemahan.

---

## C. Peluang

**Dipermudah.** Empat kumpulan tugas menggantikan empat kumpulan bercampur; rekod dan alat
projek keluar daripada laluan harian pentadbir.

**Digabung.** «Carta Organisasi» dan «Profil Saya» berpindah ke menu akaun — ia bukan
pentadbiran sistem. Laporan audit kekal satu skrin dengan satu nama.

**Dibuang.** Catatan status lapuk; istilah RBAC/SLA pada muka pengguna; kad statistik yang
tidak menjawab "apa perlu saya buat" sebagai kandungan utama halaman modul.

**Diotomatik (kemudian, bukan sekarang).** Pautan "Langkah seterusnya" selepas kelulusan
dibina dahulu; pelaksanaan automatik menunggu jawapan DOA (S-071) dan keputusan K-.

**Kekal kerana sudah berfungsi.** Matriks kebenaran dan `Navigasi::boleh` (keselamatan di
pelayan, bukan paparan), eksport audit, senarai data rujukan, zon penguatkuasaan, ujian
sedia ada (66 lulus / 1 dilangkau / 0 gagal, 1001 assertion).

---

## D. Struktur dicadangkan

### D1. Pokok IA — sebelum

```
Pentadbiran Sistem
├─ SUB-MODUL
│  ├─ Pengurusan Pengguna · Kawalan Akses (RBAC) · Konfigurasi Sistem
│  ├─ Jejak Audit · Permohonan Pentadbiran
├─ DATA
│  ├─ Data Rujukan · Zon Penguatkuasaan
│  ├─ Syarikat · Produk · Laporan        ← kerja modul lain
├─ SISTEM
│  ├─ Integrasi · Pustaka Seni Bina
│  ├─ Pengumuman
└─ PROJEK PROTOTAIP
   └─ Kemajuan Projek · Soalan Bengkel · Studio Dokumen   ← alat dalaman
```

### D2. Tiga pilihan (dirender: `projects/mylrmp/02-design/admin/menu-options.html`)

- **A — Empat kumpulan tugas.** 10 item. Rekod keluar ke modul masing-masing; alat projek di
  laci Super Admin. Paling ringkas, kerja pemindahan pautan paling besar.
- **B — Empat kumpulan + Rekod (cadangan).** 13 item, 5 kumpulan. Tiada pautan hilang;
  rekod berkumpul; alat projek diasingkan.
- **C — Enam tugas + «Lagi».** 6 item kelihatan; selebihnya di bawah satu kumpulan boleh cari.
  Paling pendek, risiko item jarang tidak ditemui.

**Cadangan: B.** Ia memenuhi matlamat tanpa memindahkan rekod keluar sebelum modul sasaran
memautkannya. A boleh menyusul sebagai langkah kedua.

### D3. Nama seragam (T2)

| Sekarang | Satu nama | Nota |
|---|---|---|
| Jejak Audit · Log Audit · Log Aktiviti dan Jejak Audit | **Log Audit** | SRS kekal nama rasmi |
| Pengurusan Pengguna · Pengguna · Pengguna Sistem | **Pengguna** | — |
| Kawalan Akses (RBAC) | **Hak Akses** | «RBAC» hanya dalam nota pembangun |
| Konfigurasi Sistem | **Tetapan Sistem** | — |
| tempoh SLA | **Tempoh Proses** | — |
| Integrasi | **Integrasi Sistem** | — |
| Pustaka Seni Bina | **Pustaka Sistem** (Super Admin) | — |

---

## E. Pelan keutamaan (cadangan, disusun)

| # | Masalah | Peranan | Punca | Cadangan | Faedah | Kesan | Usaha | Bukti | Keyakinan | Risiko |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | Menu bercampur | Pentadbir | IA | Pilih B: 4 kumpulan + Rekod; alat projek di laci | Kerja harian 13 item dalam 5 kumpulan | Sederhana | Kecil (`mylrmp-modules.php`, `Navigasi`) | B1 | Tinggi | `NavigasiTest` mesti dikemas |
| R2 | Tiga nama satu skrin | Semua | Wording | Jadual D3, satu nama di menu/tajuk/breadcrumb | Tiada kekeliruan | Rendah | Kecil | B1/2 | Tinggi | Terjemahan EN ikut |
| R3 | Skrin tidak menjawab 3 soalan | Pentadbir baharu | Copy | T3: ayat tujuan + keadaan + langkah pada 8 skrin | 5 kerja tanpa bantuan | Tinggi | Sederhana | B2 | Tinggi | — |
| R4 | Selepas lulus tiada langkah | Ketua Bahagian, Pentadbir | Aliran | Pautan «Langkah seterusnya» + tanda selesai | Aliran tertutup tanpa tukar peraturan | Sederhana | Sederhana | B3 | Tinggi | Auto-apply tertakluk S-071 |
| R5 | Keadaan dan pengesahan tidak seragam | Semua | Komponen | 4 keadaan setiap skrin; sahkan tindakan tak boleh undur | Kesilapan berkurang | Sederhana | Sederhana | B2 | Tinggi | — |
| R6 | 09-04/05/08 tiada | Pentadbir | Fungsi | T6 penuh (pilihan A) atas model Syafiq | Tetapan lengkap | Tinggi | Besar | A | Sederhana | Bergantung 12-20 |
| R7 | 98 gaya sebaris, 0 `t()` | Penyelenggara | Kod | T7: kelas `app.css`, `t()` + `en.json`, `__()` | Tema & dwibahasa | Sederhana | Sederhana | B4 | Tinggi | Regresi visual |

Urutan: R1 → R2 → R3 → R5 → R4 → R7 → R6 (R6 selari selepas model tiba).

---

## F. Pengesahan

**Baseline (14 Dis 2026, `andrew_dev`):**

- Ujian ADMIN + `NavigasiTest`: **66 lulus / 1 dilangkau / 0 gagal** — 1001 assertion, 64.7 s.
- Navigasi: 6 kad + 19 tab = **25** item, 4 kumpulan bercampur.
- Gaya sebaris: **98** dalam 7 fail. `t()`: **0** pada 8 halaman ADMIN.
- Halaman modul tidak memaparkan Permohonan yang menunggu.

**Kriteria berjaya (diukur):**

| Ukuran | Sasaran | Cara |
|---|---|---|
| Item nav pentadbir | 25 → 13 (B) | `php artisan tinker config('mylrmp-modules.admin')` |
| Nama berbeza bagi satu skrin | 3 → 1 | semakan menu/tajuk/breadcrumb |
| Lima kerja tanpa bantuan | 5/5 | ujian kawalan dengan akaun baharu |
| Skrin dengan 4 keadaan | 8/8 | senarai semak T5 |
| `style="…"` baharu | 0 | `grep -c 'style="'` |
| Teks baharu melalui `t()` | 100% | semakan kod + `en.json` |
| Ujian | tiada regresi | `php artisan test` (ADMIN + Navigasi) |
| `vue-tsc` | tiada ralat baharu | `typescript@5.9.3` |
| Lebar | 1440 / 960 / 390 tanpa skrol sisi | tangkap layar 3 lebar |

**Bagaimana diuji.** Setiap skrin diubah: tangkap layar sebelum/selepas (1440/960/390) →
berjalan sebagai peranan sebenar dari Papan Pemuka tanpa menaip URL → 5 kerja dijalankan pada
akaun baharu → QA tiga larian bersih berturut-turut (mana-mana gagal/flaky/dilangkau
menetapkan semula kiraan) → serahan kepada Irfan untuk semakan.

---

## Lampiran — keputusan yang menunggu

1. **T1:** pilih A / B / C (cadangan B).
2. **T2:** sahkan jadual D3 (cadangan seperti di atas).
3. **Permohonan Pentadbiran:** kekal di bawah «Pengguna dan akses» (cadangan) atau kumpulan sendiri.
4. **T6:** pilihan A diterima; model data Syafiq diperlukan sebelum **12-20**.
5. **S-071** (kelulusan automatik) kekal terbuka; T4 hanya pautan + tanda selesai.
