# UniOrchestra — gap register (what is not done)

- as of 2026-12-10 · code `15311da` on `main` · tests 125 passed · CI green (48485769702, 48485819106)
- author: [Leader] (compiled from the delivered tree, not from role self-reports)
- this file is the answer to "after development, give me the list of what hasn't been done"

## 0. How to read this

Three different things are commonly called "not done". They are separated here because
they need different decisions:

- **§1 Phases** — the plan's own increments (Phases 2-5 are simply not started).
- **§2 Built, but with a limit** — working code that would fail under load, attack, or a
  second user. These are defects waiting for a trigger.
- **§3 Not exercised** — code that may be right but has never met reality (no GitLab
  token, no CR, no QA run).

Nothing in this file is a promise about time; estimates are marked `~`.

## 1. Phase status against `gitlab.md`

| Phase | Planned | Status | What exists | What is missing |
|---|---|---|---|---|
| 1 · GitLab read-only | 2 wks | **working on real data** | real account + 66 projects; poller ingests real MR events; `why` verified on `hello-world!1` (CODING.EDITING, actor, sha); dedupe proven by re-poll; decision log + hash chain; dashboard | webhook deferred (NAT); no CI-status polling; state derivation is approximate below `PRE_REVIEWING` |
| 2 · one team, dispatch on | 2-4 wks | **wired (single process)** | `team_patch` + `orca` core + orca HTTP service + dispatch tick + team agent; job → route → lease → pipeline → result → ack verified independently (10 pipeline states + ORCA rows, `current_state = INTEGRATING.AWAITING_CI`) | Postgres lease store (concurrency), auth on the orca API, real executor with model calls, real MR creation, A/B harness |
| 3 · fleet expands | 4-6 wks | **review core built** | `team_review`: I16 whitelists with `[REDACTED]`, sast-only projection for security, arbiter rules with conflict matrix, 20% budget with no security downgrade, feedback ceiling, I17 adopt refusal, I18 model-pair check (78 tests) | model calls, prompt versions, calibration/sampling, escalation SLA, 2.G rendering |
| 4 · tuned/hardened | ongoing | **core built** | calibration ledger (append-only, 5% stratified + 100% incident, 3× FN weighting, evidence-gated actions with rollback) and reconciliation (7 applicable invariants, 6 classes, alert idempotence, whitelist, state machine); `recon --once` verified on the live DB: 7/7 passed, 9 N/A | monthly report delivery, alert routing to chat/email, calibration UI badges, trend history |
| 5 · second source | later | **not started** | — | second adapter (GitHub or Jira) and the proof it costs one adapter |

Phase 1's exit test — "for any MR, answer *why*" — is met against fixture and demo
traffic, and **only** against those. It has not been proven on a real merge request,
because no GitLab token exists on this node (G-11).

## 2. Built, but with a known limit

