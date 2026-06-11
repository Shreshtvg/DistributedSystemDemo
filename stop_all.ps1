Write-Host ""
Write-Host "Stopping Distributed System..."
Write-Host ""

if (!(Test-Path "pids.json"))
{
    Write-Host "No pids.json found."
    exit
}

$processes =
Get-Content "pids.json" |
ConvertFrom-Json

foreach ($prop in $processes.PSObject.Properties)
{
    $processId = $prop.Value

    try
    {
        Stop-Process `
        -Id $processId `
        -Force `
        -ErrorAction Stop

        Write-Host "Stopped $($prop.Name) (PID $processId)"
    }
    catch
    {
        Write-Host "$($prop.Name) already closed"
    }
}

docker compose down

# Kill all uvicorn processes

Get-CimInstance Win32_Process |
Where-Object {
    $_.CommandLine -and
    $_.CommandLine -like "*uvicorn*"
} |
ForEach-Object {
    Stop-Process `
    -Id $_.ProcessId `
    -Force `
    -ErrorAction SilentlyContinue
}

Get-CimInstance Win32_Process |
Where-Object {
    $_.CommandLine -and (
        $_.CommandLine -like "*client.py*" -or
        $_.CommandLine -like "*adversary.py*" -or
        $_.CommandLine -like "*dashboard.py*"
    )
} |
ForEach-Object {
    Stop-Process `
    -Id $_.ProcessId `
    -Force `
    -ErrorAction SilentlyContinue
}

Remove-Item `
"pids.json" `
-Force `
-ErrorAction SilentlyContinue

Write-Host ""
Write-Host "System Shutdown Complete"
Write-Host ""

