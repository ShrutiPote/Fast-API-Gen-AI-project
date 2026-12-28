import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def search_resumes(question: str, top_k: int = 5):

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "services.mcp_service"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                "search_employee_resumes",
                {
                    "question": question,
                    "top_k": top_k
                }
            )

            return [item.text for item in result.content]