# MyLRMP Timeline v1.8 (51 bulan) — sumber & ekstrak

- Sumber: fail MS Project binari (format "task book" TBkndTask, bukan .xml lama).
- Tajuk: "MyLRMP Timeline v1.8", penulis Ahmad Kussairi, app Microsoft Project.
- Ini jadual penyampaian projek 51 bulan (bukan senarai modul SRS): Kick-Off → Analisis &
  Rekabentuk + Prototaip → Pembangunan (ikut modul: e-Daftar, e-Lesen LRMP, e-Cerakin, e-Exam,
  e-PCO, e-Iklan, myPesticide, SISMARP, dsb.) → Migrasi & ETL + Integrasi API → Ujian (MTP/SIT/UAT/FAT)
  → Latihan (pengguna & pentadbir) → Pemasangan & Cut-Over → GO LIVE.
- Ekstrak `MyLRMP-Timeline-v1.8-task-text-extract.json` = teks tugasan yang boleh dibaca dari
  `TBkndTask/Var2Data` (729 fragment, ~393 nama berbeza).
- STATUS: tarikh mula/tamat setiap tugasan BELUM diekstrak (disimpan dalam blok "Fixed2" binari
  yang dipadatkan; perlukan keluaran MS Project sendiri).
- Untuk jadual yang tepat: dari MS Project, Fail → Simpan sebagai → "Microsoft Project
  2003-2007 XML" (atau Task Sheet → Salin → Excel → CSV). Hantar fail itu, barulah baseline +
  Gantt + dashboard boleh dibina.
