from app.models.agent_model import ChatRequest
from langchain_core.messages import HumanMessage, AIMessage

from app.agents.graph import graph
from app.memory.memory import load_memory, save_memory,get_all_session_id
from fastapi import HTTPException, status
from fastapi.responses import StreamingResponse
from app.constants.error_message import ErrorMessages
from app.utils.langfuse import langfuse_handler
import json
import asyncio
class AgentsController:
    
    @staticmethod 
    async def chat_inferencing(payload: ChatRequest):
        try:
            session_id = payload.session_id
            message = payload.message

            history = load_memory(session_id)
            print("payload", session_id, message)
            
            messages = []
            for m in history:
                if m["type"] == "HumanMessage":
                    messages.append(HumanMessage(content=m["content"]))
                else:
                    messages.append(AIMessage(content=m["content"]))

            messages.append(HumanMessage(content=message))
            
            async def event_generator():
                full_response = ""
                final_state = None
                
                try:
                    async for event in graph.astream_events(
                        {"messages": messages, "session_id": session_id},
                        config={"callbacks": [langfuse_handler], "configurable": {"thread_id": session_id}},
                        version="v2"
                    ):
                        kind = event["event"]
                        
                        if kind == "on_chain_start":
                            if event["name"] not in ["LangGraph", "agent_executor", "tools"]:
                                yield f"data: {json.dumps({'type': 'thinking', 'content': f'Step: {event['name']}'})}\n\n"
                        
                        elif kind == "on_tool_start":
                            yield f"data: {json.dumps({'type': 'thinking', 'content': f'Calling tool: {event['name']}...'})}\n\n"
                        
                        # Content tokens
                        elif kind == "on_chat_model_stream":
                            content = event["data"]["chunk"].content
                            if content:
                                full_response += content
                                yield f"data: {json.dumps({'type': 'content', 'content': content})}\n\n"
                        
                        # Tool results (Stream results as content if graph ends here)
                        elif kind == "on_tool_end":
                            result = event["data"].get("output")
                            if result:
                                content = ""
                                if hasattr(result, "content"):
                                    content = result.content
                                elif isinstance(result, str):
                                    content = result
                                
                                if content and not full_response: # Only stream if LLM hasn't started yet
                                    yield f"data: {json.dumps({'type': 'content', 'content': content})}\n\n"
                        
                        # Capture final state to save memory
                        elif kind == "on_chain_end" and event["name"] == "LangGraph":
                            final_state = event["data"]["output"]

                except Exception as e:
                    print(f"Error in event_generator: {e}")
                    yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
                    
                finally:
                    # Final attempt to save memory if we have a response
                    if full_response:
                        try:
                            # Re-load memory to get latest history (including user message)
                            current_history = load_memory(session_id)
                            
                            # Only append if not already there 
                            if not current_history or current_history[-1].get("content") != full_response:
                                updated_messages = messages + [AIMessage(content=full_response)]
                                save_memory(session_id, updated_messages)
                                print(f"Saved memory for session {session_id} in finally block")
                                
                        except Exception as save_error:
                            print(f"Error saving memory in finally: {save_error}")

            return StreamingResponse(event_generator(), media_type="text/event-stream")

        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG)
        
    @staticmethod
    def chat_history():
        try:
            return get_all_session_id()
        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG )
    
    @staticmethod
    def session_chat_history(session_id):
        try:
            return load_memory(session_id)
        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG )