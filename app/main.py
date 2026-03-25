from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from aiohttp import web, ClientSession
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .config import load_config
from .db import init_db, connect
from .handlers.start import router as start_router
from .handlers.menu import router as menu_router
from .handlers.settings import router as settings_router
from .handlers.alarm import router as alarm_router
from .handlers.weather import router as weather_router
from .handlers.admin import router as admin_router
from .handlers.location import router as location_router
from .handlers.fallback import router as fallback_router


def build_app() -> tuple[web.Application, Bot, Dispatcher, AsyncIOScheduler, dict]:
    cfg = load_config()
    if not cfg.bot_token:
        raise RuntimeError('BOT_TOKEN is missing')
    bot = Bot(cfg.bot_token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(start_router)
    dp.include_router(location_router)
    dp.include_router(menu_router)
    dp.include_router(settings_router)
    dp.include_router(alarm_router)
    dp.include_router(weather_router)
    dp.include_router(admin_router)
    dp.include_router(fallback_router)
    scheduler = AsyncIOScheduler(timezone='UTC')
    app = web.Application()
    app['config'] = cfg
    app['bot'] = bot
    app['dp'] = dp
    app['scheduler'] = scheduler
    app['db_path'] = cfg.database_path
    app['admin_ids'] = cfg.admin_ids
    app['bot_username'] = cfg.bot_username
    return app, bot, dp, scheduler, {'admin_ids': cfg.admin_ids, 'scheduler': scheduler, 'db': None, 'session': None, 'bot_username': cfg.bot_username, 'bot': bot}


async def hourly_alerts(app_data: dict):
    db = app_data['db']
    session = app_data['session']
    bot = app_data['bot']
    cur = await db.execute('SELECT * FROM users WHERE alerts_enabled=1 AND latitude IS NOT NULL AND longitude IS NOT NULL')
    users = await cur.fetchall(); await cur.close()
    from .services.weather_service import get_weather_bundle, classify_alert, PRECIP_CODES
    from .services.broadcast import get_active_broadcast, has_delivery, mark_delivery, send_broadcast
    for user in users:
        try:
            data = await get_weather_bundle(session, user['latitude'], user['longitude'], user['unit'] or 'C')
            hourly = data.get('hourly', {})
            times = hourly.get('time', [])
            temps = hourly.get('temperature_2m', [])
            codes = hourly.get('weather_code', [])
            if len(times) < 2 or len(temps) < 2 or len(codes) < 2:
                continue
            current_temp = float(temps[0])
            next_temp = float(temps[1])
            current_code = int(codes[0])
            next_code = int(codes[1])
            event = classify_alert(current_temp, next_temp, current_code, next_code)
            if not event:
                continue
            now_utc = datetime.now(timezone.utc)
            if user['last_warning_key']:
                try:
                    last_event = user['last_warning_key'].split(':')[-1]
                except Exception:
                    last_event = None
                if last_event == event and user['last_warning_at']:
                    try:
                        last_dt = datetime.fromisoformat(user['last_warning_at'].replace('Z', '+00:00'))
                        if last_dt.tzinfo is None:
                            last_dt = last_dt.replace(tzinfo=timezone.utc)
                        if now_utc - last_dt < timedelta(hours=2):
                            continue
                    except Exception:
                        pass
            current_is_bad = current_code in PRECIP_CODES
            next_is_bad = next_code in PRECIP_CODES
            if next_is_bad and not current_is_bad:
                alert_text = '⚠️ Precipitation is expected in about 1 hour.'
            elif event == 'cooldown':
                alert_text = f"⚠️ Temperature may drop by about {abs(next_temp - current_temp):.0f}° soon."
            elif event == 'warmup':
                alert_text = f"⚠️ Temperature may rise by about {abs(next_temp - current_temp):.0f}° soon."
            else:
                continue
            await bot.send_message(user['user_id'], alert_text)
            await db.execute('UPDATE users SET last_warning_key=?, last_warning_at=CURRENT_TIMESTAMP WHERE user_id=?', (f"{times[1]}:{event}", user['user_id']))
            await db.commit()
        except Exception:
            continue


async def daily_jobs(app_data: dict):
    db = app_data['db']
    scheduler = app_data['scheduler']
    cur = await db.execute('SELECT user_id, alarm_hour, timezone FROM users WHERE alarm_hour IS NOT NULL')
    users = await cur.fetchall(); await cur.close()
    bot = app_data['bot']
    for user in users:
        job_id = f"alarm_{user['user_id']}"
        if scheduler.get_job(job_id):
            scheduler.remove_job(job_id)
        from .handlers.alarm import send_alarm_job
        scheduler.add_job(
            send_alarm_job,
            'cron',
            hour=int(user['alarm_hour']),
            minute=0,
            timezone=user['timezone'] or 'UTC',
            id=job_id,
            args=[bot, app_data, user['user_id']],
            replace_existing=True,
        )


async def on_startup(app: web.Application):
    cfg = app['config']
    bot: Bot = app['bot']
    dp: Dispatcher = app['dp']
    scheduler: AsyncIOScheduler = app['scheduler']
    await init_db(cfg.database_path)
    session = ClientSession()
    db = await connect(cfg.database_path)
    app['db'] = db
    app['session'] = session
    me = await bot.get_me()
    bot_username = cfg.bot_username or me.username or 'bot'
    app['bot_username'] = bot_username
    app_data = {'admin_ids': cfg.admin_ids, 'scheduler': scheduler, 'db': db, 'session': session, 'bot_username': bot_username, 'bot': bot}
    app['app_data'] = app_data
    dp['admin_ids'] = cfg.admin_ids
    dp['scheduler'] = scheduler
    dp['db'] = db
    dp['session'] = session
    dp['bot_username'] = bot_username
    dp['bot'] = bot
    await daily_jobs(app_data)
    scheduler.add_job(hourly_alerts, 'cron', minute=0, kwargs={'app_data': app_data}, id='hourly_alerts', replace_existing=True)
    scheduler.start()
    if cfg.webhook_url:
        await bot.set_webhook(cfg.webhook_url)
        handler = SimpleRequestHandler(dispatcher=dp, bot=bot)
        handler.register(app, path=cfg.webhook_path)
    else:
        await bot.delete_webhook(drop_pending_updates=True)
        asyncio.create_task(dp.start_polling(bot, db=db, app_data=app_data))


async def on_cleanup(app: web.Application):
    if app.get('scheduler'):
        app['scheduler'].shutdown(wait=False)
    if app.get('session'):
        await app['session'].close()
    if app.get('db'):
        await app['db'].close()
    if app.get('bot'):
        try:
            await app['bot'].session.close()
        except Exception:
            pass


def root_handler(request: web.Request):
    bot_username = request.app.get('bot_username') or request.app['config'].bot_username or 'your_bot'
    html = f"""
    <html>
      <head><title>Weather bot</title></head>
      <body style="font-family: sans-serif; padding: 24px;">
        <h2>Weather bot</h2>
        <p>Bot is running.</p>
        <p><a href="https://t.me/{bot_username}">Open bot</a></p>
      </body>
    </html>
    """
    return web.Response(text=html, content_type='text/html')


def create_app() -> web.Application:
    app, bot, dp, scheduler, app_data = build_app()
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    app.router.add_get('/', root_handler)
    return app


def main():
    cfg = load_config()
    web.run_app(create_app(), host=cfg.host, port=cfg.port)


if __name__ == '__main__':
    main()
