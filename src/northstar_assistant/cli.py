import sys

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from northstar_assistant.chains.rag_chain import build_rag_chain
from northstar_assistant.config import settings
from northstar_assistant.ingestion.indexer import ingest
from northstar_assistant.memory.history import ConversationHistoryStore
from northstar_assistant.retrieval.retriever import create_retriever
from northstar_assistant.services.chat_service import ChatService
from northstar_assistant.tools import NORTHSTAR_TOOLS
from northstar_assistant.vectorstore.factory import create_vector_store


def create_chat_service():
    embeddings = GoogleGenerativeAIEmbeddings(model=settings.embedding_model)
    vector_store = create_vector_store(embeddings, settings)
    retriever = create_retriever(vector_store, settings)
    chat_model = ChatGoogleGenerativeAI(model=settings.chat_model)
    rag_chain = build_rag_chain(retriever, chat_model, tools=NORTHSTAR_TOOLS)
    history_store = ConversationHistoryStore()
    return ChatService(rag_chain=rag_chain, history_store=history_store)


def main():
    if "--ingest" in sys.argv:
        ingest()
        return

    chat_service = create_chat_service()
    conversation_id = "default"
    print("Northstar RAG Assistant ready. Type 'exit' or 'quit' to stop.")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        answer = chat_service.ask(conversation_id, question)
        print(f"\nAssistant: {answer}")


if __name__ == "__main__":
    main()
