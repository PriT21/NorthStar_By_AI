from langchain_google_genai import GoogleGenerativeAIEmbeddings

from northstar_assistant.config import settings
from northstar_assistant.vectorstore.factory import create_vector_store
from northstar_assistant.retrieval.retriever import create_retriever

embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model
)

vectorstore = create_vector_store(embeddings, settings)

retriever = create_retriever(vectorstore, settings)

results = retriever.invoke(
    "What is the standard domestic meal allowance?"
)

for doc in results:
    print(doc.page_content[:200])
    print(doc.metadata)
    print("--------")