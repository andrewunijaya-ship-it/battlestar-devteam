# UniOrchestra — code review round 8 of `6a42b99..72d997a`

`TC-023R8` · [CR] · 2026-12-10 · target `C:\Users\Admin\work\uniorchestra` @ `72d997a`, read-only
Rounds 1-7: `2026-12-10-code-review.md`, `…-r2.md` … `…-r7.md` (r7: 1 BLOCKER / 5 NIT @ `6a42b99`)
Normative sources: `00-brief/decisions-2026-12-10.md` **D16** (R1/R2/R3), `00-brief/TC-023G-b7-1-m6-6.md`,
`01-spec/uniorchestra-spec.en.md`, `00-brief/gap-register.md`

## Verdict

**APPROVED — 0 BLOCKER / 0 MAJOR / 2 new NIT (non-blocking). B7-1 closed, M6-6 closed, M6-5 closed,
N7-1/3/4/5 closed. `72d997a227c0e3dc87b488941706c1c32b09ec09`** is the sha I hand to QA.

Everything the card asked for was reproduced on my own registries, and the two-account fixture the
r7 report demanded fails on `6a42b99` and passes here. Nothing in this range needs another round.

Line numbers are at `72d997a`.

---

## 1. Scope and evidence

| Item | Value |
|---|---|
| Range reviewed | `6a42b99..72d997a` — 8 files, +316 / −28 (`git diff --stat`) |
| Product code | `gitlab_write.py` (+113/−…), `projects.py` (+12), `reporting.py` (+13), `settings_store.py` (+21) |
| Tests | `test_gitlab_write.py` (+130), `test_report_and_export.py` (+27), `test_settings.py` (+21) |
| CI | `.github/workflows/ci.yml` (+7/−1) |
| Suite run by [CR] | `PYTHONPATH=. ./.venv/Scripts/python.exe -m pytest tests/ -q -rs` → **460 passed, 1 skipped, 1 warning, 46.64 s**, exit 0 |
| Skip | `tests/test_report_and_export.py:341` — `symlinks are not available on this platform` (covered by CI, §6) |
| Pre-fix worktree | `6a42b99` checked out in scratch, new test file copied in, removed after the run (`git worktree list` back to one entry) |
| My probes | 2 scripts, `…\hermes\cache\scratch\cr_r8\probe_b71.py` and `probe_nits.py`; every transcript below is my own run |
| Dev note | `docs/dev-notes-TC-023G.md` (in `8479f17`, one commit past the reviewed sha) read **after** the reproductions, to compare claims |
| Secret scan of the diff | no `glpat-`/token literal in the added lines |
| Working tree | clean at `72d997a`; I wrote nothing into the product clone |
| Out of scope per the task | earlier rounds are not re-reviewed; carried items are listed by id in §8 |

The reviewed commit is `72d997a`; `8479f17` on top is dev notes only (1 file, 127 insertions) and changes
no product code or test — the sha I approve is the code sha, which is also the sha CI ran.

---

## 2. The card's questions, answered

| # | Question | Answer |
|---|---|---|
| 1 | B7-1 two-account collision | **Closed, reproduced both directions.** Host-scoped join, ambiguity 409 with zero calls, fixture exists and fails on `6a42b99`. §3 |
| 2 | M6-6 `_send` | **Closed.** `https://…`, `//…`, off-prefix and scheme-less relative values refused before any transport call; the token never reaches a foreign host. §4 |
| 3 | M6-5 attribution | **Closed — the live path stamps the linked account's username.** `__main__.py:92` → `settings_store.py:81-94`, written on first link at `projects.py:69-77`. Measured on this node's live DB. §5 |
| 4 | N7-1 / N7-3 / N7-4 / N7-5 | **All four closed**, each measured directly. §5 |
| 5 | Does a POSIX job execute the symlink test? | **Yes.** Job `test` on `ubuntu-latest`, step `POSIX symlink refusal test executes (must not skip)`, run `48532382413` → `1 passed`. §6 |

---

## 3. B7-1 — CLOSED, reproduced on my own registry

