# UniOrchestra — project brief (TC-000)

- slug: `uniorchestra`
- title: UniOrchestra — GitLab-first agentic dev fleet (orca control plane + `team_patch` / `team_review`)
- owner: [Leader] · created 2026-12-10 · status **active**
- intake: `Documents\orca\finalization` frozen into `00-brief/source/` (10 files, 368,337 bytes, digests in `source/SHA256SUMS`, `cmp` clean)
- working language: English. Source corpus is Chinese; the English rendering produced under TC-001 is the contractual text, the Chinese `Final_n` prevails on discrepancy (D2).
- parent card: this file. Child cards: `TC-001` … `TC-010`.

---

## 1. Goal

Build **UniOrchestra**: one coordinator (the *orca*, control plane only) that routes GitLab events to a fleet of identical, self-contained dev teams. Each team runs the complete nine-step pipeline internally — intake, plan, code, test, docs, lint, commit, MR, CI — reviews with *different* models than the coder, opens a GitLab merge request, and stops. A human merges, in GitLab. Every decision is recorded, queryable, cost-attributed, sampled for calibration, and reconciled daily.

The intent stated in the corpus is not a rewrite: it is to make an existing pipeline **explicit, routable, gate-controlled and auditable** (Part I, scope note). UniOrchestra is the system that carries that pipeline across many teams and OS environments without becoming a bottleneck.

## 2. What exists today / the gap

| Today | Gap the spec closes |
|---|---|
| `battlestar-devteam` runs a 9-step ship-it pipeline in one place, implicitly | Pipeline states are not explicit, not routable, not gated by artifact contracts (Part I §1) |
| Review is one pass, often the same model family as the coder | No independent multi-view review, no model-diversity invariant (Part II §16, §19) |
| No fleet: one queue, one environment | No capability routing, no model tiers, no lease-based dispatch across OS environments (§5A.3) |
| Decisions live in logs and transcripts | No decision log with `correlation_id`, no "why did this MR get merged?" query (Part I §7, Part IV §43) |
| Cost is opaque | No per-(template, agent) cost accounting, no budget hard stops or realloc ledger (Part V §54-§57) |
| Quality drift is noticed by humans, late | No blind-sampled calibration, no monthly consistency report, no reconciliation of cross-store invariants (Part IV §36-§42, Part VI §59-§66) |

## 3. System model (normative, from the corpus)

```
GitLab ──webhooks/API──► GitLab adapter ──TypedEvent──► ORCA (control plane)
                                                          registry · router · event bus
                                                          decision log · cost ledger · health · leases
                                                                 │ mTLS, teams pull, leases TTL 30m
                     ┌───────────────┬───────────────┬───────────┴───────────┐
                  TEAM A          TEAM B          TEAM C                  TEAM N
                  (any OS)        (any OS)        (any OS)                (any OS)
                     └── data plane: git · CI · model APIs, reached directly ──┘
                                                                 │
                                            team_patch (patch pipeline)
                                            team_review (independent review)
                                            team_autopilot (background tier)
                                                                 │
                                                       GitLab MR ──► human merges
```

**Components and their contracts**

