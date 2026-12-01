# RobinShield daily job (Task Scheduler, highest privileges):
# 1) update ClamAV virus database with freshclam
# 2) RobinShield builtin scan (fast) of Downloads / Desktop / Documents, quarantining hits
# 3) one recursive ClamAV scan per folder (single database load per folder);
#    ClamAV-only infected files are MOVED to .robinshield\clamscan-quarantine for review, never deleted
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$logDir = Join-Path $env:USERPROFILE ".robinshield\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir "daily-scan.log"
$clamQ = Join-Path $env:USERPROFILE ".robinshield\clamscan-quarantine"
New-Item -ItemType Directory -Force $clamQ | Out-Null
function Log($msg) { Add-Content -Path $log -Value "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $msg" -Encoding UTF8 }

Log "=== RobinShield daily job started ==="
$clam = "C:\Program Files\ClamAV"
if (Test-Path "$clam\freshclam.exe") {
    Log "Updating ClamAV database (freshclam)..."
    & "$clam\freshclam.exe" *>> $log
    Log "freshclam finished (exit $LASTEXITCODE)"
} else {
    Log "ClamAV not found, skipping database update"
}
$folders = @("$env:USERPROFILE\Downloads", "$env:USERPROFILE\Desktop", "$env:USERPROFILE\Documents")
foreach ($f in $folders) {
    if (-not (Test-Path $f)) { continue }
    Log "RobinShield scan: $f"
    python -m robinshield.cli scan $f --quarantine *>> $log
    if (Test-Path "$clam\clamscan.exe") {
        Log "ClamAV recursive scan: $f"
        & "$clam\clamscan.exe" -r --infected --move="$clamQ" $f *>> $log
        Log "clamscan finished (exit $LASTEXITCODE; 1 = infected found and moved to quarantine)"
    }
}
Log "=== RobinShield daily job done ==="
