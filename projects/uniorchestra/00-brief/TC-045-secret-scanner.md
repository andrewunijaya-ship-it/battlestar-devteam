# TC-045 · Stop the secret scanner flagging code identifiers

- slug: uniorchestra, id: TC-045, owner [Dev]
- raised [Leader] 2026-12-11 — `tests/test_docs_no_secrets.py` failed on `2b7ac56`
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## The failure

```
Failed: secret-like string(s) in docs/README; redact them:
docs/dev-notes-TC-043.md:41: test_module_imports_in_a_fresh_interpreter
docs/dev-notes-TC-043.md:42: test_module_imports_in_a_fresh_interpreter
docs/dev-notes-TC-043.md:43: test_module_imports_in_a_fresh_interpreter
docs/dev-notes-TC-043.md:44: test_module_imports_in_a_fresh_interpreter
```

Those are **parametrised test ids**, and the only way to "redact" them is to make the dev note less
truthful. A guard that forces documentation to hide the thing it is documenting is worse than no guard:
the next author will paste less evidence, or add an inline ignore, and the scanner stops working.

## Fix

The scanner must distinguish a credential from an identifier:

1. **Never flag** a token that is a code identifier: matches `^[a-z][a-z0-9_]{8,}$` **and** appears in the
   repository's own sources (`uniorchestra/**/*.py`, `tests/**/*.py`) or is a snake_case test name.
2. **Always flag** the shapes that are actually credentials, regardless of context:
   `glpat-*`, `sk-*` (20+ chars), `AKIA[0-9A-Z]{16}`, `-----BEGIN .* PRIVATE KEY-----`, `xox[baprs]-*`,
   40+ char hex that is not a known sha in `git log`, and long base64 with no adjacent code fence.
3. Keep the existing behaviour for anything that is *only* high-entropy and not an identifier.

## Tests (regression, both directions)

- the four lines above must pass (paste the fixed run);
- `glpat-AAAAbbbbCCCC1234` in a doc must fail;
- `-----BEGIN RSA PRIVATE KEY-----` in a doc must fail;
- an `sk-`-prefixed 32-char string must fail;
- a real 64-char sha of a commit in this repo must **not** fail (it is evidence, not a secret);
- a path like `uniorchestra/reliability/serialization.py` must not fail.

## Acceptance

AC1 `pytest tests/test_docs_no_secrets.py` green on the current tree. AC2 the five negative cases each
fail (paste). AC3 the guard's rule is written in the module docstring in one paragraph, so the next
author knows what it will and will not catch. AC4 hermetic suite green.
