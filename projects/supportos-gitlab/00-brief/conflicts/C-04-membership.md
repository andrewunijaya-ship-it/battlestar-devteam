# C-04 — "Staff must be project members" exempts six roles, Helpdesk included

**Severity: high** · status: open — doc and/or product

## The statement

> Staf Unijaya mesti ahli projek, dan tiada siapa boleh lulus kerja sendiri.

Read plainly: every Unijaya staff member acting on a ticket must be a member of that project.

## The rule

`app/Enums/Role.php:80` — `seesAllProjects()` returns true for:

```php
self::SuperAdmin,
self::UnijayaAdmin,
self::Director,
self::Helpdesk,
self::ProjectManager,
self::ClientAdmin,
```

Every other internal role — SystemAnalyst, TechLead, SeniorDeveloper, Engineer, JuniorDeveloper, DevOps — is "assigned-only" and must be a member.

`RepairProposalPolicy::canReview` implements the bypass explicitly:

```php
if ($user->seesAllProjects()) {
    return true;
}
```

## Evidence

- `Role.php:80-91`; `Role.php:60-78`'s docblock: "the assigned-only roles … are constrained by the ProjectMembershipScope"
- `app/Policies/RepairProposalPolicy.php` — membership required *except* for the six
- `app/Policies/AgentRunHoldPolicy.php::reachesProject` — same bypass

## Why it matters

**Helpdesk is the interesting one.** Helpdesk holds `HDM.view/create/update` and sees every project, so a helpdesk agent can triage, answer and review a repair on any client's project without being a member of it. That may be intended (helpdesk is a service desk across clients) but it is the opposite of the document's absolute sentence, and it is the widest read/write surface in the matrix. A client admin is also exempt — within their own tenant.

## Resolution

Say what the code does: "assigned-only roles (developer, tech lead, analyst, DevOps) must be project members; helpdesk, PM, director, admin and the client's own admin see all their projects." If Helpdesk was meant to be membership-bound, that is a product change with a real blast radius (every helpdesk agent loses access to non-member projects) and needs its own decision record.
