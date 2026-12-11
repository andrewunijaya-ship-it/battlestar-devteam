# UniOrchestra — conflict register

`TC-001R` · [Spec] · 2026-12-10 · companion to `uniorchestra-spec.en.md`

## How this register works

- One entry per contradiction between normative sources. Both sides are quoted (short Chinese source
  fragments only, glossed in English), the winner under the `MANIFEST.md` precedence is named, and the
  entry is `SETTLED` or `OPEN`.
- `SETTLED` means the corpus itself decides it — either a higher-precedence file, or an explicit rule
  that is contradicted only by a descriptive/illustrative passage. No owner input is needed.
- `OPEN` means two statements at the same precedence level contradict each other and only the owner
  can choose. An `OPEN` entry is **not** resolved anywhere in the spec or the matrix; the affected
  clause or AC is marked with the entry id.
- Precedence, highest first (`MANIFEST.md` §Authority, D2): `Final_1..6` (all six are the same tier) >
  `gitlab.md` (scope only) > `Report_for_User_view.md` (topology only) > `UniOrchestra.md` (name) >
  `Report_Starter_Completed.md` (superseded). Within one part, a contract table beats summary prose;
  an example beats nothing.

| ID | Subject | Status | Blocks |
|---|---|---|---|
| C1 | sub-state count (5 / 7 / 8 / 9 / 10) | SETTLED | AC-P1-17, AC-P2-01 |
| C2 | budget percentages (`team_patch` 1.00 + `team_review` 0.20 + reserves) | **OPEN** | AC-P1-04, AC-P2-17, AC-P5-11…20 |
| C3 | reserve pool 10% vs 20% in worked examples | SETTLED | AC-P5-13…16 |
| C4 | `block` → fail vs `block` → handoff vs review-before-approval | **OPEN** | AC-P1-17, AC-P2-01, AC-P2-08 |
| C5 | merged starter truncated inside §55 | SETTLED | — |
| C6 | "`TeamExecutor` three methods" vs the five-method team contract | SETTLED | AC-P1-02 |
| C7 | I18 vs the canonical model pair (`local-7b` twice) | **OPEN** | AC-P2-06 |
| C8 | approval `context_hash` two-term vs three-term | SETTLED | AC-P1-13, AC-P2-11 |
| C9 | `team_code` vs `team_patch` | SETTLED | — |
| C10 | `policy_reviewer` model `none` vs "rules + small model" | SETTLED | AC-P3-01 |
| C11 | `stale_input` vs `hash_mismatch` naming | SETTLED | AC-P2-04 |
| C12 | invariants I1-I10 and I12/I13 are cited but never defined | **OPEN** | AC-P6-01 |
| C13 | single transfer cap 50% of remaining vs the two-transfer worked example | **OPEN** | AC-P5-16 |

---

## C1 — Sub-state count

**A (`Final_1` §1, executive summary).** The "new states" row names five: `REBASING`, `DOCUMENTING`,
`PRE_REVIEWING`, `COMMITTING`, `AWAITING_CI` — the Chinese phrase is "新增状态" with exactly those five.

**B (`Final_1` §4 and §6).** §4 has seven step headings that are themselves labelled "子状态"
(sub-state): step 2 `REBASING`, step 3 `PRE_REVIEWING`, step 5 `DOCUMENTING`, step 6
`FINAL_REVIEWING`, step 7 `COMMITTING`, step 8 `PR_OPENING`, step 9 `AWAITING_CI`. §6 adds
`CODING.EDITING` as a live state with six edges into or out of it, which makes **eight** live
sub-states. §13.3 calls the pipeline "9 子状态"; §43.2's Level 1 list has ten rows; `Final_4`
appendix J.1 sets `"substates_count": 9` while J.2 lists ten entries.

**Conflict.** The same pipeline is counted as 5, 7, 8, 9 and 10 in five places.

