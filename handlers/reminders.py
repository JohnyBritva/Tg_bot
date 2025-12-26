from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards.inline import get_reminders_menu, get_reminder_actions, get_cancel_button
from datetime import datetime, timedelta
import re

router = Router()


class ReminderStates(StatesGroup):
    waiting_for_text = State()
    waiting_for_time = State()


@router.callback_query(F.data == "reminder_add")
async def callback_reminder_add(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ReminderStates.waiting_for_text)
    await callback.message.edit_text(
        "⏰ <b>Новое напоминание</b>\n\n"
        "О чём тебе напомнить?",
        parse_mode="HTML",
        reply_markup=get_cancel_button()
    )


@router.message(ReminderStates.waiting_for_text)
async def process_reminder_text(message: Message, state: FSMContext):
    await state.update_data(text=message.text)
    await state.set_state(ReminderStates.waiting_for_time)
    
    await message.answer(
        "⏰ <b>Когда напомнить?</b>\n\n"
        "Напиши время в одном из форматов:\n\n"
        "• <code>30</code> — через 30 минут\n"
        "• <code>2ч</code> — через 2 часа\n"
        "• <code>14:30</code> — в 14:30 сегодня\n"
        "• <code>завтра 10:00</code> — завтра в 10:00",
        parse_mode="HTML",
        reply_markup=get_cancel_button()
    )


@router.message(ReminderStates.waiting_for_time)
async def process_reminder_time(message: Message, state: FSMContext):
    user_id = message.from_user.id
    time_text = message.text.lower().strip()
    
    remind_at = parse_time(time_text)
    
    if not remind_at:
        await message.answer(
            "❌ Не понял формат времени. Попробуй ещё раз:\n\n"
            "• <code>30</code> — через 30 минут\n"
            "• <code>2ч</code> — через 2 часа\n"
            "• <code>14:30</code> — в 14:30",
            parse_mode="HTML",
            reply_markup=get_cancel_button()
        )
        return
    
    data = await state.get_data()
    reminder_text = data['text']
    
    await db.add_reminder(user_id, reminder_text, remind_at)
    await state.clear()
    
    time_str = remind_at.strftime("%d.%m.%Y в %H:%M")
    
    await message.answer(
        f"✅ Напоминание установлено!\n\n"
        f"📝 {reminder_text}\n"
        f"⏰ {time_str}",
        reply_markup=get_reminders_menu()
    )


def parse_time(text: str) -> datetime | None:
    """Парсинг времени из текста"""
    now = datetime.now()
    
    # Через N минут (просто число)
    if text.isdigit():
        minutes = int(text)
        return now + timedelta(minutes=minutes)
    
    # Через N часов (2ч, 2 ч, 2 часа)
    hours_match = re.match(r'(\d+)\s*ч', text)
    if hours_match:
        hours = int(hours_match.group(1))
        return now + timedelta(hours=hours)
    
    # Время сегодня (14:30)
    time_match = re.match(r'^(\d{1,2}):(\d{2})$', text)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2))
        remind_at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if remind_at <= now:
            remind_at += timedelta(days=1)
        return remind_at
    
    # Завтра в HH:MM
    tomorrow_match = re.match(r'завтра\s+(\d{1,2}):(\d{2})', text)
    if tomorrow_match:
        hour = int(tomorrow_match.group(1))
        minute = int(tomorrow_match.group(2))
        remind_at = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        remind_at += timedelta(days=1)
        return remind_at
    
    return None


@router.callback_query(F.data == "reminder_list")
async def callback_reminder_list(callback: CallbackQuery):
    user_id = callback.from_user.id
    reminders = await db.get_reminders(user_id)
    
    if not reminders:
        await callback.message.edit_text(
            "📋 <b>Мои напоминания</b>\n\n"
            "У тебя нет активных напоминаний.",
            parse_mode="HTML",
            reply_markup=get_reminders_menu()
        )
        return
    
    await callback.message.edit_text(
        "📋 <b>Мои напоминания</b>",
        parse_mode="HTML"
    )
    
    for reminder in reminders:
        remind_at = datetime.fromisoformat(reminder['remind_at'])
        time_str = remind_at.strftime("%d.%m.%Y в %H:%M")
        
        await callback.message.answer(
            f"⏰ {time_str}\n📝 {reminder['text']}",
            reply_markup=get_reminder_actions(reminder['id'])
        )


@router.callback_query(F.data.startswith("reminder_delete_"))
async def callback_reminder_delete(callback: CallbackQuery):
    reminder_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    success = await db.delete_reminder(reminder_id, user_id)
    
    if success:
        await callback.message.edit_text("🗑 Напоминание удалено!")
    else:
        await callback.message.edit_text("❌ Ошибка")