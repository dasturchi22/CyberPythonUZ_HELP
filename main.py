import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TOKEN
from database import init_db
from middlewares.activity_middleware import ActivityAndFilterMiddleware
from handlers import admin, group, stats
from utils.scheduler import setup_scheduler

logging.basicConfig(level=logging.INFO)

async def main():
    await init_db()
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    dp.message.middleware(ActivityAndFilterMiddleware())
    dp.include_router(admin.router)
    dp.include_router(group.router)
    dp.include_router(stats.router)

    setup_scheduler(bot)
    logging.info("CyberPythonUZ Bot muvaffaqiyatli ishga tushdi!")
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi.")
