# MyLRMP — taklimat revamp GUI selepas komit

- Projek: MyLRMP, slug `mylrmp` — revamp papan pemuka, bar sisi dan pemilih syarikat untuk portal syarikat, ejen dan pegawai
- Baris penghantaran: `developer-unijaya/mylrmp2`, cawangan penjejakan `irfan_dev` pada **`163e8b84`**
- Pengarang: [Leader] · nod `workforce-win11` · 2026-12-08 (+08)
- Status: dihantar dan dikomit; CR diluluskan; QA bersyarat (15 lulus / 9 syarat / 0 gagal / 0 terbuka)
- Dibekukan semasa dikeluarkan: fail ini sumber tunggal untuk tiga terjemahan di bawah TC-008 dan tidak diubah selepas ini.

## Keadaan penghantaran

`irfan_dev` kini menunjuk ke `163e8b84`, komit pembalikan skop, dan pokoknya sama dengan binaan revamp `5fb318e5` (`git diff 5fb318e5..163e8b84` tiada output). Barisan ini enam komit — `d553b56c`, `4fd2bec8`, `3a40ec1a`, `a93306ba`, `5fb318e5`, `163e8b84` — dengan `88b150a4` membina semula `public/build` untuk `a93306ba` di antaranya. PR **#796 telah DIGABUNGKAN/tergantikan**: GitHub menggabungkannya secara automatik sebaik cawangan penjejakan mencapai kepala PR; komit gabungan ialah `88b150a4`, PR kekal draf dan terbuka untuk rekod, dan penutupannya keputusan pemilik. Set perubahan berbanding `64c153fa` tepat **7 fail sumber serta `public/build` yang dijejaki**: 357 laluan kesemuanya, 7 sumber dan 350 fail binaan (manifest + 349 aset), 191 sisipan dan 35 pemadaman dalam sumber.

## 1. Apa yang berubah, dan mengapa

**Papan pemuka syarikat `/industri`.** Baris KPI mendapat satu keutamaan yang jelas. Keempat-empat kad menyimpan tepi atas 3 px dan hanya "Dalam Proses" mewarnakannya indigo, jadi penekanan datang dari warna, bukan tinggi atau saiz huruf (reka bentuk Q1, AC3). "PERLU TINDAKAN" berpindah dari baris label ke `kpi-foot`, tempat kiraan tindakan sudah berada, dan baris label mendapat lantai 21 px, jadi garis dasar nilai tidak lagi berubah apabila chip muncul — inilah ketidakjajaran yang QA laporkan sebagai **D3**. Kaki kad memaut ke `/industri/permohonan`, dan nilai KPI seragam 32 px pada ≤480 px. Antara 960 dan 1240 px baris menjadi 2-lajur bukan 4-lajur: empat kad di sebelah bar sisi 242 px meninggalkan kurang 230 px setiap satu dan label Melayu dua perkataan membalut (penemuan B1 CR R6; had ditetapkan 1240 px dalam **`5fb318e5`**). Pada ≤480 px setiap kawalan topbar dan bar sisi mencapai 44×44 (pindaan reka bentuk Q3, QA D1, AC6).

**Bar sisi syarikat.** Susunan `industri_nav` dikumpulkan semula di bawah RACUN — e-Premis, e-HTP, e-PCO, e-Iklan, e-Exam, e-Lesen, i-Services, e-Import, BAJA — kumpulan Akaun tidak berubah. Susunan semula ini konfigurasi sahaja, dan kesemua 55 daun mengekalkan label, laluan, parameter dan gerbang kebenaran yang sama (reka bentuk Q2; AC1 membuktikan 0 hilang, 0 berganda, 0 URL berubah). Daun luaran kini membawa anak panah ke atas-kanan serta petunjuk pembaca skrin "Buka tab baharu" dan bukannya membebani tajuk baris (CR M1), dan baris bar sisi ≥44 px tinggi pada ≤480 px.

**Pemilih syarikat `/industri/pilih-syarikat`.** Syarikat yang sedang diwakili ejen membawa isyarat tiga: aksen kiri indigo 3 px, pil "Sedang digunakan", dan butang utama "Teruskan dengan syarikat ini"; setiap baris lain menawarkan "Bertindak bagi syarikat ini" (reka bentuk Q4). Klik terus hantar: semua butang baris dinyahdayakan melalui `:disabled`, hanya baris yang diklik menunjukkan pemutar dan perkataan "Sedang bertukar…", `aria-busy` ditetapkan, dan reduced-motion mematikan pemutar. Keadaan kosong bukan jalan mati — ia menjelaskan keadaan dan menawarkan "Mohon mewakili syarikat". Pada 480 px baris bertindan dan bukannya menghimpit baris meta.

