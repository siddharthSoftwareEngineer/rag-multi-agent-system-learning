import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Qdrant
from langchain_openai import OpenAIEmbeddings
from qdrant_client import QdrantClient
from app.config.settings import settings
from app.constants.constants import DOC_PATH
from qdrant_client.models import VectorParams, Distance
from app.constants.constants import COLLECTION_NAME,QDRANT_CLIENT


client = QdrantClient(url=QDRANT_CLIENT)

def load_documents():
    documents = []

    for file in os.listdir(DOC_PATH):
        if file.endswith(".pdf"):
            file_path = os.path.join(DOC_PATH, file)

            loader = PyPDFLoader(file_path)
            docs = loader.load()

            for doc in docs:
                doc.metadata.update({
                    "source": file,
                    "file_name": file,
                    "page": doc.metadata.get("page", 0)
                })

            documents.extend(docs)

    print(f"Loaded {len(documents)} documents")
    return documents

def clean_text(text):
    return text.replace("\n", " ").strip()

def create_chunks(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )

    chunks = splitter.split_documents(documents)
    cleaned_chunks = []

    for i, chunk in enumerate(chunks):
        text = clean_text(chunk.page_content)

        if len(text) < 50:
            continue

        chunk.page_content = text
        chunk.metadata.update({"chunk_id": i,"length": len(text)})
        cleaned_chunks.append(chunk)

    print(f"Chunks created: {len(cleaned_chunks)}")
    return cleaned_chunks

def deduplicate_chunks(chunks):
    seen = set()
    unique_chunks = []

    for chunk in chunks:
        text = chunk.page_content

        if text not in seen:
            seen.add(text)
            unique_chunks.append(chunk)

    print(f"Deduplicated chunks: {len(unique_chunks)}")
    return unique_chunks

def get_vector_store():
    embedding = OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.OPEN_API_KEY
    )

    return Qdrant(
        client=client,
        collection_name=COLLECTION_NAME,
        embeddings=embedding
    )

def create_embedding_store(chunks):
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)
    print("Data stored successfully in Qdrant")

def create_collection_if_not_exists():
    collections = client.get_collections().collections
    existing = [col.name for col in collections]

    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=1536,
                distance=Distance.COSINE
            )
        )
        print("Collection created")
    else:
        print("Collection already exists")

if __name__ == "__main__":
    docs = load_documents()

    chunks = create_chunks(docs)
    chunks = deduplicate_chunks(chunks)
    create_collection_if_not_exists()
    create_embedding_store(chunks)