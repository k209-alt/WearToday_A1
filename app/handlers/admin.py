from __future__ import annotations

import asyncio
import json
from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery
from ..texts import tr
from ..keyboards import admin_kb, confirm_kb, main_menu_kb
from ..services.broadcast import parse_button_lines, send_broadcast, mark_delivery
from .common import edit_or_answer

router = Router()


class BroadcastState(StatesGroup):
    media = State()
    text_ru = State()
    buttons_ru = State()
    text_en = State()
    buttons_en = State()
    text_uz = State()
    buttons_uz = State()
    preview = State()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.callback_query(F.data == 'admin:stats')
async def admin_stats(callback: CallbackQuery, db, app_data):
    if callback.from_user.id not in app_data['admin_ids']:
        await callback.answer(tr('en', 'admin_only'), show_alert=True)
        return
    cur = await db.execute('SELECT COUNT(*) AS c FROM users')
    total = (await cur.fetchone())['c']; await cur.close()
    cur = await db.execute('SELECT language, COUNT(*) AS c FROM users GROUP BY language')
    langs = await cur.fetchall(); await cur.close()
    cur = await db.execute('SELECT COUNT(*) AS c FROM users WHERE alarm_hour IS NOT NULL')
    alarms = (await cur.fetchone())['c']; await cur.close()
    cur = await db.execute('SELECT COUNT(*) AS c FROM users WHERE alerts_enabled=1')
    alerts_on = (await cur.fetchone())['c']; await cur.close()
    cur = await db.execute('SELECT COUNT(*) AS c FROM users WHERE latitude IS NOT NULL AND longitude IS NOT NULL')
    with_location = (await cur.fetchone())['c']; await cur.close()
    cur = await db.execute('SELECT COUNT(*) AS c FROM users WHERE alarm_hour IS NULL')
    without_alarm = (await cur.fetchone())['c']; await cur.close()
    lang_lines = '\n'.join([f"{row['language']}: {row['c']}" for row in langs]) or '-'
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    text = (
        f"{tr(lang, 'stats_title')}\n\n"
        f"Users: {total}\n"
        f"With location: {with_location}\n"
        f"Alarms: {alarms}\n"
        f"Without alarm: {without_alarm}\n"
        f"Alerts ON: {alerts_on}\n\n"
        f"By language:\n{lang_lines}"
    )
    await edit_or_answer(callback, text, admin_kb(lang))


@router.callback_query(F.data == 'admin:broadcast')
async def admin_broadcast(callback: CallbackQuery, state: FSMContext, db, app_data):
    if callback.from_user.id not in app_data['admin_ids']:
        await callback.answer(tr('en', 'admin_only'), show_alert=True)
        return
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await state.clear()
    await state.update_data(draft={})
    await state.set_state(BroadcastState.media)
    await edit_or_answer(callback, tr(lang, 'broadcast_media'))


@router.message(StateFilter(BroadcastState.media))
async def broadcast_media(message: Message, state: FSMContext):
    data = await state.get_data()
    draft = data.get('draft', {})
    if message.text and message.text.strip() == '/skip':
        draft['media_type'] = None
        draft['file_id'] = None
    elif message.photo:
        draft['media_type'] = 'photo'
        draft['file_id'] = message.photo[-1].file_id
    elif message.video:
        draft['media_type'] = 'video'
        draft['file_id'] = message.video.file_id
    elif message.animation:
        draft['media_type'] = 'animation'
        draft['file_id'] = message.animation.file_id
    else:
        await message.answer('Send photo, video, gif or /skip.')
        return
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.text_ru)
    await message.answer('Введите текст для русского языка.')


@router.message(StateFilter(BroadcastState.text_ru))
async def broadcast_text_ru(message: Message, state: FSMContext):
    draft = (await state.get_data()).get('draft', {})
    draft['text_ru'] = message.text or ''
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.buttons_ru)
    await message.answer('Введите кнопки для русского. Или /skip.')


@router.message(StateFilter(BroadcastState.buttons_ru))
async def broadcast_buttons_ru(message: Message, state: FSMContext):
    draft = (await state.get_data()).get('draft', {})
    draft['buttons_ru'] = None if message.text and message.text.strip() == '/skip' else json.dumps(parse_button_lines(message.text or ''))
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.text_en)
    await message.answer('Введите text for English.')


