# Daftar konflik keputusan — SupportOS di GitHub

Tarikh: 2026-12-08 · Commit sumber: a322f66 · 13 konflik

Peraturan penyelesaian, daripada log pembangunan terbaharu: papan "Right now"
dalam STATUS dahulu, kemudian nombor keputusan tertinggi, kemudian README,
kemudian panduan dan arkib (D-123). Konflik bertanda OPEN memerlukan pemilik;
SETTLED hanya memerlukan pelaksanaan.

C1. Suite hijau lawan 11 ujian gagal — STATUS menyatakan 1,781 / 1,781 dan
CLAUDE.md bersetuju; larian CI 48047870601 menunjukkan 11 kegagalan dalam 5
kelas. Pengukuran menang, jadi 5 kelas itu dikuarantin dan kad TC-001.6 membuang
kuarantin. OPEN: terima kuarantin, atau hentikan kerja ciri sehingga suite hijau.

C2. Saiz didokumen lawan saiz diukur — jadual bentuk STATUS menyatakan 31
kawasan domain, 63 model, 95 migrasi; pokok kod mempunyai 52, 93, 206. Papan
adalah terkini, jadual tidak. SETTLED: kad TC-001.1 menulis semula jadual
daripada output yang diukur.

C3. CLAUDE.md lawan log keputusan — CLAUDE.md menyatakan D-001…D-143 dan
menyenaraikan 10 kawasan domain; log berakhir pada D-418 dan pokok kod mempunyai
52. CLAUDE.md dibekukan oleh pemilik, jadi nombor itu kekal salah dengan
sengaja. OPEN: kekalkan pembekuan, atau benarkan 1 suntingan sempit.

C4. PHP 8.3 lawan PHP 8.4.1 — composer.json memerlukan ^8.3 dan D-002 menyatakan
8.3; composer.lock memerlukan ≥8.4.1 dan pelayan menjalankan php8.4. Lock dan
pelayan menang; demo menjalankan 8.4. SETTLED: kad TC-001.1 menaikkan kekangan
composer.

C5. npm lawan pnpm — package.json menetapkan pnpm 11.17.0; setup dan dev dalam
composer.json memanggil npm. pnpm menang, kerana CI dan README menggunakannya.
SETTLED: kad TC-001.1 menyelaraskan skrip.

C6. Dua kisah deployment — docs/guides/deployment.md dan
hostinger-deploy-checklist.md menerangkan Hostinger dan cabang staging;
CONTEXT.md dan produksi menerangkan pelayan 1 dan GitLab main. CONTEXT menang;
panduan itu bersifat sejarah. SETTLED: kad TC-001.1 menandakannya.

C7. Postgres lawan MySQL — docker-compose.yml memulakan Postgres dengan
pgvector; produksi ialah MySQL 8 dan tiada pangkalan data vektor. Fail compose
bukan persediaan langsung. OPEN: kekalkan dengan amaran, atau hapuskan.

C8. public/build diabaikan lawan dikomit — .gitignore mengabaikan
/public/build/*; D-117 memerlukan aset binaan dalam git. Penafian dalam
.gitignore ialah peraturannya: aset dikomit dan dibina semula, tidak pernah
digabung dengan tangan. SETTLED: nota taklimat.

C9. Pintu binaan lawan binaan dilangkau — D-415 menolak binaan tanpa kunci
Firebase; kerja binaan CI dilangkau apabila rahsia tiada, jadi larian hijau boleh
bermaksud aset tidak dibina. Kedua-duanya jujur; bersama-sama ia satu lubang.
OPEN: tambah 3 rahsia ke CI, atau semak manifes dengan tangan pada setiap
perubahan UI.

C10. Perlindungan cabang — pelan memerlukan main yang dilindungi; GitHub
memulangkan 403 untuk perlindungan dan ruleset pada repositori persendirian
tanpa Pro. Sehingga itu main dikawal oleh CI dan polisi. OPEN: GitHub Pro, atau
pengecualian bertulis.

C11. CI hijau lawan boleh dideploy — CI GitHub hanya menjalankan ujian;
deployment berjalan dari GitLab, yang salurannya memasukkan templat persendirian
pada 0.4.0. Deploy kekal di GitLab dan pelan gabung balik mengawalnya. SETTLED:
peraturan, tiada tindakan.

C12. Nombor keputusan merentas dua baris — log bersifat tambah-sahaja dan pernah
bertembung (D-325 digunakan semula; entri kedua menjadi D-345); baris ini
menempah D-419…D-518. Tempahan menang; pertembungan dinomborkan semula semasa
gabung balik dan dicatat. OPEN: terima tempahan, atau guna awalan G-.

C13. Pengguna penjadual — penjadual berjalan dari crontab root; peraturan deploy
menyatakan artisan dan git berjalan sebagai devops. Ini kecacatan yang diketahui,
kad 2.4. OPEN: jadualkan pemindahan ke crontab devops.

## Apa yang diminta daripada pemilik

8 daripada 13 adalah OPEN. 3 yang mengubah bentuk kerja:

1. C1: kuarantin sekarang, atau betulkan 11 ujian dahulu.
2. C10: bayar GitHub Pro, atau terima pengecualian bertulis.
3. C9: tambah rahsia Firebase ke CI, atau kekalkan kerja binaan dilangkau.

Selebihnya kecil: C3 (pembekuan), C7 (fail compose), C12 (penomboran), C13
(crontab).
