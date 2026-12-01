# Remove RobinShield auto-run tasks. Run in an ADMINISTRATOR PowerShell:
#   powershell -ExecutionPolicy Bypass -File .\Uninstall-AutoRun.ps1
foreach ($name in @("RobinShield-MonitorDownloads", "RobinShield-DailyScan")) {
    if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $name -Confirm:$false
        Write-Host "Removed: $name"
    } else {
        Write-Host "Not found (already removed): $name"
    }
}
