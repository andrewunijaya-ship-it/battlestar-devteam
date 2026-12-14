# Your decisions on SupportOS — pros, cons, and what would make each wrong

[Leader] · 2026-12-09 · written as a review, not a defence. Each item states what you chose, what it buys,
what it costs, and the condition under which it turns out badly.

## 1. A second DevTeam project for the GitLab line (`supportos-gitlab`)

**You chose:** a new project folder beside `supportos` (the GitHub line), rather than folding GitLab work into it.

**Pros.** The two lines have different risk: the GitLab repo is the one production deploys from, the GitHub one is
PR-gated. Separate folders keep separate logs, briefs and conflict registers, and stop one line's evidence being
read as the other's. Nothing is deleted or renamed, so the earlier round's history stays intact.

**Cons.** Two projects for one product means two places a reader must check, and the improvement plan now has to be
found from either. The team's own rule (one project = one directory) makes this clean but not cheap.

**What would make it wrong.** If the two lines converge — same CI, same branch model, same owner — the split becomes
duplicated governance. Watch for the briefs drifting apart; that is the signal to merge them.

## 2. Running development on GitLab while the GitHub line stays alive

**You chose:** to build the improvements on the GitLab line, keeping TC-001's GitHub line in place.

**Pros.** The dev-site kit, the preflight gate and the environment contract all touch deployment, which is GitLab's
territory; building them where the pipeline lives avoids a translation step. It also keeps the frozen
`.gitlab-ci.yml`, `deploy.sh` and `CODEOWNERS` untouched by the PR line, as TC-001 required.

**Cons.** The two trees are already 13 files apart (CI, README, CHANGELOG, `demo/*`, the GitHub-line plan docs) and
both sides are numbering into the same D-block: `feat/delivery-steps-journey` holds D-419/D-420 while TC-001 reserves
419–518 for the GitHub line. Every improvement now has to be replayed onto the other line or explicitly not.

**What would make it wrong.** If the GitHub line ships a fix the GitLab line never receives, or if the merge-back
becomes a manual re-application rather than a merge. The D-number collision is the canary.

## 3. A personal fine-grained PAT, pasted in chat, twice

**You chose:** a personal access token with group access 50 (Owner), transmitted in the conversation; the first was
revoked after it proved unreadable.

**Pros.** Immediate, no server changes, and the second token works for both the API and `git fetch` — which is what
unblocked the whole analysis.

**Cons.** It is tied to a person, not to the line, so it dies when that person's access changes; it carries Owner on
the whole group, far more than reading one repository needs; and pasting it means the credential now lives in a chat
transcript and in shell history. Two tokens have already been burned this way.

**What would make it wrong.** Any leak, any handover, or any audit that asks "who read this repo and when" —
a personal token cannot answer that cleanly.

**Recommendation.** A **project access token** with `read_repository` (+ `api` only if MR automation needs it), or a
read-only **deploy key**. Keep the personal PAT out of the loop entirely; rotate it once more now that it has been
pasted.

## 4. Cutting two branches from `main` and pushing them before the decisions are answered

**You chose:** `improvise_branch` (D-work) and `improvise_demo_branch` (demo data), both from `fb1dd7080`, pushed.

**Pros.** The record work is real and reversible; the demo ledger gives every later claim a baseline; and separating
them means a reviewer can read D-519/D-520 without 24 KB of fixture in the diff.

**Cons.** Branch names say "improvise" and nothing else — which line, which slice, which ticket. That breaks the
repo's own `feat/…`, `fix/…` and the team's `{task-id}/{short-slug}` convention, and in three weeks nobody will know
which of the two is which without opening them. They also now sit on the remote, so CI will run on both.

**What would make it wrong.** If more slices join them. Two branches named by mood, holding D, then A, then C, become
one unreadable branch. Renaming is free today and expensive after a merge request exists.

**Recommendation.** Rename while empty of app code: `improvise/d-record` and `improvise/demo-funnel`, or keep the
names but put the slice in the first commit message and the MR title. Do not let A and C land on the same branch.

## 5. Demo data on its own branch, seeded from the map's ledger

**You chose:** the 44-run funnel as fixtures plus an idempotent seeder, guarded to `local`/`testing`.

**Pros.** It turns the map from a picture into a measurable baseline: QA can re-run the same 44 scenarios, and every
later claim ("environment failures down") is checkable against the same distribution. The environment guard means it
cannot run in staging by accident.

**Cons.** It hardcodes a snapshot — 44 rows with hand-written causes — which will be stale within a quarter and then
be quoted as if current. It also creates a second source of truth beside the database's own counts; if they disagree,
nobody knows which one is right. And the seeder has not actually been executed here (no `vendor/`, no `.env`), so its
first real run is still a checkpoint, not a certainty.

