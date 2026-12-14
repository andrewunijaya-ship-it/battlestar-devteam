# Apa yang SupportOS sedang buat, dan apa yang sebenarnya ia cuba capai

Bacaan **Peta SupportOS** (7 Dis 2026) terhadap GitLab `main` @ `fb1dd7080`.
Projek `supportos-gitlab` · [Trans-MS] · 2026-12-09

## 0. Dokumen ini apa

Ia **lapisan teks sebuah infografik**, bukan spesifikasi. Dua bahagian:

- **"Rosak di produksi 1–7 · larian sebenar"** — apa yang rosak, diambil daripada larian sebenar di produksi (60 hari hingga 4 Dis, 44 larian AI).
- **"Untuk dibincang A–P · dari kod"** — apa yang masih terbuka, dibaca daripada kod.

Nombor `1–7` dan huruf `A–P` ialah penanda pada lukisan dan tidak muncul dalam teks. Jadi bacaan ini hanya meliputi apa yang teks nyatakan, dan menyemak setiap dakwaan terhadap repositori. Di mana teks tidak dapat diselaraskan dengan dirinya sendiri, perkara itu dinyatakan (§4).

## 1. Apa yang sistem buat, dari segi mekanik

**Unit kerja ialah larian, bukan tiket.** Sebelas keadaan; satu tiket memegang satu larian terbuka pada satu masa; `Kiv`, `AwaitingApproval`, `AwaitingChangeRequest` dan `AwaitingHuman` ialah keadaan **terbuka** yang sengaja mengekalkan slot itu, dan hanya `Completed`, `Rejected`, `Cancelled` serta `Failed` melepaskannya (`AgentRunStatus`). Lima belas larian "menunggu orang" dalam peta ialah reka bentuk itu berfungsi, bukan barisan yang tersekat.

**Sepuluh langkah, sentiasa mengikut urutan:** triage → pre-scan → screen → scope → route → investigate → propose → workspace → prepare → publish. Setiap langkah merekod buktinya sendiri; tiada langkah dilangkau secara senyap.

**Setiap pintu ialah keputusan manusia, pada titik tetap:**

| Pintu | Di mana | Peraturan |
|---|---|---|
| Peringkat risiko | setiap tiket | Rendah/Sederhana/Tinggi → 1/1/2 kelulusan |
| KIV-A | sebelum kod dibaca | subjek sensitif atau kredensial dalam tiket |
| KIV-B | sebelum terbit | diff menyentuh laluan terlindung |
| Pelepasan dua orang | pada pegang | orang yang sama tidak boleh melepaskan dua pegang pada satu larian |
| Permintaan perubahan (CR) | sebelum MR | keputusan skop oleh seseorang, bukan ambang risiko (D-407) |
| Pratonton | langkah 1 semakan | cuba fix di laman dev sebelum meluluskan (D-393) |
| Gabung | di GitLab/GitHub | SupportOS tidak pernah menggabung; ia menyegerakkan keadaan |
| Semakan klien | selepas deploy | klien kata It works / Not yet (D-269) |

**Ia bukan satu kod asas.** Produksi kini membawa dua sistem klien berbeza bentuk: MyDLV (Yii2/PHP, GitHub, kerja pratonton di GitHub Actions, sasaran `main_prod_ghost`) dan HIES (Express + Vue 2, GitHub dicermin ke GitLab, pelayan menarik dari GitLab, sasaran `develop`, laman dev `hies-dev.unijaya.com`). `preview_url_template` per projek ialah mekanisme sedia ada (D-237/D-393; medan itu wajib `https://` dan token `{branch}`).

**MCP pembangun memang wujud, tetapi bentuknya tiket.** Lima belas alat tersedia hari ini — `SendFix`, `FixStatus`, `ApproveFix`, `TakeTicket`, `MoveTicket`, `ListTickets`, `GetTicket`, `LinkCommit`, `LinkMergeRequest`, `SimilarTickets`, `SaveKnowledge`, `GetProjectKnowledge`, `AddTeamNote`, `GetAttachment`, `WhoAmI`. Tiada satu pun alat persekitaran; jurang itulah yang kit laman dev mahu isi (§3).

## 2. Apa yang peta kata sedang berlaku

