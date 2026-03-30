from fastapi import APIRouter
from app.models.inferencing_model import InferencingRequest,InferencingResponse
from app.controller.Inferencing_controller import InferencingController

router=APIRouter(prefix="/api/v1",tags=["Chat API"])

@router.post("/inferencing")
def Ingerencing(payload:InferencingRequest)->InferencingResponse:
    return InferencingController.inferencing(payload)