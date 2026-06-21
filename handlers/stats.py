from aiogram import Router, types
from aiogram.filters import Command, CommandObject
import aiosqlite
import datetime
from database import DB_PATH, get_warns

router = Router()

@router.message(Command("yangiliklar"))
async def group_news(message: types.Message):
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as c: total_users = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM messages WHERE date LIKE ?", (f"{today}%",)) as c: today_msgs = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE type='mute'") as c: total_mutes = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE type='ban'") as c: total_bans = (await c.fetchone())[0]

    text = (
        f"📊 **Guruh Statistikasi:**\n\n"
        f"👥 Jami a'zolar: {total_users}\n"
        f"✉️ Bugungi xabarlar: {today_msgs}\n"
        f"🔇 Mute olganlar: {total_mutes}\n"
        f"🚷 Ban olganlar: {total_bans}"
    )
    await message.answer(text, parse_mode="Markdown")

@router.message(Command("top"))
async def top_users(message: types.Message):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT user_id, COUNT(id) as msg_count FROM messages 
            GROUP BY user_id ORDER BY msg_count DESC LIMIT 10
        """) as cursor:
            rows = await cursor.fetchall()

    text = "🏆 **TOP 10 Faol foydalanuvchilar:**\n\n"
    for idx, row in enumerate(rows, 1):
        text += f"{idx}. ID: `{row[0]}` — {row[1]} ta xabar\n"
    await message.answer(text, parse_mode="Markdown")

@router.message(Command("aktivemas"))
async def inactive_users(message: types.Message):
    limit_date = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("""
            SELECT user_id FROM users WHERE user_id NOT IN (
                SELECT DISTINCT user_id FROM messages WHERE date > ?
            ) LIMIT 20
        """, (limit_date,)) as cursor:
            rows = await cursor.fetchall()

    text = "💤 **30 kun ichida yozmaganlar:**\n\n"
    for row in rows: text += f"▪️ ID: `{row[0]}`\n"
    if not rows: text += "Hamma faol!"
    await message.answer(text, parse_mode="Markdown")

@router.message(Command("userinfo"))
async def user_info(message: types.Message, command: CommandObject):
    target_id = message.reply_to_message.from_user.id if message.reply_to_message else message.from_user.id
    if command.args and command.args.isdigit(): target_id = int(command.args)

    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM messages WHERE user_id = ?", (target_id,)) as c: msgs = (await c.fetchone())[0]
        async with db.execute("SELECT joined_date FROM users WHERE user_id = ?", (target_id,)) as c:
            row = await c.fetchone()
            joined = row[0] if row else "Noma'lum"
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE user_id = ? AND type='mute'", (target_id,)) as c: mutes = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM sanctions WHERE user_id = ? AND type='ban'", (target_id,)) as c: bans = (await c.fetchone())[0]

    warns = await get_warns(target_id)
    text = (
        f"👤 **Foydalanuvchi ma'lumotlari:**\n\n"
        f"▪️ ID: `{target_id}`\n"
        f"⚠️ Ogohlantirishlar: {warns}/5\n"
        f"🔇 Mute soni: {mutes}\n"
        f"🚷 Ban soni: {bans}\n"
        f"✉️ Xabarlar soni: {msgs}\n"
        f"📅 Qo'shilgan sana: {joined}"
    )
    await message.answer(text, parse_mode="Markdown")
