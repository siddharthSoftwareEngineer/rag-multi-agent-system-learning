from langgraph.graph import StateGraph, END,START
from langchain_core.messages import ToolMessage,SystemMessage
from app.agents.state import AgentState
from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from app.utils.helper import get_llm_utils

tools = [rag_tool, web_tool, calculator, currency_tool]

llm = get_llm_utils()

def orchestrator(state: AgentState):
    messages = state["messages"]
    system_prompt = SystemMessage(
            content="""
            You are an AI agent.
            You MUST use tools whenever applicable.
            Do NOT answer directly if a tool can be used.
            Always prefer tool usage over your own knowledge.
            """
        )
    response = llm.bind_tools(tools).invoke([system_prompt]+messages)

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

builder.add_node("orchestrator", orchestrator)
builder.add_node("tools", tool_node)

builder.set_entry_point("orchestrator")
builder.add_edge(START,"orchestrator")
builder.add_conditional_edges(
    "orchestrator",
    router,
    {
        "tools": "tools",
        END: END
    }
)


graph = builder.compile()

png_bytes = graph.get_graph().draw_mermaid_png()
with open("workflow.png", "wb") as f:
    f.write(png_bytes)