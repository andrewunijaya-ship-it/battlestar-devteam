# Watch spec - mylrmp delivery branch ([Monitor])

Issued by [Leader] on 2026-12-08 under `handover_monitoring`; **rev 3 retargets the
watch to `andrew_dev` on owner instruction (2026-12-09)**. Decision records:
`00-brief/D7-handover-monitoring.md`, `00-brief/D8-version-tracking-irfan-dev.md`,
`00-brief/D9-watch-andrew-dev.md`.

**Rev 3 - 2026-12-09**: the delivery line moved from `irfan_dev` to **`andrew_dev`**.
`irfan_dev` was rewound to its pre-revamp tip `64c153fa` on the owner's instruction
(the revamp commits were copied to `andrew_dev` first; nothing was lost). The E14
"rewind" alert of 2026-12-09T11:03 is therefore **an accepted, owner-directed
action, not a breach** - the incident is closed under D9 and `irfan_dev` is no
longer a watched surface. PR #796 is terminal (`state=MERGED`, mergeCommit
`88b150a4`) and is no longer polled. Everything from rev 2 not replaced below
still applies.

## 1. Target

| Item | Value |
|---|---|
| Repo | `developer-unijaya/mylrmp2` (private) |
| Delivery branch (rev 3) | **`andrew_dev`** - every fixed version is a commit here |
| Branch URL | https://github.com/developer-unijaya/mylrmp2/tree/andrew_dev |
| Baseline (rev 3 opening frame) | `163e8b84a0d141da4c0ff5a4655d4290b735f475` (2026-12-08T09:22:31Z) |
| Retired surface | `irfan_dev` - restored to `64c153fa` on 2026-12-09; not watched |
| Retired surface | PR **#796** - MERGED, mergeCommit `88b150a4`; recorded once, not polled |
| Owner of the watch | [Leader] (`00-brief/`); [Monitor] writes only `11-monitor/` |
| Answering party | human project owner side |

## 2. Tool path and auth

- `gh` executable: `C:\Program Files\GitHub CLI\gh.exe`
  (bash form: `"/c/Program Files/GitHub CLI/gh.exe"`).
- Auth: OS keyring, account `andrewunijaya-ship-it`. Never print the token, never
  pass `--with-token`, never fall back to an env var. If `gh auth status` does not
  report that account logged in, that is an alert to [Leader] (auth-gap), not a
  silent skip.
- Read-only usage: `gh api` GET, `gh repo view`, `gh issue list`. **No** write
  calls of any kind, no `git push`, no branch edit, no PR edit. [Monitor] never
  acts on the repo.

## 3. Surfaces and the exact checks

Run all of these each tick; the whole tick is read-only.

### 3.1 Delivery branch `andrew_dev` - head and version commits

```bash
GH="/c/Program Files/GitHub CLI/gh.exe"
"$GH" api repos/developer-unijaya/mylrmp2/branches/andrew_dev \
  --jq '{sha:.commit.sha,date:.commit.commit.author.date,msg:.commit.commit.message}'
"$GH" api "repos/developer-unijaya/mylrmp2/commits?sha=andrew_dev&per_page=5" \
  --jq '[.[] | {sha: .sha[0:8], msg: (.commit.message | split("\n")[0])}]'
# descendant test against the last seen version
"$GH" api repos/developer-unijaya/mylrmp2/compare/<last-seen>...andrew_dev \
  --jq '{status:.status,ahead_by:.ahead_by,behind_by:.behind_by}'
```

Watch for:

- Head SHA changed and the last seen SHA is an **ancestor** -> a new version
  (E12). Report SHA, short subject, author date, number of commits since the last
  seen SHA. `proposed action: ack`.
- Head SHA not a descendant of the last seen SHA (`compare` returns `behind` or
  `diverged`, `ahead_by` does not advance) -> E14. Escalate as an unexplained
  history rewrite, name both SHAs and the compare result. Do **not** advance the
  ledger on this tick.
- Branch missing / API 404 -> E10 tooling alert; do not advance state.

### 3.2 `andrew_dev` - CI / checks on the head

```bash
"$GH" api repos/developer-unijaya/mylrmp2/commits/<head>/check-runs \
  --jq '{total:.total_count, failing:[.check_runs[] | select(.status=="completed" and (.conclusion != "success" and .conclusion != "neutral" and .conclusion != "skipped")) | {name:.name, conclusion:.conclusion}]}'
```

- Any failing completed check on the head -> E8, quote check name and conclusion.
- `total_count=0` -> state `none` in the tick line; not an alert (the repo has no
  CI configured at rev 3).

### 3.3 The rebuilt build directory (observation only)

The delivery commits carry `public/build` (`manifest.json` + `assets/`) because the
directory is intentionally tracked (`.gitignore:17-21`; deploy step 10). For a new
version commit only, check whether `public/build` appears in the commit's file list:

```bash
"$GH" api repos/developer-unijaya/mylrmp2/commits/<head> \
  --jq '[.files[].filename | select(startswith("public/build"))] | length'
```

- `0` on a new version commit -> one observation line (`source: andrew_dev/build`),
  `proposed action: escalate`. [Monitor] never judges the build, only names the
  absence.

