#!/usr/bin/env bash
# UniOrchestra build pipeline — TC-029 .. TC-034, one card at a time, gate between cards.
# Runs behind the currently-executing card; stops on the first red suite and leaves the tree as-is.
set -u

REPO="C:/Users/Admin/work/uniorchestra"
CARDS="C:/Users/Admin/battlestar-devteam/projects/uniorchestra/00-brief"
LOG="$CARDS/../log/pipeline/pipeline-$(date +%Y%m%d-%H%M).log"
PY="$REPO/.venv/Scripts/python.exe"
OC="$APPDATA/ai.opencode.desktop/cli/2.4.5-x64/opencode-cli.exe"
mkdir -p "$(dirname "$LOG")"

export UNIORCHESTRA_PG_DSN="postgresql://postgres@127.0.0.1:55432/uniorchestra"
export DEEPSEEK_API_KEY=$(grep -m1 '^DEEPSEEK_API_KEY=*** "$LOCALAPPDATA/hermes/.env" | cut -d= -f2- | tr -d '\r"')
cd "$REPO" || exit 1

say() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }

oc_running() {
  n=$(powershell -NoProfile -Command "(Get-Process opencode-cli -ErrorAction SilentlyContinue | Measure-Object).Count" | tr -d '\r')
  [ "${n:-0}" -gt 0 ]
}

# wait for the card that is already in flight (TC-028)
say "waiting for the in-flight card to finish"
for _ in $(seq 1 240); do oc_running || break; sleep 15; done
say "in-flight card done; head=$(git log --oneline -1)"

run_card() {
  local id="$1" file="$2" prompt="$3"
  say "=== $id start (head=$(git log --oneline -1 | cut -d' ' -f1)) ==="
  "$OC" run --standalone -m deepseek/deepseek-flash --auto --file "$CARDS/$file" "$prompt" >>"$LOG" 2>&1
  local rc=$?
  say "$id agent exit=$rc; head=$(git log --oneline -1 | cut -d' ' -f1)"
  "$PY" -m pytest -q >>"$LOG" 2>&1
  local prc=$?
  if [ $prc -ne 0 ]; then say "$id SUITE RED — pipeline stops here"; return 1; fi
  say "$id suite green"
  return 0
}

run_card "TC-029" "TC-029-batch-A1-reliability.md" \
  "Implement TC-029 exactly: locks table and rebase/MR lock scopes, (job_id,round) and (job_id,ci_event_id) idempotency, per-role budget with budget_realloc, escalation SLA sweep with no duplicate alerts, DLQ after two escalations, and replay that never calls a model or GitLab. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-030" "TC-030-batch-A2-review-semantics.md" \
  "Implement TC-030: context isolation so the coder never receives issue text, rules-before-models with zero model calls on protected paths/labels/secrets, genuinely parallel four-reviewer execution within slowest+arbiter, and approval binding on verdict_hash plus context_hash. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-031" "TC-031-batch-B-decision-view.md" \
  "Implement TC-031: the /reviews page with four reviewer reports plus the arbiter conclusion, fold levels derived from the verdict, one-click ESCALATED actions with a server-side 50-character override reason, and the handoff node with reason plus context summary. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-032" "TC-032-batch-C-calibration.md" \
  "Implement TC-032: calibration badges and dashed rail, budget overrun and transfer rendering from the realloc decisions, the standalone /budget cross-job view, and audit links to the exact decision rows. Keep the Chinese identifiers verbatim. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-033" "TC-033-batch-D-timeline.md" \
  "Implement TC-033: modes A/B/C on the chain view with A as default, calibration rail referencing ids only, the 1000-event 90-day fixture under 2 seconds with a bounded statement count, auto-pause requiring two clean runs to resume, and root_cause in the monthly report. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-034" "TC-034-phase5-github-adapter.md" \
  "Implement TC-034: the SourceAdapter port, the GitHub adapter over httpx, source selection by settings, the parity test proving both adapters produce identical decisions and identical why output, the guard test keeping provider names out of the core, and docs/adapters.md with the honest capability matrix. Report the measured cost. Suite green, commit to main and push. No branches, no PRs." || exit 2

say "PIPELINE COMPLETE head=$(git log --oneline -1)"
