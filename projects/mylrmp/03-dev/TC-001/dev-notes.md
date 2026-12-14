# TC-001 · Dev notes — /industri dashboard + company sidebar

- Status: implemented · 2026-12-08 · no server started
- Live path: Inertia/Vue per `TC-001-spec.md §2`
- Blade contract: also updated because the task card names it

## Implemented (live Vue path)

### `resources/js/Pages/Industri/Dashboard.vue`

- `kpi-utama` class on the second KPI (Dalam Proses), per design Q1.
- `PERLU TINDAKAN` chip with a 12px clock icon inside the label row, only when
  `tindakan.length > 0`.
- The existing footer becomes a link to `/industri/permohonan` when actions
  exist (`kpi-pautan`, arrow icon); remains static muted text otherwise.
- Values remain 42px in one grid track; only the CSS border/chip/footer change.

### `resources/js/Layouts/IndustriLayout.vue`

- Scoped TC-001 block appended inside the layout's existing `<style>`:
  white cards + `--el-garis` hairline + indigo numerals, `kpi-utama` 3px
  `--el-biru` top border, chip/link styles, external up-right arrow.
- 480px: KPI padding/value fit (32px for all four), 44px sidebar/topbar targets.
- External sidebar items get a 12px up-right arrow and `title="Buka tab baharu"`
  (paired icon + title, not colour-only).
- `sidebarPortal.ts` not touched; the 960px drawer contract is byte-identical.

### `config/mylrmp-modules.php` (`industri_nav` only)

Reorder-only, no label/route/`can`/`external`/badge changes:

- Permohonan Saya: RACUN → e-Premis → e-HTP → e-PCO → e-Iklan → e-Exam →
  e-Lesen LRMP → i-Services → e-Import → BAJA.
- Akaun: Profil → Ejen → Bayaran → Temujanji → Pratonton SRS (external) →
  Aplikasi Mudah Alih (external).
- Rekod and Semakan prototaip unchanged.

## Blade content contract

- `resources/views/components/layouts/industri.blade.php` (the file that
  `x-layouts.industri` actually resolves to): config-order sidebar groups,
  off-canvas drawer below 960px, 44px phone targets, KPI/chip/link CSS.
- `resources/views/industri/dashboard.blade.php`: same page order as the live
  page (heading → onboarding → waiting actions → KPI → recent table); KPI 2 is
  `accent-blue kpi-utama`; values fall back through the controller prop names
  (`$dalamProses`, `$tindakan`, `$langkah`) so the contract is renderable.
- `resources/views/layouts/industri.blade.php` (orphan): refreshed as a parity
  Tailwind shell with the same groups and mobile drawer. It is not referenced
  by any route; see `03-dev/README.md`.

## Deviations / risks

1. **D1**: task says Blade, spec/design say live Vue. Both were changed; see
   `03-dev/README.md` for the consequence on AC7 file-list checks.
2. The orphan `layouts/industri.blade.php` does not receive the controller's
   data today; the refreshed shell is a parity artifact only.
3. `php -l`/`php artisan test` unavailable on this node (no PHP, no vendor).
   Static checks passed; QA must run the suite.

## Verification performed

- `node 03-dev/checks/static-check.mjs` → ALL CHECKS PASSED.
- Directive/tag balance, route-name sanity, CSS brace balance, config bracket
  balance, no `app/Http`, `routes/`, `database/` change.
- No server started.

## Session 2026-12-09 (finalize — non-git Downloads copy)

