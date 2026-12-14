# Connecting GitHub and GitLab — replacing "register a project" with an authorization

[Leader] · 2026-12-09 · proposal, no code · answers the owner's observation on the Projects screen

## 1. The observation, restated

Today a project is registered by hand: create the System, type the repository URL, type the default branch, paste a
per-repository access token. The owner's point is that the host already knows all of this, so the honest flow is to
**authorize once and pick a repository**, not to re-key facts the host owns.

That is right, with one correction and one split.

## 2. Correction: three different things are being conflated

| Concern | What it answers | Wrong tool | Right tool |
|---|---|---|---|
| **Identity** | who is signed in to SupportOS | OAuth app | Firebase today; OIDC/SAML if enterprise SSO is wanted |
| **Repo authorization** | what may SupportOS read and push in a repository | user OAuth token | **GitHub App installation**; GitLab group/project access token |
| **Events** | when does a branch/MR change | polling | webhooks from the same connection |

OIDC/OAuth login does not grant repository access, and a user's OAuth token is the same defect as the PAT we have
already burned twice: it belongs to a person, dies on offboarding, and on a shared account it cannot even say whose
token it is. Repository access has to be an **installation or a service account**, not a person.

## 3. What the product actually needs from a host

- Read: repository metadata, default branch, branch list, commits, merge-request state, CI status.
- Write: push an `agent/run-*` branch, open a draft merge request, delete a preview branch.
- Events: `push`, `pull_request`, `check_run` (GitHub) / `push`, `merge_request` (GitLab).

The write interface already exists — `App\Domain\Git\Host\GitHostProvider` with `pushBranch`, `deleteBranch`,
`openMergeRequest`, `mergeRequest`, `reachable`, and a `StubGitHostProvider` default. What is missing is a
**connection** above it, so a repository arrives with an authenticated handle instead of a pasted secret.

## 4. Proposed model

```
host_connections            (new)   one per client + provider + installation/group
  client_id, provider(github|gitlab), external_id (installation_id | group path),
  base_url, scopes, encrypted_refresh_token?, status, webhook_secret(enc), last_verified_at

code_repositories           (extend)
  host_connection_id, external_id (repo id on the host), provider already exists
```

- **One installation, many repositories; one repository, one project.** `code_repositories.system_id` is already
  unique, so the mapping stays unambiguous.
- **Tokens are minted, never stored** for GitHub (1-hour installation tokens). For GitLab, a group token on a service
  account, encrypted, with a named owner and a rotation date.
- **Registration becomes a wizard**: Connect → choose installation/group → the host lists repositories → pick one →
  SupportOS **pre-fills** the environment contract (target branch, base branch, repo URL, convention profile from the
  language mix) → a human names the client/project and confirms. Manual registration survives as the fallback for
  air-gapped, self-hosted, or client-owned repos where no app can be installed.

## 5. Provider reality — GitHub and GitLab are not symmetric

| | GitHub | GitLab |
|---|---|---|
| App-installation model | **yes** — GitHub App, per-repo selection, 1 h tokens | **no** equivalent; OAuth application or a group/project access token |
| Recommended for SupportOS | GitHub App, read-first permissions, webhooks | a **service account** (e.g. `supportos-bot`) with a group token + group webhooks; or OAuth app with refresh if per-user is truly wanted |
| Attribution on a shared account | installation identifies the org, not a person | a named bot account is the only honest answer |
| Self-hosted variant | GitHub Enterprise Server supports Apps | GitLab self-managed supports OAuth apps + webhooks |

GitLab is the awkward one, and the code already reflects that: `ci_sources` stores `base_url`, `project_path` and an
encrypted `api_token` per project. That is a per-project token, and the upgrade is to hoist it to a **group-level
connection** so one token serves the group's projects and registration stops asking for it again.

## 6. The blocker nobody mentions: webhooks need a public URL

SupportOS runs on `192.168.1.73` (LAN) and `100.88.83.15` (Tailscale). GitHub and GitLab cannot post a webhook to a
private address. So:

- **Option A** — a public ingress (Cloudflare Tunnel / Tailscale Funnel) with a verified signature endpoint. Real-time,
  needs a stable hostname and TLS.
- **Option B** — keep polling (`git:sync-merge-requests` already runs daily) and use the connection only for
  registration and token minting. No public surface, but MR state is stale by up to a day.
- **Option C** — GitLab only, using the instance's own CI to callback (a job curl), which works behind a VPN but
  requires touching the pipeline — and `.gitlab-ci.yml` is frozen by TC-001, so this is out.

Recommendation: build the connection first (registration + tokens), make events a separate slice, and choose A or B
when the ingress decision is made. Do not let webhook plumbing hold up the wizard.

## 7. Security

- Least privilege at registration: `metadata:read`, `contents:read`, `pull_requests:read` for the wizard and previews.
  `contents:write` + `pull_requests:write` only when the write slice opens, and only as a separate permission review.
- The webhook secret is per connection, encrypted, rotatable, and verified on every delivery (constant-time compare).
- A disconnect revokes the installation/token and flips every dependent repository to `needs_reauthorisation` — the
  preflight gate (S1) then refuses runs on those projects with a remedy sentence, which is exactly its job.
- A per-repository token must stop being the only path: after this change, `access_token` is the manual fallback, not
  the default.

## 8. What it buys, in the product's own terms

- Project registration drops from "type four fields and paste a secret" to "pick a repository".
- Offboarding stops breaking repositories — the installation outlives the person. This is the same class of defect as
  D-407 (a rule outside the record); here it is a credential outside the org.
- MR state stops depending on a daily poll for connected repos, which shortens the loop the 44-run funnel measured.
- The environment contract (S1) gets its facts from the host instead of from memory: target branch, repo URL and
  convention profile all come from the repository itself.

## 9. Phasing

| Phase | Scope | Exit test |
|---|---|---|
| P1 | `host_connections`, GitHub App connect (read), GitLab group connection, repo picker, contract pre-fill, manual fallback | A new project is created from a chosen repository in under 2 minutes, with no token typed |
| P2 | Webhook ingress with signature verification for connected repos; poll stays as fallback | A merge on the host flips the run's MR state within 60 s, without polling |
| P3 | Mint installation tokens for push/MR; `GitHubAppHostProvider` beside `GitLabHostProvider` | SupportOS opens a draft MR with no stored token |
| P4 | Optional OIDC SSO for staff (separate decision — identity, not repo access) | A staff member signs in through the identity provider and sees only their projects |

## 10. Costs and risks

- One app registration per host, a service account on GitLab, and a decision on public ingress. Roughly one sprint for
  P1 on top of the S1 work.
- GitHub Apps cannot be installed by a personal account into arbitrary orgs without org-owner approval — that is a
  human process, not code.
- A shared GitLab account installing an app produces the same attribution problem we already have; the service account
  is not optional.
- Registration is also where a client's repository becomes visible to SupportOS, so it needs an audit entry per connect
  and per disconnect — the pattern already used for ingest tokens and CI sources.

## 11. Decision needed

1. P1 scope: GitHub App only, or GitHub App **and** a GitLab group connection in the same slice? (Recommendation: both,
   because the GitLab line is where production deploys from.)
2. Ingress: Cloudflare Tunnel, Tailscale Funnel, or polling-only until later?
3. Service account name and owner for GitLab, and whether clients' repos are reachable with one group token or need
   per-client tokens.
