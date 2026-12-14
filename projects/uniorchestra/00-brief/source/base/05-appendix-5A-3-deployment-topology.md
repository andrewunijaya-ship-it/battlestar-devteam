# 5A.3 — Deployment topology: one orca, many teams across different OS environments

**The point of this section:** the orca is a **coordinator**, not a worker. It lives on a server and only handles *control-plane* traffic (dispatch, heartbeat, results). Each team lives in **its own OS environment** and does the *data-plane* work (git, CI, model calls) using its own network egress. That's why one orca can manage many heterogeneous teams without becoming a bottleneck.

---

### Diagram A — Physical topology

```
                          ┌──────────────────────────────────────┐
                          │          ORCA SERVER                 │
                          │  (control plane only)                │
                          │                                      │
                          │  · registry & routing                │
                          │  · event bus & decision log          │
                          │  · cost ledger & budgets             │
                          │  · health & lease tracker            │
                          └───┬───────┬───────┬───────┬───────┬──┘
                              │       │       │       │       │
                    control   │       │       │       │       │  control
                    plane     │       │       │       │       │  plane
                    (mTLS)    │       │       │       │       │  (mTLS)
                              ▼       ▼       ▼       ▼       ▼
                  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
                  │ TEAM A  │ │ TEAM B  │ │ TEAM C  │ │ TEAM D  │ │ TEAM E  │
                  │ Linux   │ │ macOS   │ │ Windows │ │ Linux   │ │ Linux   │
                  │ GPU     │ │ Apple Si│ │ Server  │ │ air-gap │ │ CPU-only│
                  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘
                       │           │           │           │           │
                 data  │     data  │     data  │     data  │     data  │
                 plane │     plane │     plane │     plane │     plane │
                       ▼           ▼           ▼           ▼           ▼
                   ┌──────────────────────────────────────────────────────┐
                   │  External services (each team reaches directly)      │
                   │  git · CI · model APIs · package registries          │
                   └──────────────────────────────────────────────────────┘
```

**Three things to notice:**

| # | What it means |
| --- | --- |
| **1. Orca is control-plane only** | It never proxies git traffic, never holds model API keys, never runs CI. Small JSON messages only. |
| **2. Each team reaches external services directly** | The Linux GPU team calls its local models; the macOS team talks to Apple build infra; the air-gapped team uses its own mirror. Orca doesn't care. |
| **3. Teams are heterogeneous** | Different OS, different hardware, different network zones. The orca only sees the *contract*, not the OS. |

---

### Diagram B — What "different OS environment" actually buys us

```
  ┌──────────────────────────────────────────────────────────────────────┐
  │  TEAM   OS / ENV          WHY IT EXISTS              CODER MODEL     │
  ├──────────────────────────────────────────────────────────────────────┤
  │  A      Linux + GPU       fast local 70b inference   local-70b       │
  │  B      macOS Apple Si    iOS / macOS builds         local-7b        │
  │  C      Windows Server    Windows binaries, .NET     paid-mini       │
  │  D      Linux air-gapped  high-security, no egress   local-7b        │
  │  E      Linux CPU-only    lint, docs, cheap chores   local-3b        │
  └──────────────────────────────────────────────────────────────────────┘
```

**The orchestrator doesn't need to know any of this.** It only needs to know:

- *What capabilities does this team advertise?* (`build.ios`, `build.windows`, `model.local-70b`, `security.airgap`, …)
- *Is it alive?*
- *How much capacity?*
- *What is its `model_tier`?*

That's the whole contract.

---

### Diagram C — How a team joins the fleet (registration)

```
   TEAM BOOT (any OS)
        │
        ▼
   ┌──────────────────────────────────┐
   │  1. Team agent starts            │
   │  2. Reads local config:          │
   │       team_id, capabilities,     │
   │       model_tier, budget_cap     │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │  3. mTLS handshake with orca     │
   │  4. POST /teams/register         │
   │     { team_id, capabilities,     │
   │       model_tier, os, slots,     │
   │       budget_cap }               │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │  ORCA: validate · store · start  │
   │        heartbeat tracker         │
   └──────────────┬───────────────────┘
                  │
                  ▼
   ┌──────────────────────────────────┐
   │  Team is now visible in the      │
   │  router's candidate pool         │
   └──────────────────────────────────┘
```

**Key rule:** teams **pull** work (via long-poll or gRPC stream), the orca doesn't push. This means:

