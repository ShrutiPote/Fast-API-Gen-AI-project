import asyncio

from services.multi_query_service import generate_multiple_queries


async def main():
    question = "Who has experience with Python backend development?"

    queries = await generate_multiple_queries(question)

    print("Generated Queries:",queries)

    for index, query in enumerate(queries, start=1):
        print(f"{index}. {query}")


if __name__ == "__main__":
    asyncio.run(main())