Enam puluh hari, 44 larian, di produksi:

| Hasil | Larian | Peratus |
|---|---|---|
| Menunggu orang | 15 | 34 % |
| Gagal | 12 | 27 % |
| Siap (4 juga catat gagal) | 11 | 25 % |
| Diambil alih tangan (semua HIES) | 5 | 11 % |
| Ditolak | 1 | 2 % |

Dibaca sebagai corong: **satu larian daripada empat sampai ke fix yang siap**, dan dua daripada tiga memerlukan manusia untuk membuka sekatan, mengambil alih atau menolak. Sistem ini bukan gagal berjalan; ia menghasilkan keputusan lebih cepat daripada yang mampu diserap oleh orang atau persekitaran.

Sebab-sebab kegagalan yang dinamakan hampir semuanya **persekitaran**, bukan kegagalan model:

- cawangan sasaran tiada (MyDLV)
- salinan tidak dapat dibuat (HIES)
- patch tidak boleh diguna (HIES)
- fail tiada header (HIES)
- satu larian tergantung 15 minit — sepadan tepat dengan pengawas: `watchdog.run_minutes = 15`, dan larian tersekat dihentikan sebagai "stalled" tanpa memberi keputusan.

Dan kes MyDLV, lima detik bertarikh, ialah arketaipnya: kerja pratonton yang ralat sintaks sedangkan cawangan sumber sudah dibaiki (30 Nov), kerja dibaiki hanya di `main_prod_ghost` sementara cawangan fix kekal salinan rosak, larian manual dengan alamat laman dev kosong, tiga hari tanpa larian, penguji ditunjukkan bug di alamat yang staging juga guna, dan akhirnya pelayan dengan 12 fail belum commit serta fail milik root — selepas itu larian bersih pertama lulus. **Lima hari, satu pratonton, sifar masalah model.**

## 3. Apa yang sebenarnya ia cuba capai

Empat tesis, dibaca daripada pintu-pintu, nombor-nombor dan kit:

**T1 — Bukan autonomi. Perubahan bertadbir.** Setiap pintu terletak di tempat wang atau risiko ditanggung: AI boleh menganalisis dan mencadang, tidak pernah mengguna, menggabung atau deploy (ADR-0005). Kejayaan bukan "AI telah membaikinya"; ia "seseorang dapat memutuskan dengan cepat, dan rekod menunjukkan mengapa".

**T2 — Bukti mengatasi dakwaan.** Sesuatu fix patut **boleh dicuba** sebelum diluluskan (D-393 menjadikan pratonton langkah 1 semakan, dengan "Not tried yet" dan bukan butang terkunci), dan setiap langkah serta keputusan direkod dalam audit berantai hash. Rangka peta itu sendiri — kira larian, namakan setiap sebab kegagalan — ialah tesis ini dikenakan pada dirinya.

**T3 — Satu jalan berulang bagi setiap sistem klien.** Kit laman dev, diputuskan 4 Dis, menyeragamkan "tempat untuk mencuba fix": alamat staging dibiarkan tidak disentuh serta `<projek>-dev.unijaya.com`, pelayan dipilih oleh DevOps, laman dev berkongsi DB staging dengan DB sendiri sebagai pilihan, **satu fail CI yang menjalankan `supportos-deploy` dengan kunci yang tidak boleh buat lain**, sedia hanya selepas deploy ujian lulus, versi 1 meliputi PHP/Yii2, Laravel, Node/Express, Vue/React di GitHub dan GitLab, dengan langkah yang sama dalam MCP pembangun.

**T4 — Ia mengoptimumkan masa pusing, bukan jumlah kod.** SLA 5 minit, MR 10 minit, git 1 jam; Opus + Sonnet dengan embedding Voyage; satu barisan, dua pekerja; penyewa serta ahli projek. Itu nombor meja bantuan, bukan nombor kejuruteraan. Produk ini dibina untuk menjawab bug klien dalam beberapa minit dengan bukti, bukan untuk menulis semula sistem mereka.

Satu ayat untuk apa ia: **satah kawalan pembaikan yang mengutamakan bukti** — ia menukar tiket menjadi perubahan bertadbir yang boleh disemak di persekitaran sebenar, dan menganggap AI sebagai satu penghasil yang boleh gagal di dalam mesin itu.

