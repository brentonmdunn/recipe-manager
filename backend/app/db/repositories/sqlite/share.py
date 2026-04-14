from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.base import ShareRepository, ShareTokenRow


class SQLiteShareRepository(ShareRepository):
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(
        self, recipe_id: str, token: str, expires_at: str | None
    ) -> ShareTokenRow:
        result = await self._db.execute(
            text("""
            INSERT INTO share_tokens (recipe_id, token, expires_at)
            VALUES (:recipe_id, :token, :expires_at) RETURNING *
            """),
            {"recipe_id": recipe_id, "token": token, "expires_at": expires_at},
        )
        await self._db.commit()
        row = result.mappings().first()
        return ShareTokenRow(**dict(row))

    async def get_by_token(self, token: str) -> ShareTokenRow | None:
        result = await self._db.execute(
            text("SELECT * FROM share_tokens WHERE token = :token"),
            {"token": token},
        )
        row = result.mappings().first()
        return ShareTokenRow(**dict(row)) if row else None

    async def list_for_recipe(self, recipe_id: str) -> list[ShareTokenRow]:
        result = await self._db.execute(
            text(
                "SELECT * FROM share_tokens WHERE recipe_id = :recipe_id ORDER BY created_at DESC"  # noqa: E501
            ),
            {"recipe_id": recipe_id},
        )
        return [ShareTokenRow(**dict(r)) for r in result.mappings()]

    async def delete(self, token: str) -> bool:
        result = await self._db.execute(
            text("DELETE FROM share_tokens WHERE token = :token"),
            {"token": token},
        )
        await self._db.commit()
        return result.rowcount > 0

    async def get_recipe_for_token(self, token: str) -> dict[str, object] | None:
        result = await self._db.execute(
            text("""
            SELECT r.* FROM recipes r
            JOIN share_tokens st ON st.recipe_id = r.id
            WHERE st.token = :token
              AND (st.expires_at IS NULL OR st.expires_at > datetime('now'))
            """),
            {"token": token},
        )
        return result.mappings().first()
