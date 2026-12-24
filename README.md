# Kallavedi

Telegram dual-bot video sharing and subscription platform. Built with Python 3.11+, aiogram 3, PyMongo Async, MongoDB Atlas and FastAPI.

## Included
- Separate Customer Bot and Admin Control Bot
- MongoDB collections and indexes initialized on startup
- Video catalog, search, categories, pagination, latest/popular lists
- Free usage quota (default 7 successful search/request actions)
- Telegram Stars (`XTR`) subscription invoices and idempotent payment recording
- Admin upload by Telegram `file_id`, metadata, categories/tags
- User status, premium/lifetime grants, subscription management
- FastAPI health endpoint for Render
- UTC timestamps, environment-based secrets, basic duplicate-update protection

## Important limitations in this starter release
- This is a working foundation, not a finished commercial service.
- The admin bot uses a simple text-driven workflow for metadata after receiving a video. Add stricter role management and operational review before public launch.
- Telegram Stars product/pricing rules and bot payment configuration should be verified in Telegram before launch.
- No video files are hosted by this application: Telegram `file_id` is stored and the bot sends the Telegram-hosted media.
- Search/browse quota is counted once per successful action, not once per returned video.
- Configure the admin Telegram ID before starting. Never commit `.env`.

## Setup
1. Install Python 3.11 or newer.
2. Create a MongoDB Atlas cluster and database user. Allow the deployment host to connect.
3. Copy `.env.example` to `.env` and fill in the values.
4. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```
5. Start locally:
   ```bash
   python -m app.main
   ```
6. Set the same environment variables in Render. The web service exposes `/health`.

## Environment variables
- `BOT_TOKEN`: customer bot token
- `ADMIN_BOT_TOKEN`: admin bot token
- `MONGO_URI`: MongoDB Atlas connection string
- `ADMIN_TELEGRAM_ID`: numeric Telegram user ID of the owner
- `DB_NAME`: database name (default `kallavedi`)
- `FREE_ACTION_LIMIT`: free successful actions (default `7`)
- `PREMIUM_PRICE_XTR`: subscription price in Telegram Stars (default `100`)
- `PREMIUM_DAYS`: subscription duration in days (default `30`)
- `PORT`: HTTP health server port (default `10000`)
- `LOG_LEVEL`: logging level (default `INFO`)

## Customer commands
`/start`, `/help`, `/search`, `/browse`, `/plans`, `/status`, `/premium`

Search with `/search keyword`. Browse categories with `/browse`. Buttons paginate results.

## Admin commands
`/start`, `/stats`, `/users`, `/videos`, `/grant`, `/revoke`, `/broadcast`

Send a video to the Admin Control Bot. It stores the Telegram file ID and prompts for a title. Then send the title, followed by an optional category and comma-separated tags.

`/grant TELEGRAM_ID lifetime` grants lifetime access.
`/grant TELEGRAM_ID 30` grants 30 days.
`/revoke TELEGRAM_ID` revokes premium/lifetime access.

## Deployment on Render
Create a Python web service using this repository:
- Build command: `pip install -r requirements.txt`
- Start command: `python -m app.main`
- Health check path: `/health`

The process runs both Telegram polling bots and the FastAPI health endpoint. For production scaling, run only one worker/instance unless you implement distributed polling locks and webhook deployment.

## Security notes
- Use separate bot tokens.
- Restrict admin bot commands by `ADMIN_TELEGRAM_ID`.
- Keep MongoDB credentials and bot tokens in Render environment variables.
- Use a strong MongoDB database password and restrict network access.
- Add backups, rate limits, moderation, audit review, and a privacy/retention policy before public release.
