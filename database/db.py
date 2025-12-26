import aiosqlite
from datetime import datetime
from typing import Optional

DATABASE_NAME = "bot_database.db"


class Database:
    def __init__(self):
        self.db_name = DATABASE_NAME

    async def init(self):
        """Инициализация базы данных"""
        async with aiosqlite.connect(self.db_name) as db:
            # Таблица задач
            await db.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_done BOOLEAN DEFAULT FALSE
                )
            ''')
            
            # Таблица напоминаний
            await db.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    remind_at TIMESTAMP NOT NULL,
                    is_sent BOOLEAN DEFAULT FALSE
                )
            ''')
            await db.commit()

    # === ЗАДАЧИ ===
    
    async def add_task(self, user_id: int, text: str) -> int:
        """Добавить задачу"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "INSERT INTO tasks (user_id, text) VALUES (?, ?)",
                (user_id, text)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_tasks(self, user_id: int):
        """Получить все задачи пользователя"""
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND is_done = FALSE ORDER BY created_at DESC",
                (user_id,)
            )
            return await cursor.fetchall()

    async def complete_task(self, task_id: int, user_id: int) -> bool:
        """Отметить задачу как выполненную"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "UPDATE tasks SET is_done = TRUE WHERE id = ? AND user_id = ?",
                (task_id, user_id)
            )
            await db.commit()
            return cursor.rowcount > 0

    async def delete_task(self, task_id: int, user_id: int) -> bool:
        """Удалить задачу"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "DELETE FROM tasks WHERE id = ? AND user_id = ?",
                (task_id, user_id)
            )
            await db.commit()
            return cursor.rowcount > 0

    # === НАПОМИНАНИЯ ===
    
    async def add_reminder(self, user_id: int, text: str, remind_at: datetime) -> int:
        """Добавить напоминание"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "INSERT INTO reminders (user_id, text, remind_at) VALUES (?, ?, ?)",
                (user_id, text, remind_at)
            )
            await db.commit()
            return cursor.lastrowid

    async def get_reminders(self, user_id: int):
        """Получить напоминания пользователя"""
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM reminders WHERE user_id = ? AND is_sent = FALSE ORDER BY remind_at",
                (user_id,)
            )
            return await cursor.fetchall()

    async def get_pending_reminders(self):
        """Получить все напоминания, которые пора отправить"""
        async with aiosqlite.connect(self.db_name) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM reminders WHERE is_sent = FALSE AND remind_at <= ?",
                (datetime.now(),)
            )
            return await cursor.fetchall()

    async def mark_reminder_sent(self, reminder_id: int):
        """Отметить напоминание как отправленное"""
        async with aiosqlite.connect(self.db_name) as db:
            await db.execute(
                "UPDATE reminders SET is_sent = TRUE WHERE id = ?",
                (reminder_id,)
            )
            await db.commit()

    async def delete_reminder(self, reminder_id: int, user_id: int) -> bool:
        """Удалить напоминание"""
        async with aiosqlite.connect(self.db_name) as db:
            cursor = await db.execute(
                "DELETE FROM reminders WHERE id = ? AND user_id = ?",
                (reminder_id, user_id)
            )
            await db.commit()
            return cursor.rowcount > 0