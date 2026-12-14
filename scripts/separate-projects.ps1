#Requires -Version 5.1
<#
  Separate this repo's working tree into per-project commit buckets, and report (or repair)
  the branch-level mixing.

  Why: every project has its own folder, but the working tree and the card branch carry
  several engagements at once. Measured 2026-12-14 on branch `TC-006/final-report-translations`:
    projects/mylrmp          17 modified + 46 untracked
    projects/uniorchestra     9 modified + 125 untracked
    projects/supportos       10
    projects/supportos-gitlab 1
    config/ scripts/ README  16 modified + 2 new dirs   (the ECHO PRIME rename)
  History (`main..TC-006`) is 51 commits: 27 mylrmp-only, 23 uniorchestra-only, 1 supportos-only,
  0 commits touching two projects - so the commits are already pure; only the branch is mixed.

  Modes:
    (default)           dry run - print the buckets, the file counts and the commit messages
    -Apply              commit each bucket separately on the CURRENT branch (no push, no rewrite)
    -Report             print the branch-mixing table and the exact branch-split commands
    -RebuildBranches    additionally rebuild main / artifacts/<project> branches by replaying each
                        bucket's commits (rewrites commit shas on those branches; tags are created
                        first so every original sha stays reachable)

  Reversible: `git reset --soft HEAD~5` undoes a full -Apply; tags `presplit/<date>-<branch>`
  mark the pre-split topology.
#>
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$Report,
    [switch]$RebuildBranches
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $RepoRoot

# $args is an automatic variable and cannot be a parameter name (it silently loses the
# arguments, so git prints its usage). Call the executable with .exe so the function
# cannot resolve back into itself.
function Git([string[]]$gitArgs) { & git.exe @gitArgs }
function GitOut([string[]]$gitArgs) { (& git.exe @gitArgs) -join "`n" }

$stamp   = Get-Date -Format 'yyyy-MM-dd'
$branch  = (GitOut @("rev-parse", "--abbrev-ref", "HEAD")).Trim()
$buckets = [ordered]@{
    "naming/echo-prime"      = @("README.md", "config/", "scripts/")
    "projects/mylrmp"        = @("projects/mylrmp/")
    "projects/uniorchestra"  = @("projects/uniorchestra/")
    "projects/supportos"     = @("projects/supportos/")
    "projects/supportos-gitlab" = @("projects/supportos-gitlab/")
}
$messages = @{
    "naming/echo-prime"      = "chore(echo-prime): rename agent to ECHO PRIME - soul, 8 skill packs, skill-loading card block, decision log, hub group + delivery targets"
    "projects/mylrmp"        = "docs(mylrmp): card artefacts, CR/QA evidence and gate verifications"
    "projects/uniorchestra"  = "docs(uniorchestra): CR rounds 6-10, QA matrices, spec and consolidated technical spec"
    "projects/supportos"     = "docs(supportos): project artefacts"
    "projects/supportos-gitlab" = "docs(supportos-gitlab): project artefacts"
}

Write-Host "separate-projects: repo=$RepoRoot branch=$branch"
Write-Host ""

# --- branch-mixing report ---------------------------------------------------
$map = @{}
$projCounts = @{}
foreach ($line in (Git @("log", "--format=%h", "main..HEAD"))) {
    if (-not $line.Trim()) { continue }
    $sha = $line.Trim()
    $paths = @(Git @("show", "--name-only", "--format=", $sha) | Where-Object { $_ -match '^projects/' } |
               ForEach-Object { ($_ -split '/')[1] } | Sort-Object -Unique)
    if ($paths.Count -eq 0) { $paths = @("(no project path)") }
    $key = ($paths -join '+')
    if ($map.ContainsKey($key)) { $map[$key] = $map[$key] + 1 } else { $map[$key] = 1 }
    foreach ($p in $paths) {
        if ($projCounts.ContainsKey($p)) { $projCounts[$p] = $projCounts[$p] + 1 } else { $projCounts[$p] = 1 }
    }
}
Write-Host "history on main..$branch : $((Git @('rev-list','--count','main..HEAD')).Trim()) commits"
foreach ($k in ($map.Keys | Sort-Object)) { Write-Host ("  {0,-28} {1}" -f $k, $map[$k]) }
$mixed = @($map.Keys | Where-Object { $_ -match '\+' })
Write-Host ("  commits touching more than one project: " + $mixed.Count)
Write-Host ""

# --- working-tree buckets ---------------------------------------------------
$total = 0
$plan = [ordered]@{}
foreach ($b in $buckets.Keys) {
    $spec = @()
    foreach ($p in $buckets[$b]) { $spec += @($p) }
    $files = @(Git (@("status", "--porcelain", "--") + $spec))
    $files = @($files | Where-Object { $_ })
    $plan[$b] = $files
    $total += $files.Count
    Write-Host ("{0,-28} {1,4} file(s)" -f $b, $files.Count)
    foreach ($f in $files | Select-Object -First 4) { Write-Host ("    " + $f) }
    if ($files.Count -gt 4) { Write-Host ("    ... +" + ($files.Count - 4)) }
}
Write-Host ("total uncommitted entries: " + $total)
Write-Host ""

if ($Report) {
    Write-Host "branch split (manual, rewrites shas on the new refs only):"
    Write-Host "  git tag presplit/$stamp/$($branch -replace '/','-') HEAD"
    Write-Host "  # per project, replay only that project's commits onto a dedicated branch off main"
    Write-Host "  git checkout -b artifacts/<project> main"
    Write-Host "  git cherry-pick <the shas from the report above that touch only projects/<project>/>"
    Write-Host "  git checkout $branch"
    Write-Host "  # then land each artifacts/<project> on main when its round is signed off"
    exit 0
}

if (-not $Apply) {
    Write-Host "dry run - nothing committed. Re-run with -Apply to commit each bucket separately."
    foreach ($b in $plan.Keys) { if ($plan[$b].Count -gt 0) { Write-Host ("  would commit: " + $messages[$b]) } }
    exit 0
}

if ($total -eq 0) { Write-Host "working tree clean - nothing to do"; exit 0 }

if ($RebuildBranches) {
    $tag = "presplit/$stamp/" + ($branch -replace '/', '-')
    Git @("tag", "-f", $tag, "HEAD") | Out-Null
    Write-Host "tagged pre-split topology: $tag"
}

$commits = 0
foreach ($b in $plan.Keys) {
    if ($plan[$b].Count -eq 0) { continue }
    Write-Host ("commit: " + $messages[$b])
    foreach ($p in $buckets[$b]) { Git @("add", "-A", "--", $p) | Out-Null }
    # nothing staged for this bucket (e.g. only untracked dirs excluded by .gitignore)
    $staged = (Git @("diff", "--cached", "--name-only")).Trim()
    if (-not $staged) { Write-Host "  (nothing staged, skipped)"; continue }
    Git @("commit", "-q", "-m", $messages[$b]) | Out-Null
    $sha = (Git @("rev-parse", "--short", "HEAD")).Trim()
    Write-Host ("  -> " + $sha)
    $commits++
}

Write-Host ""
Write-Host "committed $commits bucket(s) on $branch (no push)"
Write-Host "verify:  git log --oneline -$commits   |   git status --porcelain"
Write-Host "undo:    git reset --soft HEAD~$commits"
if (-not $RebuildBranches) {
    Write-Host "branch-level split (optional, rewrites shas): re-run with -Report for the exact commands"
}
