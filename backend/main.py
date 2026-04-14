from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, recipes, share, tags
from app.core.config import get_settings
from app.core.security import hash_password
from app.db.engine import get_session_factory
from app.db.migrations import create_tables
from app.db.repositories.sqlite.user import SQLiteUserRepository


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    settings = get_settings()
    settings.images_dir.mkdir(parents=True, exist_ok=True)

    await create_tables()

    # Seed admin user if not exists
    factory = get_session_factory()
    async with factory() as db:
        repo = SQLiteUserRepository(db)
        existing = await repo.get_by_username(settings.admin_username)
        if not existing:
            await repo.create(
                settings.admin_username, hash_password(settings.admin_password)
            )

    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Recipe Manager",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes
    app.include_router(auth.router, prefix="/api")
    app.include_router(recipes.router, prefix="/api")
    app.include_router(tags.router, prefix="/api")
    app.include_router(share.router, prefix="/api")

    # Serve uploaded images
    images_dir = settings.images_dir
    images_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/images", StaticFiles(directory=str(images_dir)), name="images")

    # Serve built frontend (in production)
    static_dir = settings.static_dir
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

    return app


app = create_app()
