from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    user_name: str = Field(min_length=3)
    email: EmailStr
    password: str = Field(min_length=8)

    # Strip whitespace before enforcing min_length so blank usernames are rejected.
    @field_validator("user_name", mode="before")
    @classmethod
    def strip_user_name(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    user_name: str
    user_role: str
    email: EmailStr
    created_at: datetime
    approval_status: str
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
