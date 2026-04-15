from fastapi import APIRouter
from app.models.inferencing_model import InferencingRequest,InferencingResponse
from app.controller.Inferencing_controller import InferencingController
from app.controller.Agents_controller import AgentsController
from app.models.agent_model import ChatRequest

router=APIRouter(prefix="/api/v1",tags=["Chat API"])

@router.post("/inferencing")
def Ingerencing(payload:InferencingRequest)->InferencingResponse:
    return InferencingController.inferencing(payload)

@router.post("/chat")
async def chat(payload: ChatRequest):
    return await AgentsController.chat_inferencing(payload)

@router.get("/chat-history")
def get_chat_history():
    return AgentsController.chat_history()

@router.get("/session-chat-history/{session_id}")
def session_chat_history(session_id):
    return AgentsController.session_chat_history(session_id)