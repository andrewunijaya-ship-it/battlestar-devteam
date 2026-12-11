# CR round 10 — TC-040 … TC-045, the r9 fix batch

**Card:** TC-044 · **Role:** [CR] · **Date:** 2026-12-11 · **Backend:** hermes
**Reviewed sha:** `73287037d08c8950031ac4a0b9d7116eac79831b` (`main`, clean tree, CI green — run 48739525727)
**Range:** `9eecd18..HEAD` — **five** commits, not the four the card names:

```
7328703 TC-045: stop secret scanner flagging code identifiers      <-- in range, not in the card
2b7ac56 TC-043: break review_stage/serialization import cycle
317296d TC-042: count distinct endpoints, not API-key fingerprints
6fbc82d TC-041: endpoint identity, one SLA delivery, fences and projected prompts
abab094 TC-040: price reviews from tokens and persist before advancing
```

`9eecd18` is r9's reviewed sha — verified with `git log --oneline 9eecd18..HEAD` before starting.
40 files, +3078 / −300. TC-045 is in the range and loosens a guard test, so I reviewed it.

**Repo:** `C:\Users\Admin\work\uniorchestra` (read-only for this role; nothing edited, nothing pushed).

Baseline I reproduced before judging anything:

```
$ ./.venv/Scripts/python.exe -m pytest -q
744 passed, 27 skipped, 1 deselected, 1 warning in 101.92s

CI (ubuntu, Postgres service) at 7328703 — gh run 48739525727, conclusion success
  Hermetic suite (no provider key) : 777 passed, 1 deselected
  Full suite                       : 777 passed, 1 deselected
  Roster hash movement proof       : 1 passed
```

The 27 local skips are `UNIORCHESTRA_PG_DSN` (24) plus the POSIX-only tests; CI supplies Postgres.

Every finding is **reproduced** (script + output quoted) or labelled **unverified**. Reproductions
ran against the product tree with a stub client — no network, no provider key, no GitLab.

---

## 0. Verdict on the ten carded items

| # | Item | Result |
|---|---|---|
| 1 | B9-1 money from `usage`, gate fires below it | **closed** — `0.028416` for 4×(1234 in, 567 out) at 0.003/0.006, payload `review_cost` ignored; budget `0.01` ⇒ `review_budget_exhausted`. Two new money defects: M10-1, M10-3 |
| 2 | M9-1 persistence failure escalates | **closed** — `verdict_not_recorded`, never `APPROVED` |
| 3 | M9-2 payload `review=false` refused | **closed** — `review_disable_not_allowed` + escalate; only the operator flag skips |
| 4 | M9-9 one verdict per `(job, patch)` | **closed sequentially** (0 extra calls, 0 extra charge); **open under concurrency** — M10-2 |
| 5 | M9-3 / TC-042 identity | **closed** — two names/one endpoint ⇒ 1, strict refuses, note names it; two keys ⇒ 1; two endpoints ⇒ strict ok; normaliser proven |
| 6 | M9-4 one alert | **closed** — 1 delivery, 1 decision, `UPDATE … RETURNING` claim; delivery-failure path lost the alert — M10-4 |
| 7 | M9-5 fences | **closed at the primitive** — DB-clock expiry, monotonic fence, `StaleFence`; no product write path consults it — N10-3 |
| 8 | M9-6 projections in the prompt | **closed** — prompt block hashes to `report.context_hash` exactly; policy role short-fed — M10-6 |
| 9 | M9-7 hash proof executes | **closed by CI log** — step ran, `1 passed`, not deselected |
| 10 | TC-043 import graph | **closed** — 80/80 fresh imports; grep empty; the shipped test **fails 12/80 on `6fbc82d`** |

---

## 1. B9-1 (was the blocker) — money, reproduced

`uniorchestra/team_review/reviewer.py:106-119,405,420,745-751`, `uniorchestra/team_patch/review_stage.py:690-702`

`Reviewer.report` now prices its own usage (`token_cost`), `run_review` sums the four reports and
charges that sum. The payload number is no longer the charge. Reproduction with my own numbers
(rates `0.003/0.006`, usage `1234/567`, payload `review_cost=0.005`, allocation 10.0):

```
=== A1: charge derived from usage; payload review_cost ignored ===
  model calls      : 4
  expected charge  : 0.028416  (4 x 0.007104)
  budget consumed  : 0.028416
  verdict.review_cost     : 0.028415999999999997
  outcome charged         : 0.028415999999999997
  delta vs expected       : 0.00e+00
  engine state            : State.REVIEWING_APPROVED
```

to the last bit of the float; the payload's `0.005` appears nowhere. A budget below the real charge
makes the refusal fire and the job never reaches `APPROVED`:

```
=== A2: budget below the real charge -> review_budget_exhausted ===
  model calls      : 4
  outcome reason   : review_budget_exhausted
  engine state     : State.REVIEWING_ESCALATED
  consumed after   : 0.0
  verdict rows     : 0
  state is APPROVED? False
```

An unpriced roster with a zero estimate refuses **before** any call (`LLMConfigError`, 0 calls), and
one missing direction (`usd_per_1k_out`) is treated as unpriced, so a half-configured price fails
closed. **B9-1 is closed.** Two residues of the same seam are M10-1 and M10-3 below.

