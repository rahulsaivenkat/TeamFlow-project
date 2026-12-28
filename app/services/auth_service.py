from sqlalchemy.orm import Session

from app.models.user import User
from app.services.user_service import get_user_by_email
from app.core.security import hash_password, verify_password


DUMMY_HASH = hash_password("teamflow-dummy-password")

# D. Why use DUMMY_HASH?
# Suppose we immediately return when an email doesn't exist:
# - Nonexistent email: Only a database query is performed.
# - Existing email: A database query and an expensive password verification are performed.
# An attacker could potentially measure the response time to discover registered accounts.
#  This is a type of timing attack.

# By performing a dummy password verification for nonexistent users, we reduce that timing difference.
#  FastAPI's official security tutorial also uses this technique. 
# FastAPI

def authenticate_user(
    db: Session,
    email: str,
    password: str
) -> User | None:

    user = get_user_by_email(db, email)

    if user is None:
        verify_password(password, DUMMY_HASH)
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    return user