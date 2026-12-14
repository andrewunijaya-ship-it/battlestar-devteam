#Requires -Version 5.1
<#
  Mirror the repo's skill packs into the ECHO PRIME Hermes profile so the agent can
  load them by name (skill_view) as well as by path inside a role card.

  Single source of truth is config/skills/ in this repo. This script only copies.
  Run it after editing a pack; validate.ps1 checks the repo side.

    .\scripts\sync-skills.ps1                 # copy into the default profile
    .\scripts\sync-skills.ps1 -Profile echo-prime
    .\scripts\sync-skills.ps1 -WhatIfOnly     # list what would change
#>
[CmdletBinding()]
param(
    [string]$Profile = "echo-prime",
    [switch]$WhatIfOnly
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$src = Join-Path $RepoRoot "config\skills"
$profileRoot = Join-Path $env:LOCALAPPDATA "hermes\profiles\$Profile"
$dst = Join-Path $profileRoot "skills\echo-prime"

if (-not (Test-Path -LiteralPath $src)) { throw "no skill packs at $src" }
if (-not (Test-Path -LiteralPath $profileRoot)) { throw "hermes profile not found: $profileRoot" }

$packs = @(Get-ChildItem -LiteralPath $src -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") })
if ($packs.Count -eq 0) { throw "no pack with a SKILL.md under $src" }

Write-Host "sync-skills: $($packs.Count) packs -> $dst"
if (-not $WhatIfOnly) { New-Item -ItemType Directory -Force -Path $dst | Out-Null }

$copied = 0
foreach ($pack in $packs) {
    $target = Join-Path $dst $pack.Name
    $skillFile = Join-Path $pack.FullName "SKILL.md"
    $needsCopy = $true
    if (Test-Path -LiteralPath (Join-Path $target "SKILL.md")) {
        $a = (Get-FileHash -LiteralPath $skillFile -Algorithm SHA256).Hash
        $b = (Get-FileHash -LiteralPath (Join-Path $target "SKILL.md") -Algorithm SHA256).Hash
        $needsCopy = $a -ne $b
    }
    if (-not $needsCopy) { Write-Host ("  same  " + $pack.Name); continue }
    if ($WhatIfOnly) { Write-Host ("  would copy  " + $pack.Name); continue }
    New-Item -ItemType Directory -Force -Path $target | Out-Null
    Copy-Item -LiteralPath $skillFile -Destination (Join-Path $target "SKILL.md") -Force
    Write-Host ("  copy  " + $pack.Name)
    $copied++
}

# The map and the attribution table are read by the agent, not discovered as skills.
if (-not $WhatIfOnly) {
    $docs = Join-Path $dst "_docs"
    New-Item -ItemType Directory -Force -Path $docs | Out-Null
    foreach ($f in @("SKILL-MAP.md", "ATTRIBUTION.md")) {
        $from = Join-Path $src $f
        if (Test-Path -LiteralPath $from) { Copy-Item -LiteralPath $from -Destination (Join-Path $docs $f) -Force }
    }
}

Write-Host ("sync-skills: done, $copied pack(s) copied")
