from northstar_assistant.chains.prompts import prompt

result = prompt.invoke({
    "context": "Domestic meal allowance is Rs. 800 per day.",
    "question": "What is the domestic meal allowance?",
    "history": []
})

print(result)