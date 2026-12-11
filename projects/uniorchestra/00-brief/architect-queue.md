# Queue for The Architect — deferred installs and judgement calls

Rule in force (owner, 2026-12-11): **code everything; do not stop for decisions.** Anything that needs an
install, an account, a credential I cannot mint, or a choice that changes the product's shape is written
here and a defensible default is taken so the code can proceed. Each entry says what I did instead.

| # | Item | Needs | Default taken so code could proceed | Reverse by |
|---|---|---|---|---|
| A1 | GitLab **account PAT re-scoped to `read_api`** | owner action in GitLab UI (scopes cannot be narrowed by API) | account token stays as-is; app warns via `token scopes`; writes already use the project token | re-create the PAT |
| A2 | **Second model provider** (satisfies I18 strictly) | an account + key from Anthropic/OpenAI/Google | roster ships `degraded`, emits "single provider: provider-level correlation not excluded" | `model providers add …` — no code change |
| A3 | **Postgres as a service** (survives reboot unattended) | admin install (`winget`/installer) or a managed DB | portable cluster `C:\Users\Admin\tools\pgportable`, started by `start-pg.ps1`; **not** a service, so it is down after a reboot until the script runs | install service and point `UNIORCHESTRA_PG_DSN` at it |
| A4 | **Secret key custody** (who holds `data/.secret.key`) | policy decision | key file on disk next to the DB, 0600-equivalent; documented as "DB + key = full compromise" | move key to env/KMS |
| A5 | **TLS certificate authority** (self-signed today) | domain + CA (Let's Encrypt needs a public name) | self-signed `data/tls-cert.pem` for demos; production path documented (reverse proxy with real cert) | supply cert/key paths |
| A6 | **Second adapter target** (Phase 5) | GitHub *or* Jira | **GitHub** — `gh` is already authenticated on this node, so the adapter can be exercised live; Jira would be a paper adapter only | name Jira and the adapter is rewritten to it |
| A7 | **Cost ceiling / budget runner** | monthly LLM budget + who is alerted | per-call usage recorded in the ledger, no hard cap; `report monthly` shows spend | set `model.policy.max_cost_per_job` |
| A8 | **Retention** for decisions/evidence | legal/ops policy | keep everything; no pruning job | add a retention policy |
| A9 | **Domain of real work** (what job classes are allowed to run against a real repo) | owner | only `hello.world` is enabled; every other project stays inactive | enable per project via opt-in |
| A10 | **Escalation on-call recipient** (AC-P2-13 SLA target) | a person/channel | SLA timer fires and records `SLA_EXCEEDED`; delivery target is a webhook setting that is unset | configure `alert.webhook` |
| A11 | **Should `policy` / `security` be veto roles rather than equal voters?** Observed live: MR `!8` got 3 approve / 1 `request_changes` (policy, low severity) → aggregate **approve**, which is the spec's §17.2 rule (`approve_threshold = 3`). | a product decision | implemented exactly as the spec states: threshold 3, `block_on_any` for `block` verdicts, `block_high_severity` for high-severity request_changes. No veto role | set `block_on_any` per role (needs a small code change, not a rewrite) |
| A12 | **`hello.world` cannot demonstrate a meaningful APPROVED review.** The marker comment is rejected as an artifact; the second run's 5-line diff was approved only because policy dissent is low severity. | a reviewable demo change (a real function + docstring + test) | no change made; the demo proves the machinery, not the judgement | seed a job class whose diff deserves approval |

Anything in this table that a later reader disagrees with is reversible **without a rewrite** — that is the
test I applied before taking the default.

## Owner answers — 2026-12-11 (round 2)

| id | Answer | Effect |
|---|---|---|
| A2 | **deferred** ("come back and set provider 1 / provider 2 API later") | roster stays `degraded`; verdicts keep emitting the single-provider sentence. No code change needed later — the roster is data. |
| A3 | **install it** | done: `BattleStar-Postgres` in HKCU Run + `start-pg.ps1` (direct `postgres.exe`, not `pg_ctl start`). Verified stop → no response, detached start → accepting connections. Elevated service path documented in `docs/postgres-service.md`. |
| A9 | **hello.world only** | confirmed: "testify through hello world first". No other project enabled. |
| A10 | **decide last** | SLA records only; deliver-then-confirm proven against a stub. |
| A11 | **"can" → veto roles** | `policy` + `security` become veto roles (TC-048). Reversible with `model policy set veto_roles=`. |
| A12 | **later** | marker job stays; APPROVED demonstrable only on trivial diffs. |
| QA gate | **deferred to UAT** | D17: three-clean-runs suspended until UAT. Phases 3–5 are CR-gated and dev-verified only, and every status line says so. |