`gitlab_write.py:214-256` (`_project`): the lookup is now
`SELECT p.* FROM projects p JOIN accounts a ON a.id = p.account_id WHERE a.host = ? AND p.gitlab_id = ?`
(`:225-229`), `len(rows) > 1` raises 409 naming every `path_with_namespace` (`:236-244`), and the
active / archived / opt-in guards (`:246-256`) run on that one host-scoped row. The host comes from
`_configured_host` (`:143-154`): `settings.gitlab.host`, else the client's host, `rstrip("/")`.

My registry — two accounts, identical `gitlab_id 7`, **host B's project inactive** and not opted in:

```
[A1] settings host https://gitlab.alpha; resolved row = 'acme/seven-a' account_id=1 active=1
[A2] ensure_branch(7) -> created=True calls=[('POST', 'gitlab.alpha', '/api/v4/projects/7/repository/branches')]
[A2] PASS
[A2] host B row (inactive, not opted in) never consulted: resolved account_id 1 != 2
[A3] host B refused status=403: project beta/seven-b is inactive; writes refused | calls=[]
[A4] host B refused status=403: project beta/seven-b is not opted in for writes; enable 'allow merge requests' on /projects first | calls=0
[A5] host B opted in -> created=True calls=[('gitlab.beta', '/api/v4/projects/7/repository/branches')]
[A5] host A calls stayed at 1; host B project used: True
[A6] trailing-slash settings host resolved to 'beta/seven-b'
[A7] unknown id refused status=404: project with GitLab id 4242 is not registered for host https://gitlab.beta
```

- **Request goes to the configured host's project:** `[A2]` — one call, to `gitlab.alpha`, path
  `/api/v4/projects/7/repository/branches`, and the resolved row is `acme/seven-a` (account 1).
- **The other host's row is never consulted for guards:** `[A2]` succeeds although host B's row for the
  same number is **inactive**; `[A3]`/`[A4]` show B's own writer refused on B's own flags, naming
  `beta/seven-b`.
- **Ambiguous same-host match (corrupt registry):** 409, message names both paths, zero calls.

```
[B1] ambiguous -> status=409 msg=project with GitLab id 7 is ambiguous on host https://gitlab.alpha: acme/seven-a, acme/seven-a-copy calls=[]
```

**The two-account fixture is in the suite** and goes through the product's own link path
(`projects.link_account` twice, both hosts holding `gitlab_id 7`):

- `tests/test_gitlab_write.py:187` `_seed_two_hosts_with_gitlab_id_7`
- `tests/test_gitlab_write.py:207` `test_project_resolution_is_host_scoped_for_a_colliding_gitlab_id`
- `tests/test_gitlab_write.py:248` `test_same_host_duplicate_gitlab_id_is_409_with_zero_calls`

**It fails on `6a42b99`.** The new test file dropped into a `6a42b99` worktree:

```
FAILED tests/test_gitlab_write.py::test_project_resolution_is_host_scoped_for_a_colliding_gitlab_id
FAILED tests/test_gitlab_write.py::test_same_host_duplicate_gitlab_id_is_409_with_zero_calls
FAILED tests/test_gitlab_write.py::test_send_refuses_absolute_protocol_relative_and_off_prefix_urls
FAILED tests/test_gitlab_write.py::test_opted_in_answers_false_without_an_optin_row
4 failed, 18 deselected, 1 warning in 0.67 s
```

The same fixture shape (`gitlab_write from: …\base-6a42b99\uniorchestra\gitlab_write.py`) shows the
r7 defect itself — host B's row inserted first and opted in, host A's row not opted in, writer built
for host A:

```
[C1] PRE-FIX: created=True on host gitlab.alpha path=/api/v4/projects/7/repository/branches (host A project is NOT opted in)
[C1] DEFECT PRESENT
```

and on `72d997a`, same registry, the same call:

```
[C1] PRE-FIX refused status=403: project acme/seven-a is not opted in for writes; enable 'allow merge requests' on /projects first calls=0
```

A branch created on host A's project, authorised by host B's opt-in row, is exactly B7-1; it no longer
reproduces. `scripts/repro_tc020.py` still runs green on this sha (mock GitLab, all 10 stages).

