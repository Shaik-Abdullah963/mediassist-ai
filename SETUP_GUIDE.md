# RAG Application Setup Guide

This guide will help you set up and run the RAG (Retrieval-Augmented Generation) application from scratch after receiving the code.

## Prerequisites

Before you begin, make sure you have the following installed:

1. **Docker Desktop** - [Download here](https://www.docker.com/products/docker-desktop/)
2. **PowerShell** (Windows) or Terminal (Mac/Linux)
3. **An OpenAI API Key** - [Get one here](https://platform.openai.com/api-keys)

## First-Time Setup

### Step 1: Extract the ZIP File

Extract the ZIP file containing the RAG application code to a location on your computer.

### Step 2: Create a .env File

1. Navigate to the extracted folder
2. Create a file named `.env` in the root directory
3. Add the following content to the file:

```
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/rag_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=rag_db

# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_TYPE=openai
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_API_VERSION=2023-05-15
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# Vector Store Configuration
MILVUS_URI=http://standalone:19530
COLLECTION_NAME=drug_collection2

# Document Processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
FILEPATH=app/static/doc/druglistt.pdf
```

**Important**: Replace `your_openai_api_key_here` with your actual OpenAI API key.

### Step 3: Start the Application

You have two options to start the application:

#### Option 1: Run Everything in Docker (Recommended for First-Time Users)

This option runs all components (databases and application) in Docker containers:

1. Open PowerShell (Windows) or Terminal (Mac/Linux)
2. Navigate to the extracted folder
3. Run the following command:

```powershell
.\start_docker.ps1
```

If you get a security error in PowerShell, you may need to run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\start_docker.ps1
```

#### Option 2: Run Databases in Docker, Application Locally (For Development)

This option runs the databases in Docker but the application locally:

1. Make sure you have Python 3.9+ installed
2. Open PowerShell (Windows) or Terminal (Mac/Linux)
3. Install the required Python packages:

```powershell
pip install uvicorn fastapi langchain langchain_community langchain_openai pymilvus psycopg2-binary pypdf2 pypdf docx2txt python-docx
```

4. Navigate to the extracted folder
5. Run the following command:

```powershell
.\start_local_with_docker.ps1
```

## Accessing the Application

Once the application is running, you can access it at:
- **Option 1 (Docker)**: http://localhost:8000
- **Option 2 (local)**: http://localhost:8080
- The web interface allows you to:
  - Upload documents
  - Search through documents using natural language
  - View search history

## Stopping the Application

When you're done using the application, you can stop it by:

1. Open PowerShell (Windows) or Terminal (Mac/Linux)
2. Navigate to the extracted folder
3. Run the following command:

```powershell
.\stop_docker.ps1
```

## Troubleshooting

### Common Issues

1. **Docker Not Running**
   - Make sure Docker Desktop is running before starting the application

2. **Port Conflicts**
   - If ports 8000, 8080, 5432, or 19530 are already in use, you may need to stop other applications using these ports

3. **Invalid OpenAI API Key**
   - Check that your OpenAI API key in the `.env` file is correct and has sufficient credits

4. **PowerShell Execution Policy**
   - If you cannot run the PowerShell scripts, use:
     ```powershell
     Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
     ```

5. **"No module named uvicorn" Error**
   - This happens when running the local version without installing the required Python packages
   - Solution: Run the pip install command mentioned in Option 2 above, or use Option 1 (Docker-only approach)

### Getting Help

If you encounter any issues not covered in this guide, please contact the application developer for assistance.
