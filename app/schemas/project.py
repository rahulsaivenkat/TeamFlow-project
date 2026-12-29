from datetime import datetime
from typing import Annotated
from pydantic import field_validator

from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    ConfigDict
)


class ProjectCreate(BaseModel):

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=2,
            max_length=100
        )
    ]

    description: str | None = Field(
        default=None,
        max_length=1000
    )


class ProjectResponse(BaseModel):

    id: int
    organization_id: int
    name: str
    description: str | None
    is_archived: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class ProjectUpdate(BaseModel):

    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=2,
            max_length=100
        )
    ] | None = None

    description: str | None = Field(
        default=None,
        max_length=1000
    )

    is_archived: bool | None = None

    model_config = ConfigDict(extra="forbid")

    @field_validator("name", "is_archived")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")

        return value