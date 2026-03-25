from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message
from ..texts import tr
from ..keyboards import main_menu_kb
from ..services.localization import normalize_lang

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.message(F.text)
async def fallback_text(message: Message, db, app_data):
    row = await get_user(db, message.from_user.id)
    lang = row['language'] if row else normalize_lang(message.from_user.language_code)
    admin = message.from_user.id in app_data['admin_ids']
    await message.answer(tr(lang, 'unknown'), reply_markup=main_menu_kb(lang, admin=admin))
