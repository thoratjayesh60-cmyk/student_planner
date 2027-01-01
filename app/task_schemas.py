from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Literal

class TaskCreate(BaseModel):
    title: str = Field(min_length=2,max_length=150)
    description: str | None = None

    status: Literal["Pending","In Progress","Completed"] = "Pending"

    priority: Literal["Low","Medium","High"] = "Medium"

    deadline: datetime | None = None
    subject_id: int

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = None

    status: Literal["Pending","In Progress","Completed"] | None = None
    
    priority: Literal["Low","Medium","High"] | None = None
    
    deadline: datetime | None = None
    subject_id: int | None = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: str | None
    status: str
    priority: str
    deadline: datetime | None
    user_id: int
    subject_id: int

    model_config = ConfigDict(from_attributes=True)

