# ADMIN — buku kerja reka bentuk (T3 / T5 / T6 / T7)

Teman untuk `2026-12-14-strategi-admin.md`. Teks kerja dalam BM (konvensyen repo); ringkasan
keputusan untuk Andrew/Irfan ada di `00-ringkasan.zh.md`.

Status: draf untuk semakan sebelum kod. T1 (menu) dan T2 (nama) menunggu pilihan Irfan.

---

## T3 — Pandangan pertama setiap skrin

Setiap skrin: **ayat tujuan** (satu baris, kata kerja pengguna) → **keadaan** (chip status +
siapa bertindak) → **satu tindakan utama**. Teks di bawah ialah cadangan; BM jadi kunci `t()`.

### 1. Pengguna — `/pegawai/pengguna` (Index)

- Tujuan: «Daftar dan urus akaun pegawai: peranan, jawatan dan status.»
- Keadaan: «52 akaun · 3 menunggu tindakan» + «Tiada tindakan diperlukan daripada anda» bila sifar.
- Utama: «Daftar pengguna» (`btn-navy`). Sekunder: «Eksport senarai».
- Baris: nama · peranan · unit · status · tindakan. «Masuk sebagai» kekal, dengan pengesahan.
- Kosong: «Tiada akaun yang sepadan. Kosongkan carian atau daftar pengguna baharu.»
- Tiada kebenaran: «Akaun anda tiada kebenaran melihat pengguna. Hubungi Pentadbir Sistem.»

### 2. Pengguna — Show

- Tujuan: «Butiran akaun, peranan dan sejarah log masuk.»
- Keadaan: chip status akaun + «Aktif sejak …» / «Dinyahaktif pada … oleh …».
- Utama mengikut keadaan: «Ubah peranan» / «Nyahaktif akaun» (pengesahan) / «Aktifkan semula».
- Sejarah: 10 log masuk terakhir, pautan «Lihat semua» ke History.

### 3. Hak Akses — `/pegawai/kawalan-akses`

- Tujuan: «Tetapkan apa yang boleh dibuat oleh setiap peranan.»
- Keadaan: «44 peranan · 1 perubahan menunggu kelulusan».
- Utama: «Simpan perubahan» (aktif hanya bila ada perubahan); «Bandingkan dengan asal».
- Legenda matriks: satu ayat — «Baris ialah peranan, lajur ialah tindakan. Tanda biru = dibenarkan.»
- Amaran: perubahan peranan menjejaskan semua akaun dengan peranan itu (bilangan dipaparkan).

### 4. Tetapan Sistem — `/pegawai/konfigurasi`

- Tujuan: «Tetapan proses: tempoh, kadar fi dan templat pemberitahuan.»
- Keadaan: «3 daripada 5 kumpulan tetapan disediakan» (selepas T6: semua).
- Utama: «Simpan tetapan» per kumpulan (bukan satu butang besar untuk semua).
- Setiap medan: unit jelas (hari, RM), nilai asal dipaparkan, (i) satu ayat bantuan.

### 5. Data Rujukan — `/pegawai/data-rujukan/{set?}`

- Tujuan: «Senarai pilihan yang digunakan oleh borang dan menu.»
- Keadaan: «{set} · {n} nilai · {m} digunakan».
- Utama: «Tambah nilai»; baris digunakan: «Sorok» bukan «Padam» (S-135 terbuka — bina sorok sahaja).
- Kosong: «Tiada nilai lagi. Tambah nilai pertama.»

### 6. Log Audit — `/pegawai/audit`

- Tujuan: «Cari dan eksport tindakan pengguna pada data.»
- Keadaan: «{n} rekod untuk tapisan ini · eksport tersedia».
- Utama: «Eksport» (CSV) — buang catatan «belum ada» dalam config.
- Tapisan: pengguna, tarikh, jenis tindakan; «Tetapkan semula».

### 7. Zon Penguatkuasaan — `/pegawai/zon-penguatkuasaan`

- Tujuan: «Tetapkan negeri setiap zon dan ketuanya.»
- Keadaan: «6 zon · {n} negeri belum bertuan» (bila ada).
- Utama: «Tambah zon» / «Simpan» per zon. Bulan sabit Super Admin sahaja untuk sunting.

### 8. Integrasi — `/pegawai/integrasi`

- Tujuan: «Sistem luar yang bersambung dengan MyLRMP dan keadaannya.»
- Keadaan: chip «Bersambung / Simulasi / Tidak disediakan» — jujur tentang simulasi.
- Utama: «Uji sambungan» (bila ada); jika tiada, satu ayat «Tiada tindakan diperlukan».

