#Requires -Version 5.1
<#
  Finish the ECHO PRIME profile retirement.

  The old profile directory `profiles\battlestar-devteam` cannot be renamed or deleted
  while the Hermes gateway is running: the gateway (one process serving `default`,
  `echo-prime` and the old name) holds the directory, so both `Rename-Item` and `mv`
  fail with "Access is denied". This script does what has to happen outside the gateway:

    1. stop the gateway (interrupting its own sessions - which is why it must run as a
       detached task, not from inside a chat turn),
    2. wait for the handle to drop,
    3. rename then delete the old profile directory,
    4. bring the gateway back and verify the profile list.

  Scheduled by `scripts/schedule-profile-retirement.ps1`; results are appended to
  %LOCALAPPDATA%\hermes\profiles\_retirement.log
#>
[CmdletBinding()]
param(
    [string]$OldName = "battlestar-devteam",
    [int]$WaitSeconds = 8
)

$ErrorActionPreference = "Continue"
$profiles = Join-Path $env:LOCALAPPDATA "hermes\profiles"
$log = Join-Path $profiles "_retirement.log"
$hermes = Join-Path $env:LOCALAPPDATA "hermes\bin\hermes.exe"
$old = Join-Path $profiles $OldName
$trash = Join-Path $profiles ("_deleted-" + $OldName + "-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))

function Log($msg) {
    $line = "{0} {1}" -f (Get-Date -Format 'yyyy-MM-ddTHH:mm:ss'), $msg
    Add-Content -LiteralPath $log -Value $line -Encoding UTF8
    Write-Host $line
}

Log "=== retirement start (old=$old) ==="
if (-not (Test-Path -LiteralPath $old)) { Log "old profile already gone - nothing to do"; exit 0 }
if (-not (Test-Path -LiteralPath $hermes)) { Log "hermes.exe not found at $hermes - abort"; exit 1 }

# 1. stop the gateway, explicitly accepting the interruption of its own sessions
Log "stopping gateway (--yes)"
& $hermes gateway stop --yes 2>&1 | ForEach-Object { Log ("  " + $_) }
Start-Sleep -Seconds $WaitSeconds

# 2. wait for the directory handle to drop (up to 60 s)
$renamed = $false
for ($i = 1; $i -le 30; $i++) {
    try {
        Rename-Item -LiteralPath $old -NewName (Split-Path -Leaf $trash) -ErrorAction Stop
        $renamed = $true
        Log "renamed old profile -> $(Split-Path -Leaf $trash)"
        break
    } catch {
        Log ("  rename attempt $i failed: " + $_.Exception.Message)
        Start-Sleep -Seconds 2
    }
}

# 3. delete (a renamed-but-still-locked dir is retried, then reported)
$deleted = $false
if ($renamed) {
    for ($i = 1; $i -le 10; $i++) {
        try {
            Remove-Item -LiteralPath $trash -Recurse -Force -ErrorAction Stop
            $deleted = $true
            Log "deleted old profile directory"
            break
        } catch {
            Log ("  delete attempt $i failed: " + $_.Exception.Message)
            Start-Sleep -Seconds 2
        }
    }
}

# 4. bring the gateway back
foreach ($verb in @("ensure", "start")) {
    Log "gateway $verb"
    & $hermes gateway $verb 2>&1 | ForEach-Object { Log ("  " + $_) }
    Start-Sleep -Seconds 4
}
Log "gateway list:"
& $hermes gateway list 2>&1 | ForEach-Object { Log ("  " + $_) }

Log ("=== retirement done: renamed=$renamed deleted=$deleted ===")
if (-not $deleted) {
    Log "NOT DELETED. Run again later, or delete manually: Remove-Item -LiteralPath '$trash' -Recurse -Force"
}

# self-clean the scheduled task so it does not reappear at the next logon
try { schtasks /delete /tn "ECHO-PRIME-retire-old-profile" /f 2>&1 | ForEach-Object { Log ("  task cleanup: " + $_) } } catch { }
