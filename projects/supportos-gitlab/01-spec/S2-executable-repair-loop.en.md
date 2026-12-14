# S2 — the executable repair loop

[Leader] · 2026-12-09 · grounded in the MYDLV-0001 cross-check against `C:\Users\Admin\Downloads\mydlv_cr-main`

## 0. What the cross-check proved — corrected 2026-12-11

The first version of this section was wrong. It read `Downloads/mydlv_cr-main`, which is **not** the deployed tree — the
two copies differ in 1,255 files. The real one is
`Downloads/mydlv_cr-main_prod_ghost/mydlv_cr-main_prod_ghost` (2,665 lines in the controller). Against that tree, **every
claim in proposal #87 holds**:

| Claim | Verified in the real tree |
|---|---|
| the submit is wrapped in `try { Yii::$app->db->beginTransaction(); … }` and commits at the end | lines 319–320, commit at 635 |
| the station-code guard rolls back, then throws | lines 497–499 |
| `catch (\Exception)` rolls back unconditionally | lines 661–663 |
| the counter is filtered by `DATE_FORMAT(reap_datefrom,'%Y%m')` | line 483 |
| the DL-02 page posts from a view file | `frontend/views/frontend_content/frontend_content_271.php` exists |
| the patch applies | `git apply --check` → **exit 0**; `php -l` clean; 27 insertions / 13 deletions |

So the repair was never impossible. It was **unproved, then rejected**.

What the real tree confirms about the defect:

- On the "No Station Code" path the guard calls `transaction->rollBack()`, then throws. `Yii::$app->db->transaction` is
  null at that point, and `catch (\Exception)` calls `rollBack()` on it again → PHP fatal → HTTP 500 → jQuery `error` →
  the generic red dialog. That is D2, exactly as #87 describes it.
- D1 (counter keyed on the form field) is real at line 483, but it produces duplicate numbers; it does not by itself
  explain a submit error.
- #87's existence loop still does not stop two concurrent submits reading the same `MAX`. Only a unique index does.

## 1. Why the AI fixation failed — corrected

1. **The patch was right; nothing proved it.** #87 applies and lints, but `diff_verified: 0`, no test ever ran it, and the
   reviewer saw a summary instead of a before/after response. A correct patch without evidence looks exactly like a wrong
   one — and eleven days later it was rejected with no technical reason recorded.
2. **$1.90 was spent before the evidence existed.** Attempt #23 ran on eight evidence items of which seven were still
   `required`, then refused — correctly — because it had no error text. The gate belongs before the call, not after it.
3. **The refusal was filed as `tests_failed`** (`AdvanceAgentRun.php:532`) although no patch was applied and no test ran.
4. **The retry lost its provenance**: `ai_task` #103 with `agent_run_id: null`, and #87 was hand-attached to run #72
   eleven days later.
5. **The decision was never recorded.** The run was rejected with "CR uiasgdluxwgasliudxkhaw.s" and the ticket set to
   `out_of_scope: with_client`, but `change_request_decision` is null and no CR exists to satisfy the reason given. The
   same string was published to the client.
6. **No owner, no closure**: `assigned_to` null for the life of the ticket, status still `triaged`.

## 2. The loop that replaces it

Six stages, each with a gate that can stop the run. The expensive model is only reached at stage 4.

### Stage 0 — pin the tree

Record on the run: `repo_url`, `branch`, **`commit_sha`**, and a hash of every file the proposer reads. A proposal may
only touch files whose hash still matches at prepare time. If the deployed build reports a different SHA (see stage 1),
the run stops with `needs_redeploy`, not with a guess.

**Gate 0:** `deployed_commit` evidence exists. Without it, no proposal.

### Stage 1 — capture the failure, server-side

Stop asking the reporter. Three sources, all automatic:

- a Yii log shipper: `log-*.php` tail → `POST /api/ingest/{token}` (the ingest-token system already exists), storing the
  stack frame, the URL and the deployed SHA;
- the widget's own exception hook (window.onerror + the failing XHR status) as fallback;
- the screenshot already attached to the ticket, OCR'd for the dialog text — MYDLV-0001's answer was in attachment #35
  the whole time.

**Gate 1:** a message string or a stack frame exists. Otherwise the run parks in `awaiting_human` with a *short, specific*
ask ("paste the red dialog's text — it is in the screenshot you already sent"), and spends nothing.

### Stage 2 — reproduce, don't read

This is the missing capability. A project declares a `repro` profile; the harness runs the failing request against a
scrubbed copy of the database and records the actual response.

```yaml
# projects/<slug>/repro.yaml — declared once per system, versioned with the repo
runtime: php74
compose: repro/docker-compose.yml        # php-fpm + nginx + mysql57, seeded from repro/db/*.sql.gz
login:  repro/fixtures/registrant.json    # a test registrant, never a real one
cases:
  - id: dl02-submit-202610
    request:
      method: POST
      url: /index.php?r=returnapplication/return-application/save-form-data&stat=1
      body_file: repro/fixtures/dl02-202610.json   # formJSON + period + UUID
    expect_before: { status: 500 }                  # or: message contains "..."
    expect_after:  { status: 200, json: { STATUS: OK } }
```

