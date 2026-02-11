from datetime import datetime

def update_overdue_status(tasks):
    """
    If deadline is passed and status is pending -> mark overdue
    """
    now = datetime.utcnow()

    for task in tasks:
        if task.deadline and task.status == "pending":
            if task.deadline < now:
                task.status = "overdue"

    return tasks
