#Requires -Version 5.1
<#
  Launch one DevTeam role as a headless agent on this machine.
  Reads the role's soul YAML, builds a full role card (soul + team rules +
  project context + task), runs it on the role's backend (hermes or opencode),
  logs the run, and dual-writes the completion line to the Hub group.

  Usage:
    .\scripts\launch-role.ps1 -Role 07-dev -Project fsi-apk -Task "Implement T-014 offline cache"
    .\scripts\launch-role.ps1 -Role 01-leader -Task "Issue task cards for project fsi-apk" -NoDualWrite
    .\scripts\launch-role.ps1 -Role 09-qa -Project fsi-apk -Task "..." -Resume -Yolo

  -Resume: continue the role's existing session for this project (stateful hand-offs).
  -Yolo:   auto-approve backend permission prompts (hermes --yolo / opencode --auto).
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^(01-leader|02-spec|03-trans-ms|04-trans-en|05-trans-zh|06-design|07-dev|08-cr|09-qa|10-devops|11-git|12-monitor)$')]
    [string]$Role,

    [string]$Project = "",

    [Parameter(Mandatory = $true)]
    [string]$Task,

    [string]$TaskFile = "",

    [switch]$NoDualWrite,
    [switch]$Resume,
    [switch]$Yolo,
    [switch]$Quiet,
    # Write the role card and stop. Used to verify what a role would receive
    # (skills, GitHub block, project context) without spending a backend run.
    [switch]$CardOnly
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $RepoRoot
$stamp = Get-Date -Format 'yyyy-MM-dd'

# -TaskFile: read the task text from disk so large multi-line tasks never
# cross a process command line (quoting corruption). Placeholder -Task "." is ignored.
if ($TaskFile) {
    if (-not (Test-Path -LiteralPath $TaskFile)) { throw "task file not found: $TaskFile" }
    $Task = (Get-Content -LiteralPath $TaskFile -Raw).Trim()
}

function Write-Step($msg) { if (-not $Quiet) { Write-Host "[launch] $msg" } }

# --- resolve backends -------------------------------------------------------
$HermesExe = $null
$candidate = Join-Path $env:LOCALAPPDATA "hermes\bin\hermes.exe"
if (Test-Path -LiteralPath $candidate) { $HermesExe = $candidate }
else {
    $cmd = Get-Command hermes -ErrorAction SilentlyContinue
    if ($cmd) { $HermesExe = $cmd.Source }
}
if (-not $HermesExe) { throw "hermes.exe not found (checked %LOCALAPPDATA%\hermes\bin and PATH)" }

$OpencodeExe = $null
$ocCandidates = Get-ChildItem -Path (Join-Path $env:APPDATA "ai.opencode.desktop\cli") -Filter "opencode-cli.exe" -Recurse -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending
if ($ocCandidates) { $OpencodeExe = $ocCandidates[0].FullName }
else {
    $cmd = Get-Command opencode -ErrorAction SilentlyContinue
    if ($cmd) { $OpencodeExe = $cmd.Source }
}
if (-not $OpencodeExe) { throw "opencode CLI not found (checked ai.opencode.desktop\cli and PATH)" }

# --- read role soul + team rules -------------------------------------------
$agentYaml = Join-Path $RepoRoot "config\agents\$Role.yaml"
if (-not (Test-Path -LiteralPath $agentYaml)) { throw "role file missing: config/agents/$Role.yaml" }
$yamlText = Get-Content -LiteralPath $agentYaml -Raw -Encoding UTF8

$backendMatch = [regex]::Match($yamlText, '(?m)^\s{2}backend:\s*(\S+)')
if (-not $backendMatch.Success) { throw "cannot read soul.backend from $Role.yaml" }
$backend = $backendMatch.Groups[1].Value
$tagMatch = [regex]::Match($yamlText, '(?m)^\s{2}tag:\s*(\S+)')
$tag = if ($tagMatch.Success) { $tagMatch.Groups[1].Value } else { "[$Role]" }

$rulesPath = Join-Path $RepoRoot "config\team-rules.md"
$rulesText = Get-Content -LiteralPath $rulesPath -Raw -Encoding UTF8

# --- project context --------------------------------------------------------
$projectDir = ""
if ($Project) {
    $projectDir = Join-Path $RepoRoot "projects\$Project"
    if (-not (Test-Path -LiteralPath $projectDir)) {
        throw "project not found: projects/$Project (run scripts\new-project.ps1 -Slug $Project first)"
    }
}

