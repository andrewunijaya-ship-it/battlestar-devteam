# Aliran Tiket SupportOS — bahagian CR yang baharu (menggantikan bahagian lama)

Ganti bahagian **"Peraturan CR dan di mana nak tukar"** dan **jadual risiko × peraturan client** dalam
`Aliran Tiket SupportOS.md`. Punca: D-407 (26 Nov 2026) membatalkan ambang risiko, dan D-521 (9 Dis 2026) mengesahkan
dokumen ini yang perlu berubah, bukan kodnya.

## Bila perubahan (CR) diperlukan

CR diperlukan hanya apabila **seseorang** menyatakan tiket itu **skop baharu** — bukan kerana tahap risikonya.
Keputusan itu disimpan pada tiket (`change_request_decision`), bersama siapa dan bila, dan diaudit.

**Bagaimana ia berlaku:**

1. AI hanya **mengesyaki** skop baharu, berdasarkan **jenis tiket skop baharu** yang ditetapkan oleh client.
2. Larian berhenti sebelum fix dan bertanya: **"Adakah ini keperluan baharu?"**
3. Staf yang mengendalikan tiket memilih: **Raise a change request** atau **Not new scope — fix it**.
4. Keputusan itu boleh diubah sehingga fix digabung (merge). Selepas digabung, ia dikunci (D-319).

**Tiada siapa pun boleh membiarkannya tidak diputuskan:** tiket yang belum diputuskan **tidak memerlukan CR**, dan
tiket yang ditanda "bukan skop baharu" dilayan sebagai bug biasa.

## Risiko masih menentukan sesuatu — bilangan kelulusan, bukan CR

| Tahap risiko | Kelulusan sebelum terbit | Boleh AI laksana sendiri? |
|---|---|---|
| Low | 1 | Ya, untuk langkah persediaan sahaja |
| Medium | 1 | Tidak — AI menyediakan, manusia meluluskan |
| High | 2 | Tidak |

Risiko **tidak** menentukan sama ada CR diperlukan. Ia juga tidak melembutkan semakan keselamatan: fix yang menyentuh
kod keselamatan tetap ditahan (KIV-B), dan AI tidak pernah boleh mengapply, menggabung atau deploy (ADR-0005).

## Di mana nak tukar

**Clients → Rules → New-scope ticket types.** Lalai: *enhancement* dan *change request*. Senarai ini yang menentukan
bila AI berhenti untuk bertanya; ia menggantikan kawalan "Require a change request from" yang telah dibuang.

**Bukan** di: Clients → Service rules (skrin itu tiada lagi), dan bukan pada Risk tier — Risk tier di **Tiket →
Override → Save & pin** hanya menetapkan bilangan kelulusan.

## Jadual penuh (menggantikan risiko × peraturan client)

| Soalan | Siapa jawab | Di mana | Kesan |
|---|---|---|---|
| Adakah ini skop baharu? | Staf yang mengendalikan tiket | Kad keputusan skop pada tiket, atau menu tiket | CR diperlukan / tidak |
| Berapa orang luluskan? | Sistem, ikut Risk tier | Triage → Override → Risk tier → Save & pin | 1 atau 2 kelulusan |
| Adakah ia menyentuh kod keselamatan? | Sistem (KIV-B), manusia melepaskan | Halaman pelepasan (holds) | Fix ditahan sehingga dilepaskan |
| Siapa boleh ubah jawapan "skop baharu"? | Staf, sehingga fix digabung | Menu tiket | Kunci selepas merge (D-319) |

## Nota untuk pembaca dokumen lama

Jadual **risiko tiket × peraturan client** (Never / Low / Medium / High) **ditarik balik**. Menurut D-249 ia pernah
berkuat kuasa, tetapi D-407 membatalkannya pada 26 Nov 2026 dan D-521 mengesahkannya. Jika dokumen lain masih
menunjukkan jadual itu, dokumen itu yang salah — bukan sistem.
