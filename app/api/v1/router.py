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
def chat(payload: ChatRequest):
    return AgentsController.chat_inferencing(payload)