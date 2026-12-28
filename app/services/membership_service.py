from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from psycopg.errors import UniqueViolation

from app.models.membership import Membership


class MembershipAlreadyExistsError(Exception):
    pass


def get_membership(
    db: Session,
    organization_id: int,
    user_id: int
) -> Membership | None:

    return db.execute(
        select(Membership).where(
            Membership.organization_id == organization_id,
            Membership.user_id == user_id
        )
    ).scalar_one_or_none()


def get_members(
    db: Session,
    organization_id: int
) -> list[Membership]:

    statement = (
        select(Membership)
        .options(joinedload(Membership.user))
        .where(Membership.organization_id == organization_id)
        .order_by(Membership.id)
    )

    return list(
        db.execute(statement).scalars().all()
    )


def add_member(
    db: Session,
    organization_id: int,
    user_id: int,
    role: str
) -> Membership:

    if get_membership(db, organization_id, user_id):
        raise MembershipAlreadyExistsError(
            "User is already a member"
        )

    membership = Membership(
        organization_id=organization_id,
        user_id=user_id,
        role=role
    )

    db.add(membership)

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            isinstance(exc.orig, UniqueViolation)
            and exc.orig.diag.constraint_name == "uq_organization_user"
        ):
            raise MembershipAlreadyExistsError(
                "User is already a member"
            ) from exc

        raise

    db.refresh(membership)

    return membership


def update_member_role(
    db: Session,
    membership: Membership,
    role: str
) -> Membership:

    membership.role = role

    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(membership)

    return membership


def remove_member(
    db: Session,
    membership: Membership
) -> None:

    db.delete(membership)

    try:
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise