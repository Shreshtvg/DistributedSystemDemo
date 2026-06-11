$nodes = @("node1","node2","node3","node4")

while ($true)
{
    $node = Get-Random -InputObject $nodes

    Write-Host ""
    Write-Host "================================="
    Write-Host " CHAOS EVENT"
    Write-Host "================================="
    Write-Host ""

    Write-Host "Stopping $node"

    docker stop $node

    Start-Sleep -Seconds 15

    Write-Host "Starting $node"

    docker start $node

    Start-Sleep -Seconds 20
}