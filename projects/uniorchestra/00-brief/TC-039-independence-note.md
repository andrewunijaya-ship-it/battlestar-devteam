# TC-039 · The pipeline verdict must carry the independence note and provider count

- slug: uniorchestra, id: TC-039, owner [Dev]
- raised [Leader] 2026-12-11 from a **live** run: `job hello-world` → `verdict-job-c2900513eb56-c49a83bb8666`
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## What the live payload actually contains

```json
"roster_hash": "813242d373c3fe1b0c9c7097…",          // present, good
"context_hash": "5d05cbcc746630ff5fa4…",             // present, good
"provider_count": 1,                                  // top level
"independence": {"mode": "degraded", "duplicate": ["deepseek-v4-pro"]}
                                                      // no "note", no provider_count
```

TC-028's acceptance said: *"`provider_count==1` produces the explicit single-provider sentence in the
verdict"*. In the review path it does; in the **pipeline** path the sentence is missing, so a reader of
the verdict cannot see the limitation without running `model validate`. That is the one sentence the owner
asked to be un-droppable.

## Fix

1. `independence` in every recorded verdict carries `{mode, provider_count, duplicate, note}` where
   `note == models.SINGLE_PROVIDER_SENTENCE` when `provider_count == 1`, else `""`.
2. Remove the top-level duplicate `provider_count` **or** keep it and make it agree — one source, asserted
   equal in a test. Prefer keeping only the copy inside `independence`.
3. Add the same record to the review-path verdict (it already has the sentence; make both paths call one
   function so they cannot drift again).
4. Test: run the pipeline review path with a one-provider roster and assert
   `payload["independence"]["note"] == "single provider: provider-level correlation not excluded"` and
   `provider_count == 1`; with a two-provider roster assert `note == ""` and `mode == "strict"`.

## Also record (do not fix here)

The live verdict returned `request_changes` because two reviewers judged the `hello.world` marker comment
to be *"an observational artifact (job ID and timestamp) with no explanatory value"*. That is a correct
review of the demo job, not a defect — but it means `hello-world` can never demonstrate an APPROVED
verdict. Leave it; the Leader will seed a job whose change is reviewable (see below).

## Acceptance

AC1 the pipeline verdict payload contains `independence.note` equal to the sentence above, proven by a
test and by one live re-run (paste the payload fragment, key absent).
AC2 both paths (review API and pipeline) produce byte-identical `independence` for the same roster — prove
with a shared fixture, not by eye.
AC3 no `provider_count` divergence anywhere; the field appears once.
AC4 hermetic suite green.
