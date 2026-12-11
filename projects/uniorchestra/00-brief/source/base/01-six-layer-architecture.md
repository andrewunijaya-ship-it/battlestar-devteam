# Corporate-Grade Mature Orchestrator Architecture Design

## Conclusion

After consolidating the previous rounds of discussion (Object Directory, multi-Source Adapter, Webhook Listener, Fix & Push closed loop, local 14B cost model, P2 standalone run mode), **the essence of a corporate-grade orchestrator is not a "bigger BattleStar", but a refactoring from a "one-person butler" into an "event-driven multi-tenant control plane."** Three core changes:

1. **From hardcoding to registry**: All repos / nodes / services / goals are no longer hardcoded in config; they go through Object Directory + RBAC authorization.
2. **From single-person trigger to event bus**: Manual CLI is only a debug entry point; production goes through Webhook / schedulers / message queues, fully auditable.
3. **From "can run" to "can comply"**: Every step (read issue → generate patch → push PR → CI → merge → close issue) is persisted as a trace, satisfying SOX / ISO 27001 audits.

---

## I. Architecture Overview (Six Layers)

```
┌─────────────────────────────────────────────────────────────────┐
│  L6 · Human Interface                                          │
│  Web Console │ CLI │ Slack/Teams Bot │ Email Digest            │
├─────────────────────────────────────────────────────────────────┤
│  L5 · Orchestration & Decision (Orchestration Brain)           │
│  Rule Engine │ LLM Router (Local 14B + Paid API) │ Approval Gate │
├─────────────────────────────────────────────────────────────────┤
│  L4 · Action Layer                                             │
│  Patch Generation │ Git Push/PR │ CI Trigger │ Close Issue │ Notification │
├─────────────────────────────────────────────────────────────────┤
│  L3 · Event Bus                                                │
│  Webhook Receiver │ MQ (RabbitMQ/Redis Stream) │ Scheduled Polling │
├─────────────────────────────────────────────────────────────────┤
│  L2 · Object Registry & Identity (Identity & Registry)         │
│  Object Directory │ RBAC │ Multi-Source Adapter │ Credential Vault │
├─────────────────────────────────────────────────────────────────┤
│  L1 · Infrastructure                                           │
│  Host Machine / VPS / CI Runner │ Ollama/vLLM │ PostgreSQL/SQLite │
│  Logging (Loki/ELK) │ Monitoring (Grafana + Prometheus)        │
└─────────────────────────────────────────────────────────────────┘
```

---

## II. Detailed Design of Each Layer

### L1 · Infrastructure

| Component | Selection | Description |
|---|---|---|
| Main Control Node | Host machine (`C:\Users\ngfamily`) → Phase 2 migrate to VPS | Start with single machine, VPS for high availability |
| LLM Inference | Ollama 14B (primary) + Paid API (≤ 20% complex tasks) | Monthly cost capped at $50–150 |
| CI Runner | GitHub Actions (primary) + Self-hosted runner (internal network) | For multi-source: GitLab CI / Gitee Go each integrated |
| Storage | SQLite (sufficient for P0/P2) → PostgreSQL (P3 multi-tenant) | One schema migration script handles it |
| Message Queue | Redis Stream (< 500 events/day) → RabbitMQ (> 5K) | Simple first, complex later |
| Logging / Monitoring | Loki + Grafana (open source, local on host machine) | Every action leaves a trace ID |

### L2 · Object Registry & Identity

```sql
-- Core three tables (extended from P0 design)
objects(id, type, display, aliases[], metadata JSON)
credentials(id, object_id, platform, type, encrypted_blob, rotated_at, expiry)
rbac(subject, object_id, permission, granted_by, expires_at)
-- subject = user_id | service_id | team_id
-- permission = read | write | approve | execute | admin
```

**Key design points:**
- **Multi-Source Adapter**: `platform: github | gitlab | gitee | gitea`, unified interface `list_repos / get_issue / create_pr / run_ci`, adding a new platform only requires writing an adapter.
- **Credential Vault**: PAT / SSH keys stored encrypted (Vault or AES-256 + KMS), never in git.
- **RBAC granularity**: `team:backend` has `execute` on `repo:fsi`, `team:devops` has `approve`, `orchestrator-svc` has `read + execute`.

