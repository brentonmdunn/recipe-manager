from __future__ import annotations

from dataclasses import dataclass

import httpx
from recipe_scrapers import scrape_html

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


@dataclass
class ParsedIngredient:
    raw: str
    name: str
    quantity: float | None
    unit: str | None


@dataclass
class ParsedRecipe:
    title: str
    description: str | None
    source_url: str | None
    image_url: str | None
    servings: int | None
    prep_time_mins: int | None
    cook_time_mins: int | None
    ingredients: list[ParsedIngredient]
    steps: list[str]


def _safe_int(value: object) -> int | None:
    try:
        return int(value) if value else None
    except (TypeError, ValueError):
        return None


def _parse_servings(raw: object) -> int | None:
    if raw is None:
        return None
    s = str(raw).strip()
    # Extract leading integer e.g. "4 servings" -> 4
    for part in s.split():
        try:
            return int(part)
        except ValueError:
            continue
    return None


def _scraper_to_parsed(scraper: object, source_url: str | None) -> ParsedRecipe:
    try:
        title = scraper.title() or "Untitled Recipe"
    except Exception:
        title = "Untitled Recipe"

    try:
        description = scraper.description() or None
    except Exception:
        description = None

    try:
        image_url = scraper.image() or None
    except Exception:
        image_url = None

    try:
        servings = _parse_servings(scraper.yields())
    except Exception:
        servings = None

    try:
        prep_time = _safe_int(scraper.prep_time())
    except Exception:
        prep_time = None

    try:
        cook_time = _safe_int(scraper.cook_time())
    except Exception:
        cook_time = None

    try:
        raw_ingredients = scraper.ingredients() or []
    except Exception:
        raw_ingredients = []

    try:
        raw_instructions = scraper.instructions_list() or []
    except Exception:
        try:
            raw_instructions = (
                [scraper.instructions()] if scraper.instructions() else []
            )
        except Exception:
            raw_instructions = []

    ingredients = [_parse_ingredient(raw) for raw in raw_ingredients]

    return ParsedRecipe(
        title=title,
        description=description,
        source_url=source_url,
        image_url=image_url,
        servings=servings,
        prep_time_mins=prep_time,
        cook_time_mins=cook_time,
        ingredients=ingredients,
        steps=[step.strip() for step in raw_instructions if step.strip()],
    )


def _parse_ingredient(raw: str) -> ParsedIngredient:
    try:
        from ingredient_parser import parse_ingredient

        result = parse_ingredient(raw)
        name = " ".join(n.text for n in result.name) if result.name else raw
        quantity: float | None = None
        unit: str | None = None
        if result.amount:
            first = result.amount[0]
            try:
                quantity = float(str(first.quantity))
            except (TypeError, ValueError):
                quantity = None
            unit = str(first.unit) if first.unit else None
        return ParsedIngredient(raw=raw, name=name, quantity=quantity, unit=unit)
    except Exception:
        return ParsedIngredient(raw=raw, name=raw, quantity=None, unit=None)


async def import_from_url(url: str) -> ParsedRecipe:
    async with httpx.AsyncClient(
        headers=_HEADERS, follow_redirects=True, timeout=20
    ) as client:
        resp = client.build_request("GET", url)
        response = await client.send(resp)
        response.raise_for_status()
        html = response.text
    scraper = scrape_html(html, org_url=url, wild_mode=True)
    return _scraper_to_parsed(scraper, source_url=url)


def import_from_html(html: str, source_url: str | None = None) -> ParsedRecipe:
    scraper = scrape_html(
        html, org_url=source_url or "https://example.com", wild_mode=True
    )
    return _scraper_to_parsed(scraper, source_url=source_url)
