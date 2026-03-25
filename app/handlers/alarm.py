from __future__ import annotations

from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..keyboards import alarm_hours_kb, main_menu_kb, share_weather_kb
from ..texts import tr
from .common import edit_or_answer

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.callback_query(F.data == 'menu:alarm')
async def alarm_menu(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await edit_or_answer(callback, tr(lang, 'ask_alarm_time'), alarm_hours_kb())


@router.callback_query(F.data.startswith('alarm:set:'))
async def alarm_set(callback: CallbackQuery, db, app_data):
    hour = int(callback.data.split(':')[-1])
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await db.execute('UPDATE users SET alarm_hour=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (hour, callback.from_user.id))
    await db.commit()
    await schedule_user_alarm(callback.bot, app_data, callback.from_user.id)
    await edit_or_answer(callback, tr(lang, 'alarm_set', time=f'{hour:02d}:00'), main_menu_kb(lang, admin=callback.from_user.id in app_data['admin_ids']))


@router.callback_query(F.data == 'alarm:disable')
async def alarm_disable(callback: CallbackQuery, db, app_data):
    row = await get_user(db, callback.from_user.id)
    lang = row['language'] if row else 'en'
    await db.execute('UPDATE users SET alarm_hour=NULL, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (callback.from_user.id,))
    await db.commit()
    await remove_user_alarm(callback.bot, app_data, callback.from_user.id)
    await edit_or_answer(callback, tr(lang, 'alarm_disabled'), main_menu_kb(lang, admin=callback.from_user.id in app_data['admin_ids']))


async def schedule_user_alarm(bot, app_data, user_id: int):
    scheduler = app_data['scheduler']
    db = app_data['db']
    cur = await db.execute('SELECT alarm_hour, timezone FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    if not row or row['alarm_hour'] is None:
        return
    hour = int(row['alarm_hour'])
    tz = row['timezone'] or 'UTC'
    job_id = f'alarm_{user_id}'
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    scheduler.add_job(
        send_alarm_job,
        'cron',
        hour=hour,
        minute=0,
        timezone=tz,
        id=job_id,
        args=[bot, app_data, user_id],
        replace_existing=True,
    )


async def remove_user_alarm(bot, app_data, user_id: int):
    job_id = f'alarm_{user_id}'
    if app_data['scheduler'].get_job(job_id):
        app_data['scheduler'].remove_job(job_id)


async def send_alarm_job(bot, app_data, user_id: int):
    db = app_data['db']
    session = app_data['session']
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    user = await cur.fetchone()
    await cur.close()
    if not user or user['latitude'] is None or user['longitude'] is None:
        return
    from ..services.weather_service import get_weather_bundle, weather_desc
    from ..services.recommendations import outfit_recommendation
    from ..services.broadcast import get_active_broadcast, has_delivery, mark_delivery, send_broadcast
    from urllib.parse import quote

    lang = user['language'] or 'en'
    unit = user['unit'] or 'C'
    data = await get_weather_bundle(session, user['latitude'], user['longitude'], unit)
    current = data.get('current', {})
    hourly = data.get('hourly', {})
    times = hourly.get('time', [])
    temps = hourly.get('temperature_2m', [])
    codes = hourly.get('weather_code', [])
    target = []
    for i in range(min(24, len(times))):
        code = int(codes[i]) if i < len(codes) else int(current.get('weather_code', 0))
        desc, emoji = weather_desc(code)
        target.append(f"{times[i][-5:]} | {emoji} {desc} | {temps[i]}°{'F' if unit == 'F' else 'C'}")
    temp_current = float(current.get('temperature_2m', 0))
    advice = outfit_recommendation(temp_current if unit == 'C' else (temp_current - 32) * 5 / 9, lang)
    text = f"{tr(lang, 'alarm_weather_prefix')}\n\n" + '\n'.join(target) + f"\n\n{advice}"
    share_url = f"https://t.me/share/url?url=https://t.me/{app_data['bot_username']}&text={quote(text)}"
    await bot.send_message(user_id, text, reply_markup=share_weather_kb(share_url, lang))
    broadcast = await get_active_broadcast(db)
    if broadcast and not await has_delivery(db, broadcast['id'], user_id):
        await send_broadcast(bot, user_id, broadcast, lang)
        await mark_delivery(db, broadcast['id'], user_id)
