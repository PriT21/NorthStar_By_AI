from langchain_core.chat_history import InMemoryChatMessageHistory


class ConversationHistoryStore:

    def __init__(self):
        self.sessions = {}

    def get_history(self, conversation_id):

        if conversation_id not in self.sessions:
            self.sessions[conversation_id] = InMemoryChatMessageHistory()

        return self.sessions[conversation_id]

    def append_turn(self, conversation_id, user_message, assistant_message):

        history = self.get_history(conversation_id)

        history.add_user_message(user_message)
        history.add_ai_message(assistant_message)

    def clear(self, conversation_id):

        history = self.get_history(conversation_id)
        history.clear()