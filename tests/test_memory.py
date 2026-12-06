from northstar_assistant.memory.history import ConversationHistoryStore

store = ConversationHistoryStore()

store.append_turn(
    "session1",
    "What is the meal allowance?",
    "INR 1200"
)

store.append_turn(
    "session2",
    "What is the laptop policy?",
    "Refer to IT policy"
)

print(store.get_history("session1").messages)
print(store.get_history("session2").messages)