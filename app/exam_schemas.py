from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ExamCreate(BaseModel):
    title: str = Field(min_length=2,max_length=150)
    exam_date: datetime
    total_marks: int = Field(gt=0)
    obtained_marks: int | None = Field(default=None, ge=0)
    notes: str | None = None
    subject_id: int

class ExamUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2,max_length=150)
    exam_date: datetime | None = None
    total_marks: int | None = Field(default=None, gt=0)
    obtained_marks: int | None = Field(default=None, gt=0)
    note: str | None = None
    subject_id: int | None = None

class ExamOut(BaseModel):
    id: int
    title: str
    exam_date: datetime
    total_marks: int
    obtained_marks: int | None
    notes: str | None
    user_id: int
    subject_id: int

    model_config = ConfigDict(from_attributes=True)
