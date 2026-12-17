from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv
from langchain_groq import ChatGroq

#Hardcoded LLM response means using rule based classifiction
load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    reasoning_format="parsed",
    max_retries=2
)

class MyState(TypedDict):
    question: str
    category: str
    result: str


def classify_question(state: MyState):
    question = state["question"].lower()

    if "calculate" in question or "percentage" in question:
        return {"category": "calculation"}

    return {"category": "general"}


def process_question(state: MyState):
    if state["category"] == "calculation":
        return {"result": "This is a calculation question."}

    return {"result": "This is a general question."}

def route_question(state: MyState):
    if state["category"] == "calculation":
        return "calculate"
    elif state["category"] == "programming":
            return "programming"

    return "general"    

def calculate_node(state: MyState):
    return {"result": "Calculation workflow selected."}

def programming_node(state: MyState):
    return {"result": "Programming question identified."}


def general_node(state: MyState):
    return {"result": "General workflow selected."}



#Create the LLM classification node

def classify_with_llm(state: MyState):
    question = state["question"]

    response = llm.invoke([
        (
            "system",
            """Classify the question into exactly one category:
            calculation, programming, or general.

            Programming includes Python, Django, FastAPI,
            coding, debugging and software development.

            Calculation includes mathematical operations.

            General includes other topics.

            Return only the category name."""
        ),
        ("human", question)
    ])

    category = response.content.strip().lower()

    return {"category": category}


#Here, Groq reads the question and returns its category. LangGraph stores that category in the state.




#Connect nodes
graph = StateGraph(MyState)

graph.add_node("classify", classify_with_llm)
graph.add_node("calculate", calculate_node)
graph.add_node("programming", programming_node)
graph.add_node("general", general_node)

graph.add_edge(START, "classify")

graph.add_conditional_edges(
    "classify",
    route_question,
    {
        "calculate": "calculate",
        "programming": "programming",
        "general": "general"
    }
)
graph.add_edge("calculate", END)
graph.add_edge("programming", END)
graph.add_edge("general", END)

app = graph.compile()

#Excute
response = app.invoke({
    "question": "What is Generative AI?",
    "category": "",
    "result": ""
})

print(response)