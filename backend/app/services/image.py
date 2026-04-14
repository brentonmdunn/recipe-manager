from __future__ import annotations

import mimetypes
from pathlib import Path

import httpx

from app.core.config import get_settings

ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}


async def download_image(url: str, recipe_id: int) -> str | None:
    settings = get_settings()
    dest_dir = settings.images_dir / str(recipe_id)
    dest_dir.mkdir(parents=True, exist_ok=True)

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
            resp = await client.get(url)
            resp.raise_for_status()

            content_type = resp.headers.get("content-type", "").split(";")[0].strip()
            if not content_type:
                guessed, _ = mimetypes.guess_type(url)
                content_type = guessed or "image/jpeg"

            if content_type not in ALLOWED_MIME_TYPES:
                return None

            ext = EXTENSIONS.get(content_type, ".jpg")
            dest = dest_dir / f"cover{ext}"
            dest.write_bytes(resp.content)
            return str(dest)
    except Exception:
        return None


def delete_recipe_images(recipe_id: int) -> None:
    settings = get_settings()
    dest_dir = settings.images_dir / str(recipe_id)
    if dest_dir.exists():
        for f in dest_dir.iterdir():
            f.unlink()
        dest_dir.rmdir()


def image_url_path(image_path: str | None) -> str | None:
    if not image_path:
        return None
    p = Path(image_path)
    settings = get_settings()
    try:
        relative = p.relative_to(settings.images_dir)
        return f"/images/{relative}"
    except ValueError:
        return None
