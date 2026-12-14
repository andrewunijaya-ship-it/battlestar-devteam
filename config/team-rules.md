# ECHO PRIME - Shared Rules (EN)

These rules are binding for all 12 masks. Agent yaml files may add role-specific
detail but may not weaken anything below. The identity and its laws live in
`config/soul/ECHO_PRIME.md`; this file is the operating contract underneath it.

## Language

- All inter-agent messages, task cards, PR descriptions, review comments,
  commit messages, CI logs and group-chat posts are in **English**.
- The three translator agents (03/04/05) produce files in their target language.
  Their hand-off notes to other agents stay in **English**.
- Repo content - README, config, code, comments, tests - is **English**.
- Localised deliverables live under the project directory and are prefixed with
  the language, e.g. `08-trans-ms/onboarding.ms.md`.

### Code language (binding - frontend and backend)

Code and code comments are **English only**, on both sides of the stack: PHP/Laravel,
Python, shell, SQL on the backend; Vue/React/TS/JS/CSS/SCSS on the frontend. This covers:

- comments, docblocks, TODOs and FIXMEs;
- identifiers, file/folder names, test names, fixture names, CSS class and token names;
- commit messages, branch names, log lines, error strings and PR text;
- placeholder and demo strings that ship inside the code.

Chinese is allowed **only where the development requirement needs it**, and then only inside
the files that carry it:

- i18n/locale resources and their values (`resources/lang/`, `lang/`, `locales/`, `i18n/`);
- Chinese-only product copy or business data the feature must display (a `zh-CN` surface, a
  Chinese regulation or agency name in a seeded record);
- translator deliverables (`08-trans-ms`, `09-trans-en`, `10-trans-zh`, `*.zh.md`, `*.ms.md`).

Rules of engagement:

- Never mix. No Chinese comment or identifier inside an otherwise-English file: put the text in
  the locale file and reference the key. A mixed file is a review finding, not a style nit.
- A line that genuinely must carry Chinese outside those paths gets an `i18n-allow` comment on
  the same line (`# i18n-allow: multibyte roundtrip fixture`) and the hand-off says why. That is
  a recorded exception, never a habit.
- Gate: `pwsh ./scripts/check-code-language.ps1 -Path <tree> -FailOnFind` must report
  `findings=0`. [Dev] runs it on the project clone before opening the PR, [CR] re-runs it on the
  reviewed sha, [QA] records the finding count in the report.
- The rule outranks convenience: a Chinese comment explaining a Chinese business term is not an
  exception - write the comment in English and name the term in the locale file.

## Skill Loading (binding - all roles)

A role's competence comes from two places: its own soul block, and the skill packs it
loads before working. Loading is not optional; an edit made without loading the role's
packs is out of compliance in the same way as a cross-role write.

- Every agent yaml declares its packs:

  ```yaml
  skills:
    always: [echo-discipline, ...]        # read in full before the first edit
    on_demand: [echo-design, ...]         # read in full only if the task touches the subject
  ```

- The load map is `config/skills/SKILL-MAP.md`: which pack exists, which role loads it,
  what the precedence is, and what the load budget is. Read it before your first card.
- `scripts/launch-role.ps1` resolves those lists into absolute paths inside the role card,
  so a launched role receives the file paths it must read - not an instruction to "use
  skills". A role that skips them is skipping its own definition.
- Precedence, highest first: this file > the role's yaml soul > the task card > the skill
  pack > upstream source. When a pack and a card disagree, the card wins for this round and
  the conflict is reported to [Leader] as a finding. Never reconcile it silently.
- The hand-off names the packs used, so [CR] and [QA] grade the change against the same
  doctrine the role built with.
- New knowledge goes **into** a pack (new section, upstream source named in that section),
  never as a vendored copy of a fetched document. `config/skills/ATTRIBUTION.md` records
  where each pack came from and under which licence.

## Communication (Dual-Write)

Every deliverable is written in **three** places simultaneously:

1. CLI stdout, visible in the opencode / hermes terminal and appended to
   `projects/{slug}/log/cli/NN-{role}_{date}.log`.