**Gate 2:** the harness reproduces the failure on the pinned commit. If it cannot reproduce, the run stops as
`cannot_reproduce` — that is a *useful* outcome and it costs nothing, instead of a $1.90 guess.

### Stage 3 — localise by evidence, not by reading

From the stack frame or the message constant, find the exact `file:line` (a `grep -F` for the message string is enough:
`"No Station Code Specify Tax Return No Cannot Be Generate"` → line 475). Give the model that frame plus the file's
current text at the pinned commit, not a summary.

**Gate 3:** the frame resolves to a file inside the repository. Otherwise `needs_human`.

### Stage 4 — patch, then prove it

```
apply  : git apply --check --3way  < patch      # must pass, else bounce back to the model with the real text
lint   : php -l <changed files>
repro  : rerun stage 2 → expect_after must hold
tests  : the project's declared suite for the touched area (or "none declared" → recorded, not assumed)
```

The model gets one retry per failure class with the *verifier's* output (apply error, lint error, actual response, failing
assertion). Three attempts, then `needs_human` with the evidence attached. This is the step that would have caught
MYDLV-0001 in seconds: the patch does not apply.

### Stage 5 — propose with proof

The proposal carries: the diff, the before/after HTTP transcript from the harness, `php -l` output, the test result, and
the commit SHA. A reviewer sees *what changed* and *what the failing request did afterwards* — not a summary written by
the same model that might be wrong.

### Stage 6 — human approval, branch, CI, merge

Unchanged from today, except the preview branch is built **from the same commit the harness proved**, and the branch
reference is kept (or deleted with a recorded deletion) on rejection.

## 3. What this would have done to MYDLV-0001

| Stage | Result |
|---|---|
| 0 | `deployed_commit` missing → gate stops the run at zero cost, or the log shipper supplies it |
| 1 | The Yii log line `No Station Code …` is captured from the failed submit; the SHA comes with it |
| 2 | Reproduce with a fixture registrant → 500 confirmed, stack frame at line 475 |
| 3 | Line 475 is the only throw in the method; the guard is after `$model->save()`, and there is no transaction |
| 4 | The corrected patch (below) applies, lints, and the replay answers `STATUS: OK` with a reference number |
| 5 | Review sees "before: 500 after: OK", not "trust me" |

Cost: one cheap grep call, one container run, one patch call. No $5.49.

## 4. The fix that already exists — split it, don't rewrite it

Proposal #87 is the correct patch for this tree. Two changes matter, and they have different risk profiles:

**Ship now — D2, error handling (no behaviour change on success):**

- `catch (\Exception)` → `catch (\Throwable)`, and roll back only when the transaction is still active:
  `$t = Yii::$app->db->transaction; if ($t !== null && $t->isActive) { $t->rollBack(); }`.
- move the `empty($app) || empty($app->aiap_primarydepaturecode)` guard ahead of `$app->aiap_primarydepaturecode` so the
  message the guard was written to produce is the message the user receives.
- keep `Yii::error()` and the `MESSAGE` return exactly as they are — that is what makes the next failure diagnosable.

**Route through a CR — D1, numbering:**

- the counter keys on `reap_period` instead of `DATE_FORMAT(reap_datefrom)`. That changes which number a statement gets,
  which is a business rule, not a bug fix — and it is very likely why the reviewer typed "CR".
- the existence loop alone does not fix concurrency. Add the unique index (`m261209_…`) and retry once on duplicate key.

Splitting them is the point: the error-handling half unblocks the user and can ship today; the numbering half gets the
change request it deserves. Bundling them is how a correct fix gets rejected wholesale.

## 5. Outcome taxonomy (replace `tests_failed` for these)

| Outcome | Meaning | Terminal |
|---|---|---|
| `reproduced` | the harness saw the failure at the pinned commit | no |
| `cannot_reproduce` | the harness could not see it — ask for the one missing fact | yes, cheap |
| `evidence_missing` | gate 1 failed | yes, cheap |
| `patch_refused` | the diff does not apply / does not lint | no (retry) |
| `no_change_needed` | reproduction shows the guard is correct; remedy is data | yes, with the data fix named |
| `verified` | applies, lints, replay passes, tests pass | awaiting approval |

`tests_failed` then means exactly one thing: a test ran and failed.

## 6. Rollout

1. **MyDLV first** (it has the cash impact and a real failing case): build `repro.yaml`, the compose file and the
   registrant fixture by hand once. One afternoon.
2. **Gate 0 + apply-check** on every project immediately — cheap, and it removes the largest failure class in the 44-run
   ledger ("patch cannot be applied", "file has no header").
3. **Stage 2 harness** for Laravel projects is nearly free (their test suite already boots the app); do those next.
4. Measure: first-pass apply rate, reproduction rate, cost per verified proposal, human rejection reasons. The target is
   not "more proposals"; it is **fewer proposals that cannot apply**.
