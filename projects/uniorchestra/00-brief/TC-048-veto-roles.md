# TC-048 · A11 (owner: "can") — policy and security become veto roles

- slug: uniorchestra, id: TC-048, owner [Dev]
- raised [Leader] 2026-12-11, owner answer A11 — read as "yes, let them veto"
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

Live evidence: MR `!8` was three `approve` plus one `request_changes` from **policy**, at low severity, and
the aggregate was **approve** under the spec's §17.2 threshold rule (`approve_threshold = 3`). That is
correct per spec but wrong per judgement: a policy or security finding is not a matter of majority opinion.

Owner answered "can" to making them veto roles. Implemented as configuration so it is one line to revert.

## Design

1. **Roster gains `veto_roles`** in the policy block: default `["security", "policy"]`. `model policy show`
   prints it; `model policy set veto_roles=security,policy` changes it; `veto_roles=` (empty) restores plain
   voting — the pre-A11 behaviour, exactly.
2. **Aggregate rule** — in `team_review/arbiter.aggregate`, after the existing block/escalate checks:
   - if any **veto role** returned `request_changes` (any severity) or `block`, the aggregate is
     `request_changes` (or `escalate` when its severity is `high`), **regardless** of the approve count;
   - the conflict matrix records `veto_by: [role]` so the 2.G view can say *why* three approvals did not
     carry;
   - a veto cannot be overridden by `approve_threshold`; only `override_approve` (human, ≥50 chars) can.
3. **Verdict payload** carries `veto_roles` and `veto_by`, so a later reader sees the rule that applied.
4. **Not a veto for missing reports**: if a veto role's report is absent, that is `CONDITION`-like and
   recorded as `veto_role_absent` — never silently treated as approval.

## Tests

- 3 approve + policy request_changes(low) -> `request_changes` with `veto_by == ["policy"]`;
- 3 approve + security request_changes(low) -> `request_changes`;
- 4 approve (no dissent) -> `approve` (no regression);
- `veto_roles=` empty -> 3 approve + policy dissent -> `approve` (pre-A11 behaviour restored);
- veto role `block` -> `block`; veto role `request_changes` at high -> `escalate`;
- veto role absent -> `veto_role_absent` recorded, aggregate not silently approved.

## Acceptance

AC1 the six cases pass and are pasted. AC2 `model policy show` prints `veto_roles`. AC3 a live re-run of
`job hello-world` on a diff where policy dissents yields the vetoed aggregate (paste the payload). AC4
hermetic suite green.

## Note for The Architect

This makes the fleet stricter than the spec's §17.2. It is reversible with one setting and it is recorded
here rather than silently changed.
