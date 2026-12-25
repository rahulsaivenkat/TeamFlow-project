from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from psycopg.errors import UniqueViolation

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password


class EmailAlreadyRegisteredError(Exception):
    pass


def get_user_by_email(
    db: Session,
    email: str
) -> User | None:
    return db.execute(
        select(User).where(User.email == email.lower())
    ).scalar_one_or_none()


def create_user(
    db: Session,
    user_data: UserCreate
) -> User:

    existing_user = get_user_by_email(
        db,
        user_data.email
    )

    if existing_user:
        raise EmailAlreadyRegisteredError(
            "Email already registered"
        )

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )

    db.add(new_user)

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            isinstance(exc.orig, UniqueViolation)
            and exc.orig.diag.constraint_name == "users_email_key"
        ):
            raise EmailAlreadyRegisteredError(
                "Email already registered"
            ) from exc

        raise

    db.refresh(new_user)

    return new_user