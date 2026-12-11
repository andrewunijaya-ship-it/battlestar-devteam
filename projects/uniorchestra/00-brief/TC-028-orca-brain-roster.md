# TC-028 · P3(a) as a **setting**, not a constant — the "orca brain" roster

- slug: uniorchestra
- id: TC-028
- owner: [Dev] (opencode)
- raised: [Leader] 2026-12-10, owner decision **P3 = (a)**, amended by the owner the same day:
  *"I might need an orca brain setting … which means later I could change the setting or combination of
  AI models being used."*
- depends on: TC-026 (secret at rest — provider keys are secrets)
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## The requirement this card exists for

P3(a) is "`deepseek-flash` coder + `deepseek-v4-pro` reviewers". Taken literally that is a hardcoded pair,
and a hardcoded pair cannot ever satisfy I18 properly: two ids from one provider is independence of ids,
not of providers. The owner's amendment turns the pair into **configuration**: the model combination must
be changeable without a code change, and each verdict must record *which* combination produced it.

So this card builds a roster, not a constant:

```
provider  -> { base_url, kind: openai-compatible, api_key (secret), timeout }
role      -> { provider, model, temperature, max_tokens }
policy    -> { independence_mode: strict|degraded, allow_single_provider: bool }
```

Roles: `coder`, `reviewer_correctness`, `reviewer_style`, `reviewer_security`, `reviewer_performance`,
`arbiter`. That is the five ids `team_review.independence.MODEL_PAIR_KEYS` already expects, plus the
arbiter.

## Scope

1. **`uniorchestra/models.py`** — roster load/save/validate against the existing
   `team_review.independence.check_model_pair`:
   - `strict` mode: saving a roster whose five ids are not distinct is **refused** with the duplicate
     ids named;
   - `degraded` mode: saved, and every verdict carries `independence: {mode:"degraded", duplicate:[...]}`;
   - always compute `provider_count`. **If it is 1, the record says so in words**: `"single provider:
     provider-level correlation not excluded"` — the sentence the owner asked to be made explicit.
   - **roster snapshot**: on every verdict, store `roster_hash` + the five `{id, provider}` pairs, so
     "which brain decided this MR" is answerable years later after the settings changed.
2. **`uniorchestra/llm.py`** — minimal OpenAI-compatible client (no SDK): chat completions, timeout,
   one retry on 429/5xx with backoff, usage captured for the cost ledger. Key read through the TC-026
   secret store; the key never appears in an exception, a decision row or a log line.
3. **Wiring into `team_review`** — the reviewer call uses the roster; `temperature <= 0.1` for reviewers
   and `0.0` for security is enforced in code, not by convention (AC-P3-05), and a parse failure yields
   `request_changes(parse_error)` rather than an exception (AC-P3-02).
4. **Commands** — `model providers list|add|rm`, `model roles show|set <role> --provider --model
   [--temperature]`, `model policy show|set independence_mode=... allow_single_provider=...`,
   `model validate`. `model roles set` prints the resulting roster with keys masked.
5. **Change audit** — every roster/policy change appends decision `MODEL/roster_changed` with
   `{roster_hash_before, roster_hash_after, changed:[roles], provider_count}`. No secrets, no keys.
   This is what makes a later model switch defensible in the decision log.
6. **Settings page** — a "Brain" section: providers (masked keys), role -> model mapping, independence
   mode, and the live `provider_count` warning when it is 1.
7. **Seed** — `model providers add deepseek --base-url https://api.deepseek.com/v1 --api-key-env
   DEEPSEEK_API_KEY`, roles `coder=deepseek-flash`, the four reviewers `=deepseek-v4-pro`, arbiter
   `=deepseek-v4-pro`, policy `degraded` (strict is impossible with one provider — say so on the page).

## Acceptance criteria

- AC1: a roster with a duplicated reviewer id is refused in `strict` and accepted in `degraded`, and the
  verdict records the duplicate.
- AC2: `provider_count==1` produces the explicit single-provider sentence in the verdict and the page.
- AC3: verdicts carry `roster_hash` + the five pairs; changing a role changes the hash and writes
  `MODEL/roster_changed` with no secret in it.
- AC4: a real call to DeepSeek returns a parsed verdict; a malformed response yields
  `request_changes(parse_error)`; temperature is sent as configured (assert the request body).
- AC5: the key is absent from stdout, logs, decisions and exceptions (`grep -a glpat-` and a `sk-`-style
  sweep on `data/` and `log/`).
- AC6: full suite green, Postgres tests included.

## Live acceptance (Leader, after merge)

1. `model validate` prints the roster and the single-provider sentence.
2. One real review call against `hello-world!5` returns a verdict; `why` shows `roster_hash`.
3. Switch `reviewer_style` to a second provider, re-run, confirm the hash changed and the decision row
   exists — then switch back, so the live config returns to DeepSeek.

## Out of scope

Prompt versioning/tuning, model tiers by criticality, cost routing, second-provider signup.
