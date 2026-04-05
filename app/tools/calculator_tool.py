from langchain.tools import tool

@tool
def calculator(expression) :
    """Solve math expressions"""
    try:
        return str(eval(expression))
    except Exception:
        return "Invalid math expression"