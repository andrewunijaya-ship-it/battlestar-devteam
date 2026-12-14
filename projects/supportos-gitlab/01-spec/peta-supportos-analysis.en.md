# What SupportOS is doing, and what it is actually trying to achieve

Reading of **Peta SupportOS** (7 Dec 2026) against GitLab `main` @ `fb1dd7080`.
Project `supportos-gitlab` · [Spec] · 2026-12-09

## 0. What the document is

It is the **text layer of an infographic**, not a specification. Two halves:

- **"Rosak di produksi 1–7 · larian sebenar"** — what broke, taken from real runs in production (60 days to 4 Dec, 44 AI runs).
- **"Untuk dibincang A–P · dari kod"** — what is still open, read out of the code.

The numbers `1–7` and letters `A–P` are callouts on the drawing and do not appear in the text, so this reading covers only what the text states, and checks each claim against the repository. Where the text cannot be reconciled with itself, it is said so (see §4).

## 1. What the system is doing, mechanically

**The unit of work is a run, not a ticket.** Eleven states; a ticket holds one open run at a time; `Kiv`, `AwaitingApproval`, `AwaitingChangeRequest` and `AwaitingHuman` are *open* states that deliberately keep the slot, and only `Completed`, `Rejected`, `Cancelled` and `Failed` release it (`AgentRunStatus`). Fifteen runs "waiting for a person" in the map are that design working, not a queue that is stuck.

**Ten steps, always in order:** triage → pre-scan → screen → scope → route → investigate → propose → workspace → prepare → publish. Each step records its own evidence; nothing is skipped silently.

**Every gate is a human decision, at a fixed point:**

| Gate | Where | Rule |
|---|---|---|
| Risk tier | per ticket | Low/Medium/High → 1/1/2 approvals |
| KIV-A | before code is read | sensitive subject or credential in the ticket |
| KIV-B | before publish | diff touches protected paths |
| Two-person release | on holds | the same person may not release two holds on one run |
| Change request | before merge request | a person's scope decision, not a risk threshold (D-407) |
| Preview | step 1 of review | try the fix on the dev site before approving (D-393) |
| Merge | in GitLab/GitHub | SupportOS never merges; it syncs the state |
| Client check | after deploy | the client says It works / Not yet (D-269) |

**It is not one codebase.** Production currently carries two client systems with different shapes: MyDLV (Yii2/PHP, GitHub, preview jobs on GitHub Actions, target `main_prod_ghost`) and HIES (Express + Vue 2, GitHub mirrored to GitLab, server pulls from GitLab, target `develop`, dev site `hies-dev.unijaya.com`). The `preview_url_template` per project is the existing mechanism (D-237/D-393; the field requires `https://` and a `{branch}` token).

**The developer MCP is real, but it is ticket-shaped.** Fifteen tools ship today — `SendFix`, `FixStatus`, `ApproveFix`, `TakeTicket`, `MoveTicket`, `ListTickets`, `GetTicket`, `LinkCommit`, `LinkMergeRequest`, `SimilarTickets`, `SaveKnowledge`, `GetProjectKnowledge`, `AddTeamNote`, `GetAttachment`, `WhoAmI`. There is no environment tool among them; that gap is what the dev-site kit is for (§3).

## 2. What the map says is actually happening

Sixty days, 44 runs, in production:

| Outcome | Runs | Share |
|---|---|---|
| Waiting for a person | 15 | 34 % |
| Failed | 12 | 27 % |
| Completed (4 also recorded a failure) | 11 | 25 % |
| Taken over by hand (all HIES) | 5 | 11 % |
| Rejected | 1 | 2 % |

Read as a funnel: **one run in four reaches a completed fix**, and two in three need a human to unblock, take over or reject. The system is not failing to run; it is producing decisions faster than people or environments can absorb them.

The named failure reasons are almost all **environmental**, not model failures:

- target branch does not exist (MyDLV)
- the copy could not be made (HIES)
- the patch cannot be applied (HIES)
- the file has no header (HIES)
- a run hung for 15 minutes — which matches the watchdog exactly: `watchdog.run_minutes = 15`, and a stalled run is stopped as "stalled" with no verdict claimed.

And the MyDLV case, five dated beats, is the archetype: a preview job that errored on syntax while the source branch was already fixed (30 Nov), a job repaired only on `main_prod_ghost` while the fix branch kept the broken copy, a manual run against an empty dev address, three days with no runs, testers shown a bug at the address staging also uses, and finally a server with 12 uncommitted files and root-owned files — after which the first clean run passed. **Five days, one preview, zero model problems.**

