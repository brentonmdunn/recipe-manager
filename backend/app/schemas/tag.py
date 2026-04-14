from __future__ import annotations

from pydantic import BaseModel


class TagCreate(BaseModel):
    name: str


class TagOut(BaseModel):
    id: int
    name: str
    slug: str
