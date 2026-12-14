# Decision conflict register — SupportOS on GitHub

Date: 2026-12-08 · Source commit: a322f66 · 13 conflicts

Resolution rule, from the newest dev log: the STATUS "Right now" board first,
then the highest decision number, then README, then guides and archive (D-123).
A conflict marked OPEN needs the owner; SETTLED needs only execution.

C1. Suite green vs 11 failing tests — STATUS says 1,781 / 1,781 and CLAUDE.md
agrees; CI run 48047870601 shows 11 failures in 5 classes. The measurement wins,
so those 5 classes are quarantined and card TC-001.6 removes the quarantine.
OPEN: accept the quarantine, or stop feature work until the suite is green.

C2. Documented size vs measured size — the STATUS shape table says 31 domain
areas, 63 models, 95 migrations; the tree has 52, 93, 206. The board is current,
the table is not. SETTLED: card TC-001.1 rewrites the table from measured output.

C3. CLAUDE.md vs the decision log — CLAUDE.md says D-001…D-143 and names 10
domain areas; the log ends at D-418 and the tree has 52. CLAUDE.md is frozen by
the owner, so the numbers stay wrong on purpose. OPEN: keep the freeze, or allow
1 narrow edit.

C4. PHP 8.3 vs PHP 8.4.1 — composer.json requires ^8.3 and D-002 says 8.3;
composer.lock needs ≥8.4.1 and the server runs php8.4. The lock and the server
win; the demo runs 8.4. SETTLED: card TC-001.1 raises the composer constraint.

C5. npm vs pnpm — package.json pins pnpm 11.17.0; composer.json setup and dev
call npm. pnpm wins, because CI and the README use it. SETTLED: card TC-001.1
aligns the scripts.

C6. Two deployment stories — docs/guides/deployment.md and
hostinger-deploy-checklist.md describe Hostinger and a staging branch; CONTEXT.md
and production describe server 1 and GitLab main. CONTEXT wins; the guides are
historical. SETTLED: card TC-001.1 marks them.

C7. Postgres vs MySQL — docker-compose.yml starts Postgres with pgvector;
production is MySQL 8 and there is no vector database. The compose file is not
the live setup. OPEN: keep it with a warning, or delete it.

C8. public/build ignored vs committed — .gitignore ignores /public/build/*;
D-117 requires the built assets in git. The negations in .gitignore are the rule:
assets are committed and rebuilt, never hand-merged. SETTLED: a briefing note.

C9. Build gate vs skipped build — D-415 refuses a build without Firebase keys;
the CI build job is skipped when the secrets are absent, so a green run can mean
unbuilt assets. Both are honest; together they are a hole. OPEN: add the 3
secrets to CI, or check the manifest by hand on every UI change.

C10. Branch protection — the plan requires a protected main; GitHub returns 403
for protection and rulesets on a private repository without Pro. Until then main
is guarded by CI and policy. OPEN: GitHub Pro, or a written waiver.

C11. CI green vs deployable — GitHub CI runs tests only; deployment runs from
GitLab, whose pipeline includes private templates at 0.4.0. Deploy stays on
GitLab and the merge-back plan governs. SETTLED: a rule, no action.

C12. Decision numbers across two lines — the log is append-only and has
collided before (D-325 was reused; the second entry became D-345); this line
reserves D-419…D-518. The reservation wins; collisions are renumbered at
merge-back and noted. OPEN: accept the reservation, or use a G- prefix instead.

C13. Scheduler user — the scheduler runs from root's crontab; the deploy rule
says artisan and git run as devops. This is a known defect, card 2.4. OPEN:
schedule the move to the devops crontab.

## What the owner is being asked

8 of the 13 are OPEN. The 3 that change the shape of the work:

1. C1: quarantine now, or fix the 11 tests first.
2. C10: pay for GitHub Pro, or accept a written waiver.
3. C9: add the Firebase secrets to CI, or keep the build job skipped.

The rest are small: C3 (freeze), C7 (compose file), C12 (numbering), C13
(crontab).
