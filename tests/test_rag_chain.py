from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings
)

from northstar_assistant.config import settings
from northstar_assistant.vectorstore.factory import create_vector_store
from northstar_assistant.retrieval.retriever import create_retriever
from northstar_assistant.chains.rag_chain import build_rag_chain


# 1. Initialize embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model
)

# 2. Connect to Chroma
vectorstore = create_vector_store(embeddings, settings)

# 3. Create retriever
retriever = create_retriever(vectorstore, settings)

# 4. Initialize Gemini
chat_model = ChatGoogleGenerativeAI(
    model=settings.chat_model
)

# 5. Build RAG chain
chain = build_rag_chain(retriever, chat_model)

# 6. Ask a question
response = chain.invoke({
    "question": "What is the standard domestic meal allowance?",
    "history": []
})

print(response)