| Component | Contract source | What it is |
|---|---|---|
| orca control plane | §5A.3, Part I §11 | Registry, router, event bus, decision log, cost ledger, health/lease tracker. Never proxies git or model traffic; never holds model keys. |
| GitLab adapter | `gitlab.md` | The **only** platform-specific code: auth, pagination, MR/pipeline shapes, webhook → `TypedEvent`, dedupe, rate cap. |
| Team contract | Part I §11 (A-4.3/4.4/4.5) | `canHandle / capacity / health / execute / cancel`; teams self-register, pull work, hold a lease, renew by heartbeat, keep results until acked. |
| `team_patch` | Part I §4-§10 | Nine step states over five phases (PLANNING; CODING.REBASING, CODING.EDITING, CODING.DOCUMENTING; REVIEWING.PRE_REVIEWING, REVIEWING.FINAL_REVIEWING; TESTING; INTEGRATING.COMMITTING, INTEGRATING.PR_OPENING, INTEGRATING.AWAITING_CI), **11 hash-bound artifacts**, 12 `team_internal` reason codes, retry caps (coder 3, rebase 1, CI 1, planner 1, max 5 conflict files, CI timeout 15m, diff cap 400 lines, coverage drop ≤0.02). |
| `team_review` | Part II §15-§23, Part III §25-§34 | `intake` → four **parallel** reviewers (`correctness`, `security`, `architecture`, `policy`) → `arbiter`; per-reviewer context isolation (I16), five distinct model IDs (I18), 20% budget share with no security downgrade, `max_review_rounds=2` then escalate. |
| Decision view 2.G | Part III §33-§34, Part IV §43-§46, Part V §48-§53, Part VI §67-§70 | Level 0-3 folding, correlation timeline (modes A/B/C), calibration badges, conflict matrix, budget realloc rendering, human adjudication. |
| Calibration ledger | Part IV §36-§42, Part V §49-§52 | `sample` / `blind_review` / `comparison`, stratified 5% sampling, consistency metrics, monthly report, guarded auto-actions with rollback. |
| Reconciliation | Part VI §59-§66 | 12 cross-store invariants, 6 inconsistency classes, severity routing, auto-fix whitelist, handling state machine, SLA, daily report. |

**Invariants that must not be weakened**

- I11 spillback: a full team returns work to the global queue, never drops it.
- I14 artifact binding: every downstream consumer verifies the upstream hash or returns `stale_input`.
- I15/I17: `team_review` never modifies artifacts; `SuggestedPatch` is advice, never adopted as `Patch`.
- I18 model independence: all five model IDs in `ReviewVerdict.model_pair` differ.
- Human always merges: `PR_OPENING → AWAITING_CI → SUCCEEDED` only after a human merge; no auto-merge, ever.

## 4. Scope

**In scope (launch)** — GitLab only, one adapter, one event vocabulary (`issue.*`, `merge_request.*`, `pipeline.*`, `note.*`, `push`); the three team types; the orca control plane; 2.G decision view; calibration ledger; reconciliation; cost guardrails; model tiers; single-tenant first.

**Out of scope** — GitHub / Jira / Bitbucket / other adapters; multi-source event correlation; cross-platform logical repos; auto-merge; multi-tenant isolation beyond `tenant_id` on every row and query; UI beyond the 2.G decision view and digest.

**Deferred but designed for** — second source platform costs exactly one adapter (`gitlab.md`, Phase 5). The orca and team contracts must contain no GitLab concepts; that is the bet being made.

## 5. Acceptance at project level

1. **Spec completeness**: every normative statement in the corpus is traceable to an English spec clause and to a numbered AC. Target = **114 ACs** (Part I §10: 18; Part II §24: 18; Part III §35: 18; Part IV §47: 20; Part V §58: 20; Part VI §71: 20), each with an ID and an executable check.
2. **Phase-1 stop point is a deliverable, not a demo**: for any GitLab MR in the watched project, `why <mr>` answers which states it passed, who decided each, and where it is stuck — with zero writes to GitLab (no MRs, labels, comments, CI triggers).
3. **Traceability**: one `correlation_id` renders webhook → firewall → nine step states → `team_review` → approval gate → human merge in 2.G.
4. **Independence is provable**: run logs show four parallel reviewers plus arbiter, five distinct model IDs, per-reviewer context whitelists, and a 5% sampled ledger row for each approval.
5. **Gates are enforced, not documented**: hash mismatch returns `stale_input`; round caps escalate; security never downgrades; budget stops hard.
6. **Definition of Done (team rules)**: acceptance met, tests green, CR approved, **QA three consecutive clean runs** (zero OPEN, zero CONDITION), artefacts committed, final status dual-written.

## 6. Delivery plan and card queue

