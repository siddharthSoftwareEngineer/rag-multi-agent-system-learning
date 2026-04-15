from langgraph.graph import StateGraph, END, START
from langchain_core.messages import ToolMessage, SystemMessage
from app.agents.state import AgentState
from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from app.utils.helper import get_llm_utils
from app.prompts.agent_prompt import AGENT_TOOLS_PROMPT
from app.mcp.client import call_mcp_tool, get_cached_tools

llm = get_llm_utils()

async def human_intent(state: AgentState):
    messages = state["messages"]

    last_user_msg = messages[-1].content.lower()
    print(f"[last user message]=> {last_user_msg}")
    if last_user_msg in ["direct", "indirect"]:
        return {"messages": messages, "stop": False}

    system_prompt = SystemMessage(content="""
Ask the user:
- Do you want to use internal knowledge (RAG)?
- Or direct answer from model?

Reply ONLY:
direct OR indirect

Do NOT answer the question.
""")

    response = await llm.ainvoke([system_prompt] + messages)
    print(f"[human response]=> {response}")
    return {
        "messages": messages + [response],
        "stop": True
    }

def stop_router(state: AgentState):
    if state.get("stop"):
        return END
    return "intent"

def intent_router(state: AgentState):
    last = state["messages"][-1].content.lower()

    print(f"[INTENT] -> {last}")

    if last == "direct":
        return "direct"
    elif last== "indirect":
        return "orchestrator"

    return END

def direct_llm(state: AgentState):
    messages = state["messages"]

    system_prompt = SystemMessage(content="""
Answer the user's original question directly.
Do NOT use any tools.
""")

    response = llm.invoke([system_prompt] + messages)

    return {"messages": messages + [response]}

async def orchestrator(state: AgentState):
    tools = await get_cached_tools()
    messages = state["messages"]
    system_prompt = SystemMessage(content=AGENT_TOOLS_PROMPT)

    response =await llm.bind_tools(tools).ainvoke([system_prompt] + messages)

    print(f"\n[AGENT RESPONSE] -> {response}")
    print(f"[TOOL CALLS] -> {response.tool_calls}\n")

    return {"messages": messages + [response]}

async def tool_node(state: AgentState):
    last_message = state["messages"][-1]
    tool_messages = []

    for call in last_message.tool_calls:
        print(f"[TOOL EXECUTION] -> {call['name']} with args {call['args']}")
        
        if not call["args"]:
            clean_result = "Error: Missing required arguments"
        else:
            try:
                result = await call_mcp_tool(call["name"], call["args"])
                clean_result=result.content[0].text
            except Exception as e:
                clean_result = f"Error: {str(e)}"
      
        
        tool_messages.append(
            ToolMessage(
                content=clean_result,  
                tool_call_id=call["id"]
            )
        )

    print(f"[TOOL RESULT] -> {tool_messages}\n")

    return {"messages": state["messages"]+tool_messages}

def tool_router(state: AgentState):
    last = state["messages"][-1]

    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"

    return END

def intent_node(state: AgentState):
    return state

builder = StateGraph(AgentState)

builder.add_node("human_intent", human_intent)
builder.add_node("direct", direct_llm)
builder.add_node("orchestrator", orchestrator)
builder.add_node("tools", tool_node)
builder.add_node("intent_router", intent_node) 

builder.set_entry_point("human_intent")

builder.add_conditional_edges(
    "human_intent",
    stop_router,
    {
        END: END,
        "intent": "intent_router"
    }
)

builder.add_conditional_edges(
    "intent_router",
    intent_router,
    {
        "direct": "direct",
        "orchestrator": "orchestrator",
        END: END
    }
)

# 🚀 TOOL LOOP
builder.add_conditional_edges(
    "orchestrator",
    tool_router,
    {
        "tools": "tools",
        END: END
    }
)

# builder.add_edge("tools", "orchestrator")

graph = builder.compile()