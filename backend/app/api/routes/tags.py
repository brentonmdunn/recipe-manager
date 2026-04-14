from __future__ import annotations

import re

from fastapi import APIRouter, HTTPException, status

from app.core.dependencies import CurrentUser, TagRepo
from app.schemas.tag import TagCreate, TagOut

router = APIRouter(prefix="/tags", tags=["tags"])


def _slugify(name: str) -> str:
    slug = name.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    return slug.strip("-")


@router.get("", response_model=list[TagOut])
async def list_tags(current_user_id: CurrentUser, tag_repo: TagRepo) -> list[TagOut]:
    tags = await tag_repo.list()
    return [TagOut(id=t.id, name=t.name, slug=t.slug) for t in tags]


@router.post("", response_model=TagOut, status_code=status.HTTP_201_CREATED)
async def create_tag(
    body: TagCreate, current_user_id: CurrentUser, tag_repo: TagRepo
) -> TagOut:
    slug = _slugify(body.name)
    existing = await tag_repo.get_by_slug(slug)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Tag already exists"
        )
    tag = await tag_repo.create(body.name, slug)
    return TagOut(id=tag.id, name=tag.name, slug=tag.slug)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int, current_user_id: CurrentUser, tag_repo: TagRepo
) -> None:
    deleted = await tag_repo.delete(tag_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
