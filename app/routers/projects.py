from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.dependencies.authorization import (
    get_current_membership,
    require_admin
)

from app.schemas.project import (
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate
)

from app.services.project_service import (
    create_project,
    get_projects,
    get_project,
    update_project
)


router = APIRouter(
    prefix="/organizations/{organization_id}/projects",
    tags=["Projects"]
)


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)]
)
def create_organization_project(
    organization_id: int,
    project_data: ProjectCreate,
    db: Session = Depends(get_db)
):

    return create_project(
        db,
        organization_id,
        project_data
    )


@router.get(
    "",
    response_model=list[ProjectResponse],
    dependencies=[Depends(get_current_membership)]
)
def list_organization_projects(
    organization_id: int,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search: str | None = Query(default=None, max_length=100),
    include_archived: bool = False,
    db: Session = Depends(get_db)
):

    return get_projects(
        db=db,
        organization_id=organization_id,
        limit=limit,
        offset=offset,
        search=search,
        include_archived=include_archived
    )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    dependencies=[Depends(get_current_membership)]
)
def retrieve_project(
    organization_id: int,
    project_id: int,
    db: Session = Depends(get_db)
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

    return project


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    dependencies=[Depends(require_admin)]
)
def modify_project(
    organization_id: int,
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db)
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

    return update_project(
        db,
        project,
        project_data
    )