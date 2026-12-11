# UniOrchestra — laporan akhir (sumber bahasa Inggeris yang dibekukan)

- projek: `uniorchestra` · pemilik: [Leader] · dikeluarkan 2026-12-10
- binaan: `4c68e5bd1896e1c35601c8d1186227cf035fdb6a` (`TC-018I`), cabang `main`
- repo: `andrewunijaya-ship-it/uniorchestra` (peribadi)
- status laporan: **skop yang dihantar telah ditandatangani; 47 daripada 114 kriteria penerimaan ialah
  skop terbuka.** Laporan ini ialah sumber bagi versi Melayu dan Cina; ia dibekukan sebelum
  penterjemahan.

---

## 1. Apa yang diminta

Armada pembangun beragensi yang mengutamakan GitLab: satu penyelaras (**orca**, satah kawalan
sahaja) yang menghalakan kerja GitLab kepada pasukan pembangun yang lengkap dan berdikari. Setiap
pasukan menjalankan saluran paip penuh secara dalaman — intake, perancangan, pengekodan, ujian,
dokumentasi, lint, commit, permintaan gabungan, CI — menyemak dengan agen dan model yang berbeza
daripada pengekod, dan berhenti pada permintaan gabungan. Manusia yang menggabungkan. Setiap
keputusan direkodkan, boleh ditanya, dikaitkan dengan kos, disampel untuk penentukuran dan
direkonsiliasi setiap hari.

Arahan pemilik menetapkan enam perkara semasa intake: repo GitHub peribadi dengan semua kerja pada
`main` (tiada cabang), tindanan teknologi dipilih mengikut keperluan kerja, `deepseek-flash` untuk
binaan pertama, pemautan akaun GitLab serta daftar projek dengan pembangunan aktif/dinyahaktifkan,
setiap fasa dilalui, dan satu penyewa dahulu. Jawapan kemudian menambah: langkau ujian webhook
(tiada URL awam), cipta projek calit `hello-world`, hentikan setiap projek lain, dan teruskan
sehingga peringkat akhir.

## 2. Apa yang dihantar

| Kawasan | Dihantar |
|---|---|
| Ingest GitLab | pemautan akaun melalui token (`/user`, dengan sandaran berbutir halus melalui `/personal_access_tokens/self`), import projek, daftar aktif/dinyahaktifkan, ingest webhook dan pengundi API dengan kursor per-projek/per-jenis, dedupe dan pengendalian 429 |
| Log keputusan | tambah-sahaja, dirantai-hash (`prev_hash → hash`), boleh disahkan melalui `GET /api/v1/audit` dan `uniorchestra audit`; setiap peralihan satah kawalan dan saluran paip menulis satu baris di bawah satu `correlation_id` |
| `why` | keadaan tersusun, pelaku, SHA, hash bukti dan sebab tersekat bagi sesuatu permintaan gabungan — HTML, JSON dan CLI |
| `team_patch` | 10 keadaan serta 3 terminal, 11 artifak terikat-hash (I14), 12 kod sebab, had percubaan semula (pengekod 3, rebase 1, CI 1, perancang 1, 5 fail konflik, tamat masa CI 15 minit, had diff 400 baris, liputan −0.02) |
| `orca` | kontrak pasukan lima anggota, daftar dengan denyutan jantung/tamat tempoh, penghala keupayaan+bajet+kesihatan dengan pemecah seri deterministik, pajakan idempoten dengan `extend_for_ci`, baris gilir dengan invarian jumlah malar, perkhidmatan HTTP, tik penghantaran, kerja dan pajakan berasaskan SQLite yang kekal selepas mula semula |
| `team_review` | pengesahan hash intake, empat penyemak terasing konteks (I16, `[REDACTED]`), penimbang tara dengan pemberat keterukan dan matriks konflik, bajet 20% tanpa penurunan keselamatan, siling maklum balas, penolakan penerimaan I17, semakan pasangan model I18 |
| Paparan keputusan 2.G | lipatan Level 0–3, lalai berasaskan status, tunggu CI dikecualikan daripada masa pasukan, penanda anggaran, pemisahan kerja/daftar, garis masa korelasi |
| Lejar penentukuran | tambah-sahaja `sample`/`blind_review`/`comparison`, persampelan berstrata 5% dengan tangkapan insiden 100% di luar kuota rawak, negatif palsu berwajaran 3×, tindakan berpagar bukti dengan pelaksanaan 7 hari dan pengunduran 30 hari, pertanyaan korelasi dengan penyewa wajib |
| Rekonsiliasi | 7 invarian yang boleh diungkapkan oleh skema ini, 9 didaftarkan sebagai tidak terpakai dengan sebab, 6 kelas ketidakselarasan, idempotensi amaran, senarai putih pembetulan automatik yang tidak pernah menyentuh `missing_reference` atau `hash_mismatch`, mesin keadaan pengendalian, penandaan SLA |
| Pengerasan | pengesahan sesi papan pemuka serta pertahanan CSRF, pengesahan pembawa pada API orca dengan identiti pasukan pada result/renew/ack, tarikh akhir pemulihan dan peninggalan pajakan, CLI tunjuk/putar token, pengawal rahsia dokumen |

