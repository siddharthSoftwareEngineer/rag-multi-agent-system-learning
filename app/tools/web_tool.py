from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchResults

search = DuckDuckGoSearchResults(output_format="list")

@tool
def web_tool(query: str):
    """Search real-time information from the web."""
    try:
        results = search.run(query)

        if not results:
            return "No results found"

        return results

    except Exception as e:
        return f"Web search error: {str(e)}"