---

## 2. M9-1 — persistence, reproduced

`uniorchestra/team_patch/review_stage.py:263-272,327-390,570-580,600-610,670-680`

`_persist` now swallows the write failure and returns `False`, and every caller converts `False`
into `REVIEWING.ESCALATED / verdict_not_recorded` before the state edge:

```
=== A4: store=None (persistence impossible) ===
  outcome reason   : verdict_not_recorded
  persisted        : False
  engine state     : State.REVIEWING_ESCALATED
  [memory conn] reason=verdict_not_recorded persisted=False state=State.REVIEWING_ESCALATED

=== A5: record_verdict raises (disk on fire) ===
  outcome reason   : verdict_not_recorded
  engine state     : State.REVIEWING_ESCALATED
```

Both shapes (unresolvable store, raising store) escalate; neither reaches `REVIEWING.APPROVED`.
**Closed.**

---

## 3. M9-2 — the disable is privileged, reproduced

`uniorchestra/jobs/hello_world.py:73-135,441-460,773-795`

```
=== B1: payload-level review=false (untrusted producer) ===
    calls=0 status=done state=REVIEWING.ESCALATED
    decisions=[..., ('REVIEWING', 'review_disable_not_allowed'), ('REVIEWING.ESCALATED', 'review_escalated')]

=== B2: top-level review=false without operator authority ===
    calls=0 status=done state=REVIEWING.ESCALATED
    decisions=[..., ('REVIEWING', 'review_disable_not_allowed'), ('REVIEWING.ESCALATED', 'review_escalated')]

=== B3: operator/CLI path review=false (review_operator) ===
    calls=0 status=done state=INTEGRATING.AWAITING_CI
    decisions=[..., ('GIT', 'review_skipped')]
```

A nested `payload.review=false` and a bare top-level `review=false` are now *refusals* that enter
REVIEWING and escalate there, not silent skips; only the operator authority produces
`GIT/review_skipped` (with `actor`). **Closed.** The authority is still a field in the job mapping
(`_operator_review_disable`, `hello_world.py:110-124`). It is not forgeable today only because
`__main__.py:201` is the executor's single caller; when a dispatcher starts passing a
producer-built job mapping to the executor, `review_operator: true` becomes forgeable and the
privilege must move to a key the dispatcher strips (the r9 M9-2 fix named that).

---

## 4. M9-9 — one attempt, and the concurrency hole under it

Sequential re-run, **separate store instance** (a second process), same `(job_id, patch_hash)`:

```
=== A6 ===
  run1: calls=4 consumed=0.028416 agg=approve
  run2: calls=0 consumed=0.000000 agg=approve reused=True reason=review_reused
  verdict rows     : 1
  same verdict id  : True
```

One verdict row, zero extra model calls at the transport boundary, zero extra charge, a
`review_reused` decision row (`engine.py:701-714`), and the state machine still advances on the
stored verdict. Sequentially **closed**.

### M10-2 · MAJOR · the idempotency guard is a read, not a claim: two workers double-charge

`uniorchestra/team_patch/review_stage.py:327-352,529-556` — **wrong:** `_recorded_verdict` does
`store.list_verdicts(job_id=…)` and the caller decides on that read. Nothing reserves
`(job_id, patch_hash)`, so two workers (an at-least-once queue redelivering the same job, or two
hosts) both read "no verdict" and both run the four calls; the idempotent `record_verdict` then
collapses the *row*, not the *spend*. **Reproduced** with both workers' reads aligned on a barrier
and separate connections/ledgers:

```
  A: {'calls': 4, 'reason': 'approve', 'reused': False, 'charged': 0.024}
  B: {'calls': 4, 'reason': 'approve', 'reused': False, 'charged': 0.024}
  total model calls: 8
  total charged    : 0.048000
  verdict rows     : 1
```

**Why it matters:** this is the identical defect class the same commit fixes for the SLA sweep
(M9-4) two files away — there the answer was a claim. On the money path the answer is still a
read. Doubling the spend on one verdict is exactly what M9-9 asked to prevent.

**Exact fix:** claim before spending. In `review_stage`, before `_recorded_verdict`, take the
existing reliability idempotency key — `INSERT INTO reliability_artifact (key, …) VALUES
('review:{job_id}:{patch_hash}', …) ON CONFLICT DO NOTHING RETURNING key`. Only the winner runs
`run_review`; a loser returns `review_in_progress` (a `review_escalated` row with
`reason="review_in_progress"`) instead of calling the models. Keep `_recorded_verdict` as the
fast path for a **completed** attempt; the claim is what makes it single-shot.

---

## 5. M9-3 / TC-042 — identity, reproduced

`uniorchestra/models.py:157-184,215-260,461-472,617-640`

```
normalise: 'https://API.DeepSeek.com/v1/' -> 'https://api.deepseek.com/v1'
           'https://api.deepseek.com:443/v1' -> 'https://api.deepseek.com/v1'   equal=True

C1 two names, one endpoint (case + slash), strict:
    provider_count = 1   ok=False
    errors = ['strict independence is impossible with one provider',
              "'a' and 'b' both point at https://api.deepseek.com/v1; one provider', ...]
C2 two keys on one endpoint (K_A / K_B), strict:
    provider_count = 1   ok=False   (same note)
C3 two real endpoints (deepseek / moonshot), strict:
    provider_count = 2   ok=True    errors = []
C8 three names, two endpoints, strict:
    provider_count = 2   ok=False   errors = ["'a' and 'b' both point at …; one provider"]
```

