# UniOrchestra — final report (frozen English source)

- project: `uniorchestra` · owner: [Leader] · issued 2026-12-10
- build: `4c68e5bd1896e1c35601c8d1186227cf035fdb6a` (`TC-018I`), branch `main`
- repo: `andrewunijaya-ship-it/uniorchestra` (private)
- report status: **delivered scope signed off; 47 of 114 acceptance criteria are open scope.** This
  report is the source for the Malay and Chinese versions; it is frozen before translation.

---

## 1. What was asked

A GitLab-first agentic dev fleet. One coordinator — the **orca**, control plane only — routes GitLab
work to self-contained dev teams. Each team runs the full pipeline internally: intake, plan, code,
test, docs, lint, commit, merge request, CI. Each team reviews with different agents and models than
the coder, and stops at a merge request. A human merges. Every decision is recorded, queryable,
cost-attributed, sampled for calibration and reconciled daily.

The owner's direction fixed six points at intake: a private GitHub repo with all work on `main` (no
branches); a stack chosen for what the work needs; `deepseek-flash` for the first build; GitLab
account linking plus a project registry with active and deactivated development; every phase walked;
and a single tenant first. Later answers added: skip the webhook test (no public URL), create a
`hello-world` scratch project, park every other project, and continue until the final stage.

## 2. What was delivered

| Area | Delivered |
|---|---|
| GitLab ingest | account linking by token (`/user`, with a fine-grained fallback via `/personal_access_tokens/self`); project import; active/deactivated registry; webhook ingest; an API poller with per-project and per-kind cursors, dedupe and 429 handling |
| Decision log | append-only and hash-chained (`prev_hash → hash`), verifiable via `GET /api/v1/audit` and `uniorchestra audit`; every control-plane and pipeline transition writes one row under one `correlation_id` |
| `why` | ordered states, actor, SHA, evidence hash and stuck reason for a merge request — HTML, JSON and CLI |
| `team_patch` | 10 states plus 3 terminals, 11 hash-bound artifacts (I14), 12 reason codes, retry caps (coder 3, rebase 1, CI 1, planner 1, 5 conflict files, 15-minute CI timeout, 400-line diff cap, coverage −0.02) |
| `orca` | five-member team contract; registry with heartbeat and expiry; capability, budget and health router with a deterministic tie-break; idempotent leases with `extend_for_ci`; queue with a total-constant invariant; HTTP service; dispatch tick; SQLite-backed jobs and leases that survive a restart |
| `team_review` | intake hash validation; four context-isolated reviewers (I16, `[REDACTED]`); arbiter with severity weighting and conflict matrix; 20% budget with no security downgrade; feedback ceiling; I17 adopt refusal; I18 model-pair check |
| 2.G decision view | Level 0–3 folding, status-based defaults, CI wait excluded from team time, approximate markers, jobs/registry split, correlation timeline |
| Calibration ledger | append-only `sample`/`blind_review`/`comparison`; 5% stratified sampling with 100% incident capture outside the random quota; 3×-weighted false negatives; evidence-gated actions with 7-day execute and 30-day rollback; correlation queries with a mandatory tenant |
| Reconciliation | 7 invariants this schema can express; 9 registered as not applicable with reasons; 6 inconsistency classes; alert idempotence; an auto-fix whitelist that never touches `missing_reference` or `hash_mismatch`; handling state machine; SLA flagging |
| Hardening | dashboard session auth plus CSRF defence; bearer auth on the orca API with team identity on result, renew and ack; lease revival and abandonment deadlines; token show/rotate CLI; docs secret guard |

Scale: 19 commits, 14,143 lines of product code, 7,835 lines of tests, **403 tests passing**, CI green
on every push.

## 3. Evidence that it works

- **Real GitLab, not fixtures**: account `haryatimoktar` on gitlab.com linked; 66 projects imported;
  65 parked, 1 active (`haryatimoktar/hello-world`). The poller ingested real merge request `!1` and
  `why` rendered it as `CODING.EDITING` with actor and SHA; a second poll returned
  `duplicates=1, events_stored=0`.
- **Wired dispatch**: a job enqueued through the orca HTTP service is routed, leased and executed by
  the team agent through the `team_patch` engine, returned as a result carrying its pipeline
  decisions, and acknowledged. An independent run produced ten pipeline states plus the
  control-plane rows, `current_state = INTEGRATING.AWAITING_CI`, stuck reason "CI is green; waiting
  for a human to merge".
- **Failure paths proven**: a crashed team requeues exactly once; a job waiting on CI is not mistaken
  for a crash; a foreign heartbeat cannot touch another team's lease; an orca restart preserves the
  fleet.
