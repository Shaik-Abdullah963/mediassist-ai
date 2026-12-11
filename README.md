# RAG ChatBot Project

## Description

This project implements a Retrieval-Augmented Generation (RAG) chatbot designed to answer queries based on a specific dataset. It uses FastAPI as the web framework, PostgreSQL as the relational database, and Milvus as the vector database for efficient similarity searches. The application is containerized using Docker and includes comprehensive database migrations managed by Alembic.

## How It Works

### Document Processing Flow
1. **Document Upload**
   - Documents are uploaded through `/api/upload` endpoint
   - Files are stored in `app/static/uploads`
   - Content is processed and stored in Milvus vector database

2. **Question-Answering Process**
   - Users submit questions via `/api/search` endpoint
   - System processes queries through a RAG chain:
     - Question converted to embeddings
     - Milvus searches for relevant document chunks
     - ChatGPT generates contextual answers
     - The browser sends earlier messages with each question, so follow-ups like "What is its dose?" work

3. **Key Components**
   - **Vector Store (Milvus)**
     - Stores document embeddings
     - Enables semantic similarity search
     - Retrieves top 5 most relevant chunks per query
   
   - **LangChain Integration**
     - Uses ChatGPT (temperature = 0.7)
     - Implements history-aware retrieval
     - Uses customized prompts for Q&A

4. **Data Flow**
   ```
   Upload Flow:
   Document → Vector Embeddings → Milvus Storage

   Query Flow:
   Question → Vector Embedding → Similarity Search → 
   Relevant Chunks → ChatGPT → Answer
   ```

5. **Infrastructure**
   - FastAPI serves the web interface
   - PostgreSQL logs all queries and responses
   - Docker containers manage:
     - Milvus vector database
     - PostgreSQL database
     - etcd for configuration
     - MinIO for object storage

## Use Cases

- **Medical Professionals**: Quick reference for drug information and potential interactions.
- **Pharmacists**: Verify medication details, dosage information, and combinations.
- **Medical Students**: A study tool to gain pharmaceutical knowledge efficiently.
- **Healthcare Administrators**: Easy access to medication information for accurate documentation.
- **Researchers**: Quick reference for medication properties and relevant studies.

---

# Medical Students & Researchers

<table style="width:100%; text-align:center;">
    <tr>
        <td style="text-align:center;">
            <img src="app/static/img/usecase1.png" width="350" alt="Medical Students">
            <p><strong>Medical Students & Researchers</strong></p>
            <p>Study tool for pharmaceutical knowledge and quick reference for medication properties and studies.</p>
        </td>
        <td style="text-align:center;">
            <img src="app/static/img/usecase3.png" width="700" alt="Researchers">
            <p><strong>Researchers</strong></p>
            <p>You can list the last 10 records by default using the /api/history/ endpoint.</p>
        </td>
    </tr>

</table>

### Frontend Interface 🌐

The `index.html` file provides a user-friendly interface to interact with the backend services. You can customize it as needed, update the API endpoint with the port where your services are running, and start using it seamlessly.

---

<table style="width:100%; text-align:center;">
    <tr>
        <td style="text-align:center;">
            <img src="app/static/img/usecase4.png" width="400" alt="Medical Students">
        </td>
        <td style="text-align:center;">
            <img src="app/static/img/usecase5.png" width="400" alt="Researchers">
        </td>
    </tr>

</table>

---

## Features

- **Retrieve and Generate Responses:** Leverages LangChain to retrieve relevant document chunks and generate human-like answers.
- **Milvus Integration:** Enables similarity-based document search.
- **PostgreSQL Database:** Logs requests and responses.
- **Flexible Middleware:** CORS enabled for cross-origin support.
- **Logging and Monitoring:** Detailed logs for debugging and performance analysis.

---

## Database Schema

The application uses a PostgreSQL database to log user queries and responses. Below is the schema for the `request_logs` table:

| Column Name   | Data Type | Description                            |
|---------------|-----------|----------------------------------------|
| `id`          | INTEGER   | Primary Key, Auto-incremented.         |
| `query`       | TEXT      | The user's question.                   |
| `response`    | TEXT      | The answer, stored as JSON.            |
| `created_date`| TIMESTAMP | Timestamp of the log entry creation.   |

---

## Prerequisites

Ensure you have the following installed:

- Python 3.9+
- Docker and Docker Compose
- PostgreSQL

