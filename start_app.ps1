# Set execution policy for this process
try {
    Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force
} catch {
    Write-Host "Warning: Unable to set execution policy. You may need to run PowerShell as Administrator" -ForegroundColor Yellow
    Write-Host "You can manually set the policy by running: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
    Write-Host "Press any key to continue anyway..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
}

# Function to print colored output
function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

# Use approved PowerShell verb
function Test-CommandExists($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Print banner
Write-ColorOutput Green "Starting MediAssist AI Application..."
Write-ColorOutput Green "----------------------------------------"

# Check for Python installation
if (-not (Test-CommandExists python)) {
    Write-ColorOutput Red "Python is not installed! Please install Python 3.10 or higher."
    exit 1
}

# Check for Docker
if (-not (Test-CommandExists docker)) {
    Write-ColorOutput Red "Docker is not installed! Please install Docker Desktop."
    exit 1
}

# Install Visual C++ Build Tools (required for some Python packages)
Write-ColorOutput Cyan "Checking for Visual C++ Build Tools..."
$buildToolsPath = "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
$vcvarsallPath = "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat"

if (-not (Test-Path $vcvarsallPath)) {
    Write-ColorOutput Yellow "Visual C++ Build Tools not found. Installing..."
    Write-ColorOutput Yellow "This may take a few minutes..."
    
    # Download the Visual Studio Build Tools installer
    $url = "https://aka.ms/vs/17/release/vs_buildtools.exe"
    $outfile = "$env:TEMP\vs_buildtools.exe"
    
    try {
        Invoke-WebRequest -Uri $url -OutFile $outfile
        
        # Install Build Tools silently
        $process = Start-Process -FilePath $outfile -ArgumentList `
            "--quiet", "--wait", "--norestart", "--nocache", `
            "--installPath", $buildToolsPath, `
            "--add", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", `
            "--add", "Microsoft.VisualStudio.Component.Windows10SDK.19041" `
            -Wait -PassThru
        
        if ($process.ExitCode -ne 0) {
            Write-ColorOutput Red "Failed to install Visual C++ Build Tools."
            Write-ColorOutput Yellow "Please install Visual Studio Build Tools manually from: https://aka.ms/vs/17/release/vs_buildtools.exe"
            Write-ColorOutput Yellow "Select 'Desktop development with C++' during installation."
            exit 1
        }
    }
    catch {
        Write-ColorOutput Red "Failed to download/install Visual C++ Build Tools."
        Write-ColorOutput Yellow "Please install Visual Studio Build Tools manually from: https://aka.ms/vs/17/release/vs_buildtools.exe"
        Write-ColorOutput Yellow "Select 'Desktop development with C++' during installation."
        exit 1
    }
    finally {
        if (Test-Path $outfile) {
            Remove-Item $outfile -Force
        }
    }
}

# Initialize Visual C++ Build Tools environment
if (Test-Path $vcvarsallPath) {
    Write-ColorOutput Cyan "Initializing Visual C++ Build Tools environment..."
    cmd /c "call `"$vcvarsallPath`" x64 && set" | foreach-object {
        if ($_ -match "^(.*?)=(.*)$") {
            $name = $matches[1]
            $value = $matches[2]
            Set-Item "env:$name" $value
        }
    }
}

# Create and activate virtual environment
Write-ColorOutput Cyan "Creating/Activating virtual environment..."
if (Test-Path "fastapi-env") {
    Write-ColorOutput Yellow "Removing existing virtual environment..."
    Remove-Item -Recurse -Force "fastapi-env"
}

python -m venv fastapi-env
if ($LASTEXITCODE -ne 0) {
    Write-ColorOutput Red "Failed to create virtual environment!"
    exit 1
}

# Activate virtual environment
try {
    .\fastapi-env\Scripts\activate
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to activate virtual environment"
    }
} catch {
    Write-ColorOutput Yellow "Warning: Standard activation failed, trying alternative method..."
    & .\fastapi-env\Scripts\Activate.ps1
    if (-not $?) {
        Write-ColorOutput Red "Failed to activate virtual environment!"
        Write-ColorOutput Yellow "Try running: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser"
        exit 1
    }
}

# Update pip and install essential packages
Write-ColorOutput Cyan "Updating pip and installing essential packages..."
python -m pip install --upgrade pip
python -m pip install wheel setuptools

# Install Python dependencies with better error handling
Write-ColorOutput Cyan "Installing Python dependencies..."
$maxRetries = 3
$retryCount = 0
$success = $false

while (-not $success -and $retryCount -lt $maxRetries) {
    try {
        pip install -r requirements.txt
        if ($LASTEXITCODE -eq 0) {
            $success = $true
        } else {
            $retryCount++
            Write-ColorOutput Yellow "Attempt $retryCount failed. Retrying..."
            Start-Sleep -Seconds 2
        }
    } catch {
        $retryCount++
        Write-ColorOutput Yellow "Error occurred. Attempt $retryCount. Retrying..."
        Start-Sleep -Seconds 2
    }
}

if (-not $success) {
    Write-ColorOutput Red "Failed to install dependencies after $maxRetries attempts!"
    exit 1
}

# Additional required packages
Write-ColorOutput Cyan "Installing additional required packages..."
pip install langchain-openai python-docx docx2txt
if ($LASTEXITCODE -ne 0) {
    Write-ColorOutput Red "Failed to install additional packages!"
    exit 1
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-ColorOutput Yellow "Warning: .env file not found. Creating template..."
    @"
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_db
OPENAI_API_KEY=your_openai_api_key_here
MILVUS_URI=http://localhost:19530
FILEPATH=app/static/doc/druglistt.pdf
OPENAI_API_TYPE=openai
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_API_VERSION=2023-05-15
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002
OPENAI_CHAT_MODEL=gpt-3.5-turbo
"@ | Out-File -FilePath ".env" -Encoding UTF8
    Write-ColorOutput Yellow "Please update the .env file with your OpenAI API key!"
}

# Create necessary directories
Write-ColorOutput Cyan "Creating necessary directories..."
$directories = @(
    "app/static/uploads",
    "app/static/doc",
    "app/static/images"
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-ColorOutput Green "Created directory: $dir"
    }
}

# Start Docker containers
Write-ColorOutput Cyan "Starting Docker containers..."
docker-compose up -d
if ($LASTEXITCODE -ne 0) {
    Write-ColorOutput Red "Failed to start Docker containers!"
    exit 1
}

# Wait for services to be ready
Write-ColorOutput Yellow "Waiting for services to be ready..."
Start-Sleep -Seconds 10

# Start the FastAPI application
Write-ColorOutput Green "Starting FastAPI application..."
Write-ColorOutput Yellow "The application will be available at: http://localhost:8000"
Write-ColorOutput Yellow "Press Ctrl+C to stop the application"

try {
    python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
}
finally {
    # Cleanup on script exit
    Write-ColorOutput Yellow "`nCleaning up..."
    docker-compose down
    deactivate
    Write-ColorOutput Green "Cleanup complete. Application stopped."
}
