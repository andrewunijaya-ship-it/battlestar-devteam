# TC-006 · `team_review` — four parallel reviewers, arbiter, independence

- slug: uniorchestra
- id: TC-006
- owner: [Dev] → CR → QA
- due: 2026-12-30 (Phase 3)
- parent: TC-000 · gated on TC-004, OD-3

## Scope

Implement Part II §15-§23 and Part III §25-§32:

- `INTAKE` → `REVIEWING` (four parallel) → `ARBITRATING` → `APPROVED` / `REQUEST_CHANGES` / `BLOCKED` / `ESCALATED`.
- Four reviewers with prompt contracts and scoring: `correctness` (C1-C8 checklist), `security` (SAST, secrets, supply chain, permissions), `architecture` (design, coupling, ADR trigger), `policy` (rules first: labels, protected paths, approval rules).
- `arbiter` aggregation with severity weighting (`high` request_changes ≡ block), configurable `approve_threshold` (3/4) and `block_on_any`.
- Context isolation (I16): each reviewer receives only its whitelisted artifacts; `[REDACTED]` placeholders where withheld.
- Budget: 20% of job cap, split 30/30/20/10/10, hard per-reviewer cap; `security` never downgrades — overrun escalates.
- Independence (I18): five distinct model ids recorded in `model_pair`; any duplicate refuses execution.
- Feedback protocol: `REQUEST_CHANGES` returns ≤5 blocking reasons + ≤200-char rationale bound to `patch_hash`; `max_review_rounds=2`, third review escalates.

## Acceptance criteria

- AC1: all four reviewers run in parallel — wall time ≤ slowest reviewer + arbiter, asserted from timestamps (not from code structure).
- AC2: a reviewer requested to see a withheld artifact receives `[REDACTED]`; prompt capture proves `correctness` never sees `LintReport` (AC-P2-05, AC-P3-01).
- AC3: reviewer output is schema-valid JSON; a parse failure returns `request_changes(parse_error)` rather than crashing the job (AC-P3-02).
- AC4: arbiter cases — any block → BLOCKED; 3 approve + no high → APPROVED; 2 approve / 2 block → ESCALATED; a `high` request_changes is treated as block.
- AC5: duplicate model ids in `model_pair` refuse the run before any token is spent (AC-P2-06).
- AC6: security overrun escalates; it never silently downgrades the model (AC-P2-10, AC-P3-07).
- AC7: third `request_changes` escalates to a human and stops looping (AC-P2-09).
- AC8: `team_review` cannot modify the patch — `SuggestedPatch` is advisory only and is never adopted as `Patch` (I15/I17).
- AC9: `INTAKE` rejects on hash mismatch with `stale_input`, proven by mutating the patch between submissions (AC-P2-04).
- AC10: a `ReviewVerdict` change invalidates a prior approval (`context_hash` binding, AC-P2-11).
- AC11: `APPROVED` leaves the job waiting for a **human** merge, not `SUCCEEDED` (AC-P2-12); 4h without response escalates to on-call (AC-P2-13).

## Out of scope

Patch generation (TC-004), router (TC-005), 2.G conflict matrix rendering (TC-007), prompt-quality calibration actions (TC-008).

## Gate / notes

- Model assignment depends on OD-3. If only one model is available, the card is blocked by I18 — the honest outcome is "blocked", not a weakened invariant.
- Reviewer prompts are versioned artifacts: `prompt_version` must appear in every report.
