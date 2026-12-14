# UniOrchestra — development specification

```
Title:               UniOrchestra — development specification (initial)
Project:             UniOrchestra (slug: uniorchestra)
Document type:       development spec (how to build, test, and change the code)
Version:             1.0 — draft
Date:                2026-12-11
Owner:               [Leader]   (approval: The Architect)
Baseline / Change ID: BL-001 (frozen corpus 2026-12-10)
Status:              Draft — Pending Approval
Code of record:      andrewunijaya-ship-it/uniorchestra @ main = 897c68d
Companions:          technical-spec/uniorchestra-technical-spec-v1.md (what exists)
                     01-spec/uniorchestra-spec.en.md (what is required)
```

This document is for someone who will **write code here**. It gives the rules that are not negotiable, the
interfaces that must not drift, the procedures for changing schema or states, and the evidence standard a
change must meet before it counts. Where a rule exists because something already went wrong, the failure is
named — a rule whose reason has been forgotten is the next rule to be broken.

---

## 1. Ground rules

| # | Rule | Why it exists |
|---|---|---|
| R1 | **`main` only. No branches, no PRs.** CI on push is the remote gate. | D7 / ADR-003. A branch model with one developer per card produced overlapping commits and stale review bases. |
| R2 | **The suite must pass with no provider key set.** | A gate that only passes when a secret is exported is not a gate; CI has no key. |
| R3 | **Every state change writes a decision row.** | "Why is this MR in this state" is the product. A transition without a decision is invisible to the only feature that matters. |
| R4 | **No credential is ever printed, logged, or committed.** `token_set` / `glpat-****abcd` only. | One leaked PAT in a log is a full write-path compromise. |
| R5 | **One writer per tree.** Check for a running agent before you start. | Two agents in one tree produce interleaved commits that neither reviewed. |
| R6 | **Never advance a state on an unpersisted artifact.** | `REVIEWING.APPROVED` behind a failed write is a state asserting evidence that does not exist. |
| R7 | **Guards run before HTTP calls, and the test counts calls.** | A guard after the call has already leaked the request. |
| R8 | **A claim, not a read, decides who acts.** | Two workers that both read "nothing exists" both act. |
| R9 | **If you fix an ordering or identity defect, fix its mirror in the same card.** | Every fix in this project created the inverse defect within one review round (see §18). |

---

## 2. Environment

### 2.1 Toolchain

```
Python      3.12 (CI: 3.12.16)
Deps        requirements.txt (FastAPI, uvicorn, psycopg[binary], cryptography, httpx, jinja2)
Tests       pytest; pytest.ini sets markers = live and addopts = -m "not live"
DB          SQLite by default; Postgres 17 via UNIORCHESTRA_PG_DSN
```

### 2.2 First run

```bash
git clone https://github.com/andrewunijaya-ship-it/uniorchestra && cd uniorchestra
python -m venv .venv && ./.venv/Scripts/pip install -r requirements.txt
./.venv/Scripts/python -m pytest -q          # hermetic: expect 758 passed, 28 skipped
python -m uniorchestra token show            # operator token, host-only
python -m uniorchestra serve                 # 127.0.0.1:8011
```

### 2.3 Environment variables

| Name | Required | Meaning |
|---|---|---|
| `UNIORCHESTRA_SECRET_KEY` | on first boot | Fernet key for `enc:v1:` values; otherwise `data/.secret.key` is created |
| `UNIORCHESTRA_PG_DSN` | no | enables Postgres; **set-but-unreachable must fail loudly, never skip** |
| `DEEPSEEK_API_KEY` | only for `-m live` | real provider calls; the hermetic suite must never need it |

### 2.4 Local Postgres

```bash
pwsh -File C:\Users\Admin\tools\pgportable\start-pg.ps1        # start (idempotent)
pwsh -File C:\Users\Admin\tools\pgportable\start-pg.ps1 -Status
pwsh -File C:\Users\Admin\tools\pgportable\start-pg.ps1 -Stop
```

