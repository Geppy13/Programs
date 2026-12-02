# Run in PowerShell from the project folder after configuring .env.
$folder = $PSScriptRoot
$python = py -c "import sys; print(sys.executable)"
$action = New-ScheduledTaskAction -Execute $python -Argument ('"' + (Join-Path $folder 'monitor.py') + '" --live') -WorkingDirectory $folder
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Hours 4)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'SEC Benford Monitor' -Action $action -Trigger $trigger -Settings $settings -Description 'Process SEC XBRL filings every four hours' -Force
