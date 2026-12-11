# UniOrchestra — development phases

> **Development stopped by the owner 2026-12-11.** Everything committed is pushed:
> `main` @ `897c68d` on `github.com/andrewunijaya-ship-it/uniorchestra` (private), local == remote, CI green
> (run `48753407067`), suite 758 passed hermetic.
>
> **State at stop:** Phases 0–2 signed (CR + QA). Phases 3–5 code-complete, **CR r10 = 0 blocker / 7 major**,
> six of those majors fixed (TC-046, TC-047) and verified; **CR round 11 was never run**, and QA is deferred
> to UAT by D17. **TC-048 (veto roles, A11 "can") was killed mid-flight and reverted** — the owner's answer
> stands as a requirement, the code does not exist yet.
>
> Untested-by-me at stop: `!8`-style veto behaviour (not implemented), model tiers, CI-status polling.

- issued 2026-12-10 · build `a1c871b` on `main` · 418 tests · CI green
- this file is the cross-check sheet: what each phase means, what is proven, what is left

## The five phases (from the scope decision `gitlab.md`)

| # | Phase | Planned duration | Exit criterion |
|---|---|---|---|
| 0 | Spec, design, decisions | — | a normative spec and an acceptance matrix exist |
| 1 | GitLab read-only | 2 weeks | for any merge request, the system can answer **why** |
| 2 | One team, dispatch on | 2-4 weeks | a dispatched team opens a real merge request on a scratch project |
| 3 | Fleet expands | 4-6 weeks | several teams, model tiers, independent review enforced, 5% blind sampling |
| 4 | Tuned and hardened | ongoing | cost/quality reports, escalation thresholds from real data |
| 5 | Second source platform | later | one new adapter, no change to orca or the teams |

## Where each phase stands today

| # | Status | Evidence already on disk | What is left |
|---|---|---|---|
| 0 | **done** | `01-spec/uniorchestra-spec.en.md`, `acceptance-matrix.md` (114 rows), `conflict-register.md` (10 entries), `glossary.md` | the spec was written *after* the code; it grades the code rather than having driven it |
| 1 | **done and signed** | real account + 66 projects; 1 active (`hello-world`); poller ingested real MR `!1`; `why` rendered it; dedupe proven; recon 7/7 on live DB; CR r5 APPROVED; QA 3/3 clean (67/67) | webhook delivery untested (NAT) — deliberately deferred; CI-status polling absent |
| 2 | **done, signed** | write adapter with opt-in; real MRs `!2 !3 !5` on `hello-world`; idempotent re-runs; one marker per job; `why` actor real; poller ingested them. **CR r8 APPROVED** (`72d997a`), **QA PASS on `8479f17`: 73/73 (67 matrix + 6 Phase 2), 0 FAIL, 0 CONDITION** | the A/B harness — **held on P6**; three non-blocking nits (N8-1/2/3) recorded |
| 3 | **running live, CR r9 changes requested** | `team_review` wired into the pipeline: a dispatched job opens its MR, then `REVIEWING` runs rules-first, four reviewers in parallel and the arbiter through the roster. Both outcomes exercised on the real project — `!7` → `request_changes` (reviewers rejected the marker as an "observational artifact"), `!8` → `APPROVED`. Verdicts carry `roster_hash`, `context_hash`, the independence note | **B9-1**: the review charge is a payload number defaulting to 0.0, so budget exhaustion is unreachable and reviews are free — TC-040 fixes it; TC-041 fixes identity/concurrency/projections |
| 4 | **built, ungated** | calibration ledger + reconciliation; `report monthly` with `root_cause`; faithful JSONL/CSV export; calibration badges and dashed rail; budget overrun/transfer rendering with `超额`/`被挪用`; `/budget` cross-job view; three timeline modes (A default, B calibration rail, C global) with 1000 events in 0.09 s (measured) | model tiers by criticality, alert routing to chat/email, trend history — all listed for The Architect |
| 5 | **built (GitHub)** | `SourceAdapter` port + GitHub adapter; parity test proves the same event yields identical decisions and identical `why` text; core carries no provider name (guard test) | the cost claim ("one adapter") is measured by CR, and Jira remains an option for The Architect |

## The gates behind "done and signed" (Phase 1)

| Gate | Result |
|---|---|
| Code review, 5 rounds | r1 4 blockers → r2 2 → r3 conditions → r4 1 → **r5 APPROVED (0/0/2)** |
| QA, delivered scope | **3/3 clean runs**, 67/67 rows PASS, 0 FAIL, 0 CONDITION, 47 OPEN by ruling D13 |
| Reports | EN source + MS + EN + ZH, heading/number/code-span diffs empty, digests in `closure-note.md` |

## What is running right now

Nothing. TC-021 and TC-021F are merged and verified against the live project; the three
`pending-decisions` translations are rendered and verified (headings, numeric multisets and code spans
all equal to the English source).

## Held, waiting on the owner — **ANSWERED 2026-12-10**

All six answered (`decisions-owner-2026-12-10-p1-p6.md`): P1 a · P2 a · P3 a · P4 b · **P5 everything** · P6 c.

Sequence now running, chosen by [Leader] and stated here so it can be checked:

1. **TC-025** P1 — Postgres lease/job/decision store (`FOR UPDATE SKIP LOCKED`), migrate command, CI
   service. *Done:* `4b8f177`, 468 tests, CI `postgres:17` runs the 7 PG tests as a must-not-skip step;
   Leader's own race probe: 20 claimers → exactly 10 winners, 10 active leases.
2. **TC-026** P2 — Fernet-encrypted secret at rest + TLS entry. *Done:* `0705499`, 475 tests. Verified
   live: `gitlab.token` is `enc:v1:…`, `grep -a glpat- data/*.db` empty, decrypted token still returns
   `/user` 200; with TLS flags the cookie is `Secure;HttpOnly;SameSite=lax` + HSTS, without them neither.
3. **TC-027** P4 — split credentials: account token for read/sync, **project access token** for writes.
4. **TC-028** P3 — the "orca brain" roster: providers/roles/policy as settings, `roster_hash` on every
   verdict, single-provider caveat emitted by the code.
5. **P5 "everything"** — 47 ACs in batches A (fleet correctness) → B (decision view) → C (calibration
   UX, needs TC-028) → D (multi-mode timeline). One card and one gate per batch; counts reported per
   batch, never as a percentage of the whole.
6. **P6 c** — no A/B; Phase 2 exit note already says "no quality claim until Phase 3".

## What "tomorrow's cross-check" should look at

1. `git log --oneline` on the product repo — 20+ commits, one per card, no branches.
2. `pytest -q` — 418+ tests, all green.
3. `05-qa/TC-019-report.md` and `04-cr/2026-12-10-code-review-r5.md` — the two gates.
4. `00-brief/gap-register.md` — everything not done, including the 47 criteria and the security debts.
5. GitLab `haryatimoktar/hello-world` — project, and (once TC-021 lands) the MR opened by the fleet.
