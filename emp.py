from fastapi import FastAPI, status,HTTPException
from pydantic import BaseModel

app = FastAPI()

class Employee(BaseModel):
    id: int
    name: str
    email: str
    age: int
    department: str

employees = {}

@app.get("/employee/{employee_id}",response_model=Employee)
def get_employee_by_id(employee_id: int):
    if employee_id in employees:
        return employees[employee_id]
    else:
        raise HTTPException(status_code=404, detail="Employee not found")

@app.post("/employee", status_code=status.HTTP_201_CREATED, response_model=Employee)
def create_employee(employee: Employee):
    if employee.id in employees:
        raise HTTPException(status_code=400, detail="Employee with this ID already exists")
    employees[employee.id] = employee
    return employee


@app.delete("/employee/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int):
    if employee_id in employees:
        del employees[employee_id]
    else:
        raise HTTPException(status_code=404, detail="Employee not found")


#Dependency injection for getting employee by ID
from fastapi import Depends
def get_current_emp():
    return {"user": "John Doe", "role": "admin"}


@app.get("/dashboard")
def details(current_emp:dict = Depends(get_current_emp)):
    return {"message": "Welcome to dashboard","user":current_emp}