### L3 · Event Bus

| Event Source | Integration Method | Latency |
|---|---|---|
| GitHub / GitLab / Gitee Webhook | `POST /webhooks/{platform}` → signature verification → MQ | < 1 s |
| Internal service health check | Poll `/health` every 30 s → emit event on anomaly | 30 s |
| Scheduled task (poll open issues) | Cron (every 5 min) → emit `issue.scan` event | 5 min |
| Manual trigger (CLI / Bot) | Directly enqueue | Instant |
| CI callback | Webhook → `ci.completed` event | < 5 s |

**Event Schema (unified):**
```json
{
  "event_id": "uuid",
  "source": "github.webhook",
  "type": "issue.opened | pr.review_requested | ci.failed | health.degraded",
  "object_id": "repo:fsi",
  "payload": { ... },
  "trace_id": "uuid",
  "ts": "2026-12-09T09:50:00Z"
}
```

### L4 · Action Layer (Fix & Push Closed Loop)

```
issue.opened (label=bug)
  → Triage: LLM reads issue + related commits → generates patch draft
  → Approval gate:
      - Low risk (≤ 3 files, ≤ 50 lines diff) → automatically push PR
      - High risk → send Slack/Teams notification to owner, wait for approve
  → git push (feature branch) + open PR
  → Trigger CI (GitHub Actions / GitLab CI)
  → CI green → auto-merge (or wait for reviewer to merge)
  → CI red → rollback + notify + record failure trace
  → Close issue + persist trace (who triggered, patch content, CI log, merge time)
```

**Audit trace persistence (compliance-ready):**
```yaml
trace:
  issue_id: 42
  triggered_by: "github.webhook"
  patch_files: ["src/parser.ts", "src/schema.ts"]
  llm_model: "ollama/qwen-14b"
  ci_run: "gh-42-run-7"
  status: "merged"
  approver: "auto (low-risk)"
  ts_start: "..."
  ts_end: "..."
```

### L5 · Orchestration & Decision

| Scenario | Decision Method | Model |
|---|---|---|
| Event triage (label / priority / is bug) | Rule engine (regex + keywords) | No LLM |
| Generate patch (read issue + locate + write code) | LLM | Local 14B (80%) |
| Complex architecture changes / cross-file refactoring | LLM | Paid API (≤ 20%) |
| Multi-repo linkage (change A affects B) | Rules + LLM assistance | Local 14B |
| Cost / SLA reports | Statistics + templates | No LLM |

**Approval Gate Matrix:**

| Risk Level | Criteria | Approval Method | SLA |
|---|---|---|---|
| Low | ≤ 3 files & ≤ 50 lines & single repo | Auto-merge | < 10 min |
| Medium | 4–10 files or cross 2 repos | 1 reviewer approve | < 2 h |
| High | > 10 files / contains `auth` / `payment` / `migrate` | 2 reviewers + security sign-off | < 24 h |

### L6 · Human Interface

| Channel | Purpose | Description |
|---|---|---|
| Web Console (Next.js / simple Vue) | View dashboard, manage objects, approve | Runs locally on host machine, internal network access |
| CLI (`battlestar fix --repo fsi --issue 42`) | Development / debug | Also retained in production as override |
| Slack / Teams Bot | Approval notifications + natural language trigger | "fix issue #42" → enqueue |
| Email / Weekly Report | SLA reports + monthly cost report | Automatic |

---

## III. Additional Corporate-Grade Layers (Different from "Personal Edition")

| Requirement | Design | Description |
|---|---|---|
| **Multi-tenancy** | `tenant` field throughout all tables; API uses `X-Tenant-Id` header | Data isolation between BUs |
| **Audit Log** | All actions in immutable append-only log (WORM storage / write-once) | SOX 7A |
| **RBAC + SSO** | Integrate with corporate LDAP / Okta / Azure AD; service accounts use mTLS | Prevent privilege escalation |
| **DR / Backup** | Daily snapshot of SQLite/PG → offsite; MQ message persistence | RPO < 24 h |
| **Rate Limiting & Circuit Breaking** | Single repo events > 100/h → degrade to batch processing; LLM call 429 → exponential backoff | Prevent cascading failures |
| **Observability** | Each trace_id runs through event → LLM → patch → CI → merge; Grafana dashboards: event volume / fix success rate / average closure time / LLM cost | Operations |
| **Compliance Tags** | Repos can be tagged `compliance:pci` / `compliance:hipaa`; highly sensitive repos prohibit auto-merge, manual required | Legal requirements |

