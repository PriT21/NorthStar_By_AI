class ChatService:
    def __init__(self, rag_chain, history_store):
        self.rag_chain = rag_chain
        self.history_store = history_store

    def ask(self, conversation_id, question):
        history = self.history_store.get_history(conversation_id)
        answer = self.rag_chain.invoke({
            "question": question,
            "history": history.messages,
        })
        self.history_store.append_turn(conversation_id, question, answer)
        return answer

    def clear_conversation(self, conversation_id):
        self.history_store.clear(conversation_id)
