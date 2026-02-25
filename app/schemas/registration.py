from __future__ import annotations

import re

from pydantic import BaseModel
from pydantic import EmailStr
from pydantic import field_validator

PASSWORD_PATTERN = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^a-zA-Z0-9])[ -~]+$")


class RegisterUserRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_complexity(cls, v: str) -> str:
        if len(v) < 8 or len(v) > 128:
            raise ValueError("Password must be between 8 and 128 characters long.")

        if not PASSWORD_PATTERN.match(v):
            raise ValueError(
                "Password must contain at least one lowercase letter, one uppercase "
                "letter, one digit, and one special character."
            )
        return v


class RegisterUserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool


class ActivateUserRequest(BaseModel):
    code: str


class ActivateUserResponse(BaseModel):
    message: str
