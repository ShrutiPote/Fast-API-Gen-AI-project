from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class EmployeeState(TypedDict):
    skill: str
    employees: list

# Multiple subgraphs in one parent graph
class SearchState(TypedDict):
    skill: str
    employees: list

class AnalyticsState(TypedDict):
    employees: list
    employee_count: int
    average_experience: float

class ParentState(TypedDict):
    skill: str
    employees: list
    employee_count: int
    average_experience: float
    result: str

def search_employees(state: EmployeeState):
    employees = [
        {"name": "Rahul", "skills": ["Python", "Django"], "experience": 2},
        {"name": "Shruti", "skills": ["Python", "Django"], "experience": 4},
        {"name": "Priya", "skills": ["Java", ".NET"], "experience": 5},
    ]

    filtered = [
        emp for emp in employees
        if state["skill"] in emp["skills"]
    ]

    return {"employees": filtered}


# Build child graph
child_graph = StateGraph(EmployeeState)

child_graph.add_node("search", search_employees)
child_graph.add_edge(START, "search")
child_graph.add_edge("search", END)

employee_search = child_graph.compile()

#Multiple subgraph- create analyze subgraph
def analyze_employees(state: AnalyticsState):
    employees = state["employees"]

    count = len(employees)

    average = (
        sum(emp["experience"] for emp in employees) / count
        if count else 0.0
    )

    return {
        "employee_count": count,
        "average_experience": average
    }


analytics_graph = StateGraph(AnalyticsState)
analytics_graph.add_node("analyze", analyze_employees)
analytics_graph.add_edge(START, "analyze")
analytics_graph.add_edge("analyze", END)

analytics = analytics_graph.compile()

class ParentState(TypedDict):
    skill: str
    employees: list
    employee_count: int
    average_experience: float
    result: str


def generate_response(state: ParentState):
    names = [emp["name"] for emp in state["employees"]]

    return {
        "result": f"Employees with {state['skill']} skills: {names}"
    }

#simple single subgraph
# parent_graph = StateGraph(ParentState)

# # Add compiled child graph as a node
# parent_graph.add_node("employee_search", employee_search)

# parent_graph.add_node("response", generate_response)

# parent_graph.add_edge(START, "employee_search")
# parent_graph.add_edge("employee_search", "response")
# parent_graph.add_edge("response", END)


#multiple subgraph connect

def generate_response(state: ParentState):
    names = [emp["name"] for emp in state["employees"]]

    return {
        "result": (
            f"Employees: {names}\n"
            f"Total employees: {state['employee_count']}\n"
            f"Average experience: {state['average_experience']} years"
        )
    }


parent_graph = StateGraph(ParentState)

parent_graph.add_node("employee_search", employee_search)
parent_graph.add_node("analytics", analytics)
parent_graph.add_node("response", generate_response)

parent_graph.add_edge(START, "employee_search")
parent_graph.add_edge("employee_search", "analytics")
parent_graph.add_edge("analytics", "response")
parent_graph.add_edge("response", END)

app = parent_graph.compile()
# response = app.invoke({
#     "skill": "Django",
#     "employees": [],
#     "result": ""
# })

response = app.invoke({
    "skill": "Django",
    "employees": [],
    "employee_count": 0,
    "average_experience": 0.0,
    "result": ""
})

print(response["result"])