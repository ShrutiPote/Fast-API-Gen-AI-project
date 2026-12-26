
from mcp.server.fastmcp import FastMCP

from database import get_db
from common_models.models import Employee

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


if __name__ == "__main__":
    mcp.run(transport="stdio")
