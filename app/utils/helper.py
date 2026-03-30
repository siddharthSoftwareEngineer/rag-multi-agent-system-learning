from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from app.config.settings import settings
from app.constants.constants import VACTOR_PATH
from langchain.chat_models import init_chat_model

def get_vector_store():
    embedding = OpenAIEmbeddings(model=settings.EMBEDDING_MODEL, api_key=settings.OPEN_API_KEY )

    vector_store = FAISS.load_local(
        VACTOR_PATH,
        embedding,
        allow_dangerous_deserialization=True
    )

    return vector_store

def model_instance():
   return init_chat_model(
        model=settings.MODEL,
        api_key=settings.OPEN_API_KEY,
        temperature=0.7,
        timeout=30,
        max_tokens=1000,
        max_retries=6)