| Phase | Weeks | Deliverable | Cards |
|---|---|---|---|
| 0 — spec + design | 1-2 | Normative English spec, AC matrix, conflict register; architecture + stack ADRs | TC-001, TC-002 |
| 1 — GitLab read-only | 2-3 (2 wks) | Adapter ingest, decision log, `why` query. Leadership can halt here with a useful artifact | TC-003 |
| 2 — one team, dispatch on | +2-4 | `team_patch` + orca router/leases; real MRs against a scratch project; A/B vs current ship-it MRs | TC-004, TC-005 |
| 3 — fleet expands | +4-6 | `team_review`, model tiers, 5% sampling, 2.G view | TC-006, TC-007 |
| 4 — tuned and hardened | ongoing | Calibration actions, correlation queries, reconciliation, monthly reports | TC-008 |
| continuous | — | AC harness, dev environment, CI, preview | TC-009, TC-010 |

Card detail lives in `00-brief/TC-*.md`. Order is binding: TC-001 and TC-002 gate all Dev work; TC-003 gates TC-004/TC-005.

## 7. Risks

| # | Risk | Evidence | Mitigation |
|---|---|---|---|
| R1 | Corpus is Chinese, prose counts contradict tables (5 vs 7 sub-states; budget sums to 120%) | `source/MANIFEST.md` defects list | TC-001 conflict register `C1..Cn`; [Leader] rules each before Dev starts |
| R2 | No stack, no repo, no GitLab credentials on this node (`glab` absent, `gh` only) | `which glab` → not found; `config/github.yaml` | OD-1/OD-2/OD-4 must be answered before TC-003; adapter tested against a local GitLab or recorded fixtures until then |
| R3 | Model-tier plan assumes local-3b/7b/70b + paid-mini/paid-pro; this node has one provider, two models | node config: deepseek-flash, deepseek-v4-pro | OD-3: map tiers to available models or allow provider-per-tier; I18 becomes "distinct IDs", not "distinct vendors" |
| R4 | 114 ACs with no implementation is a schedule trap | AC count above | Cards ship ACs per slice; the matrix is graded continuously, not at the end |
| R5 | `AWAITING_CI` long waits could look like a stalled fleet | Part I §4.9 | Separate `blocked_on_ci` accounting from worker slots (already in spec; must be in the router) |
| R6 | Calibration needs human blind reviewers; automation alone cannot close the loop | Part IV §38, Part III §32 | Owner names reviewers + cadence; until then sampling is recorded but uncalibrated (declared, not hidden) |
| R7 | GitLab write operations in Phase 1 would violate the stop-point guarantee | `gitlab.md` Phase 1 | Read-only token scope; adapter write paths disabled by config, proven by an attempted-write test |

## 8. Decisions recorded

See `decisions-2026-12-10.md`: D1 name and slug, D2 source freeze + precedence, D3 English normative text, D4 GitLab-first scope, D5 delivery host on this node (GitHub mirror while `glab` is absent), D6 card queue and phase gates. Open items OD-1 … OD-6 need the owner's one-line answers.

## 9. Open questions for the owner (blocking Dev only)

1. **OD-1** Product repo + branch model. Recommended: private `andrewunijaya-ship-it/uniorchestra`, `main` protected, task branches + PR.
2. **OD-2** Stack. Recommended: Python 3.12 + FastAPI, PostgreSQL (decision log, ledgers), Redis (leases, queues), React + TypeScript for the 2.G view. ADR to confirm in TC-002.
3. **OD-3** Model tiers given one provider: is `deepseek-flash` / `deepseek-v4-pro` an acceptable pair for coder vs reviewer, and may tiers be filled by different providers later?
4. **OD-4** GitLab target: instance URL, sandbox project, and read-only project/group access token for Phase 1.
5. **OD-5** First release boundary: Phase-1 read-only slice only, or Phase 2 (dispatch + real MRs) in the same engagement?
6. **OD-6** Tenant model: single tenant at launch (recommended) or `tenant_id` enforced from day one (recommended if any second team owner is foreseeable).

Until OD-1..OD-5 are answered, TC-001 and TC-002 proceed (they are stack-neutral); TC-003 onward is gated.
