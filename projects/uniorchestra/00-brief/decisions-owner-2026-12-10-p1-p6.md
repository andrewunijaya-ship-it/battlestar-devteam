# Owner decisions — 2026-12-10 (answers to `pending-decisions.en.md`)

Recorded verbatim from the owner's reply. The register in `pending-decisions.*.md` stays frozen as the
snapshot of the questions; this file carries the answers and what each one changes.

| id | Answer | Reading |
|---|---|---|
| **P1** | **a** | Adopt Postgres before Phase 3. Lease store gets a Postgres adapter + migration; "executed once" becomes a row-lock guarantee, not a probability. |
| **P2** | **a** | TLS + encrypted secret at rest **before** any non-loopback exposure. Token stops being plaintext in SQLite. |
| **P3** | **a** | `deepseek-flash` = coder, `deepseek-v4-pro` = reviewers. Distinct model ids, one provider. Review independence becomes claimable within the limits of a single provider (recorded as such). |
| **P4** | **b** | Issue a **project access token scoped to `hello-world`** and store that instead of the account token. Blast radius = one project; the opt-in then guards intent, not capability. |
| **P5** | **everything** | All 47 undelivered ACs are in scope: fleet correctness (A), decision-view completeness (B), calibration UX (C), multi-mode timeline (D). Sequenced A → B → C → D, because C is meaningless before P3 lands and D is a performance project with no payoff until history exists. |
| **P6** | **c** | Defer the A/B to Phase 3. Phase 2 exits on "one real MR opened by a dispatched team" and does not claim a quality improvement. |

## Consequences I am now bound to

1. **P1 + P3 + P5(everything) means Phase 3 is the whole remaining product**, not a slice. Sequencing is
   mine to choose and I will state it: Postgres → secrets at rest → model wiring → AC batches A, B, C, D.
2. **P2 must precede P4.** Swapping in a project access token while the token sits in plaintext just
   protects a different string. Encrypt first, then mint and store the scoped token.
3. **P3 option (a) cannot satisfy I18 fully.** Two ids from one provider is what was approved; every
   document that mentions review independence must say "two model ids, one provider — provider-level
   correlation is not excluded". It was offered as (a) with that caveat, so it is recorded, not hidden.
4. **P6 (c) writes a limit into the exit note**: no quality claim, no baseline, until Phase 3.
5. **P5 "everything" is a scope increase, not a schedule claim.** 47 rows against a codebase that has
   never called a model. I will deliver them in batches with a gate each, and report the count honestly
   per batch rather than announcing a percentage.
