# UniOrchestra — layer design (L1–L6, appendices A-1…A-4, governance 2.A–2.G)

> **What this file is.** The base layer that `Final_report.en.md` cites but does not contain. The report maps `ship-it` onto `team_patch`, defines `team_review`, calibration, reconciliation and the 2.G views — and refers throughout to `L3`, `L4`, `L5`, `A-1`…`A-4.8`, `§2.A`…`§2.G`, `§5A.3` and invariants `I1`…`I18`. No document with that content was ever saved. This one is assembled from the surviving evidence: the five files in `base/` (byte-identical copies of the upstream design), the project brief, and the report's own statements about the layer below it.

> **Status legend.** Each layer, appendix and governance section carries one of:
> **`SOURCED`** — restated from a named file in `base/`, no new design.
> **`PARTIAL`** — the source exists but shallower than the citation assumes; the depth added here is marked `RECONSTRUCTED`.
> **`RECONSTRUCTED`** — designed here from the citations, because nothing else exists. Not a quotation; do not cite it as one.
> **`POLICY`** — an owner decision recorded here (e.g. the local-draft / API-QA economy).

---

## Contents

- [Corrections made in this document](#corrections-made-in-this-document)
- [1. Design principles](#1-design-principles)
- [2. The layer model](#2-the-layer-model)
- [3. L1: Object directory and state store](#3-l1-object-directory-and-state-store)
- [4. L2: Platform adapters and ingress](#4-l2-platform-adapters-and-ingress)
- [5. L3: Event bus](#5-l3-event-bus)
- [6. L4: Action layer](#6-l4-action-layer)
- [7. L5: Orchestration and decision](#7-l5-orchestration-and-decision)
- [8. L6: Human interface](#8-l6-human-interface)
- [9. Cross-cutting concerns](#9-cross-cutting-concerns)
- [10. Operational envelope](#10-operational-envelope)
- [11. Appendix A-1: Bounded job queue](#11-appendix-a-1-bounded-job-queue)
- [12. Appendix A-2: Idempotency firewall](#12-appendix-a-2-idempotency-firewall)
- [13. Appendix A-3: Job ranking and heaviness scoring](#13-appendix-a-3-job-ranking-and-heaviness-scoring)
- [14. Appendix A-4: Team contract](#14-appendix-a-4-team-contract)
- [15. Governance contracts (2.A–2.G)](#15-governance-contracts-2a2g)
- [16. Invariants](#16-invariants)
- [17. Coverage: which citation now resolves where](#17-coverage-which-citation-now-resolves-where)
- [18. Open questions](#18-open-questions)

---

## Corrections made in this document

The base material contradicts itself in four places and is silent in three. Each is resolved explicitly below, because a layer document that quietly picks a side is worse than no document.

| # | Problem | What the sources say | Resolution here |
|---|---|---|---|
| C1 | **Three layer numberings** | `01` puts *Infrastructure* at L1 and *Object Registry & Identity* at L2; `02` puts *Object Directory & State Store* at L1 and *Platform Adapters* at L2; the report writes "Webhook (L2)" then "L3 bus" | Canonical stack is **L1 object directory + state store** (includes the infra primitives), **L2 platform adapters and ingress**, **L3 bus**, **L4 actions**, **L5 orchestration**, **L6 interface**. `02` already matches this for L1–L3; `01`'s "L2 registry" is read as L1 here, and `01`'s "L1 infrastructure" becomes a table inside L1. The report's "L2 = webhook" is therefore correct under the canonical model. |
| C2 | **`A-3` names two documents** | `03` labels a *combined failure-mode matrix* A-3; `04` is *Job Ranking & Heaviness Scoring*, also A-3 | `A-3` means **job ranking** only. The failure-mode matrix is folded into the queue appendix as `A-1.6` — it was always a cross-reference of queue+firewall outcomes, not a third component. |
| C3 | **`L3` overloaded** | The report folds the queue (`A-1`) and firewall (`A-2`) into "L3"; `03`/`04` keep them between L3 and L4 | Bus = L3. Queue and firewall are **A-1 / A-2**, sitting *between* L3 and L4, not inside L3. Where the report says "L3 bus" and then routes through `A-2` → `A-1`, that is this model. |
| C4 | **Invariant catalogue has holes** | Only `I11`, `I14`–`I18` are ever stated; `I1`–`I10`, `I12`, `I13` are never referenced and never defined | §16 records the six known invariants and marks the rest **RESERVED — unassigned**. Do not cite a reserved number; it means nothing yet. |
| C5 | **`A-4.x` undefined** | The report cites `A-4.2` (routing), `A-4.3` (team contract), `A-4.4` (lease), `A-4.5` (handoff), `A-4.8` (health) — 12 times | Written as Appendix A-4, marked `RECONSTRUCTED`, from the report's usage plus `05`'s registration/lease diagrams. |
| C6 | **`§2.A`–`§2.G` undefined** | 65 references, zero definitions; the only trace is a six-row table in report §11 | Written as §15, marked `RECONSTRUCTED`, at contract-stub depth: the fields the report already assumes, plus the questions that must be ruled on before implementation. |
| C7 | **"`team_patch` defined earlier"** | Circular — the definition is the report's own §2.2 / §4–§6 | Not a separate document. §2.2 of the report is the canonical definition; this file does not restate it. |

---

## 1. Design principles

`SOURCED` from `02 §1` (P1–P7), with P8 added as the cost policy the corpus only implied.

| # | Principle | Consequence |
|---|---|---|
| P1 | **Registry over hard-code** | Every object (repo, node, service, goal, template) lives in a typed directory; lookups are by stable ID plus alias, never by file path or by memory |
| P2 | **Adapter isolation** | Platform-specific API differences (auth, pagination, object shape, event schema) are confined to one adapter per platform; the core sees one interface |
| P3 | **Event-in, event-out** | No layer calls another synchronously across a boundary; communication is the typed bus (synchronous RPC only inside a layer) |
| P4 | **Traceable mutation** | Every write (push, PR, merge, close, config change) produces an immutable trace record — who, what, why, when, outcome |
| P5 | **Bounded autonomy** | LLM-generated patches pass a gate (CI green, diff-size cap, label policy) before merge; human approval is configurable per risk class |
| P6 | **Cost envelope** | A metering layer tracks inference spend per tenant per period; policy can throttle, downgrade or halt |
| P7 | **Graceful degradation** | Inference down → rule-based triage still runs, LLM work queues; a platform unreachable → that adapter degrades, others continue |
| P8 | **Local draft, API judgement** (`POLICY`) | The token-heavy, error-tolerant work runs on the local tier; the token-light, error-critical work runs on the API tier. Full policy: `Final_report.en.md` §9.1. This is the corpus's own L5 rule ("generate patch → local 14B 80%; complex refactor → paid API ≤ 20%") promoted to a stack-wide principle. |

**Dependency rule** (`02 §2`): layers may call only the layer directly below. L5 may read L1 for lookups (synchronous), but every *mutation* goes L5 → L4 → L3 → L1 trace. Nothing skips L3 on the way to a write.

---

## 2. The layer model

### 2.1 Canonical stack

`SOURCED` from `02 §2` and `01 §I`, reconciled per C1.

```
┌──────────────────────────────────────────────────────────────────┐
│  L6  HUMAN INTERFACE                                             │
│  Console · CLI · Bot · scheduled digest                          │
├──────────────────────────────────────────────────────────────────┤
│  L5  ORCHESTRATION & DECISION                                    │
│  Rule engine · LLM router (local tier / API tier) ·              │
│  approval gate · policy engine · team routing                    │
├──────────────────────────────────────────────────────────────────┤
│  L4  ACTION                                                      │
│  Patch generation · VCS client · CI trigger · state closer ·     │
│  notifier                                                        │
├──────────────────────────────────────────────────────────────────┤
│  L3  EVENT BUS                                                   │
│  Ingest · fan-out · persist · replay · back-pressure             │
├──────────────────────────────────────────────────────────────────┤
│  L2  PLATFORM ADAPTERS & INGRESS                                 │
│  Auth · object sync · event translator · webhook receiver        │
├──────────────────────────────────────────────────────────────────┤
│  L1  OBJECT DIRECTORY & STATE STORE                              │
│  Typed registry · RBAC · credential vault · trace log ·          │
│  cost ledger · config · (infra: host, inference, DB, MQ, logs)   │
└──────────────────────────────────────────────────────────────────┘
```

Between L3 and L4 sit two components that are *not* layers, because they govern flow rather than transform it: **A-2 idempotency firewall** then **A-1 bounded queue** (§11, §12). Workers pull from the queue; they never receive bus events directly.

### 2.2 What each layer owns, and what it must never do

| Layer | Owns | Never does |
|---|---|---|
| L1 | Identity of every object; authoritative state; trace, cost and config stores | Calls upstream; contains business rules |
| L2 | All platform knowledge: auth, pagination, object shape, webhook signature, CI API | Makes decisions; knows about teams or budgets |
| L3 | Delivery: taxonomy, ordering per object, replay, back-pressure | Executes side effects; stores domain state |
| L4 | Side effects against the outside world: push, PR, CI trigger, close, notify | Decides *whether* to act — it is told |
| L5 | Rules, model routing, risk classification, approval requirements, team selection | Touches git, CI or platform APIs directly |
| L6 | Human visibility and human override | Bypasses the approval gate (break-glass is recorded, not silent) |

### 2.3 Mapping to the two source dialects

| Canonical | `01` Corporate-Grade | `02` Reference Architecture |
|---|---|---|
| L1 object directory + state store | "L2 Object Registry & Identity" plus "L1 Infrastructure" | "L1 Object Directory + State Store" |
| L2 adapters & ingress | folded into `01` L2 ("Multi-Source Adapter") | "L2 Platform Adapters" |
| L3 bus | "L3 Event Bus" | "L3 Event Bus" |
| L4 action | "L4 Action Layer" | "L4 Execution (Action)" |
| L5 orchestration | "L5 Orchestration & Decision" | "L5 Orchestration Brain" |
| L6 interface | "L6 Human Interface" | "L6 Human Interface" |

`02` is the authority for L1–L3 contracts (it goes deeper than `01`), `01` for L4–L6 and the operational envelope (phases, cost model, trade-offs).

---

## 3. L1: Object directory and state store

`SOURCED` — `02 §3` (registry, object types, resolution, state store) and `01 §II L2` (SQL shape, RBAC, credential vault), reconciled per C1.

### 3.1 Purpose

A typed, queryable registry of every first-class object, replacing "it's in my head" with `resolve("alias") → ObjectRecord`. Identity is what makes routing, locking (2.D) and cost attribution (2.E) possible at all: you cannot lock, route or bill an object that has no ID.

### 3.2 Object types

| Type | Key fields | Example alias |
|---|---|---|
| `repo` | id, name, default-branch, source-platform-ref, ci-endpoint, ssh-key-ref | `repo:fsi` |
| `node` | id, role (host / worker / runner / edge), address, auth-ref, health | `node:primary` |
| `service` | id, owner-repo, deploy-target, port, health-check | `svc:api-gw` |
| `goal` | id, title, status, linked-repos[], linked-nodes[] | `goal:corrupt-ai` |
| `template` | id, type (issue-triage / patch-gen / ci-config), prompt-ref, budget | `tpl:bug-fix` |
| `webhook-sub` | id, source-platform-ref, event-type, handler-ref | `wh:gh-issue-open` |
| `team` | id, capabilities[], model-tier, os, slots, budget-cap, placement | `team:patch-a` |
| `tenant` | id, policy-version, budget-envelope | `tenant:battlestar` |

The last two are the addition this document needs and the sources lack: `05` registration fields and the report's capability routing both presuppose a `team` object, and multi-tenancy (`01 §III`) presupposes `tenant`.

### 3.3 Resolution contract

```
resolve(alias: string, type?: ObjectType) → ObjectRecord
resolve("fsi")           → { id, name, platforms: [srcA, srcB], … }
resolve("node:primary")  → { id, role, address, … }
list(type="repo", filter) → [ObjectRecord]
```

- **Stable ID** is assigned at registration and never changes.
- **Aliases** are mutable, may be multiple, and resolve to the same ID.
- **Source-platform binding** is many-to-many: one logical repo maps to N platform instances, one per source. This is what makes a second adapter one file rather than a redesign.

### 3.4 Storage shape

`SOURCED` from `01 §II L2` (the three core tables) — extended with the state-store tables from `02 §3.4`.

```sql
objects(id, type, display, aliases[], metadata JSON)
credentials(id, object_id, platform, type, encrypted_blob, rotated_at, expiry)
rbac(subject, object_id, permission, granted_by, expires_at)
-- subject   = user_id | service_id | team_id
-- permission = read | write | approve | execute | admin
```

| Store | Contents | Retention |
|---|---|---|
| Trace log (append-only, WORM) | Every L4 mutation: ts, actor, object, action, input-hash, output-hash, outcome | ≥ 1 year (SOX / ISO 27001) |
| Cost ledger | Inference calls: model, tokens in/out, cost, tenant, purpose, `(template_id, agent_role)` | 90 days rolling + monthly rollup |
| Config (versioned) | Policies, thresholds, adapter endpoints, scoring profiles | git-managed, hot-reload on commit |
| Job/lease state | Queue entries, leases, dedup journal, in-flight results | per §11–§12 |

### 3.5 Infrastructure primitives (kept here, not as a layer)

`SOURCED` from `01 §II L1`. These are choices, not contracts, and they live inside L1 because nothing above should branch on them.

| Concern | Choice | Note |
|---|---|---|
| Control node | single host, VPS later for HA | a laptop is enough for phase 1 |
| Inference | local 14B primary, paid API ≤ 20% | the cost model in §9.8 |
| CI runners | platform-hosted plus a self-hosted runner for internal network | per-platform adapter |
| Store | SQLite → PostgreSQL at multi-tenant | one migration script, no schema fork |
| Queue | Redis Stream under ~500 events/day → RabbitMQ above ~5k | see A-1 for why the queue is a component, not a broker choice |
| Logs / metrics | Loki + Grafana, self-hosted | every action carries a `trace_id` |

---

## 4. L2: Platform adapters and ingress

`SOURCED` — `02 §4` (interface, absorbed differences, cost of a new source) plus `gitlab.md` (GitLab is the first adapter, not the design).

### 4.1 Uniform adapter interface

```
Adapter {
  // auth
  authenticate(creds) → token
  refresh(token) → token

  // object sync (pull)
  listRepos() → [RepoRef]
  getIssue(id) → Issue { id, title, body, labels[], state, assignee, comments[] }
  getPR(id) → PR { id, title, head, base, state, checks[] }

  // mutation (push)
  createPatch(base, head, title, body) → PR
  mergePR(id)
  closeIssue(id, comment?)
  addLabel(issueId, label)

  // CI
  triggerCI(repo, ref, config?) → run_id
  pollCIStatus(run_id) → CIStatus

  // event emit (push → bus)
  onWebhook(rawRequest) → TypedEvent
}
```

Adding a source is: implement the interface (~150–250 lines), register `{name, adapter-class, creds-ref, webhook-secret}`, run a bootstrap scan to populate L1, change nothing else.

### 4.2 What the adapter absorbs

| Concern | Handling |
|---|---|
| Auth model (PAT vs app-token vs OAuth) | internal to the adapter; L3 and above see only a validated `token` |
| Pagination and rate limits | adapter exposes `fetchPage(cursor)`; consumers stay agnostic |
| Object-shape differences (PR vs MR, issue vs work item) | normalised to the uniform structs above |
| Webhook schema differences | translated to the bus's `TypedEvent` enum; the raw body is retained by hash, not by copy |
| CI dialects | `triggerCI` / `pollCIStatus` only; the vocabulary above L2 is "a CI run", never "a GitHub check suite" |

### 4.3 Ingress path

`SOURCED` from `02 §4.1` (`onWebhook`) and `03 A-2` (what happens first), ordered per C3.

```
platform → L2 webhook receiver
  → signature verification (per `webhook-sub`, secret from L1 credentials)
  → normalise to TypedEvent {event_id, source, type, object_ref, payload, trace_id, ts}
  → L3 bus
      → A-2 firewall (dedupe + rate cap)   ← before any job exists
      → A-1 queue
          → L4 worker
```

Two rules that are easy to get wrong and expensive to fix later:

1. **Verification precedes normalisation.** A payload that fails signature check must never create a `TypedEvent`, because the event ID is the dedupe anchor and an attacker could otherwise poison it.
2. **The adapter tags the source; the firewall trusts the tag.** `source_id` in the dedupe key comes from the adapter registration, not from the payload's headers.

### 4.4 Contract test for a new adapter

Not in any source; `RECONSTRUCTED` as the minimum bar implied by `gitlab.md`'s "one adapter, then prove it costs one adapter":

- `listRepos` returns IDs that resolve through `resolve()` in L1;
- a replayed webhook produces zero new jobs (A-2 holds);
- `createPatch` against a scratch repo yields a PR whose `head`/`base` match what was requested;
- `triggerCI` + `pollCIStatus` returns a terminal status within the configured `ci_timeout`;
- every adapter method that mutates writes a trace row with an input hash and an outcome.

---

## 5. L3: Event bus

`SOURCED` — `02 §5` (taxonomy, guarantees, routing) and `01 §II L3` (transport choices).

### 5.1 Taxonomy

| Category | Events |
|---|---|
| **Source** | `issue.opened`, `issue.labelled`, `issue.closed`, `mr.opened`, `mr.updated`, `mr.merged`, `mr.checks.failed`, `comment.added`, `push` |
| **System** | `ci.finished`, `node.health.changed`, `team.health.changed`, `cost.threshold.breached`, `lease.expired` |
| **Human** | `cli.trigger`, `console.approval`, `bot.command` |
| **Orchestrator** | `route_team.routed`, `patch.generated`, `patch.rejected`, `handoff.requested`, `handoff.accepted`, `mutation.proposed`, `mutation.committed`, `issue.closed.auto` |

The last row is where the report's vocabulary enters: `route_team.*`, `handoff.*` and `mutation.*` are orchestrator events on this bus, not direct calls between teams. `team_internal.*` (report §7) is deliberately **not** here — it is a decision-log record folded into 2.G, not a bus event, or the bus would carry every sub-state transition of every job.

### 5.2 Guarantees

- **At-least-once delivery.** Handlers deduplicate on `event_id`; the firewall deduplicates on the composite key (A-2), which also survives redelivery with a different `event_id`.
- **Ordering per object.** Events for one issue/MR stay ordered; cross-object ordering is best-effort and must never be relied on.
- **Back-pressure.** Bounded buffering; overflow drops lowest priority and alerts, rather than growing without limit.
- **Replay.** Every event is persisted; after a crash, replay from the last acknowledged offset. Replay is read-only by construction: it re-emits, it does not re-execute (see 2.A).

### 5.3 Routing rules are data

```
rule:
  when: event.type == "issue.opened" AND event.object.labels CONTAINS "bug"
  then: dispatch → L5.triage
  priority: high
  tenant: {tenant-id}
```

Rules live in config (L1), not in code: a new rule ships without a redeploy, and the rule set is auditable in git next to the policies it references.

### 5.4 Two dedupe layers, not one

| Layer | Key | Survives | Purpose |
|---|---|---|---|
| A-2 firewall (event) | `(source_id, object_ref, event_type, payload_hash, window_id)` | webhook retries, adapter re-reads | one job per logical event |
| L4 action (effect) | action-specific `action_key` (e.g. `(ci_run_id, patch_hash)`) | a *different* event that would repeat an effect | no duplicate push, no duplicate comment, no duplicate CI trigger |

The report's invariant I2 ("event dedupe and effect dedupe both recorded") is exactly this pair. Neither substitutes for the other.

---

## 6. L4: Action layer

`SOURCED` — `01 §II L4` (the fix-and-push loop and its audit trace), extended with the action-verb model the report assumes.

### 6.1 Closed loop

```
issue.opened (label=bug)
  → triage: LLM reads issue + related commits → draft patch
  → approval gate (L5): low risk → proceed; high risk → notify and wait
  → push feature branch + open PR
  → trigger CI
  → CI green → merge (or wait for the human)      ← see policy in report §21
  → CI red   → rollback, notify, record failure trace
  → close issue, persist trace
```

### 6.2 Action verbs

`RECONSTRUCTED`: the sources describe the loop as a narrative; the contracts above it need named, addressable verbs. Each verb is idempotent on its own `action_key`.

| Verb | Effect | Reversible | `action_key` |
|---|---|---|---|
| `vcs.push` | branch or commit written | compensatable (`git revert`, or delete branch before merge) | `(repo, head_sha)` |
| `pr.open` | PR created | compensatable (close) | `(repo, head_sha, base)` |
| `ci.trigger` | CI run started | not reversible, safe to repeat | `(repo, ref, config_hash)` |
| `pr.merge` | merge to base | **irreversible** | `(repo, pr, head_sha)` |
| `issue.close` | state change | compensatable (reopen) | `(repo, issue_id, reason_hash)` |
| `issue.label` | label added | compensatable (remove) | `(repo, issue_id, label)` |
| `notify.send` | message out | not reversible, deduped for 24h | `(channel, subject_hash)` |

The reversible/irreversible column is the input to 2.B: an action marked irreversible requires an approval binding (2.F) before it runs.

### 6.3 Trace record

`SOURCED` from `01 §II L4`, the compliance artefact each action writes.

```yaml
trace:
  issue_id: 42
  triggered_by: "gitlab.webhook"
  patch_files: ["src/parser.ts", "src/schema.ts"]
  llm_model: "ollama/qwen-14b"
  ci_run: "gl-42-run-7"
  status: "merged"
  approver: "human:alice"
  ts_start: "..."
  ts_end: "..."
```

Three rules the trace must satisfy, because 2.G and 2.E read it:

1. **Hashes, not copies.** `input_hash` / `output_hash`, so the record is verifiable without storing repository content.
2. **One record per action, one `trace_id` per job.** The chain L4 → L3 → L1 must be reconstructable from either end.
3. **Written before the effect is acknowledged.** A push that succeeded but was not traced is an untraceable mutation, which is exactly what P4 forbids.

### 6.4 What L4 never decides

L4 does not know why it acts. It receives a directive (from L5) with the artifact hashes it must act on, and it fails closed on a hash mismatch (`stale_input`) rather than acting on a stale directive. This is the layer where the report's artifact-binding invariant (I14) is actually enforced.

---

## 7. L5: Orchestration and decision

`SOURCED` — `01 §II L5` (decision table, approval matrix), `02 §5.3` (rules as data), report §13.2 (routing score), `04` (ranking). This is the layer the report calls "the decision plane": everything it describes as a `decision:` row happens here.

### 7.1 What is decided where

| Scenario | Method | Model | Emits |
|---|---|---|---|
| Event triage (label, priority, is-bug) | rule engine (regex + keywords) | none | `route_team.*` input |
| Draft patch (read issue, locate, write) | LLM, draft tier | local | `patch.generated` |
| Complex or cross-file refactor | LLM, verify tier | paid API | `patch.generated` |
| Multi-repo linkage (A affects B) | rules + LLM assist | local | `work.split` |
| Team selection | rules + score | none | `route_team.routed` |
| Risk classification, approval requirement | rules + policy | none | `approval.requested` |
| Cost / SLA reports | statistics + templates | none | digest |

The asymmetry is deliberate: **the LLM is used for judgement over content, never for routing, gating or bookkeeping.** A model that decides whether to approve its own work has no independence, and a model that computes a queue order is an expensive way to get a non-deterministic queue.

### 7.2 Model tiers

`SOURCED` from `01 §II L5` (80/20 split), made explicit by `POLICY` P8:

| Tier | Model class | Work | Escalation |
|---|---|---|---|
| draft | local 14B (7B acceptable for small diffs) | first draft, revisions, mechanical edits | `coder_round >= max-1`, `security` label, or protected path → verify tier for the final round |
| verify | paid mini | pre-review, QA triage, correctness/architecture review, "what to fix" instruction | never downgraded to draft |
| security | paid pro | security review, secret scanning triage | never downgraded, ever |
| none | rule engine | routing, gating, ranking, reports | — |

Budget consequence: the cost per job is dominated by the verify tier's *call count*, not by the draft tier's *token count*. That is why the feedback ceiling in `team_review` (≤ 5 reasons, ≤ 200 characters) is a cost control, not a formatting preference.

### 7.3 Approval gate

`SOURCED` from `01 §II L5`, with the risk classes the report uses in §21.

| Risk | Criteria | Approval | SLA |
|---|---|---|---|
| Low | ≤ 3 files, ≤ 50 lines, single repo, no protected path | auto-proceed (recorded as `auto (low-risk)`) | < 10 min |
| Medium | 4–10 files, or 2 repos | 1 reviewer | < 2 h |
| High | > 10 files, or touches `auth` / `payment` / `migrate` / CI config | 2 reviewers (one security) | < 24 h |
| Critical | irreversible action on a protected object, or break-glass request | 2 reviewers + post-hoc review | immediate, reviewed within 24 h |

Auto-approval is a *recorded* decision with a policy version, not a missing decision. Any change to the artifact after approval invalidates it (2.F).

### 7.4 Team routing

`SOURCED` from report §13.2, restated here because it belongs to this layer:

```
candidates = teams.filter(
    capabilities ⊇ required
  ∧ placement allows the object
  ∧ health != open
  ∧ depth < cap)

route_score = 0.40 × least_loaded
            + 0.25 × slo_slack
            + 0.20 × cost
            + 0.10 × affinity
            + 0.05 × fair_share
```

Two constraints that are not visible in the formula:

1. **No capable team is a decision, not an error** (`route_team.no_capable_team`) — the job stays queued with a reason the operator can read.
2. **Routing never overrides a lease.** A job already leased to a team is not re-routed while the lease holds; expiry (A-4.4) is the only path back into the pool.

### 7.5 Decision record

Every branch above writes one row: `decision_id`, `ts`, `tenant_id`, `correlation_id`, `stage`, `decision`, `reason_code`, `inputs`, `actor`, `policy_version`. §15.7 defines the store. Two rules: the row is written **before** the effect (so a crash leaves a decision with no effect, never an effect with no decision), and `inputs` carries hashes rather than payloads.

---

## 8. L6: Human interface

`SOURCED` from `01 §II L6`.

| Channel | Purpose | Notes |
|---|---|---|
| Web console | dashboard, object management, approvals, the 2.G decision view | loopback or internal network only; never public |
| CLI | development, debug, emergency override | kept in production as the break-glass path |
| Chat bot (Slack / Teams) | approval notifications, natural-language trigger | "fix issue #42" enqueues; it does not approve |
| Email / scheduled digest | SLA and cost reports | weekly by default |

**The interface is not a control plane.** Nothing on L6 can bypass L5's gates; a human approval is an L5 event (`console.approval`) with an actor and a `context_hash`, and break-glass writes a `mode: break_glass` record that the audit surface highlights for 30 days. The 2.G views themselves are specified in `Final_report.en.md` Parts III–VI and are not repeated here.

---

## 9. Cross-cutting concerns

`SOURCED` from `01 §III` (the "corporate-grade" add-ons). Each is a property of every layer, which is why none of them gets a layer of its own.

| Concern | Design | Consequence for the layers |
|---|---|---|
| **Multi-tenancy** | `tenant_id` on every table and every event; `X-Tenant-Id` on the API | L1 lookups, A-1 queue, L3 bus, cost ledger and decision log are all tenant-scoped; a query without `tenant_id` is refused rather than defaulted |
| **Audit log** | append-only, WORM storage | written by L4 on every mutation and by L5 on every decision; never updated, only appended |
| **RBAC + SSO** | corporate IdP; service accounts on mTLS | `rbac` table in L1; a team's `capabilities` are claims, not permissions — permission to mutate still comes from `rbac` |
| **DR / backup** | daily snapshot, offsite; queue persistence | RPO < 24 h; the dedupe journal and lease table are part of the backup set or a restore silently duplicates work |
| **Rate limiting & circuit breaking** | per-repo event rate > 100/h → batch; LLM 429 → exponential backoff; team health `open` → routing excludes | A-2 rate cap is the first gate, A-4.8 the last |
| **Observability** | one `trace_id` spans event → model → patch → CI → merge; dashboards for event volume, fix success rate, mean closure time, cost | L1 trace + cost ledger are the sources; 2.G is the human rendering |
| **Compliance tags** | `compliance:pci` / `compliance:hipaa` on a repo | a tagged object forbids auto-merge regardless of risk class; the gate reads the tag from L1, not from the PR |

---

## 10. Operational envelope

`SOURCED` from `01 §IV–§VII`. Kept because the layer contracts above are only affordable inside this envelope — a design that costs 20× to run is not the same design.

### 10.1 Rollout

| Phase | Duration | Deliverable | Acceptance |
|---|---|---|---|
| C0 Foundation | 2 weeks | object directory + 2 adapters + credential vault + RBAC | `repo:fsi` resolves across platforms; a non-owner cannot trigger a write |
| C1 Event bus | 2 weeks | webhook receiver + stream + triage rules + bot notifications | issue opened → labelled + notified within 30 s, zero manual |
| C2 Fix & push | 3 weeks | patch generation + CI trigger + approval gate + merge + trace | one bug issue end-to-end < 10 min; high risk goes through approval; trace complete |
| C3 Multi-tenant & compliance | 2 weeks | tenant isolation + SSO + WORM audit + rate limiting + dashboards | 2 BUs with isolated data; tamper-proof audit; live dashboards |
| C4 Cost & sources | ongoing | second source, larger local model, monthly cost report | API spend under target; adding a source is one adapter |

### 10.2 Steady-state cost

| Item | Estimate | Basis |
|---|---|---|
| local inference | $0 (≈ $3 electricity) | 80% of events |
| paid API | $50–80 / month | 500 events × 20% × ~$0.02 per call |
| control node (VPS after C3) | $20–40 | 4C8G single node |
| CI minutes | $10–30 | 200 runs × 10 min |
| logging / monitoring | $0 | self-hosted |
| **total** | **≈ $80–150 / month** | against $500+ for enterprise SaaS |

### 10.3 Trade-offs accepted

| Trade-off | Choice | Risk accepted | Mitigation |
|---|---|---|---|
| SQLite vs PostgreSQL | SQLite until multi-tenant | migration deferred | one migration script; < 100k rows is not pressure |
| local vs pure API | local primary | a 14B model errs on cross-file refactors | high-risk work is forced to the verify tier (P8) |
| auto-merge vs manual | auto for low risk only | a wrong auto-merge lands on main | CI all green + ≤ 3 files + single repo; one-click revert |
| monolith vs services | modular monolith | one deploy unit | re-split above 3 maintainers |

---

## 11. Appendix A-1: Bounded job queue

`SOURCED` from `03 §A-1`. The queue is where concurrency, ordering and back-pressure are governed; workers pull from it and never receive bus events directly.

### 11.1 Core properties

| Property | Design choice | Rationale |
|---|---|---|
| Bounded depth | hard cap (e.g. 5,000 pending per tenant) | prevents unbounded growth in a storm; overflow signals back-pressure upstream |
| Tiered priority | `critical` (P0 security / SLA breach), `standard` (bug fix), `background` (sweeps) | critical jumps the queue; background never starves critical |
| Per-resource concurrency | max N in flight per repo / object, default 1–2 | two workers must not push conflicting patches to one branch |
| Global concurrency cap | max M workers across all resources, tunable 4–8 | bounds total model / CI / API pressure |
| FIFO within tier | arrival order | deterministic; keeps traces readable |
| Preemption | critical may interrupt a background job mid-model-call (checkpoint + resume) | keeps P0 latency under 2 min on a saturated queue |

### 11.2 Job envelope

```
job_id          : ULID (monotonic, sortable)
tenant_id       : scoping
priority_tier   : critical | standard | background
resource_ref    : object-directory ID (e.g. "repo:fsi")
trigger_event_id: back-pointer to the bus event that created this job
dedup_key       : composite (A-2)
created_at      : ts
deadline_at     : ts (optional; exceeded → escalate or drop per policy)
status          : queued → running → succeeded | failed | dropped
retry_count     : int
retry_backoff   : exponential, capped (30 s → 2 min → 10 min, max 3)
trace_id        : propagates through every downstream call (model, git, CI, ticketing)
sort_key        : written by A-3 at enqueue time
```

### 11.3 Back-pressure and overflow

| Signal | When | Action |
|---|---|---|
| Soft | depth > 70% of cap | admit but tag `deferred`; the model router deprioritises; notify operator |
| Hard | depth = cap | reject at A-2 with `queue.full`; log; alert via L6 |
| Per-resource saturated | all slots for a repo in use | that repo's jobs wait; other repos proceed, no global stall |
| Worker crash | model / CI call times out or the process dies | job requeued with `retry_count + 1`; after max retries → `failed`, trace persisted, incident ticket |

### 11.4 Failure and recovery

- **Crash-safe.** Queue state is persisted. On restart, `running` jobs are requeued; idempotency is guaranteed by A-2 plus the per-action `action_key` (L4), not by the queue.
- **Poison jobs.** Jobs exceeding max retries move to a dead-letter partition; an operator or a sweeper may inspect, replay or drop them permanently.
- **Trace continuity.** Every status transition appends one line: `job_id, ts, from, to, reason`. This is the SOX / ISO 27001 trail — the queue's only mandatory output besides the job itself.

### 11.5 Relationship to `team_patch`

The report's `blocked` states (waiting on CI, waiting on approval) are **not** queue states: a job blocked on CI holds a lease but occupies no worker slot, and is therefore not counted against the per-resource concurrency limit. Counting them would let one slow pipeline starve a repository.

### 11.6 Combined failure-mode matrix

`RECONSTRUCTED` — the source table (`03 §A-3`) is truncated mid-row in the only surviving copy, so the rows below are rebuilt from `03 §A-1.4`, §A-2.3 and §A-2.5. Treat the outcomes as the contract, not the wording.

| Scenario | Firewall | Queue | What the operator sees |
|---|---|---|---|
| Same webhook payload retried ×3 in 20 s | 1st admit, 2nd–3rd rejected (`duplicate`) | one job | one job, two audit rejects with `original_job_id` |
| Same logical event re-delivered after the window | admitted (new window) | one job, keyed by `action_key` at L4 | no duplicate effect; second run is a no-op |
| Source exceeds rate cap | dropped (`rate_cap_exceeded`) | none | `rate_cap_drops` counter + alert to L6 |
| Queue at hard cap | rejected (`queue.full`) | none | `queue_full_rejects`; back-pressure flag raised to L3 |
| Job fails, retried twice, fails again | n/a | dead-letter | `failed` + trace + incident ticket |
| Worker dies with lease held | n/a | — (see A-4.4) | lease expires, job requeued; no duplicate effect |
| Duplicate streak > threshold | `webhook storm` alert | queue keeps draining | one alert, not thousands of reject logs |

---

## 12. Appendix A-2: Idempotency firewall

`SOURCED` from `03 §A-2`. Sits between L3 and A-1: every normalised event passes the gate before a job exists.

### 12.1 Deduplication key

| Component | Source | Note |
|---|---|---|
| `source_id` | adapter tag (`gitlab`, `jira`, `cron-sweep`) | identifies the producer, asserted by the adapter |
| `object_ref` | normalised object ID | stable ID from L1, never a path |
| `event_type` | canonical verb | adapter maps platform verbs onto the canonical set |
| `payload_hash` | SHA-256 of **semantically significant** fields | ignores timestamps and session tokens, so a re-delivery still dedups |
| `window_id` | `floor(unix_ts / window_size)`, e.g. 5-minute buckets | same key in this or the previous window counts as duplicate |

Composite key = `(source_id, object_ref, event_type, payload_hash, window_id)`.

Window sizing is per source and it is the one parameter that will bite: a ticketing system that legitimately emits three `status.changed` events in 20 s (human save, bot tag, SLA bump) needs a **short** window (≤ 30 s); a cron sweep with a 5-minute cadence needs a **long** window (≥ 6 min) to absorb re-reads.

### 12.2 Decision logic

```
ON event received:
  1. compute composite key
  2. look up key (in-memory LRU + persisted journal)
     ├─ HIT  → REJECT
     │         write audit {ts, event_id, action: "rejected",
     │                      reason: "duplicate", original_job_id}
     │         increment per-source duplicate counter
     │         if duplicate_streak > threshold (e.g. 50/min):
     │             raise "webhook storm" alert to L6
     └─ MISS → ADMIT
               persist key (TTL = window_size + grace)
               forward to A-1
```

### 12.3 Per-source rate cap

| Parameter | Default | Purpose |
|---|---|---|
| burst | 20 events / 10 s | absorb a release-day spike |
| sustained | 5 events / min | stop a misconfigured webhook flooding the bus |
| on exceed | drop + log + alert | dropped events are never silently lost |

This is a firewall in the classic sense: it blocks abusive traffic even when every event is individually unique.

### 12.4 Storage and tuning

| Aspect | Recommendation |
|---|---|
| store | in-memory LRU (hot) + append-only journal (cold, audit). Size ≈ `sources × window × events/min × key_bytes`; five sources at 10 events/min ≈ 1.2 MB |
| persistence | the journal is the source of truth; memory is a cache. A crash replays the last N entries to rebuild the LRU |
| eviction | keys expire at `window_size + 30 s`; no indefinite retention |
| observability | export `dedup_hits`, `dedup_misses`, `rate_cap_drops`, `queue_full_rejects`, `storm_alerts`, per source |

### 12.5 Interaction with the queue

The firewall admits only events that survive both dedup and rate cap. At hard cap it rejects with `queue.full` — a distinct reason from `duplicate`, because one means "misbehaving source" and the other means "we are saturated". The firewall is stateless with respect to queue depth; it only passes the rejection through, plus a shared `backpressure` flag so L3 can throttle ingestion.

---

## 13. Appendix A-3: Job ranking and heaviness scoring

`SOURCED` from `04`. Static tiers set the coarse order; within a tier, a heaviness score sets the fine order. The score is computed **at enqueue time**, not at dequeue time, so the queue can keep a pre-sorted list per tier.

### 13.1 Dimensions

| # | Dimension | Signal | Default weight | Note |
|---|---|---|---|---|
| 1 | model cost estimate | `est_tokens × unit_price` from the template or last run | 0.30 | a multi-turn fix ≈ 5 calls; a tag sweep ≈ 0 |
| 2 | CI duration | historical P95 of build + test + deploy | 0.25 | full regression 20 min vs lint-only 2 min |
| 3 | dependency depth | downstream jobs consuming the same artifact | 0.15 | a schema change rebuilds 6 services |
| 4 | resource contention | pushes to the branch in the last hour + in-flight jobs on the repo | 0.15 | five concurrent pushes to `main` → schedule later |
| 5 | SLA urgency | `deadline − now`, inverted | 0.10 | a P0 breach at T-15 must jump the queue |
| 6 | retry penalty | `retry_count × last_failure_duration` | 0.05 | repeated failure → schedule more conservatively |

### 13.2 Score and ordering

```
norm(x) = (x − x_min) / (x_max − x_min)            // 0.0 … 1.0, rolling 24 h window
norm(sla_urgency) = 1 − norm(deadline − now)        // tighter → higher

heaviness(job) = 0.30·norm(llm_cost)
               + 0.25·norm(ci_p95)
               + 0.15·norm(dep_depth)
               + 0.15·norm(contention)
               + 0.10·norm(sla_urgency)
               + 0.05·norm(retry_penalty)

aging(job)     = 0.98 ^ (wait_seconds / 60)         // score × 0.98 per waiting minute
sort_key(job)  = heaviness × aging × tier_mult
tier_mult: P0 → 3.0, P1 → 1.5, P2 → 1.0
```

The queue pops the highest `sort_key` within the active tier; tiers are drained in order, so a light P0 still outranks a heavy P1. That is intentional, not a bug.

### 13.3 Cold start and recalibration

| Phase | Window | Behaviour |
|---|---|---|
| cold start | day 0–7 | static defaults; `ci_p95` uses a 15-minute placeholder |
| warming | day 8–14 | blends measured and static 50/50 |
| steady | day 15+ | fully data-driven from P95, actual cost, real contention |

A weekly job (P2, Sunday 02:00 UTC) recomputes the P95 windows and writes a new profile; the scorer hot-reloads within one queue cycle.

### 13.4 Configuration

```yaml
scoring:                    # orchestrator/scoring/profiles/default.yaml
  weights:
    llm_cost:       0.30
    ci_p95:         0.25
    dep_depth:      0.15
    contention:     0.15
    sla_urgency:    0.10
    retry_penalty:  0.05
  aging:
    half_life_sec:  3600
    decay_base:     0.98
  tier_multipliers:
    P0: 3.0
    P1: 1.5
    P2: 1.0
  cold_start:
    duration_days:  7
    ci_p95_default: 900
  tenant_overrides:
    acme-corp:
      weights:
        ci_p95: 0.35
        llm_cost: 0.20
```

### 13.5 Guardrails

- **All-zero signals** (new tenant, no history): every score is 0, the queue degenerates to FIFO within tier. Safe default; nothing is favoured, nothing starves.
- **Infinite contention**: normalises to 1.0 but is capped; the per-resource concurrency limit in A-1 is the real throttle, the score only nudges order.
- **SLA breach at P0**: urgency maxes and `tier_mult` is 3.0, so even a one-line P0 config fix outranks a heavy P1 job.
- **Score oscillation**: the 7-day window and the Sunday recalibration smooth P95 spikes; an admin may pin weights to freeze a profile.

### 13.6 Relationship to the report's `priority_score`

`RECONSTRUCTED` — two scoring models exist in the corpus and they are **not the same formula**:

| Model | Weights | Where |
|---|---|---|
| A-3 heaviness (this appendix) | cost .30, CI .25, dep .15, contention .15, urgency .10, retry .05 | `04` |
| report `priority_score` | SLA .45, dependency .35, wait .20 | `Final_report.en.md` §13.2 |

They answer different questions: A-3 orders *work inside a queue*, the report's score orders *jobs across the global queue at admission*. Both can be true at once if you keep them separate: admission score in L5's queueing path, A-3 heaviness inside A-1. Merging them into one number would let an admission preference silently reorder an already-admitted tier. **This is an open question for the owner (§18, Q3).**

---

## 14. Appendix A-4: Team contract

`RECONSTRUCTED` — nothing on disk defines A-4. The report cites `A-4.2` (routing), `A-4.3` (contract), `A-4.4` (lease), `A-4.5` (handoff) and `A-4.8` (health) twelve times; `05` supplies registration and lease *diagrams* but no field-level contract. What follows is the minimum that satisfies the citations and the report's own state machine. Every field name in monospace is already used somewhere in the report.

### 14.1 What a team is

A team is a **self-registering, pull-based executor** with declared capabilities and a budget, running in its own OS environment. The orca never pushes work to a team and never holds a route into a team's network; a team only needs a route to the orca. That asymmetry is what allows teams behind NAT, in different OSes, on different networks.

### 14.2 Registration (A-4.1)

```
POST /teams/register           (mTLS)
{ team_id, capabilities[], model_tier, os, slots, budget_cap, placement }
→ orca: validate · store · start heartbeat tracker · add to the routing pool
```

| Field | Meaning | Consequence if wrong |
|---|---|---|
| `capabilities[]` | what the team can do (`patch`, `review`, `autopilot`, language/ecosystem tags) | routing sends work the team cannot execute — it must then `cancel` and count as a rejection |
| `model_tier` | local / paid-mini / paid-pro mix the team may use | cost accounting mis-attributes spend; a team with a paid tier can silently raise the cost of a job |
| `os` | execution environment | placement rules and tool assumptions break |
| `slots` | concurrent jobs the team will accept | over-dispatch: the team queue grows, lease TTLs expire, work churns |
| `budget_cap` | the job budget the team will honour before refusing | a team that ignores it becomes the cost hot spot |

Self-registration means zero orca config per team: adding a team is two files and one command. Re-registration after a restart is idempotent on `team_id` — a team rebooting must not appear twice in the candidate pool.

### 14.3 The five methods (A-4.3)

| Method | Semantics | Must not |
|---|---|---|
| `canHandle(job) → {accepted, reason}` | capability and placement check, cheap and synchronous | execute anything, or call another team |
| `capacity() → {free_slots, depth, budget_remaining}` | current willingness to accept | report optimistic numbers to win work |
| `health() → {state: ok \| degraded \| open, since, detail}` | self-assessment plus dependency state | report `ok` while its model or CI path is failing |
| `execute(job, lease) → stream of events, final JobResult` | run the full pipeline under the lease | write outside its own artifacts; act without a live lease |
| `cancel(job_id) → ack` | stop at the next checkpoint, release the lease | leave partial external effects untraced |

`execute` streams: sub-state transitions, artifact hashes and decisions flow back as events, so 2.G can render a job while it runs rather than only after it ends.

### 14.4 Lease (A-4.4)

```
orca → team:  lease { job_id, ttl = 30m, attempt }
team → orca:  heartbeat every 30s   (renews the lease)
team → orca:  result + artifacts
orca → team:  ack + release
```

| Situation | Outcome |
|---|---|
| team crashes mid-job | lease expires → orca requeues the job |
| team OS reboots | lease expires → another team may take it |
| network partition | team keeps working offline; on reconnect the lease renews, or the job requeues |
| orca crashes | teams finish in-flight work and report on reconnect; new work waits |
| job runs long | heartbeat renews; orca extends |

Net effect: the orca never assumes a job is dead — it waits for a lease to expire; a team never assumes work is lost — it holds the result until acked. Long-blocked sub-states (waiting on CI, waiting on approval) use a longer TTL with heartbeat, and consume **no worker slot**.

### 14.5 Handoff (A-4.5)

A handoff moves a job *between teams* without re-queuing it as new work.

```
handoff.requested {
  job_id, from_team, to_team,
  context_bundle: {artifact hashes, budget_consumed, coder_round, reason},
  reason: enum
}
→ validate: max_handoffs (default 3) · context_hash matches the artifacts · budget accumulates
→ decision: handoff.accepted → the target team's queue
```

Three rules the report depends on: **budget accumulates across the handoff** (a job cannot reset its burn by changing team), **the context bundle carries hashes, not payloads** (so a stale bundle is detectable), and **a rejected handoff returns the job to its origin team with a reason** rather than dropping it.

### 14.6 Result and acknowledgement (A-4.6)

`JobResult` carries `status`, artifact hashes, `budget_consumed`, `decisions[]` and a terminal reason. The team keeps the result until the orca acks; an ack is what releases the lease. If the orca never acks, the team retries delivery with backoff — a result that is ready but unacked is not a failure, and must not be recomputed.

### 14.7 Placement (A-4.7)

`placement` is the rule that decides *which OS/network a job may run in*: repo-level constraints (e.g. an internal-network runner required for a private CI), tenant residency, and capability tags. Placement is evaluated during routing (§7.4), not by the team, because a team cannot know what else exists in the fleet.

### 14.8 Health and circuit breaking (A-4.8)

| Signal | Source | Effect |
|---|---|---|
| heartbeat missed ×2 | lease tracker | `degraded`; no new dispatch, in-flight leases honoured |
| lease expiry rate over threshold | orca metrics | `open`; excluded from routing, emits `team.health.changed` |
| dependent model/CI unreachable | team's own health probe | `degraded` with `detail`, so routing can prefer a healthy peer |
| `open` for N minutes with a clean probe | orca | half-open: one trial job, then `ok` or back to `open` |

A team marked `open` is excluded from `candidates` in §7.4 — that exclusion, not the alert, is what actually protects the fleet. The alert exists so a human learns *why* capacity dropped.

---

## 15. Governance contracts (2.A–2.G)

`RECONSTRUCTED` — 65 references, no definitions. What follows is stub depth: the fields and rules the report and the project brief already assume, so the citations resolve, with the genuinely undecided points listed for a ruling rather than invented. Each subsection ends with the question that must be answered before implementation.

### 15.1 2.A — Replay

Two different operations, often conflated:

| Mode | Does | Does not | Produces |
|---|---|---|---|
| `audit` replay | rebuilds state from the log: re-derives sub-states, verdicts and 2.G nodes | re-run any agent, model call or CI job | a reconstructed view, marked `replayed: true` |
| `re-execute` | runs the job again from a chosen boundary | promise the same artifacts | a new `lease_id`, a new attempt, new decisions |

Fields: `replay_id`, `job_id`, `correlation_id`, `mode (audit | re-execute)`, `from_decision_id`, `boundary`, `artifacts_reused[]`, `artifacts_recomputed[]`, `requested_by`, `ts`.

Rules: an `audit` replay must be safe to run in production at any time (it is read-only by construction); a `re-execute` is a new attempt and must not overwrite the original attempt's decisions — both stay visible under the same `correlation_id`.

**Q6:** does `re-execute` reuse paid review verdicts whose `patch_hash` still matches, or does it always re-review? (Reuse is cheaper; it also means a bad verdict survives a retry.)

### 15.2 2.B — Mutation ledger

Every L4 verb that changes something outside the system writes a ledger row.

| Field | Meaning |
|---|---|
| `mutation_id`, `correlation_id`, `job_id` | identity and chain |
| `verb` | `vcs.push`, `pr.open`, `pr.merge`, `ci.trigger`, `issue.close`, `issue.label`, `notify.send` |
| `target` | object ID + platform instance |
| `before_hash` / `after_hash` | state hashes, not diffs |
| `reversible` | `compensatable` \| `irreversible` |
| `compensation` | handle for the compensating action (`git revert` sha, close-PR id) or `null` |
| `approval_id` | required when `irreversible` |

Rules: an `irreversible` mutation cannot be recorded without an `approval_id` (2.F); the compensator is named at write time, not invented at rollback time; a compensation is itself a mutation and gets its own row pointing at the original.

**Q2:** who owns the compensator — the team that made the mutation (it knows the repo) or the orca (it knows the ledger)? And does a `merge` on a protected branch have any compensator at all, or is it simply flagged `irreversible` with no recovery path?

### 15.3 2.C — Scoring

The report uses scoring twice, for two different allocations:

| Score | Inputs | Allocated | Effect |
|---|---|---|---|
| `risk_score.cost_ratio` | diff size, file sensitivity, model tier, historical cost | `job.team_budget_cap` | how much a job may spend |
| `priority_score` | SLA .45, dependency .35, wait .20 | queue position / tier | which job is admitted first |

Rules: both are computed at admission, both are recorded in the decision row, and neither may be recomputed mid-flight by a team (a team that can raise its own budget has no budget). Cost-ratio must come from measured history, not from a constant, or the cap is a guess wearing a number.

**Q7:** is `cost_ratio` tenant-wide or per `(template_id, repo)`? The report says per `(template_id, agent_role)` for *reporting*; a cap needs a coarser basis.

### 15.4 2.D — Resource locks

Named, lease-based, ordered acquisition.

| Lock | Scope | Purpose |
|---|---|---|
| `ship:rebase` | per repo | mutual exclusion on rebasing a branch — two jobs must not rebase the same branch at once |
| `repo:<id>:branch:main` | per repo | read-only guard: no direct write to the default branch, ever |
| `repo:<id>:pr:<n>` | per PR | one job owns a PR at a time (no duplicate comment storms, no racing merges) |
| `team:<id>:slot:<n>` | per team slot | a slot is held by one job, so concurrency limits are enforced by the lock rather than by hope |

Rules: a lock is acquired in **canonical order** (`repo` → `branch` → `pr` → `slot`), never nested in reverse, or two jobs deadlock; every lock has a holder, a TTL and a renewal path identical to A-4.4; lock contention writes a decision (`lock.waiting`) rather than silently sleeping; a job that cannot acquire within its deadline fails with a reason, not with a timeout.

**Q4:** is `ship:rebase` per repo or per branch? Per repo is simpler and costlier (one rebase blocks all work on that repo).

### 15.5 2.E — Cost accounting

Aggregation basis: `(tenant_id, job_id, template_id, agent_role)` per call row in the cost ledger — model, tokens in/out, unit price snapshot, cost, purpose.

Rules: the price snapshot is stored with the row (a later price change must not rewrite history); budget checks read the *sum of rows*, never a cached counter, or a crash between counter and ledger breaks the cap; a job's spend is summed across handoffs (A-4.5) and across attempts (2.A), so the cap covers the job, not the attempt.

Reported views: per job (budget view, report §57), per team, per `(template, role)`. The `reviewer` role on the verify tier is the expected hot spot — which is exactly what P8 and report §9.1 are designed to bound.

**Q8:** is the cap enforced by refusal (job fails at the boundary) or by degradation (downgrade the draft tier, keep going)? Refusal is honest and cheap to implement; degradation protects completion but makes the cap soft.

### 15.6 2.F — Approval gate

```
approval.requested { approval_id, job_id, risk_level, approvers[], context_hash, sla }
approval.granted   { approval_id, by[], mode: normal | break_glass, context_hash }
approval.denied    { approval_id, by[], reason }
```

`context_hash` binds the decision to the exact artifacts reviewed: the review verdict hash, the commit's `patch_hash`, and the PR body hash. Any of them changing invalidates the approval — the gate re-opens rather than silently carrying a stale consent.

Rules: the requester may never be an approver (a team cannot approve its own work); `break_glass` requires a reason and produces an audit-highlighted record with a post-hoc review deadline; an approval is consumed by exactly one mutation.

**Q3:** does `context_hash` cover cost as well (approved at $0.20, spent $0.26)? Including it means a cost overrun re-opens approval, which is correct but noisy.

### 15.7 2.G — Decision log

The store, not the view (the view is `Final_report.en.md` Parts III–VI).

| Field | Meaning |
|---|---|
| `decision_id`, `ts`, `tenant_id` | identity |
| `correlation_id` | the chain key from webhook to merge |
| `stage` | `firewall`, `queue`, `route_team`, `team_patch`, `team_review`, `approval`, `merge`, `recon` |
| `decision` | the outcome, as a verb (`routed`, `rejected`, `APPROVED`, `handoff`, …) |
| `reason_code` | machine-readable cause |
| `inputs` | hashes and counters, never payloads |
| `actor` | human, team agent role, or system component + run id |
| `policy_version`, `prompt_version`, `model_id` | what produced the decision |

Rules: append-only; one row per decision, written **before** the effect; `correlation_id` is the only join key the views need; `team_internal` rows are written by teams and folded by the view rather than emitted on the bus (§5.1); a decision with no `reason_code` is a bug — the field is not optional, because "why" is the product.

**Q5:** is `policy_version` a git sha, a semver, or a date? The three appear in the corpus; one must win, or audit queries cannot compare decisions across time.

---

## 16. Invariants

`PARTIAL` — only six are stated anywhere in the corpus. They are restated here so a layer change can be checked against them.

| ID | Invariant | Enforced at |
|---|---|---|
| **I11** | A full team returns work to the global queue (spillback); work is never silently dropped | L5 routing + A-1 |
| **I14** | Every downstream consumer verifies the upstream artifact hash; mismatch → `stale_input` | L4 (§6.4) |
| **I15** | `team_review` never modifies artifacts; it produces verdicts and advice only | `team_review` |
| **I16** | Reviewer context is whitelisted per role; no reviewer sees artifacts outside its lane | `team_review` |
| **I17** | A `SuggestedPatch` is never adopted as a `Patch`; the coder regenerates | `team_patch` |
| **I18** | All model IDs in a review `model_pair` differ | `team_review` |

**RESERVED — unassigned:** `I1`–`I10`, `I12`, `I13`. Nothing in the corpus references them, so nothing can contradict them; they are holes in a numbering, not missing statements. Do not cite one. Either allocate them deliberately (a numbered invariant is a strong commitment) or retire the range in the next revision — leaving them dangling invites someone to invent them later, and an invented invariant reads exactly like a real one.

---

## 17. Coverage: which citation now resolves where

| Cited as | Resolves to | Status |
|---|---|---|
| `L1`–`L6` | §3–§8 | SOURCED (L1–L3 from `02`, L4–L6 from `01`, reconciled per C1) |
| `A-1` queue | §11 | SOURCED (`03 §A-1`) + A-1.6 RECONSTRUCTED (source truncated) |
| `A-2` firewall | §12 | SOURCED (`03 §A-2`) |
| `A-3` | §13 | SOURCED (`04`); collision with the failure matrix resolved per C2 |
| `A-4.1`–`A-4.8` | §14 | RECONSTRUCTED (`05` diagrams + report usage) |
| `2.A`–`2.G` | §15 | RECONSTRUCTED (stub depth; questions flagged) |
| `5A.3` | `base/05-appendix-5A-3-deployment-topology.md` | SOURCED, not restated here |
| `I11`, `I14`–`I18` | §16 | SOURCED |
| `I1`–`I10`, `I12`, `I13` | — | RESERVED, unassigned |
| `team_patch`, `team_review`, 2.G views, calibration, reconciliation | `Final_report.en.md` Parts I–VI | not restated here (canonical there) |

**Deliberately not covered here:** anything the report already defines. This file is the layer beneath it, and duplicating the report's contract text would create two sources of truth for the same field — the exact failure mode this document exists to fix.

---

## 18. Open questions

Each needs a ruling; none should be settled by whoever writes the code first.

| # | Question | Why it matters | Cheap default if you do not want to decide |
|---|---|---|---|
| Q1 | **Auto-merge.** `01` allows automatic merge for low risk (≤ 3 files, ≤ 50 lines); the report forbids it ("human always merges"); the project brief puts auto-merge out of scope | it decides whether L4 can merge without 2.F | follow the project scope: no auto-merge in `team_patch`, `01`'s rule stands only for a future autopilot tier |
| Q2 | **Compensation ownership** (2.B): team or orca; and does a protected-branch merge have any compensator | the difference between "reversible" and "we say it is" | orca owns the ledger, the mutating team owns the compensator; merge is flagged irreversible with no compensator |
| Q3 | **`context_hash` scope** (2.F): artifacts only, or artifacts + cost | a cost overrun re-opening approval is correct but noisy | artifacts only; cost is capped by 2.E, not by approval |
| Q4 | **`ship:rebase` lock scope** (2.D): per repo or per branch | per repo serialises all work on a repo | per branch, with a repo-level advisory flag |
| Q5 | **`policy_version` form** (2.G): git sha, semver or date | audit queries cannot compare decisions otherwise | the git sha of the policy bundle |
| Q6 | **Re-execute reuse** (2.A): may a paid verdict be reused after a re-execute | reuse is cheaper, and it also preserves a bad verdict | reuse only if `patch_hash` and `prompt_version` both match |
| Q7 | **`cost_ratio` basis** (2.C): tenant-wide or per `(template, repo)` | a cap on the wrong basis is a guess | per `(template, repo)`, tenant-wide as the fallback |
| Q8 | **Invariant range** (I1–I13): allocate or retire | a dangling range gets invented later | retire the range in the next revision |

---

*Assembled from `base/01`–`base/05`, the project brief, and `Final_report.en.md`. Sections marked `RECONSTRUCTED` are design decisions made here to make the citations resolve — they are not quotations, and `MANIFEST.md` records which ones are additions to the corpus.*
