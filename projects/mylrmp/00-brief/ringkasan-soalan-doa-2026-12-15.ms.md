| Medan | Nilai |
|---|---|
| Tajuk | Ringkasan Soalan DOA — 496 soalan terbuka dalam `soalan.json` |
| Projek | mylrmp (MyLRMP2) |
| Jenis dokumen | ringkasan data + cadangan tindakan |
| Versi | 0.1 |
| Tarikh | 15 Disember 2026 |
| Penyedia | Andrew (BattleStar Workforce) — untuk Irfan |
| Sumber | `docs/data/srs-v2/soalan.json` (707 soalan), disemak 15 Dis 2026 |

---

## 1. Fakta ringkas

| Perkara | Nilai |
|---|---|
| Jumlah soalan | **707** (S-001 … S-888, id tidak diguna semula) |
| **Terbuka** | **496 (70%)** |
| Diputuskan | 211 (30%) |
| Ditanda **penting** antara yang terbuka | **88** |
| Tiada pilihan jawapan (jawapan bertulis) | 89 |
| Ada pautan terus ke skrin prototaip | 458 |
| Soalan terbuka tanpa pemilik unit | 0 — setiap satu ada `untuk` |
| Jawapan direkod dalam DB demo setakat ini | 0 |
| Salinan kedua | `resources/data/srs-soalan.json` — 707 id sama |

Mekanisme: soalan terbuka dipapar di halaman **`/soalan`** (portal pegawai / syarikat), pegawai DOA
atau syarikat menjawab di situ (pilihan / «Lain-lain» / «Tidak pasti»), jawapan ditarik dengan
`php artisan mylrmp:soalan`, kemudian pasukan BA membina perubahan dan menanda soalan **diputuskan**
dengan rujukan keputusan `K-NNN`. Halaman `/soalan` hanya hidup bila `maklum-balas.aktif` (mod
semakan prototaip).

## 2. Pecahan mengikut modul (terbuka)

| Modul | Terbuka | Jumlah | Penting | Bahagian terbuka terbanyak |
|---|---:|---:|---:|---|
| RACUN | 130 | 246 | 13 | Borang A Pendaftaran Racun 50 · e-Variasi 19 · Penilaian teknikal 12 · Saringan 8 |
| iSURVEILLANCE | 83 | 90 | 15 | Risikan 8 · Pendakwaan 6 · Pemeriksaan premis 5 · Pasukan operasi 5 · e-Siasat 5 |
| eLESEN | 43 | 43 | 12 | Lesen PCO 5 · Peperiksaan 4 · Surat kebenaran 2 · Peperiksaan dalam talian 2 |
| eIMPORT | 42 | 50 | 6 | Surat Sokongan Eksport 6 · Notifikasi Rotterdam 5 · Pertanyaan awal bioaktif 4 |
| iSERVICES | 40 | 41 | 11 | Mesyuarat 8 · Laporan KPI negeri 4 · Khidmat nasihat 4 · Aduan 4 |
| iMONITORING | 36 | 65 | 7 | Pemantauan selepas pendaftaran 7 · Tempoh proses 4 · Laporan kes keracunan 3 |
| BAJA | 31 | 40 | 7 | Pendaftaran baharu 4 · Skop modul 3 · Pendaftaran semula 3 · Pembatalan 3 |
| ADMIN | 28 | 28 | 6 | Log masuk 3 · Pegawai ganti 3 · Akaun syarikat 3 · Pengurusan Pengguna 3 |
| eIKLAN | 18 | 39 | 3 | Kelulusan iklan 3 · Sijil kelulusan 2 · Tempoh proses 2 |
| MOBILE | 17 | 26 | 3 | Harga baja awam 2 · Hubungan antara proses 2 |
| UMUM | 16 | 18 | 5 | Log masuk pegawai · Klasifikasi data · Simpanan rekod · Pemindahan data lama |
| eLAB | 12 | 21 | 0 | Cerakinan sampel penguatkuasaan 4 · Perakuan Cerakinan 2 |

Nota: **eLESEN 43/43 dan ADMIN 28/28 belum ada satu pun diputuskan** — dua modul ini paling tertunggak.

## 3. Pecahan mengikut unit pemilik (yang terbuka)

