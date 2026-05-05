import asyncio
from typing import List, Dict, Any
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion, OpenAIPromptExecutionSettings
from semantic_kernel.contents import ChatHistory
from semantic_kernel.functions import kernel_function
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior
from app.config.settings import settings
from app.prompts.agent_prompt import AGENT_TOOLS_PROMPT, HUMAN_INTENT, DIRECT_PROMPT
from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

class LocalTools:
    @kernel_function(description="Search information from vector database (RAG system).")
    def rag_tool(self, query: str):
        return rag_tool.func(query)

    @kernel_function(description="Search real-time information from the web.")
    def web_tool(self, query: str):
        return web_tool.func(query)

    @kernel_function(description="Solve math expressions")
    def calculator(self, expression: str):
        return calculator.func(expression)

    @kernel_function(description="Convert currency from one unit to another. Format: 100 USD to INR")
    def currency_tool(self, query: str):
        return currency_tool.func(query)

class SemanticGraph:
    def __init__(self):
        self.kernel = Kernel()
        self.service_id = "chat"
        model_id = settings.MODEL
        self.kernel.add_service(OpenAIChatCompletion(service_id=self.service_id, api_key=settings.OPEN_API_KEY, ai_model_id=model_id))
        self.kernel.add_plugin(LocalTools(), plugin_name="local")

    async def astream_events(self, state: Dict[str, Any], **kwargs):
        messages = state.get("messages", [])
        chat_completion = self.kernel.get_service(self.service_id)
        base_settings = chat_completion.get_prompt_execution_settings_class()(service_id=self.service_id)
        
        last_content = messages[-1].content.lower() if hasattr(messages[-1], "content") else str(messages[-1]).lower()
        
        if last_content not in ["direct", "indirect", "idirect"]:
            intent_history = ChatHistory()
            intent_history.add_system_message(HUMAN_INTENT)
            for m in messages: self._add_to_history(intent_history, m)
            
            yield {"event": "on_chain_start", "name": "human_intent", "data": {}}
            intent_res = await chat_completion.get_chat_message_content(chat_history=intent_history, settings=base_settings, kernel=self.kernel)
            
            yield {"event": "on_chat_model_stream", "data": {"chunk": AIMessage(content=str(intent_res))}}
            yield {"event": "on_chain_end", "name": "LangGraph", "data": {"output": {"messages": messages + [AIMessage(content=str(intent_res))], "stop": True}}}
            return
        
        intent = last_content

        if "direct" == intent:
            
            yield {"event": "on_chain_start", "name": "direct_llm", "data": {}}
            history = ChatHistory()
            history.add_system_message(DIRECT_PROMPT)
            
            for m in messages:
                content = m.content.lower() if hasattr(m, "content") else str(m).lower()
                if content not in ["direct", "indirect", "idirect"]: self._add_to_history(history, m)
                
            async for chunk_list in chat_completion.get_streaming_chat_message_contents(chat_history=history, settings=base_settings, kernel=self.kernel):
                for chunk in chunk_list:
                    if chunk.content: yield {"event": "on_chat_model_stream", "data": {"chunk": AIMessage(content=chunk.content)}}
                    
            full_res = await chat_completion.get_chat_message_content(chat_history=history, settings=base_settings, kernel=self.kernel)
            yield {"event": "on_chain_end", "name": "LangGraph", "data": {"output": {"messages": messages + [AIMessage(content=str(full_res))]}}}
            
        else:
            yield {"event": "on_chain_start", "name": "orchestrator", "data": {}}
            history = ChatHistory()
            history.add_system_message(AGENT_TOOLS_PROMPT)
            
            for m in messages:
                content = m.content.lower() if hasattr(m, "content") else str(m).lower()
                if content not in ["direct", "indirect", "idirect"]: self._add_to_history(history, m)
            
            exec_settings = chat_completion.get_prompt_execution_settings_class()(service_id=self.service_id)
            exec_settings.function_choice_behavior = FunctionChoiceBehavior.Auto()
            
            async for chunk_list in chat_completion.get_streaming_chat_message_contents(chat_history=history, settings=exec_settings, kernel=self.kernel):
                for chunk in chunk_list:
                    if chunk.content: yield {"event": "on_chat_model_stream", "data": {"chunk": AIMessage(content=chunk.content)}}
            
            full_res = await chat_completion.get_chat_message_content(chat_history=history, settings=exec_settings, kernel=self.kernel)
            yield {"event": "on_chain_end", "name": "LangGraph", "data": {"output": {"messages": messages + [AIMessage(content=str(full_res))]}}}

    def _add_to_history(self, history, msg):
        if isinstance(msg, HumanMessage): history.add_user_message(msg.content)
        elif isinstance(msg, AIMessage): history.add_assistant_message(msg.content)
        elif isinstance(msg, SystemMessage): history.add_system_message(msg.content)
        else: history.add_user_message(str(msg))

sk_graph = SemanticGraph()
