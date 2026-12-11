# PowerShell script to start the RAG application using Docker

# Set execution policy for this process only
try {
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
    Write-Host "Execution policy set to Bypass for this process" -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not set execution policy. You may need to run PowerShell as Administrator." -ForegroundColor Yellow
}

# Set the OpenAI API key from .env file
$envContent = Get-Content .\.env
$apiKey = ($envContent | Where-Object { $_ -like "OPENAI_API_KEY=*" }) -replace "OPENAI_API_KEY=", "" -replace '"', ''

# Export the API key as an environment variable
$env:OPENAI_API_KEY = $apiKey

Write-Host "Starting RAG application with Docker Compose..." -ForegroundColor Cyan
Write-Host "This will start PostgreSQL, Milvus, and the RAG application" -ForegroundColor Cyan

# Build and start the containers
docker-compose up --build -d

Write-Host "Containers are starting in the background..." -ForegroundColor Green
Write-Host "You can access the application at: http://localhost:8000" -ForegroundColor Green
Write-Host "To view logs, run: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "To stop the application, run: .\stop_docker.ps1" -ForegroundColor Yellow
