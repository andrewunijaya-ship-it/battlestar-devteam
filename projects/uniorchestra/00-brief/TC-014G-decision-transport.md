# TC-014G · Pipeline decisions must travel in the result, not through a shared DB file

- slug: uniorchestra
- id: TC-014G
- owner: [Dev] (opencode)
- status: returned by [Leader] 2026-12-10 — second return on TC-014 AC1
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Defect (measured)

After TC-014F, the same independent scenario still produces:

```
decisions: ['ORCA/job_queued', 'ORCA/job_routed', 'ORCA/lease_issued', 'ORCA/job_result']
why current_state: QUEUED | steps: 0
```

`why` is now honest (QUEUED, because no pipeline rows exist), so the fallback works. But the
pipeline rows are still absent, and the reason is worse than a missing call:

- `patch_executor(job, sink=sqlite_decision_sink(db_path, correlation_id))` requires the **agent**
  to open the **server's** SQLite file.
- That only works in one process on one machine. A team agent is, by design (spec §5A.3), a
  separate process on a separate OS with its own data plane. It has no access to the orca's DB,
  and giving it one would mean shipping a database file over the control plane.

## Required design

The control plane owns the decision log. The agent returns its decisions with its result.

1. `JobResult` gains `decisions: list[dict]` where each entry is
   `{"stage": str, "reason_code": str, "inputs": dict}` — produced by the engine in order.
2. `patch_executor(job)` (no sink argument required) collects `engine.decisions` into the result.
   `sqlite_decision_sink` may remain for in-process use, but **the default path must not need it**.
3. `POST /orca/jobs/{job_id}/result` accepts the decisions array and, inside the same request,
   appends each row via `decisions.append(conn, correlation_id=<job correlation>, ...)` in order,
   then writes the `ORCA/job_result` row. Duplicate result submissions must not duplicate the
   pipeline rows (the existing duplicate-result rejection already covers the second call).
4. Validate: cap the array (e.g. 200 rows), reject unknown shapes with 422, never let a bad row
   abort the result without a decision recording why.

## Acceptance criteria

- AC1: an agent constructed **without** any `db_path` (executor = plain `patch_executor`) still
  yields nine pipeline stages in the server's log, in engine order, followed by `ORCA/job_result`.
- AC2: `why.summarize` on that correlation returns `current_state == "INTEGRATING.AWAITING_CI"`,
  nine steps, non-empty `control`, and the human-merge stuck text.
- AC3: a second `/result` for the same job returns the existing rejection and adds no rows.
- AC4: a malformed decision entry yields 422 and no partial pipeline rows.
- AC5: full suite stays green (280 today).

## Out of scope

Review-team rows in the payload (TC-016), decision shipping from the poller, batching or
compression of large decision arrays.
