# Scope adjustment: GitLab-first orca, general fleet later

**Your intent:** at the start, the orca is a **GitLab taskforce orchestrator** — one source platform, one event vocabulary, one adapter, one set of teams whose tools are all GitLab. Multi-platform (GitHub, Jira, Bitbucket…) is a **later** phase, added without touching the orca core.

This is the right call. It collapses a dozen unknowns into one and lets Phase 1 actually finish.

---

## What changes

| Area | Before (general) | Now (GitLab-first) |
|---|---|---|
| **Source platforms** | GitLab + GitHub + Jira + timers | **GitLab only** at launch |
| **Event vocabulary** | Full typed-event enum across platforms | GitLab events only: `issue.*`, `merge_request.*`, `pipeline.*`, `note.*`, `push` |
| **Adapters (L2)** | N adapters, all equal | **One GitLab adapter**; the adapter interface still exists, but only one implementation |
| **Teams' toolchain** | VCS-agnostic | GitLab MRs, GitLab CI, GitLab issues, GitLab labels, GitLab approvals |
| **Auth / secrets** | Multi-provider | **GitLab tokens** (project access tokens, group tokens, CI job tokens) |
| **Approval source of truth** | Abstract approval gate | **GitLab approval rules + our orchestrator gate**, both reconciled |
| **Human merge touchpoint** | Abstract "merge" | **GitLab MR merge button** |
| **Fleet name** | "AI dev fleet" | **"GitLab taskforce"** (or "GitLab dev fleet") |
| **Future platforms** | Built in from day one | Explicitly deferred; added later behind the same adapter interface |

---

## What doesn't change

These are deliberately platform-agnostic and **must not** be GitLab-specific, because they're what makes the later expansion cheap:

| Kept abstract | Why |
|---|---|
| **Orca control plane** | Router, lease, decision log, cost ledger — no GitLab concepts inside |
| **Team contract** (`canHandle / capacity / health / execute / cancel`) | Same for every team, on any platform |
| **7-step internal pipeline** | intake → plan → code → test → review → git → PR; the *tools* are GitLab, the *structure* is not |
| **Model tiering** (3b → paid) | Orthogonal to VCS |
| **Independence rule** (reviewer ≠ coder model) | Orthogonal to VCS |
| **Human-always-merges** | Enforced by GitLab approval rules + our gate |
| **Decision log schema** | Same shape; GitLab fields are payload, not structure |
| **5% blind-sampling loop** | Orthogonal to VCS |
| **Lease-based dispatch** | Orthogonal to VCS |

**The one-line rule:** *GitLab is the first adapter, not the design.*

---

## Revised one-slide poster (GitLab-first version)

Only the top strip and the external box change. The fleet picture is identical.

