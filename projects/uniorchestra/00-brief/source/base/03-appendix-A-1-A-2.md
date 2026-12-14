# Appendix A: Job Queue & Event Firewall — Reference Notes

## A-1. Job Queue

### A-1.1. Role in the Stack

```
L3  Event Bus
        │
        ▼
   ┌─────────────────────────────────┐
   │  A-2  Idempotency Firewall     │  ← rejects dupes BEFORE enqueue
   └────────────────┬────────────────┘
                    ▼
   ┌─────────────────────────────────┐
   │  A-1  Bounded Work Queue        │  ← THIS COMPONENT
   └────────────────┬────────────────┘
                    ▼
L4  Action Layer (patch → push → CI → close)
```

The queue is the **only** place where concurrency, ordering, and backpressure are governed. L4 workers pull from it; they never receive events directly from the bus.

### A-1.2. Core Properties

| Property | Design Choice | Rationale |
|---|---|---|
| Bounded depth | Hard cap (e.g., 5 000 pending jobs per tenant) | Prevents unbounded memory growth during a storm; overflow → backpressure signal upstream |
| Tiered priority | At least 3 tiers: **critical** (P0 security / SLA breach), **standard** (bug fix), **background** (batch sweep, housekeeping) | Critical jobs jump the queue; background never starves critical |
| Per-resource concurrency | Max N jobs in-flight **per repo / per object ID** (default 1–2) | Prevents two workers from pushing conflicting patches to the same branch simultaneously |
| Global concurrency cap | Max M workers pulling across all resources (tunable, e.g., 4–8) | Bounds total LLM / CI / API pressure on the host |
| FIFO within tier | Same-tier jobs execute in arrival order | Deterministic; avoids re-ordering surprises in trace logs |
| Preemption | Critical tier can interrupt a background job mid-LLM-call (checkpoint + resume) | Keeps P0 latency < 2 min even when queue is saturated |

### A-1.3. Job Envelope (minimum fields)

```
job_id          : ULID (monotonic, sortable)
tenant_id       : scoping
priority_tier   : critical | standard | background
resource_ref    : object directory ID (e.g., "repo:fsi", "node:mika")
trigger_event_id: back-pointer to the bus event that created this job
dedup_key       : composite (see A-2)
created_at      : ts
deadline_at     : ts (optional; if exceeded → escalate or drop per policy)
status          : queued → running → succeeded | failed | dropped
retry_count     : int
retry_backoff   : exponential, capped (e.g., 30 s → 2 min → 10 min, max 3 retries)
trace_id        : propagates through all downstream calls (LLM, git, CI, ticketing)
```

### A-1.4. Backpressure & Overflow

| Signal | When | Action |
|---|---|---|
| **Soft** | Queue depth > 70 % of cap | Admit new events but tag them `deferred`; LLM router deprioritises; notify operator |
| **Hard** | Queue depth = cap | **Reject** at firewall (A-2) with `503-equivalent`; log `queue.full`; optional: alert via L6 interface |
| **Per-resource saturated** | All slots for a given repo in use | New jobs for that repo wait in queue; other repos proceed (no global stall) |
| **Worker crash** | LLM / CI call times out or process dies | Job returned to queue with `retry_count + 1`; after max retries → `failed` + trace persisted + ticketing adapter files an incident ticket |

### A-1.5. Failure & Recovery

- **Crash-safe**: queue state is persisted (embedded log or external store). On restart, `running` jobs are re-queued (at-most-once semantics at the queue level; idempotency is guaranteed by A-2 + L4 action-level idempotency).
- **Poison jobs**: jobs that fail > max retries are moved to a **dead-letter** partition. An operator (or a background sweeper) can inspect, replay, or permanently drop them.
- **Trace continuity**: every status transition writes a single-line append-only record (`job_id, ts, from, to, reason`). This is the audit trail for SOX / ISO 27001.

---

## A-2. Idempotency Firewall (Event Deduplication Layer)

### A-2.1. Role

Sits **between** L3 Event Bus and the Work Queue. Every normalised event must pass this gate before a job is created. If the event is a duplicate, it is **rejected, logged, and no job is enqueued**.

