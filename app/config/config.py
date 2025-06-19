import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "DATABASE_URL")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "OPENAI_API_KEY")
    MILVUS_URI = os.getenv("MILVUS_URI", "http://localhost:19530")
    FILEPATH = os.getenv("FILEPATH", os.path.abspath("app/static/doc/druglistt.pdf"))
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    COLLECTION_NAME = "drug_collection2"

    # OpenAI settings
    OPENAI_API_TYPE = os.getenv("OPENAI_API_TYPE", "openai")
    OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    OPENAI_API_VERSION = os.getenv("OPENAI_API_VERSION", "2023-05-15")
    OPENAI_EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-3.5-turbo")

settings = Settings()
