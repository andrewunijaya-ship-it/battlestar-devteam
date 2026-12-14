# MYDLV-0001 — mengapa pembaikan tidak pernah selesai

Diagnosis kegagalan · tiket SupportOS #62 · eksport 2026-12-10 09:46:54 · dibuka 2026-11-26 10:07:10

> **Pembetulan, 2026-12-11.** Semakan kod dalam §3 menggunakan `Downloads/mydlv_cr-main`, yang **bukan** pokok yang
> digunakan (kedua-dua salinan berbeza pada 1,255 fail). Terhadap `mydlv_cr-main_prod_ghost` yang sah, cadangan #87
> adalah betul: pagar rollBack lalu melontar (497–499), catch rollBack sekali lagi pada transaksi null (661–663),
> permintaan mati sebagai 500, dan jQuery memaparkan dialog generik. Patch #87 lulus `git apply --check` dan `php -l`.
> Jadi pembaikan gagal pada pengumpulan bukti dan pada semakan — bukan pada patch. Lihat S2 §0–§1.

## Penilaian

Sebelas hari, tiga panggilan Opus, $5.49, dua cadangan pembaikan dan satu cawangan pratonton yang telah ditolak — hasilnya
**sifar baris digabungkan**. Rekod larian itu sendiri kini bercanggah: `status: awaiting_approval` bersama
`failure_kind: tests_failed`, `current_step: prepare`, `finished_at: null`.

Ada dua kegagalan berasingan yang bercampur di sini:

- **Saluran paip gagal dalam tujuh cara yang merupakan kecacatan kod dalam SupportOS** (bukan dalam MyDLV). Yang paling
  serius: jawapan jujur "saya tidak dapat mengesahkan kecacatan" direkodkan sebagai *kegagalan ujian*, dan saluran paip
  tiada hasil untuk "saya perlukan satu fakta daripada manusia" walaupun `AgentRunStatus::AwaitingHuman` sudah wujud.
- **Kecacatan MyDLV masih belum terbukti.** Satu-satunya fakta yang menentukan cawangan mana yang tercetus — teks mesej
  ralat — tidak pernah ditangkap, walaupun tangkapan skrin yang memuatkannya telah dilampirkan pada 10:07:10 dan jawapan
  peringkat pertama meminta pelapor menghantar tangkapan skrin *sekali lagi*.

## 1. Apa yang pasti, daripada rekod

| Fakta | Bukti |
|---|---|
| Laporan: ralat semasa klik butang hantar pada penyata Oktober 2026, halaman `index.php`, Chrome 158 | badan tiket #62 |
| Tangkapan skrin dilampirkan 10:07:10, 123,047 bait | `ticket_attachments` #35 |
| Ditapis 19 saat kemudian oleh pengguna admin klien #17, `screening: forwarded` | audit #36748 |
| Triage: `application_bug`, keterukan **high** → kemudian dipaksa **medium**, risiko medium, keyakinan 0.6 | audit #36751, #36779 |
| Larian #72: pre_scan bersih → screen boleh tindak (0.85) → skop selesai → laluan siasat | `agent_run_steps` #428–431 |
| Cubaan #23 (10:07:34–10:16:09): 0 fail, hasil `gave_up`; cadangan #86 mempunyai **diff kosong** | `ai_attempts` #23, `repair_proposals` #86 |
| Cadangan #86 betul untuk menolak: ia menyenaraikan empat calon punca data/persekitaran daripada meneka | ringkasan #86 |
| Namun ia direkodkan sebagai **larian gagal dengan `failure_kind: tests_failed`** | audit #36778 |
| Ditolak 10:20:27 dengan nota "repair again" → cubaan semula dijalankan sebagai **ai_task #103**, bukan larian (`agent_run_id: null`) | kelulusan #74, `ai_tasks` #103 |
| Cubaan #24 (10:20:28–10:31:33): cadangan #87, satu fail, diff dua hunk sebenar | `ai_attempts` #24 |
| Cadangan #87 dilekatkan semula pada larian #72 **secara manual** pada 2026-12-07 | audit #40036 |
| Cawangan pratonton ditolak sebelum kelulusan: `agent/run-72-mydlv-0001-error-semasa-klik-button-subm` | langkah #443 |
| Ditolak 2026-12-07 09:22:11 dengan nota **"CR uiasgdluxwgasliudxkhaw.s"**, dan teks yang sama disiarkan sebagai komen boleh dilihat klien serta sebagai `out_of_scope_reason` | kelulusan #76, nota #112, audit #40046 |
| Status tiket masih `triaged`; `change_request_decision` null; `assigned_to` tidak pernah ditetapkan | `tickets` #62, `auto_assignments` #8–#9 |
| 7 daripada 8 item bukti kekal `required`, termasuk `error_stack` dan `page_url` (URL itu ada dalam badan tiket) | `ticket_evidence_items` #337–#343 |
| Tiada satu baris log pelayan menyebut tiket ini, lariannya atau cadangannya | eksport, bahagian akhir |

