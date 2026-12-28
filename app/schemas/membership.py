from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, ConfigDict


class MemberAdd(BaseModel):
    email: EmailStr
    role: Literal["admin", "member"] = "member"


class MemberRoleUpdate(BaseModel):
    role: Literal["admin", "member"]


class MemberUserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class MembershipResponse(BaseModel):
    id: int
    organization_id: int
    user_id: int
    role: str
    joined_at: datetime
    user: MemberUserResponse

    model_config = ConfigDict(from_attributes=True)