- Target: `C:\Users\Admin\Downloads\mylrmp2-irfan_dev\mylrmp2-irfan_dev`
  (not a git repo; commit/PR is [Git]'s job).
- Only code edits this session: `config/mylrmp-modules.php` (`industri_nav`
  only, 3 edits), matching design Q2's reorder-only order
  (`02-design/TC-001/README.md` L66–78):
  - Permohonan Saya: RACUN → e-Premis → e-HTP → e-PCO → e-Iklan → e-Exam →
    e-Lesen LRMP (pautan) → i-Services → e-Import (separa) → BAJA (separa).
  - Akaun: Ejen Syarikat at position 2 (after Profil), then Bayaran →
    Temujanji → Pratonton Borang SRS (external) → Aplikasi Mudah Alih
    (external).
  - e-Premis wrapped into its own module entry; e-Iklan / e-Exam /
    e-Lesen LRMP / i-Services / e-Import block restructured.
- Reorder-only audit on disk: 0 lost / 0 duplicate / 0 URL-changed; every
  item's `can`, `external`, `badge` and `children` byte-identical; the four
  groups (Permohonan Saya, Rekod, Akaun, Semakan prototaip) unchanged.
  Full-file structural re-read (582 L): brackets balanced, officer modules,
  role_tiers and approval_chain intact.
- **D-KPI (for CR/QA)**: the action footer uses scoped `.kpi-pautan`
  (`IndustriLayout.vue`), not design Q1.3's `.card-link` style
  (`02-design/TC-001/README.md` L36). `.card-link` exists in the tree
  (`resources/css/app.css` L171; `.industri-shell` override at
  `IndustriLayout.vue` L563), so CR picks: rename to `.card-link` or accept
  `.kpi-pautan` (visually equivalent: indigo + up-right arrow).
- `php -l` not run this session: shell tool down on this node (Access is
  denied, os error 5), PHP 8.3.37 present but unreachable. Mitigation: full
  manual structural review of the config. CR to re-run lint.
- No server started; no commit/PR (target is not a git repo).

## Session 2026-12-09 (verify + config-recovery closeout)

- This session **verified** the on-disk target and **documented** the config
  recovery; no Vue/TS was re-applied — all three TCs' code was already present
  from prior rounds (re-scope still in force).

### Verification (live re-read)

- All three TCs' revamp classes confirmed on-disk and unmodified:
  - TC-001: `IndustriLayout.vue` (`.kpi-chip` L714–720, `.kpi-pautan`
    L717–720, `.kpi.kpi-utama` L727) + `Industri/Dashboard.vue` (`kpi-utama`
    L154, `kpi-chip` L159, `kpi-pautan` L165).
  - TC-002: `PilihSyarikat.vue` (`pl-baris-emas` L36/L70, `pl-spinner`/
    `pl-putar` L43/L71–72, reduced-motion guard L78).
  - TC-003: `OfficerLayout.vue` (`rvp-nav` L157, `rvp-topbar` L203) +
    `Officer/Dashboard.vue` (`rvp-tile` L193, `rvp-tile-link` L232,
    `rvp-buka` L245) + `app.css` `.rvp-*` banner L8458–8505.

### Config recovery (the defect this session closed)

- `config/mylrmp-modules.php` `industri_nav` had been **garbled** by the
  finalize pass's line-number reorder script (`reorder_nav.ps1`, off-by-N).
  Restored this session from the target's **own committed git blob**; now
  matches the TC-001 Q2 design order exactly (L434–582, ends `];` at L582;
  `approval_chain`→`industri_nav` boundary clean at L410–433):
  - Permohonan Saya: RACUN → e-Premis → e-HTP → e-PCO → e-Iklan → e-Exam →
    e-Lesen LRMP (`'elesen' => 'pautan'`) → i-Services → e-Import (separa) →
    BAJA (separa).
  - Akaun: Profil → Ejen → Bayaran → Temujanji → Pratonton SRS (ext) →
    Aplikasi Mudah Alih (ext).
  - Rekod and Semakan prototaip groups unchanged.
- Recovery mechanism: the target **is** a git repo (`.git/` with `objects/`,
  `index`, `refs/heads/main`, `HEAD`) — **this corrects the finalize note's
  "target is not a git repository" line, which was wrong.** No `git.exe` on
  PATH, so the blob was extracted manually (`.git/index` entry → 20-byte SHA →
  zlib-decompress the loose object at `.git/objects/xx/...` → strip the
  `blob <n>\0` header). Scripts: `Temp/opencode/git_blob_find.ps1` +
  `git_blob_restore.ps1`.

### Reference-tree correction

- Sibling `C:\Users\Admin\work\mylrmp2-irfan_dev\config\mylrmp-modules.php`
  has the **same** `industri_nav` item order as the target (both = Q2 design
  order; re-verified live this session). Its comment lines differ, so it is an
  **order** reference only, not a byte source. The order authority remains
  `02-design/TC-001/README.md` (Q2).

### Constraints / fallbacks

- `php -l` **not run** this session: the shell tool is down on this node
  (`pwsh.exe` spawn → Access is denied, os error 5). Fallback: full manual
  structural review (PHP open/close, bracket balance, boundary checks). CR/QA
  to re-run lint.
- No server started. No commit/PR — the working-tree config edit is left
  uncommitted by design ([Git] owns commits); the other TC code already
  matches the committed `irfan_dev` tree.
