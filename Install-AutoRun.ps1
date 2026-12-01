# RobinShield auto-run installer. Run ONCE in an ADMINISTRATOR PowerShell:
#   powershell -ExecutionPolicy Bypass -File .\Install-AutoRun.ps1
# Registers two Task Scheduler jobs:
#   RobinShield-MonitorDownloads : at every logon, hidden, watches Downloads
#   RobinShield-DailyScan        : every day 12:30, updates virus DB + full scan (runs elevated)
$ErrorActionPreference = "Stop"
$admin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Host "Please run this in an ADMINISTRATOR PowerShell window." -ForegroundColor Red; exit 1 }
$root = $PSScriptRoot
$user = "$env:USERDOMAIN\$env:USERNAME"

$monitorScript = Join-Path $root "scripts\run-monitor.ps1"
$actionM = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$monitorScript`""
$triggerM = New-ScheduledTaskTrigger -AtLogOn -User $user
$settingsM = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Days 30) -StartWhenAvailable
$principalM = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive
Register-ScheduledTask -TaskName "RobinShield-MonitorDownloads" -Action $actionM -Trigger $triggerM -Settings $settingsM -Principal $principalM -Force | Out-Null
Write-Host "Registered: RobinShield-MonitorDownloads (at logon)"

$dailyScript = Join-Path $root "scripts\daily-scan.ps1"
$actionD = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$dailyScript`""
$triggerD = New-ScheduledTaskTrigger -Daily -At 12:30
$settingsD = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 6) -StartWhenAvailable
$principalD = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName "RobinShield-DailyScan" -Action $actionD -Trigger $triggerD -Settings $settingsD -Principal $principalD -Force | Out-Null
Write-Host "Registered: RobinShield-DailyScan (daily 12:30, elevated)"

Write-Host ""
Write-Host "Starting the Downloads monitor now (it will also start at every logon)..."
Start-ScheduledTask -TaskName "RobinShield-MonitorDownloads"
Write-Host "Done. Check status any time with:  Get-ScheduledTask RobinShield-*"
Write-Host "Logs: $env:USERPROFILE\.robinshield\logs\  (monitor.log / daily-scan.log)"
Write-Host "To remove auto-run: run .\Uninstall-AutoRun.ps1 in an administrator PowerShell."
