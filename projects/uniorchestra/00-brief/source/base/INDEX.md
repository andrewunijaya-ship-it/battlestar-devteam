# Base architecture sources — what `Final_report.en.md` cites but does not contain

> **Implemented.** The reconstructed layer document now exists: `../Architecture_layers.en.md` (L1–L6, A-1–A-4, §2.A–2.G, invariants). This folder stays as the provenance for it — every `SOURCED` section there names a file here.

`Final_report.en.md` is a *team-level* report: it maps `ship-it` onto `team_patch`, defines `team_review`, calibration, reconciliation and the 2.G views. It repeatedly refers to a layer below itself — `L3`/`L4`/`L5`, `A-1`…`A-4.5`, `§2.A`…`§2.G`, `§5A.3`, invariants `I1`…`I18`, and "`team_patch` defined earlier". **That base document was never saved as a file.** This folder is the surviving upstream material, copied byte-identical and verified, so that the citations resolve to something you can read.

## Provenance

| Copy here | Origin | Bytes | sha256 (identical in both places) |
|---|---|---:|---|
| `01-six-layer-architecture.md` | `C:\Users\Admin\Documents\orca\Corporate-Grade Mature Orchestrator.md` | 12,997 | `7e0338758016e199ea93bdc53694d1e3d493cb23a2436c2d71588c596c907185` |
| `02-reference-architecture.md` | `C:\Users\Admin\Documents\orca\Reference Architecture Event-Driven multi source orca.md` | 9,255 | `8ddea9812195af29846173d5f5c4e86b7e56d846e9d40a3441a95cefbc8ddf8d` |
| `03-appendix-A-1-A-2.md` | `C:\Users\Admin\Documents\orca\orchestrator_appendix_note.md` | 8,545 | `cec12c65c6cd83aa3f759b8d52fe5af41820c7af48e2874802f12ef35bb7ad04` |
| `04-appendix-A-3-job-ranking.md` | `C:\Users\Admin\Documents\orca\Appendix A-3 Job Ranking & Heaving task ranking.md` | 8,723 | `faaf4c9e3a38a8cdcb9b76d8e4666ff835822ded8216a3d5d616897672dd6810` |
| `05-appendix-5A-3-deployment-topology.md` | `C:\Users\Admin\Documents\orca\finalization\Report_for_User_view.md` | 28,210 | `d5f70c2f1a04026430c2e50d61d9924f8e78a833492af2a097dcc12345f14fba` |

All five are English; nothing was edited, reformatted or merged. The only rename is the number prefix, so the reading order is obvious.

## What each file actually covers