### 3.4 Issues (conditional surface, unchanged)

```bash
"$GH" repo view developer-unijaya/mylrmp2 --json hasIssuesEnabled
```

- While `false`: skip `issue list`, record `issues: disabled` (expected, not an
  alert).
- When it flips to `true`: report the flip once (E9), then every open issue and
  every issue assigned to `andrewunijaya-ship-it`, adding numbers to the state.

### 3.5 Not watched (explicitly out of scope)

- `irfan_dev` - restored to its pre-revamp tip; not a delivery surface any more.
  A change there is **not** an alert (observe and mention only if the user-visible
  app depends on it).
- PR #796 - terminal (MERGED/`88b150a4`); not polled.
- Task branches (`TC-001-003/gui-revamp`, `fix/*`) - used only to resolve an SHA
  when reporting.
- No deploy/preview URL, no email, no WhatsApp/Telegram/Slack/Teams, no owner
  tracker, no other repository, no other PR.

## 4. Cadence and quiet hours

**Rev 3.1 - 2026-12-09 (owner instruction):** the watch runs **every 12 hours**,
not hourly. The quiet-hours table is superseded - an interval fires at all hours
and the old 18:00-09:00 / weekend silence no longer applies.

| Behaviour | Value |
|---|---|
| Interval | every 12 hours (`every 720m`), timezone `Asia/Kuala_Lumpur` |
| Jobs | `4a684a1e9695` (role tick), `e191f5f1ed7a` (change detector `mylrmp-watch.py`) |
| Next run | shown in `cronjob_manage list`; the 12-hour clock restarts when the interval is set |

- A detector snapshot that has not changed suppresses the agent run silently; only
  a real delta wakes the agent and produces a report line.
- A tick that cannot run (gh missing, auth expired, network) is one alert with
  `channel=cron`; the state file is **not** advanced.
- To return to hourly polling, set both jobs' schedule back to `0 9-18 * * 1-5`
  and restore the quiet-hours table.

## 5. Escalation triggers -> [Leader]

| # | Trigger | Action |
|---|---|---|
| E8 | Failing completed check on `andrew_dev` head | escalate, quote check name and conclusion |
| E9 | `hasIssuesEnabled` flipped to true | report once, then watch issues |
| E10 | gh/auth/network failure at tick time | report `channel=cron`, `proposed action: escalate`; do not advance state |
| E11 | Anything outside the mapped surfaces that looks material | report as observation; no scope growth |
| E12 | New version on `andrew_dev` (head descendant of last seen SHA) | report SHA, subject, date, delta; `proposed action: ack` |
| E14 | `andrew_dev` history rewritten (head not a descendant of last seen SHA) | escalate at once; do not advance `seenAndrewDevShas` |
| E15 | New version commit without `public/build` paths | one observation, `proposed action: escalate` |

Retired: E1-E7 and E13 (they described PR #796 and the `irfan_dev` superseded
rule). The `proposed action:` vocabulary is unchanged: `none|ack|fix|escalate`.

## 6. Report format (binding)

```
[Monitor] -> [Leader] {time} {channel} {source} {summary} - proposed action: none|ack|fix|escalate.
```

- `time` - ISO-8601 with offset, e.g. `2026-12-09T12:00:07+08:00`.
- `channel` - `cron` (scheduled tick) or `hub`.
- `source` - `andrew_dev`, `andrew_dev/checks`, `andrew_dev/build`, `issues`,
  `repo/config`, `tooling`.
- `summary` - facts only: what changed, old -> new, SHA, subject, date. No
  speculation, no root cause.
- Dual-write every line: CLI (`projects/mylrmp/log/cli/12-monitor_{date}.log`),
  hub group `battlestar-devteam`, and the artifact files below. A line is not
  delivered until all three succeed; a hub 404 queues and is retried next turn.

## 7. Files [Monitor] owns

| Path | Content |
|---|---|
| `projects/mylrmp/11-monitor/{date}-inbound.md` | raw items: time, source, SHA, subject, link |
| `projects/mylrmp/11-monitor/{date}-alerts.md` | alerts: trigger id, time, state before/after, proposed action |
| `projects/mylrmp/11-monitor/watch-state.json` | `andrewDevHead`, `seenAndrewDevShas`, `checks`, seen issue numbers, `hasIssuesEnabled`, `last_ok_tick`; rev 3 keeps `irfan_dev` history as `retiredBranches` |

`watch-state.json` is the dedupe ledger: an item is reported **once**, on the tick
that first sees it. Same state in, zero messages out.

Rev 3 baseline (2026-12-09, written by [Leader] on retarget): `andrew_dev` head
`163e8b84a0d141da4c0ff5a4655d4290b735f475` enters `seenAndrewDevShas` as the
opening frame - not an alert. `irfan_dev` `64c153fa` is recorded as retired, also
not an alert. The next tick reports only genuine deltas after these.

## 8. Close-watch condition

The watch closes on a recorded [Leader] decision: the owner ends the engagement,
the project closes, or the branch is abandoned. PR merge/close is no longer a
close condition (rev 3: the PR is already terminal). On close: final report line,
raw log kept, cron jobs paused and the pause recorded in `00-brief/`. Silence is
never a close condition.
