from pydantic import BaseModel, ConfigDict
from datetime import datetime

class StudySessionCreate(BaseModel):
    start_time: datetime
    end_time: datetime | None = None
    subject_id: int
    task_id: int | None = None


class StudySessionOut(BaseModel):
    id: int
    start_time: datetime
    end_time: datetime | None
    user_id: int
    subject_id: int
    task_id: int | None

    model_config = ConfigDict(from_attributes=True)



