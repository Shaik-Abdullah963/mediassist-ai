# PowerShell script to stop the local RAG application and Docker services

# Set execution policy for this process only
try {
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
    Write-Host "Execution policy set to Bypass for this process" -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not set execution policy. You may need to run PowerShell as Administrator." -ForegroundColor Yellow
}

Write-Host "Stopping local RAG application and Docker services..." -ForegroundColor Cyan

# Try to find and stop the uvicorn process
$uvicornProcess = Get-Process -Name python -ErrorAction SilentlyContinue | 
    Where-Object { $_.CommandLine -like '*uvicorn*app.main:app*' }

if ($uvicornProcess) {
    Write-Host "Stopping FastAPI application..." -ForegroundColor Yellow
    $uvicornProcess | ForEach-Object { $_.Kill() }
    Write-Host "FastAPI application stopped" -ForegroundColor Green
} else {
    Write-Host "No running FastAPI application found" -ForegroundColor Yellow
}

# Stop Docker services
Write-Host "Stopping Docker services..." -ForegroundColor Yellow

# Try docker compose v2 first, fallback to docker-compose
$composeCommand = if (Get-Command "docker" -ErrorAction SilentlyContinue) {
    $composeVersion = docker compose version 2>$null
    if ($LASTEXITCODE -eq 0) { "docker compose" } else { "docker-compose" }
} else {
    "docker-compose"
}

# Stop and remove containers
Invoke-Expression "$composeCommand down"
if ($LASTEXITCODE -eq 0) {
    Write-Host "Docker services stopped successfully" -ForegroundColor Green
} else {
    Write-Host "Warning: Some services may not have stopped properly" -ForegroundColor Yellow
}

Write-Host "Cleanup complete!" -ForegroundColor Green
