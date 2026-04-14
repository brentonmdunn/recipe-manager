from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import decode_token
from app.db.engine import get_db
from app.db.repositories.base import (
    RecipeRepository,
    ShareRepository,
    TagRepository,
    UserRepository,
)
from app.db.repositories.sqlite.recipe import SQLiteRecipeRepository
from app.db.repositories.sqlite.share import SQLiteShareRepository
from app.db.repositories.sqlite.tag import SQLiteTagRepository
from app.db.repositories.sqlite.user import SQLiteUserRepository

bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_user_repo(db: DbSession) -> UserRepository:
    return SQLiteUserRepository(db)


def get_recipe_repo(db: DbSession) -> RecipeRepository:
    return SQLiteRecipeRepository(db)


def get_tag_repo(db: DbSession) -> TagRepository:
    return SQLiteTagRepository(db)


def get_share_repo(db: DbSession) -> ShareRepository:
    return SQLiteShareRepository(db)


UserRepo = Annotated[UserRepository, Depends(get_user_repo)]
RecipeRepo = Annotated[RecipeRepository, Depends(get_recipe_repo)]
TagRepo = Annotated[TagRepository, Depends(get_tag_repo)]
ShareRepo = Annotated[ShareRepository, Depends(get_share_repo)]


async def get_current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    user_repo: UserRepo,
) -> int:
    settings = get_settings()

    if settings.auth_disabled:
        # In local mode, return the admin user without token checks
        admin_user = await user_repo.get_by_username(settings.admin_username)
        if admin_user:
            return admin_user.id
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin user not seeded",
        )

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    try:
        payload = decode_token(credentials.credentials)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        ) from None

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
        )

    user = await user_repo.get_by_id(int(payload["sub"]))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )
    return user.id


CurrentUser = Annotated[int, Depends(get_current_user_id)]
