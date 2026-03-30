import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from app.config.settings import settings
from app.constants.constants import DOC_PATH,VACTOR_PATH

def load_documents():
    documents=[]
    for file in os.listdir(DOC_PATH):
        if file.endswith(".pdf"):
            file_path=os.path.join(DOC_PATH,file)
            loader=PyPDFLoader(file_path)
            docs=loader.load()
                
            for doc in docs:
                 doc.metadata.update({
                    "source": file,
                    "file_name": file,
                    "page": doc.metadata.get("page", 0)
                })
                
            documents.extend(docs)
    print (len(documents))
    return documents

def clean_text(text):
    return text.replace("\n", " ").strip()

def create_chunk(documents):
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )
    chunks=splitter.split_documents(documents)
    cleaned_chunks=[]
    
    for i, chunk in enumerate(chunks):
        text = clean_text(chunk.page_content)
        
        if len(text) < 50:
            continue 
        
        chunk.metadata.update({
            "chunk_id": i,
            "length": len(text)
        })
        
        cleaned_chunks.append(chunk)
        
    return cleaned_chunks

def deduplicate_chunks(chunks):
    seen = set()
    unique_chunks = []

    for chunk in chunks:
        text = chunk.page_content
        if text not in seen:
            seen.add(text)
            unique_chunks.append(chunk)

    print(f"Deduplicated: {len(unique_chunks)} chunks")
    return unique_chunks

def create_embedding_store(chunks):
    embedding=OpenAIEmbeddings(model=settings.EMBEDDING_MODEL,api_key=settings.OPEN_API_KEY)
    vector_store = FAISS.from_documents(chunks, embedding)
    vector_store.save_local(VACTOR_PATH)
    print("Store successully")
    
if __name__ == "__main__":
    docs=load_documents()
    print(f"Loaded {len(docs)} pages")
    chunks=create_chunk(docs)
    chunks = deduplicate_chunks(chunks)
    print(f"Chunk size {len(chunks)}")
    
    embedding=create_embedding_store(chunks)