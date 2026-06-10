while ($true)
{
    docker stop node1
    Start-Sleep -Seconds 15
    docker start node1
    Start-Sleep -Seconds 20
}