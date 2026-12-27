
import asyncio
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


async def main():

    # 1. Initialize Groq LLM
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        reasoning_format="parsed",
        max_retries=2,
    )

    # 2. Connect to MCP server
    client = MultiServerMCPClient(
        {
            "employee": {
                "transport": "stdio",
                "command": "python",
                "args": ["-m", "services.mcp_service"],
            }
        }
    )

    # 3. Discover MCP tools
    tools = await client.get_tools()

    print("Available tools:", [tool.name for tool in tools])

    # 4. Create LLM agent with MCP tools
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are an employee information assistant.

        Available tools:
        1. get_employee_by_id: Use when the user asks about one employee
        and provides an employee ID.
        2. get_all_employees: Use when the user asks to see all employees.

        Choose the appropriate tool based on the user's request.
        Do not assume an employee ID if the user asks for all employees.
        """)

    # 5. Ask a natural language question
    response = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Show me all employees."
                }
            ]
        }
    )

    print("\nFinal Answer:")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
