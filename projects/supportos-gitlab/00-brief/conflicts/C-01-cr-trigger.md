# C-01 — A change request: risk threshold or a person's decision?

**Severity: blocking** · status: open — owner decision · blocks: any card touching the CR path

## The statement

> CR perlu bila **risiko tiket ≥ peraturan client**. Asal: Medium.

with the matrix:

| Risiko tiket ↓ · Peraturan client → | Never | Low risk | Medium (asal) | High risk |
|---|---|---|---|---|
| Low | Tak perlu | Perlu CR | Tak perlu | Tak perlu |
| Medium | Tak perlu | Perlu CR | Perlu CR | Tak perlu |
| High / tiada | Tak perlu | Perlu CR | Perlu CR | Perlu CR |

## The rule

`app/Domain/Changes/ChangeRequestRequirement.php:10-19`

> A change request means a requirement outside the agreed scope, so it is a person's decision on the ticket (`change_request_decision`), never a risk threshold: risk still sets how many people approve a fix, and nothing more here.
> A ticket nobody decided about needs none. The AI only suspects new scope (RouteTicket, from the client's new-scope ticket types) and stops for a person; it never decides. `clients.change_request_required_from` is no longer read.

```php
public function requiredFor(Ticket $ticket): bool
{
    return $ticket->change_request_decision === ChangeRequestDecision::Needed;
}
```

Governing record: **D-407** (`docs/DECISIONS.md:8948`, 2026-11-26). The record the document encodes is **D-249** (`:6574`).

## Evidence

- `app/Models/Client.php:32` — `@property RiskTier|null $change_request_required_from no longer read`
- `app/Http/Requests/StoreClientRequest.php:38` and `UpdateClientRequest.php:47` — "The old risk threshold … is no longer accepted or read."
- `app/Enums/ChangeRequestDecision.php` — `needed` / `not_needed`, null = nobody decided
- `app/Domain/Changes/ChangeRequestProbability.php` — the category estimate now defers to the person's decision and is demoted to advice
- `tests/Feature/ChangeRequestBenchmarkTest.php` (D-249's 13 cases) no longer exists

## Why it matters

Under D-407 a Medium bug no longer forces a CR; under the document every Medium bug on a Medium client does. A card written from the document would reintroduce governance the owner removed on 26 Nov — the exact complaint (TKT-QYM7CBOZIJ, "a plain Medium bug told to raise a change request") that caused D-407.

Risk still governs, just elsewhere: `RepairProposalPolicy` approves → `RiskTier::requiredApprovals()` = 1 / 1 / 2.

## Resolution

- **Doc is stale** → rewrite the CR section to D-407: New-scope ticket types on the client, the AI asks "Is this a new requirement?", a person answers, the answer is changeable until the fix is merged. Delete the matrix.
- **Doc is the target** → D-407 is reversed by a new decision, `change_request_required_from` is read again, and the client form regains the control. This needs the owner's written decision, not a card.
