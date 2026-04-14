from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.core.dependencies import CurrentUser, RecipeRepo
from app.db.repositories.base import (
    IngredientIn as RepoIngredientIn,
)
from app.db.repositories.base import (
    RecipeCreate as RepoRecipeCreate,
)
from app.db.repositories.base import (
    RecipeFilters,
)
from app.db.repositories.base import (
    RecipeUpdate as RepoRecipeUpdate,
)
from app.schemas.recipe import (
    ImportHtmlRequest,
    ImportUrlRequest,
    IngredientOut,
    RecipeCreate,
    RecipeListItem,
    RecipeListResponse,
    RecipeOut,
    RecipeUpdate,
    StepOut,
    TagOut,
)
from app.services import image as image_service
from app.services import importer as importer_service

router = APIRouter(prefix="/recipes", tags=["recipes"])


def _to_recipe_out(row: object) -> RecipeOut:
    return RecipeOut(
        id=row.id,
        title=row.title,
        description=row.description,
        source_url=row.source_url,
        image_path=row.image_path,
        servings=row.servings,
        prep_time_mins=row.prep_time_mins,
        cook_time_mins=row.cook_time_mins,
        notes=row.notes,
        owner_id=row.owner_id,
        created_at=row.created_at,
        updated_at=row.updated_at,
        ingredients=[
            IngredientOut(
                id=i.id,
                ingredient_id=i.ingredient_id,
                ingredient_name=i.ingredient_name,
                quantity=i.quantity,
                unit=i.unit,
                notes=i.notes,
                display_order=i.display_order,
            )
            for i in row.ingredients
        ],
        steps=[
            StepOut(id=s.id, instruction=s.instruction, display_order=s.display_order)
            for s in row.steps
        ],
        tags=[TagOut(id=t.id, name=t.name, slug=t.slug) for t in row.tags],
    )


def _to_list_item(row: object) -> RecipeListItem:
    return RecipeListItem(
        id=row.id,
        title=row.title,
        description=row.description,
        image_path=row.image_path,
        servings=row.servings,
        prep_time_mins=row.prep_time_mins,
        cook_time_mins=row.cook_time_mins,
        created_at=row.created_at,
        updated_at=row.updated_at,
        tags=[TagOut(id=t.id, name=t.name, slug=t.slug) for t in row.tags],
    )


@router.get("", response_model=RecipeListResponse)
async def list_recipes(
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
    q: str | None = Query(None),
    tags: list[str] = Query(default=[]),
    ingredient_ids: list[int] = Query(default=[]),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> RecipeListResponse:
    filters = RecipeFilters(
        q=q,
        tag_slugs=tags or None,
        ingredient_ids=ingredient_ids or None,
        owner_id=current_user_id,
        limit=limit,
        offset=offset,
    )
    rows = await recipe_repo.list(filters)
    return RecipeListResponse(
        items=[_to_list_item(r) for r in rows],
        total=len(rows),
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=RecipeOut, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    body: RecipeCreate,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> RecipeOut:
    data = RepoRecipeCreate(
        title=body.title,
        description=body.description,
        source_url=body.source_url,
        image_path=None,
        servings=body.servings,
        prep_time_mins=body.prep_time_mins,
        cook_time_mins=body.cook_time_mins,
        notes=body.notes,
        owner_id=current_user_id,
        ingredients=[
            RepoIngredientIn(
                name=i.name,
                quantity=i.quantity,
                unit=i.unit,
                notes=i.notes,
                display_order=i.display_order,
            )
            for i in body.ingredients
        ],
        steps=body.steps,
        tag_ids=body.tag_ids,
    )
    row = await recipe_repo.create(data)
    return _to_recipe_out(row)


@router.get("/{recipe_id}", response_model=RecipeOut)
async def get_recipe(
    recipe_id: str,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> RecipeOut:
    row = await recipe_repo.get(recipe_id)
    if not row or row.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    return _to_recipe_out(row)


@router.put("/{recipe_id}", response_model=RecipeOut)
async def update_recipe(
    recipe_id: str,
    body: RecipeUpdate,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> RecipeOut:
    existing = await recipe_repo.get(recipe_id)
    if not existing or existing.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )

    data = RepoRecipeUpdate(
        title=body.title,
        description=body.description,
        source_url=body.source_url,
        servings=body.servings,
        prep_time_mins=body.prep_time_mins,
        cook_time_mins=body.cook_time_mins,
        notes=body.notes,
        ingredients=(
            [
                RepoIngredientIn(
                    name=i.name,
                    quantity=i.quantity,
                    unit=i.unit,
                    notes=i.notes,
                    display_order=i.display_order,
                )
                for i in body.ingredients
            ]
            if body.ingredients is not None
            else None
        ),
        steps=body.steps,
        tag_ids=body.tag_ids,
    )
    row = await recipe_repo.update(recipe_id, data)
    return _to_recipe_out(row)  # type: ignore[arg-type]


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipe(
    recipe_id: str,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> None:
    existing = await recipe_repo.get(recipe_id)
    if not existing or existing.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    image_service.delete_recipe_images(recipe_id)
    await recipe_repo.delete(recipe_id)


def _parsed_to_repo_create(
    parsed: object, owner_id: int | None, image_path: str | None
) -> RepoRecipeCreate:
    return RepoRecipeCreate(
        title=parsed.title,
        description=parsed.description,
        source_url=parsed.source_url,
        image_path=image_path,
        servings=parsed.servings,
        prep_time_mins=parsed.prep_time_mins,
        cook_time_mins=parsed.cook_time_mins,
        notes=None,
        owner_id=owner_id,
        ingredients=[
            RepoIngredientIn(
                name=i.name,
                quantity=i.quantity,
                unit=i.unit,
                notes=i.raw if (i.name != i.raw) else None,
                display_order=idx,
            )
            for idx, i in enumerate(parsed.ingredients)
        ],
        steps=parsed.steps,
        tag_ids=[],
    )


@router.post(
    "/import/url", response_model=RecipeOut, status_code=status.HTTP_201_CREATED
)
async def import_from_url(
    body: ImportUrlRequest,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> RecipeOut:
    try:
        parsed = await importer_service.import_from_url(body.url)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not parse recipe: {exc}",
        ) from exc

    # Create recipe first to get an ID, then download image
    data = _parsed_to_repo_create(parsed, current_user_id, None)
    row = await recipe_repo.create(data)

    if parsed.image_url:
        image_path = await image_service.download_image(parsed.image_url, row.id)
        if image_path:
            from app.db.repositories.base import RecipeUpdate as RepoRecipeUpdate

            await recipe_repo.update(row.id, RepoRecipeUpdate(image_path=image_path))
            row = await recipe_repo.get(row.id)  # type: ignore[assignment]

    return _to_recipe_out(row)


@router.post(
    "/import/html", response_model=RecipeOut, status_code=status.HTTP_201_CREATED
)
async def import_from_html(
    body: ImportHtmlRequest,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
) -> RecipeOut:
    try:
        parsed = importer_service.import_from_html(
            body.html, source_url=body.source_url
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not parse recipe: {exc}",
        ) from exc

    data = _parsed_to_repo_create(parsed, current_user_id, None)
    row = await recipe_repo.create(data)

    if parsed.image_url:
        image_path = await image_service.download_image(parsed.image_url, row.id)
        if image_path:
            from app.db.repositories.base import RecipeUpdate as RepoRecipeUpdate

            await recipe_repo.update(row.id, RepoRecipeUpdate(image_path=image_path))
            row = await recipe_repo.get(row.id)  # type: ignore[assignment]

    return _to_recipe_out(row)
