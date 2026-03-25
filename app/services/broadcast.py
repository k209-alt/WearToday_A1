from __future__ import annotations

import json
from aiogram import Bot
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from ..db import execute, fetchone


def build_buttons(raw: str | None) -> InlineKeyboardMarkup | None:
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except Exception:
        return None
    if not data:
        return None
    builder = InlineKeyboardBuilder()
    count = 0
    for row in data:
        text = (row or {}).get('text')
        url = (row or {}).get('url')
        if text and url:
            builder.button(text=text, url=url)
            count += 1
    if count == 0:
        return None
    builder.adjust(1)
    return builder.as_markup()


def parse_button_lines(text: str) -> list[dict[str, str]]:
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or '|' not in line:
            continue
        left, right = line.split('|', 1)
        left = left.strip()
        right = right.strip()
        if left and right:
            out.append({'text': left, 'url': right})
    return out


async def get_active_broadcast(db) -> dict | None:
    row = await fetchone(db, "SELECT * FROM broadcasts WHERE status='active' ORDER BY id DESC LIMIT 1")
    return dict(row) if row else None


async def has_delivery(db, broadcast_id: int, user_id: int) -> bool:
    row = await fetchone(db, 'SELECT 1 FROM broadcast_deliveries WHERE broadcast_id=? AND user_id=?', (broadcast_id, user_id))
    return row is not None


async def mark_delivery(db, broadcast_id: int, user_id: int) -> None:
    await execute(db, 'INSERT OR IGNORE INTO broadcast_deliveries (broadcast_id, user_id) VALUES (?, ?)', (broadcast_id, user_id))


async def send_broadcast(bot: Bot, user_id: int, broadcast: dict, lang: str) -> None:
    text = broadcast.get(f'text_{lang}') or broadcast.get('text_en') or ''
    buttons = build_buttons(broadcast.get(f'buttons_{lang}') or broadcast.get('buttons_en'))
    media_type = broadcast.get('media_type')
    file_id = broadcast.get('file_id')

    if media_type == 'photo' and file_id:
        await bot.send_photo(user_id, file_id, caption=text, reply_markup=buttons)
    elif media_type == 'video' and file_id:
        await bot.send_video(user_id, file_id, caption=text, reply_markup=buttons)
    elif media_type == 'animation' and file_id:
        await bot.send_animation(user_id, file_id, caption=text, reply_markup=buttons)
    else:
        await bot.send_message(user_id, text, reply_markup=buttons)
