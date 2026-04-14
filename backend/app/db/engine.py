from __future__ import annotations

from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

_engine = None
_session_factory = None


def get_engine() -> object:
    global _engine
    if _engine is None:
        settings = get_settings()
        db_path = settings.database_url
        # Ensure the directory exists for SQLite
        if "sqlite" in db_path:
            path_part = db_path.split("///")[-1]
            Path(path_part).parent.mkdir(parents=True, exist_ok=True)
        _engine = create_async_engine(db_path, echo=False)
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            get_engine(), expire_on_commit=False, class_=AsyncSession
        )
    return _session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    factory = get_session_factory()
    async with factory() as session:
        yield session
