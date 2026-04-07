"""Process raw filing text into LangChain Documents and load into Chroma."""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP


def create_documents(raw_docs: list[dict]) -> list[Document]:
    """Convert raw filing dicts into chunked LangChain Documents."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks = []
    for doc in raw_docs:
        chunks = splitter.create_documents(
            texts=[doc["text"]],
            metadatas=[doc["metadata"]],
        )
        all_chunks.extend(chunks)

    print(f"Created {len(all_chunks)} chunks from {len(raw_docs)} documents")
    return all_chunks
