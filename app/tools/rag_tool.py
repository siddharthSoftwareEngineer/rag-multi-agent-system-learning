from langchain.tools import tool
from app.controller.Inferencing_controller import InferencingController
from app.models.inferencing_model import InferencingRequest

@tool
def rag_tool(query):
    """Search information from vector database (RAG system)."""
    payload = InferencingRequest(query=query,prompt_type="zero_shot",score=False)
    response = InferencingController.inferencing(payload)
    return response.message