---

## 4. M6-6 — CLOSED, and the token cannot leave the configured host

`gitlab_write.py:156-190` (`_send`): `urlsplit` first, any non-empty scheme or netloc refused (`:164-166`),
`parsed.path` must start `/api/v4` (`:169-172`), the `/api/v4` prefix is stripped so the existing
`host/api/v4` base still applies, the built request URL is checked against `_configured_host`
(`:183-187`) **before** `send`, and `GitLabWriteError` is re-raised untouched so a refusal is never
re-wrapped as a transport failure. `_existing_file`, `_write_file`, `_branch`'s callers, `find_mr`,
`_duplicate_response` and `open_mr` all now pass the `/api/v4/...` form (`:298,317,342,426,468,474,536`);
`grep` finds no other caller of `_send`, and `poller.py:116-118` uses the read-only `get_response`, not
the writer's choke point.

My transport records `(method, host, path, headers)` for every request that actually leaves:

```
[D1] 'https://evil.example/collect' -> status=400 msg=refusing non-path GitLab URL 'https://evil.example/collect' transport_calls=0
[D1] '//evil.example/collect' -> status=400 msg=refusing non-path GitLab URL '//evil.example/collect' transport_calls=0
[D1] 'http://gitlab.alpha/api/v4/user' -> status=400 msg=refusing non-path GitLab URL 'http://gitlab.alpha/api/v4/user' transport_calls=0
[D1] '/projects/11/repository/branches' -> status=400 msg=refusing GitLab path '/projects/11/repository/branches': must start with /api/v4 transport_calls=0
[D1] 'projects/11/repository/branches' -> status=400 msg=refusing GitLab path 'projects/11/repository/branches': must start with /api/v4 transport_calls=0
[D2] transport ever saw a foreign host: False (calls=0)
[D4] legit call host=gitlab.alpha path=/api/v4/user token_header=glpat-...oken new_calls=1
[D5] client on another host refused status=400: refusing to send a write outside the configured host 'https://gitlab.alpha' calls=0
```

`[D5]` is the residual hole the r7 report did not name: a writer whose **client** points at host B while
`settings.gitlab.host` is host A now refuses instead of sending B's host the A-scoped request. Fail-closed,
zero calls.

Suite proof: `tests/test_gitlab_write.py:281` asserts all three shapes raise and `mock.calls == []` per shape.

---

## 5. M6-5 attribution and the four nits — all closed

### M6-5 — CLOSED: the live path stamps the linked account's username

- `uniorchestra/__main__.py:92` — `actor = settings_store.operator_name(conn)`, stamped into the job at
  `:101` and merged into every persisted row at `:122` (`inputs.setdefault("actor", actor)`).
- `uniorchestra/settings_store.py:81-94` — returns `settings.operator.name`; otherwise the
  `accounts.username` whose `accounts.host` equals the configured `gitlab.host`
  (`ORDER BY linked_at DESC, id DESC LIMIT 1`), and only then the constant.
- `uniorchestra/projects.py:69-77` — `link_account` writes `accounts.username` into `operator.name` on
  first link (`commit=False`, same transaction as the account and project rows), and never overwrites a
  value that is already set.

Measured against this node's own registry (a copy of `data/uniorchestra.db`, never written):

```
[M6-5] settings operator.name = ['haryatimoktar']
[M6-5] accounts = ['haryatimoktar'] | gitlab.host = ['https://gitlab.com']
[M6-5] operator_name(live db) = haryatimoktar
[M6-5] operator_name(live db, key deleted) = haryatimoktar
```

So it is no longer a constant, and a pre-existing registry that never stored the key still resolves to
the account username. **M6-5 is closed as "not applicable at this sha"** — with the stronger form: the
code now derives the label rather than relying on a manual setting.

### Nits

- **N7-1 — closed.** `gitlab_write.py:550-557` resolves with `require_optin=False` and answers
  `project_optin(...) is not None`. Measured: `opted_in without a row -> False` (0 calls),
  `with a row -> True` (0 calls), unknown id → `404 project with GitLab id 999 is not registered for host https://gitlab.example`.
  Test `tests/test_gitlab_write.py:298`.
