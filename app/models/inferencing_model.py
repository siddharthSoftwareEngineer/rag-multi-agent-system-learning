from pydantic import BaseModel

class InferencingRequest(BaseModel):
    query:str

class InferencingResponse(BaseModel):
    message:str
    context:list