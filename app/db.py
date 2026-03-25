from __future__ import annotations

import aiosqlite
from pathlib import Path
from typing import Any, Iterable

SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    full_name TEXT,
    language TEXT DEFAULT 'en',
    auto_language INTEGER DEFAULT 1,
    latitude REAL,
    longitude REAL,
    location_name TEXT,
    timezone TEXT,
    unit TEXT DEFAULT 'C',
    alerts_enabled INTEGER DEFAULT 1,
    alarm_hour INTEGER,
    menu_message_id INTEGER,
    last_warning_key TEXT,
    last_warning_at TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS broadcasts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    media_type TEXT,
    file_id TEXT,
    text_ru TEXT,
    text_en TEXT,
    text_uz TEXT,
    buttons_ru TEXT,
    buttons_en TEXT,
    buttons_uz TEXT,
    status TEXT DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS broadcast_deliveries (
    broadcast_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    delivered_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (broadcast_id, user_id)
);
"""


async def connect(db_path: str) -> aiosqlite.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(db_path)
    db.row_factory = aiosqlite.Row
    return db


async def init_db(db_path: str) -> None:
    async with await connect(db_path) as db:
        await db.executescript(SCHEMA)
        await db.commit()


async def fetchone(db: aiosqlite.Connection, query: str, params: Iterable[Any] = ()):
    cur = await db.execute(query, tuple(params))
    row = await cur.fetchone()
    await cur.close()
    return row


async def fetchall(db: aiosqlite.Connection, query: str, params: Iterable[Any] = ()):
    cur = await db.execute(query, tuple(params))
    rows = await cur.fetchall()
    await cur.close()
    return rows


async def execute(db: aiosqlite.Connection, query: str, params: Iterable[Any] = ()):
    await db.execute(query, tuple(params))
    await db.commit()
