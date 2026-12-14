# MyLRMP GUI revamp — post-commit briefing (English edition)

- Project: MyLRMP, slug `mylrmp` — dashboard, sidebar and company-picker revamp for the company, agent and officer portals
- Delivered line: `developer-unijaya/mylrmp2`, tracking branch `irfan_dev` at **`163e8b84`**
- Author: [Leader] · node `workforce-win11` · 2026-12-08 (+08)
- Status: delivered and shipped; CR approved; QA conditional (15 pass / 9 condition / 0 fail / 0 open)
- English edition of the frozen source `00-brief/briefing-revamp.en.md` (TC-008). Figures, paths, commits and links are identical to the source.

## The delivered state

`irfan_dev` now points at `163e8b84`, the scope-revert commit, and its tree is identical to the
revamp build `5fb318e5` (`git diff 5fb318e5..163e8b84` returns nothing). The line is six commits —
`d553b56c`, `4fd2bec8`, `3a40ec1a`, `a93306ba`, `5fb318e5`, `163e8b84` — with `88b150a4` rebuilding
`public/build` for `a93306ba` in between. PR **#796 is MERGED/superseded**: GitHub auto-merged it
the moment the tracking branch reached the PR head; the merge commit is `88b150a4`, the PR stays
draft and open for the record, and closing it is the owner's call. The change set against
`64c153fa` is exactly **7 source files plus the tracked `public/build`**: 357 paths in total, 7
source and 350 build files (manifest plus 349 assets), 191 insertions and 35 deletions in source.

## 1. What changed, and why

**Company dashboard `/industri`.** The KPI row gained one clear primary. All four cards reserve a
3 px top edge and only "Dalam Proses" paints it indigo, so emphasis comes from colour, not from
height or type size (design Q1, AC3). "PERLU TINDAKAN" moved out of the label row into `kpi-foot`,
where the for-action count already lives, and the label line got a 21 px floor, so the value
baseline no longer shifts when the chip appears — this is the misalignment QA filed as **D3**. The
card footer links to `/industri/permohonan`, and KPI values are uniform at 32 px at ≤480 px.
Between 960 and 1240 px the row is 2-up instead of 4-up: four cards beside the 242 px sidebar
leave under 230 px each and the two-word Malay label wraps (CR R6 finding B1; the clamp was set to
1240 px in **`5fb318e5`**). At ≤480 px every topbar and sidebar control reaches 44×44 (design Q3
amendment, QA D1, AC6).

**Company sidebar.** The `industri_nav` order is regrouped under RACUN — e-Premis, e-HTP, e-PCO,
e-Iklan, e-Exam, e-Lesen, i-Services, e-Import, BAJA — with the Akaun group unchanged. The reorder
is configuration only, and all 55 leaves keep the same label, route, parameters and permission gate
(design Q2; AC1 proved 0 lost, 0 duplicated, 0 URL changed). External leaves now carry an up-right
arrow plus a screen-reader "Buka tab baharu" hint instead of overloading the row title (CR M1), and
sidebar rows are ≥44 px tall at ≤480 px.

**Agent picker `/industri/pilih-syarikat`.** The company the agent is currently acting for carries
a triple signal: a 3 px indigo left accent, a "Sedang digunakan" pill, and the primary button
"Teruskan dengan syarikat ini"; every other row offers "Bertindak bagi syarikat ini" (design Q4).
Clicking posts immediately: all row buttons disable through `:disabled`, the clicked row alone
shows a spinner and the wording "Sedang bertukar…", `aria-busy` is set, and reduced-motion turns
the spinner off. The empty state is not a dead end — it explains the situation and offers "Mohon
mewakili syarikat". At 480 px the rows stack instead of squeezing the meta line.

