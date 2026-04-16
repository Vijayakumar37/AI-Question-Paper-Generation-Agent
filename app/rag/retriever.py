from langchain_community.vectorstores import Chroma
from app.rag.embeddings import get_embeddings

CHROMA_PATH = "chroma_db"

def get_retriever():
    embeddings = get_embeddings()
    vector_store = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )
    return vector_store.as_retriever(search_kwargs={"k": 5})