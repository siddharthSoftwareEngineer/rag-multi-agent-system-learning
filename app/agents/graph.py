from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage

from app.agents.state import AgentState
from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from app.utils.helper import get_llm_utils
from langchain_core.messages import ToolMessage

tools = [rag_tool, web_tool, calculator, currency_tool]

llm = get_llm_utils()

def agent_node(state):
    messages = state["messages"]

    response = llm.bind_tools(tools).invoke(messages)
    print(response)
    
    if response.tool_calls:
        tool_messages = []

        for tool_call in response.tool_calls:
            tool = next(t for t in tools if t.name == tool_call["name"])

            result = tool.invoke(tool_call["args"])
            tool_messages.append(ToolMessage(content=result,tool_call_id=tool_call["id"]) )

        return {"messages": messages + [response] + tool_messages }

    return {"messages": messages + [response] }

def tool_node(state: AgentState):
    last_message = state["messages"][-1]

    results = []

    for call in last_message.tool_calls:
        tool = {t.name: t for t in tools}[call["name"]]
        output = tool.invoke(call["args"])

        results.append(AIMessage(content=str(output)))

    return {"messages": state["messages"] + results}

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