#!/usr/bin/env bash
# UniOrchestra build pipeline v3 — TC-028 .. TC-034, one card at a time, suite gate between cards.
# Fixes v2: counts only real `run --standalone` jobs (never the desktop `serve --service` daemon),
# and runs TC-028 itself as the first card instead of waiting for it.
set -u

REPO="C:/Users/Admin/work/uniorchestra"
CARDS="C:/Users/Admin/battlestar-devteam/projects/uniorchestra/00-brief"
LOG="$CARDS/../log/pipeline/pipeline-$(date +%Y%m%d-%H%M).log"
PY="$REPO/.venv/Scripts/python.exe"
OC="$APPDATA/ai.opencode.desktop/cli/2.4.5-x64/opencode-cli.exe"
mkdir -p "$(dirname "$LOG")"

export UNIORCHESTRA_PG_DSN="postgresql://postgres@127.0.0.1:55432/uniorchestra"

KEYLINE=$(grep -i "deepseek" "$LOCALAPPDATA/hermes/.env" | grep -i "key" | head -1)
export DEEPSEEK_API_KEY=$(printf '%s' "${KEYLINE#*=}" | tr -d '\r"')

cd "$REPO" || exit 1

say() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
head_sha() { git rev-parse --short HEAD; }

job_count() {
  powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \"Name='opencode-cli.exe'\" | Where-Object { \$_.CommandLine -like '*run --standalone*' } | Measure-Object).Count" | tr -d '\r'
}

say "pipeline v3 start; key chars ${#DEEPSEEK_API_KEY}; head $(head_sha)"

run_card() {
  local id="$1" file="$2" prompt="$3"
  local before after rc prc waited
  before=$(head_sha)
  waited=0
  while [ "$(job_count)" -gt 0 ] && [ $waited -lt 2400 ]; do sleep 15; waited=$((waited+15)); done
  say "=== $id start head=$before ==="
  "$OC" run --standalone -m deepseek/deepseek-flash --auto --file "$CARDS/$file" "$prompt" >>"$LOG" 2>&1
  rc=$?
  after=$(head_sha)
  say "$id agent exit=$rc head=$after"
  "$PY" -m pytest -q >>"$LOG" 2>&1
  prc=$?
  if [ $prc -ne 0 ]; then
    say "$id SUITE RED — pipeline stops here"
    return 1
  fi
  if [ "$before" = "$after" ]; then say "$id WARNING no commit produced"; fi
  say "$id suite green head=$after"
  return 0
}

run_card "TC-028" "TC-028-orca-brain-roster.md" \
  "Implement TC-028: the orca brain roster with providers roles and policy stored in settings, provider keys encrypted, roster_hash and the five id provider pairs stamped on every verdict, the explicit single provider caveat, the model providers roles policy and validate commands, MODEL roster_changed audit decisions, the Brain settings page, and real review calls with temperature enforcement and parse_error handling. The DeepSeek key is in DEEPSEEK_API_KEY; never print it. Suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-029" "TC-029-batch-A1-reliability.md" \
  "Implement TC-029 exactly: locks table and rebase and MR lock scopes, idempotency on job round and ci event, per role budget with budget_realloc decisions, escalation SLA sweep with no duplicate alerts, DLQ after two escalations, and replay that never calls a model or GitLab. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-030" "TC-030-batch-A2-review-semantics.md" \
  "Implement TC-030: context isolation so the coder never receives issue text, rules before models with zero model calls on protected paths labels and secrets, genuinely parallel four reviewer execution within slowest plus arbiter, and approval binding on verdict hash and context hash. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-031" "TC-031-batch-B-decision-view.md" \
  "Implement TC-031: the reviews page with four reviewer reports plus the arbiter conclusion, fold levels derived from the verdict, one click escalated actions with a server side 50 character override reason, and the handoff node with reason plus context summary. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-032" "TC-032-batch-C-calibration.md" \
  "Implement TC-032: calibration badges and dashed rail, budget overrun and transfer rendering from the realloc decisions, the standalone budget view, and audit links to the exact decision rows. Keep the Chinese identifiers verbatim. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-033" "TC-033-batch-D-timeline.md" \
  "Implement TC-033: modes A B and C on the chain view with A as default, calibration rail referencing ids only, the 1000 event 90 day fixture under 2 seconds with a bounded statement count, auto pause requiring two clean runs to resume, and root cause in the monthly report. Tests named in the card, suite green, commit to main and push. No branches, no PRs." || exit 2

run_card "TC-034" "TC-034-phase5-github-adapter.md" \
  "Implement TC-034: the SourceAdapter port, the GitHub adapter over httpx, source selection by settings, the parity test proving both adapters produce identical decisions and identical why output, the guard test keeping provider names out of the core, and docs/adapters.md with the honest capability matrix. Report the measured cost. Suite green, commit to main and push. No branches, no PRs." || exit 2

say "PIPELINE COMPLETE head=$(head_sha)"
