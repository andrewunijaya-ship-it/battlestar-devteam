# C-07 — "Nobody may approve their own work" — code forbids approval, not publication

**Severity: medium** · status: open — doc

## The statement

> tiada siapa boleh lulus kerja sendiri

## The rule

Approval is blocked in both artefact families:

- `app/Policies/RepairProposalPolicy.php::approve` — `canReview() && ! $this->isProposer($user, $proposal)`
- `app/Domain/Repair/RepairReviewException.php:21` — "You cannot approve a repair proposal you requested."
- `app/Domain/Changes/IllegalChangeTransitionException.php:27` — "The requester of a change request cannot approve or reject their own request."

But two neighbours are deliberately **not** covered:

- `RepairProposalPolicy.php:76` — `publish()` ("Open the merge request"): *"Not an approval, so no self-approval rule; never a client."*
- `reject()` and withdrawal of one's own proposal are allowed — *"it is not a rubber-stamp"* (`:47`)

## Evidence

The proposer can therefore: propose the fix → have it approved by someone else → publish it themselves as a merge request → and only a developer merges it. The chain still passes through a second person, so "no self-approval" holds in the sense that matters; it does not hold in the sense the sentence reads.

## Why it matters

Small, but it is the one line in the document written as an absolute. If a client asks "can your developer push their own fix?", the supportable answer is "not without another person's approval, and never into main" — not "nobody can touch their own work".

## Resolution

Write it as: "a fix or change request is never approved by the person who raised it; a developer still merges, and the AI never merges anything."
