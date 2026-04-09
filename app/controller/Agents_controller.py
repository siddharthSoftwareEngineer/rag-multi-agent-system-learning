from app.models.agent_model import ChatRequest
from langchain_core.messages import HumanMessage, AIMessage
from app.agents.langchain import agent
from app.memory.memory import load_memory, save_memory,get_all_session_id
from fastapi import HTTPException,status
from app.constants.error_message import ErrorMessages

class AgentsController:
    
    from langchain_core.messages import HumanMessage, AIMessage

    @staticmethod
    def chat_inferencing(payload: ChatRequest):
        try:
            session_id = payload.session_id
            message = payload.message
            history = load_memory(session_id)

            chat_history = []
            for m in history:
                if m["type"] == "HumanMessage":
                    chat_history.append(HumanMessage(content=m["content"]))
                else:
                    chat_history.append(AIMessage(content=m["content"]))

            result = agent.invoke({"input": message,"chat_history": chat_history})
            response_text = result["output"]

            updated_messages = chat_history + [HumanMessage(content=message),AIMessage(content=response_text)]
            save_memory(session_id, updated_messages)

            return {"response": response_text}

        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=ErrorMessages.SOMETHING_WENT_WRONG)
            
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