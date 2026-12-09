import json
from urllib import response
import re

from services.llm_service import generate_response


async def generate_multiple_queries(question: str):

    system_prompt = """
    You are a search query generation assistant.

    Generate 3 alternative search queries based on the user's question.

    Rules:
    1. Preserve the original meaning.
    2. Use different wording and related technical terms.
    3. Do not answer the question.
    4. Return valid JSON only.

    Output format:
    {
        "queries": [
            "query 1",
            "query 2",
            "query 3"
        ]
    }
    """

    response = await generate_response(
        prompt=question,
        system_prompt=system_prompt
    )

    try:
        # Remove Markdown code fences
        cleaned_response = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response.strip(),
            flags=re.IGNORECASE
        )

        data = json.loads(cleaned_response)

        queries = data.get("queries", [])

        if not isinstance(queries, list):
            raise ValueError("Queries must be a list")

        return [
            query.strip()
            for query in queries
            if isinstance(query, str) and query.strip()
        ][:3]

    except (json.JSONDecodeError, ValueError) as e:
        print("Parsing error:", e)
        print("LLM response:", repr(response))
        return []