**Winner.** The §6 transition table. A state exists if and only if §6 contains an edge into it; the
five in §1 are a summary of *newly introduced* sub-states and omit `EDITING`, `FINAL_REVIEWING` and
`PR_OPENING`, which §4/§6 already exercise. That yields **8 live sub-states** and **10 working
states** (8 plus `PLANNING` and `TESTING`).

**Status.** SETTLED — §1 calls itself a summary ("执行摘要"), §6 is the executable table, and D2 makes
any citation without a section a defect. Tests and QA must use §6, not the prose counts.

**Consequence.** `AC-P1-17` (which asks for "9 sub-states") is graded against the 10 actual working
states and is marked PARTIAL for that reason, not as a defect. `Final_4` J.1's `substates_count: 9`
should be corrected to 10 in any downstream schema; it is recorded here so nobody "fixes" the table
to match the summary.

---

## C2 — Budget percentages

**A (`Final_1` §9).** `planner 0.15`, `coder 0.40`, `tester 0.20`, `reviewer 0.20`, `integrator 0.05`.
Arithmetic: 0.15 + 0.40 + 0.20 + 0.20 + 0.05 = **1.00** of the job cap. The same block adds
`budget.reserve_pct: 0.10`.

**B (`Final_2` §16, §19.1).** `team_review.budget_pct` is "相对 job 总预算，默认 20%" — 20% of the
*same* job cap. `ReviewBudget.total_usd = job.team_budget_cap × 0.20`; its allocation
(0 + 0.30 + 0.30 + 0.20 + 0.10 + 0.10) also sums to 1.00 of that pool, and it adds
`reserve_pct: 0.05` on top.

**Conflict.** Three readings are each defensible and they do not agree:

1. **Additive:** `team_patch` 1.00 + `team_review` 0.20 + reserves 0.10/0.05 = **1.30–1.35** of the
   cap. A job that both patches and reviews is over-committed by 30–35%.
2. **Carve-out of the 20%:** `team_review` is funded from inside the 1.00, leaving `team_patch` 0.80.
   Then `team_patch`'s own §9 shares must be scaled, and §9's numbers become percentages of 0.80,
   which the corpus never says.
3. **Carve-out plus reserve:** the 1.00 includes neither reserve; the cap is 1.00 and both reserves are
   drawn from it. Then the five agent shares must shrink by 15%.

`Final_2` never says "carved out of"; `Final_1` never mentions `team_review` in the budget block.

**Winner.** None. Both statements are at the same precedence (`Final_1` and `Final_2` are the same
tier) and neither subordinates itself to the other.

**Status.** **OPEN** — owner must choose. Recommended (not applied, and not to be implemented until
ruled): reading 2 with a carve-out, because it is the only one where `team_patch.budget` remains a
hard partition as §2.2 promises, and because §54.2's reserve is already expressed as a fraction of
`team_budget_cap × 0.10`, which only makes sense if the reserve lives inside the cap.

**Consequence.** `AC-P1-04` (budget isolation) cannot be graded until the pool is defined; it is
NOT_IMPLEMENTED anyway for lack of any `team_patch` budget code. `AC-P2-17` is graded against the
review pool only. Any budget bar in 2.G (`AC-P5-13`…`AC-P5-20`) inherits the ruling.

---

## C3 — Reserve pool: 10% or 20%?

**A (rule, `Final_1` §9 and `Final_5` §54.2).** `reserve_pct: 0.10`; cumulative transfers are capped
at `job.team_budget_cap × 0.10`, explicitly labelled "预留池" (reserve pool).

**B (examples, `Final_5` §55.2, §56.3).** The worked `budget_realloc` example uses a job cap of
`0.25` and `reserve_pool_before: 0.05`, `reserve_pool_after: 0.05` — **20%** of the cap. §56.3 repeats
`$0.05` as "未动用" while the same page's §57.1 shows `预留池: $0.025 / $0.025` — **10%**.

