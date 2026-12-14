# MYDLV-0001 — why the fix never landed

Failure diagnosis · SupportOS ticket #62 · export 2026-12-10 09:46:54 · raised 2026-11-26 10:07:10

> **Correction, 2026-12-11.** The code cross-check in §3 used `Downloads/mydlv_cr-main`, which is **not** the deployed
> tree (the copies differ in 1,255 files). Against the authoritative `mydlv_cr-main_prod_ghost`, proposal #87 is right:
> the guard rolls back and throws (497–499), the catch rolls back again on a null transaction (661–663), the request
> dies as a 500, and jQuery shows the generic dialog. #87's patch passes `git apply --check` and `php -l`. So the fix
> failed in evidence-gathering and in review — not in the patch. See `01-spec/S2-executable-repair-loop.en.md` §0–§1.

## Verdict

Eleven days, three Opus calls, $5.49, two repair proposals and one pushed preview branch produced **zero merged
lines**, and the run's own record now contradicts itself: `status: awaiting_approval` with `failure_kind: tests_failed`,
`current_step: prepare`, `finished_at: null`.

Two separate failures are tangled here:

- **The pipeline failed in seven ways that are code defects in SupportOS** (not in MyDLV). The most serious: an honest
  "I cannot confirm a defect" answer is recorded as a *test failure*, and the pipeline has no outcome for "I need one
  fact from a human" even though `AgentRunStatus::AwaitingHuman` already exists.
- **The MyDLV defect is still unproven.** The single fact that decides which branch fired — the message text — was
  never captured, even though the screenshot containing it was attached at 10:07:10 and the first-level reply asked
  the reporter for a screenshot *again*.

## 1. What is certain, from the record

| Fact | Evidence |
|---|---|
| Report: error when clicking submit on the October 2026 penyata, page `index.php`, Chrome 158 | ticket #62 body |
| Screenshot attached at 10:07:10, 123,047 bytes | `ticket_attachments` #35 |
| Screened 19 s later by client admin user #17, `screening: forwarded` | audit #36748 |
| Triage: `application_bug`, severity **high** → later forced **medium**, risk medium, confidence 0.6 | audit #36751, #36779 |
| Run #72: pre_scan clean → screen actionable (0.85) → scope resolved → route investigate | `agent_run_steps` #428–431 |
| Attempt #23 (10:07:34–10:16:09): 0 files, outcome `gave_up`; proposal #86 has an **empty diff** | `ai_attempts` #23, `repair_proposals` #86 |
| Proposal #86 was correct to refuse: it named four data/environment candidates instead of guessing | #86 summary |
| It was nevertheless recorded as a **failed run with `failure_kind: tests_failed`** | audit #36778 |
| Rejected 10:20:27 with the note "repair again" → retry ran as **ai_task #103**, not as a run (`agent_run_id: null`) | approval #74, `ai_tasks` #103 |
| Attempt #24 (10:20:28–10:31:33): proposal #87, one file, real two-hunk diff | `ai_attempts` #24 |
| Proposal #87 re-attached to run #72 **by hand** on 2026-12-07 | audit #40036 |
| Preview branch pushed before approval: `agent/run-72-mydlv-0001-error-semasa-klik-button-subm` | step #443 |
| Rejected 2026-12-07 09:22:11 with the note **"CR uiasgdluxwgasliudxkhaw.s"**, and the same string was published as a client-visible comment and as `out_of_scope_reason` | approval #76, note #112, audit #40046 |
| Ticket status is still `triaged`; `change_request_decision` is null; `assigned_to` was never set | `tickets` #62, `auto_assignments` #8–#9 |
| 7 of 8 evidence items never left `required`, including `error_stack` and `page_url` (the URL was in the body) | `ticket_evidence_items` #337–#343 |
| No server log line names this ticket, its run or its proposals | export, last section |

## 2. The failure chain — seven defects in SupportOS

**F1 · The run spent money before the evidence existed.** Eight evidence items were created; only `description` was
collected. `error_stack`, `environment`, `deployed_commit`, `repro` and `similar_tickets` stayed `required` — and the
repair still ran, on Opus, twice. `page_url` stayed `required` although the widget body already contained the URL, so
even the auto-collectable fact was not collected. A pipeline that can tell "required" from "collected" must not call a
model that costs $1.90 until the decisive items are in.

