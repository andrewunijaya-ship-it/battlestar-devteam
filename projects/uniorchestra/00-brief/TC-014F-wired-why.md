# TC-014F · Fix: the wired job must expose its pipeline states to `why`

- slug: uniorchestra
- id: TC-014F
- owner: [Dev] (opencode)
- status: returned by [Leader] 2026-12-10 — TC-014 accepted with this defect open
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Defect (measured, not inferred)

An independent run of the wired system (orca app + `TeamAgent` + `patch_executor`) produced:

```
decisions: ['ORCA/job_queued', 'ORCA/job_routed', 'ORCA/lease_issued', 'ORCA/job_result']
why current_state: ORCA | steps: 4 | stuck: None
```

Three things are wrong with that output:

1. **The nine pipeline states are missing from the log.** `patch_executor` drives a
   `TeamPatchEngine`, but the engine's decisions are never persisted, so the correlation chain
   contains control-plane rows only. This violates TC-014 AC1 ("decision chain readable by
   `why.summarize`") — it is readable, but it says nothing about what the pipeline did.
2. **`ORCA` became a "state".** `why.py::STATE_STAGES` now includes `ORCA`, so
   `current_state` reports `ORCA` — a meaningless answer to "why is this job here?".
3. **No wait marker.** The job is `blocked_on_ci` (executor stops at green CI, by design) but
   `why` reports `stuck: None`.

## Required change

1. **Persist engine decisions under the job's correlation.**
   - Give `patch_executor` access to a decision sink (e.g. `patch_executor(job, sink=None)` where
     sink is `Callable[[str, str, dict], None]`, or an `engine.decision_sink` hook).
   - The server/agent wires the sink to `decisions.append(conn, correlation_id=job.correlation_id,
     stage=<engine state>, reason_code=<engine reason>, inputs=<engine inputs>)`.
   - Result: the chain contains `PLANNING`, `CODING.EDITING`, `REVIEWING.FINAL_REVIEWING`,
     `TESTING`, `CODING.DOCUMENTING`, `REVIEWING.FINAL_REVIEWING`, `INTEGRATING.COMMITTING`,
     `INTEGRATING.PR_OPENING`, `INTEGRATING.AWAITING_CI` in engine order, plus the `ORCA` rows.
2. **Separate control plane from pipeline in `why`.**
   - Remove `ORCA` from `STATE_STAGES`.
   - `summarize()` returns `current_state` = last non-ORCA state, or `"QUEUED"` when only control
     rows exist; add `control: [...]` with the ORCA rows so nothing is hidden.
   - `blocked_on_ci` / `INTEGRATING.AWAITING_CI` gets a stuck reason:
     "CI is green; waiting for a human to merge".
3. **Tests** in `tests/test_orca_wiring.py` and `tests/test_why.py`:
   - a wired job's summary contains the nine pipeline stages **in order** and `control` non-empty;
   - `current_state == "INTEGRATING.AWAITING_CI"` and the stuck text names the human merge;
   - a job with only control rows reports `current_state == "QUEUED"`;
   - the tamper test still passes (chain integrity untouched).

## Acceptance criteria

- AC1: the independent scenario prints nine pipeline states + ORCA rows, `current_state` =
  `INTEGRATING.AWAITING_CI`, stuck text present.
- AC2: no `ORCA` value can appear as `current_state`.
- AC3: 276 existing tests stay green (updated assertions are fine where they encode the defect).

## Out of scope

Review-team steps inside the wired job (TC-016), UI rendering of the new `control` list (TC-015).
