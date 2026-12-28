from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, StringConstraints, ConfigDict


class OrganizationCreate(BaseModel):
    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=2,
            max_length=100
        )
    ]


class OrganizationResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)