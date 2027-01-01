from sqlalchemy import String, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base,SessionLocal
from app.subject_models import Subject
from app.task_models import Task
from app.study_session_models import StudySession


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    username: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150), unique=True, nullable=False
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )
        
    subjects: Mapped[list["Subject"]] = relationship(
        back_populates="user"
    )

    tasks = relationship("Task",back_populates="user")

    exams = relationship("Exam",back_populates="user")

    study_sessions = relationship("StudySession",back_populates="user")
