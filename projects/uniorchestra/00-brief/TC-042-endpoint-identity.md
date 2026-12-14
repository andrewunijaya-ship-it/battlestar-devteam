# TC-042 · Independence counts endpoints, not credentials

- slug: uniorchestra, id: TC-042, owner [Dev]
- raised [Leader] 2026-12-11 — probing TC-041's M9-3 fix
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## What the probe shows

```
same key, two provider names, one endpoint  -> provider_count=1, note names the collision   OK
two keys,  one endpoint                    -> provider_count=2, note ""                    HOLE
```

`_provider_identity()` returns `(normalised_endpoint, api_key_fingerprint)`, so a second API key on the
same `base_url` counts as a second provider. `strict` then passes with five model ids served by **one**
deployment of one model family — the exact correlation M9-3 exists to prevent, reachable by minting a key.

## Rule to implement

- **Independence counts distinct endpoints.** `provider_count` = number of distinct normalised
  `base_url` values that carry at least one bound role.
- The key fingerprint stays in the record for rotation detection and secret hygiene, but it **must not**
  affect `provider_count`, `strict`, or the note.
- The note names the endpoint and the names on it:
  `"fast" and "pro" both point at https://api.deepseek.com/v1; one provider`.
- `strict` refuses when distinct endpoints < 2, regardless of how many credentials exist.
- Keep the case where a genuinely different host is used (e.g. `api.openai.com`) counting as separate.

## Tests

1. two names, one endpoint, two different keys -> `provider_count == 1`, `strict` refuses, note names both.
2. two names, one endpoint, same key -> `provider_count == 1` (no regression).
3. two names, two endpoints -> `provider_count == 2`, `strict` accepts when the five ids are distinct.
4. trailing slash / case / default port differences do not create a second endpoint
   (`https://API.DeepSeek.com/v1/` == `https://api.deepseek.com/v1`).

## Acceptance

AC1 the four cases above pass. AC2 `model validate` output names the endpoint collision. AC3 the live
roster (one DeepSeek endpoint) still reports `provider_count: 1` and the sentence. AC4 hermetic suite green.