| ID | Limit | Why it matters | Closing it |
|---|---|---|---|
| G-01 | **No authentication on the dashboard or API.** Anyone who can reach the port can toggle projects and read the decision log. | Single-tenant internal tool assumption only. The port is bound to `127.0.0.1` by default; that is the entire control. | ~1 day: session login or a shared bearer token + bind-to-private-interface check at boot |
| G-02 | **Token stored in plaintext** in the SQLite file. | Any file read = full GitLab access with that token's scope. | ~1-2 days: envelope encryption with an OS-keystore key, or move the token to an external secret store |
| G-03 | **HTTP only, no TLS.** The settings form posts the token in clear text on the wire. | Unusable beyond loopback. | ~0.5 day behind a reverse proxy + HSTS; the app should refuse non-HTTPS when bound to a non-loopback address |
| G-04 | **No rate limiting or body-size cap** on the webhook endpoint. | A hostile caller can grow the event table and the hash chain without bound. | ~0.5 day: per-IP token bucket + max body size |
| G-05 | **Webhook replay window not checked.** The secret is compared, but a captured valid payload can be reposted; dedupe stops double-recording only if the same event UUID is reused. | An attacker with the secret can inject events indefinitely; an attacker who captures a payload can replay it under a fresh UUID. | ~0.5 day: reject payloads older than N minutes (GitLab sends no timestamp header, so hash the body and keep a seen-set) |
| G-06 | **SQLite, single process.** The decision chain is serialised with `BEGIN IMMEDIATE`. | Correct at Phase-1 volume; cannot host concurrent team agents or leases (`SELECT … FOR UPDATE SKIP LOCKED` is unavailable). | ~1 week: Postgres port of `db.py` + query sites; required before Phase 2 dispatch |
| G-07 | **Hash chain is not externally anchored.** An attacker with DB write access can recompute the whole chain. | Tamper-evidence is only against accidental edits. | ~1 day: sign the daily head and publish it (repo commit or GitLab MR note) |
| G-08 | **State mapping is approximate.** `PLANNING` infers from `mr_open`; approvals are assumed to precede merge; there is no `REBASING`/`DOCUMENTING`/`PRE_REVIEWING` evidence in GitLab webhooks at all. | The chain can claim a state the pipeline did not actually execute. Every approximate row is marked `confidence=approximate`, but the UI does not yet distinguish them. | ~1-2 days: label approximate rows in the UI + define which states require a team-side signal instead of a GitLab signal (design decision, TC-002) |
| G-09 | ~~Webhook-only ingestion~~ **closed 2026-12-10 by TC-013**: poller with per-project/per-kind cursors, advanced only after a fully ingested page. | — | — |
| G-10 | **No schema migrations.** `CREATE TABLE IF NOT EXISTS` only. | Adding a column later needs manual ALTER or a wipe; the demo DB and a real DB will drift. | ~0.5 day: version table + migration scripts |
| G-12 | **No project-level settings** beyond active/deactivated (no budget, labels, team assignment, webhook config). | Phase 2 needs per-project budget and team affinity. | design in TC-005 |
| G-13 | **No filters, search or pagination** on decisions; the dashboard shows the last 25. | Unusable as an audit tool once volume grows. | ~1-2 days with the 2.G view (TC-007) |
| G-26 | ~~Decision transport across machines~~ **closed 2026-12-10 by TC-014G**: the agent returns `decisions[]` in its result and the orca persists them under the job's `correlation_id` before `ORCA/job_result`. Verified with an agent constructed **without** any `db_path`. Nit carried: the engine labels the "patch ready" row with reason `pre_review_done`, so that reason appears twice in a chain. | — | — |
| G-27 | **The orca control API authenticates nobody and carries no team identity** (CR B-S2). Any process on the host can register a team, pull work, or report any leased job as done. | This is not in the token-exposure class — it is a missing authorization boundary on the control plane. | TC-018F: bearer token on `/orca/*`, `team_id` on result/ack matched against the lease |
| G-28 | **The control plane is process memory** (CR B-C2): registry, queue, leases and job metadata vanish on restart, and in-flight results are then rejected as unknown jobs. | An orca restart silently destroys every in-flight job, while the decision log keeps a `lease_issued` with no terminal row. | TC-018F: `jobs`/`leases` tables + SQLite `LeaseStore`, loaded at boot |
| G-29 | **The auth fix blocked GitLab's own webhook** (CR r2 B-N1): `POST /webhooks/gitlab` sits behind the session middleware, so a machine caller is redirected to `/login` and every real delivery fails. | Phase-1 ingest would be dead in any deployment while the suite stayed green — the tests used a logged-in client. | TC-018G: whitelist the route, keep the `X-Gitlab-Token` check, anonymous-path tests |
| G-30 | **Two generated secrets with no supported way to read them** (CR r2 B-N2): `operator.token` and `orca.api_token` are stored but never exposed, and `TeamAgent` has no path that reads the orca token. | A fresh install dead-ends at `/login`; a second host cannot authenticate; only the test helper could read them. | TC-018G: `token show` / `token rotate` + a supported agent auth path |
| G-31 | **The writer could target a different project than the one named** (CR r6 B6-1): `_project` matched the registry row id first and fell back to `gitlab_id`, so a caller passing a GitLab id could land on another project's row — and pass both guards against it. | A wrong-project write is the most dangerous failure this system can have; it is one id collision away from editing work the operator never opted in. | TC-023F: strict `gitlab_project_id` resolution, no fallback, distinct names for the two ids |
| G-32 | **CSV export carried spreadsheet formulas** (CR r6 B6-2). | A decision input beginning `=`, `+`, `-` or `@` executes on open in Excel/Sheets. | TC-023F: neutralise leading formula characters on the CSV path only |
| G-33 | **`--out` could truncate the database** (CR r6 B6-3): no comparison against the DB path, parents auto-created. | `export decisions --out data/uniorchestra.db` destroys the decision log — the product's only artifact. | TC-023F: refuse the DB path (including symlinks), require existing parents, guard traversal |
| G-14 | **`why` covers merge requests only.** Issues and branches have correlations but no page/CLI. | The owner asked for MR "why"; anything else is raw decision rows. | ~1 day |

## 3. Not exercised (code present, reality absent)

