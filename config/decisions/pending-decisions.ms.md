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

## P2 - Dikendalikan: 1 skrip membuang profil lama, jalankan dengan Hermes ditutup

`profiles/echo-prime` ialah profil aktif (14 sesi, config/.env/auth, memori, kemahiran, cron,
plugin, workspace, SOUL baharu). `profiles/battlestar-devteam` masih ada di cakera: 1 proses
gateway (yang juga melayani sembang ini, pid 19912) memegang direktori `logs/`-nya, jadi namakan
semula dan padam gagal dengan *Access is denied*, dan `hermes gateway stop` enggan semasa giliran
sembang hidup - itulah sebabnya ia tidak boleh diselesaikan dari dalam sesi.

- Selepas menutup aplikasi Hermes, jalankan
  `scripts/finish-profile-retirement.ps1`: ia menghentikan gateway (CLI, kemudian bunuh melalui
  baris perintah), menunggu 60 s untuk handle, menamakan semula + memadam dengan 10 cubaan,
  memulakan semula gateway, dan menulis log ke `..\_retirement.log`.
- `-WhatIf` melaporkan penghalang (`probe logs : LOCKED`, diukur hari ini dengan pid 19912);
  `-NoRestart` membiarkan gateway mati; `-Force` melangkau pengawal aplikasi desktop.
- Status: skrip ditulis dan disahkan melalui probe; pemadaman menunggu larian pemilik.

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

## P8 - SELESAI 2026-12-14: pokok kerja dipecahkan kepada 5 commit setiap projek

Pada cawangan `TC-006/final-report-translations`, 233 entri belum-commit (623 fail apabila direktori
tidak dijejaki dikembangkan) telah di-commit sebagai 5 baldi, setiap satu menyentuh tepat 1 projek:
`naming/echo-prime` 37 fail, `mylrmp` 85, `uniorchestra` 405, `supportos` 15,
`supportos-gitlab` 81. Disahkan: 0 daripada 5 commit menyentuh lebih daripada 1 projek, dan
`git status` bersih.

Sejarah: `main..TC-006` ialah 51 commit - 27 mylrmp sahaja, 23 uniorchestra sahaja, 1 supportos
sahaja, 0 bercampur - jadi commit memang sudah tulen; hanya nama cawangan itu kad mylrmp.

- Langkah seterusnya (pilihan, menulis semula sha): main semula commit setiap projek ke cawangan
  `artifacts/<project>` daripada `main`. `scripts/separate-projects.ps1 -Report` mencetak arahan;
  hujung pra-pisah ditag `presplit/2026-12-14/TC-006-final-report-translations`.
- Batalkan 5 commit itu: `git reset --soft HEAD~5`.
