# ADMIN menu variants A / B / C / Mega+stepper (T1) — change artifact

Static comparison page, regenerated 15 Dec 2026 from the **live sidebar of each branch** (`branches.json` =
captured DOM: captions + item labels in order; screenshots 1440 + 390 re-taken from the same run). Open `index.html`.

GitHub branches (repo `developer-unijaya/mylrmp2`, all from `andrew_dev` @ `b22324af`):

| Variant | GitHub branch URL | Sidebar (captured) |
|---|---|---|
| A | https://github.com/developer-unijaya/mylrmp2/tree/andrew/admin-ui-a | 9 items + Ringkasan, 4 captions (Pengguna dan akses, Tetapan sistem, Log audit, Data rujukan) |
| B | https://github.com/developer-unijaya/mylrmp2/tree/andrew/admin-ui-b | 12 items + Ringkasan, 5 captions (+ Rekod) |
| C | https://github.com/developer-unijaya/mylrmp2/tree/andrew/admin-ui-c | 12 items + Ringkasan, 5 captions (6 visible + 6 under «Lagi (cari)») |
| Mega+stepper | https://github.com/developer-unijaya/mylrmp2/tree/andrew/admin-ui-mega | 12 items + Ringkasan, 5 captions, stepper + flow-map badges + P.Pemuka + notification badge |

| Variant | GitHub branch | ADMIN sidebar | Groups |
|---|---|---|---|
| A — four task groups | `andrew/admin-ui-a` | 9 items | 4 (Pengguna dan akses, Tetapan sistem, Log audit, Data rujukan) |
| B — four groups + Rekod (proposed) | `andrew/admin-ui-b` | 12 items | 5 |
| C — six daily tasks + «Lagi (cari)» | `andrew/admin-ui-c` | 6 + 6 folded | 5 |
| Mega + stepper | `andrew/admin-ui-mega` | 12 (B base) | 5 |

Shared changes on every branch:
- a numbered guide strip «Ikut urutan ini» at the top of the module page (5 steps, each a link to its screen);
  A adds a note that Records moved to Pendaftaran Racun, C adds a note that the rest is under «Lagi (cari)»;
- the sidebar drops items already reachable elsewhere (`Profil Saya`, `Carta Organisasi` in the account menu) and the
  four project tools, via `'sisi' => false` in `config/mylrmp-modules.php` (still in the registry);
- English strings in `resources/lang/en.json`.

Screenshots: `a|b|c-1440.png` and `a|b|c-390.png` (also `.webp` used by the page).

Mega + stepper (`andrew/admin-ui-mega`, from B): a «Menu» button in the top bar opens «Semua menu» — every module the
account can open as a column (code + name, pages under the sidebar captions); `officerModuleCtx.panduan` feeds a
numbered stepper above every ADMIN screen (done steps coloured, current step filled, hint in the title). The hint
card on the module page is removed in this variant; the stepper replaces it. `screenshots m-1440 / m-390`.

Local demo: `C:\Users\Admin\work\lrmp-demo-runner\TUKAR-UI.cmd a|b|c|m` switches the working copy to the branch and
opens `http://127.0.0.1:8000/pegawai/modul/admin`.

Verification on each branch: `NavigasiTest|AdminAliranTest` 15 passed / 1 skipped / 333 assertions; `vue-tsc` 37
pre-existing errors, none new; `npm run build` ok on B (A and C reuse the same build).
