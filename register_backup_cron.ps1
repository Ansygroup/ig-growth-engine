$action = New-ScheduledTaskAction -Execute 'C:\Users\ansy0\ig-growth-engine\run_publish_day.bat' -WorkingDirectory 'C:\Users\ansy0\ig-growth-engine'
$trigger = New-ScheduledTaskTrigger -Daily -At '04:45'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'IG-Publish-Backup' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
Write-Host "OK: task 'IG-Publish-Backup' registered"
Get-ScheduledTask -TaskName 'IG-Publish-Backup' | Select-Object -Property TaskName, State
