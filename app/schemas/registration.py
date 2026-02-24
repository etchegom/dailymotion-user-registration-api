from __future__ import annotations

from pydantic import BaseModel
from pydantic import EmailStr
from pydantic import Field


class RegisterUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128,
        regex=r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).+$",
    )


class RegisterUserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