## 3. What it is actually trying to achieve

Four theses, read from the gates, the numbers and the kit:

**T1 — Not autonomy. Governed change.** Every gate sits where money or risk is committed: the AI may analyse and propose, never apply, merge or deploy (ADR-0005). Success is not "the AI fixed it"; it is "a person could decide quickly, and the record shows why".

**T2 — Evidence over assertion.** A fix should be *tryable* before anyone approves it (D-393 makes the preview step 1 of the review, with "Not tried yet" rather than a locked button), and every step and decision is recorded in a hash-chained audit. The map's own framing — count runs, name each failure reason — is this thesis applied to itself.

**T3 — One repeatable road per client system.** The dev-site kit, decided 4 Dec, standardises "a place to try the fix": a staging address left untouched plus `<project>-dev.unijaya.com`, a server the DevOps picks, a dev site sharing the staging database with its own database optional, **one CI file that runs `supportos-deploy` under a key that can do nothing else**, ready only after the deploy test passes, v1 covering PHP/Yii2, Laravel, Node/Express, Vue/React on GitHub and GitLab, with the same steps in the developer MCP.

**T4 — It is optimising turnaround, not code volume.** SLA 5 minutes, MR 10 minutes, git 1 hour; Opus + Sonnet with Voyage embeddings; one queue, two workers; tenants plus project members. Those are service-desk numbers, not engineering numbers. The product is being built to answer a client's bug in minutes with proof, not to rewrite their system.

One sentence for what it is: **an evidence-first repair control plane** — it turns a ticket into a reviewable, gated change on a real environment, and treats the AI as one fallible producer inside that machine.

One sentence for what it wants: **a client's bug answered within minutes, shown on a URL the client can open, and merged by someone holding proof** — with the trust layer (audit, gates, two-person holds, scope decisions) already built and the last mile (a working preview environment) still missing.

## 4. What the map leaves unresolved

**The kit is designed, not built.** Nothing named in it exists on `main` or on any fetched branch: no `supportos-deploy`, no `get_dev_site_kit`, `check_dev_site` or `setup_dev_site`, no dev-site domain, and no decision record — `docs/DECISIONS.md` has D-415 to D-418 for 4–5 December and none of them is the kit. A design marked "diputuskan 4 Dis" with eight open questions and no entry in the decision log is the same failure mode as C-01 in the conflict register: the decision exists in a drawing, not in the system of record.

**Its eight open items are exactly the ones that cost MyDLV five days**: web server, SSL, DNS, PHP and Node versions, live systems the dev site cannot reach, real personal data (protect or hide), client-owned domains, and who maintains the kit.

**The numbers do not reconcile as printed.** The section header says 7 failed after approval and 4 failed at other steps (plus 1 with no reason), while the bullets carry run counts per client (MyDLV 4, HIES 1) and the digits 6/7, which read as callout numbers rather than counts. The map states totals without the query behind them; the counts should come from `agent_runs.failure_reason` grouped by reason and system, not from a drawing.

**One dependency is unstated.** HIES is mirrored GitHub → GitLab and the server pulls from GitLab, while MyDLV is GitHub-only. The kit promises "GitHub/GitLab" as if they were interchangeable, but preview reliability already differs between the two clients for reasons that have nothing to do with the model.

## 5. What follows

1. **Adopt the map's own funnel as the product KPI**: hours from ticket to a tryable fix, share of runs needing a human takeover, and failure reasons grouped by system. 44 runs is a small enough sample to inspect by hand; do it once, before scaling.
2. **Write the 4 Dec kit decision into `docs/DECISIONS.md`** with its eight open items as named follow-ups, before any code — otherwise the kit is built from a drawing and reviewed against nothing.
3. **Set the kit's acceptance test from the MyDLV case**: one project can be given a dev site in under an hour, the dev address is never the staging address, and a failing deploy recovers the last good version without a human on the server.
4. **Settle the two open decisions that touch this line**: D-419/D-420 numbering (a branch already uses them, TC-001 reserves them) and who owns the kit in production.

The honest summary: **the hard part is already built and the easy-looking part is missing.** Gates, audit, tenancy, approvals and holds all work. What is missing is a predictable place to show a fix — and the map is, in effect, a five-day bill for not having it.
