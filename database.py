import aiosqlite
import datetime

DB_PATH = "cyberpython.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                joined_date TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                chat_id INTEGER,
                date TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS warnings (
                user_id INTEGER PRIMARY KEY,
                count INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sanctions (
                user_id INTEGER,
                type TEXT,
                date TEXT
            )
        """)
        await db.commit()

async def add_user(user_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username, full_name, joined_date) VALUES (?, ?, ?, ?)",
            (user_id, username, full_name, date_str)
        )
        await db.commit()

async def log_message(user_id: int, chat_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        await db.execute("INSERT INTO messages (user_id, chat_id, date) VALUES (?, ?, ?)", (user_id, chat_id, now))
        await db.commit()

async def get_warns(user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT count FROM warnings WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def set_warns(user_id: int, count: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO warnings (user_id, count) VALUES (?, ?)",
            (user_id, count)
        )
        await db.commit()

async def log_sanction(user_id: int, sanction_type: str):
    async with aiosqlite.connect(DB_PATH) as db:
        now = datetime.datetime.now().strftime("%Y-%m-%d")
        await db.execute("INSERT INTO sanctions (user_id, type, date) VALUES (?, ?, ?)", (user_id, sanction_type, now))
        await db.commit()
