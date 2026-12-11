# TC-029 · P5 batch A1 — dispatch and delivery reliability (9 ACs)

- slug: uniorchestra, id: TC-029, owner [Dev]
- raised [Leader] 2026-12-11 under P5 "everything", batch A1
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only; Postgres at
  `postgresql://postgres@127.0.0.1:55432/uniorchestra`

## Rows this card must make true (quote them in the dev note, one line each)

| AC | Requirement |
|---|---|
| `AC-P1-03` | Idempotency: a retry inside the same `coder` round produces no new diff. |
| `AC-P1-04` | Budget isolation: a `coder` over its allocation cannot take `planner` budget. |
| `AC-P1-08` | Rebase lock: two jobs cannot rebase the same branch at once. |
| `AC-P1-16` | Replay safety: `audit` replay rebuilds internal state without re-running agents. |
| `AC-P1-18` | Autopilot observable: an autopilot job uses the same bus and emits `team_internal`. |
| `AC-P2-03` | CI idempotent: a duplicate `ci.finished` produces no duplicate `TestReport`. |
| `AC-P2-13` | Escalation SLA: 4 h without response after `ESCALATED` → on-call alert. |
| `AC-P2-14` | Poison job: two consecutive `ESCALATED` → DLQ. |
| `AC-P2-15` | Replay safety: `audit` replay rebuilds the `ReviewVerdict` without re-running reviewers. |

## Design constraints (do not invent a second mechanism)

1. **Locks** — reuse the existing Postgres store: a `locks` table with `(scope, key, owner, acquired_at,
   expires_at)` and `INSERT ... ON CONFLICT DO NOTHING` for acquire, `FOR UPDATE` + expiry for steal. Two
   lock scopes: `ship:rebase` and `repo:<project>:mr:<n>`. A lock that cannot be acquired is a typed
   refusal (`LockBusy`), not a retry storm. Locks expire; a crashed holder must not wedge the branch.
2. **Idempotency** — key `(job_id, round)` for coder writes and `(job_id, ci_event_id)` for reports;
   the second attempt returns the first artifact with a `reused` decision, never a new hash.
3. **Budget** — per-role allocations on the job (`planner`, `coder`, `review`, `integrate`), decremented
   only by the role that owns them; a transfer requires an explicit `budget_realloc` decision
   (AC-P5-11 depends on this existing). Exhaustion is a typed refusal naming the role.
4. **Escalation SLA** — a scheduled sweep (`poll --sla`, also called by the dispatch tick) marks
   `ESCALATED` rows older than 4 h as `SLA_EXCEEDED` and emits one alert decision per verdict (not per
   sweep). Delivery target comes from `alert.webhook`; unset = record only, never crash.
5. **DLQ** — a job whose `escalations >= 2` moves to `dead_letter` with the two verdict ids attached.
6. **Replay** — `audit replay --correlation X` rebuilds job state and verdicts purely from `decisions`,
   and **refuses** (typed error) if a decision implies an agent call would be needed; it must never call a
   model or GitLab. Prove it with a transport counter at zero.

## Tests

- `tests/test_locks.py`: 10 concurrent acquires on one key -> exactly 1 winner; expiry lets a second
  acquire; a released lock is re-acquirable.
- `tests/test_idempotency.py`: same `(job_id, round)` twice -> one artifact, `reused` decision, identical
  hash; same `ci.finished` twice -> one `TestReport`.
- `tests/test_budget.py`: over-allocation refuses and names the role; realloc moves budget only with a
  decision row; the receiver cannot exceed its own ceiling.
- `tests/test_escalation.py`: 4 h boundary (3:59 no alert, 4:01 one alert, second sweep no duplicate);
  two escalations -> DLQ with both verdict ids.
- `tests/test_replay.py`: rebuild matches live state; zero model/GitLab calls.

## Acceptance

AC1 all nine rows demonstrably true with a named test each. AC2 no new dependency. AC3 suite green
(481+). AC4 dev note maps row -> test name -> pasted output. AC5 Postgres path exercised (not only SQLite).
