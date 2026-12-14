# Cross-check — Tugasan ADMIN (Andrew) — 2026-12-14

Brief: `tugas-andrew-modul-admin-2.md` (Irfan, 14 Dis 2026). Code of record: `andrew_dev` @ `b22324af`.
Legend: ✅ done · ⚠ partial · ❌ not done · ⏳ waiting on someone else.

Everything below was re-checked against the repo on 2026-12-14 (grep + browser + test run), not from memory.

## A. T1–T7

### T1 — Reorganise the Pentadbiran Sistem menu
- [x] ✅ Pages grouped by admin work: Pengguna dan akses · Tetapan sistem · Data rujukan · Log audit
      (`config/mylrmp-modules.php` `admin.extra_tabs[*].kumpulan`; `d67a0dd1`). Module page cards grouped the same way
      (`kumpulan_jubin`, `Modules/Show.vue`).
- [x] ✅ Project tools put in their own caption «Alat projek» (Kemajuan Projek, Soalan Bengkel, Studio Dokumen,
      Pustaka Sistem).
- [ ] ⚠ **Super Admin only** for «Alat projek»: on `andrew_dev` it is only a caption, not a permission filter — any
      account that can open ADMIN sees it. Variety branches `andrew/admin-ui-b` / `-c` take those four out of the
      sidebar (`'sisi' => false`), but still no role gate. To finish: add `'can'` (or a Super Admin check in
      `Navigasi`) on those four entries.
- [x] ✅ 2–3 rendered options shown first (`02-design/admin/menu-options.html`, `demos/` A/B1/B2/C); B1 chosen and built.
- [x] ✅ No new top-level menu (NavigasiTest passes).

### T2 — One name per thing, plain words
- [x] ✅ Names: Pengguna · Hak Akses · Permohonan Pentadbiran · Tetapan Sistem · Integrasi Sistem · Pengumuman ·
      Data Rujukan · Zon Penguatkuasaan · Log Audit · Rekod (Syarikat/Produk/Laporan) · Pustaka Sistem (`d67a0dd1`, EN
      labels `c55fa7d0`).
- [x] ✅ `RBAC`, `SLA`, «Jejak Audit», «Pengurusan Pengguna», «Kawalan Akses» — 0 hits in ADMIN pages (grep).
- [x] ✅ Stale «Eksport laporan audit belum ada» note removed; Audit is `status aktif` and states its record count.

### T3 — First view of every ADMIN screen
- [x] ✅ All 8 screens carry purpose + state (+ next action where one exists): Pengguna, Hak Akses, Tetapan Sistem,
      Data Rujukan, Log Audit, Zon, Integrasi, Pengumuman (`keadaan` / `keadaan2` on `PageHeader`; `537dbf1d`,
      `3aa46f58`).
- [ ] ❌ **Module home does not show what waits on the admin.** `/pegawai/modul/admin` opens with figures and the
      grouped cards; there is no «Perlu tindakan anda» block (checked in the browser: `tindakanFor('admin')` returns
      nothing). Brief asks for it, e.g. unprocessed Permohonan Pentadbiran.

### T4 — After approval, show the next step
- [x] ✅ `langkahAdmin()` maps all five forms: `admin.pengguna` → Pengguna; `admin.peranan`, `admin.permintaan_akses`
      → Hak Akses; `admin.konfigurasi`, `admin.keperluan_konfigurasi` → Tetapan Sistem; only when status `lulus`.
      Card «Langkah seterusnya» on `SpecApps/Show.vue` (`3aa46f58`, texts `b22324af`).
- [ ] ❌ «tandakan permohonan selesai apabila perubahan dibuat» — not built: no action/state that closes the
      application after the admin applies the change.
- [ ] ⚠ Two of the five card titles (`admin.permintaan_akses`, `admin.keperluan_konfigurasi`) are not wrapped in
      `__()` — in English the button stays «Buka Hak Akses» / «Buka Tetapan Sistem» in Malay.

### T5 — Screen states and actions
- [x] ✅ Empty states on every ADMIN page; save buttons show «Menyimpan…» while submitting (`form.processing`).
- [x] ✅ Irreversible actions ask first: deactivate account (`Users/Index.vue` `dialog.warning`), delete role
      (`Access/Index.vue`), delete reference value (`DataRujukan/Index.vue`).
- [ ] ⚠ **«(i)» help text beside field labels: not built** — no tooltip/help-icon component on any ADMIN screen
      (grep for Tooltip/NPopover/«bantuan»: 0). Workbook T5 promises «(i) satu ayat bantuan».
- [ ] ⚠ **Used reference values: «Padam», not «Sorok»**. Workbook T5 says used rows get «Sorok» (S-135 still open);
      the code deletes with a confirmation and blocks only on a foreign-key error (`DataRujukanController::destroy`).
- [ ] ⚠ **Loading on list/filter searches**: ADMIN tables are plain tables, no search-level loading state (only
      save buttons show progress). No-permission is the framework 403 page, not a per-screen message.

### T6 — Configuration screens: process duration, fee rates, notification templates
- [ ] ⏳ **Not built — waiting on Syafiq's data model.** / 09-04 notification templates · 09-05 process-duration
      screen · 09-08 fee-rate screen do not exist. `Tetapan Sistem` today holds the general settings (password
      policy, session timeout, MFA, audit retention) plus the existing process knobs (screening limit, RACUN query
      period, three e-IKLAN numbers).

