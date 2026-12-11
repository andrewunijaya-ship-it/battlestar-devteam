# TC-026 · P2(a): secret at rest + TLS entry

- slug: uniorchestra
- id: TC-026
- owner: [Dev] (opencode)
- raised: [Leader] 2026-12-10, owner decision **P2 = (a)** — "TLS + encrypted token before any non-loopback exposure"
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## State today

`settings` stores `gitlab.token` as plaintext in SQLite; the app is HTTP only; the session cookie has no
`Secure`. CR r6 called this the one thing it would not deploy past a localhost pilot. Owner answered
(a): fix before exposure.

## Scope

1. **Encrypted secret at rest** (`uniorchestra/secrets.py`)
   - `cryptography` Fernet is installed. Values marked secret are stored as
     `enc:v1:<base64>`; non-secret settings stay plaintext so the dashboard still reads them.
   - Key resolution, in order: `UNIORCHESTRA_SECRET_KEY` (Fernet key), then `data/.secret.key`
     (created 0600-equivalent on first use with `os.urandom(32)`), else refuse to start **only when** a
     secret already exists that cannot be decrypted.
   - Never log, print or return the key or the plaintext; the existing `token_masked` behaviour stays
     the only external rendering.
2. **Migration of existing rows** — `python -m uniorchestra secrets encrypt` re-encrypts plaintext
   secrets in place (idempotent: `enc:v1:` rows are skipped), prints `encrypted=N already=N`, and
   verifies by reading each value back.
3. **Decryption failure is explicit** — wrong key -> `SecretsError("cannot decrypt settings value 'gitlab.token'; wrong key or foreign database")`, not a blank token or an `AttributeError`.
4. **TLS entry** — `serve --tls-cert PATH --tls-key PATH` passes cert/key to uvicorn; when TLS is
   active:
   - session cookie gains `Secure` (and `HttpOnly`, `SameSite=Lax` stays);
   - responses carry `Strict-Transport-Security: max-age=31536000`;
   - `http://` requests to the TLS port are not silently accepted (uvicorn handles it; document it).
   Without the flags, behaviour is byte-identical to today.
5. **Docs** — README section "Exposing this beyond localhost": TLS flags, reverse-proxy note, key
   handling, what the encrypted-at-rest guarantee does and does not cover (a stolen key file plus the DB
   is a full compromise; say so).
6. **Tests** (`tests/test_secrets.py`, `tests/test_tls.py`)
   - after `secrets encrypt`, the raw DB bytes contain neither the token nor `glpat-`;
   - round-trip decrypt returns the original value;
   - wrong key raises the explicit error;
   - `enc:v1:` values are skipped by a second run;
   - with `--tls-cert/--tls-key` the Set-Cookie has `Secure` and HSTS is present; without them neither.

## Acceptance criteria

- AC1: `grep -a glpat- data/*.db` returns nothing after migration.
- AC2: the app still renders `token_set`/`token_masked` and can call GitLab.
- AC3: wrong key produces the explicit error, not a silent empty token.
- AC4: TLS flags produce a Secure cookie + HSTS; absence of flags changes nothing.
- AC5: full suite green including the Postgres tests from TC-025.
- AC6: dev notes paste the grep result and the two header/cookie assertions.

## Out of scope

Key rotation UI, KMS/DPAPI store, per-tenant keys, mTLS.
