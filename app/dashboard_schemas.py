from pydantic import BaseModel

class DashboardOut(BaseModel):
    total_subjects: int
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    total_exams: int
    upcoming_exams: int
    total_study_hours: float
