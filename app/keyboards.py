from __future__ import annotations

from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from .texts import tr


def location_request_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=tr(lang, 'send_location_button'), request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
        selective=True,
    )


def main_menu_kb(lang: str, admin: bool = False) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=tr(lang, 'btn_now'), callback_data='menu:now')
    b.button(text=tr(lang, 'btn_24h'), callback_data='menu:forecast')
    b.button(text=tr(lang, 'btn_settings'), callback_data='menu:settings')
    b.button(text=tr(lang, 'btn_alarm'), callback_data='menu:alarm')
    if admin:
        b.button(text=tr(lang, 'btn_admin'), callback_data='menu:admin')
        b.adjust(1, 1, 1, 1, 1)
    else:
        b.adjust(1, 1, 1, 1)
    return b.as_markup()


def settings_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=tr(lang, 'btn_change_location'), callback_data='settings:location')
    b.button(text=tr(lang, 'btn_change_language'), callback_data='settings:language')
    b.button(text=f"{tr(lang, 'btn_alerts')}", callback_data='settings:alerts')
    b.button(text=f"{tr(lang, 'btn_units')}", callback_data='settings:units')
    b.button(text=tr(lang, 'btn_back'), callback_data='menu:home')
    b.adjust(1, 1, 1, 1, 1)
    return b.as_markup()


def alerts_kb(lang: str, enabled: bool) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=tr(lang, 'btn_on') if not enabled else '✅ ON', callback_data='settings:alerts:on')
    b.button(text=tr(lang, 'btn_off') if enabled else '✅ OFF', callback_data='settings:alerts:off')
    b.button(text=tr(lang, 'btn_back'), callback_data='settings:back')
    b.adjust(2, 1)
    return b.as_markup()


def units_kb(lang: str, unit: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text='✅ C' if unit == 'C' else tr(lang, 'btn_c'), callback_data='settings:unit:C')
    b.button(text='✅ F' if unit == 'F' else tr(lang, 'btn_f'), callback_data='settings:unit:F')
    b.button(text=tr(lang, 'btn_back'), callback_data='settings:back')
    b.adjust(2, 1)
    return b.as_markup()


def language_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text='Русский', callback_data='settings:lang:ru')
    b.button(text='English', callback_data='settings:lang:en')
    b.button(text='O‘zbek', callback_data='settings:lang:uz')
    b.button(text='⬅️', callback_data='settings:back')
    b.adjust(3, 1)
    return b.as_markup()


def alarm_hours_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for h in range(24):
        b.button(text=f'{h:02d}:00', callback_data=f'alarm:set:{h}')
    b.button(text='❌', callback_data='alarm:disable')
    b.adjust(4, 4, 4, 4, 4, 4, 1)
    return b.as_markup()


def admin_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=tr(lang, 'stats'), callback_data='admin:stats')
    b.button(text=tr(lang, 'broadcast'), callback_data='admin:broadcast')
    b.button(text=tr(lang, 'btn_back'), callback_data='menu:home')
    b.adjust(1, 1, 1)
    return b.as_markup()


def confirm_kb(lang: str, yes: str, no: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=yes, callback_data='broadcast:confirm')
    b.button(text=no, callback_data='broadcast:cancel')
    b.adjust(2)
    return b.as_markup()


def share_weather_kb(url: str, lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text=tr(lang, 'btn_share'), url=url)
    return b.as_markup()
