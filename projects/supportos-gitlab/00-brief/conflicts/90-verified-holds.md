# Statements the code confirms

Checked against `fb1dd7080` so the register above is read as a diff, not a verdict on the whole document. Each row was verified in the tree, not inferred.

| Document statement | What confirms it |
|---|---|
| "Hantar tiket": Client User ✓, Client Admin ✓, Helpdesk ✓, Developer ·, Tech Lead ✓, PM ✓, Admin ✓ | `TicketPolicy::create` = `HDM.create`; Engineer/Junior/SystemAnalyst hold only `HDM.view`+`update` (`RolePermissionSeeder.php:288,343,307`) |
| "Tapis tiket baru": Client Admin only | `TicketPolicy::screen` (`:176`) — non-internal, `client_admin`, ticket's own client |
| "Triage, Override, hantar jawapan": Client User ·, Client Admin · | client roles hold `HDM.view/create` but not `HDM.update` |
| "Propose a repair, lulus atau tolak fix": Client Admin · | `RepairProposalPolicy::canReview` needs `HDM.update`, which Client Admin lacks |
| "Lulus atau tolak CR": Tech Lead ·, Client Admin ✓, PM ✓ | `$crmRaise` (TechLead, SeniorDev) vs `$crmApprove` (ClientAdmin, PM) — `RolePermissionSeeder.php:169-174` |
| "Cuba fix: It works / Not yet": Client User ✓, Client Admin ✓ | `TicketPolicy::answerClientCheck` — non-internal, the ticket's own client; `ClientAnswerCard.vue` |
| Propose a repair / Handle manually | `Domain/Repair/ProposeRepair`, `Domain/Agent/TakeOverFromAgent`, `FixChoiceCard.vue`, `TakeOverButton.vue` |
| "Fix baru tetap perlu diluluskan" | `Domain/Repair/ApproveChosenParts`, `ApprovalChain` — publish refuses without the tier's approvals |
| "tiket skop baru perlu CR skop diluluskan dulu" | `ChangeRequestRequirement` → `OpenMergeRequestForFix` refuses to publish (the *trigger* is C-01; the gate itself stands) |
| "fix yang sentuh kod keselamatan ditahan" | `ApplyKivBGate` raises `AgentRunHold` on protected paths before publish (the *count* of releasers is C-05) |
| "projek yang setup belum lengkap tiada fix AI" | `Domain/Onboarding/ProjectSetupIncomplete`, `setup_incomplete` on the run's route step |
| "Override → Risk tier → Save & pin" | `TriagePanel.vue:70-125` — literal "Save &amp; pin"; `ManualTriageForm` pins labels via `triage_locked` |
| Risk tier default Medium | `TicketCategory.php:44` maps bug/enhancement/access/performance to `RiskTier::Medium` |
| "Status tiket" as a concept | `TicketStatus` (7 states, explicit transitions) + per-client workflows (D-221) |
| Stage names exist and are plain words | D-371 (`docs/DECISIONS.md:8372`) — citation precision is C-10 |
| Verify a fix (developer side) | `RecordVerification`, `VerificationVerdict`, `VerifyFixPanel.vue` |
| "tiada siapa boleh lulus kerja sendiri" | true for **approval**: `RepairProposalPolicy::approve`, `IllegalChangeTransitionException:27` (scope is C-07) |

## Not assessed

- SLA mechanics, screening verdicts, first-level AI drafts, knowledge base, deployment and database-change governance — outside this document's scope.
- Anything on a branch: only `main` was read (C-11 is the one branch-level finding, and it was read from the log, not from the code).
