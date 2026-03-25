from __future__ import annotations

import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

load_dotenv()


def _parse_admins(raw: str | None) -> List[int]:
    if not raw:
        return []
    out: List[int] = []
    for part in raw.split(','):
        part = part.strip()
        if part.isdigit():
            out.append(int(part))
    return out


@dataclass(slots=True)
class Config:
    bot_token: str
    bot_username: str
    admin_ids: list[int]
    webhook_url: str | None
    webhook_path: str
    host: str
    port: int
    database_path: str


def load_config() -> Config:
    return Config(
        bot_token=os.getenv('BOT_TOKEN', ''),
        bot_username=os.getenv('BOT_USERNAME', ''),
        admin_ids=_parse_admins(os.getenv('ADMIN_IDS')),
        webhook_url=os.getenv('WEBHOOK_URL') or None,
        webhook_path=os.getenv('WEBHOOK_PATH', '/webhook'),
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', '10000')),
        database_path=os.getenv('DATABASE_PATH', './data/weather.db'),
    )
