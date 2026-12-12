from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from common_models.models import Department

router  = APIRouter(
    prefix="/department",
    tags=["Daprtment"]
)

@router.get("/")

def get_dep(db : Session = Depends(get_db)):
    dept = select(Department)
    print("deprt",dept)

    result = db.execute(dept).scalars().all()
    print("result",result)

    return result

@router.get("/{department_id}")
def get_department_by_id(
    department_id: int,
    db: Session = Depends(get_db)
):
    statement = select(Department).where(
        Department.id == department_id
    )

    department = db.execute(statement).scalar_one_or_none()

    if department is None:
        raise HTTPException(status_code=404, detail="Department not found")

    return department
