# C-08 — The ticket owner is one of six roles; Helpdesk and PM are never owners

**Severity: medium** · status: open — doc

## The statement

> Pemilik tiket ialah staf Unijaya yang ditugaskan. Dia tekan **Propose a repair** … atau **Handle manually**. Fix baru tetap perlu diluluskan.

and the loop: "Bila sesuatu tak lulus, garis merah bawa tiket balik kepada **pemilik tiket**".

## The rule

`app/Enums/Role.php:99` — `receivesTickets()`, the D-260 list of roles auto-assign may make an owner:

```php
self::SystemAnalyst, self::TechLead, self::SeniorDeveloper,
self::Engineer, self::JuniorDeveloper, self::DevOps
```

The docblock says it outright: *"Managers, admins, helpdesk and client roles never are."*

## Evidence

- `Role.php:99-110`; the same comment notes "Phase 10's role merge changes this list here and nowhere else"
- Helpdesk nevertheless holds `HDM.*` and can triage, answer, propose a repair and review one — it just cannot be the ticket's owner, so the "return to owner" loop never routes to it
- PM is likewise `seesAllProjects()` and `HDM.*` but never owns

## Why it matters

The document's loop is written as if any assigned staff member can be the owner. In practice the owner set excludes the two roles the matrix gives the most routine ticket work (Helpdesk, PM), so "the ticket goes back to its owner" silently means "back to an engineer, analyst, tech lead, senior or DevOps".

## Resolution

Add one line: "The ticket's owner is one of the delivery roles — system analyst, engineer, junior, senior, tech lead, DevOps. Helpdesk and PM act on tickets but do not own them."
