from langchain_community.vectorstores import Chroma
from app.rag.embeddings import get_embeddings

CHROMA_PATH = "chroma_db"

def store_documents(chunks):
    embeddings = get_embeddings()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )

    vector_store.persist()

    return vector_store