- **Reconciliation on the live database**: 7 applicable invariants pass, 9 named as not applicable.

## 4. Review and test gates

| Gate | Result |
|---|---|
| Code review, round 1 | CHANGES REQUIRED — 4 blockers (no auth/CSRF, orca API unauthenticated, CI-wait leases expired, in-memory control plane), 23 majors, 9 nits |
| Code review, round 2 | CHANGES REQUIRED — the auth fix blocked GitLab's own webhook; two generated secrets with no way to read them |
| Code review, round 3 | APPROVED WITH CONDITIONS — a stale lease could fail a live team; secrets pasted in docs |
| Code review, round 4 | CHANGES REQUIRED — a foreign stale lease aborted every team's heartbeat |
| Code review, round 5 | **APPROVED — 0 blockers, 0 majors, 2 nits** at `4c68e5b` |
| QA, delivered scope | **PASSED — three consecutive clean runs** at `4c68e5b`: 67/67 rows PASS, 0 FAIL, 0 CONDITION; 47 rows OPEN |

Every review round found defects the test suite could not: the suite was green through four of them.

## 5. Acceptance status (all 114 criteria)

| Status | Count | Meaning |
|---|---:|---|
| IMPLEMENTED | 45 | a named test, route or CLI proves it |
| PARTIAL | 22 | the behaviour exists with a stated gap |
| NOT_IMPLEMENTED | 47 | no code was found; open scope |
| **Delivered scope (D13)** | **67** | what QA signed |
| **Open scope** | **47** | listed, never counted as passes |

The largest open blocks are the review UI affordances, prompt and calibration integration with real
model calls, multi-team fleet behaviour at scale, and several 2.G presentation details.

## 6. Decisions that shaped the delivery

`D2` source precedence (the six `Final_n` files are normative; the merged starter is truncated) · `D3`
English is the contract, Chinese prevails on discrepancy · `D4` GitLab-first scope is binding · `D7`
one branch, CI-on-push is the gate · `D9` a single model at the start, so I18 independence is
unsatisfied by configuration · `D12` single tenant with `tenant_id` from day one, isolation not
enforced · `D13` QA signs the delivered scope only · `D14` a foreign heartbeat is reported per job
rather than rejected with 409.

## 7. Residual risks and open gates

1. **47 of 114 acceptance criteria are not implemented.** This is the largest gap and it is scope, not
   a defect.
2. **Transport security is not deployable past a localhost pilot**: no TLS, no `Secure` cookie, and the
   GitLab token is stored in plaintext in the SQLite file.
3. **Postgres was not adopted.** Leases are correct in a single process; concurrency across processes
   is unproven. This was flagged before dispatch existed and remains the owner's decision.
4. **No model calls exist anywhere.** `team_review` has contracts, context isolation, arbitration and
   budgets, but no LLM is invoked, so review quality is unmeasured.
5. **No real webhook delivery** has been observed (the host is behind NAT); the poller is the proven
   event path. CI-status polling and comment ingestion are absent.
6. **Six convention-level findings** from review round 2 remain open and are recorded in the gap
   register, not fixed.
7. **Two documentary defects**: `AC-P2-06` conflicts with the owner's OD-3 decision, and `AC-P6-01`
   cites invariant identifiers that do not exist in the reconciliation registry.
8. **No pull request exists.** By `D7` the delivery is a branch-free `main` line; review was performed
   against commit ranges, so there is no merge surface to point at.

## 8. Where things live

| Artefact | Path |
|---|---|
| Brief, decisions, cards, gap register | `projects/uniorchestra/00-brief/` |
| Normative spec, 114-row acceptance matrix, conflict register, glossary | `projects/uniorchestra/01-spec/` |
| Dev notes per card | `projects/uniorchestra/03-dev/` |
| Review rounds 1-5 | `projects/uniorchestra/04-cr/` |
| QA reports (historical and final) + harness + evidence | `projects/uniorchestra/05-qa/` |

## 9. Monitoring decision

The follow-up surfaces that exist for this project are: the GitHub repository `main` head, CI runs,
the `hello-world` GitLab project (its MR `!1` and any pipeline), and the local app on `127.0.0.1:8011`.
The owner has not yet said whether they want [Monitor] follow-up; that answer is recorded as **pending**
in `00-brief/`, and no watch is commissioned until it is given.

## 10. One-line state

**Delivered and signed off on the delivered scope (67 of 114 criteria, three clean QA runs, CR
approved), single-tenant and single-process, with transport security, Postgres and the remaining 47
criteria explicitly open.**
