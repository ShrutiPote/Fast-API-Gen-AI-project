from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session


from database import get_db
from common_models.models import Employee

router = APIRouter(
    prefix= "/employees",
    tags=["Employee"]
)

@router.get("/")
def get_employee(db: Session = Depends(get_db)):
    statement = select(Employee)
    
    employees = db.execute(statement).scalars().all()

    return employees

@router.get("/{employee_id}")
def get_employee_by_id(
    employee_id: int,
    db: Session = Depends(get_db)
):
    statement = select(Employee).where(
        Employee.id == employee_id
    )

    employee = db.execute(statement).scalar_one_or_none()

    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee