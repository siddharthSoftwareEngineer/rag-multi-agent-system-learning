from app.tools.rag_tool import rag_tool
from app.tools.web_tool import web_tool
from app.tools.calculator_tool import calculator
from app.tools.currency_tool import currency_tool
from app.utils.helper import get_llm_utils
from langchain.agents import initialize_agent, AgentType

tools = [rag_tool, web_tool, calculator, currency_tool]

llm = get_llm_utils()

agent = initialize_agent(tools,llm,agent=AgentType.OPENAI_FUNCTIONS,verbose=True)