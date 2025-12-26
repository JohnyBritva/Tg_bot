import asyncio
from aiogram.types import BotCommand
from bot import bot, dp
from handlers import routers
from database import db
from services.scheduler import start_scheduler, stop_scheduler, set_bot


async def setup_bot_commands():
    """Установить команды бота"""
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="menu", description="Главное меню"),
        BotCommand(command="clear", description="Очистить историю чата"),
    ]
    await bot.set_my_commands(commands)


def register_routers():
    """Регистрируем все роутеры"""
    for router in routers:
        dp.include_router(router)


async def on_startup():
    """При запуске бота"""
    await db.init()
    await setup_bot_commands()
    set_bot(bot)
    start_scheduler()
    print("Бот запущен! ✅")
    print("📝 Задачи | ⏰ Напоминания | 💬 ChatGPT | 🎤 Голосовые")


async def on_shutdown():
    """При остановке бота"""
    stop_scheduler()
    print("Бот остановлен!")


async def main():
    register_routers()
    
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())