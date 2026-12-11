# UniOrchestra — decisions waiting on the owner

- issued 2026-12-10 by [Leader] · applies to Phase 2 and later
- rule followed: each item below is **held**, not guessed. Work that does not depend on it continues.
- answer format: one line per item, e.g. `P1: yes` or `P3: flash + v4-pro`

## P1 — Adopt Postgres?

**Why it matters.** Leases and job state are correct in a single process. That is proven: restart
durability, expiry, requeue-once. Phase 3 puts several teams on several hosts against one orca.
SQLite cannot give row-level locking across processes, so "a job is executed once" becomes a
probability rather than a guarantee.

**Options.** (a) Adopt Postgres before Phase 3. (b) Keep SQLite and stay single-process (demo scale).

**Recommendation.** (a). The lease store is already behind a protocol. The work is one adapter plus
a migration, not a rewrite.

**Held meanwhile.** Phase 2 stays single-process, and every document says so.

## P2 — Transport security before anything leaves loopback?

**Why it matters.** Today: HTTP only, no `Secure` cookie, and the GitLab token sits in plaintext in
the SQLite file. In [CR]'s own words, this is the one thing it would not deploy past a localhost
pilot.

**Options.** (a) TLS reverse proxy + encrypted token at rest before any non-loopback exposure.
(b) Accept loopback-only until Phase 3.

**Recommendation.** (a) if the app will ever be reached from another machine; (b) is honest only if
it stays on 127.0.0.1.

**Held meanwhile.** The app binds 127.0.0.1 and the README states the limitation.

## P3 — Which models for real review?

**Why it matters.** `team_review` has contracts, isolation, arbitration and budgets, but **no model
is ever called**. I18 (five distinct model ids) is unsatisfiable with one model. The current build
therefore cannot claim review independence.

**Options.** (a) `deepseek-flash` for coder + `deepseek-v4-pro` for reviewers (distinct ids, one
provider). (b) Add a second provider. (c) Stay single-model and label every verdict "degraded".

**Recommendation.** (a) to unblock, (b) later if calibration shows provider bias.

**Held meanwhile.** No model calls are wired, so nothing is mislabelled.

## P4 — Token scope for the write path

**Why it matters.** The stored token can create projects, branches and MRs. Phase 2 needs that; a
read-only posture does not.

**Options.** (a) Keep the current account token, restricted by the per-project opt-in. (b) Issue a
project access token scoped to `hello-world` only and store that instead.

**Recommendation.** (b) — the blast radius becomes one project, and the opt-in then guards intent
rather than capability.

**Held meanwhile.** The opt-in gate is in force; only `hello-world` is active.

## P5 — Which of the 47 undelivered criteria matter?

**Why it matters.** 47 of 114 ACs were never in the delivered scope. Which ones you want changes
what Phase 3 builds first.

**Recommendation.** Pick by consequence, not by count: review prompts with real models (P3), 2.G
conflict/budget presentation, escalation SLA, multi-team routing at scale.

**Held meanwhile.** Phase 2 work (dispatch → MR → A/B) proceeds; it does not depend on this choice.

## P6 — What exactly is the A/B comparison?

**Why it matters.** Phase 2's exit says "A/B vs the current ship-it MRs". That needs a baseline:
which repository, which MRs, which metric (merge time, review findings, revert rate).

**Options.** (a) Use this repo's recent commits as the baseline. (b) Use a named GitLab project with
recent MRs. (c) Defer A/B to Phase 3.

**Recommendation.** (b) if you name the project; otherwise (c), and Phase 2 exits on "one real MR
opened by a dispatched team" alone.

**Held meanwhile.** The mechanical job (TC-021) proves the transport without needing a baseline.
