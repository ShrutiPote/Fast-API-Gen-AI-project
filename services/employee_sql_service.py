
from sqlalchemy.orm import Session
from sqlalchemy import select

from common_models.models import Department, Employee



def retrieve_employees(
    db: Session,
    department_name: str | None = None,
    min_age: int | None = None,
    max_age: int | None = None
):
    query = select(Employee).join(
        Department,
        isouter=True
    )

    if department_name:
        query = query.where(
            Department.department_name.ilike(
                f"%{department_name}%"
            )
        )

    if min_age is not None:
        query = query.where(Employee.age >= min_age)

    if max_age is not None:
        query = query.where(Employee.age <= max_age)

    return db.scalars(query).all()
