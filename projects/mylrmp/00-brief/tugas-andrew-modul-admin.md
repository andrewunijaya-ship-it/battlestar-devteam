# Tugasan: Lengkapkan dan permudahkan modul ADMIN (Pentadbiran Sistem)

Salam sejahtera, Andrew.

Terima kasih kerana sudi mengambil tugasan ini. Dokumen ini menerangkan objektif, keadaan semasa modul ADMIN
dalam MyLRMP, senarai kerja mengikut keutamaan, kriteria penerimaan dan rujukan. Jika ada yang kurang jelas,
sila tanya Irfan.

- Disediakan oleh: Irfan
- Tarikh: 14 Disember 2026
- Cadangan tarikh siap: 31 Disember 2026 (semakan pertengahan pada 22 Disember 2026)

## 1. Objektif

Modul ADMIN (SRS Modul 9, dalam portal pegawai di bawah «Pentadbiran Sistem») mesti **lengkap** dan **mudah
difahami** oleh pentadbir DOA tanpa latihan panjang. Pentadbir yang membuka mana-mana skrin ADMIN patut tahu
dalam pandangan pertama:

1. skrin ini untuk apa,
2. apa keadaannya sekarang, dan
3. apa yang perlu dia buat seterusnya (atau bahawa tiada tindakan diperlukan).

Arah UX mengikut kemahiran `flowline` dan peraturan «Every screen» dalam `CLAUDE.md` repo: label yang jelas,
aliran yang lancar, keadaan kosong, ralat, sedang memuat dan tiada kebenaran, serta teks bantuan ringkas.

## 2. Keadaan semasa

### 2.1 Fungsi SRS dan status dalam prototaip

Sumber: `docs/data/srs-v2/09-admin.json`, `config/mylrmp-modules.php` (kunci `admin`).

| Fungsi SRS | Skrin / laluan | Status |
|---|---|---|
| 09-01 Pengurusan Pengguna | `/pegawai/pengguna` → `resources/js/Pages/Officer/Users/{Index,Show,History}.vue`, `app/Http/Controllers/Officer/UserController.php` | Ada (daftar, peranan, jawatan, aktif/nyahaktif, set semula kata laluan, sejarah log masuk, Super Admin masuk sebagai akaun lain K-1269) |
| 09-02 Kawalan Akses | `/pegawai/kawalan-akses` → `Pages/Officer/Access/Index.vue`, `AccessControlController.php` | Ada (peranan, matriks kebenaran, kesan perubahan) |
| 09-03 Senarai Pilihan Rujukan | `/pegawai/data-rujukan/{set?}` → `Pages/Officer/DataRujukan/Index.vue`, `app/Support/Admin/DataRujukan.php` | Ada |
| 09-04 Konfigurasi Notifikasi (templat) | Tiada skrin | **Belum dibina** |
| 09-05 Parameter Tempoh dan SLA | `/pegawai/konfigurasi` → `Pages/Officer/Config/Index.vue`, `SystemConfigController.php` | **Separa**: hanya had saringan, tempoh kuiri RACUN dan tiga nombor e-IKLAN |
| 09-06 Backup Officer dan Agihan Semula | Borang `admin.backup_officer` (Permohonan Pentadbiran), `app/Support/Admin/BackupOfficer.php` | Separa: hanya tugasan label RACUN dan kes penguatkuasaan dipindahkan |
| 09-07 Log Aktiviti dan Jejak Audit | `/pegawai/audit` → `Pages/Officer/Audit/Index.vue`, `AuditController.php` | Ada, termasuk eksport (`/pegawai/audit/eksport`). Catatan «Eksport laporan audit belum ada» dalam `config/mylrmp-modules.php` sudah lapuk |
| 09-08 Konfigurasi Kadar Fi | Tiada skrin | **Belum dibina** |
| Lain-lain | Zon Penguatkuasaan `/pegawai/zon-penguatkuasaan`, Integrasi `/pegawai/integrasi`, Pengumuman `/pegawai/pengumuman` | Ada |

Panel lama Filament `/admin` dan konsol `/console` sudah dibersarakan (K-001). Kedua-duanya hanya menghantar
pengguna ke Pentadbiran Sistem (`app/Http/Middleware/PentadbiranLama.php`). Jangan bina apa-apa di sana.

### 2.2 Perkara yang mengelirukan pengguna (hasil semakan kod)

1. **Menu bercampur.** Tab modul ADMIN (`config/mylrmp-modules.php`, `extra_tabs`) mencampurkan tetapan sebenar
   dengan alat projek prototaip (Kemajuan Projek, Soalan Bengkel, Studio Dokumen, Pustaka Seni Bina), rekod
   (Syarikat, Produk, Laporan) dan perkara peribadi (Profil Saya, Carta Organisasi). Pentadbir sukar mencari
   tetapan yang dia perlukan.
