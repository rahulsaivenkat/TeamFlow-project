from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.membership import Membership
from app.services.membership_service import get_membership


def get_current_membership(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Membership:

    membership = get_membership(
        db,
        organization_id,
        current_user.id
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )

    return membership


def require_roles(*allowed_roles: str):

    def authorize(
        membership: Membership = Depends(get_current_membership)
    ) -> Membership:

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )

        return membership

    return authorize


require_owner = require_roles("owner")

require_admin = require_roles("owner", "admin")