```
L3  Event Bus ──►  [ A-2 Firewall ]  ──►  A-1 Work Queue
                        │
                        ▼ (rejected)
                   Audit Log + optional alert
```

### A-2.2. Deduplication Key

| Component | Source | Notes |
|---|---|---|
| `source_id` | adapter tag (e.g., `gitlab`, `jira`, `cron-sweep`) | Identifies the producer |
| `object_ref` | normalised object ID (repo, ticket, node) | Stable ID from object directory |
| `event_type` | canonical verb (e.g., `issue.opened`, `status.changed`) | Platform-specific verbs are mapped to canonical set by the adapter |
| `payload_hash` | SHA-256 of the **semantically significant** fields (not the raw body) | Ignores volatile fields (timestamps, session tokens) so a re-delivery with the same logical payload still dedups |
| `window_id` | floor(unix_ts / window_size) e.g., 5 min bucket | Events with the same key in the **same or previous** window are treated as dupes |

**Composite key** = `(source_id, object_ref, event_type, payload_hash, window_id)`

> Tuning note: `window_size` is configurable per source. A ticketing system that legitimately emits 3 `status.changed` events in 20 s (human save → bot tag → SLA bump) needs a **shorter** window (≤ 30 s) so the second and third are deduped. A cron sweep with a 5-min cadence needs a **longer** window (≥ 6 min) to absorb re-reads.

### A-2.3. Decision Logic (per event)

```
ON event received:
  1. Compute composite key.
  2. Look up key in the dedup store (in-memory LRU + persisted journal).
     ├─ HIT  (same key, within window)
     │    → REJECT
     │    → write audit record: {ts, event_id, action:"rejected",
     │                            reason:"duplicate", original_job_id}
     │    → increment per-source duplicate counter (for alerting)
     │    → if duplicate_streak > threshold (e.g., 50 in 1 min):
     │         raise "webhook storm" alert to L6
     │
     └─ MISS
          → ADMIT
          → persist key into dedup store (TTL = window_size + grace)
          → forward to A-1 Work Queue
```

### A-2.4. Per-Source Rate Cap (Secondary Gate)

Independent of dedup, each source has a **token-bucket rate limit**:

| Parameter | Default | Purpose |
|---|---|---|
| Burst size | 20 events / 10 s | Absorb a legitimate release-day spike |
| Sustained rate | 5 events / min | Prevent a misconfigured webhook from flooding the bus 24/7 |
| On exceed | Drop + log + alert | Dropped events are NOT silently lost; the alert prompts operator to check the source |

This is a **firewall** in the classic sense: it blocks abusive traffic even when every event is technically unique.

### A-2.5. Interaction with Job Queue

- The firewall **only admits** events that survive both dedup AND rate-cap.
- If the queue is at hard cap (A-1.4), the firewall rejects with reason `queue.full` (distinct from `duplicate` in the audit log).
- The firewall is **stateless with respect to queue depth** in steady state; it merely passes the rejection through. A thin coupling (shared metrics endpoint) lets the firewall raise a `backpressure` flag so the L3 bus can temporarily throttle ingestion.

### A-2.6. Storage & Tuning

| Aspect | Recommendation |
|---|---|
| Dedup store | In-memory LRU (hot) + append-only journal (cold, for audit). Size ≈ `total_sources × window_size × avg_events/min × key_bytes`. For 5 sources, 5-min window, ~10 events/min: ≈ 1.2 MB — trivial. |
| Persistence | Journal is the source of truth for audit; memory is a cache. Crash → replay last N journal entries to rebuild LRU. |
| TTL eviction | Keys expire after `window_size + 30 s` grace. No indefinite retention. |
| Observability | Export counters: `dedup_hits`, `dedup_misses`, `rate_cap_drops`, `queue_full_rejects`, `storm_alerts`. Dashboards per source. |

---

## A-3. Combined Failure-Mode Matrix (quick reference)

| Scenario | Firewall outcome | Queue outcome | Operator sees |
|---|---|---|---|
| Webhook retries same payload ×3 in 20 s | 1st ADMIT, 2nd