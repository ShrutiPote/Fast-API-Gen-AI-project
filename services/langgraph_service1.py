#Hardcoded LLM response means using rule based classifiction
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

def programming_node(state: MyState):
    response = llm.invoke([
        (
            "system",
            "You are a Python and backend development assistant. "
            "Explain programming concepts clearly with practical examples."
        ),
        ("human", state["question"])
    ])

    return {"result": response.content}


def general_node(state: MyState):
    response = llm.invoke([
        (
            "system",
            "You are a helpful AI assistant. "
            "Answer general questions clearly and concisely."
        ),
        ("human", state["question"])
    ])

    return {"result": response.content}


def route_question(state: MyState):
    if state["category"] == "programming":
        return "programming"

    return "general"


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

graph = StateGraph(MyState)

graph.add_node("classify", classify_with_llm)
graph.add_node("programming", programming_node)
graph.add_node("general", general_node)

graph.add_edge(START,"classify")

graph.add_conditional_edges(
    "classify",
    route_question,
    {
        "programming": "programming",
        "general": "general"
    }
)

graph.add_edge("programming", END)
graph.add_edge("general", END)

app = graph.compile()

#Excute
response = app.invoke({
    "question": "What is Python Decorators?",
    "category": "",
    "result": ""
})

print(response)



# sequential multi-node workflow


from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class EmployeeState(TypedDict):
    question: str
    employees: list
    average_experience: float
    employee_count: int
    employee_names: list
    result: str


# Node 1: Search employees
def search_employees(state: EmployeeState):
    # Mock data for now; later connect your PostgreSQL database
    employees = [
        {"name": "Rahul", "skills": ["Python", "Django"], "experience": 2},
        {"name": "Shruti", "skills": ["Python", "Django"], "experience": 4},
        {"name": "Priya", "skills": ["Java", ".NET"], "experience": 5},
    ]

    django_employees = [
        emp for emp in employees
        if "Django" in emp["skills"]
    ]

    return {"employees": django_employees}


# Node 2: Calculate average experience
def calculate_average(state: EmployeeState):
    employees = state["employees"]

    if not employees:
        return {"average_experience": 0.0}

    average = sum(
        emp["experience"] for emp in employees
    ) / len(employees)

    return {"average_experience": average}

def count_employees(state: EmployeeState):
    return {"employee_count": len(state["employees"])}


def get_employee_names(state: EmployeeState):
    names = [emp["name"] for emp in state["employees"]]
    return {"employee_names": names}

# Node 3: Generate response
# def generate_response(state: EmployeeState):
#     employees = state["employees"]

#     if not employees:
#         result = "No employees with Django skills found."
#     else:
#         names = [emp["name"] for emp in employees]
#         result = (
#             f"Employees with Django skills: {names}. "
#             f"Average experience: {state['average_experience']} years."
#         )

#     return {"result": result}

def generate_response(state: EmployeeState):
    result = (
        f"Employees: {state['employee_names']}\n"
        f"Total employees: {state['employee_count']}\n"
        f"Average experience: {state['average_experience']} years"
    )

    return {"result": result}


#Normal excution
# graph.add_node("search", search_employees)
# graph.add_node("calculate", calculate_average)
# graph.add_node("response", generate_response)

# graph.add_edge(START, "search")
# graph.add_edge("search", "calculate")
# graph.add_edge("calculate", "response")
# graph.add_edge("response", END)

#Parallel excution
graph = StateGraph(EmployeeState)

graph.add_node("search", search_employees)
graph.add_node("average", calculate_average)
graph.add_node("count", count_employees)
graph.add_node("names", get_employee_names)
graph.add_node("response", generate_response)

graph.add_edge(START, "search")

# Parallel branches
graph.add_edge("search", "average")
graph.add_edge("search", "count")
graph.add_edge("search", "names")

# Join all branches
graph.add_edge(
    ["average", "count", "names"],
    "response"
)

graph.add_edge("response", END)


app = graph.compile()


response = app.invoke({
    "question": "Find Django employees and calculate total number of employee.",
    "employees": [],
    "average_experience": 0.0,
    "employee_count": 0,
    "employee_names": [],
    "result": ""
})

print("FINAL RESULT:")
print(response["result"])

print("\nEMPLOYEE NAMES:", response["employee_names"])
print("EMPLOYEE COUNT:", response["employee_count"])
print("AVERAGE EXPERIENCE:", response["average_experience"])


#Using reducer

from typing import TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, START, END


# 1. Define state with a reducer
class EmployeeState1(TypedDict):
    reports: Annotated[list, operator.add]


# 2. First parallel node
def django_report(state: EmployeeState1):
    return {
        "reports": ["Django employees found"]
    }


# 3. Second parallel node
def python_report(state: EmployeeState1):
    return {
        "reports": ["Python employees found"]
    }


# 4. Create graph
graph = StateGraph(EmployeeState1)

graph.add_node("django_report", django_report)
graph.add_node("python_report", python_report)

# Both nodes execute from START
graph.add_edge(START, "django_report")
graph.add_edge(START, "python_report")

# Wait for both branches before ending
graph.add_edge(["django_report", "python_report"], END)

app = graph.compile()


# 5. Execute graph
# response = app.invoke({
#     "reports": []
# })


#with streaming 
# for chunk in app.stream(
#     {
#         "reports": []
#     },
#     stream_mode="updates"
# ):
#     print(chunk)

for chunk in app.stream(
    {"reports": []},
    stream_mode="values"
):
    print(chunk)

print(response)


