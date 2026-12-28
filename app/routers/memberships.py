from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.dependencies.authorization import (
    get_current_membership,
    require_owner
)

from app.schemas.membership import (
    MemberAdd,
    MemberRoleUpdate,
    MembershipResponse
)

from app.services.user_service import get_user_by_email

from app.services.membership_service import (
    get_membership,
    get_members,
    add_member,
    update_member_role,
    remove_member,
    MembershipAlreadyExistsError
)


router = APIRouter(
    prefix="/organizations/{organization_id}/members",
    tags=["Memberships"]
)


@router.post(
    "",
    response_model=MembershipResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_owner)]
)
def add_organization_member(
    organization_id: int,
    member_data: MemberAdd,
    db: Session = Depends(get_db)
):

    target_user = get_user_by_email(
        db,
        member_data.email
    )

    if target_user is None or not target_user.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active user not found"
        )

    try:
        return add_member(
            db,
            organization_id,
            target_user.id,
            member_data.role
        )

    except MembershipAlreadyExistsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc


@router.get(
    "",
    response_model=list[MembershipResponse],
    dependencies=[Depends(get_current_membership)]
)
def list_organization_members(
    organization_id: int,
    db: Session = Depends(get_db)
):

    return get_members(db, organization_id)


@router.patch(
    "/{user_id}",
    response_model=MembershipResponse,
    dependencies=[Depends(require_owner)]
)
def change_member_role(
    organization_id: int,
    user_id: int,
    role_data: MemberRoleUpdate,
    db: Session = Depends(get_db)
):

    membership = get_membership(
        db,
        organization_id,
        user_id
    )

    if membership is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    if membership.role == "owner":
        raise HTTPException(
            status_code=403,
            detail="Owner role cannot be changed"
        )

    return update_member_role(
        db,
        membership,
        role_data.role
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_owner)]
)
def delete_organization_member(
    organization_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):

    membership = get_membership(
        db,
        organization_id,
        user_id
    )

    if membership is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    if membership.role == "owner":
        raise HTTPException(
            status_code=403,
            detail="Owner cannot be removed"
        )

    remove_member(db, membership)