from pydantic import BaseModel
from typing import Literal,Any

class InferencingRequest(BaseModel):
    query: str
    prompt_type: Literal["zero_shot", "few_shot", "rule_based", "constraint", "cot", "strict_rag", "hybrid" ]
    score:bool=False
        
class InferencingResponse(BaseModel):
    message:str
    context:list
    evaluation: Any

