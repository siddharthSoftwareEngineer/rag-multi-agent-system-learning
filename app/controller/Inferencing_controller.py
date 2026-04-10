from app.models.inferencing_model import InferencingRequest
from fastapi import HTTPException, status
from app.constants.error_message import ErrorMessages
from app.utils.helper import get_vector_store, model_instance
from langchain_core.prompts import PromptTemplate
from app.utils.factory import PROMPT_REGISTRY
from app.config.settings import settings

from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

from datasets import Dataset
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from app.models.inferencing_model import InferencingResponse
from app.utils.langfuse import langfuse_handler

class InferencingController:

    @staticmethod
    def inferencing(payload: InferencingRequest):
        try:
            prompt_template = PROMPT_REGISTRY.get(payload.prompt_type)

            vector_store = get_vector_store()
            results = vector_store.similarity_search(query=payload.query,k=5)
            
            context_text = "\n\n".join([
                f"[Source: {doc.metadata.get('source')} | Page: {doc.metadata.get('page')}]\n{doc.page_content}"
                for doc in results
            ])

            prompt = PromptTemplate.from_template(prompt_template)
            model = model_instance()

            chain = prompt | model
            output = chain.invoke({"query": payload.query,"context": context_text},config={
                "callbacks": [langfuse_handler]
            })

            if payload.score:
                score=InferencingController.evaluate_result(results,payload,output.content)
            else :
                score = {
                    "faithfulness": None,
                    "answer_relevancy": None,
                    "context_precision": None
                }
                
            serialized_results = [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }
                for doc in results
            ]
            return InferencingResponse(message=output.content, context=serialized_results, evaluation=score )

        except Exception as e:
            print(f"{e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=ErrorMessages.SOMETHING_WENT_WRONG )
    
    @classmethod
    def evaluate_result(self,results,payload,content):
        try:
            contexts = [doc.page_content for doc in results]
            print(contexts)
            ragas_data = {
                "question": [payload.query],
                "answer": [content],
                "contexts": [contexts],
                "ground_truth": [payload.query]
            }
            print(f"{ragas_data}")
            dataset = Dataset.from_dict(ragas_data)
            print(f"print dataset {dataset}")
            
            ragas_llm = LangchainLLMWrapper(ChatOpenAI( model=settings.MODEL, api_key=settings.OPEN_API_KEY ) )
            ragas_embeddings = LangchainEmbeddingsWrapper(OpenAIEmbeddings(model=settings.EMBEDDING_MODEL,api_key=settings.OPEN_API_KEY))
            
            score = evaluate(
                dataset,
                metrics=[faithfulness,answer_relevancy,context_precision],
                llm=ragas_llm,
                embeddings=ragas_embeddings
            )
            print(f"Score : {score}")
        except Exception as eval_error:
            print(f"RAGAS Error: {eval_error}")

            score = {
                "faithfulness": None,
                "answer_relevancy": None,
                "context_precision": None
            }
        
        return score