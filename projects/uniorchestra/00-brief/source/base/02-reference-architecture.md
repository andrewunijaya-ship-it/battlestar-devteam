# Reference Architecture: Event-Driven, Multi-Source Code Orchestrator

## TL;DR

A mature orchestrator for corporate repo-stewardship is a **six-layer, event-driven control plane** where:

- All assets (repos, nodes, services, goals) are **registered objects** with stable IDs, not hard-coded paths.
- All triggers (platform events, timers, human commands) flow through a **single event bus**.
- All mutations (patch → push → CI → merge → close) are **traced, gated, and reversible**.
- All LLM work is **routed** (local-first, paid fallback) and **bounded** by a cost envelope.

The architecture is platform-agnostic, tenant-scoped, and designed so that adding a new source, a new device role, or a new decision rule never touches the core loop.

---

## 1. Design Principles (apply to every layer)

| # | Principle | Consequence |
|---|---|---|
| P1 | **Registry over hard-code** | Every object (repo, node, service, goal, template) lives in a typed directory; lookups are by stable ID + alias, never by file path or memory |
| P2 | **Adapter isolation** | Platform-specific API differences (auth, pagination, object shape, event schema) are confined to one adapter per platform; the core sees a unified interface |
| P3 | **Event-in, Event-out** | No layer calls another synchronously across boundaries; communication is via a typed event bus (synchronous RPC only within a layer) |
| P4 | **Traceable mutation** | Every write (git push, PR open, issue close, config change) produces an immutable trace record (who / what / why / when / outcome) |
| P5 | **Bounded autonomy** | LLM-generated patches go through a gate (CI must pass, diff-size cap, label policy) before merge; human approval is configurable per risk class |
| P6 | **Cost envelope** | A metering layer tracks inference spend per tenant per period; policies can throttle, downgrade, or halt |
| P7 | **Graceful degradation** | If the inference engine is down, the orchestrator still performs rule-based triage and queues LLM work; if a platform is unreachable, that adapter degrades without blocking others |

---

## 2. Layered Architecture (6 Layers)

```
┌──────────────────────────────────────────────────────────────────┐
│  L6  HUMAN INTERFACE                                            │
│  Console · CLI · Bot (messaging channel) · Scheduled digest      │
├──────────────────────────────────────────────────────────────────┤
│  L5  ORCHESTRATION BRAIN                                         │
│  Rule engine · LLM router · Approval gate · Policy engine       │
├──────────────────────────────────────────────────────────────────┤
│  L4  EXECUTION (ACTION)                                         │
│  Patch generator · VCS client · CI trigger · State closer ·     │
│  Notifier                                                        │
├──────────────────────────────────────────────────────────────────┤
│  L3  EVENT BUS                                                  │
│  Ingest · Fan-out · Persist · Replay · Back-pressure            │
├──────────────────────────────────────────────────────────────────┤
│  L2  PLATFORM ADAPTERS (one per source)                         │
│  Auth · Object sync · Event translator · Webhook receiver       │
├──────────────────────────────────────────────────────────────────┤
│  L1  OBJECT DIRECTORY + STATE STORE                              │
│  Registry (typed objects) · Trace log · Cost ledger · Config    │
└──────────────────────────────────────────────────────────────────┘
```

> **Dependency rule:** layers may only call the layer directly below. L5 may read L1 directly for lookups (synchronous), but all *mutations* go through L4 → L3 → L1 trace.

---

## 3. L1 – Object Directory & State Store

### 3.1 Purpose

A **typed, queryable registry** of every first-class object the system knows about. Replaces "it's in my head" with `resolve("alias") → ObjectRecord`.

### 3.2 Object Types (generic, no platform-specific naming)

| Type | Key fields | Example alias |
|---|---|---|
| `repo` | id, name, default-branch, source-platform-ref, ci-endpoint, ssh-key-ref | `repo:fsi` |
| `node` | id, role (host / worker / runner / edge), address, auth-ref, health | `node:primary` |
| `service` | id, owner-repo, deploy-target, port, health-check | `svc:api-gw` |
| `goal` | id, title, status, linked-repos[], linked-nodes[] | `goal:corrupt-ai` |
| `template` | id, type (issue-triage / patch-gen / ci-config), prompt-ref, budget | `tpl:bug-fix` |
| `webhook-sub` | id, source-platform-ref, event-type, handler-ref | `wh:gh-issue-open` |

