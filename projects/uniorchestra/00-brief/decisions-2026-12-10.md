# UniOrchestra — Leader decisions, 2026-12-10

Numbered per team rule: a decision exists only when written here. D1-D6 are in force; OD-1…OD-6 are questions for the owner and are **not** decisions until answered.

---

## D1 — System name and slug

**Decision.** The system is **UniOrchestra**. `orca` stays as the internal name of the coordinator service and of the deployable unit (`orca-server`); documents, UI, and package names use UniOrchestra where the whole system is meant. Project slug `uniorchestra`, folder `projects/uniorchestra/`, immutable.

**Source.** `source/UniOrchestra.md` ("naming of the system UniOrchestra").

**Consequence.** [Spec] renders the English spec under the new name; the Chinese corpus keeps its original wording and is never edited.

---

## D2 — Source freeze and precedence

**Decision.** `Documents\orca\finalization` is frozen into `00-brief/source/` at 2026-12-10T12:50+08:00 — 10 files, 368,337 bytes, `SHA256SUMS` recorded, `cmp` byte-identical against origin. Precedence, highest first:

1. `Final_1..6` (Parts I-VI) — normative.
2. `gitlab.md` — normative for scope only (GitLab-first; overrides general multi-platform statements).
3. `Report_for_User_view.md` — normative for deployment topology only (§5A.3).
4. `UniOrchestra.md` — naming.
5. `Report_Starter_Completed.md` — **superseded and incomplete** (stops inside §55; no Part VI, no appendices). Never cited as the complete report; kept only to prove what the owner supplied.

**Rationale.** The merged starter was assembled before the last edits and is truncated; treating it as equal authority would let a missing Part VI look like deleted scope.

**Consequence.** Any card, spec or review that cites a section without naming the file is bounced by [CR].

---

## D3 — English is the contractual language, Chinese prevails on discrepancy

**Decision.** The project works in English (team rules). [Spec] produces `01-spec/uniorchestra-spec.en.md` as the contract. Where the English rendering and a Chinese `Final_n` disagree, the Chinese text wins until [Leader] issues a numbered ruling; the disagreement goes into the conflict register, not into a silent edit.

**Rationale.** Every downstream role reads English; the source is the only ground truth the owner actually reviewed.

---

## D4 — GitLab-first scope is binding

**Decision.** Launch scope is GitLab only — one adapter, one event vocabulary (`issue.*`, `merge_request.*`, `pipeline.*`, `note.*`, `push`), GitLab MR/CI/labels/approvals as the toolchain. GitHub, Jira, Bitbucket and multi-source correlation are out. The orca control plane, the team contract, the seven-step pipeline structure, model tiering, the independence rule, the lease model and the decision-log schema must stay platform-agnostic so the second adapter costs one adapter and nothing else.

**Source.** `source/gitlab.md` ("GitLab is the first adapter, not the design").

**Consequence.** Any card that introduces a GitLab concept into orca or the team contract is a design defect, not a shortcut.

---

## D5 — Delivery host on this node: GitHub first, GitLab when credentials exist

**Decision.** Product code ships through `gh` to a private GitHub repository (OD-1 names it) with task branches and PRs; `config/github.yaml` gains `uniorchestra_*` keys at that point. GitLab is the *product's* integration target, not this node's delivery channel: `glab` is not installed and no GitLab credential exists on the machine (verified 2026-12-10, `which glab` → not found; `gh` authenticated as `andrewunijaya-ship-it`). A GitLab mirror/merge-back can be added when OD-4 supplies an instance and token; until then the GitHub line is the source of truth and this is stated in every ship log.

**Rationale.** Same pattern already recorded for SupportOS: GitHub is the development line, GitLab remains the production line.

**Consequence.** Dev cards may not assume a GitLab remote exists on this node; adapter work is developed against recorded fixtures or a local GitLab instance the owner provides.

---

## D6 — Card queue and phase gates

**Decision.** Ten cards are issued: TC-001 spec, TC-002 design, TC-003 Phase-1 read-only slice, TC-004 `team_patch`, TC-005 orca router/leases, TC-006 `team_review`, TC-007 2.G view, TC-008 calibration + correlation + reconciliation, TC-009 QA AC harness, TC-010 DevOps environment/CI.

