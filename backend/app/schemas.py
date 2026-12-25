"""Request and response models (Pydantic): what a client may send and receive."""
from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, StringConstraints, model_validator

Priority = Literal["low", "medium", "high", "critical"]
Status = Literal["open", "in_progress", "closed"]
Role = Literal["reporter", "developer", "maintainer"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Username = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)]
Description = Annotated[str, StringConstraints(max_length=2000)]
RecordId = Annotated[int, Field(gt=0, le=2**63 - 1)]


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")  # unknown or server-controlled fields are refused


class UserCreate(Request):
    username: Username
    role: Role


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: Role


class IssueCreate(Request):
    reporter_id: RecordId
    title: Title
    description: Description = ""


class IssueUpdate(Request):
    title: Title | None = None
    description: Description | None = None
    priority: Priority | None = None
    status: Status | None = None
    assignee_id: RecordId | None = None  # null removes the assignee

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("send at least one field to update")
        for name in self.model_fields_set - {"assignee_id"}:
            if getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null")
        return self


class IssueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    reporter_id: int
    assignee_id: int | None
    title: str
    description: str
    priority: Priority
    suggested_priority: Priority | None
    status: Status
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def as_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)  # SQLite does not keep the time zone