Two host traps that are **not** to be "cleaned up": `pg_ctl start` dies with `0xC0000142` (start
`postgres.exe` directly; keep `pg_ctl` for `stop -m fast` only), and any MSYS/mingw entry on `PATH` kills
`postgres.exe` the same way. Both stdio streams must be redirected or the launching shell blocks forever on
an inherited pipe. Full detail: `docs/postgres-service.md`.

---

## 3. Layout and import direction

```
uniorchestra/
  orca/         registry, queue, leases, router, server, contract     control plane
  team_patch/   engine, states, artifacts, review_stage               the nine-step pipeline
  team_review/  contract, reviewer, arbiter, independence, prompts…   the review panel
  ledger/       store, records, metrics, queries, sampling, actions   calibration
  reliability/  store, locks, escalation, budget, idempotency, replay
  views/        fold, reviews, budget, calibration, timeline          Level 0–3 presentation
  sources/      base, gitlab, github                                  read adapters
  recon/        invariants, classify, alerts, report
  jobs/         hello_world and job kinds
  db, app, __main__, secrets, settings_store, auth, decisions, events, poller, llm, models, …
tests/          test_<area>.py + test_tc<NNN>_*.py (one file per card where the card is a surface)
```

**Import direction is a rule, not a preference:**

```
jobs/ → team_patch/ → team_review/ → reliability/ → db.py
                   ↘ ledger/  ↘ views/
```

- `team_review/**` and `reliability/**` must contain **no import of `team_patch`**. Verify with
  `grep -rn team_patch uniorchestra/team_review uniorchestra/reliability` → must be empty.
- `tests/test_import_graph.py` imports every top-level module **in a subprocess**. An in-process test
  inherits `conftest.py`'s import order and will pass on a tree where `python -c "import …"` fails. That is
  exactly how 645 green tests coexisted with a circular import.

---

## 4. Code standards

1. **Type hints on public functions**, `from __future__ import annotations`, `Protocol` for dependencies
   (`LeaseStore` is the model: in-memory and SQLite implementations behind one protocol).
2. **Docstrings cite the corpus** where the code implements a requirement — `"""…(Part I §6)."""`. A reader
   must be able to go from code to clause without guessing.
3. **Errors are typed.** Subclass `ReliabilityError` for expected operational failure
   (`LockBusy`, `StaleFence`, `BudgetExhausted`, `ReplayRequiresAgent`, …). Never raise bare `Exception` for
   a condition the caller is expected to handle.
4. **Data over control flow for tables.** The state machine is a `TRANSITIONS` table, the reason vocabulary
   is a code, the aggregate rule is an ordered function. A table can be tested exhaustively; a chain of
   `if`s cannot.
5. **No silent fallbacks that change meaning.** A missing rate refuses; a missing `usage` falls back to the
   recorded estimate and says `priced_from="estimate"`; a missing roster role is `veto_role_absent` /
   `missing_roster_roles()`, never "assume approve".
6. **Determinism in tests, injection at the seam.** `run_review_stage(..., client=..., transport=...)` exists
   so a test can assert zero model calls. Production never passes them.
7. **No `print` in library code.** The CLI prints; modules return.

---

## 5. Core interfaces

These are the seams other code and tests depend on. Changing a signature requires a card and a CR.

### 5.1 Leases (`orca/leases.py`)

```python
class LeaseStore(Protocol):        # implemented by InMemoryLeaseStore and SqliteLeaseStore
    ...                            # acquire / renew / release / expire / get

class LeaseStatus(str, Enum):      # ACTIVE / EXPIRED / RELEASED
```

Postgres path uses `FOR UPDATE SKIP LOCKED`. Invariant: at most one active lease per job. Proof standard:
N concurrent claimers over N/2 jobs → exactly N/2 winners (20 → 10 is the recorded probe).

### 5.2 Pipeline engine (`team_patch/engine.py`)

```python
class TeamPatchEngine:
    artifact(name) -> Any             # validated artifact or raise
    file_exists(path) -> bool
    can_take_task() -> bool
    snapshot() -> dict                # serialisable state for the decision log
    history() -> list[(State, State)]
    record(event, **data) -> dict|None

class IllegalTransition(Exception)    # transition not in TRANSITIONS
class GuardFailed(Exception)          # guard refused; caller decides escalate/fail
```

