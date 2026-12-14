# TC-031 · P5 batch B — the decision view a human adjudicates (6 ACs)

- slug: uniorchestra, id: TC-031, owner [Dev]
- raised [Leader] 2026-12-11, batch B (needs TC-028 roster and TC-030 verdicts to render)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Rows

| AC | Requirement |
|---|---|
| `AC-P2-16` | Complete chain: 2.G shows the four reports plus the arbiter conclusion. |
| `AC-P3-11` | Folding levels: `APPROVED` → L0; `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` → L1. |
| `AC-P3-13` | Action reachable: human action buttons one click away on an `ESCALATED` verdict. |
| `AC-P3-14` | Override constraint: `override_approve` only in `ESCALATED`, reason ≥ 50 characters. |
| `AC-P3-15` | (with TC-030) the approval gate shows `context_hash` -> `ReviewVerdict` link. |
| `AC-P4-17` | Aligned with `team_review` fold markers and interaction. |
| `AC-P4-18` | Handoff node shows `reason` + `context_bundle` summary. |

## Build

1. **`/reviews/{verdict_id}`** — the four reviewer reports (correctness, style, security, performance) as
   collapsible cards + the arbiter conclusion, each with model id, `roster_hash`, temperature, duration and
   token cost. Missing report renders as `not run` (never a blank card or a fake PASS).
2. **Fold levels** — L0 for `APPROVED` (single line, no expansion), L1 for the three non-approving
   verdicts, following the existing 2.G `?level=` contract. The level is derived from the verdict, not
   passed by the caller.
3. **Actions on `ESCALATED`** — `override_approve`, `request_changes`, `handoff` as one-click forms with
   CSRF; `override_approve` refuses a reason shorter than 50 characters **server-side** (`422`, field
   highlighted), and is rejected on any non-`ESCALATED` verdict with `not_escalated`.
4. **Handoff node** — shows `reason`, the `context_bundle` summary (what the receiving human gets: plan,
   patch summary, test report, the four verdicts' status), and who requested it.
5. **`context_hash` link** — a chip on the approval gate that deep-links to the verdict whose context it
   bound; clicking shows the same fingerprint.

## Tests

Route tests for all states (approved / request_changes / blocked / escalated), the 50-character boundary
(49 refuses, 50 accepts), `override_approve` on a non-escalated verdict -> 422 with `not_escalated`, and a
snapshot test that a missing reviewer report renders `not run` rather than an empty card.

## Acceptance

AC1 six rows mapped to routes/tests. AC2 the 49/50 boundary proven by two requests. AC3 `not_escalated`
enforced server-side, not by hiding the button. AC4 suite green. AC5 screenshots of all four fold states in
`docs/screenshots/`.
