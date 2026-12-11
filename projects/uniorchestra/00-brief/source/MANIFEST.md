# UniOrchestra — frozen source manifest

- frozen: 2026-12-10T12:50+08:00 (Asia/Kuala_Lumpur)
- origin: `C:\Users\Admin\Documents\orca\finalization`
- copied by: [Leader] at project intake, unmodified (byte-identical, `cmp` verified)
- purpose: the project's normative input corpus. Everything downstream ([Spec], [Design], [Dev], [CR], [QA]) cites these files by name + section number.

## Files

| File | Bytes | sha256 (full) | Content | Sections |
|---|---:|---|---|---|
| `Final_1.md` | 35,056 | (see `SHA256SUMS`) | Part I — ship-it → `team_patch` 9-step mapping, artifact contracts, state machine, config skeleton, AC 1-18 | §1-§12, A-C |
| `Final_2.md` | 38,600 | (see `SHA256SUMS`) | Part II — end-to-end sequence, CI feedback loop, `team_review` contract/state machine/budget, AC 19-36 | §13-§24, D |
| `Final_3.md` | 39,922 | (see `SHA256SUMS`) | Part III — reviewer prompt contracts + scoring, calibration/blind review, 2.G presentation, AC 37-54 | §25-§35, F-G |
| `Final_4.md` | 36,730 | (see `SHA256SUMS`) | Part IV — calibration ledger schema/lifecycle/metrics/actions, 2.G folding Level 0-3, AC 55-74 | §36-§47, H-J |
| `Final_5.md` | 31,172 | (see `SHA256SUMS`) | Part V — calibration ↔ decision correlation, query modes, `budget_realloc`, AC 75-94 | §48-§58, K-L |
| `Final_6.md` | 33,124 | (see `SHA256SUMS`) | Part VI — `reconciliation_alert`, invariants, handling state machine, cross-correlation views, AC 95-114 | §59-§71, M-N |
| `gitlab.md` | 16,905 | (see `SHA256SUMS`) | Scope adjustment: GitLab-first, general fleet later; revised phases and pitch | — |
| `Report_for_User_view.md` | 28,210 | (see `SHA256SUMS`) | Briefing §5A.3 — deployment topology: one orca, many teams, control plane vs data plane, failure modes, ops view | §5A.3 |
| `Report_Starter_Completed.md` | 108,581 | (see `SHA256SUMS`) | Merged starter of Parts I-V. **Incomplete**: stops inside §55; Part VI and appendices A-N absent. Superseded by `Final_1..6` | §1-§55 |
| `UniOrchestra.md` | 37 | (see `SHA256SUMS`) | Naming instruction: the system is **UniOrchestra** | — |

`SHA256SUMS` in this directory is the authoritative digest list (`sha256sum -c` clean at freeze time).

## Derived artifacts (added after the freeze, not part of the frozen digest list)

| File | Bytes | sha256 | Content |
|---|---:|---|---|
| `Final_report.en.md` | 229,749 | `262e28e3780bdcb1bba1c8e7fa06ba22182dbf7a463d94fc408c1724c2a76c78` | Complete English rendering of `Final_1..6` merged into **one** document: single title, one unified table of contents, Parts I-VI as `## Part N` sections, chapters renumbered continuously §1-§71, appendices A-N, acceptance criteria renumbered continuously **AC-1 - AC-114**. Full text, no summarisation; the six per-part local TOCs and the "shall I continue" tails were replaced by the unified TOC and forward pointers. Derived from `Final_1..6` only, so §55 is complete here (unlike `Report_Starter_Completed.md`). |

Rendering decisions worth knowing when citing it: (a) chapter numbers match the Chinese sources one-to-one, so `§n` references are valid in either language; (b) the acceptance-criteria offsets are 0/18/36/54/74/94, i.e. Part I = AC-1-AC-18, II = AC-19-AC-36, III = AC-37-AC-54, IV = AC-55-AC-74, V = AC-75-AC-94, VI = AC-95-AC-114; (c) the closing "whole series complete" table of Part VI was dropped as redundant with the front-matter part table; (d) **§9.1 "Cost-tiered model routing" and the "Cost strategy (emphasised)" row in §1 are additions requested by the owner on 2026-12-11 — they are not in `Final_1..6`.** The local-draft / API-QA economy is only implicit in the corpus (the model assignments in §9); §9.1 makes it explicit policy, with a `cost_policy` block, escalation triggers and three non-negotiables. The one-row cross-reference in §19.1 exists to keep that policy consistent with the `team_review` budget rules.

### `base/` — the layer the report cites but does not contain

