# Appendix A-3: Job Ranking & Heaviness Scoring (Intra-Tier Sort)

## TL;DR

**Static tiers (P0 / P1 / P2) set the coarse order. Within each tier, a dynamic *heaviness score* determines fine-grained dequeue order.** The score is computed once at enqueue time from six weighted signals, then multiplied by an *urgency decay* (aging) factor so that no job starves indefinitely. During the first 7 days (cold start) the weights fall back to static config values; after that, measured P95 CI/LLM durations automatically recalibrate the weights.

This document is the third appendix in the Corporate Orchestrator Reference Architecture, alongside **A-1 (Bounded Work Queue)** and **A-2 (Idempotency Firewall)**.

---

## 1. Where It Sits in the Stack

```
L3   Event Bus (publish / normalize)
        │
        ▼
   ┌────────────────────────────────────┐
   │  A-2  Idempotency Firewall         │  dedup / rate-cap
   └────────────────┬───────────────────┘
                    ▼
   ┌────────────────────────────────────┐
   │  A-1  Bounded Work Queue           │  depth, tiers, concurrency
   │     ┌──────────────────────────┐   │
   │     │  ★ A-3  Heaviness Scorer │   │  ← THIS COMPONENT
   │     └──────────────────────────┘   │
   └────────────────┬───────────────────┘
                    ▼
L4   Action Layer (patch → push → CI → close)
```

The scorer runs **at enqueue time** (not at dequeue time) so the queue can maintain a pre-sorted priority list per tier. Re-scoring on every dequeue poll would add O(n) overhead.

---

## 2. Scoring Dimensions

| # | Dimension | Signal Source | Default Weight | Notes |
|---|-----------|---------------|----------------|-------|
| 1 | **LLM cost estimate** | `est_tokens × unit_price` (from job template or last-run actual) | 0.30 | A multi-turn fix cycle ≈ 5 calls; a tag sweep ≈ 0 calls |
| 2 | **CI/CD duration** | Historical P95 of `build + test + deploy` for the target pipeline | 0.25 | Full regression (20 min) vs lint-only (2 min) |
| 3 | **Dependency-chain depth** | Count of downstream jobs in the DAG that consume the same artifact | 0.15 | API schema change → 6 services must rebuild |
| 4 | **Resource contention** | Pushes to target branch in last 1 h + in-flight jobs on same repo | 0.15 | 5 concurrent pushes to `main` → high conflict probability; schedule later |
| 5 | **SLA urgency** | `deadline − now` (inverted: tighter = higher score) | 0.10 | A P0 SLA breach at T-15 min should jump the queue |
| 6 | **Retry penalty** | `retry_count × last_failure_duration` | 0.05 | Repeated failures → schedule more conservatively |

> All weights are **overridable per tenant / project** via a YAML config block. The table above is the *default* profile for a general-purpose orchestrator.

---

## 3. Scoring Formula

### 3.1 Normalisation

Each raw signal is min-max normalised within the current tenant's job population (rolling 24 h window):

```
norm(x) = (x − x_min) / (x_max − x_min)      // 0.0 … 1.0
```

For SLA urgency the inversion is:

```
norm(sla_urgency) = 1 − norm(deadline − now)   // tighter → higher
```

### 3.2 Heaviness Score

```
heaviness_score(job)
  = 0.30 × norm(llm_cost)
  + 0.25 × norm(ci_p95)
  + 0.15 × norm(dep_depth)
  + 0.15 × norm(contention)
  + 0.10 × norm(sla_urgency)
  + 0.05 × norm(retry_penalty)
```

Result range: **0.0 – 1.0**.

### 3.3 Urgency Decay (Aging)

To prevent starvation of lower-heaviness jobs that have been waiting:

```
aging_factor(job) = 0.98 ^ wait_seconds / 60
                   // i.e. every 1 min in queue → score × 0.98
```

### 3.4 Final Sort Key (per tier)

```
sort_key(job) = heaviness_score(job) × aging_factor(job) × tier_priority_mult

tier_priority_mult:  P0 → 3.0   P1 → 1.5   P2 → 1.0
```

The queue pops the job with the **highest `sort_key`** within the active tier. P0 is always drained before P1, P1 before P2. Within a tier, higher `sort_key` goes first.

---

## 4. Cold-Start & Recalibration

