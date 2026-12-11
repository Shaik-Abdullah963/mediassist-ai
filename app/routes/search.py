from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from langchain_core.messages import AIMessage, HumanMessage
from app.services.retrieval_chain import setup_retrieval_chain, create_new_retrieval_chain
from app.models.model import RequestLog
from app.config.db import SessionLocal
import os
import shutil
import datetime
import json
import logging
import traceback
from typing import List, Literal

router = APIRouter()

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Global variable to store the current RAG chain
current_rag_chain = None

try:
    logger.info("Setting up initial RAG chain...")
    current_rag_chain = setup_retrieval_chain()
    if not current_rag_chain:
        raise RuntimeError("Failed to initialize the RAG chain.")
    logger.info("Initial RAG chain setup complete")
except Exception as e:
    logger.error(f"Error setting up RAG chain: {str(e)}\n{traceback.format_exc()}")
    raise

# Only the most recent messages are sent to the model, to limit cost and prompt size
MAX_HISTORY_MESSAGES = 10

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class QueryRequest(BaseModel):
    query: str
    # Earlier messages, oldest first. The browser sends them, so the server keeps no per-user state.
    chat_history: List[ChatMessage] = Field(default_factory=list)

def to_langchain_messages(history: List[ChatMessage]):
    """Convert the most recent chat messages to the types LangChain expects."""
    return [
        HumanMessage(content=m.content) if m.role == "user" else AIMessage(content=m.content)
        for m in history[-MAX_HISTORY_MESSAGES:]
    ]

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        logger.info(f"Received file upload: {file.filename}")
        
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join("app", "static", "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the file
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File saved to: {file_path}")
        
        # Create new RAG chain with uploaded file
        global current_rag_chain
        current_rag_chain = create_new_retrieval_chain(file_path)
        
        return {"message": "File uploaded successfully and knowledge base updated"}
    except Exception as e:
        error_msg = f"Error uploading file: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@router.post("/search")
async def search_articles(request: QueryRequest):
    try:
        logger.info(f"Received query: {request.query}")
        
        if current_rag_chain is None:
            raise HTTPException(status_code=400, detail="No document has been uploaded yet. Please upload a document first.")
        
        # Invoke the RAG chain
        logger.info("Invoking RAG chain...")
        chain_input = {
            "input": request.query,
            "chat_history": to_langchain_messages(request.chat_history)
        }
        logger.debug(f"Chain input: {chain_input}")
        
        result = current_rag_chain.invoke(chain_input)
        logger.debug(f"Raw chain result: {result}")
        
        # Extract the answer from the result
        if isinstance(result, dict):
            answer = result.get("answer", "")
        else:
            answer = str(result)
            
        if not answer:
            answer = "I apologize, but I couldn't find a specific answer to your question in the uploaded document."
            
        logger.info(f"Generated answer: {answer}")
        
        try:
            # Log the request and response
            log_entry = RequestLog(
                query=request.query,
                response=json.dumps({"answer": answer}),
                created_date=datetime.datetime.utcnow()
            )
            
            with SessionLocal() as db_session:
                db_session.add(log_entry)
                db_session.commit()
        except Exception as log_error:
            # If logging fails, just log the error but don't fail the request
            logger.error(f"Error logging request: {str(log_error)}")
        
        return {"answer": answer}
    except Exception as e:
        error_msg = f"Error processing request: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@router.get("/list-uploads")
def list_uploads():
    """List all filenames in the uploads directory."""
    try:
        upload_dir = os.path.join("app", "static", "uploads")
        if not os.path.exists(upload_dir):
            return {"files": []}
        files = [f for f in os.listdir(upload_dir) if os.path.isfile(os.path.join(upload_dir, f))]
        
        # Get file info
        file_infos = []
        for f in files:
            file_path = os.path.join(upload_dir, f)
            file_size = os.path.getsize(file_path) # Size in bytes
            mod_time = os.path.getmtime(file_path) # Modification time
            file_ext = os.path.splitext(f)[1].lower().replace('.', '')
            file_info = {
                "name": f,
                "size": file_size,
                "size_formatted": format_file_size(file_size),
                "modified": datetime.datetime.fromtimestamp(mod_time).isoformat(),
                "type": file_ext
            }
            file_infos.append(file_info)
            
        return {"files": file_infos}
    except Exception as e:
        logger.error(f"Error listing uploads: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list uploaded files.")
        
def format_file_size(size_bytes):
    """Format file size from bytes to human-readable format"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

@router.get("/document-summary")
def get_document_summary(filename: str = Query(..., description="Name of the file to summarize")):
    """Get a quick summary/preview of a document"""
    try:
        upload_dir = os.path.join("app", "static", "uploads")
        file_path = os.path.join(upload_dir, filename)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found.")
            
        # Get file metadata
        file_size = os.path.getsize(file_path)
        mod_time = os.path.getmtime(file_path)
        file_ext = os.path.splitext(filename)[1].lower().replace('.', '')
        
        # Generate a quick summary based on file type
        file_content = ""
        keywords = []
        
        try:
            # For different file types, extract some preview content
            if file_ext == "pdf":
                from pypdf import PdfReader
                reader = PdfReader(file_path)
                # Get text from first page or two for preview
                pages_to_read = min(2, len(reader.pages))
                for i in range(pages_to_read):
                    page = reader.pages[i]
                    file_content += page.extract_text()[:500]  # First 500 chars per page
                    
            elif file_ext in ["txt"]:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    file_content = f.read(1000)  # First 1000 chars
                    
            elif file_ext in ["docx"]:
                import docx2txt
                text = docx2txt.process(file_path)
                file_content = text[:1000]  # First 1000 chars
                
            elif file_ext in ["doc"]:
                # Basic handling for .doc
                file_content = "[Document preview not available for .doc format]"
                
            # Generate simple keywords by frequency
            if file_content:
                # Very basic keyword extraction
                words = file_content.lower().split()
                # Filter out common words
                stopwords = ["the", "and", "is", "in", "to", "of", "a", "for", "with", "on", "by"]
                filtered_words = [w for w in words if len(w) > 3 and w not in stopwords]
                # Count frequency
                from collections import Counter
                word_counts = Counter(filtered_words).most_common(5)
                keywords = [word for word, _ in word_counts]
        except Exception as e:
            logger.warning(f"Error extracting preview: {str(e)}")
            file_content = "[Preview not available]"      
        
        # Truncate content if too long
        if len(file_content) > 300:
            file_content = file_content[:297] + "..."
            
        return {
            "filename": filename,
            "size": format_file_size(file_size),
            "modified": datetime.datetime.fromtimestamp(mod_time).isoformat(),
            "type": file_ext.upper(),
            "preview": file_content,
            "keywords": keywords
        }
        
    except Exception as e:
        logger.error(f"Error getting document summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get document summary.")

@router.post("/load-upload")
def load_upload(filename: str = Query(..., description="Name of the file to load")):
    """Switch the current knowledge base to the selected uploaded file."""
    try:
        upload_dir = os.path.join("app", "static", "uploads")
        file_path = os.path.join(upload_dir, filename)
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found.")
        global current_rag_chain
        current_rag_chain = create_new_retrieval_chain(file_path)
        logger.info(f"Loaded retrieval chain for file: {filename}")
        return {"message": f"Knowledge base switched to {filename}"}
    except Exception as e:
        logger.error(f"Error loading upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load uploaded file.")

@router.get("/")
def root():
    return {"message": "Welcome to the Document Q&A API"}
