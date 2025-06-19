from app.routes.search import router
from app.services.retrieval_chain import setup_retrieval_chain
from app.models.schemas.prompts import contextualize_q_prompt, qa_prompt
from app.config.config import settings

print("All imports successful!")
print(f"Settings: {settings.__dict__}")
