
from typing import TypedDict

from langchain_groq import ChatGroq

from database import SessionLocal, get_db
from services.agentic_rag_service import AgentContext
from services.hybrid_search_service import hybrid_search

from langgraph.graph import StateGraph, START, END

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
# 1. Define state
class MultiAgentState(TypedDict):
    question: str
    skill_results: list
    experience_results: list
    final_answer: str


# 2. Skill agent
def skill_agent(state: MultiAgentState):

    db = SessionLocal()


    results = hybrid_search(
        db=db,
        question="Find employees whose resumes mention Python skills"
    )
    print("Retrieved count:", len(results))

    for item in results:
        print("Retrieved content:", item["chunk"].content)

    documents = [
        item["chunk"].content
        for item in results
    ]
    # print("Documents sent to LLM:", documents)

    prompt = f"""
    You are an employee skill specialist.

    Your ONLY responsibility is to identify employees
    who have Python skills.

    Ignore experience requirements completely.

    Analyze these resumes:

    {documents}

    Return matching employee names and their skills.
    If nobody has Python skills, return no matches.
    Do not invent information.
    """

    response = llm.invoke(prompt)

    

    return {
        "skill_results": response.content
    }


# 3. Experience agent
def experience_agent(state: MultiAgentState):

    db = SessionLocal()


    results = hybrid_search(
        db=db,
        question="Find employees whose resumes mention more than 3 years of experience"
    )
    print("Retrieved count:", len(results))

    for item in results:
        print("Retrieved content:", item["chunk"].content)

    documents = [
        item["chunk"].content
        for item in results
    ]
    # print("Documents sent to LLM:", documents)

    prompt = f"""
    You are an employee experience specialist.

    Your ONLY responsibility is to identify employees
    with more than 3 years of experience.

    Ignore skill requirements completely.

    Analyze these resumes:

    {documents}

    Return matching employee names and years of experience.
    If nobody meets the experience requirement, return no matches.
    Do not invent information.
    """

    response = llm.invoke(prompt)

    return {
        "experience_results": response.content
    }


# 4. Coordinator
def coordinator_agent(state: MultiAgentState):

    print("Coordinator: Assigning tasks to Skill and Experience agents")

    return {}


# 5. Aggregator
def result_aggregator(state: MultiAgentState):
    prompt = f"""
    You are an employee result aggregator.

    Find employees who appear in BOTH agent results.

    Skill Agent Results:
    {state['skill_results']}

    Experience Agent Results:
    {state['experience_results']}

    Return only employees who satisfy both conditions.

    Do not invent employee details.
    If no common employees exist, clearly state that no matching employees were found.
    """

    response = llm.invoke(prompt)

    return {
        "final_answer": response.content
    }

# 6. Create graph
graph = StateGraph(MultiAgentState)


# 7. Register nodes
graph.add_node("coordinator", coordinator_agent)
graph.add_node("skill_agent", skill_agent)
graph.add_node("experience_agent", experience_agent)
graph.add_node("aggregator", result_aggregator)


# 8. Starting point
graph.add_edge(START, "coordinator")


# 9. Parallel execution
graph.add_edge("coordinator", "skill_agent")
graph.add_edge("coordinator", "experience_agent")


# 10. Wait for both agents
graph.add_edge("skill_agent", "aggregator")
graph.add_edge("experience_agent", "aggregator")


# 11. End
graph.add_edge("aggregator", END)


# 12. Compile graph
multi_agent_rag = graph.compile()


# 13. Execute graph
if __name__ == "__main__":

    result = multi_agent_rag.invoke(
        {
            "question": "Find Python developers with more than 3 years of experience",
            "skill_results": "",
            "experience_results": "",
            "final_answer": ""
        }
    )

    print("\nFinal Answer:")
    print(result["final_answer"])