**Officer dashboard `/pegawai`.** Module tiles now share one `.rvp-*` treatment: a uniform KPI grid
with 28 px primary numerals over 16 px secondary ones (26 px at ≤480 px), and a single jump control
per tile — `rvp-tile-link` "Buka" when the tile has one child, child buttons when it has two or
more, no control at all when it has none (CR M2). `rvp-nav` changes density through spacing only;
items and the "Kerja saya / Untuk rujukan" split are untouched (design Q6). The topbar and sidebar
carry `rvp-topbar` / `rvp-sidebar` and the same 44 px enumeration at ≤480 px, and the module grid
steps 4 → 2 → 1 columns so the 960 and 768 px layouts stop squeezing four tiles (design Q7; AC4).
The whole block stays inside the `.rvp-` namespace (design Q8), and in `5fb318e5` it was moved above
the eight `/* ═══ Skrin: … ═══ */` anchors at the end of `app.css` — the banner-anchor contract that
`BingkaiTugasTest` asserts (**QA F-2**).

## 2. What did not change

No route, controller, middleware, authentication rule or database schema was touched; the change
set has 0 paths under `app/`, `routes/`, `database/` and `tests/`. The legacy Blade views are
untouched: 135 view files at base and at head, zero diff, spot-checked byte-identical. Navigation
data is unchanged apart from order. No new colour, type scale, spacing token or dependency was
introduced — the revamp uses the existing tokens only, and `SidebarPortal.ts` and all i18n copy are
unchanged.

## 3. Verification

Measured in the running demo and in the QA harnesses, all on the delivered build:

- KPI row: **4 equal columns at 1241 px, 217.25 px each**; **2-up at 1240, 1100, 960, 480 and
  390 px** (450 / 380 / 310 / 211 / 166 px); no horizontal scroll at any width.
- Tap targets at 480 px: **topbar 44×44, 7 of 7 per portal** (company: menu, search, access,
  flow-map, notifications, application CTA, account; officer: menu, crest, search, access,
  flow-map, notifications, account). **Sidebar rows ≥44: 16 company, 14 officer**, with the brand
  link and fold toggle at 44 as well.
- Officer: **11 `rvp-tile`** at every width; module grid 4 × 263 px at 1440, **2 × 300 px at 960**,
  2 × 336 px at 768, 1 × 448 px at 480.
- CR: **APPROVE at round 4**; **round 7** (16:10) approved the 1240 px clamp before it was committed — the committed head `5fb318e5` has not been re-reviewed (QA C-0).
- QA: **conditional — 15 pass, 9 condition, 0 fail, 0 open** on `5fb318e5`. Run 1 on `88b150a4`
  did not bank (D3 and F-2 were still open there); both are fixed in `5fb318e5`. The
  three-consecutive-clean-run sign-off rule is now in force: every run re-executes every gate,
  and any fail, flake, skipped or unexecuted check resets the count. The nine conditions are
  served-app clauses the static mandate cannot execute, not defects. Of them, **C-7** records three
  pre-existing suite failures outside this change set: F-1 (order-dependent `AgihanTeknikalTest`),
  F-5, and F-8 — `resources/views/public/borang-srs/_label-svg.blade.php:330` compiles to invalid
  PHP and 500s any page that includes it.

## 4. Scope note

An out-of-scope fix for missing seeded roles (`763795fa`, 4 files under `app/` and `database/`)
reached the branch by mistake at 17:08. It was reverted by **`163e8b84`** at 17:22, so the
tracking branch again carries the revamp and nothing else, and the fix is preserved verbatim on
`fix/spec-missing-roles` (still at `763795fa`, no PR, no force-push).

## 5. How to see it

Run the app from the delivery clone — `cd C:\Users\Admin\work\mylrmp2` then
`php artisan serve --host=127.0.0.1 --port=8000`. Log in at `http://127.0.0.1:8000/industri/login`
(one-click company buttons; the "Ejen" tab offers Faizal Rahman with two companies, which lands on
the picker) and at `http://127.0.0.1:8000/pegawai/login` ("Lihat Akaun Demo" → `admin@doa.gov.my`,
password `Password123!`, or any officer row). Resize across 1241/1240 px for the KPI band and to
480/390 px for the tap targets. Screenshots are in `C:\Users\Admin\work\mylrmp-demo`: 01–06 are the
first captures, 11–20 are final-build captures at 1440, 1241, 1240, 480 and 390 px, including the
picker.

---

Rendered from the frozen English source `00-brief/briefing-revamp.en.md` for TC-008. Structure, headings and every number, date and link are identical; no facts added.
