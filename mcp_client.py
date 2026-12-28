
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

            resources = await session.list_resources()

            print("Available Resources:")

            for resource in resources.resources:
                print(resource.uri, resource.name)

            result = await session.read_resource(
                "company://employee-policy"
            )

            print("\nResource Content:")
            print(result.contents)

            # Discover available tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(tool.name, "-", tool.description)

            # Execute MCP tool
            result = await session.call_tool(
                "search_employee_resumes",
            {
                "question": "Find employees with Python experience",
                "top_k": 5
            }
            )

            print("\nTool Response:")
            print(result.content)


            # Discover available prompts
            prompts = await session.list_prompts()

            print("\nAvailable Prompts:")

            for prompt in prompts.prompts:
                print(prompt.name, "-", prompt.description)


            # Retrieve a prompt
            prompt_result = await session.get_prompt(
                "employee_analysis",
                arguments={"employee_name": "Shruti Pote"}
            )

            print("\nRetrieved Prompt:")

            for message in prompt_result.messages:
                print(message.content)



if __name__ == "__main__":
    asyncio.run(main())