**Conflict.** The rule says 10%; two illustrations say 20%; one illustration agrees with the rule.
Additionally §57.1's own allocation sums to 0.25 *plus* a 0.025 reserve (0.275 against a 0.25 cap), so
even the illustrative view over-commits by 10%.

**Winner.** The rule (10%). `Final_5` §55.2 is introduced as "示例" (example) and §57.1 as a view
mock-up; an example cannot override a stated cap, and the 0.10 figure appears twice as a rule.

**Status.** SETTLED — examples are illustrative; the 0.10 rule governs. The `0.05`/`0.025` values are
non-normative and must not be copied into a test fixture.

**Consequence.** The spec renders `reserve_pct: 0.10` and `cap × 0.10` only; `AC-P5-13`…`16` are
graded on behaviour, not on the example's amounts.

---

## C4 — What `block` does: fail, hand off, or wait for review?

**A (`Final_1` §4 step 3, §6, §8).** Pre-review `block` → `JobResult(failed)`; §6's catch-all row is
"任意 → `FAILED`" for anything unrecoverable; §8's table gives `PreReview block` retry 0 and terminal
`FAILED`.

**B (`Final_2` §13.4, §15.3, §21.1).** `PreReview.block` is a handoff trigger
(`handoff.pre_review_block`), and `team_review` "先于" the approval gate: only `approve` enters the
gate, while `block` terminates *after review*, not before it.

**Conflict.** Three different fates for the same event:

1. **Fail immediately** (Part I): the coder never reaches `team_review`.
2. **Hand off** (Part II §13.4): `block` becomes a `team_review` job.
3. **Review then fail** (Part II §15.3/§21.1): `team_review` runs, blocks, and a human adjudicates.

Reading 1 and reading 2 are mutually exclusive for the same `PreReview.block`; reading 3 agrees with
2 but contradicts 1's terminal state.

**Winner.** None. Part I and Part II are the same precedence tier, and Part II explicitly extends
rather than replaces Part I.

**Status.** **OPEN** — owner must rule. Recommended (not applied): reading 2 for `coder_round > 3`
handoffs, reading 1 for a `block` that carries a security-severity violation, because §28.4 makes
security `block` non-overridable and a handoff would let the arbiter see it.

**Consequence.** The spec renders all three passages with the conflict marker; `AC-P2-08` is graded
only on the arbitration rule (which is not in dispute), and `AC-P1-17`/`AC-P2-01` cannot assert a
terminal state until this is ruled. The implementation currently follows reading 1
(`engine.py::_on_pre_review` → `_fail("pre_review_block")`), which is a choice, not a compliance
claim.

---

## C5 — The merged starter is truncated

**A (`MANIFEST.md`).** `Report_Starter_Completed.md` is "**Incomplete**: stops inside §55; Part VI and
appendices A-N absent. Superseded by `Final_1..6`".

**B (the file itself).** 108,581 bytes, ends mid-§55 with no Part VI, no appendix M/N.

**Conflict.** It was supplied as a "completed" starter and looks like a complete report; citing it as
the report would make Part VI look deleted rather than never written.

**Winner.** `Final_1..6` (D2, `MANIFEST.md` §Authority 1). The starter is evidence of what the owner
supplied, never a normative source.

**Status.** SETTLED.

**Consequence.** No clause in the spec cites it. Its digest is recorded in the hand-off note only to
prove it was read and excluded.

---

## C6 — "`TeamExecutor` three methods" vs the five-method contract

**A (`Final_1` §2.2).** `team_patch` "对外只暴露 `TeamExecutor` 三方法" — exposes only three
`TeamExecutor` methods.

**B (`Final_1` §11, `gitlab.md`).** §11 lists "`canHandle/capacity/health/execute/cancel`" — five.
`gitlab.md` names the same five as an invariant that must not change: "Team contract
(`canHandle / capacity / health / execute / cancel`)".

