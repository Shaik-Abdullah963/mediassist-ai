# Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting RAG Application...${NC}"

# Function to check if a port is in use
check_port() {
    nc -z localhost $1 > /dev/null 2>&1
}

# Check if Docker is running
echo -e "${YELLOW}Checking Docker status...${NC}"
if ! docker info >/dev/null 2>&1; then
    echo -e "${RED}Docker is not running. Please start Docker and try again.${NC}"
    exit 1
fi

# Start database stack
echo -e "${YELLOW}Starting database stack...${NC}"
docker-compose down
docker-compose up -d

# Wait for databases to be ready
echo -e "${YELLOW}Waiting for databases to be ready...${NC}"
retries=0
max_retries=30

while [ $retries -lt $max_retries ]; do
    postgres_ready=false
    milvus_ready=false
    
    if check_port 5432; then
        postgres_ready=true
    fi
    
    if check_port 19530; then
        milvus_ready=true
    fi
    
    if [ "$postgres_ready" = true ] && [ "$milvus_ready" = true ]; then
        break
    fi
    
    retries=$((retries + 1))
    echo -e "${YELLOW}Waiting for databases to be ready... Attempt $retries of $max_retries${NC}"
    sleep 2
done

if [ $retries -eq $max_retries ]; then
    echo -e "${RED}Timeout waiting for databases to start${NC}"
    exit 1
fi

echo -e "${GREEN}Databases are ready!${NC}"

# Kill any existing Python processes (optional, comment out if not needed)
echo -e "${YELLOW}Stopping any existing Python processes...${NC}"
pkill -f "uvicorn app.main:app" || true

# Set Python path and start the application
echo -e "${GREEN}Starting FastAPI application...${NC}"
export PYTHONPATH="."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080 --log-level debug

echo -e "${GREEN}Application started successfully!${NC}"
