
import asyncio
from typing import TypedDict, Literal
from dataclasses import dataclass

from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END

from langchain_groq import ChatGroq
from services.mcp_agent_service import create_employee_agent
from services.hybrid_search_service import hybrid_search
from services.employee_sql_service import retrieve_employees
from services.mcp_retrieval_client import search_resumes
from database import get_db


# ==========================================
# 1. Initialize Groq LLM
# ==========================================

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    max_retries=2
)


# ==========================================
# 2. Define Agent State
# ==========================================

class AgenticRAGState(TypedDict):
    question: str
    source: Literal["sql", "vector", "both"]
    reason: str

    sql_results: list
    vector_results: list

    relevant: bool
    grading_reason: str

    answer: str

    rewritten_question: str
    retry_count: int


# ==========================================
# 3. Runtime Database Context
# ==========================================

@dataclass
class AgentContext:
    db: Session


# ==========================================
# 4. Structured Output Models
# ==========================================

class RetrievalGrade(BaseModel):
    relevant: bool = Field(
        description="Whether retrieved context is sufficient to answer the query"
    )

    reason: str = Field(
        description="Explain why retrieved information is or isn't sufficient"
    )


class RewrittenQuery(BaseModel):
    rewritten_query: str = Field(
        description="Improved search query preserving the original intent"
    )


grader_llm = llm.with_structured_output(RetrievalGrade)

# rewrite_llm = llm.with_structured_output(RewrittenQuery)
rewrite_llm = llm


# ==========================================
# 5. Helper Function
# ==========================================

def extract_text(item):

    if isinstance(item, dict):

        if "content" in item:
            return str(item["content"])

        chunk = item.get("chunk")

        if chunk is not None:
            return extract_text(chunk)

        return str(item)

    if isinstance(item, str):
        return item

    content = (
        getattr(item, "page_content", None)
        or getattr(item, "content", None)
    )

    if content is not None:
        return str(content)

    return str(item)


# ==========================================
# 6. Routing Node
# ==========================================



# ==========================================
# 7. SQL Retrieval Node
# ==========================================

def sql_node(state: AgenticRAGState, runtime):

    db = runtime.context.db

    employees = retrieve_employees(db=db)

    return {
        "sql_results": employees
    }


# ==========================================
# 8. Vector Retrieval Node
# ==========================================

async def vector_node(state: AgenticRAGState):

    question = (
        state.get("rewritten_question")
        or state["question"]
    )

    results = await search_resumes(
        question=question,
        top_k=5
    )

    return {
        "vector_results": results
    }


# ==========================================
# 9. Both Retrieval Node
# ==========================================

async def both_node(state: AgenticRAGState, runtime):

    db = runtime.context.db

    employees = retrieve_employees(db=db)

    question = (
        state.get("rewritten_question")
        or state["question"]
    )

    chunks = await search_resumes(
        question=question,
        top_k=5
    )

    return {
        "sql_results": employees,
        "vector_results": chunks
    }


# ==========================================
# 10. Grade Retrieval
# ==========================================

def grade_retrieval(question: str, documents: list[str]):

    context = "\n\n".join(documents)

    prompt = f"""
    You are a retrieval evaluator.

    Evaluate whether the retrieved documents contain
    sufficient relevant information to answer the user's query.

    User query:
    {question}

    Retrieved documents:
    {context}

    Return relevant=True only if the documents provide
    sufficient evidence to answer the query accurately.

    Consider all important conditions in the question.

    Do not assume missing information.
    """

    return grader_llm.invoke(prompt)


# ==========================================
# 11. Grading Node
# ==========================================

def grading_node(state: AgenticRAGState):

    documents = []

    # Extract vector documents
    for item in state["vector_results"]:
        documents.append(extract_text(item))

    # Extract SQL records
    for item in state["sql_results"]:
        documents.append(extract_text(item))

    # Grade against original user question
    result = grade_retrieval(
        question=state["question"],
        documents=documents
    )

    print("\nGrading result:", result.relevant)
    print("Grading reason:", result.reason)

    return {
        "relevant": result.relevant,
        "grading_reason": result.reason
    }


# ==========================================
# 12. Grading Decision
# ==========================================

def grading_decision(state: AgenticRAGState):

    # If relevant, generate answer
    if state["relevant"]:
        return "generate"

    # Stop after two rewrites
    if state["retry_count"] >= 2:
        return "generate"

    # Otherwise rewrite query
    return "rewrite"


