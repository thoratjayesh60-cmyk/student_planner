from sqlalchemy import Column, Integer, DateTime, ForeignKey
from app.database import Base
from sqlalchemy.orm import relationship


class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    start_time = Column(
        DateTime,
        nullable=False
    )

    end_time = Column(
        DateTime,
        nullable=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False
    )   

    task_id = Column(
        Integer,
        ForeignKey("tasks.id"),
        nullable=True
    )

    user = relationship("User",back_populates="study_sessions")

    subject = relationship("Subject",back_populates="study_sessions")
