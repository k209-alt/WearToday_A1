from __future__ import annotations

from urllib.parse import quote
from aiogram import Router, F
from aiogram.types import CallbackQuery
from ..texts import tr
from ..keyboards import share_weather_kb
from ..services.weather_service import get_weather_bundle, weather_desc
from ..services.recommendations import outfit_recommendation

router = Router()


async def get_user(db, user_id: int):
    cur = await db.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
    row = await cur.fetchone()
    await cur.close()
    return row


async def build_weather_text(user, data, lang: str):
    unit = user['unit'] or 'C'
    current = data.get('current', {})
    temp = float(current.get('temperature_2m', 0))
    feels = float(current.get('apparent_temperature', temp))
    humidity = current.get('relative_humidity_2m', '—')
    wind = current.get('wind_speed_10m', '—')
    precipitation = current.get('precipitation', 0)
    code = int(current.get('weather_code', 0))
    desc, emoji = weather_desc(code)
    advice = outfit_recommendation(temp if unit == 'C' else (temp - 32) * 5 / 9, lang)
    temp_suffix = 'F' if unit == 'F' else 'C'
    labels = {
        'ru': ['Температура', 'Ощущается как', 'Влажность', 'Ветер', 'Осадки'],
        'en': ['Temperature', 'Feels like', 'Humidity', 'Wind', 'Precipitation'],
        'uz': ['Harorat', 'His qilinadi', 'Namlik', 'Shamol', 'Yog‘ingarchilik'],
    }
    l = labels.get(lang, labels['en'])
    return '\n'.join([
        f"{emoji} {desc}",
        f"{l[0]}: {temp}°{temp_suffix}",
        f"{l[1]}: {feels}°{temp_suffix}",
        f"{l[2]}: {humidity}%",
        f"{l[3]}: {wind} km/h",
        f"{l[4]}: {precipitation} mm",
        '',
        advice,
    ])


async def build_forecast_text(user, data, lang: str):
    unit = user['unit'] or 'C'
    hourly = data.get('hourly', {})
    times = hourly.get('time', [])
    temps = hourly.get('temperature_2m', [])
    codes = hourly.get('weather_code', [])
    temp_suffix = 'F' if unit == 'F' else 'C'
    out = []
    for i in range(min(24, len(times))):
        code = int(codes[i]) if i < len(codes) else 0
        desc, emoji = weather_desc(code)
        t = times[i][-5:]
        out.append(f"{emoji} {t} | {desc} | {temps[i]}°{temp_suffix}")
    advice_temp = float(temps[0]) if temps else 0.0
    advice = outfit_recommendation(advice_temp if unit == 'C' else (advice_temp - 32) * 5 / 9, lang)
    return '\n'.join(out) + f"\n\n{advice}"


@router.callback_query(F.data == 'menu:now')
async def now_weather(callback: CallbackQuery, db, app_data):
    user = await get_user(db, callback.from_user.id)
    if not user or user['latitude'] is None:
        await callback.answer('No location set', show_alert=True)
        return
    lang = user['language'] or 'en'
    data = await get_weather_bundle(app_data['session'], user['latitude'], user['longitude'], user['unit'] or 'C')
    text = await build_weather_text(user, data, lang)
    share_url = f"https://t.me/share/url?url=https://t.me/{app_data['bot_username']}&text={quote(text)}"
    await callback.message.answer(tr(lang, 'weather_now_title') + '\n\n' + text + f"\n\n{tr(lang, 'share_prefix')} @{app_data['bot_username']}", reply_markup=share_weather_kb(share_url, lang))
    await callback.answer()


@router.callback_query(F.data == 'menu:forecast')
async def forecast_24h(callback: CallbackQuery, db, app_data):
    user = await get_user(db, callback.from_user.id)
    if not user or user['latitude'] is None:
        await callback.answer('No location set', show_alert=True)
        return
    lang = user['language'] or 'en'
    data = await get_weather_bundle(app_data['session'], user['latitude'], user['longitude'], user['unit'] or 'C')
    text = await build_forecast_text(user, data, lang)
    share_url = f"https://t.me/share/url?url=https://t.me/{app_data['bot_username']}&text={quote(text)}"
    await callback.message.answer(tr(lang, 'forecast_title') + '\n\n' + text + f"\n\n{tr(lang, 'share_prefix')} @{app_data['bot_username']}", reply_markup=share_weather_kb(share_url, lang))
    await callback.answer()
