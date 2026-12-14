# TC-002 · Dev notes — /industri/pilih-syarikat listing + sidebar

- Status: implemented · 2026-12-08 · no server started
- Live path: `resources/js/Pages/Industri/PilihSyarikat.vue`
- Blade parity: new `resources/views/industri/pilih-syarikat.blade.php`

## Implemented (live Vue path)

### `resources/js/Pages/Industri/PilihSyarikat.vue`

- Current company row gets `pl-baris-emas` (3px indigo left accent), keeping the
  existing `st st-ok` "Sedang digunakan" badge and `btn-primary` wording — the
  designed triple-paired signal.
- Busy button now renders a 12px spinner beside "Sedang bertukar…"; all buttons
  remain disabled while `memilih` is set; `aria-busy` retained.
- Empty/defensive state: `.empty` block with "Tiada syarikat dalam senarai" and
  a "Mohon mewakili syarikat" CTA to `/industri/mewakili`; the existing footer
  link is kept.
- Scoped style block adds the 3px accent, spinner motion, and the 480px stacked
  row with full-width ≥44px controls.
- No new sidebar item (design Q5 / AC4): the picker is still reached from the
  account menu, so 0 nav items are active on this route.

### Shared sidebar

TC-001's `IndustriLayout.vue` changes apply here unchanged: same groups, labels,
active-state logic and mobile drawer.

## Blade parity

New `resources/views/industri/pilih-syarikat.blade.php` mirrors the design with
`x-layouts.industri`: one form/button per company, current-row accent + badge,
SSM/role meta line, empty state and mewakili footer. It posts to the existing
`industri.syarikat.pilih.store` route with `@csrf`; the controller and
`EjenSyarikat` are untouched.

Important: no route renders this Blade view today. `routes/web.php` still sends
`/industri/pilih-syarikat` to `PilihSyarikatController@show`, which returns
`Inertia::render('Industri/PilihSyarikat')`. The Blade file exists only to
honour the task's named files; the live implementation is Vue.

## Deviations / risks

- D1 unresolved: both paths changed (see `03-dev/README.md`).
- `php -l`/`php artisan test` unavailable (no PHP, no vendor). Static checks
  passed; QA must run the PHP suite.

## Verification performed

- `node 03-dev/checks/static-check.mjs` → ALL CHECKS PASSED.
- Blade directive/tag balance, Vue SFC structure, route names checked.
- No server started.

## Session 2026-12-09 (finalize — non-git Downloads copy)

- No code edits this session on TC-002 files. Verified on-disk:
  `resources/js/Pages/Industri/PilihSyarikat.vue` and the shared
  `IndustriLayout.vue` sidebar already carry the delivered implementation
  (prior "irfan" pass); nothing to re-apply.
- This session's TC-001 `industri_nav` reorder (config-only,
  `config/mylrmp-modules.php`) also changes this route's sidebar order — same
  reorder-only guarantee (0 lost / 0 dup / 0 URL-changed); the picker page
  itself is unaffected.
- `php -l` not run this session (shell tool down on this node); manual
  review done. CR to re-run.
- No server started; no commit/PR (target is not a git repo).

## Session 2026-12-09 (verify + config-recovery closeout)

- No code edits on TC-002 files. Verified on-disk: `PilihSyarikat.vue` carries
  the delivered revamp — `pl-baris-emas` current-row accent (L36 template,
  L70 rule), `pl-spinner`/`pl-putar` busy state (L43/L71–72) with the
  reduced-motion guard (L78); the shared `IndustriLayout.vue` sidebar is
  unchanged. Nothing to re-apply.
- This session's config work (TC-001 `industri_nav` reorder) also governs this
  route's sidebar order — same reorder-only guarantee; the picker page itself
  is unaffected.
- The config **recovery** and the **"target is a git repo" correction** are
  recorded under `TC-001/dev-notes.md` (Session 2026-12-09 closeout); they
  apply to the shared `config/mylrmp-modules.php`.
- `php -l` not run (shell down on this node); manual review done, CR re-runs.
  No server started; no commit/PR.
