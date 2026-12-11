# TC-030 · P5 batch A2 — review semantics and isolation (6 ACs)

- slug: uniorchestra, id: TC-030, owner [Dev]
- raised [Leader] 2026-12-11, batch A2 (depends on TC-028 roster, TC-029 locks)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Rows

| AC | Requirement |
|---|---|
| `AC-P1-02` | Information isolation: the `coder` cannot see the issue text, only the `Plan`. |
| `AC-P2-07` | Parallel review: four reviewers run in parallel; total ≤ slowest + arbiter. |
| `AC-P2-11` | Approval binding: a change to `ReviewVerdict.hash` invalidates the approval. |
| `AC-P3-06` | Rules first: protected path / label / secret patterns decide **before** the LLM is called. |
| `AC-P3-08` | Four-way parallel: total ≤ max(four) + arbiter, never serial. |
| `AC-P3-15` | `context_hash` link: the approval gate's `context_hash` links to the `ReviewVerdict`. |

## Design

1. **Context assembly** (`team_review/context.py`) — build what each role may see:
   `coder` gets `{intent_summary, plan_steps, touched_paths, conventions}` and **must not** receive
   `issue_body`; `reviewer_*` gets `{plan, patch, test_report}` but not other reviewers' verdicts;
   `arbiter` gets the four verdicts only. Isolation is enforced by construction (separate dataclasses),
   and a test asserts `issue_body` never appears in a coder payload even when it is present in the job.
2. **Rules before models** (`team_review/rules.py`) — protected paths (`.github/`, `migrations/`, `infra/`),
   labels (`security`, `breaking`), and secret patterns (`glpat-`, `sk-`, private keys) produce a verdict
   **without** any model call; the transport counter must be 0 for a protected-path hit. A rule hit is
   recorded as `rules_decided` with the pattern that fired.
3. **Parallel execution** — four reviewer calls via a thread pool with a per-call timeout; measure wall
   clock and assert `total <= slowest + arbiter + slack` in a test with injected sleeps. Serial execution
   must be impossible by construction (no `for` loop over reviewers).
4. **Approval binding** — `Approval` stores `verdict_hash` + `context_hash`; validating re-computes both and
   refuses with `stale_approval` when either moved. `context_hash` is derived from the context bundle
   actually delivered, so the link is checkable (AC-P3-15).
5. **Budget** — reviewer calls draw on the `review` allocation from TC-029; a rules-only verdict costs 0.

## Tests

`test_context_isolation.py` (no `issue_body` in the coder payload; reviewers cannot see each other),
`test_rules_first.py` (protected path / label / secret each short-circuit with 0 model calls),
`test_parallel_review.py` (wall clock ≤ slowest + arbiter; four distinct calls observed),
`test_approval_binding.py` (verdict change -> `stale_approval`; context change -> `stale_approval`).

## Acceptance

AC1 six rows each mapped to a named test with pasted output. AC2 rules path makes zero model calls. AC3
parallel timing proven with injected delays, not by reading code. AC4 suite green. AC5 no new dependency.
