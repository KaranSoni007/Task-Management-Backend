from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    # Strip whitespace before enforcing length bounds to reject blank titles.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=20)
    description: str | None = None
    is_completed: bool = False


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    task_id: int
    user_id: int | None
    title: str
    description: str | None
    is_completed: bool
    created_at: datetime


class TaskUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=20)
    description: str | None = None
    is_completed: bool
