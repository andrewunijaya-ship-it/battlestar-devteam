# C-02 — "Clients → client → Service rules" no longer holds that setting

**Severity: high** · status: open — doc fix (follows C-01)

## The statement

> `3` **Clients** → client → **Service rules**

(the screen that sets "Require a change request from: Never / Low risk / Medium / High risk")

## The rule

The client configuration screen is **Clients → Rules**, and the only change-request control there is **New-scope ticket types**:

- `resources/js/Components/Clients/ClientRules.vue`
- `resources/js/Components/Clients/NewScopeTypes.vue`
- no component renders "Require a change request from"

## Evidence

```bash
ls resources/js/Components/Clients/     # ClientRules.vue, NewScopeTypes.vue, no benchmark control
grep -n "no longer accepted or read" app/Http/Requests/UpdateClientRequest.php    # :47
grep -rn "Require a change request" resources/js/                    # no hits
resources/js/Pages/App/Clients/__tests__/form.spec.js:100   # payload must NOT carry the field
```

## Why it matters

Even if C-01 is resolved in the document's favour, the product has no screen at the path the document names. Anyone following the document — PM, QA, a client admin — ends up on a page that cannot do what the document sends them there for.

## Resolution

Rename the step to `Clients → Rules → New-scope ticket types` and describe what that control decides, or (if C-01 goes the other way) restore the control on `ClientRules.vue`.
