from __future__ import annotations

import random

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def check_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def generate_activation_code() -> str:
    return f"{random.randint(0, 9999):04d}"
