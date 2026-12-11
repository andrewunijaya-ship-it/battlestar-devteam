# UniOrchestra — technical specification

```
Title:               UniOrchestra — technical specification (initial)
Project:             UniOrchestra (slug: uniorchestra)
Document type:       technical spec (implementation-facing; see §1.3 for how it differs from 01-spec)
Version:             1.0 — draft
Date:                2026-12-11
Owner:               [Leader]  (approval: The Architect)
Baseline / Change ID: BL-001 — frozen corpus 2026-12-10 (00-brief/source/MANIFEST.md)
Status:              Draft — Pending Approval
Code of record:      andrewunijaya-ship-it/uniorchestra @ main = 897c68d (private)
```

---

## 1. Purpose and standing

### 1.1 One sentence

UniOrchestra is a **GitLab-first agentic development fleet**: an `orca` control plane schedules jobs onto
teams, each team runs a nine-step patch pipeline to an open merge request, a five-role review panel returns a
verdict, and **a human merges**. Every state change is written to a hash-chained decision log, so any MR can
answer "why is this in this state".

### 1.2 What this document is for

A reader who has to **operate, extend, or audit** the code. It states what exists, where it lives, what
invariant holds it together, and which requirement each part satisfies. It is not a requirements document —
that is `01-spec/uniorchestra-spec.en.md`, which renders corpus §1–§71 into numbered clauses (`US-…`).

### 1.3 Three documents, three jobs

| Document | Answers | Authority |
|---|---|---|
| `00-brief/source/Final_1..6.md` + `gitlab.md` | *what was asked* | normative input, frozen 2026-12-10, byte-identical, `SHA256SUMS` |
| `01-spec/uniorchestra-spec.en.md` | *what is required, clause by clause* | contractual rendering of the corpus |
| **this file** | *what is built, how, and what is not* | describes code at `897c68d` |

On conflict: corpus > `01-spec` > this file (D3). Where the code departs from the corpus, the departure is
listed in §11 with its reason and its reversal path — never left to be discovered by a reader.

### 1.4 Scope decision (gitlab.md)

GitLab is the only **write** target in this release. GitHub exists as a **read** adapter with proven parity
(§7.4) so the multi-source claim is not an assertion. Jira, and write access to any second forge, are
deferred (§11, A6).

---

## 2. System context

```
                      ┌──────────────────────── orca control plane ────────────────────────┐
  GitLab events ─────►│ registry · queue · leases · router · server                       │
  (webhook | poller)  │                                                                  │
                      └───────────────┬──────────────────────────────────────────────────┘
                                      │ one job, one lease, one owner (Postgres FOR UPDATE SKIP LOCKED)
                                      ▼
                      ┌──────────────── team (agent) ─────────────────┐
                      │ team_patch: RECEIVED → PLANNING → … → PR_OPEN  │
                      └───────────────┬───────────────────────────────┘
                                      │ MR opened
                                      ▼
                      ┌──────────── team_review panel ────────────────┐
                      │ correctness · security · architecture ·        │
                      │ policy  →  arbiter  →  verdict (+roster_hash)  │
                      └───────────────┬───────────────────────────────┘
                                      │ APPROVED / REQUEST_CHANGES / ESCALATED
                                      ▼
                             human merges (always)
```

Four rules hold the design together:

1. **The control plane never writes code.** `orca` schedules; teams execute.
2. **One job, one execution.** Guaranteed by a lease, not by hope (§8.1).
3. **Every transition is a decision.** Append-only, hash-chained, replayable (§6.3).
4. **Humans merge.** No code path in this system merges a merge request.

---

## 3. Component map

Verified against the tree at `897c68d`; 80 Python modules (package `__init__` files included).

| Area | Modules | Responsibility |
|---|---|---|
| Control plane | `orca/{registry,queue,leases,router,server,contract}` | team registry, job queue, lease grant/steal, routing, HTTP surface |
| Pipeline | `team_patch/{engine,states,artifacts,review_stage}` | the ten working states, transition table, artifact contract, review hand-off |
| Review | `team_review/{contract,reviewer,arbiter,aggregate,independence,prompts,context,approval}` | five-role panel, isolation, aggregation, independence accounting |
| Ledger | `ledger/{store,records,metrics,queries,sampling,actions}` | calibration ledger, blind review, monthly metrics, adjustment actions |
| Reliability | `reliability/{store,locks,escalation,budget,idempotency,replay,serialization,autopilot,automation,errors}` | leases, SLA, budgets, idempotency, replay |
| Views | `views/{fold,reviews,budget,calibration,timeline}` | Level 0–3 presentation for the 2.G dashboard |
| Sources | `sources/{base,gitlab,github}` | read adapters with a common interface; parity-tested |
| Recon | `recon/{invariants,classify,alerts,report}` | cross-source reconciliation, alert classes, reports |
| Storage | `db.py`, `stores/postgres.py` | schema (SQLite and Postgres), migrations |
| Cross-cutting | `secrets`, `settings_store`, `auth`, `decisions`, `events`, `poller`, `jobs`, `llm`, `models`, `config`, `projects`, `reporting`, `app`, `__main__` | crypto-at-rest, settings, session auth, decision chain, event ingestion, polling, job kinds, model calls, roster, config, opt-in registry, reports, web UI, CLI |

