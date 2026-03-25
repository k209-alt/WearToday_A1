from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from ..keyboards import main_menu_kb, settings_kb, admin_kb
from ..texts import tr
from .common import edit_or_answer

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


async def set_menu_message_id(db, user_id: int, message_id: int | None):
    await db.execute('UPDATE users SET menu_message_id=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (message_id, user_id))
    await db.commit()


@router.callback_query(F.data == 'menu:home')
async def menu_home(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    admin = callback.from_user.id in app_data['admin_ids']
    await edit_or_answer(callback, tr(lang, 'main_menu'), main_menu_kb(lang, admin=admin))


@router.callback_query(F.data == 'menu:settings')
async def menu_settings(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await edit_or_answer(callback, tr(lang, 'btn_settings'), settings_kb(lang))


@router.callback_query(F.data == 'menu:admin')
async def menu_admin(callback: CallbackQuery, db, app_data):
    if callback.from_user.id not in app_data['admin_ids']:
        await callback.answer(tr('en', 'admin_only'), show_alert=True)
        return
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await edit_or_answer(callback, tr(lang, 'admin_menu'), admin_kb(lang))

