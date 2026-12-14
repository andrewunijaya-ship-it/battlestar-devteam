# C-06 — "Merge or close the MR" is a GitLab role, not a SupportOS permission

**Severity: medium** · status: open — doc

## The statement

| Merge atau tutup MR | Client User · | Client Admin · | Helpdesk · | Developer ✓ | Tech Lead ✓ | PM · | Admin · |

## The rule

SupportOS never merges. A human merges in the host; a scheduled command records the outcome:

- `routes/console.php:168` — `Schedule::command('git:sync-merge-requests')`
- `app/Domain/Tickets/FixMerged.php` — reads `AgentRun::mr_state` or linked commits; after that "nobody re-decides what the work is" (D-319)
- `routes/agent.php:21`, `routes/repair.php:19` — "it never applies, merges or deploys anything (ADR-0005)"

SupportOS's nearest permission is `DEV.*` (DevelopmentPipeline), which governs pipeline **runs** — held by PM, Director, UnijayaAdmin (`all`), TechLead/SeniorDeveloper/DevOps (`$pipelineOps`).

## Evidence

Read as SupportOS authority the row contradicts itself twice: an Engineer has only `DEV.view` (cannot advance anything), while a PM has `DEV.*` (can) — the row says the opposite for both.

## Why it matters

The row is the one place in the document that silently changes systems. It is also the row a client is most likely to hear about ("who can merge into our code?"), and the answer is not "SupportOS says only developers" — it is "whoever holds Developer or Maintainer on the GitLab project".

## Resolution

Retitle the row "Merge or close the MR (in GitLab)" and state the GitLab role, or add the merge decision to SupportOS as an explicit action with its own permission — which would also make the "Admin ·" cell checkable.