### 3.3 Resolution Contract

```
resolve(alias: string, type?: ObjectType) → ObjectRecord
resolve("fsi")                → { id, name, platforms: [srcA, srcB], … }
resolve("node:primary")       → { id, role, address, … }
list(type="repo", filter)    → [ObjectRecord]
```

- **Stable ID** is assigned at registration and never changes.
- **Aliases** are mutable, can be multiple, resolved to the same ID.
- **Source-platform binding** is a many-to-many: one logical repo maps to N platform instances (one per source).

### 3.4 State Store (co-located or separate)

| Table / Store | Contents | Retention |
|---|---|---|
| Trace log (append-only) | Every L4 mutation: timestamp, actor, object, action, input-hash, output-hash, outcome | ≥ 1 yr (compliance) |
| Cost ledger | Inference calls: model, tokens-in/out, $, tenant, purpose | Rolling 90 d + monthly rollup |
| Config (versioned) | Policies, thresholds, adapter endpoints | Git-managed; hot-reload on commit |

---

## 4. L2 – Platform Adapters (Pluggable)

### 4.1 Uniform Interface

Every adapter implements:

```
Adapter {
  // Auth
  authenticate(creds) → token
  refresh(token) → token

  // Object sync (pull)
  listRepos() → [RepoRef]
  getIssue(id) → Issue { id, title, body, labels[], state, assignee, comments[] }
  getPR(id) → PR { id, title, head, base, state, checks[] }

  // Mutation (push)
  createPatch(base, head, title, body) → PR
  mergePR(id)
  closeIssue(id, comment?)
  addLabel(issueId, label)

  // Event emit (push → bus)
  onWebhook(rawEvent) → TypedEvent
}
```

### 4.2 Platform Differences Are Absorbed Here

| Concern | How it's handled |
|---|---|
| Auth model (PAT vs App-token vs OAuth) | Adapter internal; L3+ sees only a validated `token` |
| Pagination & rate limits | Adapter exposes a `fetchPage(cursor)` generator; L3 consumer is agnostic |
| Object shape differences (e.g., PR vs MR) | Adapter normalises to the uniform `PR` struct |
| Webhook event schema | Adapter translates to the bus's `TypedEvent` enum |
| CI integration | Adapter exposes `triggerCI(repo, ref, config?)` and `pollCIStatus(id)` |

### 4.3 Adding a New Source

1. Implement the interface (≈ 150–250 lines).
2. Register in config: `platforms: [{ name, adapter-class, creds-ref, webhook-secret } ]`.
3. Run a **bootstrap scan** to populate L1 with repo instances.
4. No other layer changes.

---

## 5. L3 – Event Bus

### 5.1 Event Taxonomy (generic)

| Category | Examples |
|---|---|
| **Source events** | `issue.opened`, `issue.labelled`, `pr.merged`, `pr.checks.failed`, `comment.added` |
| **System events** | `ci.finished`, `node.health.changed`, `cost.threshold.breached` |
| **Human events** | `cli.trigger`, `console.approval`, `bot.command` |
| **Orchestrator events** | `patch.generated`, `patch.rejected`, `issue.closed.auto` |

### 5.2 Bus Guarantees

- **At-least-once delivery** (idempotent handlers deduplicate via event-ID).
- **Ordering per-object** (events for the same issue stay in order; cross-object is best-effort).
- **Back-pressure**: if consumers lag, the bus buffers (bounded); overflow → drop lowest-priority + alert.
- **Replay**: every event is persisted; on crash, replay from last-ACK offset.

### 5.3 Routing Rules

```
rule:
  when: event.type == "issue.opened" AND event.repo.labels CONTAINS "bug"
  then: dispatch → L5.triage
  priority: high
  tenant: {tenant-id}
```

Rules are data (in config / L1), not code. New rules ship without red