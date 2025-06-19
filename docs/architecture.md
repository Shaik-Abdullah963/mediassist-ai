# MediAssist AI - Project Architecture

## 1. FastAPI Implementation
The application is built using FastAPI, a modern Python web framework that excels at creating RESTful APIs.

```python
# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Mount static files and configure CORS
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.add_middleware(CORSMiddleware, allow_origins=["*"])
```

Key FastAPI features used:
- Automatic API documentation (Swagger UI at `/docs`)
- Request/Response validation using Pydantic models
- Async request handling for better performance
- Static file serving for frontend assets

## 2. PostgreSQL Database Integration
PostgreSQL is used to store chat history and document metadata.

```python
# app/config/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database connection setup
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Models definition
class RequestLog(Base):
    __tablename__ = "request_logs"
    id = Column(Integer, primary_key=True)
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    created_date = Column(DateTime, nullable=False)
```

Database features:
- SQLAlchemy ORM for database operations
- Connection pooling for efficient resource usage
- Transaction management
- Request logging for analytics

## 3. Milvus Vector Database
Milvus is used for semantic search capabilities, storing document embeddings for efficient retrieval.

```python
# app/services/vectorstore.py
from langchain_community.vectorstores import Milvus
from langchain_openai import OpenAIEmbeddings

def create_vectorstore_from_file(file_path):
    # Initialize embeddings
    embeddings = OpenAIEmbeddings(
        model=settings.OPENAI_EMBEDDING_MODEL,
        api_key=settings.OPENAI_API_KEY
    )
    
    # Load and process document
    loader = get_document_loader(file_path)
    documents = loader.load()
    
    # Create vector store
    vectorstore = Milvus.from_documents(
        documents,
        embeddings,
        connection_args={"host": "localhost", "port": "19530"}
    )
    return vectorstore
```

Vector search features:
- Document chunking for granular search
- OpenAI embeddings for semantic understanding
- Efficient similarity search using Milvus
- Support for multiple document types (PDF, TXT, DOC, DOCX)

## 4. Docker Containerization
The application is containerized using Docker for consistent deployment across environments.

```yaml
# docker-compose.yml
version: '3.7'
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  milvus:
    image: milvusdb/milvus:latest
    environment:
      ETCD_ENDPOINTS: etcd:2379
      MINIO_ADDRESS: minio:9000
    ports:
      - "19530:19530"
```

Docker features:
- Multi-container orchestration with docker-compose
- Environment variable management
- Volume persistence for databases
- Network isolation and service discovery

## 5. Application Flow
1. **Document Upload**:
   - User uploads a document through the frontend
   - Document is processed and split into chunks
   - Chunks are embedded and stored in Milvus

2. **Query Processing**:
   - User sends a question
   - Question is converted to embedding
   - Similar document chunks are retrieved from Milvus
   - LLM generates response using retrieved context

3. **Response Handling**:
   - Response is sent back to frontend
   - Interaction is logged in PostgreSQL
   - Frontend displays the response in chat interface

This architecture ensures:
- Scalable and maintainable codebase
- Efficient document search and retrieval
- Persistent storage of interactions
- Easy deployment and scaling
