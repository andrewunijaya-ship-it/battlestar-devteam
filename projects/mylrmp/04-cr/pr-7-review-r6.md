# PR #7 — Review R6: D3 close-out (TC-001 KPI row at 960-1100px) — fix round 5

- Reviewer: [CR] · 2026-12-08 16:00 (+08) · node `workforce-win11`
- Under review: `C:/Users/Admin/work/mylrmp2`, branch `fix/tc001-kpi-960` at `88b150a4`
  (merged `irfan_dev`), **1 uncommitted file**: `resources/js/Layouts/IndustriLayout.vue`,
  `git diff --numstat` = **1 file, +4 / −0** (fix round 5)
- Delivery tree: `C:/Users/Admin/Downloads/mylrmp2-irfan_dev/mylrmp2-irfan_dev`
- Baseline: `C:/Users/Admin/AppData/Local/Temp/pristine/mylrmp2-irfan_dev`
- PR state: **#796 is MERGED** (base `irfan_dev`, head `88b150a4`). Round 5 has **no PR head yet** —
  the branch is unpushed and the file uncommitted, so this review is of the working tree; [Git] ships.
- Prior rounds: `pr-7-review.md` (R1) → `-r2` (R2) → `-r3` (R3) → `-r4` (R4) → `-r5` (R5, APPROVE)
- Review only: no client file edited, no build, no server, no commit.

## VERDICT: **CHANGES REQUESTED** — D3 **open**

The approach is right and the stated band now passes: in a faithful shell at **960 / 1100 / 480**
(and 1440) the row is 2×2, cards are equal width, every label is one 21px line, the four values share
one offset (58px), and `scrollWidth == clientWidth`. But the clamp is **110px too low**: at **1101** —
and at every width up to **1210** — the 4-column row comes back with 182–209px cards, card 1's
"JUMLAH PERMOHONAN" wraps to two lines (32px), and its value sits **69px** below the card top against
**58px** on the other three — the same "value rows 11px apart" defect QA logged at 960, moved one
pixel above the fix.

The brief's `1101 → 4 cols 256.8px, tops equal` does **not** reproduce: that number is
`(1101 − 26 − 48)/4`, i.e. a harness with **no 242px sidebar and no 36px page padding**. With the real
shell the cards are 182.25px. Everything else in the round is clean (§5), so this is one blocking
finding and a one-line fix (§4).

---

## §1 Method

Own harness: `%TEMP%/kpi-harness/r6.html`, built by `build_r6.py` from the **delivery tree**:

- `app.css` linked by absolute `file:///` URL (real 8505-line file, not a copy).
- The layout's real `<style>` block extracted from `IndustriLayout.vue` with a **line-anchored**
  regex (`^<style>$ … ^</style>$`). A naive `<style[^>]*>.*?</style>` grabs the file's own header
  comment (`Every rule below is copied from that Blade <style> block`) and grades the wrong bytes —
  that mistake produced a shell with 127 bogus rules on the first attempt and was discarded.
- Full shell, not a component: `.portal-shell.industri-shell` = `display:flex;height:100vh`,
  the real 242px `.sidebar` in flow (brand, nav groups, footer toggle), `.main` with topbar and
  `.main-content` (padding 32/36, `overflow-y:auto`, 1400px filler so the real scrollbar width is in
  play), the real `.kpi-row` markup incl. the chip + link in card 2 and the footer in card 4.
- Chromium via CDP, `Emulation.setDeviceMetricsOverride`, `innerWidth` asserted after every resize;
  transitions/animations disabled; geometry from `getBoundingClientRect`, label line count from
  `Range.getClientRects()` distinct tops. Two independent runs; raw JSON `r6-measure.json`,
  `r6-threshold.json`; PNGs `r6-960.png`, `r6-1101.png`.

Font note: Inter is not `@font-face`d by `app.css`; the harness renders whatever the machine
resolves for `'Inter', ui-sans-serif, system-ui` — the same cascade the app uses on this node.

## §2 Measurement — real shell, sidebar open (unless stated)

