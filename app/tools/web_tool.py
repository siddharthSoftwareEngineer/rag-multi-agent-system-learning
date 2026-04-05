from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

search = DuckDuckGoSearchRun()

@tool
def web_tool(query):
    """
    Search real-time information from the web.
    Example: gold price today, latest news, weather
    """
    try:
        result = search.run(query)

        if not result or result.strip() == "":
            return "No results found from web search"

        return result

    except Exception as e:
        return f"Web search error: {str(e)}"