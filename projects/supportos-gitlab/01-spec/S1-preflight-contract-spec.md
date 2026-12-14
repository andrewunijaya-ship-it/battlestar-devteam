# S1 — Preflight gate and environment contract — specification

[Spec] · 2026-12-09 · **specified, not implemented** · source: improvement plan S1/S3, D-521 (five decisions), D-519

## 1. Problem

Of 44 production runs, 17 ended in environmental failure or a hand take-over: a target branch that did not exist, a
copy that could not be made, a patch that would not apply, a file without a header, a dirty root-owned server, an empty
or shared dev address. Every one of those is knowable **before** a run starts. Today none of them is checked, so the
cost is paid after the AI has read and proposed — the most expensive moment to find out the ground is missing.

## 2. What this slice adds

A **contract** every project must satisfy, and a **gate** that refuses to start a run when it does not.

### 2.1 Contract fields (fixed by D-521 §5)

| Field | Type | Required | Meaning |
|---|---|---|---|
| `target_branch` | string | yes | the branch a fix is prepared against (e.g. `main_prod_ghost`, `develop`) |
| `base_branch` | string | yes | the branch a merge request targets |
| `dev_url_template` | string | yes, when the project previews | must start `https://` and contain `{branch}` |
| `database_mode` | enum | yes | `masked_copy` \| `own_empty` (never the staging database — D-521 §3) |
| `deploy_owner` | user id | yes | the named human at O-8 |
| `convention_profile` | enum | yes | `yii2`, `laravel`, `node`, `vue` — decides S4's header rules |

`dev_url_template` reuses the existing `systems.preview_url_template`; the rest are additions.

### 2.2 The five checks

| # | Check | Fails when | Refusal (one sentence, cause + remedy) |
|---|---|---|---|
| P1 | Target branch declared and present | `target_branch` empty, or the repository does not have it | "This project's target branch `<x>` is not in the repository. Set it on the project, or create the branch." |
| P2 | Working state is clean | workspace has uncommitted files or files owned by another user | "The test copy has `<n>` uncommitted files. Clean it before starting a run." |
| P3 | Preview path is complete | previewing is on but the template is missing or malformed | "This project previews fixes but has no dev address. Set one that contains `{branch}`." |
| P4 | Deploy credential is least-privilege | no key, or a key with write access outside the dev folder | "The dev-site key can change more than the dev folder. Replace it with a restricted key." |
| P5 | Contract complete | any required field above is empty | "The project's environment contract is missing `<fields>`. Fill them on the project page." |

P1, P2 and P4 depend on the host and the server, so they run **where the workspace is** (the existing `prepare` step's
environment) and are cached onto the run; P3 and P5 are pure database checks and run in-process.

### 2.3 Behaviour on failure

- The run does **not** start. The ticket shows the failing check, one sentence of cause and one of remedy, and a link to
  the project page. No stack trace, no code.
- The refusal is recorded with the run attempt, so a repeated refusal is visible as a repeated refusal, not a mystery.
- A client sees one neutral sentence; the team sees the detail (same split as `ProjectSetupIncomplete`).

## 3. Acceptance criteria (binary, QA-verifiable)

1. A project with an empty `target_branch` cannot start a run; the ticket shows P1's sentence.
2. A project whose `target_branch` names a branch absent from the repository cannot start a run.
3. A workspace with one uncommitted file cannot start a run; the sentence names the count.
4. `database_mode = shared_staging` is **rejected by validation** — the value does not exist (D-521 §3).
5. A project with previewing on and no template cannot start a run (P3).
6. A project with all six fields set and a clean workspace starts normally — no new friction.
7. Every refusal carries both a cause and a remedy sentence; a refusal with only a cause fails review.
8. The refusal appears in the run's record with its check id (P1–P5).
9. A client-role user sees the neutral sentence, never the field names.
10. `composer quality` is green (Pint, PHPStan level 6, full suite) and the new tests are part of the suite.

## 4. Out of scope

- Creating branches, cleaning servers, issuing keys. The gate refuses; it does not repair. Repair is S2's job.
- The dev site itself, the CI file and `supportos-deploy` (S2).
- Header/format conventions (S4) — the contract only names the profile.
- Any UI beyond the refusal card and the project page's contract fields.

## 5. Where it lands

| Layer | File (proposed) |
|---|---|
| Migration | `database/migrations/*_add_environment_contract_to_systems.php` |
| Model | `app/Models/System.php` (fillable + casts) |
| Domain | `app/Domain/Agent/Preflight/{EnvironmentContract,PreflightCheck,PreflightReport}.php` |
| Refusal | `app/Domain/Agent/Preflight/PreflightIncomplete.php` (mirrors `ProjectSetupIncomplete`) |
| Wiring | `app/Domain/Agent/StartAgentRun.php` — after `ProjectAgentGate`, before `OpenRunForTicket` |
| UI | the ticket's refusal card + the project page's contract fields |
| Tests | `tests/Unit/Preflight/*`, `tests/Feature/PreflightGateTest.php`, one fixture per bundle from the 44-run ledger |

## 6. Environment: ready as of 2026-12-09

The reason the code was not written on the first pass has expired. On this PC: `C:\Users\Admin\tools\php84\php.exe`
(8.4.28, with `pdo_mysql`), Composer 2.11.3 at `C:\Users\Admin\work\tools\composer.phar`, `vendor/` installed from the
demo tree (identical `composer.lock`, 136 MB), and `supportos_test` created. Verified there: 206 migrations, the seeder,
`GET /login` → 200 on a throwaway port, `tests/Unit/AgentRunStatusTest.php` 4/4, `tests/Feature/Auth` 21/21. Runbook:
`00-brief/local-run.md`.

So this specification is now the only blocker between the plan and a mergeable slice. The one caveat that stays: the
full suite (≈5,567 declarations) has not been run, and `composer quality` — not a filtered test run — is the gate a
merge request must pass.

## 7. Open questions for the owner

1. O-1/O-2/O-3 (server, SSL, DNS) — needed for P3's *reachability* check; the spec covers shape only until they exist.
2. Should P2 be a refusal or a warning on projects whose server folder is known-dirty (MyDLV's case)? Refusal is the
   spec's default because a dirty copy is exactly how a fix was once shown at the wrong address.