# ==========================================
# 13. Rewrite Node
# ==========================================

def rewrite_node(state: AgenticRAGState):

    question = state["question"]

    prompt = f"""
    Rewrite the following question to improve information retrieval.

    Preserve the original meaning.
    Make the query clear and specific.
    Return ONLY the rewritten question.
    Do not provide explanations or answers.

    Original question:
    {question}
    """

    response = rewrite_llm.invoke(prompt)

    rewritten_question = response.content.strip()

    print("\nRewritten Question:", rewritten_question)

    return {
        "rewritten_question": rewritten_question,
        "retry_count": state["retry_count"] + 1
    }


# ==========================================
# 14. Generate Final Answer
# ==========================================

def generate_node(state: AgenticRAGState):

    documents = []

    # Collect vector results
    for item in state["vector_results"]:
        documents.append(extract_text(item))

    # Collect SQL results
    for item in state["sql_results"]:
        documents.append(extract_text(item))

    context = "\n\n".join(documents)

    prompt = f"""
    You are an employee information assistant.

    Answer the user's question using only the retrieved context.

    User question:
    {state['question']}

    Retrieved context:
    {context}

    Retrieval grading reason:
    {state['grading_reason']}

    Instructions:
    1. Do not invent employee information.
    2. Follow all experience and skill requirements.
    3. Include only employees supported by the retrieved context.
    4. If information is insufficient, clearly mention that.
    5. If no matching employees are found, say so.
    6. Present the answer clearly.

    Final answer:
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content
    }

_employee_agent = None


async def get_employee_agent():

    global _employee_agent

    if _employee_agent is None:
        _employee_agent = await create_employee_agent()

    return _employee_agent
#MCP agent
async def mcp_agent_node(state: AgenticRAGState):

    agent = await get_employee_agent()

    question = (
        state.get("rewritten_question")
        or state["question"]
    )

    response = await agent.ainvoke({
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ]
    })

    tool_results = []

    for message in response["messages"]:
        if message.type == "tool":
            tool_results.append({
                "content": message.content,
                "source": message.name
            })

    return {
        "vector_results": tool_results
    }

# ==========================================
# 15. Build LangGraph Workflow
# ==========================================

graph = StateGraph(AgenticRAGState)


# Register nodes
# graph.add_node("sql", sql_node)
# graph.add_node("vector", vector_node)
# graph.add_node("both", both_node)

graph.add_node("mcp_agent", mcp_agent_node)
graph.add_node("grade", grading_node)
graph.add_node("rewrite", rewrite_node)
graph.add_node("generate", generate_node)


# Starting point
graph.add_edge(START, "mcp_agent")


# Route decision
# graph.add_conditional_edges(
#     "route",
#     route_decision,
#     {
#         "sql": "sql",
#         "vector": "vector",
#         "both": "both"
#     }
# )

graph.add_edge("mcp_agent", "grade")
# Retrieval to grading
# graph.add_edge("sql", "grade")
# graph.add_edge("vector", "grade")
# graph.add_edge("both", "grade")


# Rewrite and retrieve again
# graph.add_edge("rewrite", "vector")


# Grading decision
graph.add_conditional_edges(
    "grade",
    grading_decision,
    {
        "generate": "generate",
        "rewrite": "rewrite"
    }
)


# Final node
graph.add_edge("rewrite", "mcp_agent")

graph.add_edge("generate", END)


# Compile graph
agentic_rag = graph.compile()


# ==========================================
# 16. Execute Agentic RAG
# ==========================================

async def main():

    db_generator = get_db()
    db = next(db_generator)

    try:
        result = await agentic_rag.ainvoke(
            {
                "question": "Find employees with Java and Spring Boot experience",

                "source": "vector",
                "reason": "",

                "sql_results": [],
                "vector_results": [],

                "relevant": False,
                "grading_reason": "",

                "answer": "",

                "rewritten_question": "",
                "retry_count": 0
            },
            context=AgentContext(db=db)
        )

        print("\n========== AGENTIC RAG RESULT ==========")

        print("\nSource:", result["source"])
        print("Routing reason:", result["reason"])

        print("\nGrading result:", result["relevant"])
        print("Grading reason:", result["grading_reason"])

        print("\nRewritten query:", result["rewritten_question"])
        print("Retry count:", result["retry_count"])

        print("\nFinal answer:")
        print(result["answer"])

    finally:
        db_generator.close()


if __name__ == "__main__":
    asyncio.run(main())