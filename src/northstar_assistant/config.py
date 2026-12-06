"""Central settings for the Northstar RAG project."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


@dataclass
class Settings:

    # LLM Configuration
    llm_provider: str = os.getenv("LLM_PROVIDER", "google")
    chat_model: str = os.getenv("CHAT_MODEL", "gemini-2.5-flash")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")

    # Vector Database
    vector_store: str = os.getenv("VECTOR_STORE", "chroma")
    chroma_directory: str = os.getenv("CHROMA_DIRECTORY", "./.chroma")
    chroma_collection: str = os.getenv("CHROMA_COLLECTION", "northstar_knowledge")
    database_url: str = os.getenv("DATABASE_URL", "")

    # Chunking
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "150"))

    # Retrieval
    retrieval_k: int = int(os.getenv("RETRIEVAL_K", "5"))

    # Conversation Memory
    history_window: int = int(os.getenv("HISTORY_WINDOW", "6"))

    # Knowledge Base
    knowledge_base_dir: str = os.getenv(
        "KNOWLEDGE_BASE_DIR", "data/knowledge_base"
    )


settings = Settings()