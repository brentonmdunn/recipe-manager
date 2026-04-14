from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.db.engine import get_engine


async def create_tables(engine: AsyncEngine | None = None) -> None:
    if engine is None:
        engine = get_engine()

    async with engine.begin() as conn:
        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS recipes (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                source_url TEXT,
                image_path TEXT,
                servings INTEGER,
                prep_time_mins INTEGER,
                cook_time_mins INTEGER,
                notes TEXT,
                owner_id INTEGER REFERENCES users(id),
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS recipe_ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id TEXT NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
                ingredient_id INTEGER NOT NULL REFERENCES ingredients(id),
                quantity REAL,
                unit TEXT,
                notes TEXT,
                display_order INTEGER NOT NULL DEFAULT 0
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id TEXT NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
                instruction TEXT NOT NULL,
                display_order INTEGER NOT NULL DEFAULT 0
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                slug TEXT NOT NULL UNIQUE
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS recipe_tags (
                recipe_id TEXT NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
                tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
                PRIMARY KEY (recipe_id, tag_id)
            )
            """)
        )

        await conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS share_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_id TEXT NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
                token TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                expires_at TEXT
            )
            """)
        )

        # FTS5 — store recipe_id as UNINDEXED since UUIDs aren't valid rowids
        await conn.execute(
            text("""
            CREATE VIRTUAL TABLE IF NOT EXISTS recipes_fts
            USING fts5(title, description, notes, recipe_id UNINDEXED)
            """)
        )

        # Triggers to keep FTS index in sync
        await conn.execute(
            text("""
            CREATE TRIGGER IF NOT EXISTS recipes_fts_insert
            AFTER INSERT ON recipes BEGIN
                INSERT INTO recipes_fts(title, description, notes, recipe_id)
                VALUES (new.title, new.description, new.notes, new.id);
            END
            """)
        )

        await conn.execute(
            text("""
            CREATE TRIGGER IF NOT EXISTS recipes_fts_update
            AFTER UPDATE ON recipes BEGIN
                DELETE FROM recipes_fts WHERE recipe_id = old.id;
                INSERT INTO recipes_fts(title, description, notes, recipe_id)
                VALUES (new.title, new.description, new.notes, new.id);
            END
            """)
        )

        await conn.execute(
            text("""
            CREATE TRIGGER IF NOT EXISTS recipes_fts_delete
            AFTER DELETE ON recipes BEGIN
                DELETE FROM recipes_fts WHERE recipe_id = old.id;
            END
            """)
        )
