from fastapi import FastAPI, Depends, HTTPException
from fastapi import Query
from typing import Literal
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import Base, engine, get_db
from app.models import User
from app.schemas import UserCreate, UserOut
from pwdlib import PasswordHash

from fastapi.security import OAuth2PasswordRequestForm
from app.auth import create_access_token, get_current_user

from app.subject_models import Subject
from app.subject_schemas import SubjectCreate, SubjectOut, SubjectUpdate

from app.task_models import Task
from app.task_schemas import TaskCreate, TaskUpdate, TaskOut

from app.study_session_schemas import StudySessionCreate, StudySessionOut

from app.study_session_models import StudySession
from app.exam_models import Exam
from app.exam_models import Exam
from app.exam_schemas import ExamCreate, ExamUpdate, ExamOut

from datetime import datetime,date,time,timedelta
from app.dashboard_schemas import DashboardOut
app = FastAPI()

password_hash = PasswordHash.recommended()

Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Student Planner API"}
@app.post("/auth/register")
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        or_(
            User.email == user.email,
            User.username == user.username
        )
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email or username already registered"
        )
    print("checked existing user")
    hashed_password = password_hash.hash(user.password)
    print("Password hashed")
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password
    )
    print("created new user")

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/auth/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    print("Login email:", form_data.username)

    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    print("User found:", user is not None)

    if user:
        print("Password valid:", password_hash.verify(
            form_data.password,
            user.hashed_password
        ))

    if not user or not password_hash.verify(
        form_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/users/me",response_model=UserOut)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


@app.post("/subjects", response_model=SubjectOut, status_code=201)
def create_subject(
    subject: SubjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_subject = Subject(
        name=subject.name,
        description=subject.description,
        user_id=current_user.id
    )
    try:

        db.add(new_subject)
        db.commit()
        db.refresh(new_subject)

    except Exception:
        db.rollback()
        raise

    return new_subject


@app.get("/subjects", response_model=list[SubjectOut])
def get_subjects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subjects = db.query(Subject).filter(
        Subject.user_id == current_user.id
    ).all()

    return subjects


@app.get("/subjects/{subject_id}", response_model=SubjectOut)
def get_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    return subject


@app.put("/subjects/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: int,
    subject_data: SubjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    update_data = subject_data.model_dump(exclude_unset=True)

    if "name" in update_data and update_data["name"] is None:
        raise HTTPException(
            status_code=422,
            detail="Subject name cannot be null"
        )

    for key, value in update_data.items():
        setattr(subject, key, value)

    db.commit()
    db.refresh(subject)

    return subject


@app.delete("/subjects/{subject_id}")
def delete_subject(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    db.delete(subject)
    db.commit()

    return {"message": "Subject deleted successfully"}


@app.post("/tasks",response_model=TaskOut,status_code=201)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(Subject.id == task.subject_id,Subject.user_id == current_user.id).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    new_task = Task(title=task.title,
description=task.description,
    status=task.status,
    priority=task.priority,
    deadline=task.deadline,
    subject_id=task.subject_id,
    user_id=current_user.id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

@app.get("/tasks",response_model=list[TaskOut])
def get_task(
    status: Literal["Pending","In Progress","Complete"] | None = None,
    priority: Literal["Loe","Medium","High"] | None = None,
    search: str | None = None,
    subject_id: int | None = None,
    sort_by: Literal["deadline","title","priority","status"] = "deadline",
    sort_order: Literal["asc","desc"] = "asc",
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Task).filter(current_user.id)

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    if subject_id:
        query: query.filter(Task.subject_id == subject_id)

    if search:
        query: query.filter((Task.title.ilike(f"%{search}%")) | (Task.description.ilike(f"%{search}%"))
        )

    sort_column = {
        "deadline": Task.deadline,
        "title": Task.title,
        "priority": Task.priority,
        "status": Task.status
    }[sort_by]

    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    task = query.offset(skip).limit(limit).all()

    return task

@app.get("/tasks/overdue", response_model=list[TaskOut])
def get_overdue_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    overdue_tasks = db.query(Task).filter(
        Task.user_id == current_user.id,
        Task.deadline < datetime.now(),
        Task.status != "Completed"
    ).all()

    return overdue_tasks

@app.get("/tasks/upcoming", response_model=list[TaskOut])
def get_upcoming_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    upcoming_tasks = db.query(Task).filter(Task.user_id == current_user.id,Task.deadline >= datetime.now(), 
        Task.status != "Completed"
    ).order_by(Task.deadline.asc()).all()

    return upcoming_tasks

@app.get("/tasks/today",response_model=list[TaskOut])
def get_today_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    today = date.today()

    start_of_day = datetime.combine(today, time.min)

    end_of_day = start_of_day + timedelta(days=1)

    today_tasks = db.query(Task).filter(Task.user_id == current_user.id,
        Task.deadline >= start_of_day,
        Task.deadline < end_of_day,
        Task.status != "Completed"
    ).order_by(Task.deadline.asc()).all()

    return today_tasks

@app.get("/tasks/completion-percentage")
def get_task_completion_percentage(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_tasks = db.query(Task).filter(Task.user_id == current_user.id).count()
    completed_tasks = db.query(Task).filter(Task.user_id == current_user.id, Task.status == "Completed").count()

    if total_tasks ==0:
        percentage = 0.0
    else:
        percentage = round(
            (completed_tasks / total_tasks) *100,2
        )

    return{
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_percentage": percentage
    }


@app.get("/tasks/{task_id}",response_model=TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):    
    tasks = db.query(Task).filter(Task.user_id == task_id, Task.user_id == current_user.id).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="task not found"
        )

    return task

@app.put("/tasks/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    update_data = task_data.model_dump(exclude_unset=True)

    if "subject_id" in update_data:
        if update_data["subject_id"] is None:
            raise HTTPException(
                status_code=400,
                detail="Subject ID cannot be NULL"
            )

        subject = db.query(Subject).filter(
            Subject.id == update_data["subject_id"],
            Subject.user_id == current_user.id
        ).first()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}
        

@app.post("/study-sessions", response_model=StudySessionOut, status_code=201)
def create_study_session(
    session: StudySessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(
        Subject.id == session.subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    if session.task_id is not None:
        task = db.query(Task).filter(
            Task.id == session.task_id,
            Task.user_id == current_user.id,
            Task.subject_id == session.subject_id
        ).first()

        if not task:
            raise HTTPException(
                status_code=404,
                detail="Task not found for this subject"
            )

    if session.end_time and session.end_time <= session.start_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    new_session = StudySession(
        start_time=session.start_time,
        end_time=session.end_time,
        user_id=current_user.id,
        subject_id=session.subject_id,
        task_id=session.task_id
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return new_session



@app.get("/study-sessions", response_model=list[StudySessionOut])
def get_study_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sessions = db.query(StudySession).filter(
        StudySession.user_id == current_user.id
    ).all()

    return sessions


@app.get("/study-session/{session_id}", response_model=StudySessionOut)
def get_study_sesssion(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(StudySession).filter(
        StudySession.id == session_id,
        StudySession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Study Session not found"
        )

    return session


@app.delete("/study-sessions/{session_id}")
def delete_study_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = db.query(StudySession).filter(
        StudySession.id == session_id,
        StudySession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Study session not found"
        )

    db.delete(session)
    db.commit()

    return {"message":"Study session deleted succesfully"}

@app.post("/exams",response_model=ExamOut,status_code=201)
def create_exam(
    exam:ExamCreate,
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    subject = db.query(Subject).filter(Subject.id == exam.subject_id,Subject.user_id == current_user.id).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    if (
    exam.obtained_marks is not None
    and exam.obtained_marks > exam.total_marks
    ):
        raise HTTPException(
        status_code=400,
        detail="Obtained marks cannot exceed total marks"
    )

    new_exam = Exam(
        title=exam.title,
        exam_date=exam.exam_date,
        total_marks=exam.total_marks,
        obtained_marks=exam.obtained_marks,
        notes=exam.notes,
        subject_id=exam.subject_id,
        user_id=current_user.id
    )

    db.add(new_exam)
    db.commit()
    db.refresh(new_exam)

    return new_exam

@app.get("/exams",response_model=list[ExamOut])
def get_exams(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exams = db.query(Exam).filter(Exam.user_id == current_user.id).all()

    return exams



@app.put("/exams/{exam_id}",response_model=ExamOut)
def update_exam(
    exam_id: int,
    exam_data: ExamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.user_id == current_user.id).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam Not found"
        )

    update_data = exam_data.model_dump(exclude_unset=True)

    new_total = update_data.get("total_marks",exam.total_marks)
    new_obtained = update_data.get("obtained_marks",exam.obtained_marks)

    if new_total is None:
        raise HTTPException(
            status_code=400,
            detail="Total marks cannot be empty"
        )

    if new_obtained is not None and new_obtained > new_total:
        raise HTTPException(
            status_code=400,
            detail="Obtained marks cannot excced total marks"
        )

    if "subject_id" in update_data:
        if update_data["subject_id"] is None:
            raise HTTPException(
                status_code=400,
                detail="Subject id cannot be empty"
            )

        subject = db.query(Subject).filter(Subject.id == update_data["subject_id"], Subject.user_id == Current_user.id),first()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )
    
    for key, value in update_data.items():
        setattr(exam,key,value)

    
    db.commit()
    db.refresh(exam)

    return exam

@app.delete("/exams/{exam.id}")
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exam = db.query(Exam).filter(
        Exam.id == exam_id,
        Exam.user_id == current_user.id
    ).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    db.delete(exam)
    db.commit()
    
    return {"message": "Exam deleted successfully"}

@app.get("/exams/upcoming", response_model=list[ExamOut])
def get_upcoming_exam(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exams = db.query(Exam).filter(
        Exam.user_id == current_user.id,
        Exam.exam_date >= datetime.now()
    ).order_by(
        Exam.exam_date.asc()
    ).all()

    return exams

@app.get("/exams/{exam_id}",response_model=ExamOut)
def get_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exam = db.query(Exam).filter(
        Exam.id == exam_id,
        Exam.user_id == current_user.id
    ).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam not found"
        )

    return exam


@app.get("/dashboard", response_model=DashboardOut)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_subjects = db.query(Subject).filter(
        Subject.user_id == current_user.id
    ).count()

    total_tasks = db.query(Task).filter(
        Task.user_id == current_user.id
    ).count()

    completed_tasks = db.query(Task).filter(
        Task.user_id == current_user.id,
        Task.status == "Completed"
    ).count()

    pending_tasks = db.query(Task).filter(
        Task.user_id == current_user.id,
        Task.status == "Pending"
    ).count()

    in_progress_tasks = db.query(Task).filter(
        Task.user_id == current_user.id,
        Task.status == "In Progress"
    ).count()

    total_exams = db.query(Exam).filter(
        Exam.user_id == current_user.id
    ).count()

    upcoming_exams = db.query(Exam).filter(
        Exam.user_id == current_user.id,
        Exam.exam_date >= datetime.now()
    ).count()

    study_sessions = db.query(StudySession).filter(
        StudySession.user_id == current_user.id, StudySession.end_time.isnot(None)
    ).all()

    total_study_seconds = sum(
        (session.end_time - session.start_time).total_seconds() for session in study_sessions
    )

    total_study_hours = round(total_study_seconds / 3600, 2)

    return {
        "total_subjects": total_subjects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "total_exams": total_exams,
        "upcoming_exams": upcoming_exams,
        "total_study_hours":total_study_hours
    }



















