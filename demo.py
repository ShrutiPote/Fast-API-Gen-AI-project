from fastapi import FastAPI,status
from pydantic import BaseModel

app = FastAPI()

@app.get("/")


def home():
    return {
        "message": "Welcome to the FastAPI application!",
        "status": "success"
    }

@app.get("/employee")

def get_employee():
    return[ {
        "id": 1,
        "name": "Shruti Pote",
        "position": "Software Engineer",
    },
     {
        "id": 2,
        "name": "John Doe",
        "position": "Data Scientist",
     } ]

@app.get("/company")

def get_company():
    return {
        "name": "Tech Solutions Inc.",
        "location": "San Francisco, CA",
        "industry": "Information Technology"
    }


@app.get("/employee/{employee_id}")
def get_employee_by_id(employee_id: int):
    employees = [
        {
            "id": 1,
            "name": "Shruti Pote",
            "position": "Software Engineer",
        },
        {
            "id": 2,
            "name": "John Doe",
            "position": "Data Scientist",
        }
    ]
    for employee in employees:
        if employee["id"] == employee_id:
            return employee
    return {"error": "Employee not found"}

# @app.post("/employee")
# def create_employee(employee: dict):
#     # In a real application, you would save the employee to a database
#     return {
#         "message": "Employee created successfully",
#         "employee": employee
#     }

class Employee(BaseModel):
    name: str
    email: str
    age: int
    department: str
    salary: float

@app.post("/employees")
def create_employee(employee: Employee):
    # In a real application, you would save the employee to a database

    employee_data = {
        "name": employee.name,
        "email": employee.email,
        "age": employee.age,
        "department": employee.department,
        "salary": employee.salary
    }
    return {
        "message": "Employee created successfully",
        "employee": employee
    }


@app.post("/employees1", status_code=status.HTTP_201_CREATED)
def create_employee(employee: Employee):
    return {
        "message": "Employee created successfully",
        "employee": employee
    }