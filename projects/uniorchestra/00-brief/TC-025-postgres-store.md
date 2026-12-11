# TC-025 · P1(a): Postgres backend for jobs, leases and decisions

- slug: uniorchestra
- id: TC-025
- owner: [Dev] (opencode)
- raised: [Leader] 2026-12-10, owner decision **P1 = (a)** — "adopt Postgres before Phase 3"
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## The environment you have

A real Postgres 17.6 is running on this box, started by the Leader:

```
dsn    postgresql://postgres@127.0.0.1:55432/uniorchestra
psql   C:\Users\Admin\tools\pgportable\pgsql\bin\psql.exe
auth   trust (local only, loopback)
```

`psycopg` 3.3.10 is installed in `.venv`. **Do not** install a Postgres service or touch
`C:\Users\Admin\tools\pgportable` — the cluster is `persist_on_release` and shared with QA.

## Why this is one card and not a rewrite

`LeaseStore` and the job/decision writes are already behind protocols (CR r1 M-N2 forced them onto one
connection). SQLite cannot give `FOR UPDATE SKIP LOCKED` across processes, so "one execution per job"
is currently a probability. Postgres makes it a guarantee — but only for the three tables where
atomicity actually matters. Everything else (registry, settings, cursors) may stay on its current
store; do not migrate the world in this card.

## Scope

1. **`uniorchestra/stores/postgres.py`** — `PostgresLeaseStore` implementing the existing `LeaseStore`
   protocol plus job and decision writes, using `psycopg` (no ORM, no new abstraction layer):
   - `claim(...)` uses `SELECT ... FOR UPDATE SKIP LOCKED` inside one transaction; the lease row is
     returned or `None`, never a second claim on the same job.
   - `renew`, `complete`, `fail`, `expire` honoured; an expired lease is re-claimable exactly once.
   - decisions are appended **in the same transaction** as the job-state write (CR r1 M-N2 stays fixed).
   - the decision chain (`prev_hash`) is computed under the row lock, so two concurrent writers cannot
     fork the chain.
2. **Schema** — `uniorchestra/stores/schema_postgres.sql`: `jobs`, `leases`, `decisions` with the same
   columns/semantics as the SQLite tables, `UNIQUE` on the idempotency key, an index for
   `state, available_at`. `CREATE TABLE IF NOT EXISTS` so it is idempotent.
3. **Backend selection** — `UNIORCHESTRA_PG_DSN` (env) or `settings.store.dsn`:
   - set -> Postgres store;
   - unset -> SQLite store exactly as today (no behaviour change, no new requirement for a developer
     without Postgres).
   Never silently fall back from a *set but broken* DSN: fail fast with the DSN's host redacted.
4. **`python -m uniorchestra migrate --to postgres [--dsn ...]`** — applies the schema, then copies
   existing SQLite `jobs`/`leases`/`decisions` rows (id preserved, chain order preserved), and prints
   `migrated jobs=N leases=N decisions=N chain_ok=True|False`. Re-running is a no-op, not a duplicate.
   It must **verify the chain after copy** and refuse to report success if it broke.
5. **Tests** — `tests/test_postgres_store.py`, gated on `UNIORCHESTRA_PG_DSN`:
   - two stores on two connections, 20 parallel claims on 10 jobs -> exactly 10 winners, no job twice;
   - expired lease re-claimed exactly once;
   - 50 concurrent decision appends -> one linear chain, `verify_chain` passes;
   - migrate round-trip: seed SQLite, migrate, compare row counts and the chain.
   Local runs without the DSN must **fail the postgres tests loudly if the env names a DSN that is
   unreachable** — do not skip on connection error (a skip that hides a broken DB is how Phase 3 ships
   broken). Skipping when the env is simply absent is allowed.
6. **CI** — add a `postgres:17` service container to the existing workflow job and set
   `UNIORCHESTRA_PG_DSN` so the new tests execute on every push. Print the postgres test count in the
   log so a later reader can see they ran.

## Acceptance criteria

- AC1: 20-way concurrent claim yields exactly 10 winners on 10 jobs, proven with two independent
  connections (not threads over one).
- AC2: the decision chain stays linear under 50 concurrent appends, `verify_chain` True.
- AC3: migrate copies and verifies; a second run changes nothing.
- AC4: no DSN -> today's SQLite behaviour, whole existing suite green.
- AC5: CI runs the Postgres tests (quote the job log line with the count).
- AC6: `docs/dev-notes-TC-025.md` pastes the concurrency result and the migrate output.

## Out of scope

Registry/settings/cursors migration, connection pooling beyond a small pool, read replicas, backfill of
historical poller cursors.