| Unit (`untuk`) | Terbuka | Antaranya penting |
|---|---:|---:|
| Seksyen Pendaftaran dan Pematuhan | 142 | 32 |
| Unit Penyiasatan | 89 | 15 |
| Ketua Bahagian | 64 | 18 |
| Unit Pemantauan dan Import | 53 | 9 |
| Unit Efikasi | 46 | 4 |
| Unit Pelabelan Produk | 23 | 3 |
| Unit Residu | 20 | 0 |
| Unit Pengiklanan dan Informasi | 18 | 3 |
| Seksyen Penilaian Teknikal | 14 | 1 |
| Unit Spesifikasi | 6 | 0 |
| Ahli Cerakinan · Ketua Unit BPM · Ketua Seksyen BPM · Unit Toksikologi | 4 setiap satu | 0 |
| Setiausaha Lembaga | 4 | 2 |
| Pentadbir e-Warta | 3 | 1 |
| Help Desk | 2 | 0 |
| Pendaftar · Ketua Seksyen Penguatkuasaan · Ketua Seksyen Pelesenan | 1 setiap satu | 0 |

(6 soalan terbuka mempunyai dua atau tiga unit pemilik; jumlah baris 503 — 7 lebih daripada 496.)

## 4. ADMIN — 28 soalan terbuka (penting: 6)

| ID | Bahagian | Penting | Soalan (ringkas) |
|---|---|:-:|---|
| S-069 | Kelulusan akses | ● | Siapa meluluskan akaun pegawai baharu dan perubahan peranan? |
| S-071 | Kelulusan akses | | Adakah kelulusan membuka akaun dibuat terus dalam MyLRMP (bukan melalui surat/e-mel)? |
| S-072 | Tetapan tempoh proses | | Siapa meluluskan perubahan tempoh proses dalam sistem? |
| S-070 | Log masuk | | Perlukah pegawai kod kedua (OTP e-mel) setiap kali log masuk? |
| S-852 | Log masuk · MFA | ● | Perlukah MFA diwajibkan bagi setiap akaun syarikat dan akaun luar? |
| S-853 | Log masuk · saluran kod | | Kod pengesahan melalui saluran mana: e-mel, aplikasi pengesah atau SMS? |
| S-073 | Pegawai ganti | | Tugasan diagih semula automatik jika pegawai tidak aktif beberapa hari? |
| S-074 | Pegawai ganti | | Bila pegawai ganti dilantik, tugasan sedang diproses turut pindah? |
| S-249 | Pegawai ganti | | Bila tarikh tamat tiba, pelantikan tamat sendiri dan tugasan kembali? |
| S-129 | Akaun syarikat | ● | Syarikat daftar sendiri boleh terus memohon, atau akaun perlu disahkan pegawai? |
| S-677 | Akaun syarikat · ejen | ● | Selepas pemilik menambah ejen, DOA perlu mengesahkan ejen itu? |
| S-679 | Akaun syarikat · ejen daftar sendiri | | Ejen boleh daftar akaun sendiri dan mewakili syarikat? |
| S-810 | Pengurusan Pengguna · Pemerhati | | Pemerhati (contoh Ketua Operasi) patut dimaklumkan apabila ada tugasan? |
| S-811 | Pengurusan Pengguna · dua peranan | | Boleh pegang dua peranan yang saling menyemak (RO + Ketua Seksyen)? |
| S-812 | Pengurusan Pengguna · akaun TPR | | Akaun TPR (Jabatan Peguam Negara) boleh pegang peranan lain? |
| S-523 | Pengurusan pengguna dan akses | | Champion Modul, Pengarah, Pentadbir Bisnes perlu peranan sendiri? |
| S-251 | Peranan pegawai | | Boleh pegang lebih daripada satu peranan sekali gus? |
| S-250 | Skop pentadbir | ● | Pentadbir bahagian urus akaun bahagiannya sahaja, atau satu pentadbir pusat? |
| S-247 | Tutup akaun pegawai | ● | Akaun ditutup selepas Ketua Bahagian lulus, atau terus oleh Pentadbir? |
| S-248 | Set semula kata laluan | | Pegawai terlupa kata laluan: siapa boleh menetapkannya semula? |
| S-135 | Data Rujukan | | Nilai rujukan yang sudah digunakan boleh disorok atau dipadam? |
| S-136 | Konfigurasi · Fi dan tempoh | | Kadar fi / had hari diubah: permohonan sedang diproses ikut nilai lama? |
| S-253 | Tempoh langkah pentadbiran | | Berapa hari bekerja paling lama bagi setiap langkah pentadbiran? |
| S-252 | Eksport log dan data | | Perlu kelulusan Ketua Bahagian dahulu sebelum eksport log audit? |
| S-653 | Hubungan antara proses · log aktiviti | | Log aktiviti ADMIN patut papar juga tindakan borang modul lain? |
| S-716 | Senarai syarikat | | Siapa boleh lihat senarai penuh syarikat (telefon, e-mel wakil)? |
| S-869 | Jawatan dan carta organisasi | | Unit Pemantauan & Import dan Unit Pengiklanan di bawah seksyen mana? |
| S-880 | Jawatan dan carta organisasi | | Ketua Seksyen Pelesenan perlu meluluskan apa-apa, atau hanya memantau? |

