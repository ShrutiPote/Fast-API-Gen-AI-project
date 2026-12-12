
import shutil
from sqlite3 import IntegrityError
from ollama import embeddings
from sqlalchemy import select

from fastapi import BackgroundTasks, FastAPI, Depends, File, HTTPException, Response, UploadFile,status
from sqlalchemy.orm import Session

from database import get_db
from common_models.models import Department, Employee
from schemas import EmployeeCreate, EmployeeDepartmentResponse, EmployeeResponse, EmployeeUpdate

from routers import employee,department,ai_routers
from pathlib import Path


app = FastAPI()

app.include_router(employee.router)
app.include_router(department.router)
app.include_router(ai_routers.router)

def send_welcome_email(email: str):
    print(f"Sending welcome email to {email}")

@app.post("/employees", response_model=EmployeeResponse)
def create_employee(
    employee: EmployeeCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):

    existing_employee = db.query(Employee).filter(
        Employee.email == employee.email
    ).first()

    if existing_employee:
        raise HTTPException(
            status_code=409,
            detail="Employee email already exists"
        )

    department = db.query(Department).filter(
        Department.department_name == employee.department
    ).first()

    if not department:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    new_employee = Employee(
        name=employee.name,
        email=employee.email,
        age=employee.age,
        department=department
    )

    try:
        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)

    except IntegrityError as e:
        db.rollback()
        print("Database error:", str(e.orig))

        raise HTTPException(
            status_code=409,
            detail="Database integrity error"
        )

    background_tasks.add_task(
        send_welcome_email,
        new_employee.email
    )

    return new_employee


@app.get("/employees/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):

    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee

@app.get("/employees", response_model=list[EmployeeResponse])
def get_all_employees(db: Session = Depends(get_db)):

    statement = select(Employee)

    employees = db.execute(statement).scalars().all()

    return employees

@app.put("/employee/{employee_id}",response_model=EmployeeResponse)
def update_emp(employee_id : int , updated_data : EmployeeCreate ,db: Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee.name = updated_data.name
    employee.email = updated_data.email
    employee.age = updated_data.age
    employee.department = updated_data.department

    db.commit()
    db.refresh(employee)
    return employee

@app.delete("/employee/{employee_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_emp(employee_id : int,db:Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()

    if not employee:
        raise HTTPException(status_code=404,detail="Employee Not found")

    db.delete(employee)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.patch("/employees/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    updated_data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee Not Found")

    update_data = updated_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(employee, key, value)

    db.commit()
    db.refresh(employee)

    return employee


@app.get("/employee/department/{department}",response_model=list[EmployeeResponse])
def get_all_dep_emp(depat : str,db: Session = Depends(get_db)):
    depart = select(Employee).where(Employee.department == depat)

    all_emp = db.execute(depart).scalars().all()

    return all_emp

@app.get("/employee/sort-by-age",response_model=list[EmployeeResponse])
def get_emp_age(db: Session = Depends(get_db)):
    employee = select(Employee).order_by(Employee.age.desc())

    emp = db.execute(employee).scalars().all()

    return emp

@app.get("/emp", response_model=list[EmployeeResponse])
def get_employees(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    offset = (page - 1) * limit

    employee = select(Employee).limit(limit).offset(offset)

    emp = db.execute(employee).scalars().all()

    return emp

@app.get(
    "/employees-with-department",
    response_model=list[EmployeeDepartmentResponse]
)
def get_employees_with_department(db: Session = Depends(get_db)):

    stmt = (
        select(
            Employee.name.label("employee_name"),
            Department.department_name
        )
        .join(
            Department,
            Employee.department_id == Department.id
        )
    )

    result = db.execute(stmt).all()

    return [
        {
            "employee_name": row.employee_name,
            "department_name": row.department_name
        }
        for row in result
    ]
@app.post("/send-email")
def send_email(email:str, background_tasks: BackgroundTasks):

    background_tasks.add_task(
           send_welcome_email,email
       )

    return {"message": "Email scheduled successfully"}

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/upload-resume")
def upload_resume(file: UploadFile = File(...)):

    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Save uploaded file
    file_path = UPLOAD_DIR / Path(file.filename).name

    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Resume uploaded successfully",
        "filename": file.filename
    }



from doc_services.doc_services import load_document, split_into_chunks

# Load employee resume
file_path = "documents/employee_resume.txt"

content = load_document(file_path)

# Print extracted content
print("Extracted Resume Content:")
print("-------------------------")
print(content)

text = "Python Django FastAPI PostgreSQL Kafka Redis Celery Docker"

chunks = split_into_chunks(
    text,
    chunk_size=4,
    overlap=2
)

print("chunks",chunks)

