# TC-035 · Make the suite hermetic — CI is red because tests need a live API key

- slug: uniorchestra, id: TC-035, owner [Dev]
- raised [Leader] 2026-12-11 — CI `48723931717`, `48726029817`, `48727433115` all **failure**
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## The defect

`pytest -q` passes only when `DEEPSEEK_API_KEY` is exported. Without it:

```
tests/test_tc028_llm.py::test_chat_for_role_enforces_security_temperature_at_call_time
    uniorchestra.llm.LLMConfigError: provider 'deepseek' has no API key
    assert verdict.aggregate == "approve"   ->  got 'request_changes'
tests/test_tc028_llm.py::test_real_review_path_parses_and_stamps_the_roster
    uniorchestra.llm.LLMConfigError: provider 'deepseek' has no API key
```

CI has no such secret, so `main` is red on every commit since TC-028, and the local pipeline gate did
not catch it because the driver exported the key into the test environment. A gate that only passes with
a secret in the shell is not a gate.

## Fix

1. **`test_chat_for_role_enforces_security_temperature_at_call_time` must not touch a real provider.**
   Inject a recording transport, assert the JSON body (`temperature <= 0.1` for reviewers, `== 0.0` for
   security, model id, messages) and the returned verdict. No key, no network.
2. **`test_real_review_path_parses_and_stamps_the_roster` becomes an opt-in live test**: mark
   `@pytest.mark.live`, and add to `pytest.ini`/`pyproject` `markers = live: needs a real provider key`
   plus `addopts = -m "not live"` so a plain `pytest` never runs it. It must `pytest.skip` with a clear
   reason when the key is absent — never fail.
3. **Hermetic gate in CI**: add a step that runs the suite with the key explicitly unset
   (`env -u DEEPSEEK_API_KEY pytest -q` or `DEEPSEEK_API_KEY=""`) and fails if anything needs it. This is
   the guard that stops the same regression next time.
4. Audit every other test for `os.environ` provider reads; anything found gets the same treatment.

## Acceptance

- AC1 `pytest -q` with `DEEPSEEK_API_KEY` unset: **green**, and the live test reports *skipped* with a
  reason, not failed.
- AC2 `pytest -q -m live` with the key set: the live test passes and stamps `roster_hash`.
- AC3 the CI hermetic step fails if a future test reintroduces a key dependency (prove it by adding a
  temporary test that reads the key, watching the step fail, then removing it — paste both outputs).
- AC4 CI on `main` goes green for the head commit; paste the run id.

## Why this blocks everything else

QA cannot sign a tree whose CI is red, and CR cannot approve "suite green" when green needs a secret.
