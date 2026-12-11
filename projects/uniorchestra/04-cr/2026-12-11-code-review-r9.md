# CR round 9 — TC-028 … TC-039, the Phase 3–5 build

**Card:** TC-037 · **Role:** [CR] · **Date:** 2026-12-11 · **Backend:** hermes
**Reviewed sha:** `9eecd18f614b986cd747836bd3c8a4b47492e6b2` (`main`, clean tree)
**Repo:** `C:\Users\Admin\work\uniorchestra` (read-only for this role; nothing edited, nothing pushed)

---

## 0. Scope — the base in the card is wrong, and it matters

The card names the range `a4f6b83..HEAD`. `a4f6b83` **is** the TC-035 commit ("make the test
suite hermetic"), so that range is two commits (`bdb3110` TC-036, `9eecd18` TC-039) and does
not contain TC-028 … TC-035 at all. The range the card *describes* ("Everything after that is
unreviewed: TC-028 … TC-036") is `72d997a..HEAD`:

```
9eecd18 TC-039: one independence record with note and provider count
bdb3110 TC-036: review every dispatched job after the MR opens
a4f6b83 TC-035: make the test suite hermetic      <-- the base in the card
947e360 TC-034: source adapter port with GitHub parity and honest capability matrix
16a3d4e TC-033: multi-mode timeline, calibration refs, auto-pause and root cause
2464477 TC-032: calibration badges, budget realloc view and audit links
638cf07 TC-031: decision view with fold levels, escalated actions and handoff node
6daa461 TC-030: context isolation, rules-first, parallel review and approval binding
41d4439 docs: TC-029 dev notes with row-level evidence
7a39e31 TC-029: reliability locks, idempotency, budgets, SLA and replay
e02690a TC-028: orca brain roster with encrypted provider keys and real reviews
72d997a TC-023G: host-scoped project resolution, safe _send, POSIX symlink CI  <-- r8 sign-off
```

I reviewed **`72d997a..9eecd18`** (11 commits, 126 files, +22 503 / −112) because that is the
range the seven review sections ask about. Recording both shas so QA and [Git] can reconcile.
`8479f17` (QA's pass) is docs-only and sits inside this range; it carries no code.

Baseline I reproduced before judging anything:

```
$ ./.venv/Scripts/python.exe -m pytest -q
628 passed, 24 skipped, 1 deselected, 1 warning in 84.56s

$ unset DEEPSEEK_API_KEY && python -m pytest -q -rs     # the CI hermetic step, verbatim
628 passed, 24 skipped, 1 deselected in 70.45s
24 skips are all "UNIORCHESTRA_PG_DSN is not set" (test_postgres_store + the sqlite/postgres
parameter of test_locks/test_idempotency/test_budget/test_escalation)
```

Every finding below is either **reproduced** (script and output quoted) or labelled
**unverified**. Reproductions ran against the product tree with a stub client — no network,
no provider key, no GitLab.

---

## 1. TC-036 wiring — engine.py, states.py, review_stage.py

### B9-1 · BLOCKER · the review stage spends money and debits nothing

`uniorchestra/jobs/hello_world.py:731`, `uniorchestra/team_patch/review_stage.py:316,421-435`,
`uniorchestra/team_review/reviewer.py:492,581` — **wrong:** the amount charged to the job's
`review` allocation is a number supplied by the *job payload*, defaulting to `0.0`:

```python
# hello_world.py:731
review_cost=float(_field(job, "review_cost", 0.0) or 0.0),
```

`review_stage.py:423` then compares that caller-supplied number against the remaining
allocation, and `reviewer.py:581` charges exactly the same number after the four calls have
already happened. Nothing is derived from `usage.prompt_tokens` / `usage.completion_tokens`,
which `Reviewer.report` **does** collect (`reviewer.py:289-305`) and `Report` **does** store
(`contract.py` `prompt_tokens`/`completion_tokens`) and nobody reads.

**Why it is a blocker:** this is the only code in the product that spends money. With the
shipped caller and its default, `review_budget_exhausted` is unreachable (the gate compares
`0.0 > remaining`, which is false for any exhausted-or-not budget), and a run of a thousand
reviewed jobs consumes `0.0` of a `1.0` allocation. The card's "typed refusal rather than a
silent APPROVED" is implemented correctly and then made unreachable by the caller.

**Reproduced** (4 real reviewer calls through the stub client, `review_cost` left at the
hello-world default):

```
  model calls      : 4
  aggregate        : approve      (state INTEGRATING.AWAITING_MERGE)
  review consumed  : 0.0
  review remaining : 1.0
```

**Exact fix:** price the call, do not trust the payload. In `Reviewer.report` compute
`cost = (prompt_tokens * in_rate + completion_tokens * out_rate)` from a per-provider rate in
the roster (`providers.<name>.usd_per_1k_in/out`), sum the four report costs in `run_review`,
and pass *that* to `_charge_review_allocation`. Keep `review_cost` as a pre-flight estimate
only, and make `review_stage.py:423` refuse when the estimate is `0.0` but the roster has no
rate configured (a `LLMConfigError`-shaped typed refusal), so a misconfigured price fails
closed instead of free.

### M9-1 · MAJOR · APPROVED advances when the verdict row was not written

`uniorchestra/team_patch/review_stage.py:237-250,470,478-482` — **wrong:** `_persist` returns
`False` when `_store_for` cannot resolve a store (no `store=` argument and a connection without
a file path), and the caller ignores the return value:

```python
persisted = _persist(store, verdict, correlation_id)   # False when store is None
...
engine.record("review", verdict=verdict)               # advances anyway
```

**Why:** the card's question is "can a job reach `REVIEWING.APPROVED` without a verdict row?" —
yes. The *ordering* is right (persist at 470, advance at 478), but the failure is silent, so a
crash-adjacent misconfiguration produces an approved job whose verdict exists only in memory.
`_on_review` (`engine.py:699-726`) cannot catch it either: it sets
`artifacts["review_verdict"] = verdict` on the line before the guard reads it back
(`states.py:378-380`), so `review_approved` is tautological on this path.

**Reproduced** (in-memory connection, `store` omitted — the documented public signature):

```
  persisted        : False
  aggregate        : approve
  engine state     : INTEGRATING.AWAITING_MERGE
  verdict row?     : none written (store is None)
```

**Exact fix:** in `run_review_stage`, treat `persisted is False` as an escalation before the
state edge — `engine.record("review_escalated", reason="verdict_not_persisted", ...)` and return,
exactly as the budget branch does. Do not make `_persist` "best effort" on the money path.

### M9-8 · MAJOR · the job-supplied `review_budget` raises on the only shape JSON can carry

`uniorchestra/jobs/hello_world.py:730`, `uniorchestra/team_patch/review_stage.py:350-352,421-422`
— **wrong:** the injection point accepts a `JobBudget` *object*, but the payload path can only
deliver a JSON mapping:

```python
job_budget=_field(job, "review_budget") or _field(job, "job_budget"),
```

A dispatched job carrying `"review_budget": {...}` makes `job_budget.remaining("review")` raise
`AttributeError: 'dict' object has no attribute 'remaining'`. `hello_world.py:737` catches
`Exception` and turns it into `review_stage_error` → `REVIEWING.ESCALATED`.

**Reproduced:**

```
RAISED: AttributeError 'dict' object has no attribute 'remaining'
state after: REVIEWING        (executor then escalates with review_stage_error)
```

**Why:** a job that declares a budget can never be reviewed — it always escalates. Combined with
B9-1 this means the shipped pipeline has no budget control at all: the CLI never passes one, and
the payload path cannot.

**Exact fix:** coerce in `review_stage` — if `job_budget` is a `Mapping`, build
`JobBudget(allocations=job_budget["allocations"] if "allocations" in job_budget else job_budget,
job_id=engine.job_id, consumed=job_budget.get("consumed"))`; raise a typed
`ReviewBudgetError` for an unknown shape instead of letting `AttributeError` become an
escalation.

### M9-2 · MAJOR · a dispatched job payload can switch the review off

`uniorchestra/jobs/hello_world.py:86-89,719` — **wrong:** `_review_requested` reads
`job["review"]` (and falls back to `job["payload"]["review"]` through `_field`), i.e. the same
mapping the orca queue dispatches. `__main__.py:187` puts `"review": bool(args.review)` into the
job dict, so the flag is a payload field, not an operator privilege.

**Reproduced:**

```
  payload review=False    -> False
  top-level review=False  -> False
```

and the existing test asserts the outcome (`tests/test_tc036_review_pipeline.py:385-406`): the
job runs, skips the review stage, lands in `INTEGRATING.AWAITING_CI`, and writes one
`GIT/review_skipped` row.

**Why:** the review is the control that decides whether an MR is fit to merge. Any producer that
can enqueue a job can set `review: false` and bypass it; nothing distinguishes an operator's
`--no-review` from a payload field of the same name, and no fleet policy forces review on. The
audit row is honest, which is why this is a MAJOR and not a BLOCKER.

**Exact fix:** make the disable an explicit, privileged input. Accept `--no-review` only through
a CLI-only key that the executor does not read from the payload (e.g. `job["review_policy"]` set
by `__main__` under a key the dispatcher strips), and add a settings gate
(`review.allow_skip`, default `false`) that the executor consults; refuse (`GIT/refused`,
`review_skip_not_allowed`) when a payload tries to skip while the gate is off.

### M9-9 · MAJOR · a re-run repeats the four model calls and the charge

`uniorchestra/team_review/reviewer.py:533-538,581` — **wrong:** the `ReviewVerdict` is
idempotent on `verdict_id` (`_unique_verdict_id` = job + patch hash) and `record_verdict`
updates in place, but the *calls* and the *charge* are not keyed by anything.

**Reproduced** (same job id, same patch, `review_cost=0.25`):

```
run 1: verdict=verdict-job-rerun-6d32c66a60 calls=4 consumed=0.25
run 2: verdict=verdict-job-rerun-6d32c66a60 calls=8 consumed=0.5
verdict rows: 1
```

**Why:** the card asks "does a re-run produce a second verdict, a second charge, a second
sample?" — one verdict row, **two charges**, eight model calls. The dev note and the module
docstring (`review_stage.py:18-20`) claim re-run safety from the sampling side only; the spend
side is unguarded. A retried job is a paid job.

**Exact fix:** add a review-attempt key — `review:{job_id}:{patch_hash}` — to the existing
idempotency table (`reliability/store.py` already has `_record_artifact`), and short-circuit
`run_review` to the stored verdict when the key exists. Charge only inside the same transaction
that writes the key.

### Verified correct on this section (so [Dev] does not re-litigate it)

- **Verdict-before-state ordering** holds on all three decision branches: rules
  (`review_stage.py:388-389`), no-roster (`410-411`), model (`470`), each `_persist` before
  `engine.record("review", ...)`.
- **No path reaches `REVIEWING.APPROVED` with a non-approve verdict.** `_on_review`
  (`engine.py:719-747`) switches on `aggregate` with no fallthrough, and `REVIEWING.ESCALATED`
  is in `TERMINAL_STATES` (`states.py:80-82`), so automation cannot leave it.
- **The two honest-degradation paths cannot approve:** `escalated_verdict` hard-codes
  `aggregate="escalate"` (`review_stage.py:200`) and the budget branch writes no verdict row at
  all (`review_stage.py:430-435`) — the card's "typed refusal, not a silent APPROVED" is met.
- **Budget exhaustion is typed** (`review_budget_exhausted`) and lands in
  `REVIEWING.ESCALATED` via a real edge (`states.py:114`).
- **Sampling is `sha256(job_id) % 100 < 5`** (`review_stage.py:163-171`), deterministic across
  processes and re-runs; `_sample_verdict` reads the existing sample for the verdict id before
  appending (`275-276`). The 200-id distribution test (`test_tc036_review_pipeline.py:283-288`)
  is a real band assertion, not a tautology.
- **`--no-review` does record a reason** (`review_disabled` + `--no-review`), in a `GIT` row
  that is persisted with the job (`hello_world.py:752-761`).

---

## 2. TC-028 — models.py, llm.py

### M9-3 · MAJOR · `strict` independence is satisfied by one endpoint under two names

`uniorchestra/models.py:296-298,436-446` — **wrong:** `provider_count` counts distinct provider
*names*, and the strict gate only checks that count and duplicate model ids:

```python
def _provider_count(roster):
    return len({str(value.get("provider") or "") for value in roster["roles"].values() ...})
```

Two provider entries with the same `base_url` (and even the same `api_key_env`) under different
names satisfy `strict`. Independence is claimed at the level the card cares about — "a verdict
that is independent" — and the machine check is name-deep.

**Reproduced:**

```
  strict ok        : True []
  provider_count   : 2
  independence     : {'mode': 'strict', 'provider_count': 2, 'duplicate': [], 'note': ''}
```

The same payload with one provider and `strict` is correctly refused
(`STRICT_PROVIDER_SENTENCE`), and a duplicate model id across two providers is correctly refused
(`duplicate model ids in model_pair: r1`) — so the check exists, it is just keyed on the wrong
identity.

**Exact fix:** derive identity from the endpoint, not the label:
`provider_count = len({(base_url.rstrip("/"), api_key_env or provider) for ...})` and refuse
`strict` when two names collapse to one identity (`error: "providers 'a' and 'b' are the same
endpoint"`). `roster_hash` already covers `base_url`, so the hash side needs no change.

### Verified correct on this section

- **Key never leaks.** `LLMClient.__repr__` masks (`llm.py:99-103`); provider bodies are redacted
  before they enter a message (`llm.py:164,178`); `redact` no-ops on an empty secret
  (`llm.py:64-69`); `_provider_view` returns masked forms only (`models.py:167-186`) and
  `load_roster` never returns a plaintext key; the roster JSON excludes it
  (`test_tc028_models.py:126-148` asserts the ciphertext prefix and absence from the JSON).
- **`LLMConfigError` messages are safe:** they name the role and provider, never the key
  (`llm.py:226-238`).
- **`roster_hash` covers provider identity, not just model id.** Verified by moving
  `coder.provider` from `a` to `b` with the model id unchanged: hash `1cf6a382040d6f8a` →
  `f8f8c2d6a14ffced`.
- **Temperature is enforced at call time, twice.** `check_temperature` refuses on write
  (`models.py:743-757`) and `effective_temperature` clamps on the call path
  (`models.py:760-771`, used at `reviewer.py:214-216` and `llm.py:267-269`). The live-marked test
  asserts the outbound body's `temperature <= 0.1` (see M9-7 for why that assertion is dead).
- **Roster writes have one gate.** Every write path (`save_roster`, `set_role`, `set_policy`,
  `add_provider`, `remove_provider`) goes through `_write_roster` → `require_valid_roster`
  (`models.py:511-520`); there is no settings-page POST for the roster (`app.py` has only
  `GET /settings`), so the CLI is the only writer. A strict roster with duplicates cannot be
  saved through any of them.

---

## 3. TC-029 — reliability

### M9-4 · MAJOR · concurrent SLA sweeps deliver the same alert twice

`uniorchestra/reliability/store.py:807-843` — **wrong:** the sweep reads eligible rows, *delivers
the webhook*, and only then claims the row:

```python
rows = self._all("... WHERE state='ESCALATED' AND sla_alerted_at IS NULL ...")
for row in rows:
    ... delivered = notifier(target, payload) / self._post_webhook(...)   # line 834-841
    with self._transaction() as conn:
        cur = conn.execute("UPDATE ... SET state='SLA_EXCEEDED', sla_alerted_at=?
                            WHERE verdict_id=? AND state='ESCALATED'
                              AND sla_alerted_at IS NULL")               # line 844-853
        if cur.rowcount != 1:
            continue                                                      # too late
```

The `rowcount != 1` guard deduplicates the **decision row**, not the **delivery**.

**Reproduced** with two threads and a barrier inside the notifier (both sweeps reach the POST
before either commits):

```
  webhook deliveries: 2 ['verdict-sla', 'verdict-sla']
  sla_exceeded rows : 1
```

**Why:** the docstring promises "exactly one alert decision for that verdict" and the card asks
"duplicate alerts impossible?" — they are possible, and on a paging webhook a duplicate is a
false second incident.

**Exact fix:** claim first, deliver second, record the outcome third. `UPDATE ... SET
sla_alerted_at = ?, state = 'SLA_CLAIMED' WHERE ... AND sla_alerted_at IS NULL` inside a
transaction; only the thread that wins `rowcount == 1` calls the notifier; then
`UPDATE ... SET state='SLA_EXCEEDED', alert_delivered=?`. Add `alert_delivered` as a column, or
store the delivery result in the `sla_exceeded` decision inputs (it already carries
`alert.delivered`) and let the claim be the lock.

### M9-5 · MAJOR · lock expiry is compared against the caller's clock, with no fencing token

`uniorchestra/orca/leases.py:632-668` — **wrong:** `stamp = _aware(at or utcnow())` is this
process's clock, and the takeover is `UPDATE ... WHERE expires_at <= :stamp`. The row predicate
protects against a lost race, not against a wrong clock: a holder whose clock is ahead claims a
lock the real holder still believes it owns, and the displaced holder's next write is not
rejected by anything.

**Reproduced** (simulating a 6-minute-fast second process against a 5-minute TTL):

```
  A holds until    : 2026-12-11T12:05:00+00:00
  B acquired at    : 2026-12-11T12:06:00+00:00
  owner now        : holder-B
```

Two holders, one lock. Nothing in `Lock` carries a monotonic `fence` value, so the displaced job
cannot discover it lost the lock before mutating the MR. The `BEGIN IMMEDIATE` /
`FOR UPDATE` serialisation does not help: the transaction is correct, the *clock* is the input.

**Exact fix:** compare in the database (`expires_at <= CURRENT_TIMESTAMP`) on both backends, and
add a `fence INTEGER` to `locks` that increments on every successful acquire; return it in
`Lock` and require the caller to present it on release/renew (`WHERE fence = ?`). A writer that
presents a stale fence gets `LockNotOwned`, which is the only way to make "two holders" safe
rather than merely improbable. Residual skew between the app and the DB server is then bounded
by the DB's own monotonic clock.

### Verified correct on this section

- **Replay cannot call a model or GitLab.** `reliability/replay.py` imports only `errors` and
  `serialization`; it has no transport parameter that it can use (`transport`/`model_client` are
  read for a counter only, `replay.py:226`), and it refuses any row whose stage or reason code
  names an agent call (`replay.py:114-150`). This is structural, not a test.
- **DLQ on the third escalation is correct:** another `escalated` decision with
  `escalations=3`, `dead_letter=true`, and **no** second `dead_letter` row (`store.py:656-671`
  guards it on `not bool(job["dead_letter"])`). Re-recording the *same* verdict id does not
  advance the counter (`transitioned` at `store.py:545-548`).
- **A late approval cannot revive a dead-lettered job** (`store.py:633-637`: the reset branch is
  skipped when `dead_letter` is true).
- **`record_verdict` is idempotent per verdict id** and preserves the original `escalated_at`.

---

## 4. TC-030 — semantics

### M9-6 · MAJOR · the three context projections are never wired into the reviewer prompt

`uniorchestra/team_review/reviewer.py:535`, `uniorchestra/team_patch/review_stage.py:450`,
`uniorchestra/team_review/context.py:70-89,188-349` — **wrong:** `project_for`,
`CoderContext`, `ReviewerContext` and `build_arbiter_context` have **no production caller**
(grep: only `team_review/__init__.py` re-exports and the tests). `run_review` submits
`lambda role: engine.report(role, patch, patch_hash=digest, job_id=job_id)` — no `context=`, no
`intent=` — so all four reviewers receive exactly one thing: the patch. The TC-030 bundle is
hashed and stamped on the verdict (`review_stage.py:450-451,567`) but was never delivered.

**Why:** isolation itself is fine (see below), but the card asks whether `issue_body` is "absent
by construction" — it is, and so are `lint_report.sast`, `pr_checklist` and the plan, for the
reviewer that is supposed to read them. `ReviewVerdict.context_hash` (documented at
`contract.py:193-196` as "the context bundle actually delivered to the reviewers") therefore
attests to a bundle no model saw, and the security reviewer's SAST-only projection
(`context.py:54-61`) never runs.

**Exact fix:** either wire it — `engine.report(role, patch, context=project_for(role, artifacts),
intent=intent_summary, ...)` and pass the projected bundle's hash as `context_hash` — or drop
the projection claim from `context_hash` and rename the field. Pick one; a hash that describes
a bundle nobody received is worse than no hash.

### Verified correct on this section

- **Isolation by construction holds where it exists.** `CoderContext` has no `issue_body`
  field (`context.py:188-207`) and `build_coder_context` reads four named fields only
  (`context.py:278-309`). `project_for` redacts by **default**: a key outside the whitelist gets
  `REDACTED` (`context.py:84-89`), so a new artifact field cannot leak — the opposite of the
  deny-list failure mode the card asks about. `HISTORY_KEYS` is additionally subtracted even
  when whitelisted (`context.py:85`).
- **Parallel timing is asserted by shape, not by a wall clock.** `test_parallel_review.py:97`
  blocks all four workers on a `threading.Barrier` before any returns, and asserts
  `client.max_active >= 2`. A serial loop fails that test regardless of speed; the timing
  assertions (`:81-84`) are a second line, using an injected `clock`.
- **Rules-first is real in the triggered case:** zero model calls, the pattern names recorded,
  and the decision row carries `rules_decided` (`test_tc036_review_pipeline.py:178-205`), with a
  `ForbiddenClient` that raises if anything tries to call a model.

---

## 5. TC-031 / 032 / 033 — views

### Verified correct

- **`override_approve` refuses server-side on both grounds, and CSRF is checked first.**
  `app.py:728` `_require_csrf` runs before `_review_page` (730) and before `page.escalated`
  (733) and before the `MIN_OVERRIDE_REASON = 50` length check (738). The order is the right one
  (no state disclosure before authentication). Boundary proven both sides at 49/50 chars
  (`test_tc031_reviews.py:236-269`) and non-escalated refusal proven at the route, not the
  button (`test_tc031_reviews.py:271-289`).
- **Fold level cannot be expanded by the caller.** `?level=` is accepted and then derived from
  the verdict (`app.py:709-714`); approvals render at L0 (`test_tc031_reviews.py:163`).
- **Mode C is measured with a real fixture.** `test_tc033_timeline.py:303-332` installs
  `conn.set_trace_callback`, asserts exactly one statement, then seeds 1000 calibration events
  over 90 days and asserts `perf_counter` < 2.0 s. The statement bound is genuinely one
  `conn.execute` (`views/timeline.py:325`), so no N+1 is possible.
- **The calibration rail carries ids only.** The SQL projects `stage`/`reason_code` as `NULL` for
  calibration rows (`views/timeline.py:242-244`) and the template branches on `is_calibration`
  before rendering any text (`templates/_timeline_c.html:47-63`) — verified in the rendered page
  by `test_tc033_timeline.py:149`.

### N9-4 · NIT · `statement_count` is a literal presented as a measurement

`uniorchestra/views/timeline.py:205,358`, `templates/_timeline_c.html:3` — the payload and the
`data-statement-count` attribute always say `1` regardless of what ran. The *test* measures
correctly, so the bound is real; the surfaced number is not evidence. **Fix:** drop the field, or
populate it from a per-request trace counter.

### N9-5 · NIT · `request_changes` accepts an empty reason

`uniorchestra/app.py:769-805` — `reason.strip()` is written as `""` with no minimum, unlike
`override_approve` (50) and `handoff` (non-empty). A job can be sent back to coding with a blank
explanation. **Fix:** reuse `MIN_OVERRIDE_REASON` (or a named `MIN_ACTION_REASON`), refusing with
`reason_too_short` and `error_field="reason"`.

---

## 6. TC-034 — source adapter

### Verified correct

- **No provider import reaches the core.** Grep over `uniorchestra/` finds exactly one:
  `__main__.py:161` (`from . import gitlab_write`, inside the `job hello-world` command handler,
  not a decision module). `events.py`, `decisions.py`, `why.py`, `views/*`, `team_patch/*`,
  `team_review/*` and `ledger/*` import nothing from `sources`.
- **The guard test is real and self-tested.** `tests/test_sources_guard.py` reads the **shipped**
  modules (not the tests) and plants a synthetic provider name in a `tmp_path` file to prove the
  detector fires (`test_guard_detects_a_provider_name`).
- **Parity is row-for-row, including the `why` text.** `test_sources_parity.py` drives the same
  logical chain through `GitLabSource.normalise_webhook` and `GitHubSource.normalise_webhook`,
  ingests both, then asserts `_rows(gitlab) == _rows(github)` over `(stage, reason_code,
  inputs-JSON)` and `why.format_text(...) == why.format_text(...)` with the age clock frozen. The
  normalisers are not allowed to drop a field the other one keeps, because the comparison is the
  full `inputs` mapping, not a projection of it.

*Scope note (unverified):* the guard covers the four modules the docstring names. `views/reviews.py`
and `team_review/*` are also "core" and are not scanned; I read them and found no provider names,
but the guard would not catch a future one there. Not a finding — just do not over-read the
green tick.

---

## 7. TC-035 — hermetic suite

### M9-7 · MAJOR · the only test that proves the roster hash moves is permanently deselected — in every CI step

`pytest.ini:4`, `tests/test_tc028_llm.py:182-185`, `.github/workflows/ci.yml:33-36` — **wrong:**
`addopts = -m "not live"` applies to **every** invocation the workflow makes, including the step
called "Full suite", so the live-marked test is not skipped — it is *deselected*, and `-rs` never
prints a reason for a deselected test:

```
$ python -m pytest -q -rs tests/test_tc028_llm.py
8 passed, 1 deselected

$ python -m pytest -q -rs -m live tests/test_tc028_llm.py
SKIPPED [1] tests\test_tc028_llm.py:185: DEEPSEEK_API_KEY is not set; live provider review skipped
1 skipped, 8 deselected
```

The skip reason only appears if you override `addopts` by hand, which CI never does.

**Why it matters more than it looks:** that test is not live. It uses `httpx.MockTransport`
(`test_tc028_llm.py:187-195`) and asserts `body["temperature"] <= 0.1` — it needs a key *present*
but no network. It is the only place that (a) asserts the outbound temperature, and (b) asserts
`roster_hash` changes after a role edit through the full `run_review` path. Both of those
assertions are dead in CI, so TC-028's temperature guarantee has **no executing test** and TC-039's
hash guarantee has only the `models`-level test (`test_tc028_models.py:99-123`, a model-id swap,
not a provider swap).

**Exact fix:** unmark it. It is hermetic by construction — replace the key precondition with
`_key(monkeypatch)` (which the test already calls on the next line) and delete `@pytest.mark.live`;
then assert the key is only used via a mock transport. If a genuine live test is still wanted, keep
the marker but add a CI step `DEEPSEEK_API_KEY=dummy python -m pytest -q -m live` — with a mock
transport that is safe and costs nothing.

### N9-3 · NIT · `_on_review_skipped` is dead code and has no exit edge

`uniorchestra/team_patch/engine.py:768-777` — no shipped caller sends `record("review_skipped")`
(the executor writes the `GIT` row itself at `hello_world.py:752-761`). If one were wired, the
handler calls `_decide` and leaves the engine in `REVIEWING`, which is a `WORKING_STATES` member
(`states.py:71`) with `busy=True` and only three exits (approve / request_changes / escalated).
The job would sit busy forever. **Fix:** either delete the handler and the `review_skipped`
reason code, or add `REVIEWING → INTEGRATING.AWAITING_CI` (`review_skipped`, `review_skipped`
guard that requires a recorded reason) so the event has a destination.

### N8-2 carried (still open)

`r8 §7 N8-2` — the CI steps pass if a test *skips*. TC-035 did not fix this, and it now matters
twice: a fail-on-skip gate would have made M9-7 visible as "1 skipped" instead of invisible as
"1 deselected". **Fix:** `python -m pytest -q -p no:cacheprovider --strict-markers -W error
--maxfail=1` plus an explicit `-rs` assertion, or `pytest -q --no-header` with
`PYTEST_ADDOPTS="-m not live --deselect-none"` and a `grep -c "^SKIPPED"` check bounded to the
known Postgres count.

---

## 8. Nits (all reproduced by reading the code; none blocks)

| Id | Where | What | Fix |
|---|---|---|---|
| N9-1 | `review_stage.py:365-370`, `reviewer.py:509-514` | The rules pass runs **twice**, and a *clean* pass records nothing: `RuleDecision()` has an empty `rules_decided`, `review_done` then carries `rules_decided: []`, indistinguishable from "rules never ran". Reproduced: `rules_decided on outcome: []`, `review_done rules_decided: [None, [], None]`. | Evaluate once, in `review_stage`, and pass the `RuleDecision` into `run_review`; add `{"kind": "pass", "pattern": "none"}` (or a `rules_passed: true` flag) so the audit shows the pass ran. |
| N9-2 | `review_stage.py:473-477` | Only `approve` (or an explicit override) is sampled. `ledger_sample` supports `true_positive/false_positive/true_negative`, and `false_positive` is unreachable for a model-produced block, so calibration can never measure a block that was wrong. | Sample on the bucket alone (`if should_sample(job_id)`), for every aggregate; the ledger already keys by verdict id. |
| N9-6 | `review_stage.py:275-276` | `_sample_verdict` returns `(True, "")` when the sample already exists, so `sampled=True` with an empty `sample_id` — a caller cannot tell a fresh sample from a re-run. | Return `(True, existing.sample_id)`. |
| N9-7 | `review_stage.py:492` | `model_calls=len(verdict.reports)` — a report exists for every role including timeouts and errors (they become `parse_error` reports), so a fully timed-out review reports 4 "model calls" when zero completed. | Sum `1` per report whose findings have no `parse_error` rule, or carry the counter from `ParallelResult`. |
| N9-8 | `arbiter.py:176-186`, `engine.py:706-718` | `approve_count >= 3 and not high_request_changes` → approve, and `reasons = () if decision == "approve"` (line 186) drops the dissenting reviewer's finding. A 3/4 approval enters `why` with `blocking_reasons: []`. | Add `dissent: [{reviewer, verdict, severity}]` to the `review_done` inputs when `0 < approve_count < len(rows)`. |
| N9-9 | `token_admin.py:27` | `WRITE_SCOPES = ("api",)` is the whole project API (delete repo, change settings), not just MR writes. GitLab has no narrower scope that can open an MR, so this is a documented constraint rather than a bug — but the module docstring reads as if the credential were minimally scoped. | Say it plainly in the docstring and the `write_token_minted` decision row (both already record `scopes`), and keep `access_level=30` (Developer) so protected branches stay unreachable. |

---

## 9. Carry-forward from earlier rounds — status only, not re-reviewed

| Id | Where | Status at `9eecd18` |
|---|---|---|
| N8-2 | CI steps pass on skip | **Open, now load-bearing** — see §7. |
| N8-1 | `gitlab_write.py` `/api/v4` prefix | **Closed** — the request is now built from `parsed.path[len("/api/v4"):]` (`gitlab_write.py:220`) and the host check runs after `build_request` (`:231-237`); `..` cannot escape a segment-built path. |
| N8-3 | `gitlab_write.py` host key normalisation | **Unverified this round** — out of the card's list; `_configured_host()` not re-read. |
| N7-2 | `gitlab_write.py:227-236` `ensure_branch` `ref` | **Open** — still defaults to `"main"`; untouched by this range. |
| M-N5 | `orca/server.py` `_load_state` | Open, untouched. |
| M-N7 | `db.py:94-140` | Open, untouched. |
| M-N8 | `decisions.py:50-51` | Open, untouched. |
| M-N9 | `orca/queue.py` | Open, untouched. |
| M-N10 | `acceptance-matrix.md`, `gap-register.md` | **Open and worse** — this range adds nine TCs (028–036, 039) and the matrix has no rows for any of them; the AC mapping lives in `docs/dev-notes-TC-036.md` only. |
| M-N11 | `app.py:46-56` | Open — settings/opt-in routes are CSRF-guarded but reachable over plain HTTP. |

---

## 10. Limits — what I did not do

- **No live provider, no GitLab, no network.** Every review call went through a stub client; the
  GitLab writer was exercised through `tests/conftest.gitlab_transport` only. `haryatimoktar/hello-world`
  was not touched.
- **Postgres paths are read, not run.** `UNIORCHESTRA_PG_DSN` is unset on this node, so the 24
  skips include every Postgres parameter of the reliability tests. M9-5's fix (DB-side clock,
  `FOR UPDATE`) and M9-4's fix both need a Postgres reproduction before QA passes them.
- **I did not plant a negative-control test for the hermetic step** — this repo is read-only for
  [CR]. M9-7 is proven from the *existing* run (`1 deselected`), which is stronger evidence than a
  planted test would be, but the CI-step-does-not-fail-on-skip claim (N8-2) remains inferred.
- **I did not reproduce the TC-032 budget view or the TC-031 fold rendering by hand.** Those
  tests (37 of them) exercise the routes through a logged-in `TestClient`; I read the assertions
  and the routes rather than driving the UI.
- **I did not re-review `8479f17`** (docs only) nor the parts of the range that `r8` already
  cleared at `72d997a`.

---

## 11. Verdict

```
[CR] CHANGES REQUESTED - 1 blocker / 9 major / 9 nits - sha 9eecd18f614b986cd747836bd3c8a4b47492e6b2
Reviewed 72d997a..9eecd18 (the card's a4f6b83 base is the TC-035 commit; see §0).
```

**For [Dev]** — fix in this order:

1. **B9-1** price the review from token usage and make the gate fail closed (M9-8 in the same
   change, because a budget that cannot be injected cannot be tested).
2. **M9-1** escalate instead of advancing when `persisted is False`.
3. **M9-2** make skipping review a privileged, gated decision.
4. **M9-4 / M9-5** claim-then-deliver for the SLA sweep; DB-side clock plus a fence for locks.
5. **M9-3** endpoint identity for `provider_count`.
6. **M9-9** one review attempt per `(job, patch)`.
7. **M9-6** wire the projections or stop calling the hash "delivered".
8. **M9-7** unmark the mock-transport test; it is hermetic.

**For [QA]** — do **not** grade `9eecd18` as a release candidate. When the fixes land, re-derive
B9-1 (charge per review, not per payload), M9-2 (payload `review:false` must be refused), M9-3
(two names, one `base_url`) and M9-4 (two sweeps, one webhook) yourself — those four are the
cheapest killers and all four have a one-screen reproduction. M9-5 needs Postgres to be
meaningful.

**For [Leader]** — the range is sound in architecture: the state machine, the honest-degradation
paths, replay purity, the adapter guard and the parity test are all genuinely good work. The
defects cluster in one place — *the seam where the pipeline meets the money and the second
credential* — which is exactly where the card said a defect is not cosmetic. The nine TCs still
have no `acceptance-matrix` rows (M-N10); that bookkeeping gap has now been open for four rounds.

I fixed nothing in this range. Every change above is [Dev]'s file edit, not a review-time patch.

```
[CR] CHANGES REQUESTED - 1 blocker / 9 major / 9 nits - sha 9eecd18f614b986cd747836bd3c8a4b47492e6b2
```