Satu ayat untuk apa yang ia mahu: **bug klien dijawab dalam beberapa minit, ditunjukkan pada URL yang klien boleh buka, dan digabung oleh seseorang yang memegang bukti** — lapisan kepercayaan (audit, pintu, pegang dua orang, keputusan skop) sudah dibina, dan batu terakhir (persekitaran pratonton yang berfungsi) masih tiada.

## 4. Apa yang peta biarkan terbuka

**Kit itu direka, bukan dibina.** Tiada apa yang dinamakannya wujud di `main` atau pada mana-mana cawangan yang diambil: tiada `supportos-deploy`, tiada `get_dev_site_kit`, `check_dev_site` atau `setup_dev_site`, tiada domain laman dev, dan tiada rekod keputusan — `docs/DECISIONS.md` mempunyai D-415 hingga D-418 untuk 4–5 Disember dan tiada satu pun daripadanya ialah kit tersebut. Reka bentuk bertanda "diputuskan 4 Dis" dengan lapan soalan terbuka dan tiada entri dalam log keputusan ialah mod kegagalan yang sama seperti C-01 dalam daftar konflik: keputusan itu hidup dalam lukisan, bukan dalam sistem rekod.

**Lapan perkara terbukanya ialah tepat perkara yang menyebabkan MyDLV mengambil lima hari**: pelayan web, SSL, DNS, versi PHP dan Node, sistem live yang laman dev tidak boleh capai, data peribadi sebenar (lindung atau sorok), domain milik klien, dan siapa jaga kit.

**Nombor-nombornya tidak berdamai seperti tercetak.** Tajuk bahagian menyebut 7 gagal selepas diluluskan dan 4 gagal di langkah lain (tambah 1 tanpa sebab), sementara bulet-bulet membawa kiraan larian per klien (MyDLV 4, HIES 1) dan digit 6/7 yang lebih terbaca sebagai nombor penanda daripada kiraan. Peta menyatakan jumlah tanpa pertanyaan di belakangnya; kiraan sepatutnya datang daripada `agent_runs.failure_reason` dikumpul mengikut sebab dan sistem, bukan daripada lukisan.

**Satu kebergantungan tidak dinyatakan.** HIES dicermin GitHub → GitLab dan pelayan menarik dari GitLab, manakala MyDLV hanya GitHub. Kit menjanjikan "GitHub/GitLab" seolah-olah kedua-duanya boleh ditukar ganti, tetapi kebolehpercayaan pratonton sudah berbeza antara dua klien itu atas sebab yang tiada kaitan dengan model.

## 5. Apa yang menyusul

1. **Jadikan corong peta itu sendiri sebagai KPI produk**: jam dari tiket ke fix yang boleh dicuba, bahagian larian yang perlu diambil alih manusia, dan sebab kegagalan mengikut sistem. 44 larian cukup kecil untuk diperiksa dengan tangan; buat sekali, sebelum diperbesar.
2. **Tulis keputusan kit 4 Dis ke dalam `docs/DECISIONS.md`** dengan lapan perkara terbukanya sebagai susulan bernama, sebelum apa-apa kod — jika tidak kit itu dibina daripada lukisan dan disemak terhadap tiada apa.
3. **Tetapkan ujian penerimaan kit daripada kes MyDLV**: satu projek boleh diberi laman dev dalam kurang sejam, alamat dev tidak pernah sama dengan alamat staging, dan deploy yang gagal memulihkan versi baik terakhir tanpa manusia di pelayan.
4. **Selesaikan dua keputusan terbuka yang menyentuh baris ini**: penomboran D-419/D-420 (satu cawangan sudah menggunakannya, TC-001 memperuntukkannya) dan siapa memiliki kit itu di produksi.

Ringkasan jujur: **bahagian yang susah sudah dibina, dan bahagian yang nampak senang masih tiada.** Pintu, audit, penyewa, kelulusan dan pegang semuanya berfungsi. Yang tiada ialah tempat yang boleh dijangka untuk menunjukkan sesuatu fix — dan peta itu, pada hakikatnya, ialah bil lima hari kerana tiadanya.