| viewport | sidebar | grid | card 1 label | other labels | value offset (1/2/3/4) | card tops | horizontal scroll |
|---|---|---|---|---|---|---|---|
| 1440 | 242 | 4 × **267.0** | 21px, 1 line | 21px, 1 | **58 / 58 / 58 / 58** | 173 ×4 | none (doc 1440/1440, main 1188/1188) |
| 1366 | 242 | 4 × 248.5 | 21, 1 | 21, 1 | 58 ×4 | 173 | none |
| 1280 | 242 | 4 × 227.0 | 21, 1 | 21, 1 | 58 ×4 | 173 | none |
| **1200** | 242 | 4 × 207.0 | **32, 2 lines** | 21, 1 | **69 / 58 / 58 / 58** | 173 | none |
| **1101** | 242 | 4 × **182.25** | **32, 2 lines** | 21, 1 | **69 / 58 / 58 / 58** | 173 | none (doc 1101/1101) |
| **1100** | 242 | **2 × 380.0** | 21, 1 | 21, 1 | **58 ×4** | 173 / 336 | none (doc 1100/1100, main 848/848) |
| **960** | 242 | **2 × 310.0** | 21, 1 | 21, 1 | **58 ×4** | 173 / 356 | none (doc 960/960, main 708/708) |
| 480 | drawer | 2 × 211.0 | 21, 1 | 21, 1 | **52 ×4** (32px values) | 153 / 330 | none (doc 480/480) |
| 960, icon rail | 64 | 2 × 399.0 | 21, 1 | 21, 1 | 58 ×4 | 173 / 336 | none |
| 959 (drawer) | fixed | 2 × 450.5 | 21, 1 | 21, 1 | 58 ×4 | 161 / 324 | none |
| 1101, icon rail | 64 | 4 × 226.75 | 21, 1 | 21, 1 | 58 ×4 | 173 | none |

Widths are equal in every row above (offsets exactly 0.0px); card heights equal per row by grid
stretch (167 at 1440/960 row 1, 185 where the chip+link wraps, 147 in the short rows).

## §3 Per-width grading (the four D3 sub-checks)

| width | equal widths | label heights equal in row | value tops equal in row | no h-scroll | D3 |
|---|---|---|---|---|---|
| 1440 | yes | yes (21) | yes (58) | yes | pass |
| 1101 | yes | **no (32 vs 21)** | **no (69 vs 58)** | yes | **FAIL** |
| 1100 | yes | yes (21) | yes (58) | yes | pass |
| 960 | yes | yes (21) | yes (58) | yes | pass |
| 480 | yes | yes (21) | yes (52) | yes | pass |

D3 as the brief defines it ("closed only if all hold" at those five widths) is therefore **open**.
Within its literal 960-1100 band the round does what it claims — 960 and 1100 are clean — and the
icon-rail state at 960 also passes (399px cards, level). The failure is the upper bound, §4.

Threshold measurement (binary search, 4-col rows): the longest label, "JUMLAH PERMOHONAN", needs
**161.1px**; a card gives `width − 46px` (22px padding ×2 + 1px border ×2). The 4-column row is only
level from **viewport 1211** (card 209.75, content 163.8). At **1210** (content 163.5) the label wraps;
value offset 69 vs 58.

## §4 Blocking finding

| id | file:line | issue | required fix |
|---|---|---|---|
| **B1** | `resources/js/Layouts/IndustriLayout.vue:759` (rule at `:760`, comment `:758`) | The clamp `max-width: 1100px` ends 110px before the 4-column row can hold a two-line label. With the sidebar open, 1101-1210 gets 4 × 182.25-209.5px cards: card 1's label wraps (32px vs 21px), its value row drops 69px vs 58px, and the card row grows to 185px. Measured live at 1101/1200; threshold 1211. | Change the upper bound to **`max-width: 1240px`** (measured minimum 1240 at 10px text margin; **`1279px`** preferred if you want Inter-metric headroom — content 180.8 vs 161.1), update the `:758` comment ("960-1240px"), and re-measure **1240 / 1241** plus 1440 / 1101 / 1100 / 960 / 480. One line; no other rule changes. |

Why this blocks rather than waits for QA: the failure mode is exactly the one QA reported
("value rows 11px apart"), it is reproducible at a common CSS width (1152 and 1200 both fail; 1280
passes), and the brief's pass at 1101 rests on a harness that omits the sidebar. Fixing the bound now
costs one line; discovering it in QA costs another round.

I did not rewrite the file — comment only, per role rules.

## §5 Scope / rule-placement audit

| check | evidence | result |
|---|---|---|
| diff vs baseline = 7 source paths | `diff -rq` baseline vs clone: `config/mylrmp-modules.php`, `resources/css/app.css`, `Layouts/IndustriLayout.vue`, `Layouts/OfficerLayout.vue`, `Pages/Industri/Dashboard.vue`, `Pages/Industri/PilihSyarikat.vue`, `Pages/Officer/Dashboard.vue` | **7/7, no extras** |
| 0 Blade | `diff -rq … | grep -i blade` | **0** |
| round 5 shape | `git status` / `git diff --numstat` | **1 file, +4 / −0** |
| rule inside the additive TC-001 block | block banner `:707`; the block runs to `</style>` at `:762`; new comment `:758`, media `:759-761` | **inside** |
| 959px block untouched | `git diff` has one hunk at EOF; `:692-696` byte-identical | **untouched** |
| `app.css` untouched this round | mtime 14:04 vs source 15:50; round diff lists only the SFC | **untouched** |
| `app.css` still a pure append | baseline 8456 → 8505 lines; **+49 / −0**, byte-prefix identical | **pure append** |
| officer portal unaffected | selector requires an `.industri-shell` ancestor; officer root is `.pegawai-shell`; `.kpi-row` exists in **only** `Pages/Industri/Dashboard.vue` (repo grep) | **no effect** |
| delivery == clone | `md5sum` on all 7 paths | **7/7 SAME** |
| SFC validity | `@vue/compiler-sfc` parse + `compileTemplate` + `compileStyle` (unscoped): 0 errors; braces 0 | **valid** |
| print styles | print emulation: 960 → `repeat(2, minmax(0,1fr))` (same as screen), 1440 → `repeat(4,1fr)`; no print-only KPI rule exists | **no print effect from this rule** |

