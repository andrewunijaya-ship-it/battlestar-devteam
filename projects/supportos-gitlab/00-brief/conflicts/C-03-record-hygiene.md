# C-03 — D-249 still reads as live law; D-407 never names it

**Severity: high** · status: open — repo fix (one line) · does not depend on C-01's outcome

## The statement

The document's footnote names its sources: D-371 for stage names, D-242/D-252/D-340/D-269 for the return-to-owner loop. It does **not** name D-249 — but D-249 is the record that established the rule the document prints, and it is still written as current.

## The rule

`docs/DECISIONS.md:6574` — D-249, "A client's risk-tier benchmark decides when a change request is required": no date heading, no closing marker, states "At or above it a change request must be raised and approved", and lists as evidence `PublishIfNoChangeRequestRequired`, `ChangeRequestProbability`, migration `2026_09_21_000002`, `Clients/Form.vue`, and `tests/Feature/ChangeRequestBenchmarkTest.php` (13 cases).

`docs/DECISIONS.md:8948` — D-407 retires it in prose ("the risk rule goes", "`change_request_required_from` is kept but no longer read") and **never mentions D-249**.

## Evidence

```bash
awk '/^### D-407 /{f=1} f&&/^### D-408 /{exit} f' docs/DECISIONS.md | grep -c "D-249"   # 0
grep -c -i "supersede" docs/DECISIONS.md                                                # 21
ls tests/Feature/ChangeRequestBenchmarkTest.php                                         # gone
```

The file has an established convention for this — D-288 ("this supersedes the 'newest first' bullet of D-288"), D-332 ("**Supersedes** from D-332 only where…"), D-338 ("**Supersedes.** D-338's tinted light rail values") — so D-407's silence is an omission, not a different style.

## Why it matters

This is the mechanism that produced C-01. A reader looking for the CR rule finds a complete, self-consistent, well-evidenced record pointing at real files. Two of its five evidence paths still exist (`PublishIfNoChangeRequestRequired`, `ChangeRequestProbability`) precisely because they were repurposed rather than deleted — so the stale record even survives a spot-check.

## Resolution

Add a header line to D-249: "**Superseded by D-407** (2026-11-26) — the threshold is no longer read; a CR is a person's scope decision." Keep the body as history. Same treatment for any other record whose rule was retired without a named successor.
