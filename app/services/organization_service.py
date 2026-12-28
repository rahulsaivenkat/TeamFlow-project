from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.organization import Organization
from app.models.membership import Membership
from app.schemas.organization import OrganizationCreate


def create_organization(
    db: Session,
    organization_data: OrganizationCreate,
    user_id: int
) -> Organization:

    organization = Organization(
        name=organization_data.name
    )

    try:
        db.add(organization)
        db.flush()

        membership = Membership(
            user_id=user_id,
            organization_id=organization.id,
            role="owner"
        )

        db.add(membership)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(organization)

    return organization


def get_user_organizations(
    db: Session,
    user_id: int
) -> list[Organization]:

    statement = (
        select(Organization)
        .join(Organization.memberships)
        .where(Membership.user_id == user_id)
        .order_by(Organization.id)
    )

    return list(
        db.execute(statement).scalars().all()
    )