Skala: 19 commit, 14,143 baris kod produk, 7,835 baris ujian, **403 ujian lulus**, CI hijau pada
setiap push.

## 3. Bukti bahawa ia berfungsi

- **GitLab sebenar, bukan fixture**: akaun `haryatimoktar` pada gitlab.com dipautkan; 66 projek
  diimport; 65 ditangguhkan, 1 aktif (`haryatimoktar/hello-world`). Pengundi mengambil permintaan
  gabungan sebenar `!1` dan `why` memaparkannya sebagai `CODING.EDITING` dengan pelaku dan SHA;
  pengundian kedua memulangkan `duplicates=1, events_stored=0`.
- **Penghantaran berwayar**: satu kerja yang dimasukkan ke dalam baris gilir melalui perkhidmatan
  HTTP orca dihalakan, dipajak, dilaksanakan oleh agen pasukan melalui enjin `team_patch`,
  dipulangkan sebagai keputusan yang membawa keputusan saluran paipnya, dan diakui. Larian bebas
  menghasilkan sepuluh keadaan saluran paip serta baris satah kawalan,
  `current_state = INTEGRATING.AWAITING_CI`, sebab tersekat "CI is green; waiting for a human to
  merge".
- **Laluan kegagalan terbukti**: pasukan yang ranap dimasukkan semula ke baris gilir tepat sekali;
  kerja yang menunggu CI tidak disalah anggap sebagai ranap; denyutan jantung asing tidak boleh
  menyentuh pajakan pasukan lain; mula semula orca mengekalkan armada.
- **Rekonsiliasi pada pangkalan data langsung**: 7 invarian terpakai lulus, 9 dinamakan sebagai tidak
  terpakai.

## 4. Get semakan dan ujian

| Get | Keputusan |
|---|---|
| Semakan kod, pusingan 1 | CHANGES REQUIRED — 4 penyekat (tiada pengesahan/CSRF, API orca tidak disahkan, pajakan tunggu CI tamat tempoh, satah kawalan dalam-memori), 23 major, 9 nit |
| Semakan kod, pusingan 2 | CHANGES REQUIRED — pembaikan pengesahan menyekat webhook GitLab sendiri; dua rahsia terjana tanpa cara membacanya |
| Semakan kod, pusingan 3 | APPROVED WITH CONDITIONS — pajakan basi boleh menggagalkan pasukan langsung; rahsia ditampal dalam dokumen |
| Semakan kod, pusingan 4 | CHANGES REQUIRED — pajakan basi asing membatalkan denyutan jantung setiap pasukan |
| Semakan kod, pusingan 5 | **APPROVED — 0 penyekat, 0 major, 2 nit** pada `4c68e5b` |
| QA, skop yang dihantar | **PASSED — tiga larian bersih berturut-turut** pada `4c68e5b`: 67/67 baris PASS, 0 FAIL, 0 CONDITION; 47 baris OPEN |

Setiap pusingan semakan menemui kecacatan yang tidak dapat ditemui oleh suite ujian: suite kekal
hijau melalui empat daripadanya.

## 5. Status penerimaan (kesemua 114 kriteria)

| Status | Bilangan | Maksud |
|---|---:|---|
| IMPLEMENTED | 45 | ujian, laluan atau CLI yang dinamakan membuktikannya |
| PARTIAL | 22 | tingkah laku wujud dengan jurang yang dinyatakan |
| NOT_IMPLEMENTED | 47 | tiada kod ditemui; skop terbuka |
| **Skop dihantar (D13)** | **67** | apa yang ditandatangani oleh QA |
| **Skop terbuka** | **47** | disenaraikan, tidak pernah dikira sebagai lulus |

