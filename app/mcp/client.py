from mcp.client.session import ClientSession
from mcp.client.sse import sse_client
from langchain.tools import tool
from pydantic import create_model
import traceback
from app.constants.constants import MCP_URL


async def call_mcp_tool(tool_name: str, args: dict):
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize() 
            result = await session.call_tool(tool_name,args )
            return result

async def list_mcp_tools():
    try:
        async with sse_client(MCP_URL) as (read, write):
            async with ClientSession(read, write) as session:

                await session.initialize()

                response = await session.list_tools()
                print("RAW TOOLS:", response)

                return response.tools 

    except Exception:
        traceback.print_exc()
        return []

def create_schema(schema_dict):
    fields = {}

    for key, value in schema_dict.get("properties", {}).items():
        fields[key] = (str, ...) 

    return create_model("DynamicSchema", **fields)

def create_mcp_tool(tool_data):
    tool_name = tool_data.name
    description = tool_data.description or ""
    schema_model = create_schema(tool_data.input_schema)

    @tool
    async def mcp_tool_wrapper(**kwargs):
        """Execute MCP tool with correct parameters"""
        return await call_mcp_tool(tool_name, kwargs)
    
    mcp_tool_wrapper.name = tool_name
    mcp_tool_wrapper.description = description
    mcp_tool_wrapper.args_schema = schema_model

    return mcp_tool_wrapper

_cached_tools = None

async def get_cached_tools():
    global _cached_tools

    if _cached_tools is None:
        tools_data = await list_mcp_tools()
        _cached_tools = [create_mcp_tool(t) for t in tools_data]

    return _cached_tools