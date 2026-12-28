from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.models.user import User

from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.user_service import (
    create_user,
    EmailAlreadyRegisteredError
)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post("/register",  response_model=UserResponse,  status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate,  db: Session = Depends(get_db)):

    try:
        return create_user(db, user_data)

    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user