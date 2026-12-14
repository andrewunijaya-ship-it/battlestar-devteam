# TC-001 · SupportOS on the GitHub line — first delivery round

- project: supportos · issued 2026-12-08 · owner [Leader] (scope, arbitration); every card names its own owner
- repo: andrewunijaya-ship-it/unijaya-supportos (private, default `main`, HEAD `ecdae01`) · clone C:\Users\Admin\work\supportos
- branches `TC-001.<n>/<short-slug>` · one PR per card into `main`; no merge without [CR] approval and [QA] sign-off
- governing source this round: `docs/plans/github-development-and-merge-back.md` (2026-12-08)

## 1. Objective

Run SupportOS's ongoing development on the GitHub line without making the merge back into
GitLab expensive: same tree, same rules, one product. The owner gets a repository where a
change is a PR, gated by automation, demonstrable on the LAN, and mergeable into GitLab `main`
as an ordinary merge — a reviewer can watch it work at http://192.168.1.73:8080 and read its
evidence in the PR, while the GitLab pipeline stays untouched.

## 2. Binding constraints

1. **Frozen — `.gitlab-ci.yml`, `.gitlab/**`, `deploy.sh`, `CODEOWNERS`.** Not edited, not
   reformatted, not "fixed": the pipeline `include`s the private `ci-templates` at `v0.4.0`
   and needs `SUPPORTOS_DEPLOY_*_S1`, so a change here deploys itself to server 1.
2. **Production still deploys from GitLab.** This line produces PRs, not deployments. No card
   touches server 1, the systemd workers, root's crontab or the production database.
3. **When two documents disagree the newest dev-log entry wins:** `docs/STATUS.md` "Right now
   — live board" first, then `docs/DECISIONS.md` at the highest `D-` number. README handover,
   guides, `DATABASE.md` and `docs/archive/**` yield to both.
4. **`D-419`–`D-518` are reserved for this line.** Read the file's highest number at the
   moment of writing, never this brief's number. A GitLab collision is renumbered on the
   merge branch and the entry says so.
5. **`public/build` only by a real `pnpm run build`** with `VITE_FIREBASE_API_KEY`,
   `VITE_FIREBASE_AUTH_DOMAIN`, `VITE_FIREBASE_PROJECT_ID` present (D-415, D-117).
   `vite.config.js` refuses to build without them; GitLab runs no Vite build, so the guard
   cannot break the pipeline. Hashed assets are never hand-merged.
6. No secret in git, a PR body, a ticket, a chat line or a log; CI secrets are the only store,
   and a pasted value is a rotation event.

## 3. What already exists (verified 2026-12-08)

- **The complete tree is on GitHub**: `main` at `ecdae01`, 206 migrations, 93 models, ~5,560
  test methods. No PR yet. Branch protection is **not available** on this private repo (API
  403: "Upgrade to GitHub Pro or make this repository public"; `protected: false`), so plan
  §4.1 needs a decision — Pro, a ruleset, or a recorded waiver — before the first merge.
- **GitHub Actions** `.github/workflows/ci.yml`: job 1 Pint + PHPStan level 6 + PHPUnit on a
  MySQL 8.0 service; job 2 `pnpm run build`, gated on the three secrets. Mirrors GitLab's
  stages; deploy jobs stay on GitLab. Playwright is installed and configured
  (`playwright.config.js`, `tests/e2e/{critical-flows,journeys}.e2e.js`, `tests/a11y/*`) but
  runs in **no** CI; `test:a11y` is manual only.
- **Local demo, working:** http://192.168.1.73:8080 (LAN), http://100.88.83.15:8080
  (Tailscale); `/login` answers 200; break-glass sign-in `admin@supportos.test` / `password`
  (plus one account per internal role). MySQL 8.0.44 local, seeded with 3 clients, 4 projects,
  17 users, 16 tickets across all statuses, conversations, 6 knowledge articles, 2 agent runs
  with step timelines, 2 repair proposals, 3 change requests, SLA policies, project chat.
  Scripts in `demo/`: `start-demo.ps1`, `stop-demo.ps1`, `reset-demo.ps1`, `seed-demo-extra.php`.
- **Deliberately stubbed there, and staying labelled:** `AI_PROVIDER` unset → every AI seam
  answers from a deterministic stub; `GIT_DRIVER=stub` → synthetic commits;
  `QUEUE_CONNECTION=sync` → jobs run in the request; `AUTH_BREAKGLASS=true` → the password form
  is the only way in; `AGENT_ENABLED=false` → no run advances itself. None of it is a defect.

## 4. Cards

### TC-001.1 · Documentation truth pass — owner [Spec] · due 2026-12-15
One PR reconciling the three "state of the world" files with the tree, plus one deployment
story. Docs, `composer.json` and `environment.md` only.
- Every number measured this round (tables from `SHOW TABLES`, 206 migrations, 93 models,
  52 `app/Domain/` areas, ~5,560 test methods); the command used is named in the PR.
- `docs/STATUS.md`: the live board stays intact, only the sections under it are rewritten.
- `README.md` handover: latest decision D-418, open items after D-415–D-418, assets rule.
- `docs/guides/deployment.md` and `hostinger-deploy-checklist.md` marked historical, pointing
  at `CONTEXT.md`; npm → pnpm in `composer setup`/`dev` and `environment.md`.
