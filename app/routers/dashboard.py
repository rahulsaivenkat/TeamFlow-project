from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.membership import Membership

from app.dependencies.authorization import (
    get_current_membership
)

from app.schemas.dashboard import DashboardResponse

from app.services.dashboard_service import (
    get_organization_dashboard
)


router = APIRouter(
    prefix="/organizations/{organization_id}/dashboard",
    tags=["Dashboard"]
)


@router.get("", response_model=DashboardResponse)
def organization_dashboard(
    organization_id: int,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership)
):

    return get_organization_dashboard(
        db,
        organization_id
    )