---

## 4. Data model

Twenty-three tables, all created by `db.py` (SQLite) and mirrored in `stores/postgres.py`.

| Group | Tables | Invariant |
|---|---|---|
| Tenancy/registry | `teams`, `projects`, `accounts`, `project_write_optin` | a project is written to only with an explicit opt-in row (§9.3) |
| Work | `jobs`, `leases`, `locks` | `leases` holds at most one active row per job; `locks` gives mutual exclusion by name |
| Audit | `decisions`, `events` | `decisions.seq` is unique and monotonic; `prev_hash` chains (§6.3) |
| Review | `reliability_verdict`, `review_attempts`, `reliability_job`, `reliability_artifact` | one claim per `(job_id, patch_hash)`; a verdict requires a persisted artifact |
| Calibration | `ledger_sample`, `ledger_blind_review`, `ledger_comparison`, `ledger_metric`, `ledger_decision_link`, `ledger_action_sample` | a sample links to the decision that produced it (§5 of corpus Part IV) |
| Reconciliation | `reconciliation_alert`, `reconciliation_fp_pattern` | an alert is unique by fingerprint; a known pattern suppresses re-alerting |
| Settings | `settings` | every credential value stored as `enc:v1:…` (§9.1) |

`poll_cursor` completes the twenty-three: it makes polling resumable without loss.

---

## 5. State machines

### 5.1 Job (`team_patch/states.py`)

`RECEIVED · PLANNING · CODING.REBASING · CODING.EDITING · REVIEWING.PRE_REVIEWING · TESTING ·
CODING.DOCUMENTING · REVIEWING.FINAL_REVIEWING · INTEGRATING.COMMITTING · INTEGRATING.PR_OPENING ·
REVIEWING{,.APPROVED,.REQUEST_CHANGES,.ESCALATED} · INTEGRATING.AWAITING_CI ·
INTEGRATING.AWAITING_MERGE · blocked_on_approval · SUCCEEDED · HANDOFF · FAILED`

`TRANSITIONS` mirrors the corpus §6 table row-for-row **as data**; `FAILURE_TRANSITIONS` adds the two
rollbacks §8 requires (docs missing, stale input while committing). The module's docstring states this so a
reader cannot mistake an invented state for a required one.

**AWAITING_CI is a parking state, not a check.** Nothing polls pipeline status (§11.2), so a job rests there
until a CI event is pushed to it.

### 5.2 Verdict (`reliability_verdict`)

```
RECORDED ──sla sweep──► ESCALATED ──claim──► delivering ──confirm──► delivered
                              └──────── delivery fails ──► claim cleared, retried
```

The claim columns (`sla_claim_id`, `sla_claimed_at`) exist because a *record-then-deliver* order loses alerts;
TC-046 changed it to *claim → deliver → confirm*. Verified: two concurrent sweeps on a 4 h-old verdict →
`[1, 0]` claimed, exactly one `sla_exceeded` decision.

### 5.3 Review attempt (`review_attempts`)

`claimed → (running) → completed | abandoned`. A stale claim expires and may be re-claimed **once**,
recorded as `review_stale_reclaim`. The loser of the claim gets `review_in_progress` and makes **zero** model
calls — the difference between a read-guard and a claim, and the reason TC-046 exists.

---

## 6. Contracts

### 6.1 Artifact contract (`team_patch/artifacts.py`)

Each step's output is validated before the next step may start. Missing or malformed artifact → the state
does not advance, and the failure is a decision row, not a log line.

### 6.2 Verdict payload (`team_review/contract.py`)

```jsonc
{
  "job_id": "…", "patch_hash": "…", "correlation_id": "…",
  "reports": [ {"role": "correctness", "verdict": "approve", "severity": "low", …}, … ],
  "aggregate": "approve | request_changes | escalate | block",
  "roster_hash": "…",          // the roster that produced this verdict is recoverable
  "provider_count": 1,          // distinct provider classes after union by credential OR endpoint
  "priced_from": "usage | estimate",
  "cost_usd": "0.00167176",
  "independence_note": "single provider: provider-level correlation not excluded"
}
```