2. **Nama tidak seragam.** Satu perkara mempunyai beberapa nama:
   - menu «Jejak Audit», tajuk halaman «Log Audit», SRS «Log Aktiviti dan Jejak Audit»;
   - menu «Pengurusan Pengguna», tab «Pengguna», tajuk halaman «Pengguna Sistem»;
   - «Kawalan Akses (RBAC)» dan «tempoh SLA» ialah istilah teknikal bagi pengguna biasa.
3. **Permohonan yang diluluskan tidak membawa ke mana-mana.** Borang Permohonan Pentadbiran
   (`config/mylrmp-spec-apps.php`: `admin.pengguna`, `admin.peranan`, `admin.konfigurasi`,
   `admin.permintaan_akses`, `admin.keperluan_konfigurasi`) boleh diluluskan, tetapi selepas lulus tiada apa-apa
   berlaku dan tiada pautan ke skrin untuk melaksanakannya. Hanya `admin.backup_officer` bertindak
   (`SpecApplicationController.php:612`). Pentadbir tidak tahu langkah seterusnya.
4. **Gaya sebaris.** Banyak `style="…"` dalam halaman ADMIN, bertentangan dengan peraturan reka bentuk
   (gunakan kelas `app.css`): Config 20, Access 17, Audit 14, Integrations 13, Announcements 13,
   Users/Index 12, Users/History 5.
5. **Belum dwibahasa.** Hampir semua teks ADMIN belum melalui `t()` (contoh: Users/Show, Config, DataRujukan,
   ZonPenguatkuasaan: 0). Mesej flash dalam `SystemConfigController.php` dan `UserController.php` belum melalui
   `__()`.

### 2.3 Perkara yang DOA belum jawab [?]

Jangan bina andaian sebagai fakta. Soalan ini masih terbuka dalam `docs/data/srs-v2/soalan.json`:

- [?] Siapa meluluskan akaun pegawai baharu dan perubahan peranan (S-069), dan sama ada kelulusan dibuat terus dalam MyLRMP (S-071).
- [?] Siapa meluluskan perubahan tempoh proses (S-072); sama ada permohonan yang sedang berjalan ikut nilai fi atau tempoh lama (S-136).
- [?] Nilai rujukan yang sudah digunakan boleh disorok tanpa dipadam (S-135).
- [?] Agihan semula automatik dan nasib tugasan apabila pegawai ganti dilantik atau tamat (S-073, S-074, S-249).
- [?] Pentadbir pusat atau pentadbir setiap bahagian (S-250); seorang pegawai boleh memegang lebih satu peranan (S-251, S-811).
- [?] Kelulusan Ketua Bahagian sebelum log audit dieksport (S-252); log aktiviti turut memaparkan tindakan setiap borang (S-653).

Jika skrin perlu memilih satu cara sebelum DOA menjawab, pilih cara paling ringkas, tulis «[?] menunggu S-xxx»
dalam nota kerja, dan maklumkan Irfan. Soalan perniagaan baharu dimasukkan ke `soalan.json`, bukan ditanya
kepada pengguna.

## 3. Senarai tugasan (ikut keutamaan)

**T1. Susun semula menu Pentadbiran Sistem** (keutamaan tinggi)
- Kumpulkan tab mengikut kerja pentadbir: Pengguna dan akses, Tetapan sistem, Data rujukan, Log dan audit.
- Asingkan alat projek prototaip (Kemajuan Projek, Soalan Bengkel, Studio Dokumen, Pustaka Seni Bina) ke
  kumpulan sendiri yang hanya dilihat Super Admin.
- Fail utama: `config/mylrmp-modules.php` (kunci `admin`), `app/Support/Navigasi.php`.
- Ini mengubah arah halaman: **tunjukkan 2 atau 3 pilihan yang sudah dirender kepada Irfan dahulu**, dan bina
  pilihan yang dipilih. Jangan tambah menu atas baharu.

**T2. Seragamkan nama dan gunakan perkataan biasa** (keutamaan tinggi)
- Satu nama bagi satu perkara, sama di menu, tajuk halaman, breadcrumb dan pautan (contoh: pilih satu antara
  «Jejak Audit» dan «Log Audit»).
- Ganti istilah teknikal: «RBAC», «SLA» dan seumpamanya, dengan perkataan harian.
- Kemas kini catatan status lapuk (`Audit`: eksport sudah ada) dalam `config/mylrmp-modules.php`.

**T3. Pandangan pertama setiap skrin ADMIN** (keutamaan tinggi)
- Setiap skrin (Pengguna, Akses, Konfigurasi, Data Rujukan, Audit, Zon, Integrasi, Pengumuman) menyatakan
  tujuannya dalam satu ayat, keadaannya, dan tindakan seterusnya.
- Halaman utama modul memaparkan perkara yang menunggu pentadbir, contohnya Permohonan Pentadbiran yang belum
  diproses.

**T4. Selepas permohonan lulus, tunjukkan langkah seterusnya** (keutamaan sederhana-tinggi)
- Bagi `admin.pengguna`, `admin.peranan`, `admin.permintaan_akses` dan `admin.konfigurasi`: selepas lulus,
  paparkan «Langkah seterusnya» dengan pautan terus ke skrin yang betul (akaun pengguna, Kawalan Akses atau
  Konfigurasi), dan tandakan permohonan selesai apabila perubahan dibuat.