**What would make it wrong.** If the demo ledger becomes the KPI instead of a baseline, or if the seeder's cause text
is treated as the taxonomy rather than a workaround for two missing codes.

## 6. "Do D and A in parallel now, C next, B as a measured loop"

**You chose:** the order I recommended, with B deferred and instrumented.

**Pros.** It attacks the largest *defect* (39% environmental) before the largest *bucket* (48% waiting), and it puts
the cheapest, least reversible work first: the record. A needs eight infrastructure answers that cost nothing to
obtain and everything to guess.

**Cons.** B is the biggest single bucket, and deferring it means the queue keeps growing while A is built — the 15
parked runs will be 20 by the time the kit lands. A also depends on decisions that do not exist yet (server, SSL,
DNS, data), so "A now" is really "A's spec now"; if those answers take a month, the parallel track stalls at the
record.

**What would make it wrong.** If waiting-run age keeps climbing through Sprints 1–2. That is the trigger to pull S5
forward rather than finish the kit first.

## 7. Not answering the document-direction question (C-01)

**You chose:** to leave it open while the record and demo work went ahead.

**Pros.** It unblocked work that does not depend on the answer. D-519/D-520 and the ledger are correct either way.

**Cons.** It is the one **blocking** conflict. Until it is answered, the flow document still tells the PMO and clients
that a Medium ticket needs a change request, and no card may touch the CR path. Every week it stays open, someone new
reads the wrong rule — that is exactly how the document itself got written.

**What would make it wrong.** It already is, mildly: a document with a retired rule in it is in circulation now.

**Recommendation.** Answer it in one line: "doc is stale, rewrite to D-407" is the cheaper and more likely answer;
reversing D-407 is a product change that needs its own entry.

## 8. Three-language reporting on everything

**You chose:** Malay, English and Chinese versions of the reports.

**Pros.** The PMO reads Malay, the repository and code read English, and the Chinese set gives the wider team the same
artefact. The three-version rule is already a team convention at closure, so this is consistent.

**Cons.** Three copies of the same numbers drift the moment one is edited. Every number now has three places to be
wrong in, and the conflict register's counts are already the kind of thing that gets retyped rather than re-read.

**What would make it wrong.** If a translated number disagrees with the English source and nobody notices. The
convention (identical numbers, translators add no facts) is the only thing holding it together.

**Recommendation.** Keep one source per report and treat translations as derived; a diff of the numbers is a
five-minute check worth automating before any external release.

## 9. Verifying documents against the code before building anything

**You chose:** analysis first — the flow document against the tree, then the map against the tree.

**Pros.** It found 12 conflicts including one blocking, and it found that the dev-site kit has no code and no decision
entry. Building from either document as written would have reproduced a retired rule and a drawing.

**Cons.** It cost a full round before any code, and it produced documents rather than a change. It also sets a
precedent: every owner document now needs a code pass before it is trusted, which is work that scales with the number
of documents.

**What would make it wrong.** If the verification becomes the deliverable and the product never moves. The plan's
Sprint 1 exit criterion exists to prevent that.

## 10. Numbering this line from D-519 (my call, needing your ratification)

**I chose:** D-519/D-520 rather than re-using 419/420 or taking the next free number after the in-flight branch.

**Pros.** It respects TC-001's reservation, keeps the GitHub line's 419–518 block free, and does not force a renumber
of `feat/delivery-steps-journey` before its own review.

**Cons.** A jump from D-418 to D-519 looks like a hole or a mistake to anyone reading the file cold, and it silently
encodes a rule ("The GitLab line starts at 519") that no entry states except in passing.

**What would make it wrong.** If the GitHub line never fills 419–518, the gap is permanent noise. If it does fill them,
this was right.

**Recommendation.** Ratify it explicitly, or let the reserved block collapse and renumber both sides once.

## Summary

| # | Decision | Verdict |
|---|---|---|
| 1 | Separate project for the GitLab line | Keep — watch for brief drift |
| 2 | Build on GitLab, keep GitHub line | Keep — the D-419/420 collision is the canary |
| 3 | Personal PAT pasted in chat | **Change now** — project token or deploy key, rotate |
| 4 | Two branches from `main` | Keep — **rename before app code lands** |
| 5 | Demo data on its own branch | Keep — a baseline, not a KPI; first real run still pending |
| 6 | D+A now, C next, B measured | Keep — pull S5 forward if wait age climbs |
| 7 | Doc direction left open | **Answer now** — the only blocking item |
| 8 | Three-language reports | Keep — one source, derived translations |
| 9 | Verify documents against code first | Keep — but time-box it per document |
| 10 | Numbering from D-519 | Ratify or collapse the reserved block |

Two of these are worth acting on this week: **the token** (a credential that has been pasted twice is a liability
whose cost is unbounded) and **C-01** (a blocking conflict that is already in circulation). The rest are sound, with
the branch naming as the only thing that gets more expensive every day it is left alone.
