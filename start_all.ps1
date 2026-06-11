Write-Host ""
Write-Host "====================================="
Write-Host " Distributed Consensus System"
Write-Host "====================================="
Write-Host ""

# ----------------------------------
# Cleanup old PID file
# ----------------------------------

if (Test-Path "pids.json")
{
    Remove-Item "pids.json" -Force
}

$processes = @{}

# ----------------------------------
# Start Docker Cluster
# ----------------------------------

Write-Host "[1/5] Starting Docker Cluster..."

$dockerProc = Start-Process powershell `
-ArgumentList "-NoExit","-Command","docker compose up" `
-PassThru

$processes["docker"] = $dockerProc.Id

Start-Sleep -Seconds 10

# ----------------------------------
# Start Client
# ----------------------------------

Write-Host "[2/5] Starting Client..."

$clientProc = Start-Process powershell `
-ArgumentList "-NoExit","-Command","python client.py" `
-PassThru

$processes["client"] = $clientProc.Id

Start-Sleep -Seconds 2

# ----------------------------------
# Start Adversary
# ----------------------------------

Write-Host "[3/5] Starting Adversary..."

$adversaryProc = Start-Process powershell `
-ArgumentList "-NoExit","-Command","python adversary.py" `
-PassThru

$processes["adversary"] = $adversaryProc.Id

Start-Sleep -Seconds 2

# ----------------------------------
# Start Dashboard
# ----------------------------------

Write-Host "[4/5] Starting Dashboard..."

$dashboardProc = Start-Process powershell `
-ArgumentList "-NoExit","-Command","uvicorn dashboard:app" `
-PassThru

$processes["dashboard"] = $dashboardProc.Id

Start-Sleep -Seconds 5

# ----------------------------------
# Open Browser
# ----------------------------------

Write-Host "[5/5] Opening Dashboard..."

Start-Process "http://localhost:8000"

# ----------------------------------
# Start Chaos Testing
# ----------------------------------

Write-Host ""
Write-Host "Starting Chaos Testing..."
Write-Host ""

$chaosProc = Start-Process powershell `
-ArgumentList "-NoExit","-File","chaos.ps1" `
-PassThru

$processes["chaos"] = $chaosProc.Id

# ----------------------------------
# Save PIDs
# ----------------------------------

$processes |
ConvertTo-Json |
Set-Content "pids.json"

Write-Host ""
Write-Host "Saved process IDs to pids.json"
Write-Host ""

Write-Host "Docker PID     : $($dockerProc.Id)"
Write-Host "Client PID     : $($clientProc.Id)"
Write-Host "Adversary PID  : $($adversaryProc.Id)"
Write-Host "Dashboard PID  : $($dashboardProc.Id)"
Write-Host "Chaos PID      : $($chaosProc.Id)"

Write-Host ""
Write-Host "====================================="
Write-Host " System Started Successfully"
Write-Host "====================================="
Write-Host ""