**Conflict.** Three versus five, with no enumeration anywhere for the "three".

**Winner.** Five. Two sources state it and one of them (`gitlab.md`) is the scope-normative file that
explicitly freezes the contract; §2.2's "three" enumerates nothing and cannot be tested.

**Status.** SETTLED.

**Consequence.** The spec's cross-part clause US-0.5 fixes five; the product's
`orca/contract.py` also asserts exactly five members (`test_contract_member_set_is_exactly_five`).

---

## C7 — I18 versus the canonical model pair

**A (`Final_2` §19.2, I18).** `ReviewVerdict.model_pair` must record all five model IDs, and "任两个
相同 → 拒绝执行" — any two identical means the run is refused.

**B (`Final_2` §15.2, §16, §18.2, §19.2).** The canonical configuration assigns `local-7b` to the
coder (§15.2 "coder = `local-7b`") and `local-7b` to the arbiter (§16 table, §18.2 example, §23
config). The five IDs in `model_pair` include both `coder` and `arbiter`.

**Conflict.** The canonical pair contains `local-7b` twice, so by I18's own rule every canonical run
must be refused. I18 is therefore unsatisfiable under the corpus's own example configuration, and
§19.2's claim that "all ≠ coder" is false for the arbiter.

**Winner.** None. I18 is an explicit invariant with a refusal action; the model assignments are an
example configuration. Making I18 win requires changing a model ID, which is a design/owner decision,
not a spec edit.

**Status.** **OPEN** — owner must either (a) assign the arbiter a second distinct model id, or
(b) declare that I18 is met in `independence: degraded` mode with duplicates labelled (the D9/OD-3
posture, already recorded as debt). Recommended (not applied): (b) for this engagement, because D9
runs one model, but then no run may claim `strict`.

**Consequence.** `AC-P2-06` is PARTIAL: strict-mode refusal is implemented and tested, degraded mode
labels duplicates, and one configured model means the AC cannot pass as written. This is the same
root cause as gap G-21.

---

## C8 — Approval `context_hash`: two terms or three?

**A (`Final_1` §4 step 8).** `approval.context_hash = PR.body_hash + CommitRef.patch_hash`.

**B (`Final_2` §21.2).** `approval.context_hash = sha256(ReviewVerdict.hash + CommitRef.patch_hash +
PR.body_hash)`.

**Conflict.** Two different pre-images for the same field; a verifier implementing one rejects
approvals produced under the other.

**Winner.** The three-term formula. Its pre-image is a strict superset of A's two terms, so any change
that invalidates A also invalidates B; adopting B cannot weaken A. `Final_2` is also the later,
more specific statement about the approval gate.

**Status.** SETTLED.

**Consequence.** The spec renders the three-term formula as the approval clause (US-2.21.2) and
records the two-term form as superseded at US-1.4.64.

---

## C9 — `team_code` versus `team_patch`

**A (`Final_1` §12.1).** Phase 1 registers "`team_code`、`team_review`、`team_autopilot`" — three
teams, the first named `team_code`.

**B (everywhere else).** `Final_1` §2.2 through §12, and all of `Final_2..6`, use `team_patch`:
handoff `from_team: team_patch`, pigeonhole `team_patch:standard`, view node `team_patch:…`.

**Conflict.** A single stale identifier in the implementation path.

**Winner.** `team_patch`. It is the name of the contract, the state machine, the handoff source and
the view node; `team_code` appears once and is never defined.

**Status.** SETTLED.

**Consequence.** The spec renders §12.1 with `team_patch` and notes the stale name; no downstream
role may create a `team_code` identifier.

---

## C10 — `policy_reviewer` model: `none` or a small model?

**A (`Final_2` §16, §23).** The policy reviewer's model is "无（规则 + 小模型）" in §16 and
`model: none` in §23.

**B (`Final_3` §30.3).** "LLM 只在 P1 和 P5 的语义判断上参与" — the LLM participates in exactly two
checks, which requires a model.

