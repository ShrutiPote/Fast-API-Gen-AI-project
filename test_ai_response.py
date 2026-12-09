
from services.llm_service import EmployeeMatchResponse

mock_data = {
    "employees": [
        {
            "name": "Rahul",
            "skills": ["Python", "Django"],
            "experience": 3
        },
        {
            "name": "Priya",
            "skills": ["Python", "FastAPI"],
            "experience": 2
        }
    ],
    "total_count": 2
}

result = EmployeeMatchResponse.model_validate(mock_data)

print(result)
print(result.employees[0].name)
print(result.employees[0].skills)
print(result.total_count)
