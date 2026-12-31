from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status, 
    Query
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.dependencies.authorization import (
    get_current_membership,
    require_admin
)

from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskAssignment
)

from app.services.project_service import get_project

from app.services.task_service import (
    create_task,
    get_tasks,
    get_task,
    update_task,
    delete_task,
    assign_task,
    InvalidAssigneeError
)
from app.models.membership import Membership

from app.schemas.task import TaskStatusUpdate

from app.services.task_service import (
    change_task_status,
    InvalidTaskTransitionError
)
from app.schemas.task import (
    TaskStatus,
    TaskPriority,
    TaskSortBy,
    SortOrder
)

from app.models.comment import Comment

from app.schemas.comment import (
    CommentCreate,
    CommentResponse
)

from app.services.comment_service import (
    create_comment,
    get_comments,
    get_comment,
    update_comment,
    delete_comment
)


router = APIRouter(
    prefix="/organizations/{organization_id}/projects/{project_id}/tasks",
    tags=["Tasks"]
)


def get_project_or_404(
    db: Session,
    organization_id: int,
    project_id: int,
    writable: bool = False
):

    project = get_project(
        db,
        organization_id,
        project_id
    )

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    if writable and project.is_archived:
        raise HTTPException(
            status_code=409,
            detail="Project is archived"
        )

    return project


def get_task_or_404(
    db: Session,
    organization_id: int,
    project_id: int,
    task_id: int,
    writable: bool = False
):

    task = get_task(
        db,
        organization_id,
        project_id,
        task_id
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    if writable and task.project.is_archived:
        raise HTTPException(
            status_code=409,
            detail="Project is archived"
        )

    return task


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)]
)
def create_project_task(
    organization_id: int,
    project_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db)
):

    project = get_project_or_404(
        db,
        organization_id,
        project_id,
        writable=True
    )

    return create_task(
        db,
        project.id,
        task_data
    )



@router.get(
    "",
    response_model=list[TaskResponse],
    dependencies=[Depends(get_current_membership)]
)
def list_project_tasks(
    organization_id: int,
    project_id: int,
    task_status: TaskStatus | None = Query(
        default=None,
        alias="status"
    ),
    priority: TaskPriority | None = None,
    assignee_membership_id: int | None = Query(
        default=None,
        ge=1,
        le=2147483647
    ),
    sort_by: TaskSortBy = "id",
    sort_order: SortOrder = "asc",
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    project = get_project_or_404(
        db,
        organization_id,
        project_id
    )

    return get_tasks(
        db=db,
        project_id=project.id,
        task_status=task_status,
        priority=priority,
        assignee_membership_id=assignee_membership_id,
        sort_by=sort_by,
        sort_order=sort_order,
        limit=limit,
        offset=offset
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(get_current_membership)]
)
def retrieve_task(
    organization_id: int,
    project_id: int,
    task_id: int,
    db: Session = Depends(get_db)
):

    return get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id
    )



@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(require_admin)]
)
def modify_task(
    organization_id: int,
    project_id: int,
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    return update_task(
        db,
        task,
        task_data
    )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)]
)
def remove_project_task(
    organization_id: int,
    project_id: int,
    task_id: int,
    db: Session = Depends(get_db)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    delete_task(db, task)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )



@router.patch(
    "/{task_id}/assignment",
    response_model=TaskResponse,
    dependencies=[Depends(require_admin)]
)
def update_task_assignment(
    organization_id: int,
    project_id: int,
    task_id: int,
    assignment_data: TaskAssignment,
    db: Session = Depends(get_db)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    try:
        return assign_task(
            db,
            task,
            assignment_data.assignee_membership_id
        )

    except InvalidAssigneeError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc


@router.patch(
    "/{task_id}/status",
    response_model=TaskResponse
)
def update_task_status(
    organization_id: int,
    project_id: int,
    task_id: int,
    status_data: TaskStatusUpdate,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    if membership.role not in ("owner", "admin"):

        if task.assignee_membership_id != membership.id:
            raise HTTPException(
                status_code=403,
                detail="You can only update your assigned tasks"
            )

    try:
        return change_task_status(
            db,
            task,
            status_data.status
        )

    except InvalidTaskTransitionError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


def get_comment_or_404(
    db: Session,
    task_id: int,
    comment_id: int
) -> Comment:

    comment = get_comment(db, task_id, comment_id)

    if comment is None:
        raise HTTPException(
            status_code=404,
            detail="Comment not found"
        )

    return comment


@router.post(
    "/{task_id}/comments",
    response_model=CommentResponse,
    status_code=201
)
def create_task_comment(
    organization_id: int,
    project_id: int,
    task_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    return create_comment(
        db,
        task.id,
        membership.user_id,
        comment_data
    )


@router.get(
    "/{task_id}/comments",
    response_model=list[CommentResponse]
)
def list_task_comments(
    organization_id: int,
    project_id: int,
    task_id: int,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id
    )

    return get_comments(db, task.id)


@router.patch(
    "/{task_id}/comments/{comment_id}",
    response_model=CommentResponse
)
def edit_task_comment(
    organization_id: int,
    project_id: int,
    task_id: int,
    comment_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    comment = get_comment_or_404(
        db, task.id, comment_id
    )

    if comment.author_id != membership.user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only edit your own comments"
        )

    return update_comment(db, comment, comment_data)


@router.delete(
    "/{task_id}/comments/{comment_id}",
    status_code=204
)
def remove_task_comment(
    organization_id: int,
    project_id: int,
    task_id: int,
    comment_id: int,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    task = get_task_or_404(
        db,
        organization_id,
        project_id,
        task_id,
        writable=True
    )

    comment = get_comment_or_404(
        db, task.id, comment_id
    )

    if comment.author_id != membership.user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only delete your own comments"
        )

    delete_comment(db, comment)

    return Response(status_code=204)


