#Requires -Version 5.1
<#
  Retire the old Hermes profile directory `profiles\battlestar-devteam`.

  Run this with Hermes CLOSED (desktop app quit). The directory cannot be renamed or
  deleted while the gateway process is alive: that process also serves the desktop chat,
  so `hermes gateway stop` refuses ("1 live session would be interrupted") and both
  Rename-Item and `mv` fail with "Access is denied".

  Order of operations:
    1. warn + stop if the Hermes desktop app is still running (override: -Force),
    2. stop the gateway via the CLI; if it refuses, kill the gateway process by command
       line (`hermes_cli.main ... gateway run`),
    3. wait for the directory handle to drop (60 s, then report),
    4. rename the directory, then delete it (10 retries),
    5. restart the gateway (`gateway ensure`) unless -NoRestart,
    6. print `gateway list` and append everything to
       %LOCALAPPDATA%\hermes\profiles\_retirement.log

  Usage (PowerShell, after quitting Hermes):
    powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\Admin\battlestar-devteam\scripts\finish-profile-retirement.ps1
    ... -NoRestart   # leave the gateway down, start Hermes yourself
    ... -Force       # proceed even if the desktop app looks open
    ... -WhatIf      # report what is blocking, change nothing
#>
[CmdletBinding()]
param(
    [string]$OldName = "battlestar-devteam",
    [switch]$NoRestart,
    [switch]$Force,
    [switch]$WhatIf
)

$ErrorActionPreference = "Continue"
$profiles = Join-Path $env:LOCALAPPDATA "hermes\profiles"
$log      = Join-Path $profiles "_retirement.log"
$hermes   = Join-Path $env:LOCALAPPDATA "hermes\bin\hermes.exe"
$old      = Join-Path $profiles $OldName
$trashName = "_deleted-" + $OldName + "-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
$trash    = Join-Path $profiles $trashName

function Log($msg) {
    $line = "{0} {1}" -f (Get-Date -Format 'yyyy-MM-ddTHH:mm:ss'), $msg
    Add-Content -LiteralPath $log -Value $line -Encoding UTF8
    Write-Host $line
}

function Get-GatewayProcs {
    Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -and $_.CommandLine -match 'gateway\s+run' -and $_.Name -match '^(python|pythonw|hermes)' }
}

Log "=== retirement start (old=$old) whatif=$WhatIf ==="

if (-not (Test-Path -LiteralPath $old)) { Log "old profile already gone - nothing to do"; exit 0 }
if (-not (Test-Path -LiteralPath $hermes)) { Log "ABORT: hermes.exe not found at $hermes"; exit 1 }

$desktop = @(Get-Process -Name Hermes -ErrorAction SilentlyContinue)
if ($desktop.Count -gt 0 -and -not $Force) {
    Log ("ABORT: the Hermes desktop app is running (" + $desktop.Count + " process(es)). Quit it first,")
    Log "       or re-run with -Force."
    exit 2
}

$procs = @(Get-GatewayProcs)
Log ("gateway processes by cmdline: " + $(if ($procs) { ($procs | ForEach-Object { $_.ProcessId }) -join ',' } else { 'none' }))

if ($WhatIf) {
    foreach ($child in @("logs", "sessions", ".locks", "runtime")) {
        $c = Join-Path $old $child
        if (-not (Test-Path -LiteralPath $c)) { continue }
        try {
            Rename-Item -LiteralPath $c -NewName ($child + "_probe") -ErrorAction Stop
            Rename-Item -LiteralPath (Join-Path $old ($child + "_probe")) -NewName $child -ErrorAction Stop
            Log "  probe $child : free"
        } catch {
            Log ("  probe $child : LOCKED (" + $_.Exception.Message + ")")
        }
    }
    Log "whatif only - nothing changed"
    exit 0
}

Log "gateway stop --yes"
& $hermes gateway stop --yes 2>&1 | ForEach-Object { Log ("  " + $_) }
Start-Sleep -Seconds 6

$procs = @(Get-GatewayProcs)
foreach ($proc in $procs) {
    Log ("killing gateway pid " + $proc.ProcessId + " (fallback)")
    try { Stop-Process -Id $proc.ProcessId -Force -ErrorAction Stop } catch { Log ("  kill failed: " + $_.Exception.Message) }
}
if ($procs.Count -gt 0) { Start-Sleep -Seconds 6 }

$renamed = $false
for ($i = 1; $i -le 30; $i++) {
    try {
        Rename-Item -LiteralPath $old -NewName $trashName -ErrorAction Stop
        $renamed = $true
        Log "renamed -> $trashName"
        break
    } catch {
        if ($i -eq 1 -or $i % 5 -eq 0) { Log ("  rename attempt $i : " + $_.Exception.Message) }
        Start-Sleep -Seconds 2
    }
}

$deleted = $false
if ($renamed) {
    for ($i = 1; $i -le 10; $i++) {
        try {
            Remove-Item -LiteralPath $trash -Recurse -Force -ErrorAction Stop
            $deleted = $true
            Log "deleted $trashName"
            break
        } catch {
            Log ("  delete attempt $i : " + $_.Exception.Message)
            Start-Sleep -Seconds 2
        }
    }
}

if (-not $NoRestart) {
    Log "gateway ensure"
    & $hermes gateway ensure 2>&1 | ForEach-Object { Log ("  " + $_) }
    Start-Sleep -Seconds 5
}
Log "gateway list:"
& $hermes gateway list 2>&1 | ForEach-Object { Log ("  " + $_) }

Log ("=== retirement done: renamed=$renamed deleted=$deleted ===")
if (-not $deleted) {
    Log ("NOT FULLY DELETED. Residual path: " + $trash)
    Log ("Delete it later with: Remove-Item -LiteralPath '" + $trash + "' -Recurse -Force")
    exit 3
}
if (-not $renamed) { exit 4 }

try { schtasks /delete /tn "ECHO-PRIME-retire-old-profile" /f 2>&1 | ForEach-Object { Log ("  task cleanup: " + $_) } } catch { }
exit 0
