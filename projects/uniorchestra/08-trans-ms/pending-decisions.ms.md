# UniOrchestra — keputusan yang menunggu pemilik

- dikeluarkan 2026-12-10 oleh [Leader] · terpakai untuk Fasa 2 dan seterusnya
- peraturan yang dipatuhi: setiap item di bawah **ditahan**, bukan diteka. Kerja yang tidak bergantung padanya diteruskan.
- answer format: one line per item, e.g. `P1: yes` or `P3: flash + v4-pro`

## P1 — Ambil Postgres?

**Mengapa ia penting.** Pajakan dan keadaan kerja adalah betul dalam satu proses (terbukti: ketahanan
selepas mula semula, tamat tempoh, kemasukan semula ke baris gilir sekali). Fasa 3 meletakkan beberapa
pasukan pada beberapa hos terhadap satu orca; SQLite tidak dapat memberikan penguncian peringkat baris
merentas proses, jadi "sesuatu kerja dilaksanakan sekali" menjadi kebarangkalian dan bukannya jaminan.

**Pilihan.** (a) Ambil Postgres sebelum Fasa 3. (b) Kekalkan SQLite dan kekal satu proses (skala demo).

**Syor.** (a). Stor pajakan sudah berada di belakang protokol; kerjanya ialah satu penyesuai ditambah
migrasi, bukan penulisan semula.

**Ditahan sementara itu.** Fasa 2 kekal satu proses, dan setiap dokumen menyatakannya.

## P2 — Keselamatan pengangkutan sebelum apa-apa keluar dari loopback?

**Mengapa ia penting.** Hari ini: HTTP sahaja, tiada kuki `Secure`, dan token GitLab berada dalam teks
biasa dalam fail SQLite. Kata-kata CR sendiri: satu-satunya perkara yang tidak akan digunakannya
melebihi perintis localhost.

**Pilihan.** (a) Proksi terbalik TLS + token disulitkan semasa rehat sebelum sebarang pendedahan bukan
loopback. (b) Terima loopback sahaja sehingga Fasa 3.

**Syor.** (a) jika aplikasi itu akan pernah dicapai dari mesin lain; (b) jujur hanya jika ia kekal pada
127.0.0.1.

**Ditahan sementara itu.** Aplikasi mengikat 127.0.0.1 dan README menyatakan had tersebut.

## P3 — Model mana untuk semakan sebenar?

**Mengapa ia penting.** `team_review` mempunyai kontrak, pengasingan, timbang tara dan bajet, tetapi
**tiada model pernah dipanggil**. I18 (lima id model yang berbeza) tidak dapat dipenuhi dengan satu
model; oleh itu binaan semasa tidak boleh mendakwa kebebasan semakan.

**Pilihan.** (a) `deepseek-flash` untuk pengekod + `deepseek-v4-pro` untuk penyemak (id berbeza, satu
penyedia). (b) Tambah penyedia kedua. (c) Kekal satu model dan label setiap keputusan semakan
"degraded".

**Syor.** (a) untuk membuka jalan, (b) kemudian jika penentukuran menunjukkan berat sebelah penyedia.

**Ditahan sementara itu.** Tiada panggilan model didawai, jadi tiada yang dilabel salah.

## P4 — Skop token untuk laluan tulis

**Mengapa ia penting.** Token yang disimpan boleh mencipta projek, cabang dan MR. Fasa 2 memerlukan
itu; pendirian baca-sahaja tidak.

**Pilihan.** (a) Kekalkan token akaun semasa, dihadkan oleh pilihan ikut serta per-projek. (b) Keluarkan
token akses projek yang bercakupan `hello-world` sahaja dan simpan itu sebagai ganti.

**Syor.** (b) — jejari letupan menjadi satu projek, dan pilihan ikut serta kemudiannya menjaga niat dan
bukannya keupayaan.

**Ditahan sementara itu.** Gerbang pilihan ikut serta berkuat kuasa; hanya `hello-world` aktif.

## P5 — Antara 47 kriteria yang tidak dihantar, yang mana penting?

**Mengapa ia penting.** 47 daripada 114 kriteria penerimaan tidak pernah berada dalam skop yang
dihantar. Yang mana anda mahu mengubah apa yang Fasa 3 bina dahulu.

**Syor.** Pilih mengikut kesan, bukan mengikut bilangan: prompt semakan dengan model sebenar (P3),
persembahan konflik/bajet 2.G, SLA eskalasi, penghalaan berbilang pasukan pada skala.

**Ditahan sementara itu.** Kerja Fasa 2 (penghantaran → MR → A/B) diteruskan; ia tidak bergantung pada
pilihan ini.

## P6 — Apakah sebenarnya perbandingan A/B itu?

**Mengapa ia penting.** Kriteria keluar Fasa 2 menyebut "A/B berbanding MR ship-it semasa". Itu
memerlukan garis dasar: repositori mana, MR mana, metrik mana (masa gabungan, penemuan semakan, kadar
pengunduran).

**Pilihan.** (a) Gunakan commit terkini repositori ini sebagai garis dasar. (b) Gunakan projek GitLab
yang dinamakan dengan MR terkini. (c) Tangguhkan A/B ke Fasa 3.

**Syor.** (b) jika anda menamakan projek itu; jika tidak (c), dan Fasa 2 tamat hanya berdasarkan "satu
MR sebenar yang dibuka oleh pasukan yang dihantar".

**Ditahan sementara itu.** Kerja mekanikal (TC-021) membuktikan pengangkutan tanpa memerlukan garis
dasar.