`TRANSITIONS` mirrors corpus §6 row-for-row as data; `FAILURE_TRANSITIONS` holds the two §8 rollbacks. **Do
not add a state that is not in §6** — if the corpus lacks it, the corpus is wrong and a CR changes the corpus
first.

### 5.3 Review stage (`team_patch/review_stage.py`)

```python
def run_review_stage(
    engine, *, conn=None, store=None, ledger_conn=None, roster=None,
    transport=None, client=None, job_budget=None, review_cost=0.0,
    labels=(), text="", tenant_id=..., max_workers=4,
    review_timeout=60.0, review_window=..., override=False, auto_advance=True,
) -> ReviewOutcome

def build_context_bundle(...) -> Mapping   # the projection each role receives
def context_digest(bundle) -> str          # hash of what was sent
def missing_roster_roles(roster) -> list[str]
def should_sample(job_id) -> bool          # 5 % blind-review sampler
def escalated_verdict(...) -> ReviewVerdict
```

Preconditions: `engine.state == REVIEWING` (created by the `pr` event with `review_enabled=True`), otherwise
`ValueError`. The stage owns claim → budget reserve → rules-first → parallel reviewers → arbiter → persist →
advance-or-escalate.

### 5.4 Reliability store (`reliability/store.py`)

```python
class ReliabilityStore:
    append_decision(...)                        # the ONLY way a decision is written
    list_for_correlation(correlation_id)
    acquire_lock / release_lock / get_lock / check_fence
    record_coder_artifact / record_ci_report / get_artifact / list_artifacts
    claim_review(job_id, patch_hash, *, attempt_id=None, at=None, stale_after=...)
    release_review_claim(...)  /  get_review_attempt(...)
    record_verdict(...)                         # returns persisted: bool
    get_verdict / list_verdicts / snapshot
```

`claim_review` docstring states the contract: *the first `INSERT … ON CONFLICT DO NOTHING RETURNING` wins; a
crashed worker's claim may be re-claimed exactly once after `stale_after`; the winner of that conditional
update reports `stale`.* Two `ReliabilityStore` instances over the same DB is the only correct way to test it.

### 5.5 Aggregation (`team_review/arbiter.py`)

```python
def aggregate(reports, *, approve_threshold=3, block_on_any=True,
              block_high_severity=True) -> ConflictMatrix
```

Rule order is load-bearing and documented in the docstring: an exact approve/block split escalates **even
though** the first rule turns any block into `block` (the 2/2 case); high-severity `request_changes` counts as
a block when `block_high_severity`. `ConflictMatrix` rows carry reviewer, verdict, severity, effective verdict
and blocking reasons — the 2.G view reads these, so do not re-derive them there.

### 5.6 CLI (`__main__.py`)

```
serve · why · sync · poll · job · token show|rotate · providers list|add|rm ·
roles show|set · policy show|validate · seed · audit · report monthly · export decisions · recon
```

A new verb means: parser entry, a `tests/test_cli_*` case, and a line in `technical-spec` §10.1.

---

## 6. Schema changes

The schema lives in `db.py` (SQLite) and is mirrored in `stores/postgres.py`. **Both backends, or it is not
done.**

1. Add the DDL to `db.py` **and** the Postgres path in `stores/postgres.py`. Types differ
   (`INTEGER PRIMARY KEY AUTOINCREMENT` vs `BIGSERIAL`); keep column names identical.
2. If the table holds operational truth (leases, claims, verdicts), add a concurrency test on Postgres, and a
   `must-not-skip` CI step that asserts a non-zero test count. A skipped PG test is a green light over an
   empty road.
3. Index the columns your queries filter on (`review_attempts(claimed_at)`, `decisions(seq)` UNIQUE) — the
   timeline probe reads 1 000 samples in 0.09 s only because the path is indexed.
