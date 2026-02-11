# Main FastAPI application entry point
from app.nlp_engine import extract_tasks_and_decisions
from app.semantic_engine import is_duplicate_task
from app.dependency_engine import detect_dependency
from app.task_utils import update_overdue_status
from app.task_matcher import match_task

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import Base, engine, get_db
from app import models, schemas
from app.auth import hash_password, verify_password, create_access_token, oauth2_scheme
from jose import jwt, JWTError
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NeuroFlow AI - Semantic Task & Knowledge Extractor")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------
# DEPENDENCY: Get current user from JWT token
# ------------------------------------------
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Verify JWT token and return the logged-in user"""
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception
    return user


@app.get("/")
def home():
    return {"message": "NeuroFlow AI Backend Running Successfully!"}


# ------------------------
# LLM (OLLAMA) HEALTH CHECK
# ------------------------
@app.get("/llm/status")
def llm_status():
    from app.ollama_engine import check_ollama_status
    status = check_ollama_status()
    return status


# ------------------------
# USER REGISTER
# ------------------------
@app.post("/register")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        name=user.name,
        email=user.email,
        hashed_password=hash_password(user.password),
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "user_id": new_user.id}


# ------------------------
# USER LOGIN
# ------------------------
@app.post("/login")
def login_user(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": db_user.email, "role": db_user.role})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_name": db_user.name,
        "user_email": db_user.email,
        "user_role": db_user.role
    }


# ------------------------
# CREATE TASK (user-scoped)
# ------------------------
@app.post("/tasks")
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    from app.nlp_engine import normalize_task_title
    normalized_title = task.normalized_title or normalize_task_title(task.title)

    new_task = models.Task(
        title=task.title,
        normalized_title=normalized_title,
        description=task.description,
        owner_id=task.owner_id,
        owner_name=task.owner_name,
        deadline=task.deadline,
        priority=task.priority,
        status=task.status,
        sentiment=task.sentiment,
        urgency=task.urgency,
        submitted_by=current_user.id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {"message": "Task created", "task_id": new_task.id}


# ------------------------
# LIST TASKS (user-scoped)
# ------------------------
@app.get("/tasks", response_model=List[schemas.TaskResponse])
def list_tasks(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    tasks = db.query(models.Task).filter(models.Task.submitted_by == current_user.id).all()
    tasks = update_overdue_status(tasks)
    db.commit()
    return tasks


# ------------------------
# COMPLETE TASK (user-scoped)
# ------------------------
@app.put("/tasks/{task_id}/complete")
def complete_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.submitted_by == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = "completed"
    db.commit()

    return {"message": "Task marked as completed", "task_id": task_id}


# ------------------------
# FILTER TASKS (user-scoped)
# ------------------------
@app.get("/tasks/filter", response_model=List[schemas.TaskResponse])
def filter_tasks(
    owner_id: Optional[int] = None,
    priority: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Task).filter(models.Task.submitted_by == current_user.id)

    if owner_id:
        query = query.filter(models.Task.owner_id == owner_id)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if status:
        query = query.filter(models.Task.status == status)

    tasks = query.all()
    tasks = update_overdue_status(tasks)
    db.commit()

    return tasks


# ------------------------
# CREATE DECISION (user-scoped)
# ------------------------
@app.post("/decisions")
def create_decision(decision: schemas.DecisionCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    new_decision = models.Decision(
        decision_text=decision.decision_text,
        submitted_by=current_user.id
    )
    db.add(new_decision)
    db.commit()
    db.refresh(new_decision)

    return {"message": "Decision stored", "decision_id": new_decision.id}


# ------------------------
# LIST DECISIONS (user-scoped)
# ------------------------
@app.get("/decisions", response_model=List[schemas.DecisionResponse])
def list_decisions(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    decisions = db.query(models.Decision).filter(models.Decision.submitted_by == current_user.id).all()
    return decisions


# ----------------------------------
# ANALYTICS SUMMARY (user-scoped)
# ----------------------------------
@app.get("/analytics/summary")
def analytics_summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    tasks = db.query(models.Task).filter(models.Task.submitted_by == current_user.id).all()
    tasks = update_overdue_status(tasks)
    db.commit()

    total_tasks = len(tasks)
    pending_tasks = len([t for t in tasks if t.status == "pending"])
    completed_tasks = len([t for t in tasks if t.status == "completed"])
    overdue_tasks = len([t for t in tasks if t.status == "overdue"])

    decisions = db.query(models.Decision).filter(models.Decision.submitted_by == current_user.id).all()
    total_decisions = len(decisions)

    return {
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "completed_tasks": completed_tasks,
        "overdue_tasks": overdue_tasks,
        "total_decisions": total_decisions
    }


# ----------------------------------
# DEPENDENCIES LIST (user-scoped)
# ----------------------------------
@app.get("/dependencies")
def list_dependencies(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    user_task_ids = [t.id for t in db.query(models.Task).filter(models.Task.submitted_by == current_user.id).all()]

    deps = db.query(models.TaskDependency).filter(
        models.TaskDependency.task_id.in_(user_task_ids)
    ).all()

    result = []
    for dep in deps:
        task = db.query(models.Task).filter(models.Task.id == dep.task_id).first()
        depends_on = db.query(models.Task).filter(models.Task.id == dep.depends_on_task_id).first()
        result.append({
            "id": dep.id,
            "task_id": dep.task_id,
            "task_title": task.title if task else "Unknown",
            "depends_on_task_id": dep.depends_on_task_id,
            "depends_on_task_title": depends_on.title if depends_on else "Unknown"
        })

    return result


# ----------------------------------
# EXTRACT (user-scoped)
# ----------------------------------
@app.post("/extract")
def extract_from_text(data: schemas.ExtractRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    try:
        # Store raw message linked to user
        message = models.Message(
            source=data.source,
            content=data.content,
            submitted_by=current_user.id
        )
        db.add(message)
        db.commit()
        db.refresh(message)

        # Extract tasks & decisions
        tasks, decisions = extract_tasks_and_decisions(data.content)

        saved_tasks = []
        saved_decisions = []
        skipped_duplicates = []

        # Get existing tasks FOR THIS USER for duplicate detection
        existing_tasks = db.query(models.Task).filter(models.Task.submitted_by == current_user.id).all()
        existing_normalized_titles = [task.normalized_title for task in existing_tasks if task.normalized_title]

        # Save tasks into DB with duplicate detection
        for t in tasks:
            if t.get("normalized_title"):
                is_dup, matching_title, similarity = is_duplicate_task(
                    t["normalized_title"],
                    existing_normalized_titles,
                    threshold=0.92
                )

                if is_dup:
                    skipped_duplicates.append({
                        "title": t["title"],
                        "reason": f"Duplicate of existing task (similarity: {similarity:.2f})",
                        "matching_title": matching_title
                    })
                    continue

            # Find owner in DB if exists
            owner_id = None
            owner_name = t.get("owner")

            if owner_name == 'None' or not owner_name:
                # Default: assign to the logged-in user when no owner detected
                owner_name = current_user.name
                owner_id = current_user.id
            else:
                # Try to match extracted name to an existing user in DB
                user = db.query(models.User).filter(models.User.name.ilike(owner_name)).first()
                if user:
                    owner_id = user.id

            # Create new task linked to current user
            new_task = models.Task(
                title=t["title"],
                normalized_title=t.get("normalized_title", ""),
                description=t["description"],
                owner_id=owner_id,
                owner_name=owner_name,
                deadline=t["deadline"],
                priority=t["priority"],
                status="pending",
                sentiment=t["sentiment"],
                urgency=t["urgency"],
                submitted_by=current_user.id
            )
            db.add(new_task)
            db.commit()
            db.refresh(new_task)

            if new_task.normalized_title:
                existing_normalized_titles.append(new_task.normalized_title)

            saved_tasks.append({
                "task_id": new_task.id,
                "title": new_task.title,
                "normalized_title": new_task.normalized_title,
                "owner": owner_name,
                "deadline": str(new_task.deadline) if new_task.deadline else None,
                "priority": new_task.priority,
                "urgency": new_task.urgency,
                "sentiment": new_task.sentiment
            })

        # Save decisions into DB linked to current user
        for d in decisions:
            new_decision = models.Decision(
                decision_text=d["decision_text"],
                submitted_by=current_user.id
            )
            db.add(new_decision)
            db.commit()
            db.refresh(new_decision)

            saved_decisions.append({
                "decision_id": new_decision.id,
                "decision_text": new_decision.decision_text
            })

        # -------------------------
        # STORE DEPENDENCIES IN DB
        # -------------------------
        dependency_saved = []

        # Get updated task list for THIS USER
        all_tasks_in_db = db.query(models.Task).filter(models.Task.submitted_by == current_user.id).all()

        for sent in data.content.split("."):
            sent = sent.strip()
            if not sent:
                continue

            dep1, dep2, dep1_norm, dep2_norm = detect_dependency(sent)
            if dep1 and dep2 and dep1_norm and dep2_norm:
                from app.semantic_engine import find_matching_task_by_similarity

                taskA_id, scoreA = find_matching_task_by_similarity(dep1, all_tasks_in_db, threshold=0.75)
                taskB_id, scoreB = find_matching_task_by_similarity(dep2, all_tasks_in_db, threshold=0.75)

                if taskA_id and taskB_id and taskA_id != taskB_id:
                    existing_dep = db.query(models.TaskDependency).filter(
                        models.TaskDependency.task_id == taskB_id,
                        models.TaskDependency.depends_on_task_id == taskA_id
                    ).first()

                    if not existing_dep:
                        dep = models.TaskDependency(
                            task_id=taskB_id,
                            depends_on_task_id=taskA_id
                        )
                        db.add(dep)
                        db.commit()

                        taskA = db.query(models.Task).filter(models.Task.id == taskA_id).first()
                        taskB = db.query(models.Task).filter(models.Task.id == taskB_id).first()

                        dependency_saved.append({
                            "task": taskB.title if taskB else dep2,
                            "depends_on": taskA.title if taskA else dep1,
                            "dependency_phrase": f"{dep2} depends on {dep1}",
                            "similarity_scores": {"taskA": scoreA, "taskB": scoreB}
                        })

        return {
            "message_id": message.id,
            "tasks_extracted": saved_tasks,
            "decisions_extracted": saved_decisions,
            "dependencies_saved": dependency_saved,
            "duplicates_skipped": skipped_duplicates,
            "summary": {
                "total_tasks_found": len(tasks),
                "tasks_saved": len(saved_tasks),
                "duplicates_skipped": len(skipped_duplicates),
                "decisions_saved": len(saved_decisions),
                "dependencies_created": len(dependency_saved)
            }
        }

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"Extract endpoint error: {e}")
        print(f"Full traceback: {error_details}")
        raise HTTPException(status_code=500, detail=f"Extract error: {str(e)}")
