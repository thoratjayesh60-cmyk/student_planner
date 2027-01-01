
from sqlalchemy import func, case, text

from app.models import User
from app.subject_models import Subject
from app.task_models import Task
from app.exam_models import Exam
from app.study_session_models import StudySession

from app.database import SessionLocal

db = SessionLocal()

try:
    # 1. TASK REPORT SUBQUERY
    task_report = db.query(
        Task.subject_id.label("subject_id"),

        func.count(Task.id).label("total_tasks"),

        func.sum(
            case(
                (Task.status == "Completed", 1),
                else_=0
            )
        ).label("completed_tasks"),

        func.sum(
            case(
                (Task.status == "Pending", 1),
                else_=0
            )
        ).label("pending_tasks")

    ).group_by(
        Task.subject_id
    ).subquery()

    # 2. EXAM REPORT SUBQUERY
    exam_report = db.query(
        Exam.subject_id.label("subject_id"),

        func.avg(
            Exam.obtained_marks
        ).label("average_marks")

    ).group_by(
        Exam.subject_id
    ).subquery()

    # 3. STUDY SESSION REPORT SUBQUERY
    study_report = db.query(
        StudySession.subject_id.label("subject_id"),

        (
            func.sum(
                func.timestampdiff(
                    text("SECOND"),
                    StudySession.start_time,
                    StudySession.end_time
                )
            ) / 3600
        ).label("study_hours")

    ).filter(
        StudySession.end_time.isnot(None)
    ).group_by(
        StudySession.subject_id
    ).subquery()

    # 4. MAIN QUERY
    results = db.query(
        Subject.id,
        Subject.name,

        func.coalesce(
            task_report.c.total_tasks, 0
        ).label("total_tasks"),

        func.coalesce(
            task_report.c.completed_tasks, 0
        ).label("completed_tasks"),

        func.coalesce(
            task_report.c.pending_tasks, 0
        ).label("pending_tasks"),

        exam_report.c.average_marks,

        func.coalesce(
            study_report.c.study_hours, 0
        ).label("study_hours")

    ).outerjoin(
        task_report,
        Subject.id == task_report.c.subject_id
    ).outerjoin(
        exam_report,
        Subject.id == exam_report.c.subject_id
    ).outerjoin(
        study_report,
        Subject.id == study_report.c.subject_id
    ).all()

    # 5. PRINT FINAL REPORT
    print("========== STUDENT PERFORMANCE REPORT ==========")

    for row in results:
        print("Subject:", row.name)
        print("Total Tasks:", row.total_tasks)
        print("Completed Tasks:", row.completed_tasks)
        print("Pending Tasks:", row.pending_tasks)

        print(
            "Average Exam Marks:",
            round(float(row.average_marks), 2)
            if row.average_marks is not None else "No exams"
        )

        print(
            "Total Study Hours:",
            round(float(row.study_hours), 2)
        )

        print("----------------------------------------")

finally:
    db.close()