### 9. Pengumuman — `/pegawai/pengumuman`

- Tujuan: «Mesej yang dipaparkan kepada pegawai di papan pemuka.»
- Keadaan: «{n} aktif · {m} dijadualkan».
- Utama: «Pengumuman baharu».

### 10. Permohonan Pentadbiran — `/pegawai/permohonan?module=admin`

- Tujuan: «Permohonan akses, konfigurasi dan backup officer yang menunggu keputusan.»
- Keadaan: «{n} menunggu · {m} selesai bulan ini».
- Utama: «Semak» → butiran → Lulus / Kuiri / Tolak (Tolak bertanya sebab).
- **Selepas lulus (T4):** kad «Langkah seterusnya»: pautan ke skrin berkenaan + «Tanda selesai»
  apabila perubahan dibuat. Tiada pelaksanaan automatik (S-071 terbuka).

---

## T5 — Keadaan dan pengesahan

### Matriks keadaan (mesti ada, setiap skrin)

| Skrin | Kosong | Ralat | Memuat | Tiada kebenaran | Baca sahaja |
|---|---|---|---|---|---|
| Pengguna Index | «Tiada akaun sepadan…» | «Senarai gagal dimuat. Cuba lagi.» | rangka baris (skeleton) | ayat + «Hubungi Pentadbir» | butang sorok |
| Pengguna Show | — | «Butiran gagal dimuat.» | skeleton | idem | semua tindakan sorok |
| Hak Akses | «Tiada peranan tersedia.» | «Matriks gagal dimuat.» | skeleton | idem | «Baca sahaja» |
| Tetapan | «Belum ada tetapan.» | «Tetapan gagal dimuat.» | skeleton | idem | medan disabled + nota |
| Data Rujukan | «Tiada nilai lagi.» | «Senarai gagal dimuat.» | skeleton | idem | tambah/sorok sorok |
| Log Audit | «Tiada rekod untuk tapisan ini.» | «Log gagal dimuat.» | skeleton | idem | eksport kekal |
| Zon | «Belum ada zon.» | «Zon gagal dimuat.» | skeleton | idem | sunting sorok |
| Integrasi | «Tiada integrasi dikonfigurasi.» | «Status gagal disemak.» | skeleton | idem | «Baca sahaja» |
| Pengumuman | «Tiada pengumuman.» | «Senarai gagal dimuat.» | skeleton | idem | butang sorok |

### Pengesahan sebelum tindakan tidak boleh diundur

| Tindakan | Dialog | Teks |
|---|---|---|
| Nyahaktif akaun | ya | «Nyahaktif {nama}? Akaun tidak boleh log masuk sehingga diaktifkan semula.» |
| Padam/sorok peranan | ya | «{peranan} digunakan oleh {n} akaun. Perubahan menjejaskan mereka.» |
| Padam nilai rujukan | ya | «{nilai} digunakan oleh {n} rekod. Sorok, jangan padam.» |
| Tukar peranan | ya | «{nama} akan mendapat kebenaran baharu serta-merta.» |

Setiap butang: keadaan «sedang menyimpan» (spinner + disabled), kejayaan = flash + chip
dikemas kini, kegagalan = ayat yang menyatakan apa yang tersimpan.

---

## T6 — Tetapan penuh (pilihan A: ketiga-tiga skrin)

Skop: 09-05 tempoh proses · 09-08 kadar fi · 09-04 templat pemberitahuan.
**Prasyarat:** model data + servis daripada Syafiq sebelum **20 Dis**. Tanpa itu skrin tidak
dibina atas jadual sementara (risiko dua punca kebenaran).

| Skrin | Kandungan | Gantung pada |
|---|---|---|
| Tempoh Proses | senarai proses → hari bekerja + kalendar; «berkuat kuasa mulai» | model tempoh + pengiraan |
| Kadar Fi | senarai fi → amaun RM, unit (setiap permohonan/km2/…), tahun | model fi + pengiraan |
| Templat Pemberitahuan | senarai templat → subjek + isi (slot `:nama`), pratonton | model templat + penghantaran |

Peraturan yang tidak boleh dicapai oleh UI: pengiraan, pengesahan tarikh berkuat kuasa dan
penghantaran mesti di servis Syafiq. Skrin hanya membaca/menulis melalui servis itu.

Jika model lewat 20 Dis: eskalasi kepada Irfan dengan dua pilihan (tangguh 09-08/09-04 ke
gelung kedua, atau terima skema draf bertanda `Cadangan`) — bukan dipotong senyap.

---

