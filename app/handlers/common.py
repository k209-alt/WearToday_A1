from __future__ import annotations

from aiogram.types import CallbackQuery, Message
from ..texts import tr
from ..keyboards import main_menu_kb
from ..services.localization import normalize_lang


async def send_menu(message: Message, lang: str, admin: bool = False, text_key: str = 'main_menu'):
    await message.answer(tr(lang, text_key), reply_markup=main_menu_kb(lang, admin=admin))


async def edit_or_answer(callback: CallbackQuery, text: str, reply_markup=None):
    try:
        if callback.message:
            await callback.message.edit_text(text, reply_markup=reply_markup)
        else:
            await callback.bot.send_message(callback.from_user.id, text, reply_markup=reply_markup)
        await callback.answer()
        return True
    except Exception:
        try:
            if callback.message:
                await callback.message.answer(text, reply_markup=reply_markup)
            else:
                await callback.bot.send_message(callback.from_user.id, text, reply_markup=reply_markup)
            await callback.answer()
            return True
        except Exception:
            return False