**F2 · The first-level reply asked for what the ticket already had.** Note #109 asks for "the exact error message or
screenshot" — the screenshot is attachment #35, uploaded 2 minutes before the note. The reporter never answered, and the
ticket sat silent for 11 days. The assistant had the attachment's metadata and did not use it; a first-level answer that
asks for evidence already attached teaches the reporter that reporting is useless.

**F3 · An honest refusal was recorded as a test failure.** Attempt #23 concluded, correctly, that a code edit would be a
guess. That outcome has no home in the state machine, so it fell through to the workspace step, where `PatchGuard`
refused the empty/stub patch with "The patch contains no file header", and `AdvanceAgentRun.php:532` then labelled the
run:

```php
WorkspaceOutcome::Failed => $this->fail($run, $result->reason,
    $result->setup ? $result->setupKind() : AgentFailureReason::TestsFailed),
```

No test ran. Nothing was compiled. The reason string is about a patch header, the kind says `tests_failed`. This is the
single most damaging defect in the record: it puts a false cause on the run, it makes the "failed after approval" funnel
numbers untrustworthy, and it discourages the very behaviour (refusing to guess) the product wants from the model.
`AgentRunStatus::AwaitingHuman` already exists for exactly this situation and was not used.

**F4 · The retry lost its provenance.** Rejecting #86 started `ai_task` #103, whose attempt #24 has `agent_run_id: null`.
Proposal #87 therefore belonged to no run until a human attached it by hand on 7 December. Any question of the form
"which attempt produced the diff we approved?" cannot be answered from the data model as it stands.

