from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from app.database import Base
from sqlalchemy.orm import relationship

class Exam(Base):
    __tablename__ = "exams"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    title = Column(
        String(150),
        nullable=False
    )

    exam_date = Column(
        DateTime,
        nullable=False
    )

    total_marks = Column(
        Integer,
        nullable=True
    )

    obtained_marks = Column(
        Integer,
        nullable=True
    )

    notes = Column(
        String(500),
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

    user = relationship("User",back_populates="exams")

    subject = relationship("Subject",back_populates="exams")