@router.message(StateFilter(BroadcastState.text_en))
async def broadcast_text_en(message: Message, state: FSMContext):
    draft = (await state.get_data()).get('draft', {})
    draft['text_en'] = message.text or ''
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.buttons_en)
    await message.answer('Enter buttons for English. Or /skip.')


@router.message(StateFilter(BroadcastState.buttons_en))
async def broadcast_buttons_en(message: Message, state: FSMContext):
    draft = (await state.get_data()).get('draft', {})
    draft['buttons_en'] = None if message.text and message.text.strip() == '/skip' else json.dumps(parse_button_lines(message.text or ''))
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.text_uz)
    await message.answer('O‘zbek tili uchun matn kiriting.')


@router.message(StateFilter(BroadcastState.text_uz))
async def broadcast_text_uz(message: Message, state: FSMContext):
    draft = (await state.get_data()).get('draft', {})
    draft['text_uz'] = message.text or ''
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.buttons_uz)
    await message.answer("O'zbek tili uchun tugmalarni kiriting. Yoki /skip.")


@router.message(StateFilter(BroadcastState.buttons_uz))
async def broadcast_buttons_uz(message: Message, state: FSMContext, db, app_data):
    draft = (await state.get_data()).get('draft', {})
    draft['buttons_uz'] = None if message.text and message.text.strip() == '/skip' else json.dumps(parse_button_lines(message.text or ''))
    await state.update_data(draft=draft)
    await state.set_state(BroadcastState.preview)
    preview_lines = []
    for lang in ('ru', 'en', 'uz'):
        preview_text = draft.get(f'text_{lang}') or '-'
        buttons_raw = draft.get(f'buttons_{lang}')
        try:
            buttons = json.loads(buttons_raw) if buttons_raw else []
        except Exception:
            buttons = []
        preview_lines.append(f"[{lang}] {preview_text} | buttons: {len(buttons)}")
    row = await get_user(db, message.from_user.id)
    lang = row['language'] if row else 'en'
    await message.answer('Preview ready:\n' + '\n'.join(preview_lines), reply_markup=confirm_kb(lang, tr(lang, 'confirm'), tr(lang, 'cancel')))


@router.callback_query(F.data == 'broadcast:cancel', StateFilter(BroadcastState.preview))
async def broadcast_cancel(callback: CallbackQuery, state: FSMContext, db, app_data):
    await state.clear()
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await callback.message.answer('Cancelled.', reply_markup=main_menu_kb(lang, admin=callback.from_user.id in app_data['admin_ids']))
    await callback.answer()


async def _deliver_broadcast(bot, db, user, broadcast: dict):
    lang = user['language'] or 'en'
    try:
        await send_broadcast(bot, user['user_id'], broadcast, lang)
        await mark_delivery(db, broadcast['id'], user['user_id'])
    except Exception:
        return


@router.callback_query(F.data == 'broadcast:confirm', StateFilter(BroadcastState.preview))
async def broadcast_confirm(callback: CallbackQuery, state: FSMContext, db, app_data, bot):
    if callback.from_user.id not in app_data['admin_ids']:
        await callback.answer(tr('en', 'admin_only'), show_alert=True)
        return
    draft = (await state.get_data()).get('draft', {})
    await db.execute("UPDATE broadcasts SET status='inactive' WHERE status='active'")
    await db.execute(
        """
        INSERT INTO broadcasts (media_type, file_id, text_ru, text_en, text_uz, buttons_ru, buttons_en, buttons_uz, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
        """,
        (
            draft.get('media_type'), draft.get('file_id'),
            draft.get('text_ru'), draft.get('text_en'), draft.get('text_uz'),
            draft.get('buttons_ru'), draft.get('buttons_en'), draft.get('buttons_uz'),
        ),
    )
    await db.commit()
    cur = await db.execute('SELECT * FROM broadcasts WHERE status="active" ORDER BY id DESC LIMIT 1')
    broadcast_row = await cur.fetchone(); await cur.close()
    broadcast = dict(broadcast_row)
    cur = await db.execute('SELECT * FROM users')
    users = await cur.fetchall(); await cur.close()
    tasks = []
    for u in users:
        if u['alarm_hour'] is None:
            tasks.append(_deliver_broadcast(bot, db, u, broadcast))
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)
    await state.clear()
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await callback.message.answer(tr(lang, 'sent_to_users'), reply_markup=admin_kb(lang))
    await callback.answer()
