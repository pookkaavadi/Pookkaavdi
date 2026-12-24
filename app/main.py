import asyncio
import logging
import uvicorn
from aiogram import Bot, Dispatcher
from app.config import settings, validate_settings
from app.db import connect, close, db
from app.handlers.customer import router as customer_router
from app.handlers.admin import router as admin_router
from app.web import app as web_app

async def run_bots():
    customer_bot = Bot(settings.bot_token)
    admin_bot = Bot(settings.admin_bot_token)
    customer_dp = Dispatcher()
    admin_dp = Dispatcher()
    customer_dp.include_router(customer_router)
    admin_dp.include_router(admin_router)
    try:
        await asyncio.gather(
            customer_dp.start_polling(customer_bot, handle_signals=False),
            admin_dp.start_polling(admin_bot, handle_signals=False),
        )
    finally:
        await customer_bot.session.close()
        await admin_bot.session.close()

async def main():
    validate_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
    await connect(settings.mongo_uri, settings.db_name)
    server = uvicorn.Server(uvicorn.Config(web_app, host="0.0.0.0", port=settings.port, log_level="info"))
    try:
        await asyncio.gather(run_bots(), server.serve())
    finally:
        await close()

if __name__ == "__main__":
    asyncio.run(main())
