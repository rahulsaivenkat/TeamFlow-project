from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate

def create_project(
    db: Session,
    organization_id: int,
    project_data: ProjectCreate
) -> Project:

    project = Project(
        organization_id=organization_id,
        name=project_data.name,
        description=project_data.description
    )

    db.add(project)

    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(project)

    return project


def get_projects(
    db: Session,
    organization_id: int,
    limit: int = 10,
    offset: int = 0,
    search: str | None = None,
    include_archived: bool = False
) -> list[Project]:

    statement = select(Project).where(
        Project.organization_id == organization_id
    )

    if not include_archived:
        statement = statement.where(
            Project.is_archived.is_(False)
        )

    if search:
        statement = statement.where(
            Project.name.ilike(f"%{search}%")
        )

    statement = (
        statement
        .order_by(Project.id)
        .offset(offset)
        .limit(limit)
    )

    return list(
        db.execute(statement).scalars().all()
    )


def get_project(
    db: Session,
    organization_id: int,
    project_id: int
) -> Project | None:

    statement = select(Project).where(
        Project.organization_id == organization_id,
        Project.id == project_id
    )

    return db.execute(statement).scalar_one_or_none()



def update_project(
    db: Session,
    project: Project,
    project_data: ProjectUpdate
) -> Project:

    update_data = project_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(project, field, value)

    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(project)

    return project