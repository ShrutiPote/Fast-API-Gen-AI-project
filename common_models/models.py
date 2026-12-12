from sqlalchemy import Column, Computed, ForeignKey, Index, String, Integer,Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from pgvector.sqlalchemy import VECTOR

from database import Base
from sqlalchemy.dialects.postgresql import TSVECTOR


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)

    department_id: Mapped[int | None] = mapped_column(
    ForeignKey("departments.id"),
    nullable=True
    )

    department: Mapped["Department | None"] = relationship(
        back_populates="employees"
    )


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    department_name: Mapped[str] = mapped_column(String(100), nullable=False)

    employees: Mapped[list["Employee"]] = relationship(
        back_populates="department"
    )






# Replace this with the actual dimension of your Ollama embedding.
EMBEDDING_DIMENSION = 768


class DocumentChunk(Base):
    __tablename__ = "document_chunks"
    

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    source_name: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    embedding: Mapped[list[float]] = mapped_column(
        VECTOR(EMBEDDING_DIMENSION), nullable=False
    )
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed("to_tsvector('english', content)", persisted=True),
        nullable=False
    )
    __table_args__ = (
        Index(
            "ix_document_chunks_search_vector",
            "search_vector",
            postgresql_using="gin"
        ),
    )



from pydantic import BaseModel, Field

class EmployeeInfo(BaseModel):
    employee_name: str = Field(description="Employee's name")
    skills: list[str] = Field(description="Employee's technical skills")
    experience: int = Field(description="Years of experience")