| ID | Missing exercise | Consequence |
|---|---|---|
| G-11 | **Event path proven for merge requests 2026-12-10**: the poller ingested `hello-world!1` from the real API and `why` rendered it. Still unproven: a real **webhook** delivery (deferred — no public URL), pipeline/issue payloads from real objects, self-hosted GitLab. | The contract now meets reality for MRs; CI/issue shapes remain fixture-tested. | Configure one pipeline on the scratch project and re-poll; webhook becomes the low-latency path once the app is reachable |
| G-15 | **No CR review.** The code was written in-session because [Dev] runs on the opencode backend; no [CR] pass exists. | Style, error handling, and the `Begin immediate` concurrency path are unreviewed. |
| G-16 | **No QA run, let alone three consecutive clean runs.** Only the dev's own pytest suite (258 tests) exists for the codebase; no role-signed QA, no AC matrix grading. | Definition of Done is not met; nothing may be called signed off. |
| G-17 | **No browser E2E test.** Screenshots were captured manually; the toggle/redirect flow is only unit-tested. | A template change can break navigation without failing CI. |
| G-18 | **No load or performance test.** Claim in `README` of "Phase 1 volume" is an assumption, not a measurement. | Unknown behaviour at 10⁴-10⁵ events. |
| G-19 | **No backup/restore.** `data/*.db` is a single file with no snapshot policy. | Losing it loses the decision log — the product's only artifact. |
| G-20 | **No accessibility or keyboard check.** | Internal tool; not audited at all. |

## 4. Spec requirements that a single deployment cannot satisfy

| ID | Requirement | Why it cannot pass today | What unblocks it |
|---|---|---|---|
| G-21 | **I18 model independence** (five distinct model ids in `team_review`) | D9 runs one model (`deepseek-flash`). `AC-P2-06` is OPEN by configuration, not by bug. | Configure `deepseek-v4-pro` for reviewers, or label every verdict `independence: degraded` |
| G-22 | **5% blind human sampling** (calibration) | Needs named human reviewers and a cadence; the code for it does not exist yet either. | Owner names reviewers; TC-008 |
| G-23 | **Tenant isolation** (`AC-P5-07`: query without `tenant_id` refused) | `tenant_id` columns exist, but no auth and no tenant filter. | D12 deliberate; revisit when a second tenant is foreseeable |
| G-24 | **Human-always-merges** | Structurally true (no write path exists), so the invariant is met by absence rather than by enforcement. | Phase 2 must keep it when MR creation is added — that is where it can break |
| G-25 | **Cost ledger / budgets** | Not built; no model calls are made yet, so there is nothing to meter. | TC-004/TC-008 |

## 5. The short list — what must happen before this touches a real project

1. **Answer G-11 first**: a real GitLab instance, a `read_api` token, one scratch project,
   one webhook. Everything else is secondary until the adapter has met reality.
2. **G-01 + G-03**: login and TLS before the port is reachable from anything but loopback.
3. **G-16**: one QA run against the 30-AC slice, then the usual three-clean-run rule.
4. **G-08**: mark approximate states in the UI, or the "why" answer overstates certainty.
5. **G-09**: a backfill cursor, or restarts silently lose history.
6. **G-21**: decide the reviewer model before `team_review` is built, not after.
7. **G-06**: Postgres before dispatch (leases need row locking; SQLite will not do).
8. **G-19**: a one-line nightly copy of `data/` — the cheapest insurance in this list.

## 6. What is genuinely finished

- Account linking by token, with masked storage and no leak in any response.
- Project registry with active/deactivated development, sync idempotence, and decision rows.
- Webhook ingest for five event kinds with secret check, dedupe, and inactive-project gating.
- Append-only hash-chained decision log, verifiable via `/api/v1/audit` and `uniorchestra audit`.
- `why` for a merge request: ordered states, actor, SHA, evidence hash, stuck reason — HTML, JSON and CLI.
- `team_patch` core as a pure library: 10-state machine + 3 terminals, the 11 artifacts
  with derived sha256 hashes and I14 binding, the 12 `team_internal` reason codes, retry
  caps, and 95 tests over the §6 transition table — produced by the opencode [Dev] role,
  **not CR-reviewed**.
- `orca` control-plane core: five-member team contract, self-registration/heartbeat/expiry,
  capability+slot+budget+health routing with a deterministic tie-break and `NoTeamAvailable`,
  idempotent leases with `extend_for_ci`, and a queue whose total-constant invariant is
  re-checked on every mutation — 50 tests. **Not CR-reviewed, not wired to HTTP or Postgres.**
- 175 tests, CI on push, ADR-001…004, demo seed, screenshots.

That is the Phase-1 slice plus the owner's registry feature. It is not the fleet.
