# Decision briefing — SupportOS on GitHub

Date: 2026-12-08 · Source commit: a322f66 · Audience: owner and delivery team

## Why this briefing

6 decisions were taken so development can continue on GitHub without moving the
production deployment off GitLab. They are on one page so the team acts on the
same facts.

## Decisions

1. GitLab stays the deploy source. GitHub is the development line. Merge back by
   merging GitHub into GitLab; never rewrite GitLab history.
2. Frozen on this line: `.gitlab-ci.yml`, `.gitlab/**`, `deploy.sh`,
   `CODEOWNERS`, and any hand-edited file under `public/build`.
3. When documents disagree, the newest dev log wins: the STATUS "Right now"
   board first, then the highest decision number. D-418 is the newest entry.
4. New decision numbers are reserved from D-419 to D-518 and appended. A
   collision found at merge-back is renumbered and noted, never edited in place.
5. CI runs on GitHub for every push and pull request: Pint, PHPStan level 6, the
   suite on MySQL 8.0, and a Vite build when the Firebase secrets exist. 11 tests
   in 5 classes fail at HEAD and are quarantined; card TC-001.6 removes the
   quarantine.
6. The local demo is a demonstration, not a deployment: AI stubs, stub git
   driver, synchronous queue, break-glass login, seeded data only.

## Open decisions (owner)

1. GitHub Pro or a written waiver: branch protection and rulesets answer 403 on
   a private repository without it. Until then, main is guarded by CI and policy.
2. Order of work: fix the 11 tests first (TC-001.6), or start the documentation
   pass (TC-001.1) in parallel.
3. Whether large binaries, the 38 MB of landing-page video, stay in git.

## Evidence

- Commit a322f66; CI run 48047870601 green in 19m 33s.
- Demo reachable at 192.168.1.73:8080 on the LAN.

## Next step

The owner answers the 3 open decisions; [Dev] and [QA] start TC-001.6.
