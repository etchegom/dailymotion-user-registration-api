from __future__ import annotations

from datetime import datetime
from datetime import timezone

import asyncpg

from app.services.models import User


class UserRepository:
    def __init__(self, db_pool: asyncpg.Pool):
        self._db_pool = db_pool

    async def get_user_by_email(self, email: str) -> User | None:
        query = """
        SELECT id, email, password_hash, activation_code, code_created_at, is_active
        FROM users
        WHERE email = $1
        """
        async with self._db_pool.acquire() as conn:
            row = await conn.fetchrow(query, email)
        if row is None:
            return None
        return User(**dict(row))

    async def create_user(self, email: str, password_hash: str, activation_code: str) -> User:
        now = datetime.now(timezone.utc)
        query = """
        INSERT INTO users (email, password_hash, activation_code, code_created_at, is_active)
        VALUES ($1, $2, $3, $4, FALSE)
        RETURNING id, email, password_hash, activation_code, code_created_at, is_active
        """
        async with self._db_pool.acquire() as conn:
            row = await conn.fetchrow(query, email, password_hash, activation_code, now)
        return User(**dict(row))
