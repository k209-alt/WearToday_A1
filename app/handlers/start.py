from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from ..keyboards import location_request_kb, main_menu_kb
from ..texts import tr
from ..services.localization import normalize_lang

router = Router()


async def upsert_user(db, user_id: int, username: str | None, full_name: str, language: str) -> None:
    await db.execute(
        """
        INSERT INTO users (user_id, username, full_name, language, auto_language)
        VALUES (?, ?, ?, ?, 1)
        ON CONFLICT(user_id) DO UPDATE SET
            username=excluded.username,
            full_name=excluded.full_name,
            language=excluded.language,
            updated_at=CURRENT_TIMESTAMP
        """,
        (user_id, username, full_name, language),
    )
    await db.commit()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.message(CommandStart())
async def start(message: Message, db, app_data):
    lang = normalize_lang(message.from_user.language_code)
    await upsert_user(db, message.from_user.id, message.from_user.username, message.from_user.full_name or '', lang)
    await message.answer(tr(lang, 'start_ask_location'), reply_markup=location_request_kb(lang))


@router.message(Command('menu'))
async def menu_cmd(message: Message, db, app_data):
    row = await get_user(db, message.from_user.id)
    if row is None:
        lang = normalize_lang(message.from_user.language_code)
        await upsert_user(db, message.from_user.id, message.from_user.username, message.from_user.full_name or '', lang)
    else:
        lang = row['language'] if row['language'] else normalize_lang(message.from_user.language_code)
    admin = message.from_user.id in app_data['admin_ids']
    await message.answer(tr(lang, 'main_menu'), reply_markup=main_menu_kb(lang, admin=admin))