### T7 — Tidy the ADMIN screen code
- [x] ✅ Inline `style="…"` in ADMIN pages: **0** (was 98) — `9a28c82b`, `3c5a3b00`, `0d584752`. (`Modules/Show.vue`
      keeps one `:style` binding for a bar height — dynamic, not an inline style attribute.)
- [x] ✅ `t()` on all 10 ADMIN screens incl. dialogs, empty states, table heads; `en.json` extended each batch
      (`0cd18212`, `60229ae1`, `11370526`, `f864fa0e`, `b22324af`); flash messages via `__()` with `:slots`
      (`2f825d06`).
- [ ] ⚠ Small leftovers: `Users/Show.vue` «Menyimpan…» and «Guna jawatan ini», «Simpan peranan» still literal
      Malay (lines 142, 171).

## B. Acceptance criteria (§4)
- [ ] **New admin finishes 5 tasks unaided** — needs a person; scripted path to try with a stopwatch:
      1. daftar pegawai: `/pegawai/pengguna` → «+ Daftar Pengguna» → isi → «Simpan Pengguna»
      2. ubah peranan: `/pegawai/pengguna` → klik baris → «Simpan Peranan»
      3. nyahaktif akaun: `/pegawai/pengguna` → baris → «Nyahaktif» → dialog »»
      4. tambah nilai rujukan: `/pegawai/data-rujukan` → «+ Tambah»
      5. cari log tindakan: `/pegawai/audit` → tapis «Pengguna» → «Tapis»
- [x] ✅ Every ADMIN screen states purpose, state and next step (8 screens). ⚠ module home missing the waiting list
      (see T3).
- [x] ✅ One name per thing; no unexplained jargon (grep 0 for RBAC/SLA/Jejak Audit/Kawalan Akses).
- [x] ✅ Empty/error/no-permission states exist; irreversible actions ask first. ⚠ no-loading on list, no (i) help.
- [x] ✅ Menu items only to accounts that can open them; `NavigasiTest` passes.
- [x] ✅ ADMIN test classes pass on 2026-12-14: `AddUserTest AdminAliranTest AdminKebenaranTest KawalanAksesTest
      DataRujukanTest SystemConfigTest UserLifecycleTest ZonPenguatkuasaanTest SuperAdminMasukSebagaiTest
      AuthAuditTest NavigasiTest` → **66 passed, 1 skipped, 1001 assertions**.
- [x] ✅ `vue-tsc --noEmit` → **37** errors (pre-existing baseline, none new).
- [ ] ⚠ Browser check at 1440 and 390: screenshots exist for the ADMIN screens at 1440 (and 390 for Pengguna in
      `t3-firstview/`), but a full 390 pass over all 8 screens after T7 is not recorded.
- [x] ✅ No new `style="…"`; new text through `t()` (except the two T4 titles and two Users/Show labels above).
- [ ] ⚠ Before/after screenshots per changed screen: after shots in `02-design/admin/t7/` (10 files); before shots
      exist for the ADMIN menu (`images/current-admin-1440/390.png`) and the page-grouping study, not per screen.

## C. Open DOA questions (§2.3) — nothing decided as fact
Still unanswered: S-069, S-071, S-072, S-136, S-135, S-073, S-074, S-249, S-250, S-251, S-811, S-252, S-653.
Where a choice was needed the simplest was built and recorded: T4 does links only (no automatic change, S-071);
T5 keeps delete-with-guard (S-135 not answered).

## D. How to verify it yourself
```
cd C:\Users\Admin\work\mylrmp2
git checkout andrew_dev && git log --oneline -1          → b22324af
C:\Users\Admin\tools\php83\php.exe artisan test --filter='AddUserTest|AdminAliranTest|AdminKebenaranTest|KawalanAksesTest|DataRujukanTest|SystemConfigTest|UserLifecycleTest|ZonPenguatkuasaanTest|SuperAdminMasukSebagaiTest|AuthAuditTest|NavigasiTest'
npx vue-tsc --noEmit 2>&1 | grep -c "error TS"            → 37
grep -rc 'style="' resources/js/Pages/Officer/{Users,Access,Config,DataRujukan,Audit,ZonPenguatkuasaan,Integrations,Announcements}/*.vue | grep -v ':0$'   → (empty)
```
Screens (as `admin@doa.gov.my`, via «Lihat Akaun Demo»): `/pegawai/modul/admin`, `/pegawai/pengguna`,
`/pegawai/kawalan-akses`, `/pegawai/konfigurasi`, `/pegawai/data-rujukan`, `/pegawai/audit`,
`/pegawai/zon-penguatkuasaan`, `/pegawai/integrasi`, `/pegawai/pengumuman`.

T1 menu variants (three branches, see `11-artifacts/admin-ui-tiga/`):
`C:\Users\Admin\work\lrmp-demo-runner\TUKAR-UI.cmd a|b|c`.

## E. Remaining work to close the brief
1. T1: gate «Alat projek» to Super Admin (or adopt branch B, where they leave the sidebar).
2. T3: add the «menunggu» block on `/pegawai/modul/admin` (pending Permohonan Pentadbiran) — reuse the
   `tindakan` card that other modules already use.
3. T4: close the application after the change (needs a decision or an explicit «Tandakan selesai» action); wrap the
   two remaining titles in `__()`.
4. T5: (i) help sentence per field; «Sorok» for used reference values (S-135) instead of «Padam»; loading state on
   list filters; 390px pass over all 8 screens with screenshots.
5. T6: after Syafiq's model (12-20): 09-05, 09-08 first, then 09-04.
6. Before-screenshots per changed screen for Irfan's review.
