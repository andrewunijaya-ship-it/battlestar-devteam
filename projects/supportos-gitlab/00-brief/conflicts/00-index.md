# SupportOS · conflict register — Aliran Tiket SupportOS vs GitLab `main`

- project: `supportos-gitlab` · [Leader] · 2026-12-09
- statement source: `Aliran Tiket SupportOS.md` (owner's copy, "disemak 25 Nov 2026")
- rule source: GitLab `main` @ `fb1dd7080` (2026-12-08), local copy `C:\Users\Admin\work\supportos-gitlab`
- every claim below was read out of the tree, not inferred from a summary; §9 of the architecture brief holds the verification commands

## Files

| File | What it is |
|---|---|
| `01-register.md` | one table: every conflict, severity, and which side should change |
| `C-01` … `C-12` | one file per conflict: the statement, the rule, the evidence, the fix |
| `90-verified-holds.md` | what the document says that the code **does** confirm — checked so this register is not read as "the doc is wrong everywhere" |

中文版见 `projects/supportos-gitlab/10-trans-zh/conflict-report.zh.md`（同一份登记表的译文，含优先处理项）。

## Severities

- **blocking** — the document and the product disagree about who may do what, right now; a card written from the doc would build the wrong thing.
- **high** — a rule the document states is materially narrower or wider in code.
- **medium** — the statement is true in a different system than the one it appears in.
- **low** — naming, grouping, or citation drift; no behaviour at stake.

## Summary

| ID | Conflict | Severity |
|---|---|---|
| C-01 | CR is triggered by `risk ≥ client rule` (doc) vs a person's scope decision (D-407) | **blocking** |
| C-02 | "Clients → client → Service rules" still configures the CR threshold | **high** |
| C-03 | D-249 still reads as live law; D-407 never names it | **high** |
| C-04 | "Staff must be project members" — six roles are exempt, Helpdesk included | **high** |
| C-05 | "Held until 2 people release it" — true only when both KIV-A and KIV-B fire | **high** |
| C-06 | "Merge or close the MR" is a GitLab role, not a SupportOS permission | medium |
| C-07 | "Nobody may approve their own work" — code forbids approval, not publication | medium |
| C-08 | "Ticket owner = assigned staff" — Helpdesk and PM are never owners | medium |
| C-09 | "Developer = Engineer + Junior + System Analyst" — three different surfaces | low |
| C-10 | Stage names credited to D-371, but D-371 names stages, not these actions | low |
| C-11 | D-419/D-420 already used on GitLab, though TC-001 reserves them for the GitHub line | medium |
| C-12 | "Reviewed 25 Nov 2026" — the CR decision changed on 26 Nov | low |

Root cause of C-01/C-02/C-03 and C-12 is a single event: D-407 (2026-11-26) retired the risk-threshold rule one day after the document was checked. The other nine are independent of it.