**Conflict.** A model that is both `none` and used for two semantic judgements.

**Winner.** Neither statement needs to lose: the model is **optional**, used only for P1/P5, and is
not one of the five IDs in `model_pair` (`Final_2` §18.2 lists coder, correctness, security,
architecture, arbiter — policy is absent).

**Status.** SETTLED, with the optionality made explicit in US-2.23.1.

**Consequence.** I18's "five IDs" are defined as the §18.2 set; a policy model id, if configured, is
outside the diversity check. This also keeps C7 focused on the coder/arbiter collision.

---

## C11 — `stale_input` versus `hash_mismatch`

**A (`Final_2` §24 AC 4).** A modified `Patch` makes `team_review` `INTAKE` refuse with
"`stale_input`".

**B (`Final_2` appendix D.7).** `RejectReport.reason` is an enum of `hash_mismatch |
budget_exceeded | missing_context` — no `stale_input` member.

**Conflict.** The AC names an outcome that the artifact schema cannot record.

**Winner.** Both, at different levels: `stale_input` is the outcome/rollback name (used by Part I and
by the tests), `hash_mismatch` is the `RejectReport.reason` enum value. They describe the same event.

**Status.** SETTLED, but registered so CR does not bounce either term.

**Consequence.** The matrix row `AC-P2-04` cites the implemented test by its actual name
(`test_hash_mismatch_is_stale_input`), which uses both terms.

---

## C12 — Invariants I1-I10 and I12/I13 are cited but never defined

**A (`Final_6` §59.1 R4).** Reconciliation finds records "违反 L7–L11 或 I1–I18" — the range I1-I18 is
normative.

**B (the supplied corpus).** Only I11 (spillback never silently drops), I14 (artifact binding), I15
(review does not modify artifacts), I16 (reviewer visibility), I17 (`SuggestedPatch` never adopted)
and I18 (model pair diversity) are stated anywhere in `Final_1..6`. I1-I10, I12 and I13 have no
definition in any of the ten source files.

**Conflict.** A reconciliation invariant range references ten invariants the corpus does not define,
so a check cannot be written and a violation cannot be classified.

**Winner.** None. The definitions are missing, not contradictory.

**Status.** **OPEN** — the owner (or the earlier documents the corpus refers to) must supply I1-I10,
I12 and I13, or declare them out of scope for this engagement.

**Consequence.** `AC-P6-01` is PARTIAL: the registry covers every invariant the corpus defines, plus
four schema checks; it cannot cover ten it never received. The glossary records I12/I13 as undefined
rather than inventing a meaning.

---

## C13 — Single-transfer cap versus the two-transfer worked example

**A (`Final_5` §54.2).** A single transfer is at most 50% of the source's **remaining** budget
("单次挪用 ≤ 被挪用方剩余的 50%").

**B (`Final_5` §55.2, §56.3).** The worked example transfers `$0.03` from `integrator` when its
remaining is `$0.01` (`from_remaining_before: 0.01` → `after: -0.02`), i.e. 300% of the remaining
balance, then tops the integrator up from the reserve. `AC-P5-16` requires exactly this two-transfer
sequence to be displayed.

**Conflict.** Under rule A the example's first transfer is illegal, so the scenario the AC demands
cannot occur. Under the example, rule A is not enforced.

**Winner.** None. The rule is explicit, but the AC depends on the example; enforcing one breaks the
other.

**Status.** **OPEN** — owner must choose: (a) keep the 50%-of-remaining cap and rewrite AC-P5-16 to a
legal two-transfer sequence, or (b) allow an overdraft against the reserve and state the cap as
"50% of remaining **plus** the reserve allocation".

**Consequence.** `AC-P5-16` is NOT_IMPLEMENTED regardless (no transfer history is rendered), but the
ruling decides what "correct" will mean when it is built.