# --- build role card --------------------------------------------------------
$cardPath = Join-Path $RepoRoot ".launch\$Role-$stamp.md"
New-Item -ItemType Directory -Force -Path (Join-Path $RepoRoot ".launch") | Out-Null
$card = @(
    "You are the $tag mask of ECHO PRIME, running on node workforce-win11.",
    "Your role definition (binding):",
    "",
    $yamlText,
    "",
    "Team rules (binding for all 12 roles):",
    "",
    $rulesText,
    "",
    "Project context:",
    "  slug: " + $(if ($Project) { $Project } else { "(none - run without a project)" }),
    "  root: " + $(if ($Project) { "projects/$Project/" } else { "" }),
    "  your directory: " + $(if ($Project) { "projects/$Project/" + ($Role -replace '^\d+-(.+)', '$1') + "-dir (the role's numbered subdir per team rules)" } else { "n/a" }),
    "  cli log: " + $(if ($Project) { "projects/$Project/log/cli/${Role}_$stamp.log" } else { "log/${Role}_$stamp.log" }),
    ""
)

# --- GitHub block -----------------------------------------------------------
# config/github.yaml is the single source of truth (push model, fork/upstream,
# PR mode). The scripts do the work so no role hand-writes git/gh commands.
$ghBlock = @()
if ($Role -in @("11-git", "10-devops")) {
    $shipProject = if ($Project) { " -Project $Project" } else { "" }
    # Resolve the project's delivery target so the card names the real repo/branch.
    $projRepo = ""
    $projBase = ""
    $ghCfgPath = Join-Path $RepoRoot "config\github.yaml"
    if ($Project -and (Test-Path -LiteralPath $ghCfgPath)) {
        $ghCfgText = Get-Content -LiteralPath $ghCfgPath -Raw -Encoding UTF8
        $mRepo = [regex]::Match($ghCfgText, "(?m)^\s*" + [regex]::Escape($Project) + "_repo:\s*(\S+)")
        if ($mRepo.Success) { $projRepo = $mRepo.Groups[1].Value }
        $mBase = [regex]::Match($ghCfgText, "(?m)^\s*" + [regex]::Escape($Project) + "_base_branch:\s*(\S+)")
        if ($mBase.Success) { $projBase = $mBase.Groups[1].Value }
    }
    $ghBlock = @(
        "GitHub access (gh CLI authenticated on this node; token lives in the OS keyring - never print or copy it):",
        "  config:    config/github.yaml (per-project repo, base branch, push model, PR mode)",
        "  preflight: pwsh ./scripts/gh-doctor.ps1 -Project $Project   (must print PASSED before any remote work)",
        "  ship:      pwsh ./scripts/gh-ship.ps1 -Branch {task-id}/{short-slug} -Title `"<conventional title>`"$shipProject"
    )
    if ($projRepo) {
        $ghBlock += @(
            "  target:    project code ships to $projRepo (base branch $projBase) - NEVER to this team repo;",
            "             this repo only receives the project artefacts under projects/$Project/",
            "  workdir:   code changes are committed in the project clone (see ${Project}_workdir in config), then shipped"
        )
    }
    $ghBlock += @(
        "  read:      gh pr list|view|diff|checks --repo <target>",
        "  rules:     task branches only; draft PRs to the base branch; never merge or force-push yourself; test/CR/QA evidence goes in the PR body"
    )
}
elseif ($Role -in @("06-design", "07-dev", "08-cr", "09-qa")) {
    $devTarget = ""
    $ghCfgPath2 = Join-Path $RepoRoot "config\github.yaml"
    if ($Project -and (Test-Path -LiteralPath $ghCfgPath2)) {
        $ghCfgText2 = Get-Content -LiteralPath $ghCfgPath2 -Raw -Encoding UTF8
        $mT = [regex]::Match($ghCfgText2, "(?m)^\s*" + [regex]::Escape($Project) + "_repo:\s*(\S+)")
        if ($mT.Success) { $devTarget = $mT.Groups[1].Value }
    }
    if (-not $devTarget) { $devTarget = "andrewngg/battlestar-devteam" }
    $ghBlock = @(
        "GitHub access (read-only for this role; gh CLI authenticated on this node):",
        "  gh pr list|view|diff|checks --repo $devTarget ; gh issue list|view",
        "  Push and merge are [Git]'s job. Work on the project clone; quote the PR link in your hand-off."
    )
}

# --- skills block -----------------------------------------------------------
# The role's yaml carries the pack lists (skills.always / skills.on_demand).
# Rendering the resolved paths into the card is what makes "load your skills"
# an instruction the role can follow instead of a slogan: the card names the
# files, and the role reads them before its first edit.
$skillBlocks = @()
$mAlways = [regex]::Match($yamlText, '(?m)^\s+always:\s*\[([^\]]*)\]')
$mOnDemand = [regex]::Match($yamlText, '(?m)^\s+on_demand:\s*\[([^\]]*)\]')
function Resolve-Packs([string]$list) {
    @($list -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
}
$alwaysPacks = if ($mAlways.Success) { Resolve-Packs $mAlways.Groups[1].Value } else { @() }
$onDemandPacks = if ($mOnDemand.Success) { Resolve-Packs $mOnDemand.Groups[1].Value } else { @() }
if ($alwaysPacks.Count -gt 0 -or $onDemandPacks.Count -gt 0) {
    $soulPath = Join-Path $RepoRoot "config\soul\ECHO_PRIME.md"
    $mapPath = Join-Path $RepoRoot "config\skills\SKILL-MAP.md"
    $skillBlocks = @(
        "Skills (binding - read before your first edit):",
        "  soul:       $soulPath",
        "  load map:   $mapPath",
        "  always (read in full now):"
    )
    foreach ($p in $alwaysPacks) {
        $skillBlocks += "    - $p : " + (Join-Path $RepoRoot "config\skills\$p\SKILL.md")
    }
    if ($onDemandPacks.Count -gt 0) {
        $skillBlocks += "  on demand (read in full only if the task touches its subject):"
        foreach ($p in $onDemandPacks) {
            $skillBlocks += "    - $p : " + (Join-Path $RepoRoot "config\skills\$p\SKILL.md")
        }
    }
    $skillBlocks += @(
        "  rule:       precedence is team rules > role yaml > task card > skill pack > upstream;",
        "              when a pack and this task disagree, the task wins for this round and the",
        "              conflict is reported to [Leader] as a finding - never silently reconciled.",
        "  cite:       name the packs you used in your hand-off so [CR]/[QA] grade the same doctrine."
    )
}

$card = ($card + $(if ($ghBlock.Count -gt 0) { @("") + $ghBlock + @("") } else { @() }) +
         $(if ($skillBlocks.Count -gt 0) { @("") + $skillBlocks + @("") } else { @() }) +
         @("TASK:", $Task)) -join "`n"
Set-Content -LiteralPath $cardPath -Value $card -Encoding UTF8
Write-Step "role=$Role backend=$backend project=$Project card=$cardPath"
if ($CardOnly) { Write-Step "card only - backend not run"; exit 0 }

# --- run the backend --------------------------------------------------------
# Backends emit UTF-8. PowerShell decodes a native child's stdout with the OEM
# console code page (IBM437 on this node), which transcribes every non-ASCII
# hand-off into cp437 glyphs before it reaches the group log. Set the console
# encodings here, before the first native call, so capture is UTF-8 clean.
try {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [Console]::OutputEncoding = $utf8
    $OutputEncoding = $utf8
} catch { }

function Repair-Run([string]$chunk) {
    if (-not $chunk) { return $chunk }
    try {
        $bytes = [Text.Encoding]::GetEncoding(437).GetBytes($chunk)
        # throwOnInvalidBytes=false -> a mid-character truncation yields U+FFFD
        # only at the tail, which is exactly what a 160-char log cut produces.
        $fixed = (New-Object System.Text.UTF8Encoding($false, $false)).GetString($bytes).Replace([string][char]0xFFFD, '')
        if ($fixed -match '[\u3000-\u9FFF]' -and $fixed -notmatch '\uFFFD') { return $fixed }
    } catch { }
    return $chunk
}

function Repair-Mojibake([string]$s) {
    # A UTF-8 stream decoded as cp437 (OEM 437 console) arrives as glyph soup.
    # Reversing is lossless, but only per contiguous cp437 run: a correctly
    # decoded character in the same line (an em dash, say) breaks a whole-string
    # round-trip.
    if (-not $s) { return $s }
    if ($s -notmatch '[\u00C2-\u00C5\u03A3\u03C3\u2500-\u257F\u00A3\u00BF\u20AC]') { return $s }
    $cp = [Text.Encoding]::GetEncoding(437).GetString([byte[]](0..255))
    $out = New-Object System.Text.StringBuilder
    $buf = New-Object System.Text.StringBuilder
    foreach ($ch in $s.ToCharArray()) {
        if ($cp.IndexOf($ch) -ge 0) { [void]$buf.Append($ch) }
        else {
            if ($buf.Length -gt 0) { [void]$out.Append((Repair-Run $buf.ToString())); [void]$buf.Clear() }
            [void]$out.Append($ch)
        }
    }
    if ($buf.Length -gt 0) { [void]$out.Append((Repair-Run $buf.ToString())) }
    return $out.ToString()
}


$sessionName = "$Role" + $(if ($Project) { "-$Project" } else { "" })
$outFile = Join-Path $RepoRoot ".launch\$Role-$stamp.out.txt"

if ($backend -eq "hermes") {
    $cmdArgs = @("chat", "--query-file", $cardPath, "-Q", "--oneshot", "--source", "tool")
    if ($Resume) { $cmdArgs += @("--continue", $sessionName, "--create-if-missing") }
    if ($Yolo) { $cmdArgs += "--yolo" }
    $prevEAP = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    $outText = & $HermesExe @cmdArgs 2>&1
    $exit = $LASTEXITCODE
    $ErrorActionPreference = $prevEAP
    $outText | Out-File -FilePath $outFile -Encoding utf8
    if (-not $Quiet) { $outText | Write-Host }
}
elseif ($backend -eq "opencode") {
    # All opencode roles run on the local magpie gateway routing model.
    $ocArgs = @("run", "-m", "magpie/group/coder-free", "--file", $cardPath)
    if ($Resume) { $ocArgs += @("--session", $sessionName) }
    if ($Yolo) { $ocArgs += "--auto" }
    # The role card travels as an attached file; the inline message stays short
    # so Windows argument quoting can never corrupt it.
    $msg = "Attached file is your role card. Complete the TASK section exactly as the role definition and team rules require. All inter-agent text in English. End with your one-line hand-off: $tag <what you did> - <status>."
    $prevEAP = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    $outText = & $OpencodeExe @ocArgs $msg 2>&1
    $exit = $LASTEXITCODE
    $ErrorActionPreference = $prevEAP
    $outText | Out-File -FilePath $outFile -Encoding utf8
    if (-not $Quiet) { $outText | Write-Host }
}
else {
    throw "unknown backend '$backend' for $Role (expected hermes or opencode)"
}

$exit = if ($null -eq $exit) { 0 } else { [int]$exit }
$outText = if ($outText) { ($outText -join "`n") } else { "" }
$outText = Repair-Mojibake $outText
Write-Step "backend exit=$exit"

# --- run log + dual-write ---------------------------------------------------
$noise = '^session_id|^System\.Management|^RemoteException|^\s*$'
$meaningful = $outText -split "`n" | Where-Object { $_.Trim() -and $_ -notmatch $noise }
$lastLine = if ($meaningful) { $meaningful | Select-Object -Last 1 } else { "" }
if (-not $lastLine) { $lastLine = "(no output)" }
if ($lastLine.Length -gt 160) { $lastLine = $lastLine.Substring(0, 160) + "..." }
$groupLine = "$tag task done - $lastLine"

$cliLogDir = if ($Project) { Join-Path $projectDir "log\cli" } else { Join-Path $RepoRoot "log" }
New-Item -ItemType Directory -Force -Path $cliLogDir | Out-Null
$cliLog = Join-Path $cliLogDir "${Role}_$stamp.log"
$ts = Get-Date -Format o
Add-Content -LiteralPath $cliLog -Value "$ts [$tag] launched backend=$backend exit=$exit" -Encoding UTF8
Add-Content -LiteralPath $cliLog -Value "$ts [$tag] $groupLine" -Encoding UTF8

if (-not $NoDualWrite -and $Project) {
    $dw = Join-Path $RepoRoot "scripts\dual-write.ps1"
    & $dw -Project $Project -Role $Role -Message $groupLine -Quiet | Out-Null
    Write-Step "dual-write posted (see projects/$Project/log/hub/ for hub push status)"
}

Write-Step "done: $groupLine"
if ($exit -ne 0) { Write-Warning "backend exited $exit - inspect .launch\$Role-$stamp.out.txt" }
exit $exit
