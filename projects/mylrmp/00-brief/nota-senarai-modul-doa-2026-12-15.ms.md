| Medan | Nilai |
|---|---|
| Tajuk | Nota semakan — Senarai Modul DOA vs status semasa |
| Untuk | Semakan pertengahan dengan Irfan, 22 Disember 2026 |
| Disedia oleh | Andrew (BattleStar Workforce), 15 Disember 2026 |
| Sumber | `SENARAI MODUL MyLRMP yg boleh edit.xlsx` (DOA) · `config/mylrmp-modules.php` · `soalan.json` · dashboard kemajuan 15 Dis 2026 |

## 1. Apakah dokumen SENARAI MODUL

Senarai rasmi DOA: 10 modul, 40+ submodul, dengan champion dan keterangan setiap satu.
Nama lama ditanda di sisi (RACUN = e-CERT, i-MONITORING = e-Tech, i-SURVEILLANCE = i-Monitoring,
e-Analisis = e-Piawai/e-Cerakin). Champion dalam senarai ini **cocog sepenuhnya** dengan
champion dalam SRS (`docs/data/srs-v2/*.json`) — dokumen ini boleh dirujuk sebagai satu-satu nama.

## 2. Pencadangan jadual (sheet 2: ASAL → CADANGAN BAHARU)

Objektif pencadangan: modul berkaitan rantaian pendaftaran dibangunkan serentak dan tidak
tertinggal semasa **Go Live 2027**.

| | ASAL | CADANGAN BAHARU |
|---|---|---|
| Fasa 1 (2027) | e-Cert, e-Lab, e-Label, e-Tech, Admin | Racun 40% · e-Lab 5% · **e-Import: Permit R&D/Standard & Sampel 40%** · **myMesyuarat 0%** · Admin 10% |
| Fasa 2 (2028) | e-Import, e-Iklan, e-Lesen, i-Monitoring, i-Service, Mobile | e-Import (Notifikasi Eksport, Sokongan Eksport & Kastam), e-Iklan, e-Lesen, i-Surveillance, i-Monitoring, i-Service (9 submodul), Mobile, **Modul Baja** |

Perubahan utama: dua item dari Fasa 2 **ditarik ke Fasa 1** — e-Import (Permit R&D/Standard &
Sampel sahaja) dan i-Service (myMesyuarat). **Repositori masih mengikut ASAL** (CADANGAN belum dilaksanakan): `'phase'` dalam
`config/mylrmp-modules.php` = Fasa 1: ecert/elabel/etech/elab/admin; Fasa 2: yang lain.

## 3. Status pembangunan semasa (snapshot 15 Dis 2026)

95 submodul: **66 siap (69.5%) · 28 sebahagian · 1 belum bermula** (myRepositori — SRS belum
menerangkan prosesnya).

| Modul (kumpulan registri) | Submodul | Siap | Sebahagian | Belum | % |
|---|---:|---:|---:|---:|---:|
| RACUN · Pendaftaran | 6 | 5 | 1 | 0 | 83% |
| RACUN · Label | 5 | 5 | 0 | 0 | 100% |
| RACUN · Teknikal | 7 | 6 | 1 | 0 | 86% |
| e-LAB | 5 | 5 | 0 | 0 | 100% |
| ADMIN | 5 | 4 | 1 | 0 | 80% |
| e-IKLAN | 6 | 4 | 2 | 0 | 67% |
| e-IMPORT | 6 | 3 | 3 | 0 | 50% |
| e-LESEN (dalam e-Lesen LRMP) | 13 | 9 | 4 | 0 | 69% |
| i-MONITORING | 5 | 3 | 2 | 0 | 60% |
| i-SURVEILLANCE | 13 | 11 | 2 | 0 | 85% |
| BAJA | 4 | 1 | 3 | 0 | 25% |
| i-SERVICES | 15 | 5 | 9 | 1 | 33% |
| MOBILE | 5 | 5 | 0 | 0 | 100% |

Soalan DOA: **496 menunggu jawapan / 211 diputuskan** (707 keseluruhan); 88 ditanda penting.

## 4. Perkara perlu diputuskan (soalan untuk Irfan / DOA)

| Bil | Perkara | Konteks |
|---|---|---|
| 1 | Adakah **CADANGAN BAHARU ditukar?** e-Import (Permit R&D/Standard & Sampel) + myMesyuarat masuk Fasa 1, dan Go Live 2027 mengikut skop baharu? | Jika ya: catat K-keputusan, kemas kini `'phase'` registri (perlu tahap submodul), dan dashboard kemajuan |
| 2 | **Maksud angka 40% / 5% / 40% / 0% / 10%**? (peratusan skop Fasa 1, atau kemajuan pada tarikh cadangan?) | Skrin semasa berbeza: Racun kini ~89%, e-LAB 100%, myMesyuarat separa |
| 3 | **BAJA tiada dalam senarai modul DOA** (hanya di cadangan Fasa 2) — BAJA sudah ada dalam SRS sebagai modul 08 (champion Hasnizah/Munirah), status 25% | Kemas kini senarai DOA pada edisi baharu |
| 4 | Catatan tulisan di e-Notify (e-Variasi): item 5,6,7,8,17,18 perlu muat naik surat; «Duper unit doc dan Ketua Seksion» | Senarai semak kataan akan ditambah kemudian |
| 5 | Submodul i-Service: senarai DOA 10 vs registri 15 (SISMARP, Bahan; e-Info ≈ Bahan, e-Consult ≈ khidmat nasihat) | Seragamkan nama sebelum bengkel i-Service |

## 5. Belum siap di pihak kami (tugasan ADMIN)

- **T6**: 09-04 templat notifikasi, 09-05 tempoh proses, 09-08 kadar fi — menunggu model data Syafiq (20 Dis).
- 5 perkara kecil: T1 tapisan Alat projek untuk Super Admin; T3 blok «permohonan menunggu» di halaman modul;
  T4 «tandakan selesai» + 2 tajuk; T5 teks bantuan (i) dan keputusan S-135 (Sorok vs Padam).
- 496 soalan DOA menunggu (88 penting; batch pertama: Seksyen Pendaftaran 32, Ketua Bahagian 18,
  Unit Penyiasatan 15, Unit Pemantauan & Import 9).

## 6. Cadangan tindakan

1. Irfan mengesahkan bil. 1–2 dengan DOA sebelum 22 Dis; jika cadangan disahkan, kami keluarkan K-keputusan
   dan kemas kini registri + dashboard pada minggu yang sama.
2. BAJA dan nama submodul i-Service dirujuk pada edisi senarai DOA yang akan datang (bil. 3, 5).
3. Batch 88 soalan penting dihantar mengikut unit pemilik; soalan 09-04 (templat notifikasi) ditambah
   ke `soalan.json` (teks sudah dicalonkan dalam ringkasan soalan DOA 15 Dis).
