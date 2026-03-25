from __future__ import annotations

from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..keyboards import settings_kb, alerts_kb, units_kb, language_kb, location_request_kb
from ..texts import tr
from .common import edit_or_answer

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.callback_query(F.data == 'settings:back')
async def settings_back(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await edit_or_answer(callback, tr(lang, 'btn_settings'), settings_kb(lang))


@router.callback_query(F.data == 'settings:location')
async def settings_location(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await db.execute('UPDATE users SET latitude=NULL, longitude=NULL, location_name=NULL, timezone=NULL, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (callback.from_user.id,))
    await db.commit()
    await callback.message.answer(tr(lang, 'location_changed'), reply_markup=location_request_kb(lang))
    await callback.answer()


@router.callback_query(F.data == 'settings:language')
async def settings_language(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await edit_or_answer(callback, tr(lang, 'choose_language'), language_kb())


@router.callback_query(F.data.startswith('settings:lang:'))
async def settings_lang_set(callback: CallbackQuery, db, app_data):
    new_lang = callback.data.split(':')[-1]
    await db.execute('UPDATE users SET language=?, auto_language=0, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (new_lang, callback.from_user.id))
    await db.commit()
    await edit_or_answer(callback, tr(new_lang, 'language_saved'), settings_kb(new_lang))


@router.callback_query(F.data == 'settings:alerts')
async def settings_alerts(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    enabled = bool(row['alerts_enabled']) if row else True
    await edit_or_answer(callback, tr(lang, 'btn_alerts'), alerts_kb(lang, enabled))


@router.callback_query(F.data.startswith('settings:alerts:'))
async def settings_alerts_set(callback: CallbackQuery, db, app_data):
    value = callback.data.split(':')[-1]
    enabled = 1 if value == 'on' else 0
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await db.execute('UPDATE users SET alerts_enabled=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (enabled, callback.from_user.id))
    await db.commit()
    text = tr(lang, 'alerts_enabled') if enabled else tr(lang, 'alerts_disabled')
    await edit_or_answer(callback, text, settings_kb(lang))


@router.callback_query(F.data == 'settings:units')
async def settings_units(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    unit = row['unit'] if row else 'C'
    await edit_or_answer(callback, tr(lang, 'btn_units'), units_kb(lang, unit))


@router.callback_query(F.data.startswith('settings:unit:'))
async def settings_unit_set(callback: CallbackQuery, db, app_data):
    unit = callback.data.split(':')[-1]
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await db.execute('UPDATE users SET unit=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (unit, callback.from_user.id))
    await db.commit()
    await edit_or_answer(callback, tr(lang, 'unit_saved'), units_kb(lang, unit))
