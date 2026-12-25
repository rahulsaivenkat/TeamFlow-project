from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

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