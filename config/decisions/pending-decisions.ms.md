# Keputusan tertunda - penamaan semula ECHO PRIME + penggabungan kemahiran

Tarikh: 2026-12-14 · Pengarang: sesi pembina pada nod `workforce-win11` · Repo: `battlestar-devteam`
Status: kerja telah diselesaikan di sekeliling perkara ini; setiap satu adalah keputusan pemilik.
Jawab 1 baris bagi setiap id, contohnya `P1: kekalkan · P3: cipta kumpulan · P7: padam`.

## P1 - Folder repositori masih bernama `battlestar-devteam`

Ejen kini ECHO PRIME, tetapi laluan repositori tidak berubah:
`C:\Users\Admin\battlestar-devteam`. 3 permukaan mengekod laluan itu secara tetap: papan
pemantauan operasi (`Documents/Default Project/battlestar-dashboard/core.py`,
`ROOT = ...battlestar-devteam`), teks kemahiran pasukan, dan pintasan autostart yang memulakan
papan pemantauan.

- (a) **Kekalkan laluan** (lalai diambil): identiti berubah, laluan kekal, tiada yang rosak.
- (b) Namakan semula folder kepada `echo-prime` dan kemas kini `ROOT` papan pemantauan, skrip
  autostart serta kemahiran pasukan dalam 1 pusingan.
- Syor: (b) apabila papan pemantauan disentuh semula; melakukannya bersendirian tidak memberi apa-apa.

## P2 - Direktori profil Hermes lama belum boleh dibuang

`profiles/echo-prime` dicipta sebagai salinan konsisten (snapshot state.db, 14 sesi,
`integrity_check ok`, config/.env/auth, memori, kemahiran, cron, plugin, workspace, SOUL baharu).
`profiles/battlestar-devteam` lama masih wujud: proses gateway yang sedang berjalan (1 proses
melayani `default` dan profil ini) memegang handle terbuka pada direktori `logs/`-nya, jadi
`Rename-Item` dan `mv` kedua-duanya gagal dengan *Access is denied* (ACL adalah betul).

- (a) **Biarkan beku** (lalai diambil): fail `RETIRED-ECHO-PRIME.md` di dalamnya mengandungi
  arahan pembuangan yang tepat.
- (b) `hermes gateway restart`, kemudian padam direktori itu, kemudian `hermes gateway list`
  untuk mengesahkan hanya `default` dan `echo-prime` tinggal.
- Syor: (b) pada mulakan semula gateway yang dirancang, bukan di tengah sesi.

## P3 - Id kumpulan hub ditukar kepada `echo-prime`

`config/hub.yaml` kini membawa `group_id: echo-prime` dan `display_name: ECHO PRIME`; kesemua 12
fail ejen menyiarkan ke kumpulan itu. Hub tidak mempunyai laluan `/groups/{group_id}/messages`
hari ini, jadi setiap siaran dimasukkan ke baris gilir
`projects/{slug}/log/hub/pending-*.json` tanpa mengira nama.

- (a) **Baris gilir luar talian diteruskan** (lalai diambil): tiada perubahan tingkah laku,
  mesej terus berbaris.
- (b) Cipta atau namakan semula kumpulan `echo-prime` di hub supaya nama sepadan apabila laluan
  itu tersedia.
- Syor: (b) apabila hub ditadbir seterusnya; tiada kod bergantung padanya.

## P4 - Perkakas huluan tidak dipasang

Pek kemahiran ialah teks yang disuling. Perkakas huluan langsung tidak dipasang pada nod ini:
`npx impeccable install` (pengesan reka bentuk + hook), `ui-ux-pro-max-cli` / `search.py` (carian
sistem reka bentuk), `npx skills add …/#taste-skill`, React Bits melalui
`npx shadcn@latest add`.

- (a) **Pek tersuling sahaja** (lalai diambil): tiada pemasangan rangkaian, tiada pakej npm
  global, tiada kebergantungan masa jalan baharu untuk pusingan reka bentuk.
