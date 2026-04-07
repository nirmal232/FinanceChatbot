"""Chroma vector store management."""

from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from config import CHROMA_PERSIST_DIR, EMBEDDING_MODEL, OPENAI_API_KEY


def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model=EMBEDDING_MODEL, api_key=OPENAI_API_KEY)


def get_vectorstore() -> Chroma:
    """Get or create the Chroma vector store."""
    return Chroma(
        collection_name="sec_filings",
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_PERSIST_DIR,
    )


def add_documents(docs: list[Document]) -> None:
    """Add documents to the vector store in batches."""
    vs = get_vectorstore()
    batch_size = 100
    for i in range(0, len(docs), batch_size):
        batch = docs[i : i + batch_size]
        vs.add_documents(batch)
        print(f"  Added batch {i // batch_size + 1} ({len(batch)} chunks)")
    print(f"Total documents in store: {vs._collection.count()}")


def get_retriever(k: int = 5):
    """Return a retriever over the vector store."""
    vs = get_vectorstore()
    return vs.as_retriever(search_kwargs={"k": k})
