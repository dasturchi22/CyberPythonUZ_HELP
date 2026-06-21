from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from config import GROUP_ID
import aiosqlite
import datetime

async def send_daily_stats(bot: Bot):
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    from database import DB_PATH
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users WHERE joined_date = ?", (today,)) as c: new_users = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE date = ? AND type='ban'", (today,)) as c: bans = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE date = ? AND type='mute'", (today,)) as c: mutes = (await c.fetchone())[0]
        async with db.execute("""
            SELECT user_id, COUNT(id) as cnt FROM messages 
            WHERE date LIKE ? GROUP BY user_id ORDER BY cnt DESC LIMIT 1
        """, (f"{today}%",)) as cursor:
            top_row = await cursor.fetchone()
            top_user = f"`{top_row[0]}` ({top_row[1]} ta xabar)" if top_row else "Hech kim"

    report = (
        f"📝 **Kunlik guruh statistikasi ({today}):**\n\n"
        f"👥 Yangi a'zolar: {new_users}\n"
        f"🚷 Ban qilinganlar: {bans}\n"
        f"🔇 Mute etilganlar: {mutes}\n"
        f"🏆 Bugungi TOP foydalanuvchi: {top_user}"
    )
    await bot.send_message(chat_id=GROUP_ID, text=report, parse_mode="Markdown")

def setup_scheduler(bot: Bot):
    scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")
    scheduler.add_job(send_daily_stats, "cron", hour=0, minute=0, args=[bot])
    scheduler.start()
