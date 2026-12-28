import asyncio

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

async def create_employee_agent():

    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        reasoning_format="parsed",
        max_retries=2
    )

    client = MultiServerMCPClient({
        "employee": {
            "transport": "stdio",
            "command": "python",
            "args": ["-m", "services.mcp_service"]
        }
    })

    tools = await client.get_tools()

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are an employee information assistant.

        1. Use get_employee_by_id for employee ID queries.
        2. Use get_all_employees for listing all employees.
        3. Use search_employee_resumes for skills, experience,
           technologies, and resume-related queries.
        4. Never invent employee information.
        5. Answer only using tool results.
        """
    )

    return agent

async def main():

    # Initialize LLM
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0,
        reasoning_format="parsed",
        max_retries=2
    )

    # Connect to MCP server
    client = MultiServerMCPClient({
        "employee": {
            "transport": "stdio",
            "command": "python",
            "args": ["-m", "services.mcp_service"]
        }
    })

    # Discover MCP tools
    tools = await client.get_tools()

    print("Available MCP Tools:")
    for tool in tools:
        print(tool.name)

    # Create agent
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are an employee information assistant.

        Choose the appropriate MCP tool based on the user's question.

        Rules:
        1. Use get_employee_by_id for employee ID queries.
        2. Use get_all_employees for listing all employees.
        3. Use search_employee_resumes for skills, experience,
           technologies, and resume-related queries.
        4. Never invent employee information.
        5. Answer only using tool results.
        """
    )

    # Execute agent
    response = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": "Find employees with experience in Java and Spring Boot."
            }
        ]
    })

    print("\n--- Agent Execution Trace ---")

    for message in response["messages"]:

        # Print AI tool selection
        if message.type == "ai" and message.tool_calls:
            for tool_call in message.tool_calls:
                print("\nLLM Selected Tool:")
                print("Tool Name:", tool_call["name"])
                print("Arguments:", tool_call["args"])

        # Print tool execution result
        elif message.type == "tool":
            print("\nTool Executed:", message.name)
            print("Tool Result:", message.content)

    print("\nFinal Answer:")
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())