**Papan pemuka pegawai `/pegawai`.** Jubin modul kini berkongsi satu rawatan `.rvp-*`: grid KPI seragam dengan angka utama 28 px di atas angka sekunder 16 px (26 px pada ≤480 px), dan satu kawalan lompat setiap jubin — `rvp-tile-link` "Buka" apabila jubin ada satu anak, butang anak apabila dua atau lebih, tiada kawalan apabila tiada (CR M2). `rvp-nav` mengubah ketumpatan melalui jarak sahaja; item dan pemisahan "Kerja saya / Untuk rujukan" tidak disentuh (reka bentuk Q6). Topbar dan bar sisi membawa `rvp-topbar` / `rvp-sidebar` serta penghitungan 44 px yang sama pada ≤480 px, dan grid modul melangkah 4 → 2 → 1 lajur supaya susun atur 960 dan 768 px berhenti menghimpit empat jubin (reka bentuk Q7; AC4). Keseluruhan blok kekal dalam ruang nama `.rvp-` (reka bentuk Q8), dan dalam `5fb318e5` ia dipindahkan ke atas lapan penanda `/* ═══ Skrin: … ═══ */` di hujung `app.css` — kontrak penanda-banner yang diuji `BingkaiTugasTest` (**QA F-2**).

## 2. Apa yang tidak berubah

Tiada laluan, pengawal, middleware, peraturan pengesahan atau skema pangkalan data disentuh; set perubahan mempunyai 0 laluan di bawah `app/`, `routes/`, `database/` dan `tests/`. Paparan Blade lama tidak disentuh: 135 fail paparan pada asas dan pada kepala, sifar perbezaan, disemak titik demi titik sama bait. Data navigasi tidak berubah kecuali susunan. Tiada warna, skala huruf, token jarak atau kebergantungan baharu diperkenalkan — revamp hanya menggunakan token sedia ada, dan `SidebarPortal.ts` serta semua teks i18n tidak berubah.

## 3. Pengesahan

Diukur dalam demo yang berjalan dan dalam harness QA, semuanya pada binaan penghantaran:

- Baris KPI: **4 lajur sama pada 1241 px, 217.25 px setiap satu**; **2-lajur pada 1240, 1100, 960, 480 dan 390 px** (450 / 380 / 310 / 211 / 166 px); tiada tatal mendatar pada mana-mana lebar.
- Sasaran sentuh pada 480 px: **topbar 44×44, 7 daripada 7 setiap portal** (syarikat: menu, cari, akses, peta aliran, notifikasi, CTA permohonan, akaun; pegawai: menu, jata, cari, akses, peta aliran, notifikasi, akaun). **Baris bar sisi ≥44: 16 syarikat, 14 pegawai**, dengan pautan jenama dan togol lipat juga 44.
- Pegawai: **11 `rvp-tile`** pada setiap lebar; grid modul 4 × 263 px pada 1440, **2 × 300 px pada 960**, 2 × 336 px pada 768, 1 × 448 px pada 480.
- CR: **LULUS pada pusingan 4**; **pusingan 7** (16:10) meluluskan had 1240 px sebelum ia dikomit — kepala yang dikomit `5fb318e5` belum disemak semula (QA C-0).
- QA: **bersyarat — 15 lulus, 9 syarat, 0 gagal, 0 terbuka** pada `5fb318e5`. Larian 1 pada `88b150a4` tidak dikira (D3 dan F-2 masih terbuka di situ); kedua-duanya dibetulkan dalam `5fb318e5`. Peraturan tandatangan tiga larian bersih berturut-turut kini berkuat kuasa: setiap larian melaksanakan semula setiap gerbang, dan sebarang kegagalan, flake, ujian dilangkau atau semakan tidak dijalankan menetapkan semula kiraan. Kesembilan syarat itu klausa aplikasi berkhidmat yang mandat statik tidak dapat jalankan, bukan kecacatan. Antaranya, **C-7** merekod tiga kegagalan suite sedia ada di luar set perubahan ini: F-1 (bergantung susunan `AgihanTeknikalTest`), F-5, dan F-8 — `resources/views/public/borang-srs/_label-svg.blade.php:330` dikompil menjadi PHP tidak sah dan 500 pada mana-mana halaman yang memasukkannya.

## 4. Nota skop

Satu pembetulan di luar skop untuk peranan yang tidak di-seed (`763795fa`, 4 fail di bawah `app/` dan `database/`) terlepas masuk ke cawangan pada 17:08. Ia dibalikkan oleh **`163e8b84`** pada 17:22, jadi cawangan penjejakan sekali lagi hanya membawa revamp dan tiada yang lain, dan pembetulan itu dipelihara verbatim pada `fix/spec-missing-roles` (masih pada `763795fa`, tiada PR, tiada push paksa).

## 5. Cara melihatnya

Jalankan aplikasi dari klon penghantaran — `cd C:\Users\Admin\work\mylrmp2` kemudian `php artisan serve --host=127.0.0.1 --port=8000`. Log masuk di `http://127.0.0.1:8000/industri/login` (butang syarikat satu klik; tab "Ejen" menawarkan Faizal Rahman dengan dua syarikat, yang membawa ke pemilih) dan di `http://127.0.0.1:8000/pegawai/login` ("Lihat Akaun Demo" → `admin@doa.gov.my`, kata laluan `Password123!`, atau mana-mana baris pegawai). Ubah saiz merentas 1241/1240 px untuk jalur KPI dan ke 480/390 px untuk sasaran sentuh. Tangkapan skrin ada di `C:\Users\Admin\work\mylrmp-demo`: 01–06 tangkapan pertama, 11–20 tangkapan binaan akhir pada 1440, 1241, 1240, 480 dan 390 px, termasuk pemilih.

---

Diterjemah daripada sumber bahasa Inggeris beku `00-brief/briefing-revamp.en.md` (TC-008). Angka, laluan, komit dan pautan dikekalkan sama.
