from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class User:
    id: int
    email: str
    password_hash: str
    activation_code: str
    code_created_at: datetime
    is_active: bool
