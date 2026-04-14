from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class UserRow:
    id: int
    username: str
    hashed_password: str
    is_active: bool
    created_at: str


@dataclass
class IngredientRow:
    id: int
    name: str


@dataclass
class RecipeIngredientRow:
    id: int
    recipe_id: str
    ingredient_id: int
    ingredient_name: str
    quantity: float | None
    unit: str | None
    notes: str | None
    display_order: int


@dataclass
class StepRow:
    id: int
    recipe_id: str
    instruction: str
    display_order: int


@dataclass
class TagRow:
    id: int
    name: str
    slug: str


@dataclass
class RecipeRow:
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
    ingredients: list[RecipeIngredientRow]
    steps: list[StepRow]
    tags: list[TagRow]


@dataclass
class ShareTokenRow:
    id: int
    recipe_id: str
    token: str
    created_at: str
    expires_at: str | None


@dataclass
class RecipeFilters:
    q: str | None = None
    tag_slugs: list[str] | None = None
    ingredient_ids: list[int] | None = None
    owner_id: int | None = None
    limit: int = 50
    offset: int = 0


@dataclass
class IngredientIn:
    name: str
    quantity: float | None
    unit: str | None
    notes: str | None
    display_order: int


@dataclass
class RecipeCreate:
    title: str
    description: str | None
    source_url: str | None
    image_path: str | None
    servings: int | None
    prep_time_mins: int | None
    cook_time_mins: int | None
    notes: str | None
    owner_id: int | None
    ingredients: list[IngredientIn]
    steps: list[str]
    tag_ids: list[int]


@dataclass
class RecipeUpdate:
    title: str | None = None
    description: str | None = None
    source_url: str | None = None
    image_path: str | None = None
    servings: int | None = None
    prep_time_mins: int | None = None
    cook_time_mins: int | None = None
    notes: str | None = None
    ingredients: list[IngredientIn] | None = None
    steps: list[str] | None = None
    tag_ids: list[int] | None = None


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: int) -> UserRow | None: ...

    @abstractmethod
    async def get_by_username(self, username: str) -> UserRow | None: ...

    @abstractmethod
    async def create(self, username: str, hashed_password: str) -> UserRow: ...


class RecipeRepository(ABC):
    @abstractmethod
    async def get(self, recipe_id: str) -> RecipeRow | None: ...

    @abstractmethod
    async def list(self, filters: RecipeFilters) -> list[RecipeRow]: ...

    @abstractmethod
    async def create(self, data: RecipeCreate) -> RecipeRow: ...

    @abstractmethod
    async def update(self, recipe_id: str, data: RecipeUpdate) -> RecipeRow | None: ...

    @abstractmethod
    async def delete(self, recipe_id: str) -> bool: ...

    @abstractmethod
    async def get_or_create_ingredient(self, name: str) -> IngredientRow: ...


class TagRepository(ABC):
    @abstractmethod
    async def list(self) -> list[TagRow]: ...

    @abstractmethod
    async def get(self, tag_id: int) -> TagRow | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> TagRow | None: ...

    @abstractmethod
    async def create(self, name: str, slug: str) -> TagRow: ...

    @abstractmethod
    async def delete(self, tag_id: int) -> bool: ...


class ShareRepository(ABC):
    @abstractmethod
    async def create(
        self, recipe_id: str, token: str, expires_at: str | None
    ) -> ShareTokenRow: ...

    @abstractmethod
    async def get_by_token(self, token: str) -> ShareTokenRow | None: ...

    @abstractmethod
    async def list_for_recipe(self, recipe_id: str) -> list[ShareTokenRow]: ...

    @abstractmethod
    async def delete(self, token: str) -> bool: ...

    @abstractmethod
    async def get_recipe_for_token(self, token: str) -> dict[str, object] | None: ...
