# TC-021F · Live run found: duplicate marker on re-run, wrong decision names, unknown actor

- slug: uniorchestra
- id: TC-021F
- owner: [Dev] (opencode)
- raised: [Leader] live verification, 2026-12-10 — real MRs on `haryatimoktar/hello-world`
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Observed on the live project (not in a test double)

```
open MRs: 3
  !3  uniorchestra/job-live-idem     UniOrchestra job live-idem: hello-world marker
  !2  uniorchestra/job-bcd0dd98b58b  UniOrchestra job bcd0dd98b58b: hello-world marker
  !1  test/hello-world-1             Test: hello-world change for UniOrchestra observation

!3 hello.py: added marker lines -> 2
   +# observed by job job-live-idem at 2026-12-10T10:26:59+00:00
   +# observed by job job-live-idem at 2026-12-10T10:27:03+00:00
```

Three defects:

1. **Duplicate marker (AC4 / "one marker line" violated).** Re-running the same job id reused the MR
   (good) but appended a second marker, because the dedupe compares full line text and the timestamp
   differs. The unit test cannot catch this: it passes identical content twice.
2. **Misleading decisions.** The re-run still wrote `GIT/branch_created` and `GIT/file_written`, though
   the branch already existed and the content was effectively unchanged (apart from the defect above).
3. **`actor: unknown`** in the pipeline decisions written by the local operator path
   (`python -m uniorchestra job …`), so `why` shows an anonymous author.

## Required change

1. Marker dedupe by **job id**, not by full line:
   - parse existing body for a line matching `^# observed by job <job_id> at `;
   - if present, do **not** rewrite the file; write `GIT/file_unchanged` and leave the branch content;
   - the MR body may still be updated, but the diff must stay identical.
2. Decision vocabulary:
   - branch already exists on the remote -> `GIT/branch_reused` (only a genuine create says
     `branch_created`);
   - file content identical after the dedupe check -> `GIT/file_unchanged`.
3. Actor: the local job path must stamp `actor` from the operator token's owner (settings
   `operator.name`, default `"operator"`) into every decision it writes, so `why` never shows
   `unknown` for a job this system ran.
4. Tests:
   - a fixture body already containing `# observed by job X at <earlier>` -> second run adds no line and
     returns `file_unchanged`; the resulting diff is empty;
   - branch exists -> `branch_reused`;
   - the local path writes `actor` (assert the decision inputs);
   - a genuinely new job id still appends exactly one line.

## Acceptance criteria

- AC1: re-running a job id against the live project produces an MR whose diff has exactly one marker
  for that job.
- AC2: decisions name `branch_reused` / `file_unchanged` when that is what happened.
- AC3: `why` shows a real actor for locally-run jobs.
- AC4: full suite green (424 + new).

## Done when

pytest passes, pushed, and `docs/dev-notes-TC-021F.md` pastes a second live run against
`haryatimoktar/hello-world` showing one marker line and `branch_reused` / `file_unchanged`.
