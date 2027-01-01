from sqlalchemy import (
    Column, Integer, String, Text,
    DateTime, ForeignKey, Boolean
)

from app.database import Base

from sqlalchemy.orm import relationship

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)
    
    status = Column(
        String(30),
        default="Pending",
        nullable=False
    )
    
    priority = Column(
        String(20),
        default="medium",
        nullable=False
    )

    is_completed = Column(
        Boolean,
        default=False,
        nullable=False
    )

    deadline = Column(DateTime, nullable=True)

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

    subject = relationship(
        "Subject",
        back_populates="tasks"
    )

    user = relationship("User", back_populates="tasks")
