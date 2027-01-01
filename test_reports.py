from sqlalchemy import func, select, text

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
        (
            func.sum(
                func.timestampdiff(
                    text("SECOND"),
                    StudySession.start_time,
                    StudySession.end_time
                )
            ) / 3600
        ).label("total_hours")

    ).outerjoin(
        StudySession,
        Subject.id == StudySession.subject_id
    ).group_by(
        Subject.id,
        Subject.name
    ).all()
    
    print("===== TOTAL STUDY HOURS PER SUBJECT =====")

    for subject_name, total_hours in results:
        print("Subject:",subject_name)
        if total_hours is not None:
            print("Total Study Hours:", round(float(total_hours),2))
        else:
            print("Total Study Hours: 0")

            print("-----------------------------")


finally:
    db.close()
