# D9 - Delivery branch moves to `andrew_dev`; `irfan_dev` restored; watch retargeted

Recorded by [Leader] on 2026-12-09 on owner instruction. Supersedes the
branch-scope part of D8 (`00-brief/D8-version-tracking-irfan-dev.md`).

## Decision

1. **`andrew_dev` is the delivery branch** of `developer-unijaya/mylrmp2`.
   Every fixed version is a commit there, the same rule D8 set for `irfan_dev`.
   Branch head at the move: `163e8b84a0d141da4c0ff5a4655d4290b735f475`.
2. **All revamp commits are preserved on `andrew_dev`** - `d553b56c`, `4fd2bec8`,
   `3a40ec1a`, `a93306ba`, `88b150a4`, `5fb318e5`, `763795fa`, `163e8b84` - with
   the same objects as before; nothing was rewritten, only added to a new ref.
3. **`irfan_dev` is restored to its pre-revamp tip `64c153fa`** by force-push
   (`--force-with-lease`, old value pinned to `163e8b84`). The branch carries no
   project work from this engagement.
4. **The monitor watches `andrew_dev` only** (watch-spec rev 3). `irfan_dev` and
   PR #796 (MERGED/`88b150a4`) are terminal surfaces, recorded once and not polled.
5. The E14 alert of 2026-12-09T11:03 (`irfan_dev` rewound, "D8 breach") is
   **closed as accepted**: the rewind was ordered by the owner. An accepted
   operation is not a breach; no further E14 status lines are owed for it.

## Why

The owner keeps `irfan_dev` as a shared branch they do not want project work on.
The revamp had landed there through the delivery role's direct-push model
(`config/github.yaml: mylrmp_model: direct`). Moving the line to a dedicated
`andrew_dev` keeps that branch clean and still gives the work a stable, watchable
head.

## Consequences

- `config/github.yaml` → `mylrmp_base_branch: andrew_dev`.
- Watch spec rev 3 + `watch-state.json` rev 3: `deliveryBranch=andrew_dev`,
  `seenAndrewDevShas=[163e8b84]`, `irfan_dev` under `retiredBranches`, the E14
  incident under `incidentsClosed`.
- Change detector `mylrmp-watch.py` snapshots `andrew_dev` head/commits/checks.
- Cron jobs `4a684a1e9695` and `e191f5f1ed7a` carry the retargeted prompts.
- Record branches stay: `TC-001-003/gui-revamp` @ `88b150a4`,
  `fix/spec-missing-roles` @ `763795fa`, `fix/tc001-kpi-960` @ `163e8b84`.

## Open

- PR #796 remains MERGED/`88b150a4` on GitHub; closing or retaining it is the
  owner's call (the monitor does not touch it).
- If `irfan_dev` must ever carry a fix again, that is a new decision, not a
  monitor action.