4. Never add a column that duplicates an existing one "for convenience"; verdicts store a JSON `payload`,
   and a column-shaped query returns `None` — which reads as a defect that is not there. Read the schema
   before calling a field missing.

---

## 7. Decision-log discipline

```python
store.append_decision(
    correlation_id=..., stage="REVIEWING", reason_code="review_done",
    inputs={...},            # what the decision saw — not a summary of it
)
```

- `seq` is monotonic and unique; `hash = H(prev_hash ‖ seq ‖ stage ‖ reason_code ‖ inputs ‖ at)`.
- **`inputs` must be sufficient to re-derive the decision.** "why" is rendered from this row, so a vague
  `inputs` produces a confident-sounding answer with no evidence.
- Reason codes are **snake_case, verb-ish, stable**: `pr_opened`, `review_done`, `review_reused`,
  `review_in_progress`, `review_budget_exhausted`, `review_disable_not_allowed`, `verdict_not_recorded`,
  `review_escalated`, `budget_realloc`, `budget_exceeded`, `sla_exceeded`, `sla_delivery_failed`,
  `lease_expired`, `stale_input`, `unknown_project`, `webhook_rejected`, `stage_failed`, `security_budget`,
  `roster_changed`, `token_rotated`, `write_token_minted`. Appendix A lists the current set with meanings.
- Never rewrite a decision. A correction is a new row that cites the old one.

---

## 8. State machine rules

1. **States come from the corpus** (§4/§6). `RECEIVED … SUCCEEDED | HANDOFF | FAILED`, plus the review
   sub-states added by TC-036 whose existence is itself a decision (`REVIEWING.APPROVED` etc.).
2. **Transitions are data.** Add a row to `TRANSITIONS`; add a test that the row fires and that the inverse is
   `IllegalTransition`.
3. **Guards before effects.** The guard belongs to the transition, not to the caller. `GuardFailed` means the
   state did not change — never catch it and advance anyway.
4. **Advance only on a persisted artifact** (R6). `record_verdict(...).persisted is False` → escalate
   `verdict_not_recorded`. The same rule applies to any transition that follows a write.
5. **AWAITING_CI parks.** Nothing polls pipeline status; a job waits for a pushed CI event. Do not invent a
   poller inside the engine.

---

## 9. The review pipeline — implementation notes

Order of operations in `run_review_stage`, and why each step sits where it does:

```
1  claim_review(job_id, patch_hash)      → loser returns review_in_progress, ZERO model calls
2  budget reserve                        → refusal is review_budget_exhausted BEFORE any call, reservation released
3  rules-first checks                    → deterministic findings before spending money
4  build_context_bundle per role         → projection, not whole context; digest recorded
5  parallel reviewer calls (max_workers) → temperature policy: security reviewer 0.0
6  aggregate()                           → threshold + severity + conflict matrix
7  record_verdict(...)                   → persisted flag is the gate for step 8
8  advance / escalate                    → never on unpersisted
9  settle budget; sample if should_sample(job_id)  → verdict + roster_hash into the ledger
```

Non-obvious requirements:

- **Pricing** comes from `usage.prompt_tokens`/`completion_tokens` × roster rates. A payload-supplied
  `review_cost` is a pre-flight **estimate** only; when a provider omits `usage`, charge the estimate and set
  `priced_from="estimate"`; when neither exists, refuse. `float(payload.get("review_cost", 0.0))` as the
  charge made reviews free and the budget gate unreachable.
- **Independence** counts equivalence classes of providers: two records are the same provider if they share a
  credential **or** a normalised endpoint (case, trailing slash, default port). `strict` needs ≥ 2 classes.
  With one provider the verdict carries the sentence *"single provider: provider-level correlation not
  excluded"* — that sentence is a feature, not a TODO.
- **Idempotency** is the claim (step 1), not a `get_verdict(...) is None` check.
- **Projection** means a reviewer sees the diff and its own role's artifacts: not another reviewer's verdict,
  not `issue_body` for the coder role. The prompt hash covers what was sent, so a verdict is reproducible.
