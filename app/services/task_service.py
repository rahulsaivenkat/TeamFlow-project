from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.task import Task
from app.models.project import Project
from app.models.membership import Membership
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate
from app.schemas.task import (
    TaskStatus,
    TaskPriority,
    TaskSortBy,
    SortOrder
)


def commit_changes(db: Session) -> None:
    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise


def create_task(
    db: Session,
    project_id: int,
    task_data: TaskCreate
) -> Task:

    task = Task(
        project_id=project_id,
        **task_data.model_dump()
    )

    db.add(task)

    commit_changes(db)

    db.refresh(task)

    return task


def get_tasks(
    db: Session,
    project_id: int,
    task_status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_membership_id: int | None = None,
    sort_by: TaskSortBy = "id",
    sort_order: SortOrder = "asc",
    limit: int = 10,
    offset: int = 0
) -> list[Task]:

    statement = select(Task).where(
        Task.project_id == project_id
    )

    if task_status is not None:
        statement = statement.where(
            Task.status == task_status
        )

    if priority is not None:
        statement = statement.where(
            Task.priority == priority
        )

    if assignee_membership_id is not None:
        statement = statement.where(
            Task.assignee_membership_id == assignee_membership_id
        )

    sort_columns = {
        "id": Task.id,
        "created_at": Task.created_at,
        "due_date": Task.due_date
    }

    sort_column = sort_columns[sort_by]

    if sort_order == "desc":
        ordering = sort_column.desc()
    else:
        ordering = sort_column.asc()

    if sort_by == "due_date":
        ordering = ordering.nulls_last()

    statement = (
        statement
        .order_by(ordering, Task.id.asc())
        .offset(offset)
        .limit(limit)
    )

    return list(
        db.execute(statement).scalars().all()
    )


def get_task(
    db: Session,
    organization_id: int,
    project_id: int,
    task_id: int
) -> Task | None:

    statement = (
        select(Task)
        .join(Task.project)
        .where(
            Project.organization_id == organization_id,
            Task.project_id == project_id,
            Task.id == task_id
        )
    )

    return db.execute(statement).scalar_one_or_none()


def update_task(
    db: Session,
    task: Task,
    task_data: TaskUpdate
) -> Task:

    updates = task_data.model_dump(
        exclude_unset=True
    )

    for field, value in updates.items():
        setattr(task, field, value)

    commit_changes(db)

    db.refresh(task)

    return task


def delete_task(
    db: Session,
    task: Task
) -> None:

    db.delete(task)

    commit_changes(db)



class InvalidAssigneeError(Exception):
    pass


def assign_task(
    db: Session,
    task: Task,
    membership_id: int | None
) -> Task:

    if membership_id is not None:

        statement = (
            select(Membership)
            .join(Membership.user)
            .where(
                Membership.id == membership_id,
                Membership.organization_id == task.project.organization_id,
                User.is_active.is_(True)
            )
        )

        membership = db.execute(
            statement
        ).scalar_one_or_none()

        if membership is None:
            raise InvalidAssigneeError(
                "Active organization member not found"
            )

    task.assignee_membership_id = membership_id

    commit_changes(db)

    db.refresh(task)

    return task

ALLOWED_TRANSITIONS = {
    "todo": ["in_progress"],
    "in_progress": ["review"],
    "review": ["done"],
    "done": []
}


class InvalidTaskTransitionError(Exception):
    pass


def change_task_status(
    db: Session,
    task: Task,
    new_status: str
) -> Task:

    if task.status == new_status:
        return task

    allowed_statuses = ALLOWED_TRANSITIONS[task.status]

    if new_status not in allowed_statuses:
        raise InvalidTaskTransitionError(
            f"Cannot change status from {task.status} to {new_status}"
        )

    task.status = new_status

    commit_changes(db)

    db.refresh(task)

    return task