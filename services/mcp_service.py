
from mcp.server.fastmcp import FastMCP

from database import get_db
from common_models.models import Employee
from services.hybrid_search_service import hybrid_search

mcp = FastMCP("employee-server")


@mcp.tool()
def get_employee_by_id(employee_id: int) -> dict:
    """Get employee details from PostgreSQL using employee ID."""

    db_generator = get_db()
    db = next(db_generator)

    try:
        employee = (
            db.query(Employee)
            .filter(Employee.id == employee_id)
            .first()
        )

        if not employee:
            return {"error": "Employee not found"}

        return {
            "id": employee.id,
            "name": employee.name,
            "email": employee.email,
            "age": employee.age,
            "department_id": employee.department_id,
        }

    finally:
        db_generator.close()


@mcp.tool()
def get_all_employees() -> list:
    """Get all employee records from PostgreSQL."""

    db_generator = get_db()
    db = next(db_generator)

    try:
        employees = db.query(Employee).all()

        return [
            {
                "id": employee.id,
                "name": employee.name,
                "email": employee.email,
                "age": employee.age,
                "department_id": employee.department_id,
            }
            for employee in employees
        ]

    finally:
        db_generator.close()


#Capabilities of MCP
@mcp.resource("company://employee-policy")
def employee_policy() -> str:
    """Company employee policy information."""

    return """
    Employee Policy:

    1. Employees must follow company working hours.
    2. Employees must apply for leave through the HR system.
    3. Employee information must remain confidential.
    4. Employees must follow company security guidelines.
    """


@mcp.prompt()
def employee_analysis(employee_name: str) -> str:
    """Generate a prompt to analyze an employee."""

    return f"""
    You are an HR assistant.

    Analyze the employee named {employee_name}.

    Provide:
    1. Employee overview
    2. Skills and experience
    3. Areas for improvement

    Use only the information provided.
    Do not invent employee details.
    """
@mcp.tool()
def search_employee_resumes(question: str, top_k: int = 5) -> list:
    """Search employee resumes using hybrid vector and full-text search."""

    db_generator = get_db()
    db = next(db_generator)

    try:
        results = hybrid_search(
            db=db,
            question=question,
            top_k=top_k
        )

        return [
            {
                "chunk_id": item["chunk"].id,
                "source": item["chunk"].source_name,
                "content": item["chunk"].content,
                "rrf_score": item["rrf_score"]
            }
            for item in results
        ]

    finally:
        db_generator.close()


@mcp.prompt()
def employee_analysis(employee_name: str) -> str:
    """Generate a prompt to analyze an employee."""

    return f"""
    You are an HR assistant.

    Analyze the employee named {employee_name}.

    Provide:
    1. Employee overview
    2. Skills and experience
    3. Areas for improvement

    Use only the information provided.
    Do not invent employee details.
    """

if __name__ == "__main__":
    mcp.run(transport="stdio")
