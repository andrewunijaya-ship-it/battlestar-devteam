# Static checks - TC-001..TC-005

Run from the project directory (no server):

```powershell
node C:\Users\Admin\battlestar-devteam\projects\mylrmp\03-dev\checks\static-check.mjs
node C:\Users\Admin\battlestar-devteam\projects\mylrmp\03-dev\checks\static-check.mjs --rev 4fd2bec8
```

`--rev <sha>` reads every file from that git revision. It is the N3 negative
control: the same assertions must fail on `4fd2bec8`, proving the check can
catch missing controls. Transcripts: `static-checks.txt` (new tree, green) and
`static-checks-negative-control.txt` (`4fd2bec8`, 25 failures, exit 1).

`static-check.mjs` runs against the delivery tree
`C:/Users/Admin/work/mylrmp2` (not the volatile Downloads copy) and checks:

- the 7 changed live-path files exist and reports line counts + SHA-256 prefixes;
- Vue SFC `<script>/<template>/<style>` structure;
- `app.css` brace balance and the `.rvp-*` banner;
- TC-004 CSS acceptance: no `.module-grid`, no `.prof-btn`, the topbar rule is
  anchored on `.rvp-topbar` and covers the 7 controls, no
  `.tile-stat.muted { display: none }`, baseline `opacity: .35` kept;
- the full Q3 amendment enumeration (both portals, topbar + sidebar): every
  selector present, both `min-*` pinned with `!important`, `rvp-sidebar` on the
  officer `<nav>`, `rvp-nav` byte-identical, both `.topbar-cari` space-budget
  lines present;
- `config/mylrmp-modules.php` bracket balance and the TC-001 Q2 order;
- TC-004 component acceptance: OfficerLayout `.rvp-topbar`, IndustriLayout
  rail title + `sr-only` hint, Officer Dashboard child-count branches,
  PilihSyarikat transparent border and `prefers-reduced-motion: none`;
- no `resources/views/`, `app/Http`, `routes/` or `database/` path in the
  change set;
- every touched file ends with a newline.

`verify-fix-round-4.mjs` is the fix-round-4 gate: it asserts the two KPI
selectors, the absent shorthand primary rule and a clean SFC compile in both
trees, then prints `ALL CHECKS PASSED`. Transcript: `fix-round4-verification.txt`
(also holds the grep, `cmp`, `diff -rq` and `git status` output).

`verify-fix-round-5.mjs` is the fix-round-5 gate: it asserts the
`960-1100px` media query appears exactly once per tree after the TC-001 revamp
marker with the 2x2 grid rule, and a clean SFC compile in both trees, then
prints `ALL CHECKS PASSED`. Transcript: `fix-round5-verification.txt` (also
holds the grep, `cmp`, `diff -rq` and `git status` output).

`patch-apply.txt` is the two-state apply record (baseline exit 0;
post-image forward exit 1 / reverse exit 0). `diff-evidence.txt` captures the
name-status/stat, staged status, AC2/AC3 greps, hashes and PR #796 facts for
the CR hand-off.

## Not available on this node

- `php -l`, `php artisan view:cache`, `php artisan test`: no `php` binary.
- `vue-tsc`, `npm run build`: no `node_modules/`.

QA/CI must run the PHP/JS toolchain where available. No server was started.