**Gates.** TC-001 and TC-002 gate every Dev card. TC-003 gates TC-004…TC-008 (the decision log schema and the adapter's `TypedEvent` are upstream of everything). TC-003…TC-008 additionally wait on OD-1/OD-2/OD-4. No card is re-ordered without a written ruling here.

**Rationale.** Phases in `gitlab.md` are two-week increments with an explicit leadership stop point after Phase 1; the card order mirrors them so a halt after Phase 1 leaves a coherent artifact rather than a half-built fleet.

---

## Open items (owner answers needed, one line each)

| ID | Question | Recommended answer | Blocks |
|---|---|---|---|
| OD-1 | Which repo hosts the product, and is `main` protected? | private `andrewunijaya-ship-it/uniorchestra`, `main` protected, task branches + PR | TC-003+ |
| OD-2 | Which stack? | Python 3.12 + FastAPI, PostgreSQL, Redis, React + TS for 2.G; ADR in TC-002 | TC-003+ |
| OD-3 | Which models fill the tiers (node has `deepseek-flash`, `deepseek-v4-pro`; spec assumes local-3b/7b/70b + paid-mini/paid-pro)? | coder = `deepseek-flash`, reviewer/security = `deepseek-v4-pro`, arbiter = `deepseek-flash`; I18 read as distinct model IDs, not distinct vendors | TC-004, TC-006 |
| OD-4 | GitLab instance URL, sandbox project, read-only token for Phase 1? | a dedicated scratch project under the owner's group, read-only token scoped to it | TC-003 |
| OD-5 | Does this engagement stop at Phase 1 (read-only, 2 weeks) or continue into dispatch? | stop at Phase 1, then re-decide with the `why` artifact in hand | TC-004+ |
| OD-6 | Single tenant at launch? | yes, but `tenant_id` on every table and query from day one | TC-002 |

A "skip" or "later" on any OD item is recorded here as its own answer; it does not defer the others.

---

## D13 — QA sign-off scope is the delivered scope (2026-12-10)

**Decision.** QA grades the 67 matrix rows marked `IMPLEMENTED` (45) or `PARTIAL` (22). The 47
`NOT_IMPLEMENTED` rows are `OPEN` scope: listed, never `PASS`, never `FAIL`. Three consecutive clean
runs mean zero `FAIL` and zero `CONDITION` **among the 67**, with every check re-executed each run.

**Why.** The corpus has 114 ACs; the delivery covers 67 of them. Requiring 114 passes would force QA
either to fake the unbuilt 47 or to declare the whole delivery failed for scope it was never asked to
deliver. Both are worse than naming the split. This ruling must appear in the final report, so a
reader cannot mistake "67 green" for "all 114 green".

**Supersedes:** nothing. **Constrains:** TC-019 and the closure report.

## D14 — A foreign heartbeat reports per job; it does not 409 (2026-12-10)

**Decision.** TC-018H's AC2 ("a foreign heartbeat on a stale lease -> 409 and changes nothing") is
superseded. A heartbeat from team B that encounters team A's stale lease must record the rejection
per job, leave A's lease untouched, and still extend/revive **B's own** leases — returning `200` with
a `rejected` list. A direct `POST /orca/jobs/{id}/renew` by a non-holder remains `409`, because that
request concerns exactly one lease.

**Why.** CR round 4 measured that the 409 was raised inside the loop that also maintains the caller's
leases: one team's stale lease rejected every other team's heartbeat, so a live team's CI job was
abandoned at the deadline and its agent stopped pulling. The AC asked for two incompatible things at
once; the per-job report keeps the intent (a foreign caller cannot touch the lease) without the
fleet-wide abort.

**Supersedes:** TC-018H AC2. **Constrains:** TC-018I, QA rows touching heartbeat behaviour.

## D15 — Monitoring waived; Phase 2 opened (2026-12-10)

**Monitoring.** The owner answered in writing: *"in this project no monitoring is require"*. That is
a recorded **waiver**, not a pending question: no `[Monitor]` watch is commissioned, no cron job is
created, and `11-monitor/` stays empty for this project. If the owner later wants a watch, it is a new
decision, not a resumption.

**Phase 2.** The owner directed: *"if phase 1 is done move onto phase 2"*. Phase 1 (GitLab read-only,
66 projects imported, one active, real MR observed, poller + decision log + `why`) is done and signed
on its delivered scope. The project therefore stays `active`; the closure package is retained as the
Phase-1 handover record, and Phase 2 — one team, dispatch on, real merge requests against the
`hello-world` scratch project — opens under new cards.

**Consequence.** `project-closed` is **not** posted: the engagement continues. The Phase-1 sign-off
(CR r5 APPROVED, QA 3/3 clean on `4c68e5b`, four report files verified) remains the audit record for
what was delivered before Phase 2 began.

**Supersedes:** the "monitoring decision pending" line in `00-brief/closure-note.md`.
**Constrains:** TC-020 onward.

## D16 — Write-path rulings after CR r7 (2026-12-10)

**R1 — B7-1 is in scope: fix it, do not document it away.** The settings form lets the operator change
the GitLab host, which creates a second account row; a registry that has held two accounts is therefore
a supported state, not a misuse. `gitlab_id` alone is not a key. Resolution must be host-scoped
(`accounts.host` from settings + `gitlab_id`), and an ambiguous match must be a refusal (409), never an
`ORDER BY id LIMIT 1`. The two-account fixture is mandatory — it is the fixture that exposes the class.

**R2 — the symlink test may not be waived, it must be executed.** Windows here cannot create symlinks
without elevation, so the refusal check skips locally. Ruling: add a POSIX CI job (ubuntu) that runs the
full suite, so the symlink test executes in CI; QA records it as `CONDITION` on this host with the CI
run id as the resolution path. A skip inside three "clean" runs is not clean, and I will not sign a
Definition of Done that contains one.

*Executed evidence (2026-12-10):* CI run `48532382413`, job "POSIX symlink refusal test executes (must
not skip)" → `1 passed`. The local skip is therefore covered by a real execution, and QA may cite this
run id when recording the CONDITION.

**R3 — M6-6 is Phase 2 scope, M6-5 is scope only if the constant is still in the path.** `_send`
accepting an absolute URL forwards `PRIVATE-TOKEN` to whatever host the URL names — that is a credential
leak in the write path and closes now. `operator_name()` returning a constant is only a defect if the
live path still uses it; verify against the current code (the live run showed a real actor), fix if it
is still constant, otherwise record why the finding no longer applies.

**Why written down.** Three review rounds have now produced decisions that a later reader would
otherwise have to reconstruct from chat: what is fixed, what is documented, and what is waived. The
register and the cards carry the consequences.
