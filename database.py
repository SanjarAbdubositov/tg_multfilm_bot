# database.py
import aiosqlite
from config import DB_NAME


async def init_db():
    """Bazani va jadvallarni yaratish (bot birinchi marta ishga tushganda)"""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                joined_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                title TEXT,
                invite_link TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS cartoons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                genre TEXT,
                poster_file_id TEXT,
                video_file_id TEXT NOT NULL
            )
        """)
        await db.commit()


# ---------- USERS ----------

async def add_user(user_id: int, username: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()


async def get_all_user_ids():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT user_id FROM users")
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def get_users_count():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        row = await cursor.fetchone()
        return row[0]


# ---------- CHANNELS ----------

async def add_channel(chat_id: str, title: str, invite_link: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO channels (chat_id, title, invite_link) VALUES (?, ?, ?)",
            (chat_id, title, invite_link)
        )
        await db.commit()


async def remove_channel(channel_db_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM channels WHERE id = ?", (channel_db_id,))
        await db.commit()


async def get_all_channels():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT id, chat_id, title, invite_link FROM channels")
        rows = await cursor.fetchall()
        return rows


# ---------- CARTOONS ----------

async def add_cartoon(code, title, description, genre, poster_file_id, video_file_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            """INSERT INTO cartoons (code, title, description, genre, poster_file_id, video_file_id)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (code, title, description, genre, poster_file_id, video_file_id)
        )
        await db.commit()


async def get_cartoon_by_code(code: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT id, code, title, description, genre, poster_file_id, video_file_id FROM cartoons WHERE code = ?",
            (code,)
        )
        return await cursor.fetchone()


async def delete_cartoon_by_code(code: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("DELETE FROM cartoons WHERE code = ?", (code,))
        await db.commit()
        return cursor.rowcount > 0


async def get_all_cartoons(genre: str = None):
    async with aiosqlite.connect(DB_NAME) as db:
        if genre:
            cursor = await db.execute(
                "SELECT id, code, title FROM cartoons WHERE genre = ? ORDER BY id",
                (genre,)
            )
        else:
            cursor = await db.execute("SELECT id, code, title FROM cartoons ORDER BY id")
        return await cursor.fetchall()


async def get_all_genres():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT DISTINCT genre FROM cartoons WHERE genre IS NOT NULL AND genre != ''"
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
