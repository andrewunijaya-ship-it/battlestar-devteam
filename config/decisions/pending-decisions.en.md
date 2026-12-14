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

## P2 - Old Hermes profile directory cannot be removed yet

`profiles/echo-prime` was created as a consistent copy (state.db snapshot, 14 sessions,
`integrity_check ok`, config/.env/auth, memories, skills, cron, plugins, workspace, new SOUL).
The old `profiles/battlestar-devteam` still exists: the running gateway process (1 process
serving both `default` and this profile) holds an open handle on its `logs/` directory, so both
`Rename-Item` and `mv` fail with *Access is denied* (ACLs are fine).

- (a) **Leave it frozen** (default taken): a `RETIRED-ECHO-PRIME.md` sits in it with the exact
  removal commands.
- (b) `hermes gateway restart`, then delete the directory, then `hermes gateway list` to confirm
  only `default` and `echo-prime` remain.
- Recommendation: (b) at the next planned gateway restart, not mid-session.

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

## P8 - Uncommitted work for 4 engagements sits on 1 branch

History is clean - 0 commits touch both `projects/mylrmp/` and `projects/uniorchestra/`
(42 mylrmp commits, 23 uniorchestra commits, checked pairwise). The **working tree** is not:
branch `TC-006/final-report-translations` (a mylrmp card branch) is checked out and carries
uncommitted work for 4 projects - mylrmp 17 modified + 46 untracked, uniorchestra 9 modified +
125 untracked, supportos 10, supportos-gitlab 1.

- (a) **Leave it** (default taken): nothing is lost, but the next [Git] run on this branch would
  sweep another engagement's artefacts into a mylrmp commit - the exact cross-project scope
  creep the team rules forbid.
- (b) Split before the next commit: mylrmp changes committed on this card branch, uniorchestra on
  its own branch, supportos and supportos-gitlab on theirs, each with its own message.
- Recommendation: (b). It is [Git] plus [Leader] work, not a builder edit, so it is written here
  rather than done in this pass.
