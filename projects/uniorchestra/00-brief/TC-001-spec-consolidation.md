# TC-001 · Normative English spec + AC matrix + conflict register

- slug: uniorchestra
- id: TC-001
- owner: [Spec] → CR
- due: 2026-12-11 (spec SLA: 1 day)
- parent: TC-000 (`uniorchestra-brief.en.md`)

## Scope

Render the frozen Chinese corpus into one English, clause-numbered, testable specification. Four files, all in `01-spec/`:

1. `uniorchestra-spec.en.md` — mirrors `Final_1..6` §1-§71 in order, one clause per normative statement, IDs `US-<part>.<section>.<n>`. Every clause cites its source (`Final_n §x.y`). Structure, tables and figures preserved; no facts added, none dropped.
2. `acceptance-matrix.md` — all **114** ACs (Part I §10 = 18, Part II §24 = 18, Part III §35 = 18, Part IV §47 = 20, Part V §58 = 20, Part VI §71 = 20), renumbered `AC-P1-01` … `AC-P6-20`, each with: check text, observable evidence, the card that implements it, and `binary | needs-ruling`.
3. `conflict-register.md` — `C1..Cn`, one entry per contradiction: both sources quoted, precedence winner (D2), `OPEN` (owner must choose) or `SETTLED` (execution only). At minimum the four defects in `source/MANIFEST.md` (sub-state count, budget over-commitment, block-vs-review ordering, truncated merged starter).
4. `glossary.md` — one entry per state, artifact, invariant (I11-I18), budget record and view construct (`2.G`, Level 0-3, modes A/B/C), with the Chinese source term alongside.

## Acceptance criteria

- AC1: every top-level section §1-§71 has an English counterpart; a heading-outline diff (levels only) against the concatenated source is empty.
- AC2: the numeric multiset (retry caps, percentages, timeouts, line caps, severity counts) is identical source vs English — `re.findall` + `rstrip('.,:')` diff is empty, not "explained".
- AC3: 114 AC rows exist, IDs contiguous per part, each row names the implementing card or `needs-ruling`.
- AC4: each clause carries a `Final_n §x.y` citation; a clause with no citation is rejected by [CR].
- AC5: every conflict entry names both sides and a winner; `OPEN` items are listed in `00-brief/` and escalated to [Leader] in the same turn.
- AC6: terminology is frozen — one spelling per state/artifact; `UniOrchestra` for the system, `orca` for the coordinator service (D1).
- AC7: no new requirement appears in the English text that has no source clause.

## Out of scope

Stack choice, service decomposition, APIs, persistence, UI design (TC-002); any edit to `00-brief/source/`; translating back into Chinese.

## Gate / notes

- The Chinese corpus is read-only. If a clause is genuinely missing (e.g. §5A.1/5A.2 referenced by `Report_for_User_view.md` but absent), record it as a gap in the register — do not invent it.
- Hand-off to [Design]/[Dev] requires: problem statement, AC list, out-of-scope list (team rules).
