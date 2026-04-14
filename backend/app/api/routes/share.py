from __future__ import annotations

import uuid
from datetime import UTC

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.core.dependencies import CurrentUser, RecipeRepo, ShareRepo
from app.schemas.recipe import IngredientOut, RecipeOut, StepOut, TagOut

router = APIRouter(tags=["share"])


class ShareTokenOut(BaseModel):
    token: str
    recipe_id: str
    created_at: str
    expires_at: str | None


@router.post(
    "/recipes/{recipe_id}/share",
    response_model=ShareTokenOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_share_token(
    recipe_id: str,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
    share_repo: ShareRepo,
) -> ShareTokenOut:
    recipe = await recipe_repo.get(recipe_id)
    if not recipe or recipe.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    token = str(uuid.uuid4())
    share = await share_repo.create(recipe_id=recipe_id, token=token, expires_at=None)
    return ShareTokenOut(
        token=share.token,
        recipe_id=share.recipe_id,
        created_at=share.created_at,
        expires_at=share.expires_at,
    )


@router.get("/recipes/{recipe_id}/share", response_model=list[ShareTokenOut])
async def list_share_tokens(
    recipe_id: str,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
    share_repo: ShareRepo,
) -> list[ShareTokenOut]:
    recipe = await recipe_repo.get(recipe_id)
    if not recipe or recipe.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    tokens = await share_repo.list_for_recipe(recipe_id)
    return [
        ShareTokenOut(
            token=t.token,
            recipe_id=t.recipe_id,
            created_at=t.created_at,
            expires_at=t.expires_at,
        )
        for t in tokens
    ]


@router.delete(
    "/recipes/{recipe_id}/share/{token}", status_code=status.HTTP_204_NO_CONTENT
)
async def revoke_share_token(
    recipe_id: str,
    token: str,
    current_user_id: CurrentUser,
    recipe_repo: RecipeRepo,
    share_repo: ShareRepo,
) -> None:
    recipe = await recipe_repo.get(recipe_id)
    if not recipe or recipe.owner_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    deleted = await share_repo.delete(token)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Token not found"
        )


@router.get("/share/{token}", response_model=RecipeOut)
async def get_shared_recipe(
    token: str, share_repo: ShareRepo, recipe_repo: RecipeRepo
) -> RecipeOut:
    share = await share_repo.get_by_token(token)
    if not share:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Share link not found or expired",
        )

    # Check expiry
    if share.expires_at:
        from datetime import datetime

        expiry = datetime.fromisoformat(share.expires_at)
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=UTC)
        if datetime.now(UTC) > expiry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Share link expired"
            )

    recipe = await recipe_repo.get(share.recipe_id)
    if not recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )

    return RecipeOut(
        id=recipe.id,
        title=recipe.title,
        description=recipe.description,
        source_url=recipe.source_url,
        image_path=recipe.image_path,
        servings=recipe.servings,
        prep_time_mins=recipe.prep_time_mins,
        cook_time_mins=recipe.cook_time_mins,
        notes=recipe.notes,
        owner_id=recipe.owner_id,
        created_at=recipe.created_at,
        updated_at=recipe.updated_at,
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
            for i in recipe.ingredients
        ],
        steps=[
            StepOut(id=s.id, instruction=s.instruction, display_order=s.display_order)
            for s in recipe.steps
        ],
        tags=[TagOut(id=t.id, name=t.name, slug=t.slug) for t in recipe.tags],
    )
