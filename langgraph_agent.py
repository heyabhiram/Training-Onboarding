         from typing import TypedDict

from langgraph.graph import END, StateGraph
from openai import OpenAI

client = OpenAI(base_url="http://localhost:4000", api_key="sk-local")
MODEL_NAME = "local-llama"


class AgentState(TypedDict):
    input: str
    intent: str
    output: str


def classify(state: AgentState) -> dict[str, str]:
    """Classify the user input as 'order_status' or 'general'."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the user's message as either 'order_status' or 'general'. "
                    "Reply with only one of those two labels."
                ),
            },
            {"role": "user", "content": state["input"]},
        ],
    )
    intent = (response.choices[0].message.content or "").strip()
    return {"intent": intent}


def tool_call(state: AgentState) -> dict[str, str]:
    """Return a mock order status response when intent is order_status."""
    if "order_status" in state["intent"].lower():
        return {"output": "Mock tool result: Order #1234 is out for delivery."}
    return {"output": ""}


def respond(state: AgentState) -> dict[str, str]:
    """Call the model with the original input if output is still empty."""
    if state.get("output"):
        return {}

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": state["input"]}],
    )
    reply = (response.choices[0].message.content or "").strip()
    return {"output": reply}


builder = StateGraph(AgentState)
builder.add_node("classify", classify)
builder.add_node("tool_call", tool_call)
builder.add_node("respond", respond)
builder.set_entry_point("classify")
builder.add_edge("classify", "tool_call")
builder.add_edge("tool_call", "respond")
builder.add_edge("respond", END)

graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke(
        {"input": "Where is my order #1234?", "intent": "", "output": ""}
    )
    print(result["output"])