- (b) Pasang perkakas pada nod ini supaya pusingan reka bentuk boleh menjalankan 46 pengesan
  deterministik dan carian sistem reka bentuk secara tempatan.
- Syor: (b) hanya jika pusingan reka bentuk menjadi kerap.

## P5 - Pek kemahiran sampai kepada ejen melalui salinan, bukan pautan

`scripts/sync-skills.ps1` menyalin `config/skills/*` ke
`profiles/echo-prime/skills/echo-prime/*`. Disahkan: kesemua 8 pek dimuatkan dalam profil.

- (a) **Salin + jalankan skrip semula selepas suntingan** (lalai diambil): jelas, boleh
  disahkan, tiada semantik junction untuk diharap.
- (b) Gantikan salinan dengan junction direktori supaya repo menjadi satu-satunya salinan.
- Syor: (a). Salinan profil yang lapuk dapat dikesan dengan menjalankan skrip semula; junction
  yang rosak gagal secara senyap semasa penemuan kemahiran.

## P6 - Backend Dev/opencode memuatkan pek daripada kad, bukan `.opencode/skills`

`launch-role.ps1` kini menulis laluan mutlak bagi pek setiap peranan ke dalam kad peranan, jadi
peranan Dev/Design yang dilancarkan membacanya daripada `config/skills/`. Tiada pokok
`.opencode/skills` peringkat projek dipasang.

- (a) **Pemuatan berasaskan kad** (lalai diambil): satu sumber kebenaran, kelihatan dalam kad,
  tiada pertindihan setiap projek.
- (b) Pasang juga pek ke `.opencode/skills/` setiap klon projek supaya sesi opencode ad-hoc di
  luar pelancaran turut mendapatnya.
- Syor: (a); tinjau semula jika sesi opencode ad-hoc menjadi kebiasaan.

## P7 - SELESAI 2026-12-14: folder kosong `projects/pcai` dipadamkan

Folder itu mengandungi 0 fail, tiada rujukan dalam mana-mana commit, dokumen, skrip atau
konfigurasi, dan tiada `project.yaml`. Ia direktori terpencil, bukan projek: tiada apa
bergantung padanya, dan setiap pemeriksaan yang ditambah oleh penamaan semula lulus. Telah
dipadam; cipta semula dengan `scripts/new-project.ps1 -Slug pcai -Title "..."` jika ia memang
penglibatan sebenar. `validate.ps1` kini melaporkan 440 daripada 440 pemeriksaan.

## P8 - Kerja belum-commit bagi 4 penglibatan berada pada 1 cawangan

Sejarah bersih - 0 commit menyentuh kedua-dua `projects/mylrmp/` dan `projects/uniorchestra/`
(42 commit mylrmp, 23 commit uniorchestra, disemak berpasangan). **Pokok kerja** tidak bersih:
cawangan `TC-006/final-report-translations` (cawangan kad mylrmp) sedang di-checkout dan
membawa kerja belum-commit bagi 4 projek - mylrmp 17 diubah + 46 tidak dijejaki, uniorchestra
9 diubah + 125 tidak dijejaki, supportos 10, supportos-gitlab 1.

- (a) **Biarkan** (lalai diambil): tiada yang hilang, tetapi [Git] seterusnya pada cawangan ini
  akan menyapu artifak penglibatan lain ke dalam commit mylrmp - iaitu penyimpangan skop
  rentas-projek yang dilarang oleh peraturan pasukan.
- (b) Pisahkan sebelum commit seterusnya: perubahan mylrmp di-commit pada cawangan kad ini,
  uniorchestra pada cawangannya sendiri, supportos dan supportos-gitlab pada cawangan masing-masing.
- Syor: (b). Ia kerja [Git] dan [Leader], bukan suntingan pembina, jadi ia ditulis di sini dan
  bukan dilakukan dalam pusingan ini.