- **Only the operator may disable review.** A job payload with `review=false` → `review_disable_not_allowed`
  + escalate. The CLI flag is the privileged path and records `review_skipped` with a reason.

---

## 10. Errors and escalation

| Condition | Type | Decision | Effect |
|---|---|---|---|
| lock held | `LockBusy` | — | caller retries or reports busy |
| write after steal | `StaleFence` | — | refused; the new owner proceeds |
| budget below cost | `BudgetExhausted` | `review_budget_exhausted` | refused before any call |
| verdict write failed | — | `verdict_not_recorded` | escalate, never APPROVED |
| roster missing a role | — | `missing_roster_roles` | escalate, never "assume approve" |
| review crashed | — | `review_stage_error` | escalate with the traceback id |
| provider/auth failure | `LLMConfigError` | `stage_failed` | job fails; do not retry blindly |
| replay needs an agent | `ReplayRequiresAgent` | — | caller supplies one |

Rule: **escalation is not failure.** A job that cannot decide should stop in a state a human can inspect, not
retry until it costs money.

---

## 11. Testing requirements

### 11.1 Two layers

| Layer | Command | Must run |
|---|---|---|
| Hermetic | `python -m pytest -q` (no key, `-m "not live"` implied) | CI, every push |
| Live | `python -m pytest -q -m live` | locally, with a key, deliberately |

A test that needs a key goes behind `@pytest.mark.live`. A test that needs Postgres reads
`UNIORCHESTRA_PG_DSN`; if the variable is **set but unreachable it must fail**, not skip.

### 11.2 Evidence standard for a card

A card is done when its claims are **reproduced in output**, not asserted in prose:

- concurrency → N claimers, separated connections, count the winners and quote `[1, 0]`-style results;
- refusal → the transport's call counter must be **0**, plus the typed reason;
- secrets → `grep -a glpat- data/*.db` returns nothing **and** the token still authenticates;
- export → JSONL line count == `SELECT count(*) FROM decisions`;
- performance → assert status **and** payload size before timing (a 404 renders in 0.03 s and reads as a
  great result).

### 11.3 Test hygiene learnt the hard way

- Run probes in a **worktree pinned to the sha** (`git worktree add ../uo-verify <sha>`); a probe against a
  tree an agent is still editing measures mixed code.
- `test_import_graph.py` must spawn a **subprocess** per module; in-process it inherits `conftest.py` and
  passes on a broken tree.
- A skipped test inside "three clean runs" is not clean — cover platform skips with a POSIX CI job.
- Fixtures must respect domain rules: the security reviewer's temperature is 0.0, so a fixture at 0.1 builds
  a probe that tests nothing.

---

## 12. CI

`.github/workflows/ci.yml` runs: install → **hermetic suite with the key explicitly unset** → Postgres service
(`postgres:17`) → per-area `must-not-skip` steps with non-zero count assertions (Postgres store, reliability on
both backends, review isolation/parallel, decision views, TC endpoint identity, TC-047 sameness, POSIX symlink
refusal).

Reading CI correctly:

- `gh run list --limit 3` per commit; a local green shell proves only that your shell had a key.
- Quote the log line for a must-not-skip step when claiming it ran ("1 passed" is the evidence).
- A red CI on docs-only commits still blocks the "green at this sha" claim; say which sha is green.

---

## 13. Delivery workflow

```
card (00-brief/TC-0NN-*.md)  →  dispatch to Dev  →  verify myself  →  CR round  →  gate  →  status
```

**Card template** (every card has these, or CR will bounce it):

1. slug, id, owner, raised-by line with the date and the evidence (a review id, a probe, an owner answer);
2. the failure as it actually manifests — quote the line, the count, the sha;
3. required behaviour, numbered, each testable;
4. the mirrored case (§9: inverse ordering, inverse identity);
5. tests to add, including the negative case;
6. acceptance criteria, each an executable check;
7. a note when the change departs from the corpus, with the reversal path.

**Dispatch**: one agent at a time; the card is the contract, so quote the requirements in the prompt instead
of paraphrasing them; wait for the `main ->` push line, then verify with `git log --oneline -1`.

