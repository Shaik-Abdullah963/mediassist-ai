import os
import logging
from app.config.config import settings
from langchain_community.vectorstores import Milvus
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pymilvus import connections, utility
import uuid
import traceback

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.DEBUG)

def initialize_vectorstore():
    try:
        logger.info("Initializing Milvus Vector Store...")
        logger.info(f"Attempting to connect to Milvus at: {settings.MILVUS_URI}")
        
        # Close any existing connections first
        try:
            connections.disconnect("default")
        except Exception as e:
            logger.warning(f"Error disconnecting: {str(e)}")
        
        connections.connect(alias="default", host="localhost", port="19530")
        logger.info("Successfully connected to Milvus")
        
        logger.info("Initializing OpenAI embeddings...")
        embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY,
        )
        logger.info("OpenAI embeddings initialized")

        pdf_path = os.path.abspath(settings.FILEPATH)
        logger.info(f"Loading PDF from: {pdf_path}")
        if not os.path.exists(pdf_path):
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
            logger.warning(f"PDF file not found: {pdf_path}")
            # Create a simple text file as a fallback
            with open(pdf_path.replace('.pdf', '.txt'), 'w') as f:
                f.write("Sample document for testing. This is a placeholder.")
            # Update the path to the text file
            pdf_path = pdf_path.replace('.pdf', '.txt')
            loader = TextLoader(pdf_path)
        else:
            loader = PyPDFLoader(pdf_path)
            
        documents = loader.load()
        logger.info(f"Loaded {len(documents)} pages from document.")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len
        )
        docs = text_splitter.split_documents(documents)
        logger.info(f"Split documents into {len(docs)} chunks.")

        # Drop existing collection if it exists
        if settings.COLLECTION_NAME in utility.list_collections():
            logger.info(f"Dropping existing collection: {settings.COLLECTION_NAME}")
            utility.drop_collection(settings.COLLECTION_NAME)

        logger.info("Creating Milvus vector store...")
        vectorstore = Milvus.from_documents(
            docs,
            embeddings,
            connection_args={"host": "localhost", "port": "19530"},
            collection_name=settings.COLLECTION_NAME
        )
        logger.info("Milvus Vector Store initialization complete.")
        return vectorstore
    except Exception as e:
        logger.error(f"Error initializing vector store: {str(e)}\n{traceback.format_exc()}")
        raise

def create_vectorstore_from_file(file_path):
    try:
        logger.info(f"Creating vector store from file: {file_path}")
        
        # Close any existing connections first
        try:
            connections.disconnect("default")
        except Exception as e:
            logger.warning(f"Error disconnecting: {str(e)}")
            
        connections.connect(alias="default", host="localhost", port="19530")
        
        # Initialize embeddings
        embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY,
        )
        
        # Load document based on file type
        file_extension = os.path.splitext(file_path)[1].lower()
        logger.info(f"Processing file with extension: {file_extension}")
        
        if file_extension == '.pdf':
            loader = PyPDFLoader(file_path)
        elif file_extension == '.txt':
            loader = TextLoader(file_path)
        elif file_extension in ['.doc', '.docx']:
            loader = Docx2txtLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        documents = loader.load()
        logger.info(f"Loaded {len(documents)} pages from document.")
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len
        )
        docs = text_splitter.split_documents(documents)
        logger.info(f"Split document into {len(docs)} chunks.")
        
        # Create a unique collection name for this upload
        collection_name = f"doc_{uuid.uuid4().hex[:8]}"
        logger.info(f"Creating new collection: {collection_name}")
        
        # Create vector store
        vectorstore = Milvus.from_documents(
            docs,
            embeddings,
            connection_args={"host": "localhost", "port": "19530"},
            collection_name=collection_name
        )
        
        logger.info(f"Successfully created vector store with collection: {collection_name}")
        return vectorstore
        
    except Exception as e:
        logger.error(f"Error creating vector store from file: {str(e)}\n{traceback.format_exc()}")
        raise