`roster_hash` is the audit hinge: change a model or temperature and the hash changes, so a verdict is never
silently re-attributed.

### 6.3 Decision record (`decisions`)

| Column | Meaning |
|---|---|
| `seq` | monotonic, unique |
| `stage`, `reason_code` | what was decided, in vocabulary the views and `why` share |
| `inputs` | JSON of what the decision saw |
| `prev_hash`, `hash` | `hash = H(prev_hash ‖ seq ‖ stage ‖ reason_code ‖ inputs ‖ at)` — tamper-evident chain |

`python -m uniorchestra why <correlation> --format text|json` renders the chain for one MR;
`export decisions` writes JSONL for out-of-band audit. Verified: 171 exported lines == 171 rows.

---

## 7. Review panel

### 7.1 Roles and isolation

Four reviewers (`correctness`, `security`, `architecture`, `policy`) then an `arbiter`. Each reviewer gets a
**projection** of the change, not the whole context: it cannot see another reviewer's verdict, and the coder
role never receives `issue_body`. Prompts are assembled from the projection and the hash covers what was
sent, so "which prompt produced this verdict" is answerable after the fact.

### 7.2 Independence (the honest version)

`provider_count` counts **equivalence classes** of providers, where two records are the same provider if they
share a credential **or** a normalised endpoint (scheme/host case, trailing slash, default port):

| Case | Result | Why |
|---|---|---|
| two keys, one endpoint | 1 | same weights, same deployment |
| one key, two endpoints | 1 | same account behind a mirror |
| two keys, two endpoints | 2 | genuine |
| one provider only | 1 + caveat sentence | I18 is *not* satisfied; the verdict says so |

Because A2 is deferred, **every verdict today carries the single-provider caveat**. Two model ids from one
vendor are independence of *ids*, not of *vendor*, and the payload says exactly that rather than implying
more.

### 7.3 Aggregation

Threshold voting (`approve_threshold`, default 3) with severity escalation to `escalate`, `block` on
blocking severity, and a conflict matrix recorded for the 2.G view. A human override
(`/reviews/{id}/override_approve`) requires a ≥ 50-character reason, writes exactly one decision, and is
refused at 49 characters — verified (49 → 422, 50 → 303).

**Veto roles are not implemented** (owner answered A11 "can"; the card was stopped mid-flight and reverted).
Consequence, stated plainly: a low-severity `request_changes` from policy can still be outvoted 3–1.

### 7.4 Adapter parity

`sources/gitlab` and `sources/github` produce identical decision sequences and identical
`why.format_text()` output over the same change set (44–45 assertions each side). Parity is a test, not a
claim.

---

## 8. Reliability

### 8.1 One execution per job

Leases in Postgres with `FOR UPDATE SKIP LOCKED`. Probe: 20 concurrent claimers over 10 jobs → **exactly 10
winners, 10 active leases**. On SQLite the same guarantee degrades to single-process, which is why P1 chose
Postgres (A3 installed the cluster; §10.3).

### 8.2 Budget

Reserve before the calls, settle after, release on failure (TC-046). A refusal is
`review_budget_exhausted` with **zero** model calls, and the reservation is not discarded — a refused review
must not cost money or vanish.

### 8.3 Pricing

Charge = `Σ(prompt_tokens × in_rate + completion_tokens × out_rate)` from the roster. When a provider omits
`usage`, the pre-flight estimate is charged and `priced_from="estimate"` records the substitution; when
neither exists the call is refused rather than priced at zero. Verified: four report costs sum to
`0.00167176`.

### 8.4 Replay

`reliability/replay.py` re-executes a recorded sequence to reproduce a verdict without calling a provider,
which is what makes a dispute auditable offline.

---

## 9. Security

### 9.1 Secrets at rest

`secrets.py` encrypts settings values with Fernet (`UNIORCHESTRA_SECRET_KEY` or `data/.secret.key`) as
`enc:v1:<b64>`. Verified: `grep -a glpat- data/*.db` → **0 matches**, while decrypted use still returns
`GET /user` 200. Read and write tokens are separate; the writer is project-scoped (`project_write_optin`).

### 9.2 Transport

TLS toggles `Secure` on the session cookie and emits `Strict-Transport-Security: max-age=31536000`; plain
HTTP omits both (verified in both directions). Operator and orca tokens are printed only by
`python -m uniorchestra token show` on the host, never on a page.

### 9.3 Blast radius

A project is writable only if an opt-in row exists *and* the token can see it. Only `hello-world` is enabled
(A9: testify through hello-world first). Host-scoped project resolution refuses absolute URLs, protocol
relative URLs and traversal (`https://evil.example/x`, `//evil.example/x`, `/projects/7/../../x` → refused,
0 extra calls) — the fix that stopped cross-host writes.