---

## Quick Start with Docker

This starts the app, PostgreSQL, and Milvus together:

```bash
git clone https://github.com/Shaik-Abdullah963/mediassist-ai.git
cd mediassist-ai
echo "OPENAI_API_KEY=<your_openai_api_key>" > .env
docker compose up --build
```

Open `http://localhost:8000` when the log shows "Uvicorn running". The first start takes a few minutes.

## Run the Tests

The tests use a fake RAG chain, so they need no API key or databases:

```bash
pip install -r requirements.txt pytest
python -m pytest tests
```

---

## Installation and Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Shaik-Abdullah963/mediassist-ai.git
cd mediassist-ai
```

### 2. Create a Python Virtual Environment
```bash
python3 -m venv fastapi-env
source fastapi-env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Create a `.env` file in the root directory and define the following:
```env
DATABASE_URL=postgresql+psycopg2://<username>:<password>@localhost:5432/<db_name>
OPENAI_API_KEY=<your_openai_api_key>
MILVUS_URI=http://localhost:19530
FILEPATH=FILEPATH
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
COLLECTION_NAME=collection_name
```

### 5. Set Up PostgreSQL
Create a PostgreSQL database and update the `DATABASE_URL` in the `.env` file.

### 6. Set Up Alembic for Database Migrations

- Initialize Alembic:
```bash
alembic init alembic
```
- Configure `alembic.ini` to point to your `DATABASE_URL`.
- Generate Migrations:
```bash
alembic revision --autogenerate -m "Initial migration"
```
- Apply Migrations:
```bash
alembic upgrade head
```

### 7. Start Milvus (Vector Database)
Using Docker Compose, start Milvus:
```bash
docker-compose up -d
```
Ensure Milvus is running by checking the logs:
```bash
docker logs milvus-standalone
```

### 8. Start the FastAPI Server
```bash
python app/main.py
```
The server will be available at `http://localhost:8000`.

---

## Usage

### Search Endpoint
- **URL:** `/api/search`
- **Method:** `POST`
- **Payload:**
```json
{
    "query": "What is its dose?",
    "chat_history": [
        {"role": "user", "content": "What is Ibuprofen?"},
        {"role": "assistant", "content": "Ibuprofen is an anti-inflammatory medicine."}
    ]
}
```
`chat_history` is optional. The server uses the 10 most recent messages.
- **Response:**
```json
{
    "answer": "Ibuprofen is listed in the WHO Model List of Essential Medicines (18th edition, April 2013) under the category of Non-opioids and non-steroidal anti-inflammatory medicines (NSAIMs). It is available in the following forms: Oral liquid: 200 mg/5 ml - Tablet: 200 mg; 400 mg; 600 mg It is noted that ibuprofen is not recommended for children less than 3 months old."
}
```
---

### Chat History Endpoint

- **URL:** `/api/history/`
- **Method:** `GET`
- **Description:** Returns the most recent questions and answers, newest first. Use `?limit=` to change the number (default 10).

---

## Project Structure

```
.
├── app
│   ├── config
│   │   ├── config.py       # Application configuration
│   ├── models
│   │   ├── model.py        # SQLAlchemy models
│   │   ├── schemas
│   │       ├── prompts.py  # Prompt templates
│   ├── routes
│   │   ├── api.py          # API route definitions
│   ├── services
│   │   ├── retrieval_chain.py  # LLM and retrieval logic
│   │   ├── vectorstore.py      # Milvus vector store integration
│   ├── main.py             # Entry point for the application
├── alembic                 # Database migrations
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Milvus setup
└── README.md               # Project documentation
```

---

## Technologies and Usage

### Core Technologies

1. **FastAPI (Web Framework)**
   - Version: Latest
   - Purpose: Backend API development
   - Key Features:
     - Async request handling
     - Automatic API documentation (Swagger/OpenAPI)
     - Type validation with Pydantic
     - High performance

2. **LangChain (v0.3.13)**
   - Purpose: RAG implementation
   - Components Used:
     - ChatOpenAI integration
     - Retrieval chains
     - Document loaders
     - Text splitters
     - History-aware retrievers

3. **Milvus (Vector Database)**
   - Purpose: Vector similarity search
   - Features:
     - Efficient embedding storage
     - Fast similarity search
     - Scalable architecture
     - Real-time search capabilities

