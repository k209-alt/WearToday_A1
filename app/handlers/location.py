from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message
from ..texts import tr
from ..keyboards import main_menu_kb
from ..services.localization import normalize_lang
from ..services.weather_service import reverse_geocode
from .alarm import schedule_user_alarm

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


@router.message(F.location)
async def location_handler(message: Message, db, app_data):
    lat = message.location.latitude
    lon = message.location.longitude
    row = await get_user(db, message.from_user.id)
    lang = row['language'] if row else normalize_lang(message.from_user.language_code)
    location_name = await reverse_geocode(app_data['session'], lat, lon, lang)
    await db.execute(
        """
        INSERT INTO users (user_id, username, full_name, language, latitude, longitude, location_name, timezone, auto_language)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
        ON CONFLICT(user_id) DO UPDATE SET
            username=excluded.username,
            full_name=excluded.full_name,
            language=COALESCE(users.language, excluded.language),
            latitude=excluded.latitude,
            longitude=excluded.longitude,
            location_name=excluded.location_name,
            timezone=excluded.timezone,
            updated_at=CURRENT_TIMESTAMP
        """,
        (message.from_user.id, message.from_user.username, message.from_user.full_name or '', lang, lat, lon, location_name, None),
    )
    await db.commit()
    # fetch timezone from forecast
    from ..services.weather_service import get_weather_bundle
    bundle = await get_weather_bundle(app_data['session'], lat, lon, row['unit'] if row and row['unit'] else 'C') if row else await get_weather_bundle(app_data['session'], lat, lon, 'C')
    tz = bundle.get('timezone', 'UTC')
    await db.execute('UPDATE users SET timezone=?, updated_at=CURRENT_TIMESTAMP WHERE user_id=?', (tz, message.from_user.id))
    await db.commit()
    await schedule_user_alarm(message.bot, app_data, message.from_user.id)
    admin = message.from_user.id in app_data['admin_ids']
    await message.answer(tr(lang, 'location_saved'), reply_markup=main_menu_kb(lang, admin=admin))
