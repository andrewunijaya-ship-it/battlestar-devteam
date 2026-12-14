# C-12 — "disemak 25 Nov 2026": the CR decision changed the next day

**Severity: low** · status: informational

## The statement

> disemak 25 Nov 2026

## The rule

D-407 is dated **2026-11-26** (`docs/DECISIONS.md:8948`) and is the decision that retired the document's CR rule. The document's own footnote cites D-371 (19 Nov), D-242, D-252, D-340, D-269 — every one of them older than its review date, and none of them about CRs.

## Evidence

The review happened; the rule it reviewed was then changed by an owner decision the reviewer had no way to see. Nothing in the document was wrong on 25 Nov.

## Why it matters

It dates the drift precisely: this is not a document that was never checked, it is a document whose ground moved one day later. That argues for a re-check step — "diff the decisions added since the last review" — rather than a rewrite-and-forget.

## Resolution

Note the date in the rewritten document, and re-check against `docs/DECISIONS.md` entries newer than it before publishing.