## T7 — Kemas kod dan dwibahasa

### 7.1 Gaya sebaris (98 → 0)

| Fail | Bilangan | Sasaran kelas |
|---|---|---|
| `Pages/Officer/Config/Index.vue` | 20 | `.card`, `.form-input`, `.tbl`, `.btn-*` |
| `Pages/Officer/Access/Index.vue` | 20 | `.tbl`, `.st-*`, `.btn-sekunder` |
| `Pages/Officer/Audit/Index.vue` | 15 | `.tbl`, `.pg-sub`, `.btn-sekunder` |
| `Pages/Officer/Integrations/Index.vue` | 13 | `.card`, `.st-*` |
| `Pages/Officer/Announcements/Index.vue` | 13 | `.card`, `.form-input` |
| `Pages/Officer/Users/Index.vue` | 12 | `.tbl`, `.btn-navy` |
| `Pages/Officer/Users/History.vue` | 5 | `.tbl` |
| **Jumlah** | **98** | — |

Kaedah: satu PR per kumpulan skrin; kelas baharu hanya di hujung `app.css` di bawah komen
`/* ADMIN (t1-t7) */`; tangkap layar sebelum/selepas setiap skrin.

### 7.2 Dwibahasa

- `t('Teks Melayu')` pada setiap teks yang dipaparkan; kunci BM, nilai EN dalam
  `resources/lang/en.json` (satu fail untuk pelayan + klien).
- Mesej flash: `__('…', ['slot' => …])` dalam `UserController` (7) dan
  `SystemConfigController` (1).
- Nama medan pengesahan baharu → `resources/lang/en/validation.php`.
- Jangan guna pemboleh ubah gelung bernama `t`.

### 7.3 Status pelaksanaan (andrew_dev)

Semua kerja T7 masuk terus ke `andrew_dev` (tiada cabang tugas kekal).

| Komit | Skop |
|---|---|
| `9a28c82b` | Tetapan Sistem — 20 gaya sebaris → kelas |
| `3c5a3b00` | Hak Akses — 20 gaya sebaris → kelas |
| `0d584752` | Log Audit, Integrasi, Pengumuman, Pengguna, Sejarah — 45 gaya sebaris → kelas (98 → 0) |
| `0cd18212` | `t()`: Tetapan Sistem, Hak Akses, Pengguna (+ dialog) — 70 kunci EN |
| `60229ae1` | `t()`: Log Audit (termasuk kad perlindungan + semakan) — 35 kunci EN |
| `11370526` | `t()`: Data Rujukan, Zon, Integrasi, Pengumuman, kad T4, Sejarah — 41 kunci EN |
| `2f825d06` | `__()`: `UserController` (5), `SystemConfigController` (2), `AccessControlController` (3) — 14 kunci EN |
| `f864fa0e` | Slot `t()` selamat-jenis + label medan Data Rujukan (kepala jadual, `data-label`, dialog) |
| `b22324af` | `__()`: 5 teks «Langkah seterusnya» T4 untuk rekod ADMIN; `t()`: halaman Sejarah Log Masuk (tajuk+sub dinamik, kad, keadaan kosong) — 16 kunci EN |

Disahkan: setiap skrin disemak pada 1440 dengan `bahasa=en` (tajuk, subtajuk, baris keadaan,
kepala jadual, keadaan kosong, dialog terjemah); `__()` disahkan melalui `tinker`
(`2 settings saved…`, `Permissions for … updated.`, `Account Ali suspended…`); suite ADMIN
hijau; `vue-tsc` tiada ralat baharu. Tangkapan: `02-design/admin/t7/*-en.png`.

### 7.4 Baki T7

**T7 ditutup pada 14 Disember 2026** (`b22324af`): gaya sebaris 98 → 0, semua skrin ADMIN dwibahasa
(termasuk dialog, keadaan kosong dan baris status), teks langkah T4 dan halaman Sejarah Log Masuk
melalui `__()`/`t()` dengan slot; suite ADMIN hijau (36 lulus / 1 langkau), `vue-tsc` kekal 37 ralat lama.

Di luar skop T7 (masih BM, sedar dan diterima):

1. Pilihan dropdown Data Rujukan (`Premis`/`Syarikat`/`Kedua-duanya`) — nilainya ialah kunci tersimpan,
   jadi label paparan tidak diterjemah.
2. `Modules/Show.vue` (halaman ringkasan modul, bukan skrin ADMIN) dan `SeniBina` (pustaka rujukan).
3. Nama medan pengesahan ditambah bila medan baharu diperkenalkan (`resources/lang/en/validation.php`).

