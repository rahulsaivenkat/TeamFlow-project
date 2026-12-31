from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.task import Task


def get_organization_dashboard(
    db: Session,
    organization_id: int
):

    # 1. Project counts
    project_stmt = select(
        func.count(Project.id),
        func.count(Project.id).filter(
            Project.is_archived.is_(False)
        )
    ).where(
        Project.organization_id == organization_id
    )

    total_projects, active_projects = db.execute(
        project_stmt
    ).one()

    archived_projects = total_projects - active_projects

    # 2. Tasks grouped by status
    task_stmt = (
        select(Task.status, func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .where(
            Project.organization_id == organization_id,
            Project.is_archived.is_(False)
        )
        .group_by(Task.status)
    )

    results = db.execute(task_stmt).all()

    tasks_by_status = {
        "todo": 0,
        "in_progress": 0,
        "review": 0,
        "done": 0
    }

    for status, count in results:
        tasks_by_status[status] = count

    total_tasks = sum(tasks_by_status.values())

    completed_tasks = tasks_by_status["done"]

    # 3. Overdue tasks
    today = datetime.now(timezone.utc).date()

    overdue_stmt = (
        select(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .where(
            Project.organization_id == organization_id,
            Project.is_archived.is_(False),
            Task.due_date < today,
            Task.status != "done"
        )
    )

    overdue_tasks = db.scalar(overdue_stmt)

    return {
        "total_projects": total_projects,
        "active_projects": active_projects,
        "archived_projects": archived_projects,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "overdue_tasks": overdue_tasks,
        "tasks_by_status": tasks_by_status
    }