**Verify before CR**: run the suite yourself, run the probes yourself, read the persisted rows yourself. The
dev note is a claim, not evidence.

**Stopping mid-card** (owner says stop, or the card is wrong): kill the agent, `git checkout -- .`, delete any
new untracked test file, re-run the suite, commit only your own verified file(s), and state which card was
reverted and that its requirement is still open. A committed half-card is worse than a missing one.

---

## 14. Extension recipes

**Add a job kind**: `jobs/<name>.py` implementing the same entry contract as `hello_world`; register it;
add `tests/test_jobs_<name>.py`; enable the project only via `project_write_optin`. A demo job must produce a
**reviewable** change (a marker comment is correctly rejected, so it can never show the APPROVED path).

**Add a source adapter**: implement `sources/base.py`; return the same decision sequence shape as
`sources/gitlab.py`; add a parity test that asserts **identical** decisions and identical
`why.format_text()` output against the existing adapter. Parity is the acceptance test, not a nice-to-have.

**Add a review role**: update the roster schema and `missing_roster_roles`; write the prompt in
`team_review/prompts.py` with its scoring rubric; add the projection rule in `build_context_bundle`; extend
`aggregate` only through the matrix (do not special-case the role in the report loop); add a
`policy_context_missing`-style finding when the role's inputs are absent, so an uninformed verdict cannot look
confident.

**Add a view (Level 0–3)**: `views/<name>.py` consumes decisions/verdicts and returns renderable rows; never
recompute an aggregate the arbiter already decided. Add a test that the deepest level contains the decision
`seq` values it claims.

**Add a reason code**: snake_case, documented in Appendix A, emitted with `inputs` sufficient to re-derive it,
and covered by a test that the code appears exactly once per event.

---

## 15. Performance and limits

| Path | Budget | Measured |
|---|---|---|
| Timeline render, 1 000 samples | < 1 s | 0.09 s (1.48 MB payload) |
| Decision append | O(1) | index on `seq`, hash chain in Python |
| Review stage | bounded by `max_workers=4`, `review_timeout=60 s` | 4 parallel calls |
| Recon sweep | bounded by fingerprint table | idempotent per fingerprint |

Rules: no per-row N+1 query in a view; batch by correlation id; index before you optimise; measure in a
worktree at the sha you intend to publish.

---

## 16. Security requirements in code

1. Secrets only through `secrets.py` / `settings_store` as `enc:v1:` values; read tokens and write tokens are
   separate, and the writer is project-scoped.
2. No token in a log, a decision `inputs`, a verdict payload, an exception message, or a CLI `--help`.
3. Every write path checks: project opt-in row **and** host-scoped project resolution; refuse absolute URLs,
   protocol-relative URLs and traversal with **0 extra HTTP calls**.
4. Cookie `Secure` and HSTS only under TLS; never advertise transport security that is not there.
5. A key digest, if stored at all, never travels in a roster or payload — use a random `provider_id`.
6. `data/.secret.key` + `data/uniorchestra.db` together are a credential compromise; treat backups accordingly.

---

## 17. Definition of Done (per card)

- [ ] Behaviour implemented at the seam named in the card, not beside it.
- [ ] Tests: positive, negative (refusal with 0 calls), and the mirrored case.
- [ ] Hermetic suite green with **no** key; `-m live` only where genuinely needed.
- [ ] Postgres path exercised when the change touches leases/claims/verdicts.
- [ ] Decision rows emitted with sufficient `inputs`; reason codes in Appendix A.
- [ ] No secret, no `print`, no state invented outside the corpus table.
- [ ] Probes run in a worktree at the commit you are claiming, output pasted.
- [ ] CI green at that sha (quoted run id).
- [ ] CR round over `<last-signed>..HEAD` — verdict recorded with counts.
- [ ] `00-brief/phase-status.md` updated; status dual-written.

QA is **suspended until UAT (D17)**. Phases 3–5 are "CR-gated, QA deferred to UAT" — never "signed".

---

