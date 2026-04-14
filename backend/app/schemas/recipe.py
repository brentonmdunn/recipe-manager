from __future__ import annotations

from pydantic import BaseModel


class IngredientIn(BaseModel):
    name: str
    quantity: float | None = None
    unit: str | None = None
    notes: str | None = None
    display_order: int = 0


class IngredientOut(BaseModel):
    id: int
    ingredient_id: int
    ingredient_name: str
    quantity: float | None
    unit: str | None
    notes: str | None
    display_order: int


class StepOut(BaseModel):
    id: int
    instruction: str
    display_order: int


class TagOut(BaseModel):
    id: int
    name: str
    slug: str


class RecipeCreate(BaseModel):
    title: str
    description: str | None = None
    source_url: str | None = None
    servings: int | None = None
    prep_time_mins: int | None = None
    cook_time_mins: int | None = None
    notes: str | None = None
    ingredients: list[IngredientIn] = []
    steps: list[str] = []
    tag_ids: list[int] = []


class RecipeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    source_url: str | None = None
    servings: int | None = None
    prep_time_mins: int | None = None
    cook_time_mins: int | None = None
    notes: str | None = None
    ingredients: list[IngredientIn] | None = None
    steps: list[str] | None = None
    tag_ids: list[int] | None = None


class RecipeOut(BaseModel):
    id: str
    title: str
    description: str | None
    source_url: str | None
    image_path: str | None
    servings: int | None
    prep_time_mins: int | None
    cook_time_mins: int | None
    notes: str | None
    owner_id: int | None
    created_at: str
    updated_at: str
    ingredients: list[IngredientOut]
    steps: list[StepOut]
    tags: list[TagOut]


class RecipeListItem(BaseModel):
    id: str
    title: str
    description: str | None
    image_path: str | None
    servings: int | None
    prep_time_mins: int | None
    cook_time_mins: int | None
    created_at: str
    updated_at: str
    tags: list[TagOut]


class RecipeListResponse(BaseModel):
    items: list[RecipeListItem]
    total: int
    limit: int
    offset: int


class ImportUrlRequest(BaseModel):
    url: str


class ImportHtmlRequest(BaseModel):
    html: str
    source_url: str | None = None
