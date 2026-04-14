from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.base import TagRepository, TagRow


class SQLiteTagRepository(TagRepository):
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list(self) -> list[TagRow]:
        result = await self._db.execute(
            text("SELECT id, name, slug FROM tags ORDER BY name")
        )
        return [TagRow(**dict(r)) for r in result.mappings()]

    async def get(self, tag_id: int) -> TagRow | None:
        result = await self._db.execute(
            text("SELECT id, name, slug FROM tags WHERE id = :id"),
            {"id": tag_id},
        )
        row = result.mappings().first()
        return TagRow(**dict(row)) if row else None

    async def get_by_slug(self, slug: str) -> TagRow | None:
        result = await self._db.execute(
            text("SELECT id, name, slug FROM tags WHERE slug = :slug"),
            {"slug": slug},
        )
        row = result.mappings().first()
        return TagRow(**dict(row)) if row else None

    async def create(self, name: str, slug: str) -> TagRow:
        result = await self._db.execute(
            text(
                "INSERT INTO tags (name, slug) VALUES (:name, :slug)"
                " RETURNING id, name, slug"
            ),
            {"name": name, "slug": slug},
        )
        await self._db.commit()
        row = result.mappings().first()
        return TagRow(**dict(row))

    async def delete(self, tag_id: int) -> bool:
        result = await self._db.execute(
            text("DELETE FROM tags WHERE id = :id"),
            {"id": tag_id},
        )
        await self._db.commit()
        return result.rowcount > 0
