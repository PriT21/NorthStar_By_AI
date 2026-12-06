from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from northstar_assistant.chains.rag_chain import build_rag_chain
from northstar_assistant.tools import (
    NORTHSTAR_TOOLS,
    calculate_connectivity_reimbursement,
    calculate_meal_allowance,
    calculate_prorated_leave,
    check_expense_deadline,
    check_laptop_refresh,
)


def test_calculate_meal_allowance():
    assert calculate_meal_allowance.invoke({"full_days": 2, "partial_days": 1}) == "INR 3000"
    assert (
        calculate_meal_allowance.invoke({"full_days": 4, "international": True})
        == "USD 180"
    )


def test_check_expense_deadline():
    assert (
        check_expense_deadline.invoke(
            {"trip_end_date": "2026-03-01", "submission_date": "2026-03-16"}
        )
        == "On Time (deadline: 2026-03-16)"
    )
    assert (
        check_expense_deadline.invoke(
            {"trip_end_date": "2026-03-01", "submission_date": "2026-03-17"}
        )
        == "Late (deadline: 2026-03-16)"
    )


def test_calculate_prorated_leave():
    assert calculate_prorated_leave.invoke({"months_remaining": 7}) == 11.7


def test_check_laptop_refresh():
    assert (
        check_laptop_refresh.invoke(
            {"issue_date": "2024-02-29", "current_date": "2026-03-01"}
        )
        == "Not Eligible (refresh date: 2028-02-29)"
    )
    assert (
        check_laptop_refresh.invoke(
            {"issue_date": "2024-02-29", "current_date": "2028-02-29"}
        )
        == "Eligible (refresh date: 2028-02-29)"
    )


def test_calculate_connectivity_reimbursement():
    assert (
        calculate_connectivity_reimbursement.invoke({"billed_inr": 1250}) == 1000.0
    )
    assert (
        calculate_connectivity_reimbursement.invoke(
            {"billed_inr": 900, "full_month_unpaid": True}
        )
        == 0.0
    )


def test_rag_chain_executes_simple_tool_call():
    class FakeToolChatModel:
        def __init__(self):
            self.calls = 0

        def bind_tools(self, tools):
            def respond(messages):
                self.calls += 1
                if self.calls == 1:
                    return AIMessage(
                        content="",
                        tool_calls=[
                            {
                                "id": "call-1",
                                "name": "calculate_meal_allowance",
                                "args": {"full_days": 2, "partial_days": 1},
                            }
                        ],
                    )
                return AIMessage(content=f"Meal allowance: {messages[-1].content}")

            return RunnableLambda(respond)

    fake_retriever = RunnableLambda(
        lambda q: [Document(page_content="Meal formula", metadata={"source": "10.md"})]
    )
    chain = build_rag_chain(fake_retriever, FakeToolChatModel(), tools=NORTHSTAR_TOOLS)
    answer = chain.invoke({"question": "What is my meal allowance?", "history": []})
    assert "INR 3000" in answer
