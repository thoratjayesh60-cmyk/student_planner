from sqlalchemy.orm import selectinload
from sqlalchemy import event
from sqlalchemy.orm import joinedload

from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

from app.database import SessionLocal, engine 

db = SessionLocal()

query_count = {"total":0}

def count_queries(
    conn, cursor, statement, parameter, context, executemany
):
    query_count["total"]+=1

event.listen(
    engine, 
    "before_cursor_execute",
    count_queries
)

try:

    subjects = db.query(Subject).options(joinedload(Subject.tasks)).all()

    print("===== SUBJECTS =====")

    for subject in subjects:
        print("Subject:",subject.name)
        print("Total Tasks:",len(subject.tasks))
        print("-------------------------")

        print("TOTAL SQL QUERIES:",query_count["total"])

finally:
    event.remove(
        engine,
        "before_cursor_execute",
        count_queries
    )
    db.close()