- Teams behind NAT or firewalls can still join.
- The orca doesn't need a route to every team — only teams need a route to the orca.
- Adding a team is **zero orca config** — it self-registers.

---

### Diagram D — Job dispatch over the network (lease-based)

```
  ORCA                                   TEAM (any OS)
   │                                        │
   │  job available for this team           │
   │ ─────────────────────────────────────► │  long-poll / stream
   │                                        │
   │  ◄────── accept + request lease ─────  │
   │                                        │
   │  issue lease {job_id, ttl=30m}         │
   │ ─────────────────────────────────────► │
   │                                        │
   │                                        │  execute full pipeline
   │                                        │  (intake → … → PR)
   │  ◄────── heartbeat every 30s ────────  │
   │                                        │
   │  ◄────── result + artifacts ─────────  │
   │                                        │
   │  ack + release lease                   │
   │ ─────────────────────────────────────► │
```

**Why leases matter in a distributed fleet:**

| Situation | What happens |
| --- | --- |
| Team crashes mid-job | Lease expires (30m) → orca requeues the job |
| Team OS reboots | Lease expires → job goes to another team |
| Network partition | Team keeps working offline; when it reconnects, lease renews or job requeues |
| Orca crashes | Teams finish in-flight work, report on reconnect; new work waits |
| Job takes longer than expected | Team renews lease via heartbeat; orca extends |

**Net effect:** the orca **never assumes a job is dead** — it waits for a lease to expire. And a team **never assumes work is lost** — it keeps the result until the orca acks.

---

### Diagram E — Failure modes (honest view)

```
  FAILURE                     IMPACT                     RECOVERY
  ───────────────────────────────────────────────────────────────────────

  One team down               Only that tier's           Router skips it;
  (crash, OS reboot,          throughput drops;          in-flight jobs
   budget exhausted)          other tiers unaffected     requeue on lease
                                                         expiry

  Network partition           That team is isolated;     Team works offline,
  (team ↔ orca)               orca can't reach it        reports on reconnect;
                                                         orca can't dispatch
                                                         new jobs to it

  Orca down                   No new dispatch;           HA pair (or
                              in-flight jobs on          restart); teams
                              teams continue             re-register on
                                                         boot

  Orca ↔ external            None — teams reach         No impact on orca
  service outage             external services
                             directly

  One OS-specific team         Only that OS's builds      Router falls back
  unavailable (e.g. macOS)    are blocked                to a same-tier
                                                         team if one exists,
                                                         else job waits
```

**The design decision:** *workflows don't have a single point of failure, but they do have a single point of coordination.* That's the orca. Mitigation is HA, not complexity.

---

### Diagram F — Control plane vs data plane (why orca stays small)

```
  ┌──────────────────────────────────────────────────────────────────┐
  │  CONTROL PLANE (through orca)                                    │
  │                                                                  │
  │   dispatch · lease · heartbeat · result ack · decision log       │
  │                                                                  │
  │   size: kilobytes per job     frequency: seconds                 │
  │   → orca can coordinate thousands of teams easily                │
  └──────────────────────────────────────────────────────────────────┘

  ┌──────────────────────────────────────────────────────────────────┐
  │  DATA PLANE (direct, team → external)                            │
  │                                                                  │
  │   git fetch/push · CI trigger · model API · package install      │
  │                                                                  │
  │   size: megabytes per job     frequency: bursty                  │
  │   → each team handles its own bandwidth & secrets                │
  └──────────────────────────────────────────────────────────────────┘
```

**Why this matters:** if the orca proxied git traffic, a single team's huge clone would slow down every other team's dispatch. **By keeping orca control-plane only, the fleet scales linearly with team count.**

---

### Diagram G — Ops view (one orca, many teams, different OS)

```
  ORCA  ● ok   control-plane latency: 12 ms   event bus: healthy
  ─────────────────────────────────────────────────────────────────────
  TEAM   OS/ENV           HEALTH  LOAD   CAPABILITIES         BUDGET
  ─────────────────────────────────────────────────────────────────────
  A      linux-gpu        ● ok    9/16   local-70b, gpu       $31/$50
  B      macos-arm64      ● ok    4/8    build.ios, local-7b  $6/$10
  C      windows-server   ◐ half  6/8    build.win, paid-mini $7/$10
  D      linux-airgap     ● ok    2/4    security.airgap      $5/$10
  E      linux-cpu        ● ok   11/16   lint, docs           $2/$5
  ─────────────────────────────────────────────────────────────────────
  Fleet capacity: 33 / 52 slots      Fleet budget: $51 / $85
```

