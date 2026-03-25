# Weather bot

Async Telegram weather bot with auto-localization, SQLite, webhook support, alarms, hourly alerts and admin broadcast.

## Run locally
1. Copy `.env.example` to `.env`
2. Fill values
3. Install dependencies
4. Run `python -m app.main`

## Deploy
Use Render as a web service. Set `WEBHOOK_URL` to your Render public URL + `/webhook`.
