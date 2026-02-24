from __future__ import annotations

import random

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def generate_activation_code() -> str:
    return f"{random.randint(0, 9999):04d}"
