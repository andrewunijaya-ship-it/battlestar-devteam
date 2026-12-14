# TC-021 · Phase 2 job: dispatch → real merge request on `hello-world`

- slug: uniorchestra
- id: TC-021
- owner: [Dev] (opencode)
- status: queued behind TC-020
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

Phase 2's exit is a real merge request opened by a dispatched team, on the scratch project, with the
decision chain readable end to end. Nothing here needs an LLM: the first job class is deliberately
mechanical so the transport and the write path are proven before any model is invited in.

## Scope

1. `uniorchestra/jobs/hello_world.py` — executor `hello_world_executor(job, writer, conn)`:
   - derives a branch `uniorchestra/job-<short-id>` from the job id;
   - target file `hello.py` on the default branch; appends one line
     `# observed by job <job_id> at <iso8601>` (idempotent: if the marker for this job id already
     exists, it is a no-op and the MR is reused);
   - opens an MR titled `UniOrchestra job <short-id>: hello-world marker`, body carrying the job id,
     the correlation id and the acceptance text;
   - returns `JobResult` with `decisions[]` including `GIT/branch_created`, `GIT/file_written`,
     `GIT/mr_opened` (or `GIT/mr_reused`) plus the team_patch rows.
2. Wiring: `TeamAgent` accepts an executor factory keyed by capability, so a job with capability
   `hello.world` gets this executor and any other capability is refused with a clear `JobResult(failed)`.
3. Safety: the executor refuses if the project has no opt-in row, if the branch would be `main`, or if
   the issue/PR already exists; every refusal is a decision, not an exception.
4. Tests (MockTransport, no network):
   - happy path: branch + file + MR, decisions in order, result `done`;
   - re-run of the same job id: no second branch, no second MR, `GIT/mr_reused`;
   - no opt-in -> refused before any request (assert zero HTTP calls);
   - unknown capability -> `failed`, no write;
   - marker idempotence: appending twice yields one marker line.

## Live proof (operator step, not automated in CI)

Run once against the real `hello-world` project:
`python -m uniorchestra job hello-world --correlation <id> --project haryatimoktar/hello-world`
(after enabling the opt-in toggle) and paste into the dev note: the MR URL, the decision chain from
`ORCA/job_queued` to `ORCA/job_acked`, and the poller's next run picking up that MR.

## Acceptance criteria

- AC1: a dispatched job produces a real MR on the scratch project with the marker line and no other
  change.
- AC2: re-running the same job opens no duplicate branch or MR.
- AC3: `why` for the MR correlation shows the pipeline states and the `GIT/*` rows.
- AC4: a non-opted-in project cannot be written to, proven by zero HTTP calls.
- AC5: full suite green (403 + TC-020 + new).

## Out of scope

Model-generated changes, review of the MR by `team_review`, labels policy, A/B against the current
ship-it line (a separate card).
