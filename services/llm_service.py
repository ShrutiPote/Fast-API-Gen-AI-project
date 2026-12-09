
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

print("API key exists:", bool(os.getenv("OPENAI_API_KEY")))

import openai

# async def generate_response(prompt: str):
#     system_prompt = """
#     You are a helpful Python backend assistant.

#     Rules:
#     1. Explain concepts in simple language.
#     2. Provide practical Python examples.
#     3. Keep answers structured and concise.
#     """
#     try:
#         response = await client.responses.create(
#             model="gpt-5.5",
#             # instructions="You are a helpful AI assistant.",
#             instructions=system_prompt,
#             input=prompt
#         )

#         return response.output_text

#     except openai.APIStatusError as e:
#         print("STATUS:", e.status_code)
#         print("ERROR:", str(e))
#         print("BODY:", e.response.text)
#         print("REQUEST ID:", e.request_id)

#     except Exception as e:
#         print("ERROR TYPE:", type(e).__name__)
#         print("ERROR:", str(e))


import ollama

client = ollama.AsyncClient()

CHAT_MODEL = "llama3.2:latest"


async def generate_response(
    prompt: str,
    system_prompt: str = "You are a helpful AI assistant."
):
    try:
        response = await client.chat(
            model=CHAT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content

    except Exception as e:
        print(f"Error generating response: {e}")
        raise

from pydantic import BaseModel
from typing import List


class EmployeeMatch(BaseModel):
    name: str
    skills: List[str]
    experience: int


class EmployeeMatchResponse(BaseModel):
    employees: List[EmployeeMatch]
    total_count: int


async def generate_employee_response(prompt: str):

    response = await client.responses.parse(
        model="gpt-5.5",
        instructions="""
        You are an employee skill-matching assistant.
        Return employee information in the requested structure.
        Do not invent employee records.
        If no employee information is provided, return an empty list.
        """,
        input=prompt,
        text_format=EmployeeMatchResponse
    )

    return response.output_parsed
