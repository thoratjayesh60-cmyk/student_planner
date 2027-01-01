
from sqlalchemy import func, select

from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

from app.database import SessionLocal

db = SessionLocal()

try:
    task_subquery = select(
        Task.subject_id
    ).where(
        Task.subject_id.isnot(None)
    )

    results = db.query(
        Subject.name
    ).filter(
        Subject.id.notin_(task_subquery)
    ).all()

    print("====== SUBJECT WITHOUT TASKS =====")

    for subject_name in results:
        print("Subject:",subject_name[0])

    if not results:
        print("All subjects have tasks")
finally:
    db.close()