**One line per team, one screen for the whole fleet.** No matter how many OS environments, the ops view stays the same shape.

---

### Diagram H — Adding a team (cross-OS) = two files, one command

```
  1. Provision the OS environment
     (a VM, container, or physical machine)

  2. Drop in a team config file:
     team.yaml
     ─────────────────────────────
     team_id:       team_f
     capabilities:  [build.ios, local-70b]
     model_tier:    high
     os:            macos-arm64
     slots:         8
     budget_cap:    50
     orca_endpoint: https://orca.internal:8443
     ─────────────────────────────

  3. Start the team agent
     $ team-agent --config team.yaml

  4. Team self-registers with the orca
     → visible in router pool within 5 seconds
     → no orca config change required
```

**The orca doesn't need to be redeployed.** The router discovers the new team automatically. Removing a team is the reverse — stop the agent, and after the heartbeat timeout the orca drops it from the pool.

---

### Why this topology works (four one-liners)

| Property | Benefit |
| --- | --- |
| **Orca = control plane only** | Fleet scales linearly; orca stays small even with hundreds of teams |
| **Teams = data plane, own OS** | Each environment uses its native tools; orca never needs to know what "macOS" means |
| **Teams self-register** | Adding a team is an ops action, not a deployment action |
| **Lease-based dispatch** | Teams can crash, reboot, or partition without losing jobs |

---

### Meeting-ready one-liner for this section

> **The orca is a coordinator, not a worker — it lives on one server and only sends small control messages. Each team runs in its own OS environment (Linux GPU, macOS, Windows, air-gapped, CPU-only) and reaches git, CI, and models directly. Teams self-register, pull work, and hold a lease while they run. One orca can manage dozens of heterogeneous teams without becoming a bottleneck.**

---

### How this fits the overall briefing

| Section | What it answers |
| --- | --- |
| 5A.1 (fleet) | *Why multiple teams instead of one pool?* |
| 5A.2 (model tiers) | *Why do teams differ in cost and capability?* |
| **5A.3 (this)** | ***Where do teams physically live, and how does one orca reach them all?*** |
| 5 (pipeline) | *What does each team do internally?* |
| 7 (review) | *How is independence preserved inside each team?* |

---

# One-slide poster — fleet, orca, and one job's journey

Use the ASCII below as the **schematic**. For the actual slide, redraw in Keynote/PowerPoint/Figma — same layout, cleaner boxes. Font: a mono for the code parts, a sans for labels.

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║  AI DEV FLEET · one orchestrator · N full-stack teams · humans merge last     ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌───────────────────────────────────────────────────────────────────────────┐║
║  │  HUMANS     Console · CLI · Chat · [MERGE]                                │║
║  └──────────────────────────────▲────────────────────────────────────────────┘║
║                                 │  approve · merge                            ║
║  ┌──────────────────────────────┴────────────────────────────────────────────┐║
║  │  ORCA  (control plane only — small messages, no big data)                 │║
║  │  registry · router · event bus · decision log · cost ledger · health      │║
║  └──┬──────────┬──────────┬──────────┬──────────┬────────────────────────────┘║
║     │          │          │          │          │                             ║
║     │ mTLS     │ mTLS     │ mTLS     │ mTLS     │ mTLS     ← control plane    ║
║     ▼          ▼          ▼          ▼          ▼                             ║
║  ┌──────┐   ┌──────┐   ┌──────┐   ┌──────┐   ┌──────┐                         ║
║  │TEAM A│   │TEAM B│   │TEAM C│   │TEAM D│   │TEAM E│                         ║
║  │Linux │   │macOS │   │Win   │   │airgap│   │CPU   │                         ║
║  │GPU   │   │Apple │   │Server│   │Linux │   │Linux │                         ║
║  │70b   │   │7b    │   │paid  │   │7b    │   │3b    │                         ║
║  │8 slot│   │8 slot│   │8 slot│   │4 slot│   │16slot│                         ║
║  └──┬───┘   └──┬───┘   └──┬───┘   └──┬───┘   └──┬───┘                         ║
║     │          │          │          │          │                             ║
║     │ data     │ data     │ data     │ data     │ data     ← data plane       ║
║     ▼          ▼          ▼          ▼          ▼                             ║
║  ┌───────────────────────────────────────────────────────────────────────────┐║
║  │  EXTERNAL    git · CI · model APIs · package registries                   │║
║  │              each team reaches these directly, in its own zone            │║
║  └───────────────────────────────────────────────────────────────────────────┘║
║                                                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  ONE JOB'S JOURNEY                                                            ║
║                                                                               ║
║  ①  event arrives         issue · PR · timer                                  ║
║  ②  orca picks a team     ← capacity · model tier · budget · health           ║
║  ③  team holds a lease    30-min TTL, heartbeat every 30 s                    ║
║  ④  team runs the FULL pipeline inside itself:                                ║
║                                                                               ║
║        intake → plan → code → test → review → git → PR                        ║
║                 └───────── same 7 steps in every team ─────────┘              ║
║                 only the model stack differs  (no agent reviews its own work) ║
║                                                                               ║
║  ⑤  human merges          automation proposes · people dispose                ║
║                                                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  WHY THIS SHAPE                                                               ║
║                                                                               ║
║  ·  Same pipeline in every team      → adding a team = start a process        ║
║  ·  Control plane ≠ data plane       → fleet scales linearly; orca stays small║
║  ·  Lease-based dispatch             → teams crash, reboot, partition without ║
║                                        losing jobs                            ║
║  ·  Model tiers (3b → paid)          → no overpay for chores, no underpay for ║
║                                        key rotation                           ║
║  ·  Human always merges              → automation proposes, people dispose    ║
║  ·  Every decision traced            → 5% blind-sampled · monthly quality     ║
║                                        report                                 ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