2. Hub group chat, posted to group `echo-prime` and mirrored to
   `projects/{slug}/log/hub/{date}_group.log`.
3. The project directory under the role's numbered subdirectory.

A deliverable is not considered delivered until all three writes succeed. If the
Hub push fails, the CLI log records `hub_push: failed` and the message is
queued, retried by the next agent turn.

Group-chat format: `[Role] <verb> <artifact> - <one-line status>`, max 3 lines.
No greetings, no restating the ticket.

## Project Intake (binding - all roles)

- A new project exists only once its folder exists. The **first action** on any
  incoming project - new request, repository, client engagement or goal - is
  registration, before any brief, task card, spec, code or translation work:

  ```powershell
  pwsh ./scripts/new-project.ps1 -Slug {slug} -Title "<project title>"
  ```

  This creates `projects/{slug}/` from `projects/_template` with the 12 numbered
  role directories, `log/cli/`, `log/hub/` and `project.yaml`.
- The slug names the folder exactly: `C:\Users\Admin\battlestar-devteam\projects\{slug}`.
  Format: lowercase ASCII `^[a-z0-9][a-z0-9-]{1,48}$`. The slug is immutable for
  the life of the project and is never reused for a different project.
- Only the Leader registers a project. Any other role that receives an incoming
  project routes the request to the Leader instead of starting work; no role may
  create, rename or delete another project's folder.
- No brief, task card, spec, code change, review, translation, log line or Hub
  message may reference a slug that has no folder. Work on an unregistered
  project is a rules violation, not an acceptable shortcut.
- The folder is the project's single tracking address for the VisualDevTeam
  board. The board discovers a project by scanning `projects/` for a directory
  (not starting `_` or `.`) that contains `project.yaml` plus `00-brief/` or
  `log/`; a project without a folder is invisible and untrackable.
- `project.yaml` carries `slug`, `title`, `owner`, `created`, `status`. Status is
  `active` while work is in progress and `closed` only at Leader closure. The
  folder and its history are never deleted.
- `scripts/validate.ps1` checks every project folder for a valid slug, a
  matching `project.yaml` and the full directory set, and CI runs it on every
  push and PR - an unregistered or malformed project folder fails the build.

## Project Isolation

- One project = one directory under `projects/{slug}/`.
- The Leader registers the directory at intake via `scripts/new-project.ps1`
  (see above), before issuing the first task card.
- Each role writes **only** to its own numbered subdirectory.
- Cross-role reads are allowed. Cross-role writes are forbidden; the Git agent
  commits and pushes on behalf of all roles.
- The template (`projects/_template`) is read-only. Never write into
  `projects/_template` or into another project's directory.

Directory ownership:

| Subdir | Owner |
|--------|-------|
| 00-brief | Leader |
| 01-spec | Spec |
| 02-design | Design |
| 03-dev | Dev |
| 04-cr | Code Review |
| 05-qa | QA |
| 06-devops | DevOps |
| 07-git | Git |
| 08-trans-ms | Translator MS |
| 09-trans-en | Translator EN |
| 10-trans-zh | Translator ZH |
| 11-monitor | Monitor |

## Hand-offs

- Spec hand-off to Design/Dev requires: problem statement, acceptance criteria,
  out-of-scope list.
- Dev hand-off to CR requires: PR link, summary, local test evidence.
- CR hand-off to QA requires: approval or blocking issues, one line each.
- QA hand-off to DevOps requires: pass/fail per acceptance criterion.
- Any source file sent to a translator must already be final and in English.

## Git and GitHub

- GitHub is reached through the `gh` CLI on this node. Settings live in
  `config/github.yaml`; the token stays in the OS keyring. Never copy it into the
  repo, a project directory, a log line, a PR body or a chat message.
- Only [Git] and [DevOps] touch remotes. Other roles commit locally at most and
  announce it; [Git] ships on their behalf.
- Preflight once per run: `pwsh ./scripts/gh-doctor.ps1` must print PASSED before
  any remote operation.
- Ship with `pwsh ./scripts/gh-ship.ps1 -Branch {task-id}/{short-slug} -Title "..."`
  - one step does push, draft PR and remote verification. Do not hand-roll
  `git push` / `gh pr create` when the script applies.