`Final_1..6` refer constantly to a lower layer (`L1`-`L6`, `A-1`…`A-4.8`, `§2.A`…`§2.G`, `§5A.3`, invariants `I1`…`I18`). **No such base document was ever saved into `finalization/`.** `base/` holds the five surviving upstream files from `C:\Users\Admin\Documents\orca`, copied **byte-identical** (sha256 verified in `base/INDEX.md`), plus an index that maps every forward reference to `SOURCED` / `PARTIAL` / `MISSING`:

- SOURCED: `L1`-`L6` (summary depth; L1-L3 in contract detail), `A-1`, `A-2`, `A-3`-job-ranking, `§5A.3`, and invariants `I11`, `I14`-`I18` (stated inline in the report).
- MISSING: `A-4.2`-`A-4.5`, `A-4.8` (routing, team contract, lease, handoff, health), all of `§2.A`-`§2.G` (65 references, zero definitions), and invariants `I1`-`I10`, `I12`, `I13`.
- Two label collisions to check before citing: `A-3` names both a failure-mode matrix and the job-ranking appendix; the report folds `A-1`/`A-2` into "L3" while the base documents keep them as stack-wide appendices.

### `Architecture_layers.en.md` — the layer document itself

| File | Bytes | sha256 | Content |
|---|---:|---|---|
| `Architecture_layers.en.md` | 62,718 | `0f813ee5c309c67d11a6c576c60a8bd2e45e04a0ce8c7312dc365ed83760b29b` | **The base layer the report cites, reconstructed and corrected.** Corrections register (C1-C7), principles P1-P8, the canonical six-layer model plus a mapping to both source dialects, L1-L6 with contract and "never does", cross-cutting concerns, operational envelope, Appendix A-1 (queue), A-2 (firewall), A-3 (ranking), A-4 (team contract: registration, five methods, lease, handoff, result/ack, placement, health), governance 2.A-2.G, invariants, coverage table, eight open questions. |

**Status discipline — read this before citing it.** Every section is tagged `SOURCED`, `PARTIAL`, `RECONSTRUCTED` or `POLICY`. L1-L3, L4-L6, A-1, A-2 and A-3 are restated from `base/01`-`base/05`. **`A-4` (team contract) and `§2.A`-`§2.G` (governance) are `RECONSTRUCTED`: designed to make the citations resolve, not quotations of any document.** Invariants `I1`-`I10`, `I12`, `I13` are marked `RESERVED — unassigned`, because nothing in the corpus references them; do not cite one.

Corrections recorded there, each of which changes how earlier citations read: (C1) three conflicting layer numberings resolved to L1 = object directory + state store, L2 = adapters and ingress; (C2) `A-3` means job ranking only, the failure-mode matrix moved to `A-1.6`; (C3) queue and firewall are components between L3 and L4, not part of L3; (C4) the invariant range has holes; (C5)-(C6) `A-4.x` and `2.A-2.G` were undefined and are now written; (C7) "`team_patch` defined earlier" is circular, report §2.2 is the definition.

`Final_report.en.md` front matter carries a one-line pointer to this file, so a reader of the report finds the layer instead of the gap.

## Authority and precedence (binding, see D2/D3)

1. `Final_1..6` are the **only normative sources**. Where `Report_Starter_Completed.md` differs, the corresponding `Final_n` wins — the merged file is truncated and was assembled before the last edits.
2. `gitlab.md` is normative for **scope**: it overrides any general multi-platform statement in Parts I-VI (GitLab is the first adapter, not the design).
3. `Report_for_User_view.md` is normative for **deployment topology** only (control plane vs data plane, self-registration, leases, failure modes). It is a briefing rendering, not a contract source.
4. `UniOrchestra.md` fixes the **name**: UniOrchestra (system), `orca` retained as the internal name of the coordinator service.
5. The corpus is Chinese; the project's working language is English. The English rendering produced by [Spec] is the contractual text; on any discrepancy the Chinese `Final_n` prevails until [Leader] rules.

## Known corpus defects (for [Spec] to register, not silently fix)

- Part I §1 summary names 5 new sub-states; §4 and §6 exercise 7 (`REBASING`, `EDITING`, `PRE_REVIEWING`, `DOCUMENTING`, `FINAL_REVIEWING`, `COMMITTING`, `PR_OPENING`, `AWAITING_CI` are all live in the transition table). Counts in prose and table disagree.
- Part I §9 budget percentages sum to 1.00 for `team_patch` alone; Part II §19 adds `team_review` at 20% of the same job cap, so a job that both patches and reviews is over-committed unless the 20% is carved out of the 1.00. Needs a ruling, not a guess.
- Part II §15/§21 order review before the approval gate, but Part I §6 also routes `block` straight to `FAILED`; both are defensible — [Spec] must state one and cite the ruling.
- `Report_Starter_Completed.md` is truncated mid-§55 and must never be cited as the complete report.