Blok terbuka terbesar ialah afiniti UI semakan, integrasi prompt/penentukuran dengan panggilan model
sebenar, tingkah laku armada berbilang pasukan pada skala, dan beberapa perincian persembahan 2.G.

## 6. Keputusan yang membentuk penghantaran

`D2` keutamaan sumber (enam fail `Final_n` bersifat normatif; pemula yang digabungkan telah
dipotong) · `D3` bahasa Inggeris ialah kontrak, bahasa Cina diutamakan apabila berlaku percanggahan ·
`D4` skop GitLab-dahulu mengikat · `D7` satu cabang, CI-pada-push ialah get · `D9` satu model pada
permulaan, jadi kebebasan I18 tidak dipenuhi melalui konfigurasi · `D12` penyewa tunggal dengan
`tenant_id` dari hari pertama, pengasingan tidak dikuatkuasakan · `D13` QA menandatangani skop yang
dihantar sahaja · `D14` denyutan jantung asing dilaporkan per kerja dan bukannya ditolak dengan 409.

## 7. Risiko sisa dan get terbuka

1. **47 daripada 114 kriteria penerimaan tidak dilaksanakan.** Ini jurang terbesar dan ia adalah
   skop, bukan kecacatan.
2. **Keselamatan pengangkutan tidak boleh digunakan melebihi perintis localhost**: tiada TLS, tiada
   kuki `Secure`, dan token GitLab disimpan dalam teks biasa dalam fail SQLite.
3. **Postgres tidak diambil.** Pajakan adalah betul dalam satu proses; konkurensi merentas proses
   belum terbukti. Perkara ini telah ditandakan sebelum penghantaran wujud dan kekal sebagai
   keputusan pemilik.
4. **Tiada panggilan model di mana-mana.** `team_review` mempunyai kontrak, pengasingan konteks,
   timbang tara dan bajet, tetapi tiada LLM dipanggil, jadi kualiti semakan tidak diukur.
5. **Tiada penghantaran webhook sebenar** telah diperhatikan (hos berada di belakang NAT); pengundi
   ialah laluan peristiwa yang terbukti. Pengundian status CI dan pengambilan komen tidak ada.
6. **Enam penemuan tahap konvensyen** daripada pusingan semakan 2 kekal terbuka dan direkodkan dalam
   daftar jurang, tidak diperbaiki.
7. **Dua kecacatan dokumentari**: `AC-P2-06` bercanggah dengan keputusan OD-3 pemilik, dan `AC-P6-01`
   memetik penanda invarian yang tidak wujud dalam daftar rekonsiliasi.
8. **Tiada PR wujud.** Mengikut `D7` penghantaran ialah baris `main` tanpa cabang; semakan dilakukan
   terhadap julat commit, jadi tiada permukaan gabungan untuk ditunjuk.

## 8. Di mana sesuatu berada

| Artifak | Laluan |
|---|---|
| Brief, keputusan, kad, daftar jurang | `projects/uniorchestra/00-brief/` |
| Spesifikasi normatif, matriks penerimaan 114 baris, daftar konflik, glosari | `projects/uniorchestra/01-spec/` |
| Nota pembangun per kad | `projects/uniorchestra/03-dev/` |
| Pusingan semakan 1-5 | `projects/uniorchestra/04-cr/` |
| Laporan QA (sejarah dan akhir) + harness + bukti | `projects/uniorchestra/05-qa/` |

## 9. Keputusan pemantauan

Permukaan susulan yang wujud bagi projek ini ialah: kepala `main` repositori GitHub, larian CI,
projek GitLab `hello-world` (MR `!1` dan mana-mana saluran paip), dan aplikasi tempatan pada
`127.0.0.1:8011`. Pemilik belum menyatakan sama ada mereka mahu susulan [Monitor]; jawapan itu
direkodkan sebagai **pending** dalam `00-brief/`, dan tiada pemantauan ditempah sehingga ia
diberikan.

## 10. Keadaan satu baris

**Dihantar dan ditandatangani pada skop yang dihantar (67 daripada 114 kriteria, tiga larian QA
bersih, CR diluluskan), penyewa tunggal dan proses tunggal, dengan keselamatan pengangkutan,
Postgres dan 47 kriteria yang tinggal secara jelas terbuka.**
