# TC-009 · QA — 114-AC harness, evidence, three clean runs

- slug: uniorchestra
- id: TC-009
- owner: [QA]
- due: rolling from 2026-12-11 (harness first, then per card)
- parent: TC-000 · gated on TC-001 (matrix)

## Scope

Own the acceptance harness for the whole project:

- Build `05-qa/harness/` from `01-spec/acceptance-matrix.md`: one executable check per AC, each printing `PASS | FAIL | CONDITION | OPEN` with the command that produced it and the evidence path.
- Grade every card as it lands (TC-003…TC-008), against the AC list in its card — not against the dev's summary.
- Keep evidence self-contained per run: `05-qa/evidence/uniorchestra-<date>-r{n}/` with raw command output, and a report `05-qa/AC-<card>-r{n}.md`.
- Enforce the definition of done: three consecutive clean runs, zero OPEN, zero CONDITION, every gate re-executed each run.

## Acceptance criteria

- AC1: the harness enumerates all 114 ACs and fails loudly if the matrix and harness counts differ.
- AC2: every check is deterministic — two consecutive runs on the same build produce identical verdicts; a flaky check is reported as a defect, never retried into a pass.
- AC3: a check that could not be executed is reported `CONDITION` with the reason; it is never counted as PASS.
- AC4: each report names the evidence path and the exact command for every AC, so a third party can reproduce without asking.
- AC5: sign-off requires three consecutive runs with zero OPEN and zero CONDITION; any failure resets the count to run 1.
- AC6: the QA report distinguishes gates this node cannot run (GitLab-side CI, mTLS in a real network zone) from gates it ran, and does not imply a passed gate it never executed.
- AC7: before any full-suite run, the harness checks for a competing run on the same host/tree and refuses to start (shared cache clobbering is a known defect source on this node).

## Out of scope

Writing product code or tests owned by Dev; changing ACs (raise to [Spec]/[Leader]).

## Gate / notes

- The 114 ACs live in the spec, the mapping to cards lives in the matrix: a card that ships without its ACs graded is not done, whatever the tests say.
- Evidence stays inside the project directory; no screenshots or logs outside `05-qa/evidence/`.
