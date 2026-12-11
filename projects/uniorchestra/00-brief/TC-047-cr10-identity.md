# TC-047 · CR r10 batch 2 — provider sameness, the short-fed policy reviewer, the leaked fingerprint

- slug: uniorchestra, id: TC-047, owner [Dev]
- raised [Leader] 2026-12-11 from CR r10 @ `7328703` (majors 5-7)
- depends on TC-046 (same files: `models.py`, roster settings)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## M10-5 — one credential on two endpoints still counts as two providers

TC-042 made `provider_count` count distinct endpoints. The inverse hole: the **same API key** pointed at a
mirror or proxy endpoint counts as two providers, so one vendor's deployment can satisfy `strict`.

Required rule — **same provider if they share a credential OR an endpoint**:
- build a union of provider records: `a ~ b` when `fingerprint(a) == fingerprint(b)` or
  `endpoint(a) == endpoint(b)`, transitively;
- `provider_count` = number of equivalence classes with at least one bound role;
- `strict` requires **≥ 2 classes**;
- the note names the class members and what joined them (`same credential`, `same endpoint`).

Tests: same key on `api.example.com` and `proxy.example.com` → 1 class, `strict` refuses; two keys on one
endpoint → 1 class; two keys on two hosts → 2 classes; plus the transitive case `A~B` by key, `B~C` by
endpoint → one class of three.

## M10-6 — the policy reviewer is short-fed

`reviewer.py` assembles the policy prompt without the whitelist artifacts the policy review is supposed to
judge against, so its verdict is uninformed — which is why it produced the "artifact" objection on a diff it
could not evaluate properly.

Required: supply the policy artifacts (protected paths, allowed label set, secret-pattern list, the repo's
declared conventions) into the policy reviewer's context, and assert in a test that the rendered prompt
contains each artifact and that an **empty** artifact set produces an explicit `policy_context_missing`
finding rather than a confident verdict.

## M10-7 — `sha256(api_key)` is persisted and travels in `load_roster()`

A key fingerprint in settings is a stable identifier for a credential: it survives rotation detection but
also leaks into every roster payload, verdict and log.

Required:
- store the fingerprint **only** where it is needed for sameness checks (a digest is still reversible by
  dictionary attack against a known key list, so treat it as sensitive);
- `load_roster()` and any public/payload serialisation must expose `provider_id` (a random uuid assigned at
  creation), **not** the key digest;
- the sameness rule (M10-5) uses the uuid plus endpoint, so a rotated key keeps the provider identity — which
  is the behaviour a reader expects anyway;
- test: no `sha256`-derived value appears in `load_roster()` output, verdict payloads, decisions or logs
  (grep the serialised forms).

## Acceptance

AC1 the four sameness cases produce the stated class counts (pasted). AC2 the policy prompt contains its
artifacts; a missing artifact set yields `policy_context_missing`. AC3 no key digest anywhere in a
serialised payload (pasted grep). AC4 hermetic suite green.
