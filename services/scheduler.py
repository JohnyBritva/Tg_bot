import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from database import db


scheduler = AsyncIOScheduler()
bot_instance = None


def set_bot(bot):
    """Установить экземпляр бота"""
    global bot_instance
    bot_instance = bot


async def check_reminders():
    """Проверить и отправить напоминания"""
    if not bot_instance:
        return
    
    reminders = await db.get_pending_reminders()
    
    for reminder in reminders:
        try:
            await bot_instance.send_message(
                chat_id=reminder['user_id'],
                text=f"⏰ <b>Напоминание!</b>\n\n{reminder['text']}",
                parse_mode="HTML"
            )
            await db.mark_reminder_sent(reminder['id'])
        except Exception as e:
            print(f"Ошибка отправки напоминания: {e}")


def start_scheduler():
    """Запустить планировщик"""
    scheduler.add_job(check_reminders, 'interval', seconds=30)
    scheduler.start()


def stop_scheduler():
    """Остановить планировщик"""
    scheduler.shutdown()