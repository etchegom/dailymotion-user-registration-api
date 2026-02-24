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
        async with self._db_pool.acquire() as conn:
            row = await conn.fetchrow(query, email)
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
        if conn is not None:
            row = await conn.fetchrow(query, email, password_hash, activation_code, now)
        else:
            async with self._db_pool.acquire() as conn:
                row = await conn.fetchrow(query, email, password_hash, activation_code, now)
        return User(**dict(row))
