# Stop RAG Application PowerShell Script

# Set execution policy for this process
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

Write-Host "Stopping MediAssist AI Application..." -ForegroundColor Cyan
Write-Host "----------------------------------------" -ForegroundColor Cyan

# Stop Python processes
Write-Host "Stopping Python processes..." -ForegroundColor Yellow
Get-Process -Name python -ErrorAction SilentlyContinue | Stop-Process -Force

# Stop Docker containers and clean up
Write-Host "Stopping Docker containers..." -ForegroundColor Yellow
docker-compose down --volumes --remove-orphans

Write-Host "----------------------------------------" -ForegroundColor Cyan
Write-Host "Application shutdown complete!" -ForegroundColor Green
Write-Host "To start the application again, run: .\start_app.ps1" -ForegroundColor Yellow
