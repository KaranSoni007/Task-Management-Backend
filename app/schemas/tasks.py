from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class TaskCreate(BaseModel):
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
    title: str | None = Field(default=None, min_length=1, max_length=20)
    description: str | None = None
    is_completed: bool | None = None


class TaskReplace(BaseModel):
    title: str = Field(min_length=1, max_length=20)
    description: str | None = None
    is_completed: bool