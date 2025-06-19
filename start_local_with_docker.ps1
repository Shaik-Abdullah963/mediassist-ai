# PowerShell script to start the local RAG application using Docker services

# Set execution policy for this process only
try {
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
    Write-Host "Execution policy set to Bypass for this process" -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not set execution policy. You may need to run PowerShell as Administrator." -ForegroundColor Yellow
}

Write-Host "Starting local RAG application with Docker services..." -ForegroundColor Cyan
Write-Host "This will use the existing Docker services (PostgreSQL, Milvus) but run the application locally" -ForegroundColor Yellow

# Verify prerequisites: Docker and Python are available
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "Docker CLI is not installed or not on PATH. Please install Docker Desktop and try again."
    exit 1
}
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "Python is not installed or not on PATH. Please install Python 3.10+ and try again."
    exit 1
}

# Ensure required Python packages are installed (very lightweight check)
$depsInstalled = $false
try {
    python -c "import fastapi, uvicorn" 2>$null
    if ($LASTEXITCODE -eq 0) { $depsInstalled = $true }
} catch {}
if (-not $depsInstalled) {
    Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
}

# Check if Docker services are running
$services = docker ps --format "{{.Names}}"
$requiredServices = @("rag_postgres", "milvus-standalone", "milvus-minio", "milvus-etcd")
$allServicesRunning = $true

foreach ($service in $requiredServices) {
    if ($services -notcontains $service) {
        $allServicesRunning = $false
        Write-Host "Service $service is not running. Starting Docker services..." -ForegroundColor Yellow
        break
    }
}

# Start Docker services if not running
if (-not $allServicesRunning) {
    Write-Host "Starting required Docker services (PostgreSQL, Milvus) ..." -ForegroundColor Yellow
    
    # Try docker compose v2 first, fallback to docker-compose
    $composeCommand = if (Get-Command "docker" -ErrorAction SilentlyContinue) {
        $composeVersion = docker compose version 2>$null
        if ($LASTEXITCODE -eq 0) { "docker compose" } else { "docker-compose" }
    } else {
        "docker-compose"
    }
    
    Invoke-Expression "$composeCommand up -d postgres etcd minio standalone"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to start Docker services. Please check Docker is running and try again."
        exit 1
    }

    Write-Host "Waiting for services to report healthy (this may take ~30s)..." -ForegroundColor Yellow

    $attempt = 0
    $maxAttempts = 30
    do {
        Start-Sleep -Seconds 2
        $attempt++
        $ragHealth  = (docker inspect --format='{{.State.Health.Status}}' rag_postgres        2>$null) -eq 'healthy'
        $milHealth  = (docker inspect --format='{{.State.Health.Status}}' milvus-standalone   2>$null) -eq 'healthy'
    } while (-not ($ragHealth -and $milHealth) -and ($attempt -lt $maxAttempts))

    if (-not ($ragHealth -and $milHealth)) {
        Write-Warning "Services did not become healthy in time; continuing anyway."
    }
}

# Start the local application
Write-Host "Starting the RAG application locally..." -ForegroundColor Green
Write-Host "The application will be available at: http://localhost:8080" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop the application" -ForegroundColor Yellow

# Run the application
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8080 --log-level info