- **N7-3 — closed.** `reporting.py:89-90` refuses a directory before `open`. Measured:
  `[N7-3] --out <existing dir> exit=2` with `refusing --out '…\cr_r8_out_dir': it is a directory` on stderr
  — no traceback, exit 2. Test `tests/test_report_and_export.py:353`.
- **N7-4 — closed.** `reporting.py:79-88` refuses `f"{db}-wal|-shm|-journal"` on realpath comparison.
  Measured, with the sidecars already present from WAL mode (so "exists" is not evidence of a write):
  ```
  [N7-4] --out db-wal exit=2 pre_existing=True sidecar_changed=False db_sha_unchanged=True
  [N7-4] --out db-shm exit=2 pre_existing=True sidecar_changed=False db_sha_unchanged=True
  [N7-4] --out db-journal exit=2 pre_existing=False sidecar_changed=False db_sha_unchanged=True
  [N7-4] --out db.bak exit=0 (not a sqlite sidecar name)
  ```
  Test `tests/test_report_and_export.py:366` (parametrised over the three suffixes).
- **N7-5 — closed.** `gitlab_write.py:85-90`: `status=429 write budget for this run exhausted (1 of 1); refusing ensure_branch`
  with 0 transport calls for the second write. `test_write_cap_is_enforced_and_names_the_cap` now asserts
  the injected-budget wording.

---

## 6. CI — the symlink test executes on a POSIX runner

`.github/workflows/ci.yml:11-25`: one job, `runs-on: ubuntu-latest`, Python 3.12, full suite with `-rs`,
then an explicit step named `POSIX symlink refusal test executes (must not skip)` that runs
`tests/test_report_and_export.py::test_out_symlink_to_db_is_refused`.

Real run, not the dev note — `gh run view 48532382413` (workflow `ci`, head `72d997a2`, conclusion `success`):

```
JOB: test | success | 2026-12-10T11:08:50Z -> 11:09:19Z
  steps: … ('Full suite','success'), ('POSIX symlink refusal test executes (must not skip)','success'), …
```

and the log of that run:

```
test  Full suite            461 passed, 1 warning in 14.11s
test  POSIX symlink refusal test executes (must not skip)
      python -m pytest -q -rs tests/test_report_and_export.py::test_out_symlink_to_db_is_refused
      .                                                                    [100%]
      1 passed, 1 warning in 0.06s
```

461 = my local 460 passes + the one test that skips on this Windows box, so the count corroborates the
execution. D16 R2's resolution path for QA is therefore real: cite **run `48532382413`, job `test`,
step `POSIX symlink refusal test executes (must not skip)`, `1 passed`** when recording the local skip as
a CONDITION. The docs commit `8479f17` re-ran the same workflow (`48532547585`, success) with an
unchanged workflow file.

**N8-2 (new, NIT):** the step would also pass if the test *skipped* — pytest exits 0 on a skip, and the
step name is a promise the command does not enforce. A one-line guard (`… -q -rs … && ! grep -q 'skipped'`)
or `--strict-markers`-style fail-on-skip plugin makes the name true. Not blocking: the run above shows
`1 passed`, so the claim is currently real.

---

## 7. New nits from this round (non-blocking)

- **N8-1** `gitlab_write.py:169` — the prefix test is a string prefix, so `/api/v4/../../etc/passwd` and
  `/api/v4x/projects/11` pass it; measured:
  ```
  [D3] '/api/v4/../../etc/passwd' -> sent host=gitlab.alpha path=/etc/passwd
  [D3] '/api/v4x/projects/11' -> sent host=gitlab.alpha path=/api/v4/x/projects/11
  ```
  Both stay on the **configured host** with the token, so M6-6's credential-leak class is not reopened —
  and no caller builds such a path (`_send` arguments are `f"/api/v4/projects/{int}/…"` only). Fix when
  convenient: `parsed.path == "/api/v4" or parsed.path.startswith("/api/v4/")`, and reject `.`/`..`
  segments.
