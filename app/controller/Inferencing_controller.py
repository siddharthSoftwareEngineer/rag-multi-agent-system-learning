from app.models.inferencing_model import InferencingRequest,InferencingResponse
from fastapi import HTTPException,status
from app.constants.error_message import ErrorMessages
from app.utils.helper import get_vector_store,model_instance
from langchain_core.prompts import PromptTemplate
from app.utils.factory import PROMPT_REGISTRY

class InferencingController:
    
    @staticmethod
    def inferencing(payload:InferencingRequest):
        try:
            prompt_template=PROMPT_REGISTRY.get(payload.prompt_type)
            vector_store=get_vector_store()
            results=vector_store.similarity_search(query=payload.query,k=5)

            context_text = "\n\n".join([
                    f"[Source: {doc.metadata.get('source')} | Page: {doc.metadata.get('page')}]\n{doc.page_content}"
                    for doc in results
                ])
            
            prompt=PromptTemplate.from_template(prompt_template)
            model=model_instance()
            
            chain = prompt | model
            
            output = chain.invoke({"query": payload.query,"context": context_text})
            return InferencingResponse(message=output.content,context=results)
        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG)
        