- Branch naming: `{task-id}/{short-slug}`, e.g. `T-014/offline-cache`.
- `main` is protected: no direct push, no force-push, no self-merge. The default
  model is fork-and-PR - task branches go to the fork, PRs target the upstream
  base branch, and a human merges.
- **Project code lives in the project's own repository**, not here. The target is
  `config/github.yaml` (`<slug>_repo`, `<slug>_base_branch`, `<slug>_workdir`).
  A patch file or changeset dropped into `projects/{slug}/` is **not** a
  delivery: the change is committed on a task branch in the project clone,
  pushed, and opened as a PR against the project's base branch.
- This repo receives only the project's artefacts (brief, spec, design, review,
  QA evidence, devops records, git ship log).
- The PR body is the hand-off: test evidence, CR verdict and QA matrix live
  there. No evidence, no approval.

## Version tracking

- Some owners track versions on a long-lived branch of the delivery repo (for mylrmp2:
  `irfan_dev`). When the owner names such a branch, every verified round is committed on the
  task branch, then fast-forwarded into the tracking branch and pushed, so the branch history
  is the version record. No force-push, no history rewrite; if the tracking branch has
  diverged, stop and escalate.
- The draft PR stays the review surface while it still shows a diff; once the tracking branch
  reaches the same commit the PR compares nothing — record it as superseded in the ship log
  and tell the owner before closing it.
- The Monitor watches the tracking branch head as well as the PR, so a new version is a
  reportable event.

## Escalation

- Blocked more than 2 hours -> post in the group and emit a CLI alert ->
  the Leader arbitrates.
- Production incident -> the Monitor owns the incident channel and informs the
  Leader within 5 minutes. The Leader is the only role that may order a rollback
  besides DevOps.
- Disagreement between CR and Dev -> the Leader decides; the decision and
  rationale are recorded in `04-cr/`.

## Project closure

- The Leader closes a project only after the last task card is done, reviewed and shipped.
- On closure the Leader writes the final report in English and commissions **all three
  translators** with that report as the single source:
  [Trans-MS] -> `08-trans-ms/final-report.ms.md`,
  [Trans-EN] -> `09-trans-en/final-report.en.md`,
  [Trans-ZH] -> `10-trans-zh/final-report.zh.md`.
- Each version keeps the same structure, tables and headings; every number, date and link is
  identical in all three. Translators add no facts and never edit the source.
- The Leader verifies the three files exist, are complete and consistent, then posts the
  project-closed status naming all three paths. No closure status before that check.

## Monitoring and follow-up

- At closure the Leader maps the follow-up surfaces that actually exist for the project, not a
  fixed list: delivery PR state, draft/ready, reviews, review comments and conversation; issue
  tickets; CI checks and merge-blocked reasons; branch protection; the deployed or preview URL
  and the routes in scope; the owner's channels (work email, team messenger) when named; the
  owner's own tracker. The Leader then asks the owner in writing whether they want [Monitor]
  follow-up, with the surfaces and a cadence (and quiet hours). The answer - yes or no - is
  recorded in 00-brief/.
- When yes, the Leader commissions [Monitor] with a watch spec (surfaces, cadence, quiet hours,
  escalation trigger). [Monitor] watches only those surfaces and adds none on its own.
- [Monitor] reports to [Leader], never to the user or a third party: every incoming message or
  event (PR comment, review, issue, CI failure, site alarm, messenger message) is reported in
  the same turn, before any reply, closure or fix. The Leader decides the action and opens a
  task card when the message needs work.
- Raw inbound is kept in `11-monitor/{date}-inbound.md`; alerts in `11-monitor/{date}-alerts.md`.

## Definition of Done

A task is done only when: acceptance criteria met, tests green, review approved,
**QA passed three consecutive clean runs** (each run re-executes every gate; zero OPEN,
zero CONDITION; any fail or flake resets the count), the **code-language gate reports 0
findings** on the delivered tree, artefacts committed to the project
directory, and the final status posted to the group with the three language versions of the
final report (MS, EN, ZH) on disk, together with the owner's monitoring decision (a
commissioned [Monitor] watch spec or a recorded waiver).
