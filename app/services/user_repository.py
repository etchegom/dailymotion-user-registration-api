from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime
from datetime import timezone
from typing import AsyncIterator

import asyncpg

from app.services.models import User


class UserRepository:
    def __init__(self, db_pool: asyncpg.Pool):
        self._db_pool = db_pool

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[asyncpg.Connection]:
        async with self._db_pool.acquire() as conn:
            async with conn.transaction():
                yield conn

    async def get_user_by_email(self, email: str) -> User | None:
        query = """
        SELECT id, email, password_hash, activation_code, code_created_at, is_active
        FROM users
        WHERE email = $1
        """
        row = await self._db_pool.fetchrow(query, email)
        if row is None:
            return None
        return User(**dict(row))

    async def create_user(
        self,
        email: str,
        password_hash: str,
        activation_code: str,
        *,
        conn: asyncpg.Connection | None = None,
    ) -> User:
        now = datetime.now(timezone.utc)
        query = """
        INSERT INTO users (email, password_hash, activation_code, code_created_at, is_active)
        VALUES ($1, $2, $3, $4, FALSE)
        RETURNING id, email, password_hash, activation_code, code_created_at, is_active
        """
        executor = conn or self._db_pool
        row = await executor.fetchrow(query, email, password_hash, activation_code, now)
        return User(**dict(row))

    async def activate_user(self, user_id: int) -> None:
        query = """
        UPDATE users
        SET is_active = TRUE
        WHERE id = $1
        """
        await self._db_pool.execute(query, user_id)

    async def update_activation_code(
        self,
        user_id: int,
        activation_code: str,
        *,
        conn: asyncpg.Connection | None = None,
    ) -> None:
        now = datetime.now(timezone.utc)
        query = """
        UPDATE users
        SET activation_code = $1, code_created_at = $2
        WHERE id = $3
        """
        executor = conn or self._db_pool
        await executor.execute(query, activation_code, now, user_id)
