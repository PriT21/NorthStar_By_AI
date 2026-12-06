import json

from langchain_core.messages import ToolMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

from northstar_assistant.chains.prompts import prompt


def _format_docs(docs) -> str:
    return "\n\n".join(
        f"Source: {doc.metadata.get('source', 'unknown')}\n{doc.page_content}"
        for doc in docs
    )


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        ]
        return "".join(parts).strip()
    return str(content)


def build_rag_chain(retriever, chat_model, tools=None):
    if not tools or not hasattr(chat_model, "bind_tools"):
        return (
            RunnablePassthrough.assign(
                context=RunnableLambda(lambda x: x["question"])
                | retriever
                | RunnableLambda(_format_docs)
            )
            | prompt
            | chat_model
            | StrOutputParser()
        )

    tool_map = {tool.name: tool for tool in tools}
    model_with_tools = chat_model.bind_tools(tools)

    def run_with_tools(inputs: dict) -> str:
        question = inputs["question"]
        history = inputs.get("history", [])
        docs = retriever.invoke(question)
        context = _format_docs(docs)
        messages = prompt.format_messages(
            context=context,
            history=history,
            question=question,
        )

        response = model_with_tools.invoke(messages)
        for _ in range(4):
            tool_calls = getattr(response, "tool_calls", None)
            if not tool_calls:
                break
            messages.append(response)
            for call in tool_calls:
                tool_fn = tool_map.get(call["name"])
                if tool_fn is None:
                    result = {"error": f"Unknown tool: {call['name']}"}
                else:
                    try:
                        result = tool_fn.invoke(call.get("args", {}))
                    except Exception as exc:
                        result = {"error": str(exc)}
                messages.append(
                    ToolMessage(
                        content=json.dumps(result),
                        tool_call_id=call["id"],
                    )
                )
            response = model_with_tools.invoke(messages)

        return _extract_text(response.content)

    return RunnableLambda(run_with_tools)
