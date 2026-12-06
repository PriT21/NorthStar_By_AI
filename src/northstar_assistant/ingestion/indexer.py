import hashlib
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from northstar_assistant.config import settings
from northstar_assistant.ingestion.chunker import chunk_documents
from northstar_assistant.ingestion.loader import load_knowledge_base
from northstar_assistant.vectorstore.factory import create_vector_store


def build_chunk_ids(chunks) -> list[str]:
    return [
        hashlib.sha256(
            (chunk.metadata.get("source", "") + chunk.page_content).encode()
        ).hexdigest()
        for chunk in chunks
    ]


def ingest_documents(documents) -> int:
    chunks = chunk_documents(documents)
    if not chunks:
        return 0

    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embedding_model)
    vectorstore = create_vector_store(embeddings, settings)
    ids = build_chunk_ids(chunks)
    vectorstore.add_documents(documents=chunks, ids=ids)
    return len(chunks)


def ingest_file(file_path: str | Path) -> int:
    loader = TextLoader(str(file_path), encoding="utf-8")
    documents = loader.load()
    return ingest_documents(documents)


def ingest():
    documents = load_knowledge_base(settings.knowledge_base_dir)
    count = ingest_documents(documents)
    print(f"Indexed {count} chunks!")
