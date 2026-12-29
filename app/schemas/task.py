from datetime import datetime, date
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    ConfigDict,
    field_validator
)


TaskStatus = Literal[
    "todo",
    "in_progress",
    "review",
    "done"
]

TaskPriority = Literal[
    "low",
    "medium",
    "high"
]


class TaskCreate(BaseModel):

    title: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=2,
            max_length=150
        )
    ]

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    priority: TaskPriority = "medium"

    due_date: date | None = None

    model_config = ConfigDict(extra="forbid")


class TaskResponse(BaseModel):

    id: int
    project_id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: date | None
    assignee_membership_id: int | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class TaskUpdate(BaseModel):

    title: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=2,
            max_length=150
        )
    ] | None = None

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    priority: TaskPriority | None = None

    due_date: date | None = None

    model_config = ConfigDict(extra="forbid")

    @field_validator("title", "priority")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Field cannot be null")

        return value


class TaskAssignment(BaseModel):

    assignee_membership_id: int | None = Field(
        ge=1,
        le=2147483647
    )

    model_config = ConfigDict(extra="forbid")


class TaskStatusUpdate(BaseModel):

    status: TaskStatus

    model_config = ConfigDict(extra="forbid")

TaskSortBy = Literal["id", "created_at", "due_date"]

SortOrder = Literal["asc", "desc"]