### 4.1 Kaitan dengan tugasan ADMIN (T1–T7)

| Tugasan | Soalan | Kesan jika belum dijawab |
|---|---|---|
| T6 slaid 09-05 (tempoh proses) | S-072 (siapa luluskan perubahan), S-136 (nilai lama vs baharu), S-253 (had hari setiap langkah) | Skrin Tetapan Sistem lambat; nilai lalai perlu dipilih sendiri |
| T6 slaid 09-08 (kadar fi) | S-136 | Sama seperti di atas |
| T6 slaid 09-04 (templat notifikasi) | **Tiada soalan ADMIN khusus** — hanya S-810 (Pemerhati dimaklumkan?) | Perlu tulis soalan baharu (§6) |
| T1 (menu) | S-250 (skop pentadbir), S-523 (peranan khas) | Tapisan «Alat projek» dan peranan khas belum diputuskan |
| T4 (langkah seterusnya) | S-071 (kelulusan dalam MyLRMP), S-252 (kelulusan sebelum eksport) | Kad «Langkah seterusnya» belum tahu sama ada kelulusan berlaku dalam sistem |
| T5 (keadaan kosong / padam) | S-135 (sorok vs padam nilai rujukan) | Butang «Padam» dikekalkan sementara |

## 5. Duplikat dalam senarai terbuka (cadang gabung)

| Kumpulan | ID | Soalan |
|---|---|---|
| 1 | S-238, S-743 | Berapa hari bekerja paling lama bagi setiap langkah pendaftaran… |
| 2 | S-181, S-739 | …setiap langkah permohonan… |
| 3 | S-187, S-740 | …setiap langkah permit import… |
| 4 | S-214, S-741, S-742 | …setiap langkah pemantauan… |

8 soalan lebihan daripada 4 kumpulan teks yang sama; elok digabungkan supaya DOA tidak menjawab dua kali.

## 6. Cadangan tindakan

1. **Batch penting dahulu (88).** Hantar melalui Irfan kepada empat unit yang memegang 74 daripada 88:
   Seksyen Pendaftaran dan Pematuhan (32), Ketua Bahagian (18), Unit Penyiasatan (15),
   Unit Pemantauan dan Import (9). Baki 14 bertaburan di 6 unit.
2. **ADMIN — 6 penting + 4 soalan T6** (S-069, S-129, S-247, S-250, S-677, S-852 + S-072, S-136, S-253,
   S-071/S-135). Sesuai dibawa ke semakan pertengahan 22 Dis dengan Irfan.
3. **Tulis soalan 09-04 (templat notifikasi).** Cadangan teks (untuk disemak BA sebelum masuk `soalan.json`):
   *«Bila templat notifikasi diubah (contohnya e-mel kelulusan), adakah notifikasi yang sudah dihantar
   kekal seperti asal atau ditulis semula dengan templat baharu?»* — pemilik: Ketua Bahagian / Pentadbir Sistem.
4. **Gabung 4 kumpulan duplikat** (§5) dan **semak `sekarang` soalan lapuk** — laporan paparan 4 Nov
   menyebut S-053, S-223, S-224 (eLESEN, peperiksaan) sudah lapuk; belum disemak semula.
5. **eLESEN (43) dan ADMIN (28)** belum ada satu pun diputuskan — dua modul paling tertunggak; elok
   dijadikan fokus batch kedua selepas 88 penting.

## 7. Apa yang belum dibuat

- `soalan.json` **tidak diubah** dalam kerja ini: tiada penggabungan duplikat, tiada penutupan soalan,
  tiada penambahan soalan 09-04 — cadangan sahaja (§5–§6).
- Tiada jawapan pegawai direkodkan dalam pangkalan data demo (0 baris), jadi tiada analisis jawapan.
- Angka diambil sekali pada 15 Dis 2026 daripada `soalan.json`; jika fail itu dikemas kini, kiraan di
  sini perlu diulang (skrip kiraan mudah: baca `soalan`, kira `status`).

---

Sumber kiraan: `docs/data/srs-v2/soalan.json` (707), `resources/data/srs-soalan.json` (707 id sama),
`app/Http/Controllers/Public/SoalanController.php` (halaman `/soalan`), `app/Console/Commands/SoalanTarik.php`
(`mylrmp:soalan`), `docs/laporan/2026-11-04-paparan.md` (nota soalan lapuk S-053/S-223/S-224).
