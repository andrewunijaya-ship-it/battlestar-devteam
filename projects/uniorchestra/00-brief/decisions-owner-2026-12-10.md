# Owner answers — 2026-12-10 (OD-1…OD-6) and what they change

Owner replied in one numbered list to the six open decisions. Each answer is mapped
back to its OD id, and the resulting decision is stated once, here. Where an answer
changes an earlier decision, the supersession is explicit.

| OD | Owner's answer (verbatim intent) | Decision | Effect |
|---|---|---|---|
| OD-1 | "GitHub create a private repo without branch all coding in main" | **D7** — private `andrewunijaya-ship-it/uniorchestra`; `main` only; direct commits; CI-on-push is the gate; `gh-ship.ps1` not used for this project. Implemented: ADR-003. | Supersedes the branching implication of D5. Repo created 2026-12-10. |
| OD-2 | "stack with what is required" | **D8** — Python 3.12+ / FastAPI / uvicorn / SQLite (stdlib) / Jinja2 / httpx / pytest. Implemented: ADR-001 + `requirements.txt`. | Stack is no longer open; Postgres/Redis deferred with a stated migration cost. |
| OD-3 | "for the beginning use deepseek-flash" | **D9** — single model at the start. Implemented as policy only (no model calls exist yet). ADR-004. | **I18 is not satisfiable** in this configuration; `AC-P2-06` stays OPEN until a second distinct model id is configured. Recorded as a debt, not a pass. |
| OD-4 | token set from configuration settings; adding token links the account and acquires the project list; dashboard can view the account and put projects into active / deactivated development | **D10** — new product capability, not present in the six-part spec: account linking + project registry with activation. Implemented in this round; card TC-011. | The spec's router consumed capabilities, not a project registry. This is an owner-added surface and is documented as an extension (see TC-011 "spec delta"). |
| OD-5 | "walk thru all the phases" | **D11** — the engagement no longer stops at Phase 1; phases 2-5 are in scope, each gated by its cards. | Phase 1 is delivered and its stop-point artifact exists, but it is no longer the end of the engagement. |
| OD-6 | "single tenant first" | **D12** — one tenant now; `tenant_id` written on every row from day one for forward compatibility; **isolation not enforced** (no auth, no tenant filter rejection). | `AC-P5-07` ("query without tenant_id is refused") remains OPEN; the column exists, the control does not. |

## Consequences that must be visible

1. **No branch means no pre-merge review.** Code review now happens after the fact
   against commit ranges. [CR] must be pointed at `git show` ranges, not a PR.
2. **A single model means the review independence claim is unproven.** When
   `team_review` is built, either a second model id is configured or every verdict is
   labelled `independence: degraded`. There is no third option that keeps I18 honest.
3. **The project registry is a product addition.** It must not be confused with the
   router: activation decides what the fleet *observes and dispatches to*, capability
   matching decides which team runs a job. Both are needed; neither replaces the other.
4. **Single tenant without isolation is an internal-tool posture.** The dashboard has no
   login; binding it to a private interface is the only control today (gap register G-01).
