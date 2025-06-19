import logging
from langchain_openai import ChatOpenAI
from pymilvus import utility
from app.models.schemas.prompts import contextualize_q_prompt, qa_prompt
from app.services.vectorstore import initialize_vectorstore, create_vectorstore_from_file
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from app.config.config import settings
from langchain_core.messages import HumanMessage, AIMessage

logger = logging.getLogger(__name__)

def setup_retrieval_chain():
    """Initialize the default retrieval chain using the default document."""
    try:
        logger.info("Initializing vector store...")
        db = initialize_vectorstore()
        logger.info("Vector store initialized")

        logger.info("Setting up retriever...")
        retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 5})
        logger.info("Retriever setup complete")

        logger.info("Initializing ChatOpenAI...")
        llm = ChatOpenAI(
            model=settings.OPENAI_CHAT_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.7
        )
        logger.info("ChatOpenAI initialized")

        collections = utility.list_collections()
        logger.info(f"Collections in Milvus: {collections}")

        logger.info("Creating history-aware retriever...")
        history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
        logger.info("History-aware retriever created")

        logger.info("Creating document chain...")
        document_chain = create_stuff_documents_chain(
            llm=llm,
            prompt=qa_prompt
        )
        logger.info("Document chain created")
        
        logger.info("Creating final retrieval chain...")
        retrieval_chain = create_retrieval_chain(history_aware_retriever, document_chain)
        logger.info("Retrieval chain created successfully")

        # Test the chain with a simple query
        try:
            logger.info("Testing chain with a simple query...")
            test_result = retrieval_chain.invoke({
                "input": "test query",
                "chat_history": []
            })
            logger.info(f"Test query successful. Result structure: {test_result.keys()}")
        except Exception as e:
            logger.error(f"Test query failed: {str(e)}")
            raise
        
        return retrieval_chain
    except Exception as e:
        logger.error(f"Error in setup_retrieval_chain: {str(e)}", exc_info=True)
        raise

def create_new_retrieval_chain(file_path):
    """Create a new retrieval chain using the uploaded document."""
    try:
        logger.info(f"Creating new vector store from file: {file_path}")
        db = create_vectorstore_from_file(file_path)
        logger.info("Vector store created")

        logger.info("Setting up retriever...")
        retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 5})
        logger.info("Retriever setup complete")

        logger.info("Initializing ChatOpenAI...")
        llm = ChatOpenAI(
            model=settings.OPENAI_CHAT_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.7
        )
        logger.info("ChatOpenAI initialized")

        logger.info("Creating history-aware retriever...")
        history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
        logger.info("History-aware retriever created")

        logger.info("Creating document chain...")
        document_chain = create_stuff_documents_chain(
            llm=llm,
            prompt=qa_prompt
        )
        logger.info("Document chain created")
        
        logger.info("Creating final retrieval chain...")
        retrieval_chain = create_retrieval_chain(history_aware_retriever, document_chain)
        logger.info("Retrieval chain created successfully")
        
        return retrieval_chain
    except Exception as e:
        logger.error(f"Error in create_new_retrieval_chain: {str(e)}", exc_info=True)
        raise