---

## IV. Data Flow (Complete Lifecycle Example)

```
GitHub Issue #42 opened (label: bug, repo: fsi-app)
    │
    ▼
L3: Webhook → signature verification → Redis Stream → event_id = abc-123
    │
    ▼
L5: Rule engine → matches label=bug → priority P1
    LLM Router → local 14B reads issue + git log → generates patch (src/tts.ts, 3-line change)
    Risk assessment: low (1 file, 3 lines)
    │
    ▼
L4: git checkout -b fix/issue-42 → apply patch → git push → open PR
    Trigger GitHub Actions → CI run #7
    CI green → auto-merge (low-risk) → close #42
    │
    ▼
L6: Teams Bot sends notification: "Issue #42 auto-fixed and merged, CI passed, took 6 min"
    Audit log persisted (trace_id = abc-123)
    │
    ▼
L1: Grafana dashboard +1 successful fix, monthly LLM cost +$0.02 (local model)
```

---

## V. Phased Rollout (Corporate Rollout)

| Phase | Duration | Deliverables | Acceptance |
|---|---|---|---|
| **C0 · Foundation Hardening** | 2 weeks | Object Directory + Multi-Source Adapter (GitHub+GitLab) + Credential Vault + RBAC initial version | `repo:fsi` resolves across three platforms; non-owner cannot trigger write |
| **C1 · Event Bus** | 2 weeks | Webhook server + Redis Stream + triage rules + Teams Bot notifications | Open issue → auto-label + notify within 30 s, zero manual |
| **C2 · Fix & Push Closed Loop** | 3 weeks | LLM patch generation + CI trigger + approval gate + auto-merge + audit trace | Single bug issue full flow < 10 min; high-risk goes through approval; complete trace |
| **C3 · Multi-tenant + Compliance** | 2 weeks | tenant isolation + SSO + WORM audit + rate limiting/circuit breaking + Grafana dashboards | 2 BUs with independent data; audit logs tamper-proof; real-time dashboards |
| **C4 · Cost & Source Expansion** | Ongoing | Gitee mirror + local model expanded to 32B (if GPU available) + monthly cost report | Monthly API cost < $100; adding Gitee only requires adapter change |

**Total ≈ 9–10 weeks to C3 production-ready.**

---

## VI. Cost Model (Steady-State Monthly)

| Item | Estimate | Description |
|---|---|---|
| Local LLM (Ollama 14B on host machine) | $0 (electricity ≈ $3) | 80% of events |
| Paid API (complex 20%) | $50–80 | Based on 500 events/month × 20% × ~$0.02/call |
| VPS (high availability after C3) | $20–40 | Single VPS sufficient (4C8G) |
| CI minutes (GitHub Actions) | $10–30 | Based on 200 runs/month × 10 min |
| Monitoring / Logging (self-hosted) | $0 | Loki + Grafana open source |
| **Monthly Total** | **≈ $80–150** | Far below enterprise SaaS orchestrator ($500+/month) |

---

## VII. Key Trade-offs & Risks

| Trade-off | Choice | Rationale | Risk & Mitigation |
|---|---|---|---|
| SQLite vs PostgreSQL | SQLite for C0–C2, switch to PG at C3 | Get running first, migrate later, save 1 week | Write migration script; data volume < 100K rows is no pressure |
| Local 14B vs pure paid API | Local primary | Saves 90% of cost | 14B makes mistakes on complex refactoring → high-risk tasks force API |
| Auto-merge vs fully manual | Auto for low risk, manual for medium/high risk | Balance speed & safety | Before auto-merge CI must be all green + single file ≤ 3; errors can be 1-click reverted |
| Monolith vs microservices | Monolith + modular division | Team of 1, microservice ops cost > benefit | Re-split after C4 if > 3 people maintain |

---

## VIII. Next Steps (Executable)

| # | Action | Owner |
|---|---|---|