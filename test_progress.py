from sqlalchemy import func, case

# Import all models to register SQLAlchemy relationships
from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

from app.database import SessionLocal

db = SessionLocal()

try:
    results = db.query(
        Subject.name,
        func.count(Task.id).label("total_tasks"),
        func.sum(
            case(
                (Task.status == "Completed",1),
                else_=0
            )
        ).label("completed_tasks")
    ).outerjoin(
        Task,
        Subject.id == Task.subject_id
    ).group_by(
        Subject.id,
        Subject.name
    ).all()

    print("========== SUBJECT-WISE PROGRESS ==========")

    for subject_name, total_tasks, completed_tasks in results:
        print("Subject:",subject_name)
        print("Total Tasks:", total_tasks)
        print("Completed Tasks:", completed_tasks or 0)
        print("-----------------------------")

finally:
    db.close()