- **N8-3** `gitlab_write.py:143-154` — the host key is compared as an exact string (case-sensitive,
  scheme-sensitive). A relink with `https://GitLab.com` or `http://…` creates a second account row and
  the configured-host lookup then answers 404. Fail-closed and clearly messaged, but a normalise-on-write
  (lowercase scheme+host) would keep one registry per host.
- **N8-4** `gitlab_write.py:550-557` — `opted_in()` now answers `False` for a missing opt-in row but still
  raises 403 for an inactive or archived project; the docstring reads as a boolean query. Cosmetic, no caller.

---

## 8. Carried from earlier rounds — status only, not re-reviewed

| Id | Where | Status at `72d997a` |
|---|---|---|
| N7-2 | `gitlab_write.py:227-236` (`ensure_branch` `ref`) | **Open** — `ref` still skips `_branch()` and defaults to `"main"`; not in this card's list. |
| M-N5 | `orca/server.py` `_load_state` | Open, untouched by this range. |
| M-N7 | `db.py:94-140` | Open, untouched. |
| M-N8 | `decisions.py:50-51` | Open — the orca heartbeat path still lacks the `BEGIN IMMEDIATE` pattern `set_write_optin` gets right. |
| M-N9 | `orca/queue.py` | Open, unchanged. |
| M-N10 | `acceptance-matrix.md`, `gap-register.md` | **Open** — TC-023G adds no matrix row (its AC map is in the dev note, not the matrix). QA still grades against the card. |
| M-N11 | `app.py:46-56` | Open — settings/opt-in routes CSRF-guarded but reachable over plain HTTP. |

`__main__.py:284` still picks the resync account with `ORDER BY linked_at DESC LIMIT 1` and no host
filter; that is the same "oldest row" habit B7-1 was about, on the **read** path (`sync` command). Not a
write authorisation, so not a blocker here — noted for the next phase rather than carried as an id.

---

## 9. Limits — what I did not do

- No real GitLab. Every write went through a recording `MockTransport`; `haryatimoktar/hello-world` was
  not touched (read-only role, no write-scoped token).
- The live attribution check reads a **copy** of `data/uniorchestra.db`; I did not drive the running UI
  to a job and read the rendered actor back.
- The symlink test was not executed on this host (it cannot be); the CI run id is my evidence, and I did
  not re-run the workflow myself — I read run `48532382413` and its log through `gh`.
- Path-level symlink containment (r7 §6) is now covered by CI on POSIX, but I did not read that test's
  assertions this round — that was r7's subject, and this round's task was the write path.
- Docs were read after the reproductions; I did not re-review `8479f17` as code (it is notes only).

---

## 10. Hand-off

```
[CR] APPROVED - 0 blocker / 0 major / 2 new nits - sha 72d997a227c0e3dc87b488941706c1c32b09ec09
```

**For [QA]** — grade `72d997a227c0e3dc87b488941706c1c32b09ec09`. Two things to carry:
B7-1/M6-6/M6-5 and N7-1/3/4/5 are closed with the evidence in §3-§5; the local symlink skip remains a
`CONDITION` and is resolved by CI run `48532382413` (job `test`, `1 passed`) per D16 R2. Re-derive the
two-account refusal yourself — it is the fixture this round exists for.

**For [Dev]** — nothing blocking. If a batch is convenient: N8-2 (make the CI step fail on a skip), N8-1
(segment-exact `/api/v4` prefix), N8-3 (normalise the host key). N7-2 and the M-N5/7/8/9/10/11 carried
items stay out of this branch — they need their own card.

**For [Leader]** — D16 R1/R2/R3 are satisfied on this sha: B7-1 fixed rather than documented,
M6-6 closed, M6-5 closed as "already real, now derived", symlink executed in CI. The one thing left for
you is bookkeeping: the matrix/gap register still has no TC-023G row (M-N10), and D16's executed-evidence
line should be updated to name run `48532382413` as the code-sha run.

I fixed nothing in this range: the two nits are [Dev]'s file edits, not review-time patches.

[CR] APPROVED - 0 blocker / 0 major / 2 new nits - sha 72d997a227c0e3dc87b488941706c1c32b09ec09