4. **PostgreSQL**
   - Purpose: Relational data storage
   - Usage:
     - Query history logging
     - User session management
     - System metrics storage
     - Request/response tracking

5. **Docker & Docker Compose**
   - Purpose: Container orchestration
   - Services:
     - Milvus standalone
     - PostgreSQL database
     - etcd for configuration
     - MinIO for object storage
     - FastAPI application

### OpenAI API Integration

1. **Text Embeddings Generation**
   - Uses `text-embedding-ada-002` model
   - Converts documents and queries into vector embeddings
   - Enables semantic similarity search in Milvus
   - Processes both uploaded documents and user queries

2. **Answer Generation**
   - Uses `gpt-3.5-turbo` model
   - Temperature set to 0.7 for balanced creativity
   - Functions:
     - Contextualizes user queries for better retrieval
     - Generates human-like responses from retrieved documents
     - Maintains conversation context through chat history

3. **Integration Points**
   ```python
   # Document Processing
   Document → OpenAI Embeddings → Milvus Storage
   
   # Query Processing
   Query → OpenAI Embeddings → Milvus Search → 
   Retrieved Context → OpenAI Chat → Response
   ```

4. **Prompt Engineering**
   - Specialized prompts for pharmaceutical domain
   - System prompts ensure:
     - Professional medical tone
     - Accurate drug information
     - Appropriate medical terminology
     - Clear safety warnings and precautions

5. **Configuration**
   ```env
   OPENAI_API_KEY=your-api-key
   OPENAI_EMBEDDING_MODEL=text-embedding-ada-002
   OPENAI_CHAT_MODEL=gpt-3.5-turbo
   ```

### Development Tools

1. **Alembic**
   - Purpose: Database migrations
   - Usage:
     - Schema version control
     - Database upgrades/downgrades
     - Migration history tracking

2. **Poetry**
   - Purpose: Dependency management
   - Features:
     - Virtual environment management
     - Package version resolution
     - Build system integration

3. **Python Libraries**
   - `openai`: ChatGPT integration
   - `pymilvus`: Milvus client
   - `sqlalchemy`: Database ORM
   - `pydantic`: Data validation
   - `python-dotenv`: Environment management

### System Requirements

1. **Hardware Requirements**
   - CPU: 4+ cores recommended
   - RAM: 8GB minimum, 16GB recommended
   - Storage: 20GB+ free space
   - GPU: Optional, for improved embedding generation

2. **Software Requirements**
   - Python 3.9+
   - Docker Desktop
   - Git
   - OpenAI API key
   - PowerShell (for Windows)
   - Bash (for Linux/Mac)

### API Endpoints

1. **Document Management**
   ```
   POST /api/upload
   - Purpose: Upload documents
   - Accepts: Multipart form data
   - Returns: Upload status
   ```

2. **Search Operations**
   ```
   POST /api/search
   - Purpose: Query documents
   - Accepts: JSON query
   - Returns: AI-generated answer
   ```

3. **History Management**
   ```
   GET /api/history
   - Purpose: Retrieve query history
   - Returns: Past queries and responses
   ```

### Environment Variables

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rag_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=rag_db

# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_CHAT_MODEL=gpt-3.5-turbo

# Vector Store Configuration
MILVUS_URI=http://localhost:19530
COLLECTION_NAME=documents

# Document Processing
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

```

---

## PowerShell Execution Policy

If you encounter a PowerShell execution policy error when running the scripts, you have two options:

1. **Temporary Solution (Per Process)**
   The `start_app.ps1` script now automatically sets the execution policy for its process:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```

2. **Permanent Solution (User Scope)**
   Run PowerShell as Administrator and set the policy for your user:
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
   ```

> **Security Note for Healthcare Environments**: 
> - The temporary solution is recommended for healthcare environments as it maintains system-wide security policies
> - The execution policy change only affects the current process
> - No permanent changes are made to system security settings
> - This approach complies with common healthcare IT security requirements

This ensures you can run the application scripts while maintaining system security.

---

## Troubleshooting

### Common Issues

1. **Milvus Connection Error:**
   - Ensure Milvus is running and accessible at `http://localhost:19530`.

2. **Environment Variable Errors:**
   - Verify that the `.env` file is correctly configured.

3. **Database Migrations Fail:**
   - Check the `alembic.ini` configuration and ensure PostgreSQL is running.
 