# Stop Docker RAG Application PowerShell Script

Write-Host "Stopping RAG Application Docker Setup..." -ForegroundColor Cyan
Write-Host "----------------------------------------" -ForegroundColor Cyan

# Stop Python processes (for local application)
Write-Host "Stopping Python processes..." -ForegroundColor Yellow
Get-Process -Name python -ErrorAction SilentlyContinue | Stop-Process -Force

# Stop Docker containers and clean up
Write-Host "Stopping Docker containers..." -ForegroundColor Yellow
docker-compose down

# Verify all containers are stopped
$runningContainers = docker ps --filter "name=rag_" --format "{{.Names}}"
if ($runningContainers) {
    Write-Host "Forcefully stopping remaining containers..." -ForegroundColor Red
    docker stop $runningContainers
}

Write-Host "----------------------------------------" -ForegroundColor Cyan
Write-Host "Docker RAG Application shutdown complete!" -ForegroundColor Green
Write-Host "To start the application again, run:" -ForegroundColor Yellow
Write-Host "  - For Docker setup: .\start_docker.ps1" -ForegroundColor Yellow
Write-Host "  - For local development: .\start_local_with_docker.ps1" -ForegroundColor Yellow
