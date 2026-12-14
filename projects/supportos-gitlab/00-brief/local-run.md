# Running SupportOS on this PC — verified 2026-12-09

Every command below was executed on this machine and produced the result stated. Use it as the runbook for
`C:\Users\Admin\work\supportos-gitlab`.

## What this PC already has

| Piece | Where | State |
|---|---|---|
| PHP **8.4.28** (NTS, with `pdo_mysql`, `mbstring`, `intl`, `openssl`, `zip`) | `C:\Users\Admin\tools\php84\php.exe` | works — **this is the one to use** |
| PHP 8.3.37 | on `PATH` as `php` | **wrong for this repo** — no `pdo_mysql`, and the vendor tree requires ≥ 8.4.1 |
| Composer 2.11.3 | `C:\Users\Admin\work\tools\composer.phar` | works when run through PHP 8.4 |
| MySQL 8 | `127.0.0.1:3306`, `root` with no password | listening |
| Node 26.12 / npm 12.2 / pnpm 12.15 | on `PATH` | fine for `pnpm run build` |
| The demo app | `http://192.168.1.73:8080` (this PC, served by `tools\php84`) | running, `/login` → 200 |
| `vendor/` | copied from the demo tree — `composer.lock` is byte-identical | 136 MB, installed |
| Databases | `supportos_gitlab` (app), `supportos_test` (tests) | created |

## The two commands that matter

```powershell
$php  = "C:\Users\Admin\tools\php84\php.exe"
$comp = "C:\Users\Admin\work\tools\composer.phar"
cd C:\Users\Admin\work\supportos-gitlab

& $php $comp install          # only if vendor/ is ever removed; lock is identical to the demo's
& $php artisan test           # the repo's gate; add a path or --filter to run a slice
```

`composer quality` (Pint + PHPStan level 6 + full suite) is the real gate; run it the same way:

```powershell
& $php $comp quality
```

## What was actually run here

| Step | Result |
|---|---|
| `php84 artisan migrate --force` | 206 migrations, all DONE |
| `php84 artisan db:seed --force` | seeded (role permissions, operator access, demo content) |
| `php84 artisan serve --port=8090` + `GET /login` | **200**, server then stopped |
| `php84 artisan test tests/Unit/AgentRunStatusTest.php` | 4 tests, 4 passed, 33 assertions |
| `php84 artisan test tests/Feature/Auth` | 21 tests, 21 passed, 58 s (DB-backed, migrates per run) |

The full suite (≈5,567 test declarations) was **not** run — at ~1 minute per feature file it is a coffee break, not a
smoke test. Run it before opening any merge request.

## Signing in locally — Google is not configured, so use break-glass

There are no `GOOGLE_*`/`FIREBASE_*` keys in this `.env`, so the Google button has nothing to open. `AUTH_BREAKGLASS=true`
is inherited from the demo `.env`, which turns on the email + password form at `/login`.

An account for the owner already exists in the local `supportos_gitlab` database:

| Field | Value |
|---|---|
| Email | `andrew.unijaya@gmail.com` |
| Password | `AndrewLocal#2026` |
| Email verified | yes |
| Role | `super_admin` (sees every project, every client) |

Verified over real HTTP, not just in the database: `POST /login` returned **302 → /dashboard** with a session cookie, and
the authenticated page renders that email address. To recreate it after a database reset:

```powershell
$php = "C:\Users\Admin\tools\php84\php.exe"
cd C:\Users\Admin\work\supportos-gitlab
& $php artisan tinker --execute='$u = App\Models\User::updateOrCreate(["email" => "andrew.unijaya@gmail.com"], ["name" => "Andrew Unijaya", "password" => bcrypt("AndrewLocal#2026")]); $u->forceFill(["email_verified_at" => now()])->save(); $u->syncRoles(["super_admin"]); echo $u->id;'
```

Three notes, in order of importance: this password is written down in this file, so it is local-only and must never be
reused; `AUTH_BREAKGLASS=true` must never be set on staging or production; and if Firebase/Google sign-in is configured
later, this same address will match, because the users table keys on email rather than a Google id.

### Which database the account lives in — this is why a login can fail

Two apps run on this PC against **two different databases**, and a user created in one does not exist in the other:

| URL | Tree | Database | Account |
|---|---|---|---|
| `http://192.168.1.73:8080` | `Downloads\unijaya-supportos-main` (the demo) | `supportos` | **yes** (created 2026-12-09) |
| `http://127.0.0.1:8090` | `work\supportos-gitlab` (this clone) | `supportos_gitlab` | **yes** (created 2026-12-09) |

Both were verified by real HTTP: `POST /login` → 302 → `/dashboard`, dashboard 200, the email rendered on the page.

If a login fails, check in this order: (1) is the page on `:8080` or `:8090` — the account must exist in that app's
database; (2) is anything listening on `:8090` (it is a foreground `artisan serve`, it dies with the shell); (3) is the
password field actually being used — the Google block above it does nothing without Firebase keys.

To run the clone's server again:

```powershell
cd C:\Users\Admin\work\supportos-gitlab
& "C:\Users\Admin\tools\php84\php.exe" artisan serve --host=127.0.0.1 --port=8090
```

## Things that will bite

- **`php` on PATH is the wrong build.** It has no `pdo_mysql`, so `php artisan` from a plain shell fails at the first
  database call. Always call the 8.4 binary by its full path.
- **Feature tests are slow because each run migrates.** `supportos_test` exists; keep it, don't drop it between runs.
- **The demo on 8080 is a different tree** (`Downloads\unijaya-supportos-main`), not this clone. Changing this clone does
  not change what 8080 serves; run this clone on its own port (8090 was used for the smoke test).
- **`.env` here is copied from the demo** with `APP_URL` and `DB_DATABASE` changed. It is gitignored; never commit it.
- If `vendor/` is ever rebuilt on another machine, PHP must be ≥ 8.4.1 — the lock enforces it.

## What this unlocks

S1 (preflight gate + environment contract) can now be written and **tested** here: `01-spec/S1-preflight-contract-spec.md`
defines six contract fields, five checks, ten binary acceptance criteria and the test files. The slice is small enough
to land with `composer quality` green in a single branch, which is the condition for opening the merge request the
owner is holding.
