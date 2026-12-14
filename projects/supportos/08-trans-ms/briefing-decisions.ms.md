# Taklimat keputusan — SupportOS di GitHub

Tarikh: 2026-12-08 · Commit sumber: a322f66 · Khalayak: pemilik dan pasukan penyampaian

## Mengapa taklimat ini

6 keputusan telah diambil supaya pembangunan boleh diteruskan di GitHub tanpa
memindahkan deployment produksi keluar dari GitLab. Semuanya dimuatkan dalam satu
halaman supaya pasukan bertindak atas fakta yang sama.

## Keputusan

1. GitLab kekal sebagai sumber deployment. GitHub ialah baris pembangunan. Gabung
   balik dengan menggabungkan GitHub ke dalam GitLab; jangan sekali-kali menulis
   semula sejarah GitLab.
2. Dibekukan pada baris ini: `.gitlab-ci.yml`, `.gitlab/**`, `deploy.sh`,
   `CODEOWNERS`, dan mana-mana fail yang diedit dengan tangan di bawah
   `public/build`.
3. Apabila dokumen bercanggah, log pembangunan terbaharu diutamakan: papan
   "Right now" dalam STATUS dahulu, kemudian nombor keputusan tertinggi. D-418
   ialah entri terbaharu.
4. Nombor keputusan baharu ditempah dari D-419 hingga D-518 dan ditambah di
   hujung. Pertembungan yang ditemui semasa gabung balik akan dinomborkan semula
   dan dicatat, tidak pernah diedit di tempatnya.
5. CI berjalan di GitHub bagi setiap push dan pull request: Pint, PHPStan tahap
   6, suite pada MySQL 8.0, dan build Vite apabila rahsia Firebase wujud. 11 ujian
   dalam 5 kelas gagal pada HEAD dan dikuarantin; kad TC-001.6 membuang
   kuarantin itu.
6. Demo tempatan ialah demonstrasi, bukan deployment: stub AI, pemacu git stub,
   baris gilir segerak, log masuk break-glass, data benih sahaja.

## Keputusan terbuka (pemilik)

1. GitHub Pro atau pengecualian bertulis: perlindungan cabang dan ruleset
   menjawab 403 pada repositori persendirian tanpanya. Sehingga itu, main
   dikawal oleh CI dan polisi.
2. Urutan kerja: betulkan 11 ujian dahulu (TC-001.6), atau mulakan pas
   dokumentasi (TC-001.1) secara selari.
3. Sama ada binari besar, 38 MB video halaman pendaratan, kekal dalam git.

## Bukti

- Commit a322f66; larian CI 48047870601 hijau dalam 19m 33s.
- Demo boleh dicapai di 192.168.1.73:8080 pada LAN.

## Langkah seterusnya

Pemilik menjawab 3 keputusan terbuka; [Dev] dan [QA] memulakan TC-001.6.
