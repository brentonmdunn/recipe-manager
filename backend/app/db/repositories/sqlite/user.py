from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.base import UserRepository, UserRow


class SQLiteUserRepository(UserRepository):
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, user_id: int) -> UserRow | None:
        result = await self._db.execute(
            text(
                "SELECT id, username, hashed_password, is_active, created_at"
                " FROM users WHERE id = :id"
            ),
            {"id": user_id},
        )
        row = result.mappings().first()
        return UserRow(**row) if row else None

    async def get_by_username(self, username: str) -> UserRow | None:
        result = await self._db.execute(
            text(
                "SELECT id, username, hashed_password, is_active, created_at"
                " FROM users WHERE username = :username"
            ),
            {"username": username},
        )
        row = result.mappings().first()
        return UserRow(**row) if row else None

    async def create(self, username: str, hashed_password: str) -> UserRow:
        result = await self._db.execute(
            text(
                "INSERT INTO users (username, hashed_password)"
                " VALUES (:username, :hashed_password) RETURNING *"
            ),
            {"username": username, "hashed_password": hashed_password},
        )
        await self._db.commit()
        row = result.mappings().first()
        return UserRow(**row)