| Phase | Time Window | Behaviour |
|---|---|---|
| **Cold start** | Day 0 – Day 7 | All signals use **static config defaults** (the weights in §2). No P95 history exists yet. `ci_p95` uses a conservative 15 min placeholder. |
| **Warming up** | Day 8 – Day 14 | Measured P95s become available. The scorer **blends** static + measured: `effective = 0.5 × static + 0.5 × measured`. |
| **Steady state** | Day 15+ | Weights are **fully data-driven** (P95, actual LLM cost, real contention counters). Admin can still override via config. |

A **weekly recalibration job** (tier P2, runs Sunday 02:00 UTC) recomputes the P95 windows and writes the new profile to the config store. The scorer hot-reloads within one queue cycle.

---

## 5. Configuration Example (YAML)

```yaml
# orchestrator/scoring/profiles/default.yaml
scoring:
  weights:
    llm_cost:       0.30
    ci_p95:         0.25
    dep_depth:      0.15
    contention:     0.15
    sla_urgency:    0.10
    retry_penalty:  0.05

  aging:
    half_life_sec:  3600        # ~6 h before a job's score halves
    decay_base:     0.98        # per-minute factor

  tier_multipliers:
    P0: 3.0
    P1: 1.5
    P2: 1.0

  cold_start:
    duration_days:  7
    ci_p95_default: 900          # 15 min placeholder

  tenant_overrides:
    acme-corp:
      weights:
        ci_p95: 0.35            # CI-heavy org
        llm_cost: 0.20
```

---

## 6. Integration with A-1 and A-2

| Boundary | Contract |
|---|---|
| **A-2 → A-3** | The idempotency firewall stamps each accepted event with a `job_id` (composite: `source:resource:event_hash:window`). The scorer receives this as part of the job envelope. Rejected events never reach the queue. |
| **A-3 → A-1** | The scorer writes `sort_key` into the job's queue metadata. The bounded queue uses `sort_key` for intra-tier ordering; tier priority is the primary sort. The queue depth cap (A-1) is unaffected — overflow still triggers backpressure to L3 regardless of score. |
| **A-1 → L4** | L4 workers pull the top `sort_key` job from the active tier. The worker does **not** re-score; it trusts the enqueue-time value. If a job fails and is re-queued (retry), the retry counter increments and the scorer re-computes `sort_key` at re-enqueue. |

---

## 7. Edge Cases & Guardrails

- **All-zero signals** (brand-new tenant, no history): `heaviness_score = 0` for every job → the queue degenerates to **FIFO within tier**. This is the safe default; no job is starved, no job is favoured.
- **Infinite contention** (a repo with 100 concurrent pushes): `contention` normalises to 1.0 but is capped. The queue's per-resource concurrency limit (A-1) is the real throttle; the score only nudges ordering.
- **SLA breach at P0**: `sla_urgency` maxes out, `tier_mult = 3.0`. Even a "light" P0 job (e.g., a one-line config fix) will outrank a "heavy" P1 job. This is intentional.
- **Score oscillation** (P95 shifts every hour): the 7-day rolling window + Sunday recalibration smooths spikes. An admin can pin weights via config to freeze a profile temporarily.

---

## 8. Acceptance Criteria (for future implementation task)

| # | Check | Pass Condition |
|---|---|---|
| 1 | Unit test: given 6 raw signals, scorer outputs correct `heaviness_score` (± 0.001) | ✅ |
| 2 | Aging: a P1 job waiting 30 min has `sort_key` reduced by ≥ 40 % vs t=0 | ✅ |
| 3 | Tier isolation: no P2 job dequeues while any P0 job is pending | ✅ |
| 4 | Cold start: day-0 run uses static defaults; day-8 run blends 50/50 | ✅ |
| 5 | Overflow: at queue cap, backpressure signal fires regardless of score | ✅ |
| 6 | Config hot-reload: changing a weight in YAML takes effect within 1 queue cycle (< 2 s) | ✅ |

---

## 9. Document Metadata

| Field | Value |
|---|---|
| **Appendix ID** | A-3 |
| **Title** | Job Ranking & Heaviness Scoring (Intra-Tier Sort) |
| **Parent Goal** | Self Improvement |
| **Sub-goal** | Corporate Orchestrator Reference Architecture |
| **Companion docs** | A-1 (Bounded Work Queue), A-2 (Idempotency Firewall), Six-Layer Model |
| **Status** | Design complete (text