- No code, config, pipeline or `public/build` change; `composer quality` green; one new
  decision entry for the pass.

### TC-001.2 · Split the two oversized classes — owner [Dev] · due 2026-12-22
`app/Domain/Tickets/TicketNextAction.php` (1,142 lines) and
`app/Http/Controllers/Web/TicketPageController.php` (1,009) extracted by concern — moves,
holds, gates, next-action derivation.
- Behaviour-preserving: no route, prop name, response shape, permission or next-action key
  changes; D-416/D-417/D-418 intact (Resolved still closes by itself; moves still sit in the
  step's own card).
- Characterization tests land first, in the same PR, before any extraction.
- Every resulting class under 400 lines; `composer quality` green; PHPStan level 6 with no
  baseline and no `ignoreErrors` additions.
- Any behaviour that must change stops here and returns to [Leader] as its own card with a
  decision number.

### TC-001.3 · A Playwright smoke journey inside the CI gate — owner [DevOps] · due 2026-12-18
One journey — sign in → open a ticket → next action/triage → repair review — as
`tests/e2e/smoke-journey.e2e.js`, run by `.github/workflows/ci.yml` against a migrated,
seeded MySQL 8.0 service. The a11y specs stay out (nightly, later).
- Passes locally against a fresh `supportos_test` through the repo's own Playwright config.
- Proven to bite: one deliberately failing run in the PR, its log in the body.
- No retry masking (retries ≤ 1, and a journey that needed one is reported, not hidden);
  deterministic seed; no dependency on the demo DB, port 8080 or the owner's machine.
- `.gitlab-ci.yml` untouched — GitLab gets no browser job. CI wall time under 15 minutes.

### TC-001.4 · Firebase web key restriction — owner [DevOps] · due 2026-12-12
Restrict the public Firebase web key in the Google Cloud console to
`https://supportos.unijaya.com`, `http://localhost:8080` and `http://127.0.0.1:8080`; no
wildcard.
- The restriction lists exactly those origins; a console read-back or screenshot is attached,
  never the key value. Google sign-in still renders on the production host; on the demo
  break-glass still works, and the demo README says which host is listed.
- Secret scanning carries an allow-entry noting the key is public by design; it stays in the
  bundle, not deleted.
- Pressing the change needs the owner's credentials: [DevOps] prepares the exact console
  steps, [Leader] asks the owner. Not pressed by the due date → the card reports blocked; it
  never closes silently.

### TC-001.5 · Demo hardening — owner [Dev] · due 2026-12-16
`demo/start-demo.ps1`, `stop-demo.ps1`, `reset-demo.ps1` made safe for someone who did not
write them.
- `reset-demo.ps1` refuses any database name but `supportos`, with a message, and is
  idempotent: two consecutive runs leave an identical seed.
- `start-demo.ps1` fails with a named cause on: port 8080 taken, MySQL down, wrong PHP, missing
  `APP_KEY` — no half-started state left behind.
- A health check (HTTP 200 on `/login` plus one DB query) reported by start and stop;
  `demo/README.md` covers start → verify → reset in ten lines or fewer.
- Seeded counts asserted and printed after a reset (3 clients, 4 projects, 17 users, 16
  tickets, 6 knowledge, 2 runs, 2 proposals, 3 change requests).
- Stub settings and their labels untouched; no `.env` copied anywhere.

**Round acceptance:** each card merged to GitHub `main` by PR with [CR] approval and [QA]
sign-off (three consecutive clean runs, each re-executing every gate); no frozen file in any
diff; `composer quality` green on `main` after the last merge; demo re-verified after TC-001.5.

## 5. Risks, ranked

1. **The two lines diverge quietly.** → Merge back on a calendar (every two weeks), each sync recorded.
2. **A stale `public/build` reaches production after merge-back, silently.** → The CI build job
   runs on every PR touching `resources/`, and [CR] checks `manifest.json` changed whenever a
   `.vue`/`.js` file did (D-117).
3. **`TicketNextAction` regresses the just-merged D-416–D-418 behaviour.** → Characterization
   tests first, no behaviour change in the same PR, [QA]'s three clean runs.
4. **A document wins an argument it should lose** (78 tables vs 206 migrations). → Precedence
   §2.3 restated in the PR template; TC-001.1 lands before any card citing a doc count.
5. **Decision-number collision with GitLab.** → Highest number read at write time; reserved
   range; renumber on the merge branch and say so.
6. **Playwright turns the gate red on infrastructure, not code.** → One seeded journey, a
   health-gated MySQL service, retries ≤ 1, flakes reported.
7. **The public Firebase key is "fixed" by deleting it.** → Restriction plus a scanner
   allow-note, decided once in TC-001.4.
8. **Demo behaviour read as production behaviour.** → The banner stays, the demo README names
   each stub, and no `.env` leaves this machine.

## 6. Next roles

[Spec] TC-001.1 · [Dev] TC-001.2 and TC-001.5 · [DevOps] TC-001.3 and TC-001.4 · [CR] reviews
every card · [QA] gates every card (three clean runs) · [Git] ships each branch and keeps the
07-git ship log · [Monitor] only if the owner asks at closure.