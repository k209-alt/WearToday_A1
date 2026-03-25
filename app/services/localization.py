from __future__ import annotations

SUPPORTED = {'ru', 'en', 'uz'}


def normalize_lang(language_code: str | None) -> str:
    if not language_code:
        return 'en'
    code = language_code.lower()
    if code.startswith('ru'):
        return 'ru'
    if code.startswith('uz'):
        return 'uz'
    return 'en'
