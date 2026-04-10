from langfuse import Langfuse, get_client
from langfuse.langchain import CallbackHandler
from app.config.settings import settings

Langfuse(
    public_key=settings.LANGFUSE_PUBLIC_KEY,
    secret_key=settings.LANGFUSE_SECRET_KEY,
    host=settings.LANGFUSE_BASE_URL
)

langfuse = get_client()
langfuse_handler = CallbackHandler()