```
╔═════════════════════════════════════════════════════════════════════════════════╗
║  GITLAB TASKFORCE · one orca · N full-stack teams · humans merge last          ║
╠═════════════════════════════════════════════════════════════════════════════════╣
║                                                                                 ║
║  ┌───────────────────────────────────────────────────────────────────────────┐  ║
║  │  GITLAB       issues · merge requests · pipelines · labels · approvals    │  ║
║  └──────────────────────────────┬────────────────────────────────────────────┘  ║
║                                 │  webhooks · API                                 ║
║  ┌──────────────────────────────▼────────────────────────────────────────────┐  ║
║  │  GITLAB ADAPTER  (the ONLY platform-specific code)                        │  ║
║  │  auth · pagination · MR shape · pipeline shape · webhook → TypedEvent     │  ║
║  └──────────────────────────────┬────────────────────────────────────────────┘  ║
║                                 │  typed events                                   ║
║  ┌──────────────────────────────▼────────────────────────────────────────────┐  ║
║  │  ORCA  (control plane only — no GitLab concepts inside)                   │  ║
║  │  registry · router · event bus · decision log · cost ledger · health      │  ║
║  └──┬──────────┬──────────┬──────────┬──────────┬────────────────────────────┘  ║
║     │ mTLS     │ mTLS     │ mTLS     │ mTLS     │ mTLS     ← control plane       ║
║     ▼          ▼          ▼          ▼          ▼                                ║
║  ┌──────┐   ┌──────┐   ┌──────┐   ┌──────┐   ┌──────┐                           ║
║  │TEAM A│   │TEAM B│   │TEAM C│   │TEAM D│   │TEAM E│                           ║
║  │Linux │   │macOS │   │Win   │   │airgap│   │CPU   │                           ║
║  │GPU   │   │Apple │   │Server│   │Linux │   │Linux │                           ║
║  │70b   │   │7b    │   │paid  │   │7b    │   │3b    │                           ║
║  │8 slot│   │8 slot│   │8 slot│   │4 slot│   │16slot│                           ║
║  └──┬───┘   └──┬───┘   └──┬───┘   └──┬───┘   └──┬───┘                           ║
║     │ data     │ data     │ data     │ data     │ data     ← data plane         ║
║     ▼          ▼          ▼          ▼          ▼                                ║
║  ┌───────────────────────────────────────────────────────────────────────────┐  ║
║  │  EXTERNAL    GitLab API · GitLab CI runners · model APIs                  │  ║
║  │              each team reaches these directly, in its own zone            │  ║
║  └───────────────────────────────────────────────────────────────────────────┘  ║
║                                                                                 ║
║  ┌───────────────────────────────────────────────────────────────────────────┐  ║
║  │  HUMANS     GitLab MR review · GitLab merge button · console · digest     │  ║
║  └───────────────────────────────────────────────────────────────────────────┘  ║
║                                                                                 ║
╠═════════════════════════════════════════════════════════════════════════════════╣
║  ONE JOB'S JOURNEY (GitLab)                                                     ║
║                                                                                 ║
║  ①  GitLab event           issue · merge_request · pipeline · note              ║
║  ②  adapter → TypedEvent   normalised, deduped, rate-capped                     ║
║  ③  orca picks a team      capacity · model tier · budget · health              ║
║  ④  team holds a lease     TTL 30 min, heartbeat 30 s                           ║
║  ⑤  team runs the pipeline internally:                                          ║
║        intake → plan → code → test → review → git → MR                          ║
║  ⑥  GitLab MR opened       with approvals, labels, pipeline attached            ║
║  ⑦  human merges           in GitLab, via the MR button                         ║
║                                                                                 ║
╠═════════════════════════════════════════════════════════════════════════════════╣
║  SCOPE                                                                          ║
║  ✓  In at launch:      GitLab issues · MRs · pipelines · labels · approvals     ║
║  ✗  Deferred:          GitHub · Jira · Bitbucket · other sources                ║
║  →  Adding a source = one new adapter. Orca and teams don't change.             ║
╚═════════════════════════════════════════════════════════════════════════════════╝
```

**What to point at when speaking:**

- the **GitLab adapter** box — "this is the only place GitLab-specific code lives"
- the **orca box** — "nothing in here knows what GitLab is"
- the **Scope** strip — "here's what's in, here's what's out, here's the price of adding more later"

---

## Revised rollout phases (GitLab-first)

```
Phase 1  (2 weeks)    GitLab, read-only
                       └─ GitLab adapter reads events; decision log only
                       └─ no dispatch, no MR creation, no CI trigger
                       └─ prove: for any GitLab MR, we can answer "why"
                       └─ stop point: leadership can halt here with a useful artifact

Phase 2  (2–4 weeks)  GitLab, one team, dispatch on
                       └─ Team A (one environment) handles a narrow job class
                       └─ opens real GitLab MRs against a scratch project
                       └─ A/B: fleet MRs vs. current ship-it MRs

Phase 3  (4–6 weeks)  GitLab, fleet expands
                       └─ Teams B, C, D, E join
                       └─ model tiers active (chore → critical)
                       └─ review inside team enforced (different models)
                       └─ 5% blind sampling starts

Phase 4  (ongoing)    GitLab, tuned and hardened
                       └─ cost/quality reports
                       └─ escalation thresholds from real data

Phase 5  (later)      Second source platform
                       └─ pick GitHub OR Jira, not both
                       └─ one new adapter, no orca change
                       └─ proves the "adapter isolation" bet
```

**Two deliberate choices:**