- Sama ada perubahan dibuat automatik selepas lulus ialah soalan DOA [?] (S-071). Buat pautan dahulu.

**T5. Keadaan skrin dan tindakan** (keutamaan sederhana)
- Keadaan kosong, ralat, sedang memuat dan tiada kebenaran pada setiap skrin, setiap satu menyatakan apa yang
  berlaku dan apa perlu dibuat.
- Setiap butang menunjukkan ia sedang berjalan, mengesahkan kejayaan atau menerangkan kegagalan.
- Pengesahan sebelum tindakan yang tidak boleh diundur: nyahaktif akaun, padam peranan, padam nilai rujukan.
- Teks bantuan ringkas di sebalik ikon (i) di sebelah label medan, bukan perenggan panjang.

**T6. Skrin Konfigurasi: tempoh proses, kadar fi dan templat notifikasi** (keutamaan sederhana; bergantung pada Syafiq)
- Syafiq menyediakan model data dan servis bagi tempoh proses (09-05), kadar fi (09-08) dan templat
  notifikasi (09-04). Andrew membina skrinnya di atas model itu.
- Mulakan dengan tempoh proses dan kadar fi; templat notifikasi jika masa mencukupi.
- Persetujuan antara muka data dengan Syafiq dalam minggu pertama.

**T7. Kemaskan kod skrin ADMIN** (keutamaan sederhana)
- Pindahkan semua `style="…"` ke kelas dalam `resources/css/app.css`.
- Balut teks yang dipaparkan dengan `t('…')` dan tambah terjemahan Inggeris dalam `resources/lang/en.json`;
  mesej flash melalui `__()` dengan `:slot`.
- Semak komponen sedia ada dalam `resources/js/Components` sebelum menulis markup baharu.

## 4. Kriteria penerimaan

- [ ] Pentadbir baharu boleh mencari dan menyelesaikan lima tugas ini tanpa bantuan: daftar pegawai, ubah
      peranan, nyahaktif akaun, tambah nilai rujukan, cari log tindakan seorang pengguna.
- [ ] Setiap skrin ADMIN menyatakan tujuan, keadaan dan tindakan seterusnya dalam pandangan pertama.
- [ ] Satu nama bagi setiap perkara di menu, tajuk dan pautan; tiada istilah teknikal yang tidak diterangkan.
- [ ] Keadaan kosong, ralat, sedang memuat dan tiada kebenaran ada pada setiap skrin; tindakan yang tidak
      boleh diundur meminta pengesahan.
- [ ] Item menu hanya dipaparkan kepada akaun yang boleh membukanya (`Navigasi::boleh`, `Navigasi::bolehBuka`);
      `NavigasiTest` lulus.
- [ ] Ujian ADMIN sedia ada lulus: `AddUserTest`, `AdminAliranTest`, `AdminKebenaranTest`, `KawalanAksesTest`,
      `DataRujukanTest`, `SystemConfigTest`, `UserLifecycleTest`, `ZonPenguatkuasaanTest`,
      `SuperAdminMasukSebagaiTest`, `AuthAuditTest`; ujian baharu bagi tingkah laku baharu.
- [ ] `vue-tsc` tidak menambah ralat baharu (pasang `typescript@5.9.3` dahulu; lihat `CLAUDE.md`).
- [ ] Disemak dalam pelayar pada lebar desktop dan 390px: tiada skrol ke tepi, fokus papan kekunci kelihatan,
      setiap input ada label, kontras teks sekurang-kurangnya 4.5:1.
- [ ] Tiada `style="…"` baharu; teks baharu melalui `t()` dengan terjemahan Inggeris.
- [ ] Tangkapan skrin sebelum dan selepas bagi setiap skrin yang diubah, dihantar kepada Irfan untuk semakan.

## 5. Rujukan

- `CLAUDE.md` (akar repo): peraturan reka bentuk, bahasa, «Every screen» dan «Done».
- `docs/pembangun/` (terutama bab 3 Antara muka dan bab 7 Keputusan pasukan). Jangan bawa balik pilihan yang
  sudah ditolak dalam bab 7.
- `docs/data/srs-v2/09-admin.json`: fungsi, proses P1–P5, aktor dan isu terbuka modul ADMIN.
- `docs/data/srs-v2/keputusan.json` (K-NNN) dan `soalan.json` (S-NNN).
- `.claude/skills/mylrmp-ba/bina-skrin-aliran.md`: senarai semak skrin bagi setiap langkah aliran.
- Kemahiran `flowline`: arah UX dan UI.

## 6. Cara bekerja

- Kerja dibuat dalam cabang sendiri daripada `irfan_dev`. Serahkan kepada Irfan untuk semakan selepas setiap
  tugasan besar (T1 dan T2 dahulu).
- Selaras dengan Syafiq bagi T6.
- Sebarang perubahan peraturan perniagaan perlu keputusan K- baharu; bincang dengan Irfan dahulu.

Terima kasih, Andrew. Semoga dipermudahkan.
