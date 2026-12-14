# SupportOS — improvement plan (draft for the owner's decision)

- project `supportos-gitlab` · [Leader] · 2026-12-09 · **DRAFT — no code, no cards yet**
- evidence base: `00-brief/supportos-gitlab-architecture.en.md`, `00-brief/conflicts/` (12 conflicts), `01-spec/peta-supportos-analysis.en.md` (44-run production funnel)
- the role sections below are written to each role's own mandate in `config/agents/*.yaml` and `config/team-rules.md`. They are my synthesis of what each role will say, **not** their sign-off — [CR] and [QA] must review this before any card is issued.

## 1. Where the system actually stands

**What already works.** Ten ordered run steps with per-step evidence; eight human gates (risk tier approvals 1/1/2, KIV-A/B with a two-person release rule, CR as a person's scope decision, preview-before-approval, human merge, client check); tenant and project scoping; hash-chained audit; a developer MCP with 15 ticket tools. None of that is the problem, and none of it should be redesigned in this plan.

**What the 60 days say.**

| Outcome | Runs | Share |
|---|---|---|
| Waiting for a person | 15 | 34.1 % |
| Failed | 12 | 27.3 % |
| Completed (4 also recorded a failure) | 11 | 25.0 % |
| Taken over by hand (all HIES) | 5 | 11.4 % |
| Rejected | 1 | 2.3 % |

Clean completions: **7 of 44 (15.9 %)**. Runs that needed a person to unblock, take over or reject: **21 of 44 (47.7 %)**.

**Five fault lines, in order of the runs they cost.**

| # | Fault line | Evidence | Share of runs |
|---|---|---|---|
| F1 | Environment and branch contract | target branch missing (MyDLV), copy could not be made, patch unusable, file has no header (HIES), 12 uncommitted + root-owned files, dev address empty or shared with staging | 17 / 44 (39 %) |
| F2 | Human decision queue | 15 runs parked awaiting a person; 5 taken over; 1 rejected | 21 / 44 (48 %) |
| F3 | No preview substrate | MyDLV: 5 days, 3 of them with no runs, one preview | the worst single case |
| F4 | Proposal fidelity | "patch tak boleh guna", "fail tiada header" — conventions, not reasoning | inside F1 |
| F5 | Record drift | D-249 unmarked; the dev-site kit "diputuskan 4 Dis" has no D-entry and no code | not in runs — in governance |

**The sentence that matters:** the constraint is not model capability. It is that a fix has nowhere predictable to be *shown*, and that the facts needed to show it — branch, environment, conventions — are not recorded anywhere a machine can read them.

## 2. Role roundtable

**[Leader]** — Sequencing and scope. The temptation is to answer F2 by adding gates; that would deepen the problem. This plan spends the first sprint on decisions and measurement, not code, and refuses any card that touches the gates. Stop-doing list: no new AI features, no per-client manual environment repairs, no rewrite of the ticket page.

**[Spec]** — Every acceptance criterion observable and binary, or QA cannot verify it. Three of the five fault lines can be specified today without design work: the preflight gate (§4 S1), the environment contract (S3), and the kit's readiness definition (S2). The spec must also say what a run does when a check fails — refuse, name the reason in plain words, and name the fix.

**[CR]** — This plan introduces the two highest-risk changes the product has seen: a privileged deploy key and a dev site that shares the staging database. Blocking questions up front: what can the key do if it leaks, what data is on the shared DB, and who owns the server folder (root-owned files are already a production incident in the map). No approval of the kit without a written blast-radius answer.

**[QA]** — Improvement claims are testable: the 12 failed runs are a fixture set, not anecdotes. QA defines a repeatable scenario per failure class (missing branch, dirty server, unapplicable patch, missing header) and requires three consecutive clean runs for sign-off, as the rules already demand. A "we improved it" claim without a re-run of those fixtures is not evidence.

**[Monitor]** — What gets watched: funnel counts by outcome, failures by `failure_reason` and system, age of the oldest waiting run, time from ticket to first tryable fix, preview-setup duration per project. Alerts must name service, metric, threshold and time, and every alert reports to [Leader] before anyone acts.

**[Dev / DevOps]** (opencode-backend roles, not run on this bot) — Build the kit as one CI file plus one binary, per project folder, least privilege. Own the servers, SSL and DNS decisions the map lists as undecided. Never fix a client environment by hand again.

**[Git]** — Branch protection and MR conventions on the GitLab line; resolve the D-419/D-420 numbering before the next card (a branch already uses numbers TC-001 reserved).

**[Trans-MS / EN / ZH]** — Reissue the three owner-facing documents once the rules are settled: the flow document (rewritten to D-407), the conflict register's owner summary, and this plan. Same numbers, same structure, three languages.

## 3. Approaches considered

| Approach | Attacks | Cost | Main risk | Verdict |
|---|---|---|---|---|
| **A. Environment-first** — dev-site kit, preflight gate, environment contract | F1, F3, F4 (39 % of runs) | Medium; needs server/SSL/DNS decisions | Two deploy paths diverge; shared DB exposure | **Do now** |
| **B. Queue-first** — decision SLAs, auto-escalation, batched low-risk review | F2 (48 % of runs) | Low | Pushes people faster without better evidence | **Do continuously, instrument first** |
| **C. Fidelity-first** — repo-convention profile, patch dry-run before publish, auto-format | F4 | Medium | Per-repo config sprawl | **Do next sprint** |
| **D. Record-first** — decision entries, supersession convention, doc regeneration, release checklist | F5 | Very low | None material; it is the cheapest lever | **Do first** |

Recommended order: **D and A in parallel now, C next, B as an instrumented loop.** D first because A is exactly the kind of decision the project has already lost once: the kit was decided in a drawing and never entered the record. Building A without D repeats the current defect at larger cost.

## 4. Solutions

### S1 · Preflight gate — a run may not start on a broken environment
Five checks before any run begins, each with a plain-language failure and a named fix: target branch exists and is the declared one · working copy clean, no root-owned files · preview template set and reachable · deploy key present and least-privilege · project environment contract complete (S3).
**Acceptance:** a run cannot be started while any check fails; the ticket shows the failing check with one sentence of cause and one of remedy; the 12 historical failure reasons are all refused at preflight rather than discovered mid-run.

### S2 · Dev-site kit v1
Exactly what the map's draft says, made executable: `<project>-dev.unijaya.com` while staging is untouched · one folder per project on the dev server, owned by the CI user, never root · a status file carrying branch + commit · one CI file calling `supportos-deploy` under a key that can do nothing else · automatic recovery to the last good version on a failed deploy · readiness only after the deploy test passes · v1 support for PHP/Yii2, Laravel, Node/Express, Vue/React on GitHub and GitLab · the same operations exposed to the developer MCP as `get_dev_site_kit`, `check_dev_site`, `setup_dev_site`.
**Acceptance:** a new project gets a working dev URL in under 60 minutes with no human on the server; a deliberately broken deploy recovers without intervention; the key cannot push to a protected branch, cannot read another project's folder, and cannot reach production.

### S3 · Environment contract, declared in SupportOS
Per project: target branch, base branch, preview URL template, database mode (shared staging / own), deploy owner, protected paths, convention profile (S4). Stored, shown on the project page, and required by S1.
**Acceptance:** a project without a contract cannot start a run; the project page answers "why can this not run" in one line; the contract is the only source the preflight reads.

### S4 · Proposal fidelity
A per-repo convention profile (file header, line endings, formatter, language level) built from the repo itself; a patch dry-run in the workspace before publish, so "cannot apply" is detected before a human sees it; classification split so an inapplicable patch is recorded as **environment/contract**, not as a model failure.
**Acceptance:** the HIES failure classes ("patch tak boleh guna", "fail tiada header") no longer reach a reviewer; any remaining occurrence names the convention it violated.

### S5 · Decision latency
Wait age on every parked run, "needs a person" ordered by age, one-click decisions from the ticket, auto-escalation to the project's tech lead after a threshold, batched review for Low tier with no CR.
**Acceptance:** median wait for the oldest 15 runs drops below one working day; no run waits without a named owner and an age.

### S6 · Record discipline
Every decision gets a D-entry with its open items; every supersession is named in the superseded entry; a release checklist item asks "are the docs newer than the highest D-number"; the doc regeneration is a diff against `DECISIONS.md`, not a rewrite from memory.
**Acceptance:** zero live conflicts older than 7 days in the register; D-249 carries its successor line; the kit has a D-number before its first commit.

### S7 · Metrics and monitoring
Funnel by outcome, failures by reason and system, ticket→tryable-fix hours, take-over rate, clean-completion rate, preview-setup duration, oldest waiting run.
**Acceptance:** the numbers in the map can be reproduced from the product in one query, by system, on any date range; [Monitor] alerts on the two that matter (environment failures rising, oldest wait ageing).

### S8 · Learning loop
One mandatory line per failed run: cause code + what would have prevented it. This turns 44 runs into a taxonomy instead of a story, and feeds the KB drafts and the reuse-fix path that already exist.
**Acceptance:** every failed run carries a cause code; the top three causes per quarter drive the next sprint's scope.

## 5. Targets for 12 weeks

| Metric | Now | Target |
|---|---|---|
| Clean completions | 15.9 % (7/44) | ≥ 50 % |
| Runs failing for environmental reasons | 39 % | < 10 % |
| Time from ticket to a tryable fix | 5 days (MyDLV case) | < 4 working hours median |
| Oldest waiting run | unknown | < 1 working day |
| New project → working dev site | days, manual | < 1 hour |
| Open doc/decision conflicts | 12 (1 blocking) | 0 older than 7 days |

## 6. Sequence

**Where the work lives.** One branch on the GitLab remote, cut from `main` at `fb1dd7080`:

| Branch | Head | Carries |
|---|---|---|
| `devteam/docs/d519-d520-kit-record` | `7556f36d` | D — D-519, D-520 (supersession, applied to D-249), **D-521** (the five policy answers), `docs/plans/dev-site-kit.md` (O-4 closed), and the branch-namespace rule in `CONTRIBUTING.md` |

The repository is a shared account, so the team's work is marked twice: the branch carries a `devteam/` namespace
(`devteam/<type>/<task-id>-<slug>`, documented in `CONTRIBUTING.md`), and every commit carries the author
`SupportOS DevTeam <devteam@unijaya.local>`. Earlier names were dropped on the owner's instruction
(`improvise_branch`, then `andrew_br`): a branch called "Andrew" says whose account it is, not whose work it is —
and every other contributor on that account is Andrew too. `improvise_demo_branch` was removed at the owner's
request; its single commit `808d0ce2` still resolves in the GitLab API, and the 44-run ledger is archived at
`projects/supportos-gitlab/00-brief/fixtures/funnel-44.json`.

**Reserved for the next slices** (one slice per branch, never stacked): `devteam/feat/s1-preflight-contract`,
`devteam/feat/s4-fidelity`, `devteam/feat/s5-queue-latency`. Nothing app-side has landed yet.

**No merge request yet — held on purpose.** The owner's instruction (2026-12-09) is to leave this branch unreviewed
until A lands. Confirmed against the API: zero open merge requests for it. The cost of holding is drift: `main` moves
under the branch, so it gets rebased before the request is opened, and D-519/D-520 are the only entries it holds that
would need renumbering if `main` takes 519 first.

**Sprint 0 — three days, no code.** Record the kit decision and its eight open items as D-entries · resolve D-419/D-420 · baseline the funnel from the database · draft the environment contract and the preflight list · confirm the doc direction (C-01). *Exit:* every item has a decision entry, and the funnel is reproducible.

**Sprint 1 — one week.** S1 preflight + S3 contract + S7 metrics on one project (MyDLV, the worst case). *Exit:* no run can start on MyDLV without a green preflight, and the funnel is on a page.

**Sprint 2 — two weeks.** S2 kit v1 on MyDLV, then HIES. *Exit:* both projects have a dev URL the kit built, with recovery demonstrated.

**Sprint 3 — two weeks.** S4 fidelity + S5 queue work, measured against the fixture set from the 12 historical failures. *Exit:* the fixture set passes three consecutive runs (QA's rule).

**Then:** re-run the 44-run analysis on the following 60 days and let the numbers, not this document, set the next scope.

## 7. Risks and how they are held

| Risk | Held by |
|---|---|
| Shared staging DB exposes real personal data | Decide masking before the kit ships; the map lists this as undecided — make it decided, not defaulted |
| The deploy key becomes a second production path | Key restricted to the dev folder and one ref; [CR] reviews the blast radius in writing |
| Two deploy paths diverge (GitLab pipeline vs kit) | Kit deploys only to `<project>-dev`; production stays GitLab's job |
| Client-owned domains block SSL automation | Decide per client before promising a URL; a `<project>-dev.unijaya.com` default avoids the blocker for v1 |
| Building A before D repeats the original defect | Sprint 0 is decisions-only and blocks Sprint 2 |
| Numbering collision (D-419/420) | Resolve in Sprint 0, not during a merge |

## 8. Decisions — answered 2026-12-09 (D-521)

1. **Document direction** — the document is stale; the CR section is rewritten to D-407. Delivered as a Malay replacement section in `08-trans-ms/aliran-tiket-cr-seksyen-baharu.ms.md`.
2. **Kit ownership** — DevOps, plus one named human at O-8.
3. **Data on the dev site** — **masked copy** of staging; the map's "share the staging DB" is withdrawn.
4. **D-419/D-420** — the reserve stands; this line keeps numbering from D-519.
5. **Sprint 0** — accepted; the decisions are recorded, the CR rewrite delivered, and S1 specified (`01-spec/S1-preflight-contract-spec.md`).

## 9. What this plan deliberately does not do

- No new AI capability, no new model, no new gate. The gates are not the problem.
- No manual repair of any client environment: the MyDLV five days must not be repeated as a habit.
- No changes to the ticket page, the CR rule, or the approval matrix before the doc direction is settled.
- No claim that these targets are reachable without the kit; if decision 3 or 2 goes the other way, the 39 % floor stays.
