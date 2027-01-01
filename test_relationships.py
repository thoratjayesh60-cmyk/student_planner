from app.database import SessionLocal
from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

db = SessionLocal()

try:
    print("\n========== Test !: USER SUBJECTS ==========")

    user = db.query(User).first()

    if user:
        print("User:", user.username)

        for subject in user.subjects:
            print("Subject:",subject.name)

    else: 
        print("No user found")

    print("\n========== TEST 2: USER TASKS ==========")

    if user:
        for task in user.tasks:
            print("Task:",task.title)

    print("\n========== TEST 3: SUBJECT TASKS ==========")

    subject = db.query(Subject).first()

    if subject:
        print("Subject:",subject.name)

        for task in subject.tasks:
            print("Task:",task.title)

    else:
        print("No subjects found")

    print("\n========== TASK 4: TASK SUBJECT ==========")

    task = db.query(Task).first()

    if task:
        print("Task:",task.title)
        print("Subject:",task.subject.name)

    else:
        print("No task found")

    print("\n========== TEST 5: USER EXAMS AND STUDY SESSIONS ==========")

    if user:
        print("\nUser Exam:")

        for exam in user.exams:
            print("Exam",exam.title)

        print("\nUser Study Session:")

        for session in user.study_sessions:
            print("Start Time:", session.start_time)

    else:
        print("No user found")

    print("\n ========== ALL TESTS FINISHED ==========")


finally:
    db.close()