1. **Phase 1 is GitLab read-only.** No GitLab writes at all — no MRs, no labels, no comments, no CI triggers. Zero risk of the system doing something visible in GitLab before we've verified we can explain it.
2. **Phase 5 adds exactly one more source.** Not "multi-platform" — one more source. If the adapter abstraction is right, the second source costs one adapter; if it's wrong, we learn that with a small bet instead of a large one.

---

## Revised "what stays the same / what changes"

| Stays exactly the same | New, GitLab-first |
|---|---|
| The 9 ship-it steps and their order | Router that picks a team |
| "The human merges" | Independent review inside each team |
| GitLab MR templates, commit conventions | Traceable decision log |
| Existing GitLab CI and bots | Cost guardrails, model tiers |
| Our repo layout | Monthly quality report |

**One addition to the "unchanged" column:** *the GitLab project(s) themselves* — no rename, no restructure, no new repo. The adapter reads them as they are.

---

## Revised 30-second pitch (GitLab-first)

> *"We start with GitLab only. One coordinator — the orca — on a server, and a fleet of identical full-stack teams, each in its own OS environment, each with a model stack matched to the risk of the work. Every GitLab event — issue, MR, pipeline, comment — goes through one GitLab adapter into the orca, which routes it to a team. That team runs the full pipeline itself, including review with different models than the coder, and opens a GitLab MR. Humans merge in GitLab, exactly as today. Adding GitHub or Jira later costs one adapter — the orca and the teams don't change. Phase one is two weeks of GitLab read-only: no writes, no MRs, no CI triggers — just a decision log that proves we can answer 'why' for any MR."*

**Timing:** ~118 words ≈ 42–45 seconds at normal pace. Slightly over the 30-second slot; trim the "Adding GitHub or Jira" clause if you need to hit 30.

---

## Revised paragraph for the deck

> We propose a GitLab-first AI dev taskforce. A single coordinator — the orca — runs on one server and does only routing: it sends each GitLab event to one of N identical full-stack teams, chosen by capacity, model tier, budget and health. GitLab is reached through one adapter, which is the only platform-specific code in the system; nothing inside the orca or the teams knows what GitLab is. Each team lives in its own OS environment — Linux GPU, macOS, Windows, air-gapped, CPU-only — and runs the complete pipeline internally: intake, plan, code, test, review, git, and opening a GitLab merge request. Review happens inside the same team as coding but always with different agents and different models, so no agent approves its own work. Teams pull work and hold a lease while they run; a team can crash, reboot, or lose network without losing a job, and the rest of the fleet keeps moving. Humans still merge, in GitLab, using the merge button they use today. Every decision is recorded, 5% of approvals are blind-re-sampled by a human, and a monthly report tells us where the fleet was right and where it missed. The first phase is two weeks of GitLab read-only observation — no writes, no MRs, no CI triggers — which produces a decision log that can answer "why did this MR get merged?" before any automation is switched on. GitHub, Jira and other sources are deliberately out of scope; adding one later costs one adapter and no change to the orca or the teams.

---

## What to say if the supervisor asks "why GitLab first?"

> *"Because the hard part of this isn't GitLab — it's the routing, the review independence, and the traceability. Those are platform-independent. Doing GitLab only means we get to solve the hard part once, on one platform, and then prove the adapter boundary with a second platform when we choose to — instead of debugging platform differences and orchestration bugs at the same time."*

---

## Deferred list (put this on a backup slide, not the main one)

| Deferred | When it becomes relevant |
|---|---|
| GitHub adapter | First non-GitLab source; phase 5 |
| Jira adapter | When ticket-driven workflows need routing |
| Bitbucket adapter | Only if a specific team requires it |
| Multi-source event correlation | After second adapter exists |
| Cross-platform logical repo (one repo, two platforms) | After second adapter exists |
| Platform-specific team flavors | Not needed — teams are platform-agnostic by design |

Keeping this list visible to *you* but off the main slide is the point: **the supervisor shouldn't see "GitLab only" as a limitation, but as a scoping decision with a known price to reverse.**

---

Want me to rewrite the **one-slide poster** as a cleaner, single-diagram version with GitLab compressed to a single top strip (rather than a separate adapter box), so the slide stays readable at a distance?