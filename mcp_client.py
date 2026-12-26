
import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command="python",
        args=["-m", "services.mcp_service"],
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize MCP connection
            await session.initialize()

            # Discover available tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(tool.name, "-", tool.description)

            # Execute MCP tool
            result = await session.call_tool(
                "get_employee_by_id",
                {"employee_id": 1}
            )

            print("\nTool Response:")
            print(result.content)


if __name__ == "__main__":
    asyncio.run(main())