## 2. Rantaian kegagalan — tujuh kecacatan dalam SupportOS

**F1 · Wang dibelanjakan sebelum bukti dikumpul.** Lapan item bukti dicipta; hanya `description` dikumpul. `error_stack`,
`environment`, `deployed_commit`, `repro` dan `similar_tickets` kekal `required` — dan pembaikan tetap dijalankan, dengan
Opus, dua kali. `page_url` kekal `required` walaupun badan widget sudah mengandungi URL itu, jadi fakta yang boleh
dikumpul secara automatik pun tidak dikumpul. Saluran paip yang tahu bezakan "required" dengan "collected" tidak boleh
memanggil model berharga $1.90 sebelum item penentu ada.

**F2 · Jawapan peringkat pertama meminta apa yang tiket sudah ada.** Nota #109 meminta "mesej ralat atau tangkapan skrin
yang tepat" — tangkapan skrin itu ialah lampiran #35, dimuat naik dua minit sebelum nota. Pelapor tidak pernah menjawab,
dan tiket senyap selama 11 hari. Pembantu itu mempunyai metadata lampiran dan tidak menggunakannya; jawapan peringkat
pertama yang meminta bukti yang sudah dilampirkan mengajar pelapor bahawa melapor tidak berguna.

**F3 · Penolakan jujur direkodkan sebagai kegagalan ujian.** Cubaan #23 membuat kesimpulan, dengan betul, bahawa suntingan
kod hanyalah tekaan. Hasil itu tiada tempat dalam mesin keadaan, jadi ia jatuh ke langkah ruang kerja, di mana
`PatchGuard` menolak patch kosong/stub dengan "The patch contains no file header", dan `AdvanceAgentRun.php:532`
kemudian melabel larian itu:

```php
WorkspaceOutcome::Failed => $this->fail($run, $result->reason,
    $result->setup ? $result->setupKind() : AgentFailureReason::TestsFailed),
```

Tiada ujian dijalankan. Tiada apa dikompil. Teks sebab adalah tentang pengepala patch, tetapi jenisnya berkata
`tests_failed`. Inilah kecacatan paling merosakkan dalam rekod ini: ia meletakkan punca palsu pada larian, ia menjadikan
angka corong "gagal selepas diluluskan" tidak boleh dipercayai, dan ia menghukum tingkah laku yang produk mahu daripada
model (enggan meneka). `AgentRunStatus::AwaitingHuman` sudah wujud untuk keadaan ini dan tidak digunakan.

**F4 · Cubaan semula kehilangan asal-usulnya.** Penolakan #86 memulakan `ai_task` #103, yang cubaan #24-nya mempunyai
`agent_run_id: null`. Cadangan #87 oleh itu bukan milik mana-mana larian sehingga manusia melekatkannya pada 7 Disember.
Sebarang soalan "cubaan mana yang menghasilkan diff yang kita luluskan?" tidak boleh dijawab daripada model data
sekarang.

