from langgraph.graph import StateGraph, END
from langchain_core.messages import AIMessage, ToolMessage
from app.agents.state import AgentState
from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from app.utils.helper import get_llm_utils

tools = [rag_tool, web_tool, calculator, currency_tool]

llm = get_llm_utils()


def agent_node(state: AgentState):
    messages = state["messages"]

    response = llm.bind_tools(tools).invoke(messages)

    print(f"\n[AGENT RESPONSE] -> {response}")
    print(f"[TOOL CALLS] -> {response.tool_calls}\n")

    return {"messages": messages + [response]}


def tool_node(state: AgentState):
    last_message = state["messages"][-1]
    print(f"last message=={last_message}")
    tool_messages = []

    for call in last_message.tool_calls:
        tool = {t.name: t for t in tools}[call["name"]]

        print(f"[TOOL EXECUTION] -> {call['name']} with args {call['args']}")

        try:
            output = tool.invoke(call["args"])
        except Exception as e:
            output = f"Error: {str(e)}"

        tool_messages.append(
            ToolMessage(
                content=str(output),
                tool_call_id=call["id"]
            )
        )

    print(f"[TOOL RESULT] -> {tool_messages}\n")

    return {"messages": state["messages"] + tool_messages}


def router(state: AgentState):
    last = state["messages"][-1]
    
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"

    return END


builder = StateGraph(AgentState)

builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)

builder.set_entry_point("agent")

builder.add_conditional_edges(
    "agent",
    router,
    {
        "tools": "tools",
        END: END
    }
)

builder.add_edge("tools", "agent")

graph = builder.compile()

png_bytes = graph.get_graph().draw_mermaid_png()
with open("workflow.png", "wb") as f:
    f.write(png_bytes)