# C-05 — "Held until 2 people release it" is true only when both checkpoints fire

**Severity: high** · status: open — doc (or a new approval on KIV-B)

## The statement

> fix yang sentuh kod keselamatan ditahan sampai **2 orang lepaskan**

## The rule

`app/Domain/Agent/ReleaseAgentHold.php:70` and `AgentRunHoldPolicy.php:67`:

```php
private function hasReleasedAnotherHold(AgentRunHold $hold, User $releaser): bool
{
    return AgentRunHold::withoutGlobalScopes()
        ->where('agent_run_id', $hold->agent_run_id)
        ->whereKeyNot($hold->getKey())
        ->where('released_by', $releaser->getKey())
        ->exists();
}
```

The rule is *"the same person may not release two holds on one run"* — not *"two people must release every hold"*. `resumeIfFullyReleased` resumes the run as soon as **no** hold on it is unreleased.

## Evidence

- Holds are raised at two different points: KIV-A before any code is read (`AdvanceAgentRun.php:214,696,717`), KIV-B before publish when the diff touches protected paths (`ApplyKivBGate.php:57`)
- A run that trips only KIV-B — the security-path case the sentence is about — carries **one** hold and is released by **one** internal user with a note (`HDM`-free: `AGP.update` is required, withheld from Engineer/Junior and all client roles)
- The two-person case arises only when the same run tripped KIV-A *and* KIV-B, e.g. an innocuous ticket whose patch touches `*Policy.php`

## Why it matters

The document promises a two-person check on exactly the change class it names (security code) and the product delivers a one-person check with a mandatory justification note. The note is a real control — it is permanent and audited — but it is not a second pair of eyes. If the PMO is telling clients "two people release security changes", that sentence is not currently true.

## Resolution

Either narrow the document to what ships ("a fix touching security paths is held until an authorised reviewer releases it with a written reason; a run that also tripped the pre-analysis hold needs two different people"), or add a second approver to KIV-B in the product — that is a decision record and a schema change (`released_by` becomes a list, or a second `approved_by` column).