**F5 · Penolakan cadangan menjadikan cawangan pratontonnya yatim.** Cawangan ditolak sebelum kelulusan (memang direka
begitu), dan penolakan menetapkan `preview_branch` kepada null (audit #40049) tanpa merekod sama ada cawangan itu
dipadamkan. Sama ada cawangan itu kini rujukan `agent/run-*` yang tidak dijejaki pada hos, atau ia telah dipadam dan
rekod tidak boleh membuktikannya. Kedua-duanya lebih buruk daripada menyimpan rujukan dan keadaannya.

**F6 · Tiket ditutup dengan cara tiada siapa boleh bertindak.** `out_of_scope: with_client` dengan sebab
"CR uiasgdluxwgasliudxkhaw.s", teks mengarut yang sama disiarkan sebagai komen boleh dilihat klien,
`change_request_decision` null, tiada rekod permintaan perubahan, tiada penjelasan dalam bahasa biasa untuk klien, dan
status kekal pada `triaged`. SLA dijeda pada cap masa yang sama. Pelanggan yang membaca nota #112 diberitahu, pada
hakikatnya, "CR uiasgdluxwgasliudxkhaw.s".

**F7 · Tiada siapa memiliki tiket ini.** `assigned_to` null sepanjang hayat tiket. Auto-agihan berjalan dua kali dan
mengembalikan `nobody_fits` dengan `funnel: {team: 0, receiving: 0, under_limit: 0}` — projek itu langsung tiada ahli
pasukan, jadi setiap tiket widget di atasnya tiada pemilik secara reka bentuk. "Pemilik tiket" dalam dokumen aliran
tiada manusia sehinggalah Emysha campur tangan secara manual 12 minit kemudian, dan sekali lagi lima minggu kemudian.

| Kos MYDLV-0001 | |
|---|---|
| Perbelanjaan model | **$5.49** (repair $1.898481 + impact $1.831896 + repair $1.755391 + triage/first-level/embed $0.007247) |
| Cache dibaca | 3,583,466 token |
| Masa dinding model | 846 s (14 min) dalam tiga panggilan, 77 pusingan alat |
| Telah berlalu | 11 hari, 0 baris digabungkan, 2 cadangan, 2 penolakan |

## 3. Kecacatan MyDLV itu sendiri — munasabah, masih belum terbukti

Cadangan #87 menamakan dua kecacatan dalam `frontend/controllers/returnapplication/ReturnApplicationController.php`
(`actionSaveFormData`). Mesin ini tiada salinan MyDLV, jadi ini dakwaan cadangan itu, bukan bacaan kod yang disahkan:

- **D1 — nombor berjalan ikut tempoh boleh bermula semula.** Kaunter ialah `MAX(SUBSTR(reap_registrationno,-5,4))` yang
  ditapis oleh `DATE_FORMAT(reap_datefrom,'%Y%m') = period` dan kod stesen 3 aksara. `reap_datefrom` ialah medan borang
  (`tarikh_mula`) yang ditaip pengguna; `reap_period` ialah lajur yang ditulis oleh tindakan ini sendiri. Mana-mana rekod
  tempoh itu yang `reap_datefrom`-nya kosong atau salah bulan tercicir daripada `MAX`, kaunter bermula semula pada `0001`,
  dan nombor yang dibentuk bertindih dengan nombor yang sudah dikeluarkan untuk stesen dan bulan itu — kegagalan yang
  hanya muncul pada bulan terjejas. Penjana kembar `generateBodReferenceno()` dalam
  `console/controllers/returns/LeviController.php` sudah memagari perkara ini dengan gelung kewujudan, sebab itulah
  pembaikannya kelihatan boleh dipercayai.
- **D2 — laluan ralat ranap dan bukan melaporkan.** Pengendali ialah `catch (\Exception)` dan memanggil
  `Yii::$app->db->transaction->rollBack()` tanpa syarat. Selepas cawangan yang sudah rollBack dan melontar semula, ia
  merujuk transaksi tertutup/null dan permintaan mati dengan fatal PHP: AJAX menerima 500, callback `success` jQuery
  tidak pernah berjalan, dan pengguna melihat butang yang tidak berbuat apa-apa. Bentuk yang sama ada satu baris lebih
  awal: `$statcode = $app->aiap_primarydepaturecode` dibaca *sebelum* pagar `empty($app->aiap_primarydepaturecode)` yang
  ditulis untuk menangkapnya.

Kedua-duanya selaras dengan simptom, dan D2 menerangkan "tiada apa berlaku" lebih baik daripada mana-mana mesej pagar.
Tetapi rekod tidak dapat membuktikan cawangan mana yang tercetus, dan ia tidak akan dapat sehingga seseorang melihat
bukti yang sudah ada dalam sistem.

### Langkah seterusnya yang paling murah, sebelum sebarang kod

1. **Buka lampiran #35** (`tickets/1/62/VaThNLMXnVm3DJtSU7MxAT8GzBKk3Im0RdwwUI0f.png`, 123 KB). Teks dialog merah itu ada
   dalam imej tersebut. Ini mengambil satu minit dan menentukan cawangannya.
2. Baca `MESSAGE` JSON daripada `r=returnapplication/return-application/save-form-data&stat=1` dalam tab Network
   pelapor, atau baris `Yii::error` untuk penghantaran itu.
3. Kemudian: `No Station Code…` / `Permohonan Sudah Pun Telah Dihantar` / `Pembayaran telah pun dibuat` /
   `SESSION TIMEOUT…` → data atau sesi, rawatan di admin MyDLV, tiada perubahan kod. Respons kosong atau HTTP 500 tanpa
   dialog → D2 disahkan, dan cadangan #87 ialah pembaikannya. `reap_registrationno` bertindih pada 202610 → D1 disahkan.

## 4. Apa yang perlu dibaiki, mengikut urutan

| # | Pembaikan | Di mana | Mengapa penting |
|---|---|---|---|
| 1 | Buka lampiran; letakkan teks mesej pada tiket | proses sokongan | Menukar tekaan 11 hari kepada penentuan 1 minit |
| 2 | Cadangan tanpa perubahan berakhir di `awaiting_human` dengan soalan-soalannya — tiada langkah ruang kerja, tiada jenis kegagalan | `ProposeRepair`, `AdvanceAgentRun.php:532` | Penolakan jujur model mesti menjadi hasil kelas pertama |
| 3 | Kegagalan ruang kerja berhenti lalai kepada `TestsFailed`; tambah jenis `patch_refused` yang membawa sebab | `AdvanceAgentRun.php:532`, `AgentFailureReason` | Punca palsu meracuni corong dan UI |
| 4 | Pagar bukti: tiada panggilan pembaikan selagi `error_stack` atau `page_url` `required`; kumpul URL daripada badan widget secara automatik | `RepairGate`, pengumpul bukti | Hentikan tekaan $1.90; fakta itu percuma |
| 5 | Peringkat pertama mesti membaca lampiran sedia ada sebelum meminta satu | prompt/konteks peringkat pertama | Pelapor diminta dua kali untuk apa yang sudah ada |
| 6 | Nota penolakan mesti berisi; `out_of_scope: with_client` mesti memerlukan rekod CR dan nota klien dalam bahasa biasa, serta memindahkan tiket ke status terminal | `RejectRepairProposal`, tindakan `out_of_scope` | "CR uiasgdluxwgasliudxkhaw.s" sampai kepada pelanggan |
| 7 | Kekalkan `preview_branch` semasa penolakan, atau padam cawangan dan rekod pemadaman | aliran pratonton/penolakan | Tiada rujukan `agent/run-*` yatim |
| 8 | Cuba semula daripada cadangan yang ditolak membawa `agent_run_id` | penciptaan `ai_tasks` | Asal-usul mesti kekal selepas cubaan semula |
| 9 | Projek tanpa ahli pasukan tidak boleh auto-agih `nobody_fits` secara senyap; hantar ke baris gilir helpdesk dengan pemilik bernama | `AutoAssign` | Tiket tanpa pemilik tiada SLA yang bermakna |

## 5. Ujian penerimaan

1. Cadangan dengan `affected_files: []` berakhir di `awaiting_human`, menyenaraikan soalan, tiada langkah `workspace` dan
   tiada `failure_kind`.
2. Patch yang ditolak `PatchGuard` disimpan sebagai `patch_refused`, tidak pernah `tests_failed`.
3. Bila `error_stack` `required`, tiada panggilan pembaikan dibuat, dan UI menyatakan bukti mana yang hilang dan siapa
   membekalkannya.
4. Tiket widget yang badannya mengandungi URL mempunyai `page_url` dikumpul secara automatik.
5. Nota penolakan kurang 12 aksara, atau tanpa id permintaan perubahan pada keputusan `out_of_scope: with_client`,
   ditolak oleh pengesahan.
6. `out_of_scope: with_client` memerlukan id CR, menulis nota boleh dilihat klien dalam bahasa Melayu biasa, dan
   memindahkan tiket keluar daripada `triaged`.
7. Selepas penolakan, sama ada `preview_branch` masih boleh diselesaikan pada hos, atau cawangan sudah tiada *dan*
   pemadaman direkodkan.
8. Cubaan semula daripada cadangan yang ditolak mempunyai `agent_run_id` bukan null pada `ai_attempt`-nya.

## 6. Tidak disahkan di sini

- Sumber MyDLV tiada pada mesin ini; D1/D2 ialah dakwaan cadangan, diperiksa dari segi kemunasabahan sahaja.
- Tangkapan skrin tidak disertakan dalam eksport; teks dialog tidak diketahui.
- Tiada baris log pelayan untuk tiket ini dalam eksport, jadi tiada cawangan boleh disahkan.
- Sama ada cawangan pratonton masih wujud pada hos.
- Sama ada pelapor pernah dijawab selepas nota #109.
