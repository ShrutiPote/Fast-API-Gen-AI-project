from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional
from typing import List

class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    age: int
    department: str


class DepartmentResponse(BaseModel):
    id: int
    department_name: str

    model_config = ConfigDict(from_attributes=True)


class EmployeeResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int
    department: DepartmentResponse | None

    model_config = ConfigDict(from_attributes=True)
class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    department: Optional[str] = None



class EmployeeDepartmentResponse(BaseModel):
    employee_name: str
    department_name: str

class EmployeeMatch(BaseModel):
    name: str
    skills: List[str]
    experience: int


class EmployeeMatchResponse(BaseModel):
    employees: List[EmployeeMatch]
    total_count: int