from sqlalchemy import func

from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

from app.database import SessionLocal

db = SessionLocal()

try:
    
    performance_rank = func.dense_rank().over(
        partition_by=Exam.subject_id,
        order_by=Exam.obtained_marks.desc()
    ).label("performance_rank")

    results = db.query(
        Exam.title,
        Exam.obtained_marks,
        performance_rank
    ).filter(
        Exam.obtained_marks.isnot(None)
    ).order_by(
        performance_rank
    ).all()


    print("===== EXAM PERFORMANCE RANKING =====")

    
    for exam in results:
        print("Exam:", exam.title)
        print("Marks:", exam.obtained_marks)
        print("Rank:", exam.performance_rank)
        print("-----------------------------")
finally:
    db.close()
