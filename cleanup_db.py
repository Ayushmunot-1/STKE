"""One-time script to clean up orphaned records and fix NULL owner_name."""
from app.database import SessionLocal
from app import models
from sqlalchemy import or_

db = SessionLocal()

# 1. Find orphaned task IDs (submitted_by is NULL)
orphan_ids = [t.id for t in db.query(models.Task).filter(models.Task.submitted_by == None).all()]
print(f"Orphaned task IDs: {orphan_ids}")

# 2. Delete dependencies referencing orphaned tasks
if orphan_ids:
    deleted_deps = db.query(models.TaskDependency).filter(
        or_(
            models.TaskDependency.task_id.in_(orphan_ids),
            models.TaskDependency.depends_on_task_id.in_(orphan_ids)
        )
    ).delete(synchronize_session=False)
    db.commit()
    print(f"Deleted {deleted_deps} orphaned dependencies")

# 3. Delete orphaned tasks, decisions, messages
del_tasks = db.query(models.Task).filter(models.Task.submitted_by == None).delete(synchronize_session=False)
del_decisions = db.query(models.Decision).filter(models.Decision.submitted_by == None).delete(synchronize_session=False)
del_messages = db.query(models.Message).filter(models.Message.submitted_by == None).delete(synchronize_session=False)
db.commit()
print(f"Deleted: {del_tasks} tasks, {del_decisions} decisions, {del_messages} messages")

# 4. Fix tasks with NULL owner_name — default to the submitter's name
tasks_no_owner = db.query(models.Task).filter(models.Task.owner_name == None).all()
for t in tasks_no_owner:
    user = db.query(models.User).filter(models.User.id == t.submitted_by).first()
    if user:
        t.owner_name = user.name
        t.owner_id = user.id
db.commit()
print(f"Fixed {len(tasks_no_owner)} tasks with NULL owner_name")

# 5. Show remaining tasks
remaining = db.query(models.Task).all()
print(f"\nRemaining tasks: {len(remaining)}")
for t in remaining:
    print(f"  #{t.id}: \"{t.title}\" | owner={t.owner_name} | submitted_by={t.submitted_by}")

db.close()
print("\nDone!")
