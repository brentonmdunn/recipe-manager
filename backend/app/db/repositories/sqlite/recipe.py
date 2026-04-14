from __future__ import annotations

import secrets

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.base import (
    IngredientIn,
    IngredientRow,
    RecipeCreate,
    RecipeFilters,
    RecipeIngredientRow,
    RecipeRepository,
    RecipeRow,
    RecipeUpdate,
    StepRow,
    TagRow,
)


def _row_to_ingredient(row: dict) -> RecipeIngredientRow:
    return RecipeIngredientRow(
        id=row["id"],
        recipe_id=row["recipe_id"],
        ingredient_id=row["ingredient_id"],
        ingredient_name=row["ingredient_name"],
        quantity=row["quantity"],
        unit=row["unit"],
        notes=row["notes"],
        display_order=row["display_order"],
    )


def _row_to_step(row: dict) -> StepRow:
    return StepRow(
        id=row["id"],
        recipe_id=row["recipe_id"],
        instruction=row["instruction"],
        display_order=row["display_order"],
    )


def _row_to_tag(row: dict) -> TagRow:
    return TagRow(id=row["id"], name=row["name"], slug=row["slug"])


class SQLiteRecipeRepository(RecipeRepository):
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def _fetch_recipe_details(self, recipe_id: str) -> tuple[list, list, list]:
        ing_result = await self._db.execute(
            text("""
            SELECT ri.id, ri.recipe_id, ri.ingredient_id, i.name AS ingredient_name,
                   ri.quantity, ri.unit, ri.notes, ri.display_order
            FROM recipe_ingredients ri
            JOIN ingredients i ON i.id = ri.ingredient_id
            WHERE ri.recipe_id = :recipe_id
            ORDER BY ri.display_order
            """),
            {"recipe_id": recipe_id},
        )
        ingredients = [_row_to_ingredient(dict(r)) for r in ing_result.mappings()]

        step_result = await self._db.execute(
            text("""
            SELECT id, recipe_id, instruction, display_order
            FROM steps WHERE recipe_id = :recipe_id ORDER BY display_order
            """),
            {"recipe_id": recipe_id},
        )
        steps = [_row_to_step(dict(r)) for r in step_result.mappings()]

        tag_result = await self._db.execute(
            text("""
            SELECT t.id, t.name, t.slug FROM tags t
            JOIN recipe_tags rt ON rt.tag_id = t.id
            WHERE rt.recipe_id = :recipe_id ORDER BY t.name
            """),
            {"recipe_id": recipe_id},
        )
        tags = [_row_to_tag(dict(r)) for r in tag_result.mappings()]

        return ingredients, steps, tags

    async def get(self, recipe_id: str) -> RecipeRow | None:
        result = await self._db.execute(
            text("SELECT * FROM recipes WHERE id = :id"),
            {"id": recipe_id},
        )
        row = result.mappings().first()
        if not row:
            return None
        ingredients, steps, tags = await self._fetch_recipe_details(recipe_id)
        return RecipeRow(
            **{**dict(row), "ingredients": ingredients, "steps": steps, "tags": tags}
        )

    async def list(self, filters: RecipeFilters) -> list[RecipeRow]:
        conditions = []
        params: dict = {"limit": filters.limit, "offset": filters.offset}

        if filters.owner_id is not None:
            conditions.append("r.owner_id = :owner_id")
            params["owner_id"] = filters.owner_id

        if filters.q:
            conditions.append(
                "r.id IN (SELECT recipe_id FROM recipes_fts WHERE recipes_fts MATCH :q)"
            )
            params["q"] = filters.q

        if filters.tag_slugs:
            placeholders = ", ".join(f":tag_{i}" for i in range(len(filters.tag_slugs)))
            conditions.append(
                f"r.id IN (SELECT rt.recipe_id FROM recipe_tags rt JOIN tags t ON t.id = rt.tag_id WHERE t.slug IN ({placeholders}))"  # noqa: E501
            )
            for i, slug in enumerate(filters.tag_slugs):
                params[f"tag_{i}"] = slug

        if filters.ingredient_ids:
            placeholders = ", ".join(
                f":ing_{i}" for i in range(len(filters.ingredient_ids))
            )
            conditions.append(
                f"r.id IN (SELECT recipe_id FROM recipe_ingredients WHERE ingredient_id IN ({placeholders}))"  # noqa: E501
            )
            for i, ing_id in enumerate(filters.ingredient_ids):
                params[f"ing_{i}"] = ing_id

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = text(f"""
            SELECT r.* FROM recipes r
            {where}
            ORDER BY r.updated_at DESC
            LIMIT :limit OFFSET :offset
        """)
        result = await self._db.execute(query, params)
        rows = result.mappings().all()
        recipes = []
        for row in rows:
            ingredients, steps, tags = await self._fetch_recipe_details(row["id"])
            recipes.append(
                RecipeRow(
                    **{
                        **dict(row),
                        "ingredients": ingredients,
                        "steps": steps,
                        "tags": tags,
                    }
                )
            )
        return recipes

    async def get_or_create_ingredient(self, name: str) -> IngredientRow:
        normalized = name.strip().lower()
        result = await self._db.execute(
            text("SELECT id, name FROM ingredients WHERE name = :name"),
            {"name": normalized},
        )
        row = result.mappings().first()
        if row:
            return IngredientRow(**dict(row))
        result = await self._db.execute(
            text("INSERT INTO ingredients (name) VALUES (:name) RETURNING id, name"),
            {"name": normalized},
        )
        row = result.mappings().first()
        return IngredientRow(**dict(row))

    async def _save_ingredients(
        self, recipe_id: str, ingredients: list[IngredientIn]
    ) -> None:
        await self._db.execute(
            text("DELETE FROM recipe_ingredients WHERE recipe_id = :recipe_id"),
            {"recipe_id": recipe_id},
        )
        for item in ingredients:
            ing = await self.get_or_create_ingredient(item.name)
            await self._db.execute(
                text("""
                INSERT INTO recipe_ingredients
                    (recipe_id, ingredient_id, quantity, unit, notes, display_order)
                VALUES (:recipe_id, :ingredient_id, :quantity, :unit, :notes,
                        :display_order)
                """),
                {
                    "recipe_id": recipe_id,
                    "ingredient_id": ing.id,
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "notes": item.notes,
                    "display_order": item.display_order,
                },
            )

    async def _save_steps(self, recipe_id: str, steps: list[str]) -> None:
        await self._db.execute(
            text("DELETE FROM steps WHERE recipe_id = :recipe_id"),
            {"recipe_id": recipe_id},
        )
        for order, instruction in enumerate(steps):
            await self._db.execute(
                text(
                    "INSERT INTO steps (recipe_id, instruction, display_order)"
                    " VALUES (:recipe_id, :instruction, :order)"
                ),
                {"recipe_id": recipe_id, "instruction": instruction, "order": order},
            )

    async def _save_tags(self, recipe_id: str, tag_ids: list[int]) -> None:
        await self._db.execute(
            text("DELETE FROM recipe_tags WHERE recipe_id = :recipe_id"),
            {"recipe_id": recipe_id},
        )
        for tag_id in tag_ids:
            await self._db.execute(
                text(
                    "INSERT OR IGNORE INTO recipe_tags (recipe_id, tag_id)"
                    " VALUES (:recipe_id, :tag_id)"
                ),
                {"recipe_id": recipe_id, "tag_id": tag_id},
            )

    async def create(self, data: RecipeCreate) -> RecipeRow:
        recipe_id = secrets.token_urlsafe(8)
        await self._db.execute(
            text("""
            INSERT INTO recipes
                (id, title, description, source_url, image_path, servings,
                 prep_time_mins, cook_time_mins, notes, owner_id)
            VALUES
                (:id, :title, :description, :source_url, :image_path, :servings,
                 :prep_time_mins, :cook_time_mins, :notes, :owner_id)
            """),
            {
                "id": recipe_id,
                "title": data.title,
                "description": data.description,
                "source_url": data.source_url,
                "image_path": data.image_path,
                "servings": data.servings,
                "prep_time_mins": data.prep_time_mins,
                "cook_time_mins": data.cook_time_mins,
                "notes": data.notes,
                "owner_id": data.owner_id,
            },
        )
        await self._save_ingredients(recipe_id, data.ingredients)
        await self._save_steps(recipe_id, data.steps)
        await self._save_tags(recipe_id, data.tag_ids)
        await self._db.commit()
        full = await self.get(recipe_id)
        return full  # type: ignore[return-value]

    async def update(self, recipe_id: str, data: RecipeUpdate) -> RecipeRow | None:
        existing = await self.get(recipe_id)
        if not existing:
            return None

        fields = {
            "title": data.title,
            "description": data.description,
            "source_url": data.source_url,
            "image_path": data.image_path,
            "servings": data.servings,
            "prep_time_mins": data.prep_time_mins,
            "cook_time_mins": data.cook_time_mins,
            "notes": data.notes,
        }
        set_clauses = []
        params: dict = {"id": recipe_id}
        for key, value in fields.items():
            if value is not None:
                set_clauses.append(f"{key} = :{key}")
                params[key] = value

        if set_clauses:
            set_clauses.append("updated_at = datetime('now')")
            await self._db.execute(
                text(f"UPDATE recipes SET {', '.join(set_clauses)} WHERE id = :id"),  # noqa: S608
                params,
            )

        if data.ingredients is not None:
            await self._save_ingredients(recipe_id, data.ingredients)
        if data.steps is not None:
            await self._save_steps(recipe_id, data.steps)
        if data.tag_ids is not None:
            await self._save_tags(recipe_id, data.tag_ids)

        await self._db.commit()
        return await self.get(recipe_id)

    async def delete(self, recipe_id: str) -> bool:
        result = await self._db.execute(
            text("DELETE FROM recipes WHERE id = :id"),
            {"id": recipe_id},
        )
        await self._db.commit()
        return result.rowcount > 0
