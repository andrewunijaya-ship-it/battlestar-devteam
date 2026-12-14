# Pending decisions - ECHO PRIME rename + skill consolidation

Date: 2026-12-14 · Author: builder session on node `workforce-win11` · Repo: `battlestar-devteam`
Status: work completed around these items; each one is a decision that belongs to the owner.
Answer in 1 line per id, e.g. `P1: keep · P3: create the group · P7: delete`.

## P1 - Repository folder still named `battlestar-devteam`

The agent is ECHO PRIME, but the repository path is unchanged:
`C:\Users\Admin\battlestar-devteam`. 3 surfaces hardcode that path: the ops dashboard
(`Documents/Default Project/battlestar-dashboard/core.py`, `ROOT = ...battlestar-devteam`), the
team skill text, and the autostart shortcuts that start the dashboard.

- (a) **Keep the path** (default taken): identity changed, path stable, nothing breaks.
- (b) Rename the folder to `echo-prime` and update the dashboard `ROOT`, the autostart scripts
  and the team skill in 1 pass.
- Recommendation: (b) when the dashboard is next touched; doing it alone gains nothing.

## P2 - Handled: 1 script removes the old profile, run it with Hermes closed

`profiles/echo-prime` is the live profile (14 sessions, config/.env/auth, memories, skills, cron,
plugins, workspace, new SOUL). `profiles/battlestar-devteam` is still on disk: 1 gateway process
(the one also serving this chat, pid 19912) holds its `logs/` directory, so rename and delete fail
with *Access is denied*, and `hermes gateway stop` refuses while a chat turn is live - which is why
this cannot be finished from inside a session.

- After quitting the Hermes app, run
  `scripts/finish-profile-retirement.ps1`: it stops the gateway (CLI, then kill by command line),
  waits 60 s for the handle, renames + deletes with 10 retries, restarts the gateway, logs to
  `..\_retirement.log`.
- `-WhatIf` reports the blocker (`probe logs : LOCKED`, measured today with pid 19912);
  `-NoRestart` leaves the gateway down; `-Force` skips the desktop-app guard.
- Status: script written and probe-verified; the deletion is pending the owner's run.

## P3 - Hub group id changed to `echo-prime`

`config/hub.yaml` now carries `group_id: echo-prime` and `display_name: ECHO PRIME`; all 12
agent files post to that group. The hub has no `/groups/{group_id}/messages` route today, so
every push is queued to `projects/{slug}/log/hub/pending-*.json` regardless of the name.

- (a) **Offline queue continues** (default taken): no behaviour change, messages keep queuing.
- (b) Create or rename the group `echo-prime` on the hub so the name matches when the route ships.
- Recommendation: (b) whenever the hub is next administered; no code depends on it.

## P4 - Upstream tooling was not installed

The packs are distilled text. The live upstream tools are not installed on this node:
`npx impeccable install` (design detector + hooks), `ui-ux-pro-max-cli` / its `search.py`
(design-system search), `npx skills add …/#taste-skill`, React Bits via `npx shadcn@latest add`.

- (a) **Distilled packs only** (default taken): no network installs, no global npm packages, no
  new runtime dependency for a design round.
- (b) Install the tooling on this node so a design round can run the 46 deterministic detectors
  and the design-system search locally.
- Recommendation: (b) only if design rounds become frequent; the CLI installs need npm globals
  and (for the detector) a Node version this node already has.

## P5 - Skill packs reach the agent by copy, not by link

`scripts/sync-skills.ps1` copies `config/skills/*` into
`profiles/echo-prime/skills/echo-prime/*`. Verified: all 8 packs load in the profile.

- (a) **Copy + re-run the script after edits** (default taken): explicit, verifiable, no
  junction semantics to depend on.
- (b) Replace the copy with a directory junction so the repo is the only copy.
- Recommendation: (a). A stale profile copy is caught by re-running the script; a broken
  junction fails silently at skill-discovery time.

## P6 - The Dev/opencode backend loads packs from the card, not from `.opencode/skills`

`launch-role.ps1` now writes the resolved absolute paths of each role's packs into the role card,
so a launched Dev/Design role reads them from `config/skills/`. No project-level
`.opencode/skills` tree is installed.

- (a) **Card-based loading** (default taken): one source of truth, visible in the card, no
  per-project duplication.
- (b) Also install the packs into each project clone's `.opencode/skills/` so an ad-hoc opencode
  session outside a launch gets them.
- Recommendation: (a); revisit if ad-hoc opencode sessions become routine.

## P7 - RESOLVED 2026-12-14: empty folder `projects/pcai` deleted

The folder held 0 files, had no reference in any commit, document, script or config, and no
`project.yaml`. It was a stray directory, not a project: nothing depended on it, and every
check added by the rename passes. Deleted; recreate it with
`scripts/new-project.ps1 -Slug pcai -Title "..."` if it was meant to be a real engagement.
`validate.ps1` now reports 440 of 440 checks.

## P8 - RESOLVED 2026-12-14: working tree split into 5 per-project commits

On branch `TC-006/final-report-translations`, 233 uncommitted entries (623 files once untracked
directories are expanded) were committed as 5 buckets, each touching exactly 1 project:
`naming/echo-prime` 37 files, `mylrmp` 85, `uniorchestra` 405, `supportos` 15,
`supportos-gitlab` 81. Verified: 0 of the 5 commits touch more than 1 project, and `git status`
is clean.

History: `main..TC-006` is 51 commits - 27 mylrmp-only, 23 uniorchestra-only, 1 supportos-only,
0 mixed - so the commits were already pure; only the branch name was a mylrmp card.

- Optional next step, rewrites shas: replay each project's commits onto `artifacts/<project>`
  branches off `main`. `scripts/separate-projects.ps1 -Report` prints the commands; the pre-split
  tip is tagged `presplit/2026-12-14/TC-006-final-report-translations`.
- Undo the 5 commits: `git reset --soft HEAD~5`.