## 18. Known debt and traps (do not "simplify" these)

| Trap | What happens if you clean it up |
|---|---|
| `pg_ctl start` vs direct `postgres.exe` | `0xC0000142`; the cluster silently fails to start |
| PATH scrubbing in `start-pg.ps1` | same failure, from an inherited MSYS PATH |
| Both stdio streams redirected | the launcher hangs on an inherited pipe and looks like a failure |
| `conftest.py` import order | hides circular imports; only a subprocess test finds them |
| Secret scanner skipping identifiers | without it, authors redact test names and the scanner stops being evidence |
| Claim-then-deliver with retry | record-then-deliver silently drops alerts |
| Endpoint **OR** credential sameness | counting endpoints alone re-admits a mirror; counting keys alone admits two keys on one deployment |
| `priced_from="estimate"` | charging the payload's number makes reviews free |
| Veto roles absent (G1) | policy dissent is outvoted 3–1; do not document it as decided |

---

## Appendix A — reason codes

| Code | Emitted when | Key inputs |
|---|---|---|
| `pr_opened` | MR created by the integrating step | mr iid, branch, patch hash |
| `review_done` | verdict recorded and state advanced | aggregate, roster_hash, cost |
| `review_reused` | same `(job, patch)` already had a verdict | verdict id, attempt id |
| `review_in_progress` | another worker holds the claim | attempt id, claimed_at |
| `review_budget_exhausted` | reserve refused before any call | required, remaining, model_calls=0 |
| `review_disable_not_allowed` | payload tried `review=false` | payload key, job id |
| `verdict_not_recorded` | persist failed; escalated instead of advancing | error class, verdict id |
| `review_escalated` | aggregate escalate / high severity | blocking reasons |
| `review_stage_error` | unexpected exception in the stage | error class |
| `budget_exceeded` / `budget_realloc` | allocation exhausted / moved | amounts, owner |
| `sla_exceeded` | verdict older than SLA, claimed once | age, verdict id |
| `sla_delivery_failed` | delivery raised; claim cleared for retry | attempt count |
| `lease_expired` | lease lapsed without renewal | job id, owner |
| `stale_input` | repo moved under a committing job | expected/actual sha |
| `stage_failed` | step failed with a typed error | step, error |
| `webhook_rejected` | unauthenticated/garbage webhook | reason |
| `unknown_project` | event for an unregistered project | project path/id |
| `token_rotated` / `write_token_minted` | credential lifecycle | which token (never the value) |
| `roster_changed` | roster differs from the one that produced a verdict | old/new roster_hash |

## Appendix B — settings keys

`gitlab.host`, `gitlab.token`, `gitlab.write_token`, `tls.cert`, `tls.key`, `model.providers.*`,
`model.roles.*`, `review.approve_threshold`, `review.block_on_any`, `review.block_high_severity`,
`review.sample_rate`, `escalation.sla_hours`, `escalation.webhook`. Sensitive values are `enc:v1:`.

## Appendix C — corpus → code

| Corpus | Code |
|---|---|
| Part I §4/§5/§6/§9 | `team_patch/{states,artifacts,engine}.py`, `config.py` |
| Part II §14–§21 | `review_stage.py`, `team_review/approval.py`, `gitlab_write.py` |
| Part III §25–§34 | `team_review/{prompts,arbiter}.py`, `views/reviews.py` |
| Part IV §36–§46 | `ledger/*`, `views/{fold,calibration}.py` |
| Part V §48–§56 | `ledger/queries.py`, `views/budget.py` |
| Part VI §59–§70 | `recon/*`, `views/timeline.py` |
| `gitlab.md` | `sources/*`, `gitlab_write.py`, `projects.py` |

---

## Change table

| Version | Date | Change | Code sha | By |
|---|---|---|---|---|
| 1.0 draft | 2026-12-11 | initial development specification: rules, interfaces, schema/state/decision procedures, review pipeline internals, testing and CI standards, delivery workflow, recipes, debt list | `897c68d` | [Leader] |

**Pending Approval** — a draft of how to build here, for The Architect.