Notes on the two non-source differences: `public/build` is not one of the 7. The clone's build
(`IndustriLayout-CA0ylcNu.css`, 15:42) **predates** the round-5 source (15:50) and greps zero
`1100px` rules; the delivery tree has only the baseline manifest and no `assets/`. **Round 5 is
unbuilt** — QA must `npm run build` or the rule will not render (§8).

## §6 Side effects asked about

- **1100 → 1101 jump.** 2 × 380px becomes 4 × 182.25px: each card loses 52% of its width in one
  pixel, and the row is immediately misaligned (B1). The jump is the defect, not just the width.
- **959 → 960.** 959 is the drawer (sidebar out of flow, 450.5px cards); at 960 the sidebar enters
  the flow and the row is 2 × 310px. That ~140px step is the shell's own boundary (pre-existing);
  before round 5 the same step went 450.5 → 147 (4 cols), so the fix halves it. No new issue.
- **960 with the icon rail.** 2 × 399px, labels 21, offsets 58, no overflow — passes.
- **1101 with the icon rail.** 4 × 226.75px, labels 21, offsets 58 — passes. The 1101 failure is
  specific to the expanded sidebar (242px), which is the default state QA tests.
- **Print.** No print-only rule touches `.kpi-row`; at print-960 the row computes 2 columns exactly as
  on screen. (The page itself is hidden in print by the pre-existing global
  `@media print { body > :not(.ma-cetak) { display:none !important } }` at `app.css:6358` — out of
  this round's scope, recorded so it is not attributed to it.)

## §7 The Leader's numbers vs the real shell

| viewport | brief card width | measured (sidebar 242) | why they differ |
|---|---|---|---|
| 1440 | 341.5 | 267.0 | brief = `(1440 − 26 − 48)/4`: no sidebar, ~13px page padding |
| 1101 | 256.8 | 182.25 | same formula |
| 1100 | 529 | 380.0 | same formula |
| 960 | 459 | 310.0 | same formula |
| 480 | 219 | 211.0 | drawer is off-canvas at 480, so only the 16px vs 13px padding differs |

The brief's conclusion at 960/1100/480 survives the faithful measurement (they pass anyway, on wider
margins); its conclusion at **1101 does not** — 182px cards cannot hold the label, and the harness
made them 257px. This is the component-harness trap: without the shell, every card is wider by the
sidebar plus page padding, and a wrap at 1101 disappears.

## §8 Residual findings

Nothing new outside B1. R5's open items are untouched by this round and were **not re-reviewed**:
N1 (duplicate CTA on `/industri/pilih-syarikat` empty state), N2 (three cards' top hairline computes
`3px transparent`; [Design] ack outstanding), N3-N6 (order-dependence, dead fallback, hover shadow,
footer link height). They do not block this fix; they remain DoD items.

## §9 Gates

- **G1 — build.** Round 5 exists only as SFC source. `public/build` in both trees predates it (grep:
  no `1100px` in `IndustriLayout-CA0ylcNu.css`). Build before QA or the app still shows 4 columns at
  960. Build output is tracked, so it must be committed with the round.
- **G2 — QA/CI.** `php -l`, `php artisan test`, `npm run build`, and the DOM audit at 960/1100 (and
  1240/1241 after B1) in the running app remain QA.
- **G3 — ship.** Branch `fix/tc001-kpi-960` is one commit past `irfan_dev` with the fix uncommitted.
  PR #796 is already merged at `88b150a4`; this needs its own branch commit + PR (or a follow-up
  branch) via [Git]. CR does not push or merge.

## Hand-off

- **To [Dev]:** one line — `:759` upper bound `1100px` → `1240px` (or `1279px`); update the `:758`
  comment; re-measure at 1240/1241 and the five widths. Keep the rule where it is; nothing else in
  the round needs to change.
- **To [QA]:** do not start the D3 run yet. After B1, reproduce with the sidebar expanded:
  at 960 and 1100 expect 2 columns, 310/380px cards, label heights 21 and value offsets 58;
  at 1241 expect 4 columns, label 21, offset 58, card ≥ 217px. The 1101-1210 band is the trap.
- **Do not re-log as new:** the 959→960 shell step (pre-existing), the print-hidden shell
  (`app.css:6358`, pre-existing), R5's N1/N2/N6.

[CR] R6 - CHANGES REQUESTED (D3 open).
