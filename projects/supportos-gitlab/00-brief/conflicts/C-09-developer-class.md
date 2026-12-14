# C-09 — "Developer = Engineer, Junior Developer, System Analyst" flattens three surfaces

**Severity: low** · status: open — doc

## The statement

> Developer = Engineer, Junior Developer, System Analyst.

## The rule

The three are not interchangeable in `RolePermissionSeeder.php`:

| Grant | Engineer (`:288`) | Junior (`:343`) | SystemAnalyst (`:307`) |
|---|---|---|---|
| `HDM.view` + `HDM.update` | ✓ | ✓ | ✓ |
| `HDM.create` (raise a ticket) | · | · | · |
| `GIT.*` | view + create (link commits) | view + create | view / create / update / delete |
| `KGR` | view | view | view + create + update |
| `AGP.view` (watch agent runs) | ✓ | · | · |
| `DEV.view` | ✓ | ✓ | ✓ |

## Evidence

`AGP.view` is the material one: an Engineer can watch the repair run on their ticket, a Junior and a System Analyst cannot. Everything else in the doc's Developer row (triage, propose, approve, verify) is genuinely shared.

## Why it matters

Only where the document is used to brief someone on what a "Developer" sees — a Junior told they can watch the AI fix will not find the panel.

## Resolution

Keep the group for the authority table (it is accurate there), and add the one-line caveat: "engineers also see the agent run; juniors and analysts do not."
