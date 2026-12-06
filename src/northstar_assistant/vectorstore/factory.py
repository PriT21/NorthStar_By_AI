"""TODO: implement Chroma OR PGVector construction in this module only."""
from langchain_chroma import Chroma
def create_vector_store(embeddings, settings):
    vector_store=Chroma(
        collection_name=settings.chroma_collection,
        embedding_function=embeddings,
        persist_directory=settings.chroma_directory
    )
   
    return vector_store