**F5 · Rejecting a proposal orphaned its preview branch.** The branch was pushed before approval (by design), and the
rejection set `preview_branch` to null (audit #40049) without recording whether the branch was deleted. Either the
branch is now an untracked `agent/run-*` ref on the host, or it was deleted and the record cannot prove it. Both are
worse than keeping the reference and states it.

**F6 · The ticket was closed in a way nobody can act on.** `out_of_scope: with_client` with the reason
"CR uiasgdluxwgasliudxkhaw.s", the same gibberish published as a client-visible comment, `change_request_decision`
null, no change-request record, no client-facing explanation in plain language, and the status left at `triaged`. The
SLA was paused on that same timestamp. A customer reading note #112 is told, in effect, "CR uiasgdluxwgasliudxkhaw.s".

**F7 · Nobody owned it.** `assigned_to` is null for the ticket's whole life. Auto-assignment ran twice and returned
`nobody_fits` with `funnel: {team: 0, receiving: 0, under_limit: 0}` — the project has no team members at all, so every
widget ticket on it is ownerless by construction. The flow document's "pemilik tiket" had no human until Emysha
intervened manually 12 minutes later, and again five weeks later.

| Cost of MYDLV-0001 | |
|---|---|
| Model spend | **$5.49** (repair $1.898481 + impact $1.831896 + repair $1.755391 + triage/first-level/embed $0.007247) |
| Cache read | 3,583,466 tokens |
| Model wall-clock | 846 s (14 min) across three calls, 77 tool turns |
| Elapsed | 11 days, 0 merged lines, 2 proposals, 2 rejections |

## 3. The MyDLV defect itself — plausible, still unproven

Proposal #87 names two defects in `frontend/controllers/returnapplication/ReturnApplicationController.php`
(`actionSaveFormData`). This machine has no MyDLV checkout, so these are the proposal's claims, not verified code
reading:

- **D1 — the per-period running number can restart.** The counter is `MAX(SUBSTR(reap_registrationno,-5,4))` filtered by
  `DATE_FORMAT(reap_datefrom,'%Y%m') = period` and the 3-char station code. `reap_datefrom` is a form field
  (`tarikh_mula`) the user types; `reap_period` is the column this same action writes. Any record of that period with a
  blank or wrong `reap_datefrom` drops out of the `MAX`, the counter restarts at `0001`, and the composed number collides
  with one already issued for that station and month — a failure that appears only on the affected month. The sibling
  generator `generateBodReferenceno()` in `console/controllers/returns/LeviController.php` already guards this with an
  existence loop, which is why the fix looks credible.
- **D2 — the error path crashes instead of reporting.** The handler is `catch (\Exception)` and calls
  `Yii::$app->db->transaction->rollBack()` unconditionally. After a branch that already rolled back and re-threw, that
  dereferences a closed/null transaction and the request dies with a PHP fatal: the AJAX receives a 500, jQuery's
  `success` callback never runs, and the user sees a button that does nothing. The same shape exists one line earlier:
  `$statcode = $app->aiap_primarydepaturecode` is read *before* the `empty($app->aiap_primarydepaturecode)` guard that
  was written to catch it.

Both are consistent with the symptom, and D2 explains "nothing happens" better than any guard message does. But the
record cannot prove which branch fired, and it never will until someone looks at the evidence already in the system.

### The cheapest next step, before any code

1. **Open attachment #35** (`tickets/1/62/VaThNLMXnVm3DJtSU7MxAT8GzBKk3Im0RdwwUI0f.png`, 123 KB). The red dialog's text
   is in that image. This takes one minute and decides the branch.
2. Read the JSON `MESSAGE` from `r=returnapplication/return-application/save-form-data&stat=1` in the reporter's Network
   tab, or the `Yii::error` line for that submit.
3. Then: `No Station Code…` / `Permohonan Sudah Pun Telah Dihantar` / `Pembayaran telah pun dibuat` / `SESSION TIMEOUT…`
   → data or session, remedy in the MyDLV admin, no code change. Empty response or HTTP 500 with no dialog → D2
   confirmed, and proposal #87 is the fix. A duplicate `reap_registrationno` on 202610 → D1 confirmed.

## 4. What to fix, in order

| # | Fix | Where | Why it matters |
|---|---|---|---|
| 1 | Open the attachment; put the message text on the ticket | support process | Turns a 11-day guess into a 1-minute determination |
| 2 | A no-change proposal ends in `awaiting_human` with its questions as the ask — no workspace step, no failure kind | `ProposeRepair`, `AdvanceAgentRun.php:532` | The model's honest refusal must be a first-class outcome |
| 3 | Workspace failures stop defaulting to `TestsFailed`; add a `patch_refused` kind carrying the reason | `AdvanceAgentRun.php:532`, `AgentFailureReason` | A false cause poisons the funnel and the UI |
| 4 | Evidence gate: no repair call while `error_stack` or `page_url` is `required`; auto-collect the URL from the widget body | `RepairGate`, evidence collector | Stops $1.90 guesses; the facts were free |
| 5 | First-level must read existing attachments before asking for one | first-level prompt/context | The reporter was asked twice for what we already had |
| 6 | A rejection note must be substantive; `out_of_scope: with_client` must require a CR record and a plain-language client note, and move the ticket to a terminal status | `RejectRepairProposal`, `out_of_scope` action | "CR uiasgdluxwgasliudxkhaw.s" reached a customer |
| 7 | Keep `preview_branch` on rejection, or delete the branch and record the deletion | preview/rejection flow | No orphaned `agent/run-*` refs |
| 8 | Retries started from a rejected proposal carry `agent_run_id` | `ai_tasks` creation | Provenance must survive a retry |
| 9 | A project with zero team members must not auto-assign `nobody_fits` silently; route to the helpdesk queue with a named owner | `AutoAssign` | A ticket with no owner has no SLA that means anything |

## 5. Acceptance tests

1. A proposal with `affected_files: []` ends in `awaiting_human`, lists its questions, records no `workspace` step and
   no `failure_kind`.
2. A patch refused by `PatchGuard` is stored as `patch_refused`, never `tests_failed`.
3. With `error_stack` at `required`, no repair call is made, and the UI says which evidence is missing and who supplies it.
4. A widget ticket whose body contains a URL has `page_url` collected automatically.
5. A rejection note shorter than 12 characters, or one with no change-request id on an `out_of_scope: with_client`
   decision, is refused by validation.
6. `out_of_scope: with_client` requires a CR id, writes a client-visible note in plain Malay, and moves the ticket out of
   `triaged`.
7. After a rejection, either `preview_branch` still resolves on the host, or the branch is gone *and* the deletion is
   recorded.
8. A retry started from a rejected proposal has a non-null `agent_run_id` on its `ai_attempt`.

## 6. Not verified here

- MyDLV source was not available on this machine; D1/D2 are the proposal's claims, checked for plausibility only.
- The screenshot was not included in the export; the dialog text is unknown.
- No server log line for this ticket exists in the export, so no branch can be confirmed.
- Whether the preview branch still exists on the host.
- Whether the reporter was ever answered after note #109.
