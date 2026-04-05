from qdrant_client import QdrantClient
from langchain_openai import OpenAIEmbeddings,ChatOpenAI
from app.config.settings import settings
from langchain.chat_models import init_chat_model
from langchain_qdrant import QdrantVectorStore
from app.constants.constants import COLLECTION_NAME

QDRANT_URL = "http://localhost:6333"

def get_vector_store():
    client = QdrantClient(url=QDRANT_URL)

    embedding = OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.OPEN_API_KEY
    )

    return QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embedding
    )
    
def model_instance():
    return init_chat_model(
        model=settings.MODEL,
        api_key=settings.OPEN_API_KEY,
        temperature=0.7,
        timeout=30,
        max_tokens=1000,
        max_retries=6
    )

def get_llm_utils():
    return ChatOpenAI(
    model=settings.MODEL,
    api_key=settings.OPEN_API_KEY,
    streaming=True
)