| File | Defines | Does **not** define |
|---|---|---|
| `01-six-layer-architecture.md` | The six layers one page each: **L1** infra, **L2** object registry & identity, **L3** event bus (event schema, sources, latency), **L4** action layer (fix-and-push closed loop, audit trace schema), **L5** orchestration & decision (routing table, approval-gate matrix), **L6** human interface; plus data flow, rollout phases, monthly cost model, trade-offs | Any bus *action verb* (`ci.trigger`, `mutation.proposed`), idempotency keys, leases, decision-log schema, the 2.x governance sections |
| `02-reference-architecture.md` | Design principles, the 6-layer map, then **L1 – Object Directory & State Store** (object types, resolution contract, state store) and **L2 – Platform Adapters** (uniform interface, how platform differences are absorbed, cost of a new source) and **L3 – Event Bus §5.1–5.3** (event taxonomy, bus guarantees, routing rules) | It stops at §5.3 — **L4, L5, L6 are absent from this file** |
| `03-appendix-A-1-A-2.md` | **A-1 Job Queue** (role, core properties, job envelope fields, backpressure/overflow, failure & recovery), **A-2 Idempotency Firewall** (dedup key composition, per-event decision logic, per-source rate cap, storage & tuning), plus a combined failure-mode matrix labelled A-3 | Anything called A-4; the team contract; leases |
| `04-appendix-A-3-job-ranking.md` | Job ranking & heaviness scoring: dimensions, normalisation, heaviness score, urgency decay, per-tier sort key, cold-start, YAML profile, edge cases, its own acceptance criteria | The failure-mode matrix (that is `03`'s "A-3"), and it is a *scoring* appendix, not the `priority_score` formula quoted in the report |
| `05-appendix-5A-3-deployment-topology.md` | **§5A.3**: control plane vs data plane, physical topology, what "different OS environment" buys, team self-registration, lease-based dispatch, failure modes, ops view, "adding a team = two files, one command", plus poster and backup slides | The wire format of registration/heartbeat/result, or the `TeamExecutor` method set |

## Coverage matrix — every forward reference in `Final_report.en.md`

Counts are occurrences in the merged English report.

| Reference | Uses | Where it is defined | Status |
|---|---:|---|---|
| `L1`…`L6` | 24 | `01` (all six, one page each); `02` for L1–L3 in contract detail | **SOURCED** (L4/L5 only at summary depth) |
| `A-1` job queue | 5 | `03` §A-1.1–A-1.5 | **SOURCED** |
| `A-2` firewall | 4 | `03` §A-2.1–A-2.6 (dedup key, decision logic, rate cap, storage) | **SOURCED** |
| `A-3` (used once, meaning priority scoring) | 1 | `04` §3 scoring formula / §3.4 sort key — but see the collision note below | **PARTIAL** |
| `A-4.2` routing | part of 12 | Nothing. Nearest content: `01` L5 routing table, `04` ranking | **MISSING** |
| `A-4.3` team contract (`canHandle`/`capacity`/`health`/`execute`/`cancel`) | | Nothing. Nearest content: `05` diagrams C, D and the project brief `00-brief/uniorchestra-brief.en.md` §3 (one-line summary) | **MISSING** |
| `A-4.4` lease (TTL, heartbeat, ack) | | Nothing beyond `05` diagram D (dispatch over the network) and A-1.2/A-1.5 in `03` | **PARTIAL** |
| `A-4.5` handoff protocol (`max_handoffs`, `context_hash`) | | Nothing | **MISSING** |
| `A-4.8` team health / circuit breaker | | Nothing | **MISSING** |
| `§2.A` replay (`audit` vs `re-execute`) | 65 total for 2.A–2.G | Nothing. The only text in existence is the six-row mapping table in `Final_report.en.md` §11 ("Integration with the overall architecture"), which says these sections *exist*, not what they say | **MISSING** |
| `§2.B` mutation ledger (compensatable vs irreversible) | | Nothing | **MISSING** |
| `§2.C` scoring (`risk_score.cost_ratio`, `priority_score`) | | Nothing. `04` has a different, self-contained scoring model | **MISSING** |
| `§2.D` resource locks (`ship:rebase`, `repo:…:branch:main`, `repo:…:pr:{n}`) | | Nothing | **MISSING** |
| `§2.E` cost accounting per `(template_id, agent_role)` | | Nothing. `01` has a coarse monthly cost model | **PARTIAL** |
| `§2.F` approval gate (`context_hash` binding, risk levels) | | `01` L5 approval-gate matrix (risk levels, approvers, SLA) — no `context_hash`, no invalidation rule | **PARTIAL** |
| `§2.G` decision log / 2.G view | | `01` L4 trace schema only; the report itself is the only definition of the 2.G view (Parts III–VI) | **PARTIAL** |
| `§5A.3` | 0 (cited in the project brief, not in the report) | `05` | **SOURCED** |
| `I11`, `I14`–`I18` | 20 | Stated inline in the report where they are used | **SOURCED (self-contained)** |
| `I1`–`I10`, `I12`, `I13` | 0 named | Nothing anywhere — the invariant catalogue they belong to does not exist on disk | **MISSING (unreferenced)** |
| "`team_patch` defined earlier" | 3 | Circular: defined in this report at §2.2 and §4–§6; there is no earlier document | **SELF** |
| "`team_review` defined earlier" | — | This report, §15–§23 | **SELF** |

## Two numbering collisions worth knowing before you cite anything

1. **`A-3` means two different things.** In `03` the appendix labelled A-3 is a *combined failure-mode matrix*; in `04` (and in the report's `priority_score` sentence) A-3 is *job ranking & heaviness*. Two documents, one label, different content — do not assume a citation resolves without checking which.
2. **`L3` is overloaded.** The report treats L3 as "bus + firewall + queue" (`A-2` sits inside it), while the base documents keep the bus (L3) separate from the queue (`A-1`) and firewall (`A-2`), which are appendices to the whole stack rather than to L3.

## What a Part 0 would have to be

A self-contained base layer is reconstructable for roughly 80% of the citations, but not all, and the split matters:

- **Can be assembled verbatim** from these five files: L1–L6 summary, the L1/L2/L3 contracts, A-1, A-2, A-3 (ranking), §5A.3. That is mechanical — no invention needed.
- **Would have to be written, tagged as reconstruction**: A-4.2–A-4.5/A-4.8 (the team contract, leases, handoff), and §2.A–§2.G. The report's §11 table gives one line of intent each; expanding those lines into contracts means *designing* them, and every field would need your ruling (e.g. does `2.B` record `push` as compensatable, and who owns the compensator?).
- **Would have to be written from scratch**: invariants I1–I10, I12, I13. They are never referenced and never stated, so the numbering has holes with no content behind them.

Anything written in the last two categories must be marked `RECONSTRUCTED — not in the source corpus` for the same reason §9.1 is marked in the manifest: the report would otherwise look like it quotes a document that does not exist.
