# SupportOS · GitLab line — architecture intake (Aliran Tiket SupportOS)

- project: `supportos-gitlab` · registered 2026-12-09 · owner [Leader]
- repo: `https://gitlab.com/developer-unijaya/claudecode/unijaya-supportos.git` (GitLab, private, default `main`, project id `85468115`, group access level 50 = Owner for the token's user)
- governing flow document: `Aliran Tiket SupportOS.md` (owner's copy in `~/Downloads`, reviewed 25 Nov 2026)
- code read for this analysis: `C:\Users\Admin\work\supportos-gitlab`, **GitLab `main` at `fb1dd7080` (2026-12-08)**, verified against the API and `git fetch` (see §0)
- sibling project: `projects/supportos` (TC-001, GitHub delivery line). This project is the GitLab/production line, not a replacement for it.

## 0. Access status (cleared 2026-12-09)

The first token was revoked and replaced. The current one is a fine-grained PAT that reads the project but **not** the user API:

| Call | Result |
|---|---|
| `GET /api/v4/projects/developer-unijaya%2Fclaudecode%2Funijaya-supportos` | **200** — id 85468115, private, default `main`, group access level 50 |
| `git fetch https://oauth2:<token>@…` (all heads + tags) | **ok** — 13 branches, `main` at `fb1dd7080` |
| `GET /api/v4/user` | 403 `[User: Read]` — irrelevant for our reads, only blocks "who am I" |

No token is stored in `.git/config`; `origin` holds the plain URL and fetches were done with a one-shot credential on the command line. **Rotate again if this token is ever pasted into a chat or a log** — treat paste as a rotation event (TC-001 §2.6).

GitHub-mirror comparison (`a322f66` vs `fb1dd7080`): **13 files, all outside `app/`** — `.github/workflows/ci.yml`, `README.md`, `CHANGELOG.md`, `demo/*`, `deploy.sh` mode, and the GitHub-line plan/guide docs. Every path cited below exists identically on GitLab `main`; the architecture findings therefore hold for production, not just for the mirror.

## 1. What the flow document actually specifies

It is a **lane ownership diagram** ("setiap lajur ialah siapa yang buat langkah itu") plus an authority table, not a technical design:

1. **One red loop.** Any step that fails sends the ticket back to the *ticket owner* — the assigned Unijaya staff member — who chooses **Propose a repair** (the AI reads the rejection reason and produces a new fix) or **Handle manually**. A new fix re-enters the approval path; it is never auto-accepted.
2. **Early filters.** A new-scope ticket needs an approved scope CR before work; a fix touching security code is held until **two people** release it; a project whose setup is incomplete gets **no AI fix**.
3. **Authority matrix** across 7 principals (Client User, Client Admin, Helpdesk, Developer, Tech Lead, PM, Admin) and 9 actions. Two invariants stated in prose: staff must be **project members**, and **nobody may approve their own work**.
4. **CR rule**: a change request is required when `ticket risk ≥ client rule`, default `Medium`; matrix of risk tier × client rule (`Never` / `Low` / `Medium` / `High`), configured at **Clients → client → Service rules**, and the risk tier itself set at **Triage → Override → Risk tier → Save & pin**.
5. Footnote: stage names follow D-371; the return-to-owner behaviour follows D-242, D-252, D-340, D-269.

Item 4 is **one decision out of date** — see §7. That is the single most important finding in this brief.

## 2. The system as built

Laravel **13.8** modular monolith, PHP 8.3+, **Inertia 2 + Vue 3.5**, Vite 8, MySQL 8, `spatie/laravel-permission` 8, Passport + Sanctum, `laravel/mcp` (a developer-facing MCP surface), `anthropic-ai/sdk`.

Measured on the snapshot: **52** domain areas under `app/Domain/`, **93** models, **206** migrations, **394** numbered decisions in `docs/DECISIONS.md`, **5,567** test declarations.

Shape:
- `app/Domain/<Area>/` holds single-purpose, `final readonly` action classes with constructor-injected collaborators (`CreateTicket`, `ProposeRepair`, `ReviewChangeRequest`, `AdvanceAgentRun`, `OpenMergeRequestForFix`, `TakeOverFromAgent`). Domain code owns the rules; controllers are thin.
- Authorization is split: **module.action permissions** (`ModuleKey` × `PermissionAction`, e.g. `HDM.update`) granted to roles in `RolePermissionSeeder`; **policies** add tenant, project-membership and separation-of-duties checks on top (`RepairProposalPolicy`, `ChangeRequestPolicy`, `AgentRunHoldPolicy`).
- Tenancy: `Client` is the tenant; `System`/project is the unit of membership. Internal roles are cross-tenant unless the role is "assigned-only" (`ProjectMembershipScope`); security checks deliberately re-read with `withoutGlobalScopes()` so a visibility hatch cannot pass for membership.
- Two state machines, both explicit-transition maps: **ticket status** (fixed 7-value vocabulary) and **change request status** (7 values). On top of the ticket vocabulary the product supports **per-client editable workflows** (D-221), so `ClientCheckState` and `ResolutionPaths` read *flags* (`pauses_sla`, `is_resolution`) instead of assuming a status key.
- An **agent run** walks 10 ordered steps: triage → pre-scan → screen → scope → route → investigate → propose → workspace → prepare → publish (`AgentRunStep`), each step recorded with evidence on `agent_run_steps`.

## 3. Domain map (52 areas, grouped)

| Cluster | Areas |
|---|---|
| Intake & triage | `Tickets`, `Screening`, `Assignment`, `Sla`, `Portal`, `Feedback`, `Channel`/`WhatsApp`, `Ingest` |
| Repair & delivery | `Repair`, `Agent`, `AI`, `Changes`, `Pipeline`, `Git`, `Ci`, `Deploy`, `Release`, `Sandbox`, `Database` |
| Client & project | `Clients`, `Projects`, `Systems`, `Onboarding`, `Workflow`, `Access`, `Auth`, `Profile`, `DataAccess` |
| Knowledge & insight | `Knowledge`, `KnowledgeGraph`, `Analyzer`, `Architecture`, `Impact`, `Search`, `Reporting`, `Dashboard`, `Errors`, `Alerts` |
| Governance | `Audit`, `OutOfScope`, `ClientCheck`, `Documents`, `Notifications`, `Ops`, `Migration`, `Replication`, `Snapshots`, `Events` |

## 4. Ticket lifecycle as implemented

`TicketStatus`: `received → triaged → assigned → in_progress → (waiting_on_client) → resolved → closed`, with `resolved → in_progress` as reopen and `waiting_on_client` able to resolve or return. `Resolved` closes itself in the same step (D-416); every action sits under its next step (D-417/D-418), and the stage names shown to users are D-371's plain words (Received / Reviewing / Quick Check / Fixing / Approval / Final Check / Done).

`RiskTier`: `low` (AI may execute most steps before final approval), `medium` (AI prepares, an engineer approves), `high` (AI assists, two approvals, `requiredApprovals()` = 2). `rank()`/`atLeast()` exist precisely so "at or above the client's threshold" is a comparison, not a match table. Default tier comes from `TicketCategory`.

The client check (D-269) is a *workflow flag*, not a status: the check state is any state with `pauses_sla` that can reach a resolution, the client answers **It works** / **Not yet** (`ClientAnswerCard`), and "Not yet" opens a rework round that puts the ticket back in the team's lane.

## 5. The repair loop mapped to code

| Step in the doc | Implementation |
|---|---|
| Propose a repair (AI reads why it was rejected) | `Domain/Repair/ProposeRepair`, driven by `AdvanceAgentRun`; rejection reason is carried as context (`RejectionNext`, D-242) |
| Handle manually | `Domain/Agent/TakeOverFromAgent`, `TakeOverButton.vue` |
| AI fix must pass gates | `RepairGate` + `RepairAction` — production mutations (`apply_to_production`, `deploy_to_production`, `modify_production_data`, `run_destructive_script`) are **never** AI-permitted at any tier (ADR-0005) |
| Approve / reject fix | `RepairProposalPolicy::approve` — module `HDM.update` + tenant + project reach + **proposer ≠ approver**; High needs 2 approvals (`ApprovalChain`) |
| Security code held until 2 release | `ApplyKivBGate` (before publish) and the KIV-A detectors inside `AdvanceAgentRun` (before code is read) raise `AgentRunHold`; `AgentRunHoldPolicy::release` refuses if the same user already released another hold on that run — **two distinct humans**, internal only; `AGP.update` is withheld from Engineer/Junior and from every client role |
| New-scope ticket waits for an approved CR | `ChangeRequestRequirement` → `OpenMergeRequestForFix` refuses to publish |
| Project setup incomplete → no AI fix | `Domain/Onboarding/ProjectSetupIncomplete`, surfaced as `setup_incomplete` on the run's route step |
| Verify the fix on the dev site | `RecordVerification` / `VerifyFixPanel`, `VerificationVerdict` (verified / still_broken), then the client check if the project asks |
| Merge or close the MR | **Not a SupportOS action.** A human merges in GitLab/GitHub; `git:sync-merge-requests` (scheduled) records `mr_state`, and `FixMerged` then freezes scope decisions (D-319) |

## 6. Authorization, checked against the doc's matrix

The matrix survives translation to code better than expected, because the roles are identical (`Role` enum: SuperAdmin, UnijayaAdmin, Director, PM, SystemAnalyst, TechLead, SeniorDeveloper, Engineer, JuniorDeveloper, DevOps, Helpdesk, ClientAdmin, ClientUser) and the grants are explicit in `RolePermissionSeeder`:

- **Submit** = `HDM.create` → Helpdesk, PM, TechLead, SeniorDeveloper, ClientAdmin, ClientUser, Admin. Engineer/Junior/SystemAnalyst have only `HDM.view`+`update`, so they cannot raise tickets — **matches** the doc's `·` for Developer.
- **Triage / override / answer** = `HDM.update` → all internal roles except Engineer-grade *are* included (they do hold `HDM.update`), client roles are **not** — **matches**.
- **Propose / approve a fix** = `HDM.update` + project reach; ClientAdmin has no `HDM.update` (only `view`+`create` + CRM manage) — **matches** `·` for Client Admin.
- **Raise CR / approve CR** = `CRM.view|create|update` vs `CRM.manage` (`$crmRaise` / `$crmApprove`); ClientAdmin and PM carry `$crmApprove`, TechLead/SeniorDeveloper only `$crmRaise`, Helpdesk none — **matches** the table (Tech Lead raises but may not approve).
- **Merge / close MR** — the doc's `Developer ✓ · Tech Lead ✓ · PM · · Admin ·` is **not** a SupportOS permission at all: merge authority lives in the GitLab project's member roles, and SupportOS merely observes the result. Read literally as SupportOS authority the row is wrong (Director/UnijayaAdmin/PM hold `DEV.*`, which would let them advance a pipeline run).
- **Staff must be project members** — enforced structurally (`ProjectMembershipScope` + explicit membership checks in `RepairProposalPolicy` and `AgentRunHoldPolicy`), and "nobody approves their own work" is enforced in four places (`RepairReviewException`, `ChangeRequestPolicy`, `IllegalChangeTransitionException`, `AgentRunHoldPolicy`).

## 7. Findings

The full register — twelve conflicts, each with the statement, the ruling code, the evidence and the fix, plus a list of statements the code confirms — is in `00-brief/conflicts/` (start at `00-index.md`). Summary below.

**F1 — the CR rule in the doc was retired by D-407 (2026-11-26), one day after the doc's 25 Nov review.** `ChangeRequestRequirement` states it plainly: "a change request is a person's decision on the ticket (`change_request_decision`), never a risk threshold… `clients.change_request_required_from` is no longer read." `Store/UpdateClientRequest` no longer accept the field, `form.spec.js` asserts it is absent from the payload, and `Migration 2026_11_26_000005` keeps the column only to avoid a destructive migration. The replacement is: the AI *suspects* new scope from the client's **New-scope ticket types** (default enhancement + change request), the run stops and asks "Is this a new requirement?", and a person answers `needed` / `not_needed`. Risk still decides **how many approvals** a fix needs.

Consequence: three of the document's artefacts are stale — the risk × client-rule matrix, the "Clients → Service rules" screen, and the "asas: Medium" default. Everything else in the document still holds.

**F2 — the client screen is `Clients → Rules` with a `NewScopeTypes` panel, not "Service rules".** `resources/js/Components/Clients/{ClientRules,NewScopeTypes}.vue`; no component anywhere renders a "Require a change request from" control.

**F3 — "Merge atau tutup MR" is out of SupportOS's authority model.** It belongs to GitLab member roles; SupportOS's `DEV.*` permissions govern *pipeline runs*, not merges. The doc's matrix should say so, or the product should grow an explicit merge-decision action — owner's call.

**F4 — the doc omits four mechanisms that change who may act**: legitimacy screening (`Screening`, `ScreeningVerdict`), the AI monthly budget hold (`AgentHoldKind::Budget`, D-261), the client-admin hold (D-331, `isHeld()` blocks every staff edit), and reuse of an already-approved fix (`ReuseApprovedFix`, blocked for its own author). A reader of the doc alone would under-estimate the number of places a ticket can stop.

**F5 — resolved this round.** The earlier draft of this brief analysed the GitHub mirror at `a322f66` because the token could not read GitLab. GitLab `main` is now confirmed at `fb1dd7080`, and the mirror differs only in CI/docs/demo files — no `app/` file differs, and every path cited here exists on `main` with the same content.

**F6 — a branch in flight on GitLab claims decision numbers reserved for the GitHub line.** `gl/feat/delivery-steps-journey` (2026-12-09, 3 commits, 115 files) is *not* on `main` and records **D-419 and D-420**: D-419 adds Push / Verified Staging / Production to the journey stepper, D-420 routes database, data and API tickets to a developer by hand. TC-001 §2.4 reserves D-419–D-518 for the GitHub line and says a GitLab collision is renumbered on the merge branch — so whichever side lands D-419 second must renumber. It also changes the stepper this flow document describes, so the doc will be one stage list behind again if that branch merges.

## 8. Questions for the owner

1. Is the document the **target** (i.e. reinstate the client-level risk threshold, reversing D-407) or **stale documentation** to be rewritten to D-407? Everything else in this brief is a mapping either way, but the CR section cannot be served both ways.
2. The PAT now works for reads. Should this line keep using a personal PAT, or move to a **project access token / deploy key** so the credential belongs to the line rather than to a person and can be rotated without breaking the runner?
3. Does `supportos-gitlab` own the GitLab pipeline (`.gitlab-ci.yml`, `ci-templates@v0.4.0`, `SUPPORTOS_DEPLOY_*_S1`) as a delivery target, or only the merge-back repository? TC-001 froze those files on the GitHub line precisely so this line stays untouched.
4. `gl/feat/delivery-steps-journey` carries D-419/D-420 off `main` (F6): merge it first and renumber the GitHub line, or hold it? Deciding this before any card is written avoids a second renumbering pass.

## 9. How to verify this brief

```bash
cd C:/Users/Admin/work/supportos-gitlab          # local `main` = gl/main @ fb1dd7080
git log -1 --format='%h %s'                      # fb1dd7080
grep -n "no longer read" app/Domain/Changes/ChangeRequestRequirement.php app/Models/Client.php  # F1
grep -n "no longer accepted or read" app/Http/Requests/UpdateClientRequest.php                  # F1
ls resources/js/Components/Clients/                                                             # F2
grep -n "alreadyReleasedAnotherHold" -A12 app/Policies/AgentRunHoldPolicy.php                    # 2-person release
grep -n "Engineer->value" -A14 database/seeders/RolePermissionSeeder.php                         # matrix cells
grep -n "^### D-407" -A12 docs/DECISIONS.md                                                      # governing decision
git log --oneline gl/main..gl/feat/delivery-steps-journey                                        # F6
```

The working copy keeps a `gl/*` ref namespace fetched with a one-shot credential; the token is **not** in `.git/config`. A plain `git fetch origin` will prompt for credentials until a token is configured for this clone.
