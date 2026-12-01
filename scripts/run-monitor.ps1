# RobinShield monitor runner (started at logon by Task Scheduler, hidden window).
# Watches the Downloads folder; new files are scanned, threats are quarantined,
# everything is written to %USERPROFILE%\.robinshield\logs\monitor.log
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$log = Join-Path $env:USERPROFILE ".robinshield\logs\monitor.log"
python -m robinshield.cli monitor "$env:USERPROFILE\Downloads" --quarantine --logfile $log
