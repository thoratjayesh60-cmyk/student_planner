from app.database import SessionLocal

from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession
from sqlalchemy import func

db = SessionLocal()

try:
    results = db.query(
        Subject.name,
        func.count(Task.id)
    ).outerjoin(
        Task,
        Subject.id == Task.subject_id
    ).group_by(
        Subject.id,
        Subject.name
    ).all()

    print("========== ALL SUBJECTS WITH TASK COUNT ==========")

    for subject_name, total_tasks in results:
        print("Subject:", subject_name)
        print("Total Task:",total_tasks)
        print("changing something")
        print("--------------------")

    
finally:
    db.close()