### 9.4 Known exposures

`data/.secret.key` + `data/uniorchestra.db` together equal credential compromise (A4). No retention or
pruning (A8). No cost ceiling per job (A7). These are recorded, not mitigated.

---

## 10. Operations

### 10.1 CLI (`python -m uniorchestra …`)

```
serve · why · sync · poll · job · token show|rotate · providers list|add|rm ·
roles show|set · policy show|validate · seed · audit · report monthly · export decisions · recon
```

### 10.2 Configuration

Settings live in the `settings` table (encrypted where sensitive): `gitlab.host`, `gitlab.token`,
`gitlab.write_token`, TLS paths, model provider records, roster roles, thresholds. `.env` carries only
`UNIORCHESTRA_SECRET_KEY` and provider API keys.

### 10.3 Runtime inventory (this host)

| Piece | Value |
|---|---|
| App | `http://127.0.0.1:8011` (`/healthz` 200) |
| Postgres | 17.6 portable, `127.0.0.1:55432`, autostart `HKCU\…\Run\BattleStar-Postgres`; `docs/postgres-service.md` |
| Tests | 758 passed / 28 skipped, hermetic (no provider key), `pytest -m live` for real calls |
| CI | GitHub Actions `ci`, postgres:17 service, must-not-skip guards |

### 10.4 Two host traps, documented so they are not "simplified" away

1. `pg_ctl start` dies with `0xC0000142`; start `postgres.exe` directly.
2. Any MSYS/mingw directory on `PATH` kills `postgres.exe` the same way.

---

## 11. What is not built (and why that is visible)

| # | Gap | Effect | Reversal path |
|---|---|---|---|
| G1 | `policy`/`security` veto roles | policy dissent can be outvoted 3–1 | TC-048 written, not implemented (A11) |
| G2 | Second provider (A2) | independence is id-level only | `providers add` + `roles set`; no code |
| G3 | CI status polling | jobs park at `AWAITING_CI` unless an event is pushed | one poller endpoint |
| G4 | Model tiers by criticality | `model_tier` exists as a field, no mapping | roster table extension |
| G5 | Prompt version registry | `prompt_version` is a stamp, not a history | store prompts by version |
| G6 | Alert target (A10) | SLA records; delivery proven only against a stub | set webhook |
| G7 | Cost ceiling per job (A7) | usage recorded, nothing caps | one budget row |
| G8 | Retention/pruning (A8) | tables grow forever | scheduled prune |
| G9 | Reviewable demo job (A12) | APPROVED demonstrable only on trivial diffs | enable a real job class |
| G10 | QA gate | **suspended until UAT (D17)** | resume three clean runs |

**Gate status at `897c68d`:** Phases 0–2 signed (CR + QA). Phases 3–5 code-complete, CR r10 =
0 blocker / 7 major, six closed by TC-046/TC-047; **CR round 11 not run**. Nothing after Phase 2 is signed,
and no status line in this project may say otherwise.

---

## 12. Traceability

| Corpus | Requirement surface | Code | Evidence |
|---|---|---|---|
| Part I §4, §6 | states, 20 transitions | `team_patch/states.py` | transition tests |
| Part I §5, §9 | artifact contract, config | `artifacts.py`, `config.py` | step-refusal tests |
| Part II §14–§21 | sequence, CI loop, review contract, gate | `engine.py`, `review_stage.py`, `approval.py` | live MR runs `!2 !3 !5` |
| Part III §25–§34 | prompts, scoring, 2.G presentation | `prompts.py`, `arbiter.py`, `views/` | prompt-hash tests |
| Part IV §36–§46 | ledger, metrics, folding | `ledger/`, `views/fold.py` | monthly report, 1000-sample timeline in 0.09 s |
| Part V §48–§56 | correlation, budget_realloc | `ledger/queries.py`, `views/budget.py` | query tests |
| Part VI §59–§70 | reconciliation, cross-correlation | `recon/` | alert fingerprint tests |
| `gitlab.md` | GitLab-first scope | `sources/`, `gitlab_write.py` | parity tests |

---

## 13. Change control

Any edit to this document: bump the version, add a row to the change table below with the reason, and cite
the code sha it describes. Structural changes (new module, new table, new state) require a CR number.

| Version | Date | Change | Code sha | By |
|---|---|---|---|---|
| 1.0 draft | 2026-12-11 | initial technical spec: component map, data model, states, contracts, review panel, reliability, security, operations, gaps | `897c68d` | [Leader] |

---

**Pending Approval** — this is a draft for The Architect. It describes what exists; it does not decide what
should exist next.
