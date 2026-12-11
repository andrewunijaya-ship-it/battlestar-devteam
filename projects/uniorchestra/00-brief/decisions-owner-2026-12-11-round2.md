# Owner answers — 2026-12-11 (round 2: A2, A3, A9, A10, A11, A12, QA)

Verbatim: *"A2 ignore it first, we can come back and set for provider 1 provider 2 API later · A3 guide me how
to install or you install it for me · A10 decide lastly · A9 is correct I want you to testify thru hello world
first · A12 later · A11 can · QA can temporary ignore the test until the final project is ready for UAT"*

| id | Answer | What I do |
|---|---|---|
| **A2** second provider | **deferred** | roster stays `degraded`; every verdict keeps emitting "single provider: provider-level correlation not excluded". No code change; the roster is already data, so adding provider 2 later is `model providers add` + `model roles set`. |
| **A3** Postgres as service | **install it** | installed an autostart at logon (no admin needed) + wrote the elevated path for a true service. See `docs/postgres-service.md`. |
| **A9** job classes | **hello.world only** | unchanged; no other project is enabled. Testimony through `hello-world` first, exactly as answered. |
| **A10** alert target | **decide last** | SLA records only; deliver-then-confirm proven against a stub (TC-046). |
| **A11** veto roles | **"can" — read as yes** | `policy` and `security` become veto roles: a `request_changes` from either blocks the aggregate regardless of the 3-vote threshold. Implemented as a setting so it reverts to plain voting in one line. **If "can" meant "can wait", say so and I will flip the setting back.** |
| **A12** reviewable demo job | **later** | `hello-world` keeps the marker; APPROVED remains demonstrable only on trivial diffs. |
| **QA gate** | **deferred to UAT** | the "three consecutive clean runs" requirement is suspended until the project is UAT-ready. Recorded as **D17**. Consequence: nothing after Phase 2 carries a QA signature, and no document may imply otherwise — phases 3–5 are CR-gated and dev-verified only. |

**Ruling D17 (written down because it changes what "done" means):** QA runs are suspended by owner decision
until UAT. CR stays in force for every change. Any status line I produce says "CR-gated, QA deferred to UAT"
and never "signed".