---

## 60-second script for this slide

> *"This is the whole system on one page. One coordinator — the orca — on a server. Around it, a fleet of identical full-stack teams, each in its own OS environment: Linux with GPU, macOS, Windows, an air-gapped Linux box, a CPU-only box. The orca only sends small control messages; each team reaches git, CI and models directly. When a job arrives, the orca picks a team — by capacity, model tier, budget, health — issues a lease, and the team runs the full pipeline internally: intake, plan, code, test, review, git, PR. A human then merges. Adding a team is starting a process. A team crashing doesn't stop the fleet. And the human merge stays exactly where it is today."*

---

## Backup slides (in case of questions)

### Backup 1 — "Why not one big pool of workers?"

| Single pool | Fleet of full-stack teams |
| --- | --- |
| One pipeline shape fits all work | Model tier per team (3b → paid) matches work to cost |
| One crash can take out all throughput | One team down = one lane down; rest continue |
| Scale = bigger pool, harder to reason about | Scale = add a team; no shared state to grow |
| No natural place for OS-specific needs | Each team lives on the OS it needs |

### Backup 2 — "What does the orca actually see?"

```
  TEAM    OS/ENV         HEALTH  LOAD   TIER   CAPABILITIES      BUDGET
  ─────────────────────────────────────────────────────────────────────
  A       linux-gpu      ● ok    9/16   high   local-70b, gpu    $31/$50
  B       macos-arm64    ● ok    4/8    std    build.ios         $6/$10
  C       windows-server ◐ half  6/8    std    build.win         $7/$10
  D       linux-airgap   ● ok    2/4    high   security.airgap   $5/$10
  E       linux-cpu      ● ok   11/16   low    lint, docs        $2/$5
```

**The orca doesn't know what "macOS" means.** It sees capability tags, load, tier, budget, health. That's the whole contract.

### Backup 3 — "What if a team dies mid-job?"

```
  Team crashes  →  lease expires (30 min)  →  orca requeues the job
                →  another team picks it up
                →  no work lost, no manual intervention
```

---

## Design notes for redrawing the slide

| Element | Design suggestion |
| --- | --- |
| **Top box (Humans)** | Thin strip, neutral grey. The `[MERGE]` button in a distinct color — it's the one human touchpoint |
| **Orca box** | Single wide box, darker tone, labelled "control plane" |
| **Team boxes** | Five identical rectangles, color-coded by **model tier** (green = 3b, yellow = 7b, orange = 70b, red = paid) — color sells the tier story instantly |
| **Arrows orca→teams** | **Dashed** lines, label "control" |
| **Arrows teams→external** | **Solid** lines, label "data" |
| **Bottom box (External)** | Light grey, one line |
| **Journey strip (middle)** | Numbered circles ①–⑤, monospace for the pipeline |
| **Bottom strip (Why)** | Small sans-serif, 6 bullets — a "so what" summary people can read after you finish speaking |

**One thing not to do:** don't put the 7-step pipeline inside all five team boxes. It clutters. Put it once, in the journey strip, with the line *"same 7 steps in every team"*. The reader gets the point without the visual noise.

---
