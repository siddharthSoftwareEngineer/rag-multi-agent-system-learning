from app.models.agent_model import ChatRequest
from langchain_core.messages import HumanMessage, AIMessage

from app.agents.graph import graph
from app.memory.memory import load_memory, save_memory,get_all_session_id
from fastapi import HTTPException,status
from app.constants.error_message import ErrorMessages
from app.utils.langfuse import langfuse_handler
class AgentsController:
    
    @staticmethod 
    async def chat_inferencing(payload:ChatRequest):
        try:
            session_id = payload.session_id
            message = payload.message

            history = load_memory(session_id)
            print("paload",session_id,message)
            
            messages = []
            for m in history:
                if m["type"] == "HumanMessage":
                    messages.append(HumanMessage(content=m["content"]))
                else:
                    messages.append(AIMessage(content=m["content"]))

            messages.append(HumanMessage(content=message))
            result = await graph.ainvoke({"messages": messages, "session_id": session_id },config={
                "callbacks": [langfuse_handler]
            })
            updated_messages = result["messages"]

            save_memory(session_id, updated_messages)

            return {"response": updated_messages[-1].content }
        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG )
        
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