Every carded case holds, and the collision sentence names the endpoint, not the label. The
normaliser also collapses scheme case, a trailing slash and a default port, so
`roster_hash` is stable across equivalent spellings (`hash equal: True`). **Closed.**

### M10-5 · MAJOR · one credential on two endpoints still counts as two providers

`uniorchestra/models.py:215-222` (`_provider_identity` is the endpoint alone), `236-260`
(`_provider_collisions` groups by endpoint only; the fingerprint is demoted to metadata) —
**wrong:** TC-042 removed the fingerprint from the *count* (correct for "two keys, one endpoint")
and thereby also removed it from the *collision* test. Two provider names with **different
endpoints but the same key** are now two independent providers and `strict` accepts them:

```
C6 shared api_key_env="SAME", endpoints api.deepseek.com/v1 + proxy.example.com/v1:
    provider_count = 2   ok=True   errors = []   note = ''
C7 same literal api_key on both:
    provider_count = 2   ok=True   errors = []
```

**Why:** a shared credential means one upstream account answers both "providers" — the exact
correlation the independence record exists to exclude. The fix for M9-3 was applied on one axis and
the mirror case is now open.

**Exact fix:** identity is the *component*, not the endpoint. Group referenced providers by
normalised endpoint **and** by non-empty key fingerprint, take the connected components of that
two-relation graph, and use `len(components)` for `provider_count`; a component with more than one
name is a collision with the existing sentence (name the endpoint when they share one, otherwise
the shared credential's `api_key_env`). Both carded cases keep working: two keys/one endpoint = one
component; two endpoints/one key = one component; and a genuine pair = two.

---

## 6. M9-4 — one alert, reproduced

`uniorchestra/reliability/store.py:816-900`. Claim first, deliver second:

```python
with self._transaction() as conn:
    claimed = conn.execute(
        "UPDATE reliability_verdict SET state='SLA_EXCEEDED', sla_alerted_at=?, updated_at=?
         WHERE verdict_id=? AND state='ESCALATED' AND sla_alerted_at IS NULL
         RETURNING verdict_id", …).fetchone()
    if claimed is None:
        continue
delivered = False
if target: …                    # only the winner reaches the webhook
```

Two sweeps, **separate `ReliabilityStore` instances** (own connections), both blocked on a barrier
inside the notifier:

```
=== D1 ===
  notifier deliveries : 1 ['verdict-sla']
  sweep A: checked=1 alerted=1 ids=['verdict-sla']
  sweep B: checked=0 alerted=0 ids=[]
  verdict row state   : [{'state': 'SLA_EXCEEDED', 'sla_alerted_at': '2026-12-11T12:00:00+00:00'}]
  sla_exceeded rows   : 1
```

One delivery, one decision, one state. The mechanism is the claim (`RETURNING verdict_id`), not a
re-read — the loser's `continue` happens before any delivery. **Closed.**

### M10-4 · MAJOR · the claim precedes delivery, so a failed alert is silently dropped

`uniorchestra/reliability/store.py:853-870` then `871-886` — **wrong:** `sla_alerted_at` is set by
the claim, and a delivery failure is recorded only as `alert.delivered = false` inside the decision
row. Nothing re-arms, so the page is lost forever:

```
=== D2 ===
  delivery attempts   : 1
  second sweep retried? delivery attempts=1 alerted=0 checked=0
  row state after failure: [{'state': 'SLA_EXCEEDED', 'sla_alerted_at': '2026-12-11T12:00:00+00:00'}]
```

**Why:** for a paging webhook, at-most-once with no retry converts a transient 500 into a missed
SLA breach. r9 asked for one *decision*; this made it one *attempt*, and there is no consumer of the
`delivered` flag anywhere (grep: it is written, never read).

**Exact fix:** keep the claim as the mutual-exclusion lock and add the outcome column.
`ALTER TABLE reliability_verdict ADD COLUMN alert_delivered INTEGER NOT NULL DEFAULT 0` (both
backends). After the failed attempt, in the same transaction that appends the decision, run
`UPDATE … SET sla_alerted_at = NULL, state = 'ESCALATED' WHERE verdict_id = ? AND alert_delivered = 0
AND alert_attempts < 3` with an `alert_attempts` counter — at-least-once for alerts, still one
*concurrent* attempt, and a bounded number of retries so a dead hook cannot spin.

---

## 7. M9-5 — fences, reproduced

`uniorchestra/orca/leases.py:610-700,713-800`, `uniorchestra/stores/postgres.py:1061-1210`,
`uniorchestra/db.py:266-270,421-432`, `uniorchestra/reliability/errors.py:53-79`

Expiry is decided in SQL (`strftime(...,'now')` / `now()`) and the steal increments `fence`:

```
=== E1: a fast clock cannot steal a live lock (the r9 reproduction) ===
  A fence=1 expires=2026-12-11T12:05:00+00:00
  LockBusy (correct): lock_busy: ship:rebase/branch-x held by 'holder-A' until 2026-12-11T12:05:00+00:00
  row owner after     : holder-A

=== E2: after a real expiry-steal the old owner's write is refused ===
  A fence=1
  B fence=2 owner=holder-B
  A check_fence        -> StaleFence: … carried fence 1 but the row is at 2 (holder 'holder-B')
  A release(fence)     -> StaleFence: … carried fence 1 but the row is at 2
  A release(no fence)  -> LockNotOwned: … is held by 'holder-B', not 'holder-A'
  B check_fence        -> True
  B release(fence)     -> True

=== E3: three-way steal ===
  fences: 1 -> 2 -> 3
  stale l1 refused   : stale_fence: mr:x/head carried fence 1 but the row is at 3
```

The r9 reproduction (a 6-minute-fast second process stealing a live 5-minute lock) now raises
`LockBusy`: `at=` only stamps the row, the comparison is the database clock. The old holder's write
is refused with a typed `StaleFence`, the new owner's succeeds, fences are monotonic. The
`db.py` retrofit adds the column to an existing database (verified: an old `locks` table without
`fence` gains it, existing rows default to 0). **Closed at the primitive** — N10-3 records that
nothing in the product takes a lock.

*Postgres is read, not run* — `UNIORCHESTRA_PG_DSN` is unset on this node. The claim shape
(`UPDATE … WHERE expires_at::timestamptz <= now() RETURNING fence`) is the SQLite one; QA must run it.

---

## 8. M9-6 — the projection is the prompt, reproduced

`uniorchestra/team_review/context.py:352-395`, `uniorchestra/team_review/reviewer.py:158-232,
314-330,636-650`, `uniorchestra/team_patch/review_stage.py:495-514`

Captured the four prompts through the real stage with a stub client:

```
--- correctness prompt
   has 'Projected context': True
   contains 'add an example'          (intent.problem_statement)
   contains 'src/example.py'          (plan / patch)
--- security prompt (789 chars)
   contains 'add an example'
   contains 'sast'                    (only the SAST section of lint_report)
--- architecture prompt
   contains 'docs_patch', 'intent', 'patch', 'plan'
```

and the hash covers exactly what was sent:

```
  correctness    report.context_hash=331d61808080e73d sha256(prompt block)=331d61808080e73d match=True
  security       report.context_hash=b536f4d540e6df1c sha256(prompt block)=b536f4d540e6df1c match=True
  architecture   report.context_hash=ff7ffd90ca7e3aae sha256(prompt block)=ff7ffd90ca7e3aae match=True
  policy         report.context_hash=43079d536100b1aa sha256(prompt block)=43079d536100b1aa match=True
  verdict.context_hash = f9189017ff491b20   recomputed aggregate = f9189017ff491b20   equal=True
```

Withheld material cannot enter: poisoning the artifact map with `issue_body`, `correctness_report`
and `reports` leaves every prompt clean (`leaked_issue=False leaked_sibling=False` for all four
reviewers and for the coder projection, whose keys are exactly the four `CoderContext` fields). The
hash moves when a *delivered* field changes and stays put when an *undelivered* key is added:

```
  delivered field changed  -> hash moved = True
  undelivered key added    -> hash moved = False
  issue_body added         -> hash moved = False
```

**Closed** — with one shortfall on the policy role:

### M10-6 · MAJOR · the policy reviewer is still short-fed: its whitelist artifacts are never supplied

`uniorchestra/team_patch/review_stage.py:495-514` — **wrong:** `projection_artifacts` is built from
ten fixed artifact names plus `plan_target_files`. `WHITELISTS["policy"]` is
`("intent", "pr_checklist", "plan_target_files", "repo_config")`, but no `pr_checklist` and no
`repo_config` key is ever put in the map, although the `pr` artifact carries `checklist`. Delivered
keys per role, measured:

```
  correctness    delivered keys=['intent', 'patch', 'plan', 'test_report']
  security       delivered keys=['intent', 'lint_report', 'patch']
  architecture   delivered keys=['docs_patch', 'intent', 'patch', 'plan']
  policy         delivered keys=['intent', 'plan_target_files']      <-- checklist missing
```

**Why:** the policy reviewer's whole job is the PR checklist; it now reviews on the intent alone.
`review_stage.py:513` adds `plan_target_files` from the plan but not the checklist from the PR,
which is the same one-line shape.

**Exact fix:** after the artifact loop,
`pr_artifact = artifact("pr"); if pr_artifact is not None:
projection_artifacts["pr_checklist"] = list(getattr(pr_artifact, "checklist", []) or [])`, and add
`repo_config` only if a real artifact exists for it (do not invent one). Add an assertion to
`tests/test_tc041_identity_concurrency.py:320` that the *stage-built* map fills every whitelist key
for every role, not just the hand-made `ARTIFACTS` fixture.

---

## 9. M9-7 — the hash proof executes (from the CI log, not the marker)

`.github/workflows/ci.yml:120-126`, `tests/test_tc028_llm.py:184-228`, `pytest.ini:4`

The test is no longer `@pytest.mark.live`, and `addopts = -m "not live"` no longer deselects it. CI
log of the green run at this sha (`gh run view 48739525727 --log`):

```
Roster hash movement proof (hermetic, no key)
  unset DEEPSEEK_API_KEY
  python -m pytest -q -rs tests/test_tc028_llm.py::test_review_path_roster_hash_moves_hermetically
  .                                                                        [100%]
  1 passed, 1 warning in 0.06s
```

and the step is fail-closed by construction: a deselected node id exits `5` (verified:
`pytest -m live <that id>` → `raw exit=5`), so the step cannot go green on a deselection. In the
same run the hermetic suite reports `777 passed, 1 deselected` — the one remaining live-marked test,
which is the intended one. **Closed.**

---

## 10. TC-043 — the import graph, reproduced three ways

1. **Every module imports in a fresh interpreter** (my own loop, not their test):

```
modules: 80  failures: 0
$ pytest -q tests/test_import_graph.py  ->  80 passed
```

2. **No back-edge:** `grep -rn team_patch uniorchestra/team_review uniorchestra/reliability` → empty
   (exit 1). The only `team_patch` importers are `jobs/hello_world.py` and `team_patch/` itself.

3. **The new test would have caught the original failure.** Exporting `6fbc82d` to a clean tree
   (`git archive 6fbc82d | tar -x`) and running the *shipped* test file against it:

```
$ python -c "import uniorchestra.reliability.serialization"     # at 6fbc82d
ImportError: cannot import name 'verdict_from_dict' from partially initialized module
  'uniorchestra.reliability.serialization' (most likely due to a circular import)

$ python -m pytest -q tests/test_import_graph.py                # at 6fbc82d, test file copied in
12 failed, 68 passed
```

Twelve failures, including `reliability.store`, `reliability.serialization`,
`reliability.replay`, `views.reviews`, `views.timeline`. The subprocess design is what makes this
real — an in-process import inherits whatever `conftest.py` already resolved. **Closed.**

*Process note for [Leader]:* `2b7ac56` (TC-043) landed on `main` with a **red** CI run
(`48738339700` — `test_docs_and_readme_have_no_secret_like_strings`, not the import test), and
`7328703` (TC-045) fixed it. Two commits on the protected branch while it was red is a rules
question, not a code one; see §11 N10-1 for what the scanner change weakened.

---

## 11. Open findings — new this round

Index, because four of them sit in the section where they were reproduced: **M10-2** (concurrent
double-charge) §4, **M10-4** (lost SLA alert) §6, **M10-5** (shared credential) §5, **M10-6**
(policy projection) §8. Below: **M10-1**, **M10-3**, **M10-7**, then the nits.

### M10-1 · MAJOR · a successful response without a `usage` block is priced at zero and the estimate is ignored

`uniorchestra/team_review/reviewer.py:106-119,402-421,744-751` — **wrong:** `_token_cost` returns
`0.0` when `usage` is absent (or when the provider answers without token counts), the report's
`token_cost` is 0, and `charge_total = report_cost if priced else (report_cost or review_cost)`
takes the *priced* branch, so the caller's non-zero estimate is discarded as well. Four successful
calls, an `approve` verdict, `0.0` charged:

```
=== H1: response without a usage block ===
  calls=4 aggregate=approve state=State.REVIEWING_APPROVED
  consumed=0.0  outcome.cost=0.0 charged=0.0
  verdict.review_cost=0.0
  payload estimate 0.25 was IGNORED because priced=True: charged 0.0
```

**Why:** B9-1's failure mode ("the money path can be free") survives through the usage door instead
of the payload door. DeepSeek returns usage on every completion, so the shipped provider is safe;
any gateway/proxy that omits it makes every review free and `review_budget_exhausted` unreachable
again, silently.

**Exact fix:** distinguish "no call happened" from "a call happened and reported nothing". In
`run_review`, after `reports` is built: for each report with `prompt_tokens == 0` that is **not** a
`parse_error`/timeout report (`_has_parse_error(report)` is false and the report has a real
`reviewer_model`), either charge the pre-flight estimate or raise
`llm.LLMConfigError("provider returned no usage; cannot price reviews")` before `_charge_review_allocation`.
Timeouts and parse errors keep costing 0 — that is correct.

### M10-3 · MAJOR · the budget refusal happens after payment and discards the amount

`uniorchestra/team_patch/review_stage.py:619-633`, `uniorchestra/team_review/reviewer.py:745-751`,
`uniorchestra/reliability/budget.py:118-127` — **wrong:** the pre-flight gate still compares the
*caller's* estimate (`float(review_cost) > remaining`) and the caller's estimate defaults to 0.0, so
any non-empty budget passes the gate; the real charge is then computed after the calls and
`JobBudget.charge` raises `BudgetExhausted`, which `review_stage` turns into the escalation. The
amount that was actually spent is neither charged nor recorded — `consumed` stays 0 — and because no
verdict row is written, a re-run of the same job spends again:

```
=== A2 ===  calls=4  reason=review_budget_exhausted  consumed after=0.0  verdict rows=0
=== A7: exhausted-budget re-run ===
  attempt 1: calls=4 reason=review_budget_exhausted consumed=0.0
  attempt 2: calls=4 reason=review_budget_exhausted consumed=0.0
  verdict rows     : 0
```

`tests/test_tc040_review_cost.py:248` asserts `budget.consumed["review"] == pytest.approx(0.0)` —
the test locks the loss in.

**Why:** the allocation is an accounting control, and it now under-reports. A job can overshoot its
allocation by an arbitrary factor (the docstring's "fail closed" is a post-payment refusal), the
spend is invisible in the budget, and a retry loop spends without bound — which the M10-2 claim fixes
for concurrent runs only.

**Exact fix:** (a) make the pre-flight estimate evidence-based — price it from the four reviewers'
median `prompt_tokens` from prior reports, or a configured `review.estimate_usd`, and refuse when
`estimate + consumed > allocation`; (b) on `BudgetExhausted`, still record what was spent:
`charge("review", remaining)` and append `review_overspend` with `{requested, remaining, spent}` so
the decision log carries the true number, then escalate. Change
`tests/test_tc040_review_cost.py:248` to assert the recorded overspend rather than a zero.

### M10-7 · MAJOR · `sha256(api_key)` is persisted in the roster settings and travels in `load_roster()`

`uniorchestra/models.py:187-212,307,322,406-424` — **wrong:** TC-041's `_provider_fingerprint` puts
`api_key_fingerprint = sha256(key)` on every normalised provider record, and `save_roster` persists
the normalised roster verbatim, so the settings table now holds a key-derived value:

```
persisted roster json contains fingerprint : True
load_roster carries fingerprint           : True
after re-save, persisted fingerprint       : True
provider view exposes fingerprint          : True value_len=64
```

**Why:** r9's verified-correct list included "the roster JSON excludes it"
(`tests/test_tc028_models.py:121-149` asserts the *key* is absent, and still passes) — the letter
holds, the intent does not: a stable hash of the credential now lives in plaintext next to the
config, is returned by every `load_roster()`, and appears in `brain_view()`'s render context. It is
not reversible and is not rendered on the settings page today, so exploitability is low; but
TC-042 removed the last reason to carry it (identity is the endpoint), leaving a persisted
credential-equivalent with no consumer except a note.

**Exact fix:** stop carrying it. Delete the `api_key_fingerprint` write at `models.py:421-424` and
the field from `_provider_view`, and compute the fingerprint on demand inside `_provider_collisions`
(`_api_key_fingerprint(provider_api_key(conn, name))`) only when the note wants rotation metadata —
or drop it entirely and leave `fingerprint: ""`. If it must stay, add the assertion the current test
is missing: `sha256(key) not in json.dumps(roster)`.

### N10-1 · NIT · the CI "must be non-zero" steps cannot fail, and the "must not skip" step passes on a skip

`.github/workflows/ci.yml:30-40,44-52,120-140` — every count step is
`pytest --collect-only -q <files> | tail -n 1 | sed …`; the pipeline's exit status is `sed`'s, so the
step goes green while printing a zero:

```
$ python -m pytest --collect-only -q tests/does_not_exist.py | tail -n 1 | sed 's/^/count: /'
ERROR: file or directory not found: tests/does_not_exist.py
count: no tests collected in 0.00s
pipeline exit=0
```

and the step named "POSIX symlink refusal test executes (must not skip)" exits 0 on a skip:

```
$ python -m pytest -q tests/test_report_and_export.py::test_out_symlink_to_db_is_refused
1 skipped, 1 warning in 0.82s
raw exit=0
```

This is N8-2 carried, still open. **Fix:** in the count steps use
`test "$(python -m pytest --collect-only -q <files> | tail -n 1 | cut -d' ' -f1)" -gt 0` (or
`set -o pipefail` plus `grep -q " [1-9][0-9]* tests collected"`), and for the symlink step assert
`-rs` output: `! python -m pytest -q -rs <id> | grep -q "^SKIPPED"`.

### N10-2 · NIT · `docs/dev-notes-TC-041.md` documents the identity TC-042 deleted

`docs/dev-notes-TC-041.md:9,27-32` still says "provider identity = normalised endpoint + API-key
fingerprint" and "A provider is `(normalise_base_url(base_url), sha256(api_key))`". `models.py:215-222`
is the endpoint alone and `_provider_collisions` explicitly drops the fingerprint. The note also
contradicts its own next sentence ("`fast` and `pro` on the same URL are one provider"). **Fix:**
restate as "endpoint identity, fingerprint is rotation metadata only", and record TC-042's reason
(two keys, one endpoint) in the same paragraph.

### N10-3 · NIT · no product code takes a lock or checks a fence

`uniorchestra/reliability/locks.py`, `uniorchestra/orca/leases.py` — `acquire_lock` is called only by
`LockManager.acquire` and `reliability.acquire`, which nothing calls; `check_fence` has no caller
outside tests:

```
$ grep -rn "acquire_lock|acquire_merge_request|release_merge_request" --include=*.py uniorchestra/ \
    | grep -v "def |__init__"
reliability/locks.py:149  reliability/locks.py:243  reliability/store.py:263
```

So "the old owner's write is refused" is true of `Store.release_lock`/`check_fence`, and of no
product write. This was true before this range (r9 said "nothing carries a fence"), and the card
asked for the primitive — but nothing should read the green tick as end-to-end protection.
**Fix:** wire it where the MR is mutated (the `hello_world` review/merge path and `gitlab_write`),
or say "library primitive, no caller" in the dev note.

### N10-4 · NIT · two prompt branches are dead and the dev note overclaims them

`uniorchestra/team_review/reviewer.py:163-176`, `context.py:352-370` — `projection_for_role("coder")`
and `("arbiter")` plus the `_assemble_messages` branches for them have no production caller:
`run_review` only iterates `reviewers`, and the arbiter is a pure function (`build_verdict` →
`aggregate`, no model call — `arbiter.py` has no `chat`). `docs/dev-notes-TC-041.md:12,49-50` claims
"reviewer/coder/arbiter prompts are assembled from the projection". **Fix:** either delete the
branches or keep them as the documented seam and say they are unused; correct the note.

### N10-5 · NIT · the claim sets `SLA_EXCEEDED` before the decision row exists

`uniorchestra/reliability/store.py:853-866` — the claim commits `state='SLA_EXCEEDED'` and
`sla_alerted_at` in one transaction and the `sla_exceeded` decision is appended in a *second*
transaction (line 888). A crash in between leaves an `SLA_EXCEEDED` verdict with no decision row and
no delivery — an audit hole the same shape as M10-4. **Fix:** fold the decision append into the
claim transaction (it is `_append_on(conn, …)`, already available inside it).

### N10-6 · NIT · TC-045 lets a base64 secret through inside a fenced block

`tests/test_docs_no_secrets.py:142-146,196-198` — `BASE64.fullmatch(value)` is allowed whenever
`in_fence`, so a 40-character AWS secret access key pasted into a ```` ``` ```` block in a dev note
passes the guard (only `AKIA…` key ids, `sk-`, `glpat-`, `xox[baprs]-` and PEM headers are
hard-blocked). The exemption is what makes the guard usable on real docs, but the entropy case it
now ignores is the one a distracted copy-paste produces. **Fix:** keep the fence exemption only for
runs that are visibly placeholders (`EXAMPLE`, `x`-runs, `<...>`), or add `AWS_SECRET` detection for
`aws_secret_access_key\s*=\s*[A-Za-z0-9/+=]{40}`.

### N10-7 · NIT · a dangling provider name counts as its own endpoint

`uniorchestra/models.py:461-472` — `_provider_identity(providers.get(name, {}))` returns `""` for a
name that is not in `providers`, so `provider_count` is one too high:

```
C9 provider referenced but missing from providers map:
    provider_count = 2   ok=False
    errors = ["role reviewer_correctness references unknown provider 'ghost'",
              'duplicate model ids in model_pair: m']
```

Harmless today (the unknown-provider error already fails the write), but the count is a reported
number and it is wrong. **Fix:** skip names with no provider record when counting, and let the
separate `references unknown provider` error carry the defect.

---

## 12. Nits carried from r9 — none of the nine was addressed

`docs/dev-notes-TC-041.md:104` says "CR r9 §8 is not present in this repository or the card text".
The r9 review lives in the **devteam** repo, not the product repo:
`C:\Users\Admin\battlestar-devteam\projects\uniorchestra\04-cr\2026-12-11-code-review-r9.md` §8.
All nine are still open, verified by reading the current files (none of the nine touched code in this
range):

| Id | Where (unchanged) | Still true |
|---|---|---|
| N9-1 | `review_stage.py:556`, `reviewer.py:649` | `evaluate_rules` still runs twice per model-reviewed job; a clean pass still records `rules_decided: []` |
| N9-2 | `review_stage.py:681-685` | sampling still gated on `aggregate == "approve" or override` |
| N9-3 | `engine.py:784-793` | `_on_review_skipped` still has no exit edge and still has no caller |
| N9-4 | `views/timeline.py`, `_timeline_c.html` | `statement_count` is still the literal `1` |
| N9-5 | `app.py:769-805` | `request_changes` still accepts an empty reason |
| N9-6 | `review_stage.py:404-405` | `_sample_verdict` still returns `(True, "")` for an existing sample |
| N9-7 | `review_stage.py:671` | `model_calls = len(verdict.reports)` still counts timeout/parse-error reports |
| N9-8 | `arbiter.py:176-186` | a 3/4 approval still enters `why` with `blocking_reasons: []` and no dissent |
| N9-9 | `token_admin.py:27` | `WRITE_SCOPES = ("api",)` still reads as minimally scoped |

---

## 13. Carry-forward — r9 ids

| Id | Status at `7328703` |
|---|---|
| **B9-1** | **Closed** — charge = Σ(`prompt_tokens`×`usd_per_1k_in` + `completion_tokens`×`usd_per_1k_out`) per report, summed; payload `review_cost` is an estimate only; a zero-estimate unpriced roster refuses before any call. Residues: **M10-1** (no usage ⇒ free), **M10-3** (refusal after payment). |
| **M9-1** | **Closed** — `verdict_not_recorded` escalation on both a `None` store and a raising store. |
| **M9-2** | **Closed** — payload/top-level `review=false` ⇒ `review_disable_not_allowed` + escalate; operator flag ⇒ `GIT/review_skipped`. |
| **M9-3** | **Closed** — endpoint identity (TC-041 + TC-042); two names and two keys on one endpoint both count once, strict refuses, the note names the endpoint. Mirror case open: **M10-5**. |
| **M9-4** | **Closed** — claim-then-deliver, 1 delivery / 1 decision under two connections. Follow-on: **M10-4**, **N10-5**. |
| **M9-5** | **Closed** — DB-clock expiry and a monotonic fence; fast clock cannot steal, `StaleFence` refuses the old holder. Unwired: **N10-3**. |
| **M9-6** | **Closed** — prompts built from `projection_for_role`, `context_hash` = sha256 of the exact prompt block, undelivered keys excluded from the hash. Short-fed policy role: **M10-6**. |
| **M9-7** | **Closed** — hermetic test unmarked; CI step `Roster hash movement proof` ran, `1 passed`; deselection would exit 5. |
| **M9-8** | **Closed** — `{"review": 5}`, `{"allocations": {"review": 5}}` and the snapshot shape all coerce and run; `{"nope": "x"}` raises `ReviewBudgetConfigError`. |
| **M9-9** | **Closed sequentially** (1 row, 0 extra calls, 0 extra charge, `review_reused`); **open under concurrency** — **M10-2** (8 calls, 2× charge). |
| **N8-1** | Closed in r9, untouched, still closed. |
| **N8-2** | **Open** — restated as **N10-1** (count steps cannot fail; "must not skip" step passes on a skip). |
| **N8-3 / N7-2 / M-N5 / M-N7 / M-N8 / M-N9 / M-N11** | **Unverified this round** — outside the carded list and untouched by this range. |
| **M-N10** | **Open** — no `acceptance-matrix` rows for TC-040…TC-045 either; the mapping lives in `docs/dev-notes-TC-04x.md` only. Fifth round. |

---

## 14. Limits — what I did not do

- **No live provider, no network, no GitLab.** Every review call went through a stub client. The
  one CI log I read is GitHub's, for this sha.
- **Postgres is read, not run** (`UNIORCHESTRA_PG_DSN` unset): M9-4's claim and M9-5's fence on
  `stores/postgres.py` are reviewed as SQL, not executed. QA must run both.
- **I did not plant a negative control for `test_import_graph.py` inside the product tree** (read-only
  for [CR]); I ran the shipped test file against an exported `6fbc82d` tree instead, which is the
  same evidence without editing the repo.
- **I did not re-review the parts of the range r9 already cleared** (the TC-028 roster/key handling,
  the TC-030 isolation primitives, the TC-034 adapters) except where this range changed them.
- **I did not run the TC-045 scanner against a corpus of real secrets**; N10-6 is one crafted case,
  not a measurement of the guard's recall.

---

## 15. Verdict

```
[CR] CHANGES REQUESTED - 0 blocker / 7 major / 7 nits - sha 73287037d08c8950031ac4a0b9d7116eac79831b
Reviewed 9eecd18..7328703 (5 commits: TC-040, TC-041, TC-042, TC-043, TC-045 - the card names four).
All ten carded items verified by reproduction; B9-1, M9-1..M9-9 closed, TC-043 proven against 6fbc82d.
```

**For [Dev]** — in this order:

1. **M10-2** claim `(job_id, patch_hash)` before the calls (the money is double-spent on a redelivery).
2. **M10-1** refuse to price a successful call with no usage; stop letting `priced=True` zero the charge.
3. **M10-3** record the overspend instead of discarding it; price the pre-flight estimate from evidence.
4. **M10-4** re-arm a failed SLA alert with a bounded attempt counter.
5. **M10-5** identity = connected component over endpoint ∪ credential, not the endpoint alone.
6. **M10-6** put `pr.checklist` in the projection map (one line) and assert the stage-built map.
7. **M10-7** stop persisting `sha256(api_key)` in the roster settings.
8. Nits in the order listed; **N10-1** first, because a CI guard that cannot fail is what let this
   round's red `main` (2b7ac56) look acceptable.

**For [QA]** — the four cheapest killers to re-derive yourself when the fixes land, one screen each:

- charge = Σ(usage×rate) with a payload `review_cost` that disagrees (A1), and a response with no
  `usage` block (H1);
- two workers on the same `(job_id, patch_hash)` → count calls (M10-2);
- two sweeps, one webhook, plus a webhook that raises (D1/D2);
- two names on one endpoint **and** one key on two endpoints (C1/C6).
M9-5 needs Postgres to be meaningful.

**For [Leader]**

- The fix batch is honest work: nine of nine carded majors closed, each with a reproduction that
  matches the r9 text, and two of them (M9-5, M9-6) closed structurally rather than cosmetically.
- The defects that remain are all *the same seam* the r9 verdict named — the money and the second
  credential — and each is the mirror of a case the dev fixed: a claim for the sweep but a read for
  the review, endpoint identity but not credential identity, a delivery recorded but never retried,
  a projection wired but one role short. The pattern is a fix applied to the reported instance and
  not to the class.
- Process: `2b7ac56` landed on `main` red and was fixed by `7328703`; the CI guard that should have
  caught the class (N10-1) still cannot fail. Fifth round with no `acceptance-matrix` rows (M-N10).

I fixed nothing in this range. Every change above is [Dev]'s file edit, not a review-time patch.

```
[CR] CHANGES REQUESTED - 0 blocker / 7 major / 7 nits - sha 73287037d08c8950031ac4a0b9d7116eac79831b
```
