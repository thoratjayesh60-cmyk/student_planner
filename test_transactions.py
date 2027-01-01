from app.database import SessionLocal 
from app.subject_models import Subject
from app.models import User
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

db = SessionLocal()

try:
    subject = Subject(
        name="Transaction Test",
        description="Testing rollback",
        user_id=1
    )

    db.add(subject)
    
    db.commit()

    print("Subject saved successfully!")
    print("Subject ID:",subject.id)
    print("Subject Name:",subject.name)

except Exception as e: 
    db.rollback()
    print("Error:", e)

finally:
    db.close()
