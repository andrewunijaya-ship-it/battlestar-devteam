#Requires -Version 5.1
<#
  Dual-write a deliverable to CLI transcript + Hub group (mirrored locally).
  One-shot: never starts a service; Hub push has a short timeout and failures
  are queued instead of blocking the caller.

  Example:
    .\scripts\dual-write.ps1 -Project fsi-apk -Role Dev `
      -Message "[Dev] PR #42 opened: add offline cache - ready for CR." `
      -Artifact "projects/fsi-apk/03-dev/T-014/"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Project,

    [Parameter(Mandatory = $true)]
    [ValidatePattern('^(01-leader|02-spec|03-trans-ms|04-trans-en|05-trans-zh|06-design|07-dev|08-cr|09-qa|10-devops|11-git|12-monitor)$')]
    [string]$Role,

    [Parameter(Mandatory = $true)]
    [string]$Message,

    [string]$Artifact = "",
    [string]$Group,
    [string]$HubUrl,
    [int]$TimeoutSec = 5,
    [switch]$SkipHub,
    [switch]$Quiet
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$ProjectDir = Join-Path $RepoRoot "projects\$Project"
if (-not (Test-Path -LiteralPath $ProjectDir)) { throw "project not found: projects/$Project" }

$configPath = Join-Path $RepoRoot "config\hub.yaml"
$config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8
if (-not $Group) {
    $m = [regex]::Match($config, '(?m)^\s{2}group_id:\s*(\S+)\s*$')
    $Group = if ($m.Success) { $m.Groups[1].Value } else { "echo-prime" }
}
if (-not $HubUrl) {
    $m = [regex]::Match($config, '(?m)^\s{2}url:\s*(\S+)\s*$')
    $HubUrl = if ($m.Success) { $m.Groups[1].Value } else { "http://localhost:8080" }
}

$stamp = Get-Date -Format 'yyyy-MM-dd'
$ts = Get-Date -Format o
$cliDir = Join-Path $ProjectDir "log\cli"
$hubDir = Join-Path $ProjectDir "log\hub"
New-Item -ItemType Directory -Force -Path $cliDir, $hubDir | Out-Null

$cliLog = Join-Path $cliDir "${Role}_$stamp.log"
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

$hubLog = Join-Path $hubDir "${stamp}_group.log"

# Single choke point for the group log: repair any transcoded UTF-8 before it is
# written here, in the hub payload, or queued as pending JSON.
$Message = Repair-Mojibake $Message
if ($Artifact) { $Artifact = Repair-Mojibake $Artifact }

$status = "hub_push: skipped"
if (-not $SkipHub) {
    $payload = @{
        group   = $Group
        project = $Project
        role    = $Role
        message = $Message
        artifact = $Artifact
        sent_at = $ts
    } | ConvertTo-Json -Compress
    try {
        $uri = ($HubUrl.TrimEnd('/')) + "/groups/" + $Group + "/messages"
        Invoke-RestMethod -Uri $uri -Method Post -Body $payload -ContentType "application/json; charset=utf-8" -TimeoutSec $TimeoutSec | Out-Null
        $status = "hub_push: ok"
    } catch {
        $status = "hub_push: failed ($($_.Exception.Message))"
        $pending = Join-Path $hubDir "pending-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"
        Set-Content -LiteralPath $pending -Value $payload -Encoding UTF8
    }
}

Add-Content -LiteralPath $cliLog -Value "$ts [$Role] $Message" -Encoding UTF8
if ($Artifact) {
    Add-Content -LiteralPath $cliLog -Value "$ts [$Role] artifact: $Artifact" -Encoding UTF8
}
Add-Content -LiteralPath $hubLog -Value "$ts $Message" -Encoding UTF8
Add-Content -LiteralPath $hubLog -Value "$ts [$Role] $status" -Encoding UTF8

Write-Host "[dual-write] cli=$([System.IO.Path]::GetFileName($cliLog)) hub=$([System.IO.Path]::GetFileName($hubLog)) $status"
if (-not $Quiet -and -not $SkipHub -and $status -ne "hub_push: ok") {
    Write-Warning "Hub push did not succeed; message queued under log/hub/."
}
